#!/usr/bin/env python3
"""Fatias a planta oficial de Tapera (canonico promovido, UPD-298) num
pacote unico para o tile_populator.gd (1R.4): nos/arestas do grafo
viario nodeado, faces=lotes com amostras de DEM, frentes de lote,
corpos de agua, grade DEM 5 m e spots — tudo em coordenadas locais
do tile (Godot: X leste, Z = oy - y, ou seja, norte = -Z).

Uso: python tools/gen_tile_package.py [--origin 1450 4100] [--size 250]
"""
import argparse
import json
import math
import os
import statistics

import numpy as np
from shapely.geometry import LineString, Polygon, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dem_at(dem, x, y, size=5000.0, cell=10.0):
    """Amostra bilinear do DEM 10 m (linha 0 = norte)."""
    fx = min(max(x / cell - 0.5, 0.0), dem.shape[1] - 1.001)
    fy = min(max((size - y) / cell - 0.5, 0.0), dem.shape[0] - 1.001)
    x0, y0 = int(fx), int(fy)
    tx, ty = fx - x0, fy - y0
    v = (dem[y0, x0] * (1 - tx) * (1 - ty) + dem[y0, x0 + 1] * tx * (1 - ty)
         + dem[y0 + 1, x0] * (1 - tx) * ty + dem[y0 + 1, x0 + 1] * tx * ty)
    return float(v)


