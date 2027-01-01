#!/usr/bin/env python3
"""Fatias a planta ATUAL de Tapera (CityGenMapPlan, data/mapa_city) num pacote
unico para o tile_populator.gd (1R.4/UPD-413): grafo de ruas da etapa 9
(arestas com pts fieis, divididas nos vertices), lotes nomeados da etapa
9.5 (poligono recortado, frente real gravada), grade DEM 5 m do relevo
atual. Coordenadas locais do tile (Godot: X leste, Z = oy - y).

Fonte antiga (citygen_spike) foi apagada na UPD-412 — este gerador le
somente o formato novo. Uso:
  python tools/gen_tile_package.py [--origin 1500 1500] [--size 250]
"""
import argparse
import json
import math
import os
import statistics

import numpy as np
from shapely.geometry import LineString, Polygon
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


CLASSE_VIA = {
    "avenida_comum": "Avenida", "avenida_especial": "Avenida",
    "rua_interna": "Rua", "faixa_fileira": "Rua", "perimetro": "Rua",
    "travessa": "Travessa",
}
TIPO_LOTE = {"residencial": "casa", "residencial_denso": "casa",
             "comercial": "comercio_pequeno"}


def slice_pixels(ox, oy, size, mg, out_root):
    """Fatia o mapa de pixels 1 m (etapa 10) do quadrante expandido:
    classes (u8), altura em metros (f32), lote_id/trecho_id (u16) crus +
    meta.json — a autoridade de ocupacao do populator pixel-primeiro."""
    from PIL import Image
    pxdir = os.path.join(ROOT, "data", "mapa_city", "pixel_map_1m")
    legenda = json.load(open(os.path.join(pxdir, "legenda.json"), encoding="utf-8"))
    w = int(round(size + 2 * mg))
    x0 = int(round(ox - mg))
    ytop = int(round(oy + size + mg))          # y canonico do topo (norte)
    row0 = 5000 - ytop                          # linha 0 = norte
    box = (x0, row0, x0 + w, row0 + w)
    classes = np.array(Image.open(os.path.join(pxdir, "mapa_classes_1m.png")).crop(box))
    alt16 = np.array(Image.open(os.path.join(pxdir, "mapa_altura_1m_16bit.png")).crop(box))
    height = alt16.astype(np.float32) / 100.0 + float(legenda["altura_min_m"])
    lote = np.array(Image.open(os.path.join(pxdir, "lote_id_1m_16bit.png")).crop(box))
    trecho = np.array(Image.open(os.path.join(pxdir, "trecho_id_1m_16bit.png")).crop(box))
    odir = os.path.join(out_root, "pixel")
    os.makedirs(odir, exist_ok=True)
    classes.astype(np.uint8).tofile(os.path.join(odir, "classes_u8.bin"))
    height.astype("<f4").tofile(os.path.join(odir, "height_f32.bin"))
    lote.astype("<u2").tofile(os.path.join(odir, "lote_u16.bin"))
    trecho.astype("<u2").tofile(os.path.join(odir, "trecho_u16.bin"))
    counts = {}
    names = {int(k): v["nome"] for k, v in legenda["classes"].items()}
    for cid, n in zip(*np.unique(classes, return_counts=True)):
        counts[names.get(int(cid), str(cid))] = int(n)
    meta = {"largura": w, "altura": w, "origem_tile": [ox, oy], "margem_m": mg,
            "x0_canonico": x0, "y_topo_canonico": ytop,
            "linha0": "norte (row 0 = y_topo_canonico-1..y_topo_canonico)",
            "classes": {str(k): v for k, v in names.items()},
            "contagem_px": counts,
            "arquivos": {"classes": "classes_u8.bin", "altura_m": "height_f32.bin",
                         "lote_id": "lote_u16.bin", "trecho_id": "trecho_u16.bin"}}
    with open(os.path.join(odir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(f"pixel slice: {w}x{w} em {odir}; classes: {counts}")
    return counts


def main():
    ap = argparse.ArgumentParser(description="pacote do tile da planta atual (CityGenMapPlan)")
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "streets.json"))
    ap.add_argument("--lots", default=os.path.join(
        ROOT, "data", "mapa_city", "nomeacao", "lotes_nomeados.json"))
    ap.add_argument("--dem", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1500, 1500])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--margin", type=float, default=25.0)
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "tapera_atual", "package.json"))
    args = ap.parse_args()
    ox, oy = args.origin
    size, mg = args.size, args.margin
    rect = Polygon([(ox - mg, oy - mg), (ox + size + mg, oy - mg),
                    (ox + size + mg, oy + size + mg), (ox - mg, oy + size + mg)])
    dem = np.load(args.dem).astype(np.float32)
    streets = json.load(open(args.streets, encoding="utf-8"))
    lots_named = json.load(open(args.lots, encoding="utf-8"))
    grafo = streets["grafo"]

    def G(x, y):
        return [round(float(x - ox), 2), round(float(oy - y), 2)]

    # ---- lotes nomeados (etapa 9.5) recortados ao tile expandido ----
    lots_all, lots_poly = [], []
    rua_nome_lote = {}
    for lot in lots_named:
        poly = Polygon([(float(p[0]), float(p[1])) for p in lot["pts"]])
        if not poly.is_valid:
            poly = poly.buffer(0)
        if isinstance(poly, Polygon) and not poly.is_empty and poly.intersects(rect):
            lots_all.append(lot)
            lots_poly.append(poly)
            if lot.get("rua_nome"):
                rua_nome_lote[lot["id"]] = lot["rua_nome"]
    tree = STRtree(lots_poly) if lots_poly else None

    # nome da via por aresta (primeiro lote de frente nomeado)
    edge_nome = {}
    for e in grafo["arestas"]:
        for lid in e.get("lotes_frente", []):
            if lid in rua_nome_lote:
                edge_nome[e["id"]] = rua_nome_lote[lid]
                break

    # ---- nos/arestas: arestas divididas nos pts fiéis (curvas viram cadeias) ----
    nodes = {}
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

    edges = []
    seen_seg = set()
    for e in grafo["arestas"]:
        line = LineString([(float(p[0]), float(p[1])) for p in e["pts"]])
        if not line.intersects(rect):
            continue
        clipped = line.intersection(rect)
        subs = [clipped] if isinstance(clipped, LineString) else \
            [g for g in getattr(clipped, "geoms", []) if isinstance(g, LineString)]
        classe = CLASSE_VIA.get(e.get("classe", ""), "Rua")
        for sub in subs:
            coords = list(sub.coords)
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
                              "class_via": classe,
                              "nome": edge_nome.get(e["id"], ""),
                              "face_left": "", "face_right": "",
                              "urban_a": True, "urban_b": True})

    # faces laterais por sub-aresta (lote a <=3 m, lado pelo sinal do produto vetorial)
    if tree is not None:
        for e in edges:
            ax, ay = nodes[e["a"]]
            bx, by = nodes[e["b"]]
            dx, dy = bx - ax, by - ay
            seg = LineString([(ax, ay), (bx, by)])
            best = {"left": (1e18, ""), "right": (1e18, "")}
            for idx in tree.query(seg.buffer(3.0)):
                lot = lots_all[int(idx)]
                poly = lots_poly[int(idx)]
                cx, cy = poly.centroid.x, poly.centroid.y
                side = "left" if dx * (cy - ay) - dy * (cx - ax) > 0 else "right"
                d = float(poly.distance(seg))
                if d < best[side][0]:
                    best[side] = (d, str(lot["id"]))
            e["face_left"], e["face_right"] = best["left"][1], best["right"][1]

    # ---- faces = lotes (poligono recortado + frente gravada da etapa 9.5) ----
    faces = []
    for lot, poly in zip(lots_all, lots_poly):
        clipped = poly.intersection(rect)
        cpolys = [clipped] if isinstance(clipped, Polygon) else \
            [g for g in getattr(clipped, "geoms", []) if isinstance(g, Polygon)]
        cp = max(cpolys, key=lambda g: g.area) if cpolys else poly
        cminx, cminy, cmaxx, cmaxy = cp.bounds
        samples = [dem_at(dem, poly.centroid.x, poly.centroid.y)]
        for fx, fy in ((cminx, cminy), (cmaxx, cminy), (cminx, cmaxy), (cmaxx, cmaxy)):
            samples.append(dem_at(dem, fx, fy))
        coords = list(poly.exterior.coords)
        for i in range(0, len(coords) - 1, 4):
            samples.append(dem_at(dem, coords[i][0], coords[i][1]))
        front = None
        fp = lot.get("frente_pts") or []
        if len(fp) >= 2:
            front = [G(fp[0][0], fp[0][1]), G(fp[-1][0], fp[-1][1])]
        faces.append({
            "id": str(lot["id"]),
            "rect": [round(cminx - ox, 2), round(oy - cmaxy, 2),
                     round(cmaxx - ox, 2), round(oy - cminy, 2)],
            "poly": [G(px, py) for px, py in cp.exterior.coords],
            "samples_y": [round(float(s), 2) for s in samples],
            "tipo": TIPO_LOTE.get(lot.get("schema", ""), lot.get("schema", "")),
            "schema": lot.get("schema", ""),
            "area_m2": lot.get("area_m2"),
            "numero": lot.get("numero"),
            "endereco": lot.get("endereco"),
            "bairro": lot.get("bairro_nome"),
            "front": front,
        })

    # ---- grade DEM 5 m sobre o tile expandido ----
    step = 5.0
    gy1 = oy + size + mg
    nx = int(round((size + 2 * mg) / step)) + 1
    grid = []
    for j in range(nx):
        gy = gy1 - j * step
        grid.append([round(dem_at(dem, ox - mg + i * step, gy), 2) for i in range(nx)])

    nodes_out = {nid: [round(x - ox, 2), round(dem_at(dem, x, y), 2), round(oy - y, 2)]
                 for nid, (x, y) in nodes.items()}
    pkg = {
        "tile": {"origem": [ox, oy], "tamanho": size, "margem": mg,
                 "fonte": "CityGenMapPlan atual (data/mapa_city: streets.json etapa 9 + lotes_nomeados etapa 9.5 + DEM atual)",
                 "seed": streets.get("seed")},
        "nodes": nodes_out, "edges": edges, "faces": faces,
        "water": [], "water_half_width_m": 6.0,
        "dem_grid": {"step": step, "nx": nx, "x0": -mg, "z0": -(size + mg), "values": grid},
        "spots": [],
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    slice_pixels(ox, oy, size, mg, os.path.dirname(args.out))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(pkg, f, ensure_ascii=False)
    hs = [dem_at(dem, f["rect"][0] + ox, oy - f["rect"][1]) for f in faces]
    print(f"pacote: nos={len(nodes_out)} arestas={len(edges)} faces={len(faces)} "
          f"spots=0 grid={nx}x{nx}")
    print(f"saida: {args.out} ({os.path.getsize(args.out)} bytes)")
    if hs:
        print(f"DEM spans faces: {min(hs):.1f}..{max(hs):.1f} m; mediana amostras "
              f"{statistics.median([s for f in faces for s in f['samples_y']]):.1f} m")


if __name__ == "__main__":
    main()
