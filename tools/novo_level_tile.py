#!/usr/bin/env python3
"""Novo Level Designer (UPD-275): extracao do grafo viario de UM tile de
250 m a partir do canonico aprovado. Etapa 1.1 do checklist dedicado.

Uso: python tools/novo_level_tile.py [--origin 1450 4100] [--size 250]
Saida: temp_assets/novo_level/tile_<ox>_<oy>/graph.json + preview.png
  - nos/graus e pontas mortas do grafo (uniao nodeada das ruas);
  - faces (quarteiroes candidatos) por polygonize, so centroid dentro do tile;
  - lotes do canonico no tile, overlaps entre lotes e rua-dentro-de-lote.
Nada disto altera o canonico: e diagnostico + fundacao do gerador novo.
"""
import argparse
import json
import os
from collections import Counter

from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--margin", type=float, default=40.0)
    a = ap.parse_args()
    ox, oy = a.origin
    rect = box(ox, oy, ox + a.size, oy + a.size)
    ctx = rect.buffer(a.margin)

    d = json.load(open(CANON, encoding="utf-8"))
    malha = d["malha_urbana_citygen"]

    segs = []  # (LineString clipado no contexto, nome da rua)
    for r in malha.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) < 2:
                continue
            ls = LineString([(float(p[0]), float(p[1])) for p in tr])
            inter = ls.intersection(ctx)
            if inter.is_empty:
                continue
            parts = list(inter.geoms) if hasattr(inter, "geoms") else [inter]
            for p in parts:
                if p.geom_type == "LineString" and p.length > 0.5:
                    segs.append((p, r.get("nome", "")))

    noded = unary_union([s for s, _ in segs])
    lines = list(noded.geoms) if hasattr(noded, "geoms") else [noded]
    lines = [g for g in lines if g.geom_type == "LineString"]

    grau = Counter()
    for g in lines:
        cs = list(g.coords)
        grau[(round(cs[0][0]), round(cs[0][1]))] += 1
        grau[(round(cs[-1][0]), round(cs[-1][1]))] += 1
    nos = len(grau)
    juncoes = sum(1 for v in grau.values() if v >= 3)
    pontas = [(x, y) for (x, y), v in grau.items() if v == 1
              and ox <= x <= ox + a.size and oy <= y <= oy + a.size]

    faces = []
    for f in polygonize(unary_union(lines)):
        c = f.centroid
        if rect.covers(c) and f.area > 80.0:
            faces.append(f)

    lots = []
    for l in malha["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(rect):
            lots.append((l, p))
    tree = STRtree([p for _, p in lots])
    overlaps = 0
    for i, (_l, p) in enumerate(lots):
        for j in tree.query(p):
            if j > i and p.intersection(lots[j][1]).area > 1.0:
                overlaps += 1
    lots_u = unary_union([p for _, p in lots]) if lots else Polygon()
    rua_em_lote = 0.0
    for s, _n in segs:
        inside = s.intersection(lots_u)
        if not inside.is_empty:
            rua_em_lote += inside.length

    out = {
        "tile": {"origem": [ox, oy], "tamanho": a.size},
        "grafo": {
            "segmentos_nodeados": len(lines),
            "nos": nos,
            "juncoes_grau>=3": juncoes,
            "pontas_mortas_no_tile": len(pontas),
            "pontas": pontas[:40],
        },
        "faces_quarteirao": [
            {"area_m2": round(f.area, 1),
             "centroide": [round(f.centroid.x, 1), round(f.centroid.y, 1)]}
            for f in sorted(faces, key=lambda f: -f.area)
        ],
        "lotes_no_tile": len(lots),
        "lotes_sobrepostos_pares": overlaps,
        "rua_dentro_de_lote_m": round(rua_em_lote, 1),
        "tipos_lote": dict(Counter(l.get("tipo_lote", "?") for l, _ in lots)),
    }
    odir = os.path.join(ROOT, "temp_assets", "novo_level", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    with open(os.path.join(odir, "graph.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    # preview: lotes claros, ruas escuras, faces verdes, pontas vermelhas
    try:
        from PIL import Image, ImageDraw
        S = 1000
        img = Image.new("RGB", (S, S), (235, 235, 230))
        dr = ImageDraw.Draw(img)

        def XY(x, y):
            return ((x - ox) / a.size * S, S - (y - oy) / a.size * S)

        for _l, p in lots:
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=(205, 210, 200), outline=(150, 155, 145))
        for f in faces:
            dr.polygon([XY(x, y) for x, y in f.exterior.coords], outline=(30, 160, 60), width=3)
        for g in lines:
            dr.line([XY(x, y) for x, y in g.coords], fill=(60, 60, 60), width=2)
        for (x, y) in pontas:
            px, py = XY(x, y)
            dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(220, 30, 30))
        img.save(os.path.join(odir, "preview.png"))
    except Exception as e:
        print("preview falhou:", e)

    print(json.dumps(out, ensure_ascii=False, indent=2)[:1800])
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
