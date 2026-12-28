#!/usr/bin/env python3
"""Etapa 1.4 (UPD-287): secao transversal parametrica da rua no tile piloto,
sobre a malha nova (UPD-285) e o campo de altura da 1.3 (UPD-286).

Perfil por hierarquia (meia-secao, do eixo p/ fora):
  Avenida: asfalto 7,0 | sarjeta 0,6 | guia | calcada 3,0
  Rua:     asfalto 3,5 | sarjeta 0,5 | guia | calcada 2,0
  Travessa:asfalto 2,0 | sarjeta 0,4 | guia | calcada 1,5
Alturas relativas ao eixo (campo 1.3): coroa do asfalto +0,06 no centro,
sarjeta -0,02, topo da guia/calcada interna +0,15, calcada externa = grade
do campo (plataforma) com piso em +0,15.
JUNCOES: faixas se sobrepoem nos cruzamentos (pecas proprias = etapa 1.5,
sobreposicao medida no stats). Saida: ruas_tile.json (bandas 3D) + preview.
Uso: python tools/gen_tile_ruas.py [--malha mapa-city.json] [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PERFIS = {
    "Avenida": {"asfalto": 7.0, "sarjeta": 0.6, "calcada": 3.0},
    "Rua": {"asfalto": 3.5, "sarjeta": 0.5, "calcada": 2.0},
    "Travessa": {"asfalto": 2.0, "sarjeta": 0.4, "calcada": 1.5},
}
GUIA_LARG = 0.25


def chave(p):
    return (round(float(p[0]), 1), round(float(p[1]), 1))


def encadear(trechos):
    """trechos (pares) -> cadeias poligonais seguindo a continuacao mais reta."""
    from collections import defaultdict
    adj = defaultdict(list)
    segs = []
    for tr in trechos:
        if len(tr) < 2:
            continue
        a = (float(tr[0][0]), float(tr[0][1])); b = (float(tr[1][0]), float(tr[1][1]))
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.5:
            continue
        ei = len(segs)
        segs.append((a, b))
        adj[chave(a)].append((ei, chave(b)))
        adj[chave(b)].append((ei, chave(a)))
    pt_of = {}
    for a, b in segs:
        pt_of[chave(a)] = a; pt_of[chave(b)] = b
    used = set()
    cadeias = []

    def walk(start_k, first_ei):
        pts = [pt_of[start_k]]
        cur_k, ei = start_k, first_ei
        while True:
            used.add(ei)
            a, b = segs[ei]
            nxt_k = chave(b) if chave(a) == cur_k else chave(a)
            pts.append(pt_of[nxt_k])
            cur_k = nxt_k
            if cur_k == start_k:
                break
            cands = [(e2, k2) for e2, k2 in adj[cur_k] if e2 not in used]
            if not cands:
                break
            if len(cands) == 1:
                ei = cands[0][0]
                continue
            d = (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
            nd = math.hypot(*d) or 1.0
            d = (d[0] / nd, d[1] / nd)

            def dot(c):
                e2, k2 = c
                p2 = pt_of[k2]
                v = (p2[0] - pts[-1][0], p2[1] - pts[-1][1])
                nv = math.hypot(*v) or 1.0
                return (v[0] * d[0] + v[1] * d[1]) / nv

            ei = max(cands, key=dot)[0]
        return pts

    nos = [k for k, ns in adj.items() if len(ns) == 1]
    for k in nos:
        for ei, _ in list(adj[k]):
            if ei not in used:
                cadeias.append(walk(k, ei))
    for ei in range(len(segs)):
        if ei not in used:
            cadeias.append(walk(chave(segs[ei][0]), ei))
    return [c for c in cadeias if len(c) >= 2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--malha", default=os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    size = a.size
    rect = box(ox, oy, ox + size, oy + size)
    if not os.path.exists(a.altura):
        raise SystemExit(f"campo de altura nao encontrado: {a.altura} — rode tools/gen_tile_altura.py antes")
    grid = np.load(a.altura).astype(np.float64)
    n = int(size)

    def grid_h(x, y):
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
    lots = [Polygon(l["poligono"]).buffer(0) for l in m["lotes"] if Polygon(l["poligono"]).intersects(rect)]
    lots_er = unary_union([p.buffer(-0.3) for p in lots]) if lots else Polygon()

    ruas_out = []
    band_polys = []  # (poly2d, material, nome)
    stats = {"cadeias": 0, "bandas": 0, "sobreposicao_calcada_lote_m2": 0.0,
             "sobreposicao_asfalto_lote_m2": 0.0, "por_tipo": {}}

    for r in m.get("ruas", []):
        nome = r.get("nome", "")
        tipo = "Avenida" if nome.startswith("Avenida") else ("Travessa" if nome.startswith("Travessa") else "Rua")
        P = PERFIS[tipo]
        for pts in encadear(r.get("trechos", [])):
            ls = LineString(pts)
            inter = ls.intersection(rect.buffer(6))
            parts = [inter] if inter.geom_type == "LineString" else \
                [g for g in getattr(inter, "geoms", []) if g.geom_type == "LineString"]
            for part in parts:
                if part.length < 3:
                    continue
                # UPD-305: Chaikin 1 passada no eixo — o grafo e segmentado
                # (trechos retos a cada ~45 m) e a faixa saia quebrada/torta
                # e o offset se dobrava a cada vertice; curva suave nao dobra.
                _pts_c = list(part.coords)
                if len(_pts_c) >= 3:
                    _out_c = [_pts_c[0]]
                    for _a_c, _b_c in zip(_pts_c, _pts_c[1:]):
                        _out_c.append((_a_c[0] * 0.75 + _b_c[0] * 0.25,
                                       _a_c[1] * 0.75 + _b_c[1] * 0.25))
                        _out_c.append((_a_c[0] * 0.25 + _b_c[0] * 0.75,
                                       _a_c[1] * 0.25 + _b_c[1] * 0.75))
                    _out_c.append(_pts_c[-1])
                    part = LineString(_out_c)
                # amostras a cada 1,5 m com normal
                steps = max(2, int(part.length // 1.5))
                samples = []
                for k in range(steps + 1):
                    t = k / steps
                    p0 = part.interpolate(max(t - 0.01, 0.0), normalized=True)
                    p1 = part.interpolate(min(t + 0.01, 1.0), normalized=True)
                    p = part.interpolate(t, normalized=True)
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    nd = math.hypot(dx, dy) or 1.0
                    samples.append((p.x, p.y, -dy / nd, dx / nd))
                hcs = [grid_h(x, y) for x, y, _, _ in samples]
                # perfil: (distancia do eixo, material, dz relativo)
                cortes = [0.0, P["asfalto"], P["asfalto"] + P["sarjeta"],
                          P["asfalto"] + P["sarjeta"] + GUIA_LARG,
                          P["asfalto"] + P["sarjeta"] + GUIA_LARG + P["calcada"]]
                mats = ["asfalto", "sarjeta", "guia", "calcada"]
                rua_rec = {"nome": nome, "tipo": tipo, "comprimento_m": round(part.length, 1), "bandas": []}
                stats["cadeias"] += 1
                stats["por_tipo"][tipo] = stats["por_tipo"].get(tipo, 0) + 1
                for lado in (-1, 1):
                    for bi, mat in enumerate(mats):
                        d0, d1 = cortes[bi], cortes[bi + 1]
                        poly_pts = []
                        z_pts = []
                        for (x, y, nx, ny), hc in zip(samples, hcs):
                            ox2, oy2 = x + lado * nx * d1, y + lado * ny * d1
                            poly_pts.append((ox2, oy2))
                            z_pts.append(_z(mat, d1, hc, grid_h(ox2, oy2), P))
                        for (x, y, nx, ny), hc in zip(reversed(samples), reversed(hcs)):
                            ox2, oy2 = x + lado * nx * d0, y + lado * ny * d0
                            poly_pts.append((ox2, oy2))
                            z_pts.append(_z(mat, d0, hc, grid_h(ox2, oy2), P))
                        if len(poly_pts) < 4:
                            continue
                        bp = Polygon(poly_pts)
                        if not bp.is_valid:
                            bp = bp.buffer(0)
                        bp = bp.intersection(rect.buffer(6))
                        for g in (list(bp.geoms) if hasattr(bp, "geoms") else [bp]):
                            if g.geom_type != "Polygon" or g.area < 0.5:
                                continue
                            shared = g.intersection(lots_er).area if not lots_er.is_empty else 0.0
                            if mat == "calcada":
                                stats["sobreposicao_calcada_lote_m2"] += shared
                            elif mat == "asfalto":
                                stats["sobreposicao_asfalto_lote_m2"] += shared
                            band_polys.append((g, mat, nome))
                        rua_rec["bandas"].append({
                            "material": mat, "lado": "esq" if lado < 0 else "dir",
                            "pts": [[round(float(x), 2), round(float(y), 2), round(float(z), 3)]
                                    for (x, y), z in zip(poly_pts, z_pts)]})
                        stats["bandas"] += 1
                ruas_out.append(rua_rec)

    # sobreposicao entre bandas de ruas DIFERENTES (juncoes=self 1.5)
    _by_mat = {}
    for g, mat, nome in band_polys:
        _by_mat.setdefault(mat, []).append(g)
    juncao_area = 0.0
    juncao_polys = []
    for mat, gs in _by_mat.items():
        if len(gs) < 2:
            continue
        u = unary_union(gs)
        inter = u.intersection(unary_union([g.buffer(0.01) for g in gs]))
        # area contada 2x: soma areas - uniao
        juncao_area += sum(g.area for g in gs) - u.area
    stats["sobreposicao_entre_bandas_m2"] = round(juncao_area, 1)
    stats["sobreposicao_calcada_lote_m2"] = round(stats["sobreposicao_calcada_lote_m2"], 1)
    stats["sobreposicao_asfalto_lote_m2"] = round(stats["sobreposicao_asfalto_lote_m2"], 1)
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_ruas", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "perfis": PERFIS,
               "guia_largura_m": GUIA_LARG, "ruas": ruas_out, "stats": stats},
              open(os.path.join(odir, "ruas_tile.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # preview: bandas coloridas por material
    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for l in lots:
        if l.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in l.exterior.coords], fill=(205, 210, 200), outline=(170, 175, 165))
    cores = {"calcada": (214, 196, 160), "guia": (240, 240, 200), "sarjeta": (150, 170, 190), "asfalto": (70, 72, 80)}
    for g, mat, _n in band_polys:
        if g.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in g.exterior.coords], fill=cores[mat])
    # redesenha lotes por cima: faixa sobre lote e defeito DO CANDIDATO (medido
    # no stats), nao geometria da secao — preview mostra o kit onde ele cabe
    for l in lots:
        if l.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in l.exterior.coords], fill=(205, 210, 200), outline=(170, 175, 165))
    dr.rectangle([8, S - 92, 640, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "SECAO DA RUA por hierarquia — cinza escuro asfalto, azul sarjeta", fill=(30, 30, 30))
    dr.text((16, S - 64), "amarelo claro guia, bege calcada | cinza claro = lotes", fill=(30, 30, 30))
    dr.text((16, S - 44), f"calcada sobre lote {stats['sobreposicao_calcada_lote_m2']} m2 | asfalto sobre lote {stats['sobreposicao_asfalto_lote_m2']} m2", fill=(30, 30, 30))
    dr.text((16, S - 24), f"sobreposicao entre bandas (juncoes 1.5): {stats['sobreposicao_entre_bandas_m2']} m2", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))

    # secoes transversais desenhadas (1 por hierarquia)
    sec = Image.new("RGB", (1000, 340), (255, 255, 255))
    sd = ImageDraw.Draw(sec)
    _y0 = 30
    for tipo in ("Avenida", "Rua", "Travessa"):
        P = PERFIS[tipo]
        half = P["asfalto"] + P["sarjeta"] + GUIA_LARG + P["calcada"]
        esc = 320.0 / half
        cx = 500.0
        prof_pts = []
        # meia-secao direita espelhada: desenha perfil completo -half..half
        for lado in (-1, 1):
            seq = [(0.0, 0.06), (P["asfalto"], 0.0), (P["asfalto"] + P["sarjeta"], -0.02),
                   (P["asfalto"] + P["sarjeta"] + GUIA_LARG, 0.15),
                   (half, 0.25)]
            for dd, dz in (seq if lado > 0 else list(reversed(seq))):
                px = cx + lado * dd * esc
                py = _y0 + 90 - dz * 260
                prof_pts.append((px, py))
        sd.line(prof_pts, fill=(40, 40, 40), width=3)
        sd.text((cx - 60, _y0 - 16), f"{tipo}: total {2*half:.1f} m (asfalto {2*P['asfalto']:.1f} + sarjetas + guias + calcadas {P['calcada']:.1f}c)", fill=(40, 40, 40))
        for dd in (P["asfalto"], P["asfalto"] + P["sarjeta"], P["asfalto"] + P["sarjeta"] + GUIA_LARG):
            for lado in (-1, 1):
                px = cx + lado * dd * esc
                sd.line([(px, _y0 + 30), (px, _y0 + 100)], fill=(180, 180, 180))
        _y0 += 110
    sec.save(os.path.join(odir, "secoes.png"))
    print(f"saida: {odir}")


def _z(mat, dist, hc, h_grid, P):
    if mat == "asfalto":
        t = dist / max(P["asfalto"], 1e-6)
        return hc + 0.06 * max(0.0, 1.0 - t * t)
    if mat == "sarjeta":
        return hc - 0.02
    if mat == "guia":
        return hc + 0.15
    return max(h_grid, hc + 0.15)  # calcada: grade (plataforma) com piso no topo da guia


if __name__ == "__main__":
    main()
