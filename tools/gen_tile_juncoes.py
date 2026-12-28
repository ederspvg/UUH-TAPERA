#!/usr/bin/env python3
"""Etapa 1.5 (UPD-288): JUNCOES como pecas proprias no tile piloto.

Para cada no grau>=3 da rede (malha nova): disco de juncao com raio =
maior meia-largura total das vias participantes x1,15; peca de asfalto =
disco menos as calcadas que o cruzam; cantos de calcada = disco interseccao
calcadas. Substitui a sobreposicao de faixas da 1.4 dentro do disco
(area resolvida medida). Alturas do campo 1.3 (no = grade no centro).
Uso: python tools/gen_tile_juncoes.py [--ruas ruas_tile.json] [--malha ...]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERFIS = {
    "Avenida": {"asfalto": 7.0, "sarjeta": 0.6, "calcada": 3.0},
    "Rua": {"asfalto": 3.5, "sarjeta": 0.5, "calcada": 2.0},
    "Travessa": {"asfalto": 2.0, "sarjeta": 0.4, "calcada": 1.5},
}
GUIA_LARG = 0.25


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--malha", default=os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json"))
    ap.add_argument("--ruas", default=os.path.join(
        ROOT, "temp_assets", "novo_level_ruas", "tile_1450_4100", "ruas_tile.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    size = a.size
    rect = box(ox, oy, ox + size, oy + size)
    for p, oq in ((a.ruas, "ruas_tile.json (etapa 1.4)"), (a.altura, "height_grid.npy (etapa 1.3)")):
        if not os.path.exists(p):
            raise SystemExit(f"falta {oq}: {p}")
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
    dj = json.load(open(a.ruas, encoding="utf-8"))

    band_polys = []  # (poly, material, tipo)
    for rua in dj["ruas"]:
        for b in rua["bandas"]:
            pts = [(float(p[0]), float(p[1])) for p in b["pts"]]
            if len(pts) >= 4:
                poly = Polygon(pts)
                if not poly.is_valid:
                    poly = poly.buffer(0)
                if poly.geom_type == "Polygon" and poly.area > 0.1:
                    band_polys.append((poly, b["material"], rua["tipo"]))
    calcada_u = unary_union([g for g, mt, _ in band_polys if mt == "calcada"]) \
        if any(mt == "calcada" for _, mt, _ in band_polys) else Polygon()
    lots = [Polygon(l["poligono"]).buffer(0) for l in m["lotes"] if Polygon(l["poligono"]).intersects(rect)]

    # nos grau>=3 da rede nodeada no tile
    segs = []
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                inter = ls.intersection(rect.buffer(10))
                for g in (list(inter.geoms) if hasattr(inter, "geoms") else [inter]):
                    if g.geom_type == "LineString" and g.length > 0.5:
                        segs.append(g)
    uni = unary_union(segs) if segs else Polygon()
    nodes = []
    deg = Counter()
    node_lines = [g for g in (list(uni.geoms) if hasattr(uni, "geoms") else [uni]) if g.geom_type == "LineString"]
    for g in node_lines:
        cs = list(g.coords)
        deg[(round(cs[0][0], 1), round(cs[0][1], 1))] += 1
        deg[(round(cs[-1][0], 1), round(cs[-1][1], 1))] += 1
    for (x, y), dv in deg.items():
        if dv >= 3 and ox <= x <= ox + size and oy <= y <= oy + size:
            nodes.append((float(x), float(y)))
    nodes.sort()

    tree_b = STRtree([g for g, _, _ in band_polys]) if band_polys else None
    juncoes = []
    total_resolvida = 0.0
    for (x, y) in nodes:
        pt = Point(x, y)
        tipos = set()
        if tree_b is not None:
            for ti in tree_b.query(pt.buffer(30.0)):
                tipos.add(band_polys[int(ti)][2])
        half = 0.0
        for t in tipos:
            P = PERFIS[t]
            half = max(half, P["asfalto"] + P["sarjeta"] + GUIA_LARG + P["calcada"])
        if half == 0:
            half = PERFIS["Rua"]["asfalto"] + PERFIS["Rua"]["sarjeta"] + GUIA_LARG + PERFIS["Rua"]["calcada"]
        raio = round(half * 1.15, 2)
        disc = pt.buffer(raio, resolution=48)
        calc_disc = disc.intersection(calcada_u) if not calcada_u.is_empty else Polygon()
        asf = disc.difference(calcada_u) if not calcada_u.is_empty else disc
        # sobreposicao resolvida dentro do disco: soma bandas - uniao (recortadas)
        _parts = [g.intersection(disc) for g, _, _ in band_polys if g.intersects(disc)]
        _parts = [g for g in _parts if not g.is_empty]
        resolvida = float(sum(g.area for g in _parts) - unary_union(_parts).area) if _parts else 0.0
        total_resolvida += resolvida
        z_no = grid_h(x, y)

        def poly3d(poly):
            out = []
            for g in (list(poly.geoms) if hasattr(poly, "geoms") else [poly]):
                if g.geom_type == "Polygon" and g.area > 0.1:
                    out.append([[round(float(px), 2), round(float(py), 2), round(grid_h(float(px), float(py)), 3)]
                                for px, py in g.exterior.coords])
            return out

        juncoes.append({
            "centro": [round(x, 1), round(y, 1)], "raio_m": raio,
            "tipos_participantes": sorted(tipos), "z_no_m": round(z_no, 3),
            "asfalto": poly3d(asf), "calcadas_cantos": poly3d(calc_disc),
            "area_asfalto_m2": round(float(asf.area), 1),
            "area_calcadas_cantos_m2": round(float(calc_disc.area), 1),
            "sobreposicao_resolvida_m2": round(resolvida, 1),
        })
    stats = {"juncoes": len(juncoes), "sobreposicao_resolvida_total_m2": round(total_resolvida, 1),
             "sobreposicao_1_4_m2": dj.get("stats", {}).get("sobreposicao_entre_bandas_m2")}
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    for j in juncoes:
        print(f"  juncao {j['centro']} R={j['raio_m']}m tipos={j['tipos_participantes']} "
              f"asfalto={j['area_asfalto_m2']}m2 cantos={j['area_calcadas_cantos_m2']}m2 resolv={j['sobreposicao_resolvida_m2']}m2")

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_juncoes", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "juncoes": juncoes, "stats": stats},
              open(os.path.join(odir, "juncoes_tile.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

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
    for g, mat, _ in band_polys:
        if g.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in g.exterior.coords], fill=cores[mat])
    for l in lots:
        if l.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in l.exterior.coords], fill=(205, 210, 200), outline=(170, 175, 165))
    for j in juncoes:
        for poly in j["asfalto"]:
            dr.polygon([XY(p[0], p[1]) for p in poly], outline=(230, 30, 30), width=3)
        for poly in j["calcadas_cantos"]:
            dr.polygon([XY(p[0], p[1]) for p in poly], outline=(230, 140, 30), width=2)
        cx, cy = XY(j["centro"][0], j["centro"][1])
        dr.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(230, 30, 30))
    dr.rectangle([8, S - 92, 680, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "JUNCOES como pecas proprias: contorno VERMELHO = asfalto da peca", fill=(30, 30, 30))
    dr.text((16, S - 64), "contorno LARANJA = calcadas dos cantos | ponto vermelho = no", fill=(30, 30, 30))
    dr.text((16, S - 44), f"juncoes={len(juncoes)} | sobreposicao resolvida {stats['sobreposicao_resolvida_total_m2']} m2 (era {stats['sobreposicao_1_4_m2']} m2 na 1.4)", fill=(30, 30, 30))
    dr.text((16, S - 24), "sarjeta da juncao: faixa do disco entre asfalto e calcadas (1.5 v1 = asfalto+cantos)", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
