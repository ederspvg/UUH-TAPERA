#!/usr/bin/env python3
"""
tools/gen_cityplan.py — gerador OFFLINE da planta baixa da cidade (UPD-083).

Le o mapa canonico (GDD-UUH-TAPERA/mapa-level-design-tapera.json: macro-malha 20x20
de blocos de 250 m + POI ancoras) e a semente editavel (tools/cityplan_seed.json),
e emite o artefato versionado data/cityplan/ (JSON particionado por celula de 50 m
+ index.json). Deterministico: mesma semente -> mesma planta, sempre.

Algoritmo (hibrido, inspirado em Parish & Muller 2001):
  1. Arteriais sobre as fronteiras dos macro-blocos urbanizaveis (das classes do JSON).
  2. Subdivisao recursiva (BSP) de cada macro-bloco urbanizavel em quarteiroes,
     inserindo ruas nos cortes; cortes nunca cruzam celulas-ancora de POI.
  3. Subdivisao de cada quarteirao em lotes com TESTADA em via (regra de frente);
     lote sem frente para via nao e gerado.
  4. Jitter organico de ponto medio nas ruas perto do cemiterio/casarao.

Uso: python tools/gen_cityplan.py
"""
import hashlib
import json
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
SEED_PATH = os.path.join(ROOT, "tools", "cityplan_seed.json")
OUT_DIR = os.path.join(ROOT, "data", "cityplan")
CELLS_DIR = os.path.join(OUT_DIR, "cells")
CELL_M = 50.0
GRID = 100            # 100x100 celulas de 50 m = 5x5 km
MACRO = 5             # macro-bloco = 5x5 celulas (250 m)
N_MACRO = GRID // MACRO
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
NOVO_ADJ = {"COM", "ROD", "SHP"}


def parse_macro(mapa: dict) -> dict:
    """(bx, by) -> codigo de zona, a partir de macro_malha_camada_0.linhas_y."""
    zones: dict[tuple[int, int], str] = {}
    linhas = mapa["macro_malha_camada_0"]["linhas_y"]
    for row_i, line in enumerate(linhas):
        codes = []
        tok = ""
        for ch in str(line):
            if ch == "[":
                tok = ""
            elif ch == "]":
                codes.append(tok.strip())
            elif ch.isalpha():
                tok += ch
        for bx, code in enumerate(codes[:N_MACRO]):
            zones[(bx, row_i)] = code
    return zones


def collect_anchors(mapa: dict) -> list[dict]:
    """POIs obrigatorios (mapa_id) com celula-ancora: coordenada explicita ou centro da faixa."""
    anchors: dict[str, dict] = {}

    def add(item: dict) -> None:
        pid = item.get("id")
        if not pid or pid in anchors:
            return
        coord = item.get("coordenada") or item.get("coordenadas")
        if isinstance(coord, list) and len(coord) >= 2 and isinstance(coord[0], list):
            # formato faixa: [[x1, y1, z], [x2, y2, z]]
            cx = (int(coord[0][0]) + int(coord[1][0])) // 2
            cy = (int(coord[0][1]) + int(coord[1][1])) // 2
        elif isinstance(coord, list) and len(coord) >= 2:
            cx, cy = int(coord[0]), int(coord[1])
        elif isinstance(item.get("x_range"), list) and isinstance(item.get("y_range"), list):
            cx = (int(item["x_range"][0]) + int(item["x_range"][1])) // 2
            cy = (int(item["y_range"][0]) + int(item["y_range"][1])) // 2
        else:
            return
        anchors[pid] = {"id": str(pid), "nome": str(item.get("nome", pid)), "cx": cx, "cy": cy}

    loc = mapa.get("locais_camada_0", {})
    for key in ("espacos_publicos_e_interesse_urbano", "exploraveis_cidade_e_periferia"):
        for item in loc.get(key, []) or []:
            if isinstance(item, dict):
                add(item)
    eco = mapa.get("economia_urbana_camada_0", {})
    for key in ("comercios_e_servicos", "hospedagens_e_alugueis"):
        for item in eco.get(key, []) or []:
            if isinstance(item, dict):
                add(item)
    return sorted(anchors.values(), key=lambda a: a["id"])


def seg_cell_range(p1, p2):
    x0 = max(0, min(GRID - 1, int(math.floor(min(p1[0], p2[0]) / CELL_M))))
    x1 = max(0, min(GRID - 1, int(math.floor(max(p1[0], p2[0]) / CELL_M))))
    z0 = max(0, min(GRID - 1, int(math.floor(min(p1[1], p2[1]) / CELL_M))))
    z1 = max(0, min(GRID - 1, int(math.floor(max(p1[1], p2[1]) / CELL_M))))
    return x0, x1, z0, z1


