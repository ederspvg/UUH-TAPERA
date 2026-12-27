#!/usr/bin/env python3
"""
tools/gen_roadmesh_v3.py — malha viaria ORGANICA por crescimento (UPD-107).

Difere da v2 (grade ortogonal + jitter): arteriais sao curvas livres de grande
amplitude; ruas locais NASCEM de uma caminhada aleatoria com deriva de rumo,
ramificacoes e juncoes por proximidade (T/cruzamentos emergentes) — sem grade.
Lotes sao colocados por CAMINHADA CONTIGUA ao longo do arco de cada rua
(testadas trapezoidais acompanhando as curvas), serie traseira back-to-back
e loteancora reservado no POI (primeiro lote que contem o centro o reivindica).
Saida: data/roadmesh_v3/ (index + cells no schema v1/v2 + previews).
Deterministico por semente (cityplan_seed + 11). NAO substitui v1/v2 ate aprovacao.

Uso: python tools/gen_roadmesh_v3.py [--seed N] [--no-preview]
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cityplan import parse_macro, collect_anchors, clip_segment_to_cell, seg_cell_range, MAP_PATH  # noqa: E402
from gen_roadmesh_v2 import macro_code, catmull_rom, point_in_quad  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "roadmesh_v3")
CELLS_DIR = os.path.join(OUT_DIR, "cells")
CELL_M = 50.0
GRID = 100
WORLD = 5000.0
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
LOTE_FRENTE = {"COM": (14, 26), "URB": (8, 17), "HSP": (11, 21), "SHP": (17, 32), "ROD": (17, 32), "BIB": (13, 24)}
USO = {"COM": "comercial", "URB": "residencial", "HSP": "hospedagem", "SHP": "comercial", "ROD": "transporte", "BIB": "civico"}
RECUO = {"COM": 1.5, "URB": 2.5, "HSP": 3.0, "SHP": 4.0, "ROD": 4.0, "BIB": 4.0}
RUA_LARG = {"arterial": 12.0, "local": 7.0, "viela": 4.5}
STEP = 25.0


def dist_pt_seg(px, pz, a, b):
    ax, az = a; bx, bz = b
    dx, dz = bx - ax, bz - az
    L2 = dx * dx + dz * dz
    if L2 < 1e-9:
        return math.hypot(px - ax, pz - az), (ax, az)
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / L2))
    qx, qz = ax + dx * t, az + dz * t
    return math.hypot(px - qx, pz - qz), (qx, qz)


class Network:
    def __init__(self):
        self.segs = []        # (p1, p2, classe)
        self.buckets = {}

    def _buckets_for(self, a, b):
        x0 = int(min(a[0], b[0]) // 50) - 1
        x1 = int(max(a[0], b[0]) // 50) + 1
        z0 = int(min(a[1], b[1]) // 50) - 1
        z1 = int(max(a[1], b[1]) // 50) + 1
        return [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]

    def add_seg(self, a, b, classe):
        idx = len(self.segs)
        self.segs.append(((float(a[0]), float(a[1])), (float(b[0]), float(b[1])), classe))
        for key in self._buckets_for(a, b):
            self.buckets.setdefault(key, []).append(idx)
        return idx

    def add_polyline(self, pts, classe):
        ids = []
        for i in range(len(pts) - 1):
            ids.append(self.add_seg(pts[i], pts[i + 1], classe))
        return ids

    def nearest(self, p, ignore_idx=-1, maxd=22.0):
        best, bestd, bestq = -1, maxd, None
        for key in self._buckets_for(p, p):
            for idx in self.buckets.get(key, []):
                if idx == ignore_idx:
                    continue
                a, b, _c = self.segs[idx]
                d, q = dist_pt_seg(p[0], p[1], a, b)
                if d < bestd:
                    best, bestd, bestq = idx, d, q
        return best, bestq


def grow(net, rng, zones, start, heading, classe, max_len, depth=0, budget=None):
    """Caminhada aleatoria com deriva de rumo; une por proximidade; ramifica."""
    pt = (float(start[0]), float(start[1]))
    total = 0.0
    last_idx = -1
    while total < max_len:
        code, _bx, _by = macro_code(zones, pt[0], pt[1])
        curv = 0.10 if code == "COM" else 0.16 if code in URBAN else 0.24
        heading += rng.gauss(0, curv)
        heading = max(-2.6, min(2.6, heading)) if depth == 0 else heading
        nxt = (pt[0] + math.cos(heading) * STEP, pt[1] + math.sin(heading) * STEP)
        if not (8 <= nxt[0] < WORLD - 8 and 8 <= nxt[1] < WORLD - 8):
            break
        hit, q = net.nearest(nxt, ignore_idx=last_idx)
        if hit >= 0 and q is not None:
            if math.hypot(q[0] - pt[0], q[1] - pt[1]) > 3:
                last_idx = net.add_seg(pt, q, classe)
            break
        last_idx = net.add_seg(pt, nxt, classe)
        pt = nxt
        total += STEP
        if budget is not None and len(net.segs) > budget:
            break
        # ramificacao
        if depth < 3 and rng.random() < 0.14:
            side = rng.choice([-1, 1])
            grow(net, rng, zones, pt, heading + side * rng.uniform(0.55, 1.15),
                 "viela" if depth >= 1 else "local", rng.uniform(150, 520), depth + 1, budget)
        # esmaece fora do urbano
        if code not in URBAN and depth >= 2 and rng.random() < 0.45:
            break
    return last_idx


def polyline_walker(pts):
    cum = [0.0]
    for i in range(len(pts) - 1):
        cum.append(cum[-1] + math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))
    total = cum[-1]

    def at(s):
        s = max(0.0, min(total, s))
        lo, hi = 0, len(cum) - 1
        while lo < hi - 1:
            mid = (lo + hi) // 2
            if cum[mid] <= s:
                lo = mid
            else:
                hi = mid
        seg_len = (cum[lo + 1] - cum[lo]) or 1.0
        t = (s - cum[lo]) / seg_len
        x = pts[lo][0] + (pts[lo + 1][0] - pts[lo][0]) * t
        z = pts[lo][1] + (pts[lo + 1][1] - pts[lo][1]) * t
        dx = (pts[lo + 1][0] - pts[lo][0]) / seg_len
        dz = (pts[lo + 1][1] - pts[lo][1]) / seg_len
        return (x, z), (dx, dz)
    return at, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-preview", action="store_true")
    args = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 11)
    rng = random.Random(seed)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors = collect_anchors(mapa)
    anchor_pts = [(a["cx"] * CELL_M + 25.0, a["cy"] * CELL_M + 25.0, a["id"]) for a in anchors]

    net = Network()
    # ------------------------------------------------ arteriais livres (grande amplitude)
    def waveline(a, b, amp, n=11):
        ctrl = []
        for i in range(n):
            t = i / (n - 1)
            x = a[0] + (b[0] - a[0]) * t
            z = a[1] + (b[1] - a[1]) * t
            if 0 < i < n - 1:
                x += rng.uniform(-amp, amp) * math.sin(math.pi * t)
                z += rng.uniform(-amp, amp) * math.sin(math.pi * t)
            ctrl.append((x, z))
        return catmull_rom(ctrl, STEP)

    arterials = [
        waveline((0, 2650), (5000, 2350), 160),          # E-W sul-central serpenteante
        waveline((2750, 0), (2400, 5000), 150),          # N-S central
        waveline((0, 900), (5000, 4200), 180),           # diagonal longa
        waveline((1200, 0), (900, 5000), 120),           # N-S oeste
    ]
    # arco ao redor do polo da Rodoviaria (575, 2575)
    ring = []
    for k in range(25):
        ang = math.pi * (0.15 + 1.15 * k / 24)
        r = 700 + 90 * math.sin(k * 1.7)
        ring.append((575 + r * math.cos(ang), 2575 + r * math.sin(ang) * 0.8))
    arterials.append(ring)
    for pts in arterials:
        net.add_polyline(pts, "arterial")

    # ------------------------------------------------ crescimento local a partir das arteriais + ancoras
    budget = 4200
    seeds = []
    for pts in arterials:
        at, total = polyline_walker(pts)
        s = rng.uniform(80, 200)
        while s < total - 60:
            p, (dx, dz) = at(s)
            code, _b1, _b2 = macro_code(zones, p[0], p[1])
            near_urban = any(macro_code(zones, p[0] + dxo, p[1] + dzo)[0] in URBAN
                             for dxo, dzo in ((0, 0), (70, 0), (-70, 0), (0, 70), (0, -70)))
            if near_urban:
                seeds.append((p, math.atan2(dz, dx)))
            s += rng.uniform(150, 300)
    for axp, azp, _aid in anchor_pts:
        ang = rng.uniform(0, 2 * math.pi)
        seeds.append(((axp + math.cos(ang) * 55, azp + math.sin(ang) * 55), ang))
    rng.shuffle(seeds)
    for p, heading in seeds:
        for side in (1, -1):
            if rng.random() < 0.82:
                grow(net, rng, zones, p, heading + side * rng.uniform(1.05, 1.75),
                     "local", rng.uniform(350, 950), 0, budget)
        if len(net.segs) > budget:
            break

    # ------------------------------------------------ ruas p/ lotes: montar polilinhas por cadeia de segmentos
    # (agrupa segmentos consecutivos da mesma classe pela construcao: arteriais + crescimento em ordem de insercao)
    street_polys = []  # (pts, classe)
    for pts in arterials:
        street_polys.append((pts, "arterial"))
    # segmentos locais: encadeia por proximidade de pontas (greedy simples)
    local_segs = [(a, b, c) for (a, b, c) in net.segs if c != "arterial"]
    used = [False] * len(local_segs)
    for i, (a, b, c) in enumerate(local_segs):
        if used[i]:
            continue
        chain = [a, b]
        used[i] = True
        # estende para frente
        grew = True
        while grew:
            grew = False
            for j, (a2, b2, _c2) in enumerate(local_segs):
                if used[j]:
                    continue
                if math.hypot(a2[0] - chain[-1][0], a2[1] - chain[-1][1]) < 2.0:
                    chain.append(b2); used[j] = True; grew = True
                elif math.hypot(b2[0] - chain[-1][0], b2[1] - chain[-1][1]) < 2.0:
                    chain.append(a2); used[j] = True; grew = True
        street_polys.append((chain, c))

    # ------------------------------------------------ lotes por caminhada contigua
    from PIL import Image, ImageDraw
    GS = 0.4
    mask = Image.new("L", (int(WORLD * GS), int(WORLD * GS)), 0)
    mask_d = ImageDraw.Draw(mask)

    def quad_ok(quad):
        pts = [(x * GS, z * GS) for x, z in quad]
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        x0, x1 = max(0, int(min(xs))), min(mask.width - 1, int(max(xs)) + 1)
        z0, z1 = max(0, int(min(zs))), min(mask.height - 1, int(max(zs)) + 1)
        if x1 <= x0 or z1 <= z0:
            return False
        if mask.crop((x0, z0, x1 + 1, z1 + 1)).getextrema()[1] > 0:
            return False
        mask_d.polygon(pts, fill=1)
        return True

    lots = []
    lid = 0
    claimed = set()
    rej = {"zona": 0, "sobreposicao": 0, "segunda_fila": 0}

    def try_lot(quad, testada, frente, macro, uso, recuo, centro):
        nonlocal lid
        for axp, azp, aid in anchor_pts:
            if point_in_quad(axp, azp, quad) and aid in claimed:
                return False
        if not quad_ok(quad):
            rej["sobreposicao"] += 1
            return False
        poi = None
        for axp, azp, aid in anchor_pts:
            if aid not in claimed and point_in_quad(axp, azp, quad):
                poi = aid
                claimed.add(aid)
                break
        lid += 1
        lots.append({"id": lid, "macro": macro, "uso": uso, "frente": frente, "recuo_m": recuo,
                     "testada": [[round(testada[0][0], 2), round(testada[0][1], 2)], [round(testada[1][0], 2), round(testada[1][1], 2)]],
                     "poligono": [[round(q[0], 2), round(q[1], 2)] for q in quad],
                     "poi_anchor": poi, "_centro": centro})
        return True

    for pts, classe in street_polys:
        if len(pts) < 2:
            continue
        at, total = polyline_walker(pts)
        width = RUA_LARG[classe]
        for side in (1, -1):
            s = rng.uniform(4, 14)
            while s < total - 10:
                (mx, mz), (dx, dz) = at(s)
                code_c, mbx, mby = macro_code(zones, mx - dz * side * 14, mz + dx * side * 14)
                if code_c not in URBAN:
                    rej["zona"] += 1
                    s += rng.uniform(12, 22)
                    continue
                wmin, wmax = LOTE_FRENTE.get(code_c, (10, 18))
                fw = rng.uniform(wmin, wmax)
                if s + fw > total - 2:
                    break
                depth = rng.uniform(18, 34)
                pA, dA = at(s)
                pB, dB = at(s + fw)
                def off(p, d, dist):
                    return (p[0] - d[1] * side * dist, p[1] + d[0] * side * dist)
                q0 = off(pA, dA, width / 2 + 0.4)
                q1 = off(pB, dB, width / 2 + 0.4)
                q2 = off(pB, dB, width / 2 + 0.4 + depth)
                q3 = off(pA, dA, width / 2 + 0.4 + depth)
                quad = [q0, q1, q2, q3]
                centro = ((q0[0] + q2[0]) / 2, (q0[1] + q2[1]) / 2)
                nx, nz = -dz, dx
                if try_lot(quad, (q0, q1), [round(-dA[1] * side, 2), round(dA[0] * side, 2)],
                           [mbx, mby], USO.get(code_c, "residencial"), RECUO.get(code_c, 2.5), centro):
                    # serie traseira back-to-back (ordem do anel correta: q3,q2 -> fundo)
                    depth2 = rng.uniform(18, 30)
                    r0 = off(pA, dA, width / 2 + 0.4 + depth + 0.4)
                    r1 = off(pB, dB, width / 2 + 0.4 + depth + 0.4)
                    r2 = off(pB, dB, width / 2 + 0.4 + depth + 0.4 + depth2)
                    r3 = off(pA, dA, width / 2 + 0.4 + depth + 0.4 + depth2)
                    quad2 = [r0, r1, r2, r3]
                    rc = ((r0[0] + r2[0]) / 2, (r0[1] + r2[1]) / 2)
                    code_r, rbx, rby = macro_code(zones, rc[0], rc[1])
                    if code_r in URBAN:
                        if not try_lot(quad2, (r0, r1), [round(dA[1] * side, 2), round(-dA[0] * side, 2)],
                                       [rbx, rby], USO.get(code_r, "residencial"), RECUO.get(code_r, 2.5), rc):
                            rej["segunda_fila"] += 1
                s += fw

    # ------------------------------------------------ celulas (schema v1)
    os.makedirs(CELLS_DIR, exist_ok=True)
    for old in os.listdir(CELLS_DIR):
        os.remove(os.path.join(CELLS_DIR, old))
    cells_data = {}

    def cell_entry(cx, cy):
        return cells_data.setdefault((cx, cy), {"lotes": [], "ruas": [], "pois": []})

    for lot in lots:
        cx_lot, cz_lot = lot["_centro"]
        cx = min(GRID - 1, max(0, int(cx_lot // CELL_M)))
        cy = min(GRID - 1, max(0, int(cz_lot // CELL_M)))
        cell_entry(cx, cy)["lotes"].append({k: v for k, v in lot.items() if k != "_centro"})
    # ruas: arteriais como polilinhas; locais como segmentos individuais
    rua_entries = []
    for pts in arterials:
        rua_entries.append((pts, "asfalto_novo", RUA_LARG["arterial"]))
    for (a, b, c) in net.segs:
        if c != "arterial":
            rua_entries.append(([a, b], "asfalto_gasto", RUA_LARG[c]))
    for pts, classe, larg in rua_entries:
        seen = set()
        for i in range(len(pts) - 1):
            x0, x1, z0, z1 = seg_cell_range(pts[i], pts[i + 1])
            for cx in range(x0, x1 + 1):
                for cy in range(z0, z1 + 1):
                    seg = clip_segment_to_cell(pts[i], pts[i + 1], cx, cy)
                    if not seg:
                        continue
                    key = (tuple(seg[0]), tuple(seg[1]))
                    if key in seen:
                        continue
                    seen.add(key)
                    cell_entry(cx, cy)["ruas"].append({"classe": classe, "largura": larg, "pts": [list(seg[0]), list(seg[1])]})
    for axp, azp, aid in anchor_pts:
        cx = min(GRID - 1, int(axp // CELL_M)); cy = min(GRID - 1, int(azp // CELL_M))
        nome = next(a["nome"] for a in anchors if a["id"] == aid)
        cell_entry(cx, cy)["pois"].append({"centro_m": [axp, azp], "id": aid, "nome": nome})
    index_cells = {}
    for (cx, cy), content in sorted(cells_data.items()):
        bx, by = cx // 5, cy // 5
        code = zones.get((bx, by), "")
        cell_obj = {"celula": [cx, cy], "celula_m": CELL_M, "lotes": content["lotes"],
                    "pois": content["pois"], "ruas": content["ruas"], "zona_macro": [bx, by, code]}
        fname = f"cell_{cx:02d}_{cy:02d}.json"
        with open(os.path.join(CELLS_DIR, fname), "w", encoding="utf-8") as fp:
            json.dump(cell_obj, fp, ensure_ascii=False, separators=(",", ":"))
        index_cells[f"{cx},{cy}"] = {"arquivo": f"cells/{fname}", "lotes": len(content["lotes"]),
                                     "pois": [p["id"] for p in content["pois"]], "ruas": len(content["ruas"])}
    total_km = {"arterial": 0.0, "local": 0.0, "viela": 0.0}
    for a, b, c in net.segs:
        total_km[c] += math.hypot(b[0] - a[0], b[1] - a[1]) / 1000.0
    index = {"versao": 3, "gerador": "tools/gen_roadmesh_v3.py", "seed": seed,
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": len(claimed),
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km": {k: round(v, 1) for k, v in total_km.items()},
                        "rejeitados": rej}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    print(f"[ROADMESH V3] seed={seed} celulas={len(index_cells)} lotes={len(lots)} ruas_km={index['totais']['ruas_km']} "
          f"anchors_em_lote={len(claimed)}/{len(anchors)} SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")
    if not args.no_preview:
        draw_preview(zones, net, lots, anchor_pts, os.path.join(OUT_DIR, "preview_malha_v3.png"), arterials)
        draw_preview(zones, net, lots, anchor_pts, os.path.join(OUT_DIR, "preview_malha_v3_zoom.png"), arterials, span=2200, suffix=" ZOOM 2,2x2,2 km")
        print("[ROADMESH V3] previews gravados")


def draw_preview(zones, net, lots, anchor_pts, out_path, arterials, span=5000.0, suffix=""):
    from PIL import Image, ImageDraw
    S = 1800
    scale = S / span
    img = Image.new("RGB", (S, S), (24, 30, 26))
    d = ImageDraw.Draw(img, "RGBA")
    zone_colors = {"URB": (58, 62, 58), "COM": (84, 62, 52), "ROD": (52, 58, 84), "SHP": (72, 58, 80),
                   "HSP": (52, 74, 66), "BIB": (62, 66, 84), "MAT": (34, 48, 36), "FER": (70, 60, 48)}
    for (bx, by), code in zones.items():
        d.rectangle([bx * 250 * scale, by * 250 * scale, (bx + 1) * 250 * scale, (by + 1) * 250 * scale],
                    fill=zone_colors.get(code, (40, 44, 40)))
    uso_colors = {"residencial": (150, 150, 140), "comercial": (220, 160, 90), "transporte": (120, 160, 220),
                  "hospedagem": (140, 200, 170), "civico": (200, 180, 120)}
    for lot in lots:
        pts = [(x * scale, z * scale) for x, z in lot["poligono"]]
        d.polygon(pts, outline=uso_colors.get(lot["uso"], (150, 150, 150)) + (110,), width=1)
    for (a, b, c) in net.segs:
        if c == "arterial":
            continue
        col = (190, 190, 180) if c == "local" else (140, 140, 130)
        d.line([(a[0] * scale, a[1] * scale), (b[0] * scale, b[1] * scale)], fill=col, width=2 if c == "local" else 1)
    for pts in arterials:
        d.line([(x * scale, z * scale) for x, z in pts], fill=(235, 220, 170), width=3)
    for axp, azp, _aid in anchor_pts:
        x, z = axp * scale, azp * scale
        d.ellipse([x - 5, z - 5, x + 5, z + 5], fill=(255, 210, 60), outline=(20, 20, 20))
    d.rectangle([0, 0, S, 34], fill=(12, 14, 18))
    d.text((14, 9), f"MALHA VIARIA V3{suffix} — Tapera (amarelo=arteriais curvas · dots=ancoras POI · contornos=lotes por uso)", fill=(235, 225, 200))
    img.save(out_path)


if __name__ == "__main__":
    main()
