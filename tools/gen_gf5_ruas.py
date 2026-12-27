#!/usr/bin/env python3
"""GF5: superficie de ruas/calcadas de UMA celula recortada pelos lotes (UPD-250).

Problema (print circulado do Mestre): as faixas retangulares do bake anterior
invadiam cantos de lote nos encontros diagonais. Aqui a superficie nasce de
buffers com pontas/juntas REDONDAS das linhas de centro do canonico, menos a
uniao dos poligonos dos lotes — invadir lote fica impossivel por construcao.

Uso: python tools/gen_gf5_ruas.py <cx> <cy>
Saida: data/gf5/cell_<cx>_<cy>/ruas.json
  {"asfalto": [[[x,y],[x,y],[x,y]], ...], "calcada": [...], "tracejado": [...]}
  triangulos em coords. da CIDADE (metros); tracejado = faixas 2x0,15 a cada
  6 m so em avenidas, filtradas pelo asfalto final.
Larguras de desenho: Avenida 14 m / Estrada 10 m / Rua 9 m (+ calcada 2 m/lado);
onde a reserva real e menor, o recorte pelo lote vence (rua estreita, nunca invade).
"""
import json
import math
import os
import sys

from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import triangulate, unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")


def clip_rect(cx, cy, m=6.0):
    return box(cx * 50 - m, cy * 50 - m, (cx + 1) * 50 + m, (cy + 1) * 50 + m)


def tris_of(poly, cell_rect):
    """Triangula o poligono: Delaunay dos pontos da borda + grade interna de
    2 m (a uniao absorveria os pontos internos — por isso o conjunto vai
    direto ao triangulate, filtrado pelo centróide dentro do poligono)."""
    if poly.is_empty:
        return []
    from shapely.geometry import Point

    pts = []
    for ring in [poly.exterior] + list(poly.interiors):
        dense = ring.segmentize(1.0)  # UPD-250: borda densa fecha os vaos da triangulacao
        pts += [(float(x), float(y)) for x, y in dense.coords]
    minx, miny, maxx, maxy = poly.bounds
    gx = minx + 0.75
    while gx < maxx:
        gy = miny + 0.75
        while gy < maxy:
            if poly.covers(Point(gx, gy)):
                pts.append((gx, gy))
            gy += 1.5
        gx += 1.5
    out = []
    for t in triangulate(MultiPoint(pts)):
        if poly.covers(t.centroid):
            xs, ys = t.exterior.xy
            coords = [(round(float(xs[i]), 3), round(float(ys[i]), 3)) for i in range(3)]
            out.append(coords)
    return out


def main():
    cx, cy = int(sys.argv[1]), int(sys.argv[2])
    d = json.load(open(CANON, encoding="utf-8"))
    malha = d["malha_urbana_citygen"]
    rect = clip_rect(cx, cy)
    lots = []
    for l in malha["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(rect):
            lots.append(p)
    lots_u = unary_union(lots) if lots else Polygon()

    asf_bufs, wide_bufs, avenidas = [], [], []
    for rua in malha.get("ruas", []):
        nome = rua.get("nome", "")
        larg = 14.0 if nome.startswith(("Avenida", "Av.")) else (10.0 if nome.startswith("Estrada") else 9.0)
        for tr in rua.get("trechos", []):
            if len(tr) < 2:
                continue
            seg = LineString(tr)
            if not seg.intersects(rect):
                continue
            asf_bufs.append(seg.buffer(larg / 2.0, cap_style=1, join_style=1))
            wide_bufs.append(seg.buffer(larg / 2.0 + 2.0, cap_style=1, join_style=1))
            if larg >= 14.0:
                avenidas.append(seg)
    asf = unary_union(asf_bufs).intersection(rect).difference(lots_u) if asf_bufs else Polygon()
    wide = unary_union(wide_bufs).intersection(rect).difference(lots_u) if wide_bufs else Polygon()
    # calcada = anel entre o buffer total e o buffer do asfalto (desenho), sem lotes
    asf_design = unary_union(asf_bufs).intersection(rect) if asf_bufs else Polygon()
    calc = wide.difference(asf_design)

    out = {"asfalto": [], "calcada": [], "tracejado": []}
    for poly in (asf.geoms if hasattr(asf, "geoms") else [asf]):
        out["asfalto"] += tris_of(poly, rect)
    for poly in (calc.geoms if hasattr(calc, "geoms") else [calc]):
        out["calcada"] += tris_of(poly, rect)
    # tracejado: dashes filtrados pelo asfalto final
    for seg in avenidas:
        s = seg.intersection(rect)
        if s.is_empty or s.length < 4:
            continue
        segs = list(s.geoms) if hasattr(s, "geoms") else [s]
        for g in segs:
            if g.geom_type != "LineString":
                continue
            L = g.length
            t = 1.0
            while t + 2.0 <= L:
                p0 = g.interpolate(t)
                p1 = g.interpolate(t + 2.0)
                from shapely.geometry import Point  # noqa
                mid = g.interpolate(t + 1.0)
                if asf.covers(mid):
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    n = math.hypot(dx, dy) or 1.0
                    px, py = -dy / n * 0.075, dx / n * 0.075
                    q = [(p0.x + px, p0.y + py), (p0.x - px, p0.y - py), (p1.x - px, p1.y - py), (p1.x + px, p1.y + py)]
                    out["tracejado"] += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
                t += 6.0
    out_j = {k: [[list(p) for p in tri] for tri in v] for k, v in out.items()}
    odir = os.path.join(ROOT, "data", "gf5", f"cell_{cx:02d}_{cy:02d}")
    os.makedirs(odir, exist_ok=True)
    with open(os.path.join(odir, "ruas.json"), "w", encoding="utf-8") as f:
        json.dump(out_j, f)
    print(f"RUAS {cx},{cy} asfalto={len(out['asfalto'])} calcada={len(out['calcada'])} tracejado={len(out['tracejado'])} tris")


if __name__ == "__main__":
    main()