def main():
    ap = argparse.ArgumentParser(description="pacote do tile da planta oficial (1R.4)")
    # UPD-412: a fonte antiga (citygen_spike, mapa-city.json) foi APAGADA a
    # pedido do Mestre — o adaptador p/ o CityGenMapPlan atual (data/rerun2)
    # e trabalho futuro, sob nova ordem. Sem --malha explicito o gerador
    # para com mensagem clara em vez de ler mapa velho por acidente.
    ap.add_argument("--malha", default="")
    ap.add_argument("--dem", default=os.path.join(ROOT, "data", "rerun2", "terrain_tapera_altura.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--margin", type=float, default=25.0)
    ap.add_argument("--spots", default=os.path.join(
        ROOT, "data", "tapera_atual", "spots_tile.json"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "tapera_atual", "package.json"))
    args = ap.parse_args()
    if not args.malha or not os.path.exists(args.malha):
        raise SystemExit(
            "ERRO: --malha nao encontrado (" + (args.malha or "vazio") + "). "
            "Os mapas antigos foram apagados (UPD-412); falta o adaptador "
            "para a planta do CityGenMapPlan atual — aguardando ordem do Mestre.")
    ox, oy = args.origin
    size, mg = args.size, args.margin
    rect = Polygon([(ox - mg, oy - mg), (ox + size + mg, oy - mg),
                    (ox + size + mg, oy + size + mg), (ox - mg, oy + size + mg)])
    dem = np.load(args.dem).astype(np.float32)
    malha = json.load(open(args.malha, encoding="utf-8"))

    def G(x, y):
        return [round(float(x - ox), 2), round(float(oy - y), 2)]

    # ---- lotes/faces ----
    lots_all = []
    lots_poly = []
    for lot in malha.get("lotes", []):
        poly = Polygon(lot["poligono"])
        if not poly.is_valid:
            poly = poly.buffer(0)
        if isinstance(poly, Polygon) and not poly.is_empty and poly.intersects(rect):
            lots_all.append(lot)
            lots_poly.append(poly)
    tree = STRtree(lots_poly) if lots_poly else None

    def class_via(nome):
        n = (nome or "").lower()
        if n.startswith("avenida"):
            return "Avenida"
        if "travessa" in n or "viela" in n or "beco" in n:
            return "Travessa"
        return "Rua"

    # ---- nos/arestas (cluster de pontas <=2 m) ----
    nodes = {}          # id -> (x, y) canonico
    cellmap = {}

    def node_id(x, y):
        key = (int(round(x / 2.0)), int(round(y / 2.0)))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for nid in cellmap.get((key[0] + dx, key[1] + dy), []):
                    nx, ny = nodes[nid]
                    if math.hypot(nx - x, ny - y) <= 2.0:
                        return nid
        nid = f"n{len(nodes)}"
        nodes[nid] = (x, y)
        cellmap.setdefault(key, []).append(nid)
        return nid

    # noding: uniao das linhas quebra nos cruzamentos no meio do segmento
    from shapely.ops import unary_union as _uu
    _raw_lines = []
    _line_cls = []
    for rua in malha.get("ruas", []):
        for trecho in rua.get("trechos", []):
            pts = [(float(p[0]), float(p[1])) for p in trecho]
            if len(pts) >= 2:
                _raw_lines.append(LineString(pts))
                _line_cls.append(class_via(rua.get("nome", "")))
    _noded = _uu(_raw_lines).intersection(rect.buffer(30.0))
    _subs = [g for g in getattr(_noded, "geoms", []) if isinstance(g, LineString)] \
        if not isinstance(_noded, LineString) else [_noded]
    edges = []
    seen_seg = set()
    for sub in _subs:
        if sub.length < 2.0:
            continue
        coords = list(sub.coords)
        classe = "Rua"
        _mid = sub.interpolate(0.5)
        _best = (1e18, "Rua")
        for _rl, _cl in zip(_raw_lines, _line_cls):
            _d = _rl.distance(_mid)
            if _d < _best[0]:
                _best = (_d, _cl)
        classe = _best[1] if _best[0] < 25.0 else "Rua"
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            if math.hypot(x2 - x1, y2 - y1) < 2.0:
                continue
            na, nb = node_id(x1, y1), node_id(x2, y2)
            if na == nb:
                continue
            key = tuple(sorted((na, nb)))
            if key in seen_seg:
                continue
            seen_seg.add(key)
            edges.append({"id": f"e{len(edges)}", "a": na, "b": nb,
                          "class_via": classe, "nome": "",
                          "face_left": "", "face_right": "",
                          "urban_a": True, "urban_b": True})

    # faces laterais por aresta (lote a <=2.5 m, lado pelo sinal do produto vetorial)
    if tree is not None:
        for e in edges:
            ax, ay = nodes[e["a"]]
            bx, by = nodes[e["b"]]
            dx, dy = bx - ax, by - ay
            seg = LineString([(ax, ay), (bx, by)])
            best = {"left": (1e18, ""), "right": (1e18, "")}
            for idx in tree.query(seg.buffer(2.5)):
                lot = lots_all[int(idx)]
                poly = lots_poly[int(idx)]
                cx, cy = poly.centroid.x, poly.centroid.y
                cross = dx * (cy - ay) - dy * (cx - ax)
                side = "left" if cross > 0 else "right"
                d = float(poly.distance(seg))
                if d < best[side][0]:
                    best[side] = (d, str(lot["id"]))
            e["face_left"], e["face_right"] = best["left"][1], best["right"][1]

    # frente do lote: aresta mais longa do poligono a <=3 m de algum segmento de rua
    segs_all = []
    for rua in malha.get("ruas", []):
        for trecho in rua.get("trechos", []):
            pts = [(float(p[0]), float(p[1])) for p in trecho]
            for a, b in zip(pts, pts[1:]):
                segs_all.append(LineString([a, b]))
    seg_tree = STRtree(segs_all) if segs_all else None

    faces = []
    for lot, poly in zip(lots_all, lots_poly):
        minx, miny, maxx, maxy = poly.bounds
        samples = [dem_at(dem, poly.centroid.x, poly.centroid.y)]
        for fx, fy in ((minx, miny), (maxx, miny), (minx, maxy), (maxx, maxy)):
            samples.append(dem_at(dem, fx, fy))
        coords = list(poly.exterior.coords)
        for i in range(0, len(coords) - 1, 4):
            samples.append(dem_at(dem, coords[i][0], coords[i][1]))
        front = None
        if seg_tree is not None:
            best = (-1.0, None)
            cl = list(poly.exterior.coords)
            for i in range(len(cl) - 1):
                a, b = cl[i], cl[i + 1]
                el = LineString([a, b])
                if el.length <= 0:
                    continue
                mid = el.interpolate(0.5)
                near = False
                for si in seg_tree.query(mid.buffer(3.0)):
                    if segs_all[int(si)].distance(mid) <= 3.0:
                        near = True
                        break
                if near and el.length > best[0]:
                    best = (el.length, (a, b))
            if best[1] is not None:
                front = [G(best[1][0][0], best[1][0][1]), G(best[1][1][0], best[1][1][1])]
        # poligono recortado ao tile expandido: rect/poligono gigantes de
        # lote parcial viram slab do tamanho do tile no populator
        clipped = poly.intersection(rect)
        cpolys = [clipped] if isinstance(clipped, Polygon) else \
            [g for g in getattr(clipped, "geoms", []) if isinstance(g, Polygon)]
        if cpolys:
            cp = max(cpolys, key=lambda g: g.area)
            cminx, cminy, cmaxx, cmaxy = cp.bounds
            poly_local = [G(px, py) for px, py in cp.exterior.coords]
        else:
            cminx, cminy, cmaxx, cmaxy = minx, miny, maxx, maxy
            poly_local = []
        faces.append({
            "id": str(lot["id"]),
            "rect": [round(cminx - ox, 2), round(oy - cmaxy, 2),
                     round(cmaxx - ox, 2), round(oy - cminy, 2)],
            "poly": poly_local,
            "samples_y": [round(float(s), 2) for s in samples],
            "tipo": lot.get("tipo_lote", ""),
            "area_m2": lot.get("area_m2"),
            "numero": lot.get("numero"),
            "front": front,
        })

    # ---- agua (cursos + lagos) recortada ao tile expandido ----
    water = []
    ca = malha.get("corpos_agua", {}) or {}
    for curso in ca.get("cursos", []) or []:
        line = LineString([(float(p[0]), float(p[1])) for p in curso])
        inter = line.intersection(rect)
        subs = [inter] if isinstance(inter, LineString) else \
            [g for g in getattr(inter, "geoms", []) if isinstance(g, LineString)]
        for sub in subs:
            pts = list(sub.coords)
            for a, b in zip(pts, pts[1:]):
                water.append([G(a[0], a[1]) + [0.0], G(b[0], b[1]) + [0.0]])
    for lago in ca.get("lagos", []) or []:
        poly = Polygon([(float(p[0]), float(p[1])) for p in lago])
        if not poly.is_valid:
            poly = poly.buffer(0)
        inter = poly.intersection(rect)
        polys = [inter] if isinstance(inter, Polygon) else \
            [g for g in getattr(inter, "geoms", []) if isinstance(g, Polygon)]
        for pp in polys:
            ring = list(pp.exterior.coords)
            for a, b in zip(ring, ring[1:]):
                water.append([G(a[0], a[1]) + [0.0], G(b[0], b[1]) + [0.0]])

    # ---- grade DEM 5 m sobre o tile expandido ----
    step = 5.0
    gx0, gy1 = ox - mg, oy + size + mg
    nx = int(round((size + 2 * mg) / step)) + 1
    grid = []
    for j in range(nx):
        gy = gy1 - j * step
        row = [round(dem_at(dem, ox - mg + i * step, gy), 2) for i in range(nx)]
        grid.append(row)

    # ---- spots (reusa o inventario 1.8 quando existe) ----
    spots = []
    if os.path.exists(args.spots):
        try:
            sd = json.load(open(args.spots, encoding="utf-8"))
            for s in sd.get("spots", []):
                x, y = float(s["xy"][0]), float(s["xy"][1])
                if ox - mg <= x <= ox + size + mg and oy - mg <= y <= oy + size + mg:
                    spots.append({"tipo": s.get("tipo", ""), "x": round(x - ox, 2),
                                  "z": round(oy - y, 2), "yaw_deg": float(s.get("yaw_deg", 0.0))})
        except Exception as e:
            print(f"spots ignorados: {e}")

    nodes_out = {}
    for nid, (x, y) in nodes.items():
        nodes_out[nid] = [round(x - ox, 2), round(dem_at(dem, x, y), 2), round(oy - y, 2)]
    pkg = {
        "tile": {"origem": [ox, oy], "tamanho": size, "margem": mg,
                 "fonte": os.path.relpath(args.malha, ROOT)},
        "nodes": nodes_out, "edges": edges, "faces": faces,
        "water": water, "water_half_width_m": 6.0,
        # linha 0 da grade = margem NORTE (z=-(size+mg)); coluna 0 = x=-mg
        "dem_grid": {"step": step, "nx": nx, "x0": -mg, "z0": -(size + mg), "values": grid},
        "spots": spots,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(pkg, f, ensure_ascii=False)
    hs = [dem_at(dem, f["rect"][0] + ox, oy - f["rect"][1]) for f in faces[:5]]
    print(f"pacote: nos={len(nodes_out)} arestas={len(edges)} faces={len(faces)} "
          f"agua_seg={len(water)} spots={len(spots)} grid={nx}x{nx}")
    print(f"saida: {args.out} ({os.path.getsize(args.out)} bytes)")
    print(f"amostras DEM (5 primeiras faces, canto NO): {[round(h,1) for h in hs]}")


if __name__ == "__main__":
    main()
