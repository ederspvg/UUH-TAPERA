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


def _chains(trechos):
    """Monta cadeias ordenadas dos trechos (pares que compartilham extremos).
    Retorna None se houver ramificacao (grau > 2) — o chamador cai p/ trecho a trecho."""
    edges = []
    adj = {}
    for tr in trechos:
        if len(tr) < 2:
            continue
        a = (float(tr[0][0]), float(tr[0][1]))
        b = (float(tr[1][0]), float(tr[1][1]))
        if a == b:
            continue
        i = len(edges)
        edges.append((a, b))
        adj.setdefault(a, []).append(i)
        adj.setdefault(b, []).append(i)
    if any(len(v) > 2 for v in adj.values()):
        return None
    used = [False] * len(edges)
    chains = []
    starts = [p for p, v in adj.items() if len(v) == 1]
    order = starts + [p for p in adj if p not in starts]
    for s in order:
        for ei in adj[s]:
            if used[ei]:
                continue
            a, b = edges[ei]
            used[ei] = True
            chain = [a, b] if s == a else [b, a]
            # estende p/ frente
            while True:
                nxt = None
                for ej in adj.get(chain[-1], []):
                    if not used[ej]:
                        nxt = ej
                        break
                if nxt is None:
                    break
                used[nxt] = True
                x, y = edges[nxt]
                chain.append(y if chain[-1] == x else x)
            chains.append(chain)
    return chains


def _chaikin(pts, iters=2, sharp_deg=60.0):
    """Suaviza a polilinha (Chaikin) REINSERINDO os vertices bruscos originais
    (deflexao > sharp_deg) — curva suave fica suave, curva brusca fica brusca."""
    import math as _m

    def _sharp(p, a, b):
        v1 = (p[0] - a[0], p[1] - a[1])
        v2 = (b[0] - p[0], b[1] - p[1])
        n1 = _m.hypot(*v1)
        n2 = _m.hypot(*v2)
        if n1 < 1e-9 or n2 < 1e-9:
            return False
        cosang = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
        return _m.degrees(_m.acos(cosang)) > sharp_deg

    sharp = [pts[i] for i in range(1, len(pts) - 1) if _sharp(pts[i], pts[i - 1], pts[i + 1])]
    cur = list(pts)
    for _ in range(iters):
        out = [cur[0]]
        for i in range(len(cur) - 1):
            p, q = cur[i], cur[i + 1]
            out.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
            out.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
        out.append(cur[-1])
        cur = out
    for sp in sharp:
        best = None
        for i in range(len(cur) - 1):
            a, b = cur[i], cur[i + 1]
            abx, aby = b[0] - a[0], b[1] - a[1]
            L2 = abx * abx + aby * aby
            t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((sp[0] - a[0]) * abx + (sp[1] - a[1]) * aby) / L2))
            px, py = a[0] + t * abx, a[1] + t * aby
            d2 = (sp[0] - px) ** 2 + (sp[1] - py) ** 2
            if best is None or d2 < best[0]:
                best = (d2, i)
        if best is not None and all(abs(sp[0] - q[0]) > 0.01 or abs(sp[1] - q[1]) > 0.01 for q in cur):
            cur.insert(best[1] + 1, sp)
    return cur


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
    ctx = clip_rect(cx, cy, 30.0)  # contexto p/ suavizar antes de recortar na celula
    for rua in malha.get("ruas", []):
        nome = rua.get("nome", "")
        larg = 14.0 if nome.startswith(("Avenida", "Av.")) else (10.0 if nome.startswith("Estrada") else 9.0)
        chains = _chains(rua.get("trechos", []))
        lines = []
        if chains:
            for ch in chains:
                ln = LineString(ch).intersection(ctx)
                if ln.is_empty:
                    continue
                parts = list(ln.geoms) if hasattr(ln, "geoms") else [ln]
                for part in parts:
                    if part.geom_type == "LineString" and len(part.coords) >= 2:
                        lines.append(LineString(_chaikin(list(part.coords))))
        else:  # ramificação: trecho a trecho (comportamento anterior)
            for tr in rua.get("trechos", []):
                if len(tr) >= 2:
                    lines.append(LineString(tr))
        for ln in lines:
            if not ln.intersects(rect):
                continue
            asf_bufs.append(ln.buffer(larg / 2.0, cap_style=1, join_style=1))
            wide_bufs.append(ln.buffer(larg / 2.0 + 2.0, cap_style=1, join_style=1))
            if larg >= 14.0:
                avenidas.append(ln)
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