def clip_segment_to_cell(p1, p2, cx, cy):
    """Liang-Barsky: recorta o segmento a celula (cx, cy); retorna None se fora."""
    xmin, ymin = cx * CELL_M, cy * CELL_M
    xmax, ymax = xmin + CELL_M, ymin + CELL_M
    dx, dz = p2[0] - p1[0], p2[1] - p1[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, p1[0] - xmin), (dx, xmax - p1[0]), (-dz, p1[1] - ymin), (dz, ymax - p1[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return None
    a = (round(p1[0] + dx * t0, 2), round(p1[1] + dz * t0, 2))
    b = (round(p1[0] + dx * t1, 2), round(p1[1] + dz * t1, 2))
    return [list(a), list(b)] if a != b else None


class CityGen:
    def __init__(self, mapa: dict, seed_cfg: dict):
        self.rng = random.Random(int(seed_cfg["seed"]))
        self.cfg = seed_cfg
        self.zones = parse_macro(mapa)
        self.anchors = collect_anchors(mapa)
        self.anchor_rects = [
            (a["id"], a["cx"] * CELL_M - 4, a["cy"] * CELL_M - 4, (a["cx"] + 1) * CELL_M + 4, (a["cy"] + 1) * CELL_M + 4)
            for a in self.anchors
        ]
        self.streets: list[dict] = []   # {pts, classe, largura, macro}
        self.blocks: list[dict] = []    # {rect, zone, macro}
        self.lots: list[dict] = []

    def zone_of_block(self, bx: int, by: int) -> str:
        return self.zones.get((bx, by), "MAT")

    def arterial_runs(self) -> None:
        # Verticais: fronteiras x = b*250 entre macro-blocos
        for b in range(1, N_MACRO):
            x = b * MACRO * CELL_M
            run_start = None
            run_classe = None
            for by in range(N_MACRO + 1):
                sides = []
                if b - 1 >= 0 and by < N_MACRO:
                    sides.append(self.zone_of_block(b - 1, by))
                if b < N_MACRO and by < N_MACRO:
                    sides.append(self.zone_of_block(b, by))
                urban = [s for s in sides if s in URBAN]
                cur = None
                if urban:
                    cur = "asfalto_novo" if any(s in NOVO_ADJ for s in urban) else "asfalto_gasto"
                if cur is not None and run_start is not None and cur == run_classe:
                    continue
                if run_start is not None:
                    self.streets.append({
                        "pts": [[x, run_start * MACRO * CELL_M], [x, by * MACRO * CELL_M]],
                        "classe": run_classe, "largura": 12.0 if run_classe == "asfalto_novo" else 10.0,
                        "macro": []})
                run_start = by if cur is not None else None
                run_classe = cur
        # Horizontais
        for b in range(1, N_MACRO):
            z = b * MACRO * CELL_M
            run_start = None
            run_classe = None
            for bx in range(N_MACRO + 1):
                sides = []
                if b - 1 >= 0 and bx < N_MACRO:
                    sides.append(self.zone_of_block(bx, b - 1))
                if b < N_MACRO and bx < N_MACRO:
                    sides.append(self.zone_of_block(bx, b))
                urban = [s for s in sides if s in URBAN]
                cur = None
                if urban:
                    cur = "asfalto_novo" if any(s in NOVO_ADJ for s in urban) else "asfalto_gasto"
                if cur is not None and run_start is not None and cur == run_classe:
                    continue
                if run_start is not None:
                    self.streets.append({
                        "pts": [[run_start * MACRO * CELL_M, z], [bx * MACRO * CELL_M, z]],
                        "classe": run_classe, "largura": 12.0 if run_classe == "asfalto_novo" else 10.0,
                        "macro": []})
                run_start = bx if cur is not None else None
                run_classe = cur

    def _split_hits_anchor(self, orient: str, at: float, half_sw: float, rect) -> bool:
        x0, z0, x1, z1 = rect
        for _pid, ax0, az0, ax1, az1 in self.anchor_rects:
            if ax1 < x0 or ax0 > x1 or az1 < z0 or az0 > z1:
                continue
            if orient == "v" and ax0 - 2 < at + half_sw and ax1 + 2 > at - half_sw:
                return True
            if orient == "h" and az0 - 2 < at + half_sw and az1 + 2 > at - half_sw:
                return True
        return False

    def subdivide(self, rect, zone: str, macro, depth: int = 0) -> None:
        x0, z0, x1, z1 = rect
        w, d = x1 - x0, z1 - z0
        max_block = float(self.cfg["quarteirao_max_m"].get(zone, 85))
        sw = float(self.cfg["rua_interna_largura_m"].get(zone, 7))
        if max(w, d) <= max_block or depth > 8:
            self.blocks.append({"rect": [round(v, 2) for v in rect], "zone": zone, "macro": list(macro)})
            return
        vertical = w >= d * 1.25 or (d < w * 0.8)
        if abs(w - d) <= max(w, d) * 0.2:
            vertical = self.rng.random() < 0.5
        span = w if vertical else d
        done = False
        for attempt in range(6):
            frac = self.rng.uniform(0.36, 0.64) if attempt == 0 else self.rng.uniform(0.3, 0.7)
            at = (x0 if vertical else z0) + span * frac
            half = sw / 2.0
            if self._split_hits_anchor("v" if vertical else "h", at, half, rect):
                vertical = not vertical
                span = w if vertical else d
                continue
            lo_edge, hi_edge = (x0, x1) if vertical else (z0, z1)
            if at - half - lo_edge < 22 or hi_edge - (at + half) < 22:
                continue
            # registra a rua do corte (organica: ponto medio deslocado perto de CEM/CAS)
            jit = 0.0
            near_org = zone in self.cfg.get("organico_perto_de", []) or self._near_organic(rect)
            if near_org:
                jit = self.rng.uniform(-float(self.cfg.get("organico_jitter_m", 4)), float(self.cfg.get("organico_jitter_m", 4)))
            if vertical:
                zmid = (z0 + z1) / 2.0
                pts = [[round(at, 2), round(z0, 2)], [round(at + jit, 2), round(zmid, 2)], [round(at, 2), round(z1, 2)]]
                self.streets.append({"pts": pts, "classe": "asfalto_gasto", "largura": sw, "macro": list(macro)})
                self.subdivide((x0, z0, at - half, z1), zone, macro, depth + 1)
                self.subdivide((at + half, z0, x1, z1), zone, macro, depth + 1)
            else:
                xmid = (x0 + x1) / 2.0
                pts = [[round(x0, 2), round(at, 2)], [round(xmid, 2), round(at + jit, 2)], [round(x1, 2), round(at, 2)]]
                self.streets.append({"pts": pts, "classe": "asfalto_gasto", "largura": sw, "macro": list(macro)})
                self.subdivide((x0, z0, x1, at - half), zone, macro, depth + 1)
                self.subdivide((x0, at + half, x1, z1), zone, macro, depth + 1)
            done = True
            break
        if not done:
            self.blocks.append({"rect": [round(v, 2) for v in rect], "zone": zone, "macro": list(macro)})

    def _near_organic(self, rect) -> bool:
        cxm = int(((rect[0] + rect[2]) / 2) // (MACRO * CELL_M))
        czm = int(((rect[1] + rect[3]) / 2) // (MACRO * CELL_M))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if self.zone_of_block(cxm + dx, czm + dz) in ("CEM", "CAS"):
                    return True
        return False

    def block_macro_blocks(self) -> None:
        inset = 6.0
        for by in range(N_MACRO):
            for bx in range(N_MACRO):
                zone = self.zone_of_block(bx, by)
                if zone not in URBAN:
                    continue
                x0 = bx * MACRO * CELL_M + inset
                z0 = by * MACRO * CELL_M + inset
                x1 = (bx + 1) * MACRO * CELL_M - inset
                z1 = (by + 1) * MACRO * CELL_M - inset
                self.subdivide((x0, z0, x1, z1), zone, (bx, by))

    def _edge_on_street(self, edge_pts, rect) -> bool:
        """A aresta do quarteirao encosta numa via? (segmento colinear adjacente)"""
        (ax, az), (bx2, bz2) = edge_pts
        for st in self.streets:
            pts = st["pts"]
            for i in range(len(pts) - 1):
                (sx0, sz0), (sx1, sz1) = pts[i], pts[i + 1]
                # colinear vertical/horizontal proximo da aresta
                if abs(ax - bx2) < 0.01 and abs(sx0 - sx1) < 0.01 and abs(ax - sx0) < (st["largura"] / 2.0 + 8.0):
                    lo, hi = max(min(az, bz2), min(sz0, sz1)), min(max(az, bz2), max(sz0, sz1))
                    if hi - lo > 0.5 * abs(bz2 - az):
                        return True
                if abs(az - bz2) < 0.01 and abs(sz0 - sz1) < 0.01 and abs(az - sz0) < (st["largura"] / 2.0 + 8.0):
                    lo, hi = max(min(ax, bx2), min(sx0, sx1)), min(max(ax, bx2), max(sx0, sx1))
                    if hi - lo > 0.5 * abs(bx2 - ax):
                        return True
        return False

    def lots_for_block(self, block: dict) -> None:
        x0, z0, x1, z1 = block["rect"]
        zone = block["zone"]
        edges = {
            "oeste": ([(x0, z0), (x0, z1)], (-1.0, 0.0)),
            "leste": ([(x1, z0), (x1, z1)], (1.0, 0.0)),
            "norte": ([(x0, z0), (x1, z0)], (0.0, -1.0)),
            "sul": ([(x0, z1), (x1, z1)], (0.0, 1.0)),
        }
        front_edges = {name: self._edge_on_street(pts, block["rect"]) for name, (pts, _f) in edges.items()}
        fmin, fmax = [float(v) for v in self.cfg["lote_frente_m"].get(zone, [9, 16])]
        uso = self.cfg["uso_por_zona"].get(zone, "residencial")
        recuo = float(self.cfg["recuo_m"].get(zone, 2.5))
        claimed: list[tuple] = []
        for name in ("norte", "sul", "oeste", "leste"):
            if not front_edges[name]:
                continue
            pts, frente = edges[name]
            vertical = name in ("oeste", "leste")
            edge_len = (z1 - z0) if vertical else (x1 - x0)
            perp_span = (x1 - x0) if vertical else (z1 - z0)
            opposite = {"norte": "sul", "sul": "norte", "oeste": "leste", "leste": "oeste"}[name]
            depth = perp_span * (0.5 if front_edges[opposite] else 0.94)
            pos = 0.0
            while pos < edge_len - fmin * 0.6:
                fw = min(self.rng.uniform(fmin, fmax), edge_len - pos)
                if fw < fmin * 0.55:
                    break
                if vertical:
                    lx0, lx1 = (x0, x0 + depth) if name == "oeste" else (x1 - depth, x1)
                    lz0, lz1 = z0 + pos, z0 + pos + fw
                    testada = [[round(lx0 if name == "leste" else lx0, 2), round(lz0, 2)], [round(lx0 if name == "leste" else lx0, 2), round(lz1, 2)]]
                    testada = [[round(x0 if name == "oeste" else x1, 2), round(lz0, 2)], [round(x0 if name == "oeste" else x1, 2), round(lz1, 2)]]
                else:
                    lz0, lz1 = (z0, z0 + depth) if name == "norte" else (z1 - depth, z1)
                    lx0, lx1 = x0 + pos, x0 + pos + fw
                    testada = [[round(lx0, 2), round(z0 if name == "norte" else z1, 2)], [round(lx1, 2), round(z0 if name == "norte" else z1, 2)]]
                rect_lot = (lx0, lz0, lx1, lz1)
                # evita sobreposicao com lotes de outra frente (prioridade a primeira)
                overlap = False
                for c in claimed:
                    ox = min(rect_lot[2], c[2]) - max(rect_lot[0], c[0])
                    oz = min(rect_lot[3], c[3]) - max(rect_lot[1], c[1])
                    if ox > 0.05 and oz > 0.05:
                        overlap = True
                        break
                if not overlap and (lx1 - lx0) > 3 and (lz1 - lz0) > 3:
                    claimed.append(rect_lot)
                    self.lots.append({
                        "id": 0,
                        "poligono": [[round(rect_lot[0], 2), round(rect_lot[1], 2)], [round(rect_lot[2], 2), round(rect_lot[1], 2)],
                                     [round(rect_lot[2], 2), round(rect_lot[3], 2)], [round(rect_lot[0], 2), round(rect_lot[3], 2)]],
                        "testada": testada,
                        "frente": [frente[0], frente[1]],
                        "recuo_m": recuo,
                        "uso": uso,
                        "macro": block["macro"],
                        "poi_anchor": None,
                    })
                pos += fw

    def assign_anchors_to_lots(self) -> None:
        for a in self.anchors:
            ax = (a["cx"] + 0.5) * CELL_M
            az = (a["cy"] + 0.5) * CELL_M
            best = None
            for lot in self.lots:
                poly = lot["poligono"]
                xs = [p[0] for p in poly]
                zs = [p[1] for p in poly]
                if min(xs) - 25 <= ax <= max(xs) + 25 and min(zs) - 25 <= az <= max(zs) + 25:
                    d = abs(ax - (min(xs) + max(xs)) / 2) + abs(az - (min(zs) + max(zs)) / 2)
                    if best is None or d < best[0]:
                        best = (d, lot)
            if best is not None:
                best[1]["poi_anchor"] = a["id"]

    def emit(self) -> dict:
        os.makedirs(CELLS_DIR, exist_ok=True)
        cells: dict[tuple[int, int], dict] = {}

        def cell(cx, cy):
            return cells.setdefault((cx, cy), {"ruas": [], "lotes": [], "pois": [], "zona_macro": []})

        # Ruas recortadas por celula
        tot_len = {"asfalto_novo": 0.0, "asfalto_gasto": 0.0}
        for st in self.streets:
            pts = st["pts"]
            for i in range(len(pts) - 1):
                p1, p2 = tuple(pts[i]), tuple(pts[i + 1])
                tot_len[st["classe"]] += math.hypot(p2[0] - p1[0], p2[1] - p1[1])
                x0, x1, z0, z1 = seg_cell_range(p1, p2)
                for cx in range(x0, x1 + 1):
                    for cy in range(z0, z1 + 1):
                        seg = clip_segment_to_cell(p1, p2, cx, cy)
                        if seg:
                            cell(cx, cy)["ruas"].append({"pts": seg, "classe": st["classe"], "largura": st["largura"]})
        # Lotes pela celula da testada (ponto medio)
        for lot in self.lots:
            (tx0, tz0), (tx1, tz1) = lot["testada"]
            cx = max(0, min(GRID - 1, int(math.floor((tx0 + tx1) / 2 / CELL_M))))
            cy = max(0, min(GRID - 1, int(math.floor((tz0 + tz1) / 2 / CELL_M))))
            cell(cx, cy)["lotes"].append(lot)
        # Ancoras
        for a in self.anchors:
            cell(a["cx"], a["cy"])["pois"].append({
                "id": a["id"], "nome": a["nome"],
                "centro_m": [round((a["cx"] + 0.5) * CELL_M, 2), round((a["cy"] + 0.5) * CELL_M, 2)]})
        # Indices de zona por celula (info p/ consumidores)
        for (bx, by), code in self.zones.items():
            for cx in range(bx * MACRO, (bx + 1) * MACRO):
                for cy in range(by * MACRO, (by + 1) * MACRO):
                    if (cx, cy) in cells:
                        cells[(cx, cy)]["zona_macro"] = [bx, by, code]
        index_cells = {}
        for (cx, cy), data in sorted(cells.items()):
            fname = f"cell_{cx:02d}_{cy:02d}.json"
            payload = {"celula": [cx, cy], "celula_m": CELL_M, "zona_macro": data["zona_macro"],
                       "ruas": data["ruas"], "lotes": data["lotes"], "pois": data["pois"]}
            with open(os.path.join(CELLS_DIR, fname), "w", encoding="utf-8") as fp:
                json.dump(payload, fp, sort_keys=True, separators=(",", ":"))
            index_cells[f"{cx},{cy}"] = {"arquivo": f"cells/{fname}", "ruas": len(data["ruas"]),
                                         "lotes": len(data["lotes"]), "pois": [p["id"] for p in data["pois"]]}
        return {
            "gerador": "tools/gen_cityplan.py",
            "seed": int(self.cfg["seed"]),
            "versao": int(self.cfg.get("versao", 1)),
            "grade": {"celulas_x": GRID, "celulas_y": GRID, "celula_m": CELL_M, "largura_m": GRID * CELL_M, "profundidade_m": GRID * CELL_M},
            "totais": {
                "ruas_km_novo": round(tot_len["asfalto_novo"] / 1000.0, 2),
                "ruas_km_gasto": round(tot_len["asfalto_gasto"] / 1000.0, 2),
                "lotes": len(self.lots),
                "quarteiroes": len(self.blocks),
                "anchors": len(self.anchors),
                "celulas_com_conteudo": len(index_cells),
            },
            "celulas": index_cells,
        }

    def run(self) -> dict:
        self.arterial_runs()
        self.block_macro_blocks()
        for block in self.blocks:
            self.lots_for_block(block)
        for i, lot in enumerate(self.lots, start=1):
            lot["id"] = i
        self.assign_anchors_to_lots()
        return self.emit()


def main() -> None:
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    with open(SEED_PATH, encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    gen = CityGen(mapa, seed_cfg)
    index = gen.run()
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, sort_keys=True, indent=1)
    print("[CITYPLAN OK] seed=%s lotes=%d quarteiroes=%d anchors=%d celulas=%d ruas_km=%.1f/%.1f" % (
        index["seed"], index["totais"]["lotes"], index["totais"]["quarteiroes"],
        index["totais"]["anchors"], index["totais"]["celulas_com_conteudo"],
        index["totais"]["ruas_km_novo"], index["totais"]["ruas_km_gasto"]))


if __name__ == "__main__":
    main()
