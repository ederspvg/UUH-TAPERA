#!/usr/bin/env python3
"""Etapa 1.12 (UPD-295): fusao por material + orcamento do tile piloto.

Funde (unary_union) as pecas das etapas 1.4 (bandas), 1.5 (juncoes) e 1.11
(footprints/muros) por material; estima triangulos (faixas como strips,
telhados como fan, paredes por segmento x pavimento, terreno em 1 m e 2 m)
e conta superficies/nos/materiais contra os orcamentos da Fase 0
(<=400 mil tris, <=600 nos, <=40 materiais por tile).
Uso: python tools/gen_tile_fusao.py [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union, triangulate
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def polys_de(pts_list):
    out = []
    for pts in pts_list:
        if len(pts) >= 4:
            p = Polygon([(float(q[0]), float(q[1])) for q in pts])
            if not p.is_valid:
                p = p.buffer(0)
            for g in (list(p.geoms) if hasattr(p, "geoms") else [p]):
                if g.geom_type == "Polygon" and g.area > 0.05:
                    out.append(g)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ruas", default=os.path.join(
        ROOT, "temp_assets", "novo_level_ruas", "tile_1450_4100", "ruas_tile.json"))
    ap.add_argument("--juncoes", default=os.path.join(
        ROOT, "temp_assets", "novo_level_juncoes", "tile_1450_4100", "juncoes_tile.json"))
    ap.add_argument("--construcoes", default=os.path.join(
        ROOT, "temp_assets", "novo_level_construcoes", "tile_1450_4100", "construcoes_tile.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    size = a.size
    rect = box(ox, oy, ox + size, oy + size)

    por_material = {}
    tris = {}

    def add(mat, polys, n_tris):
        por_material.setdefault(mat, []).extend(polys)
        tris[mat] = tris.get(mat, 0) + int(n_tris)

    dj = json.load(open(a.ruas, encoding="utf-8"))
    for rua in dj["ruas"]:
        for b in rua["bandas"]:
            polys = polys_de([[(p[0], p[1]) for p in b["pts"]]])
            npontos = len(b["pts"])
            n_strip = max(npontos // 2 - 1, 0) * 2
            add(b["material"], polys, n_strip)

    if os.path.exists(a.juncoes):
        dj2 = json.load(open(a.juncoes, encoding="utf-8"))
        for j in dj2.get("juncoes", []):
            for mat, lst in (("asfalto", j.get("asfalto", [])),
                             ("calcada", j.get("calcadas_cantos", []))):
                polys = polys_de([[(p[0], p[1]) for p in poly] for poly in lst])
                add(mat, polys, sum(len(triangulate(p)) for p in polys))

    dc = json.load(open(a.construcoes, encoding="utf-8"))
    for c in dc["construcoes"]:
        tipo = c["tipo"]
        roof_mat = "telha_zinco" if tipo in ("galpao_ativo", "galpao_abandonado") else "telha_barro"
        fp = Polygon([(float(x), float(y)) for x, y in c["footprint"]])
        if not fp.is_valid:
            fp = fp.buffer(0)
        n_roof = max(len(fp.exterior.coords) - 3, 1)
        add(roof_mat, [fp], n_roof)
        mat1 = c["materiais_parede"][0]
        seg_bounds = list(fp.exterior.coords)
        n_wall = 0
        for p0, p1 in zip(seg_bounds, seg_bounds[1:]):
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.1:
                n_wall += 2 * int(c["pavimentos"])
        add("parede_" + mat1, [fp], n_wall)
        # muros do lote: 1 quad por segmento
        n_muro = 0
        muro_polys = []
        for linha in c.get("muro", []):
            if len(linha) >= 2:
                seg = LineString([(float(x), float(y)) for x, y in linha])
                muro_polys.append(seg.buffer(0.075))
                n_muro += 2 * max(len(linha) - 1, 0)
        if muro_polys:
            add("muro", muro_polys, n_muro)

    fused = {}
    partes = 0
    for mat, polys in sorted(por_material.items()):
        if not polys:
            continue
        u = unary_union(polys)
        parts = [g for g in (list(u.geoms) if hasattr(u, "geoms") else [u]) if g.geom_type == "Polygon"]
        fused[mat] = parts
        partes += len(parts)

    tris_terreno_1m = 2 * (int(size) - 1) * (int(size) - 1)
    n2 = int(size) // 2
    tris_terreno_2m = 2 * (n2 - 1) * (n2 - 1)
    total_2m = sum(tris.values()) + tris_terreno_2m
    total_1m = sum(tris.values()) + tris_terreno_1m
    materiais = sorted(fused.keys())
    stats = {
        "materiais": materiais,
        "n_materiais": len(materiais),
        "superficies_fundidas_partes": partes,
        "nos_se_um_mesh_por_material": len(materiais) + 1,
        "tris_por_material": tris,
        "tris_terreno_1m": tris_terreno_1m,
        "tris_terreno_2m": tris_terreno_2m,
        "tris_total_terreno2m": total_2m,
        "tris_total_terreno1m": total_1m,
        "orcamentos": {"tris_max": 400000, "nos_max": 600, "materiais_max": 40},
        "dentro_do_orcamento_2m": bool(total_2m <= 400000 and len(materiais) + 1 <= 600 and len(materiais) <= 40),
        "dentro_do_orcamento_nos_por_parte": bool(partes + 1 <= 600),
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_fusao", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "stats": stats,
               "areas_m2": {m: round(sum(g.area for g in gs), 1) for m, gs in fused.items()},
               "partes_por_material": {m: len(gs) for m, gs in fused.items()}},
              open(os.path.join(odir, "fusao_tile.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    cores = {"asfalto": (70, 72, 80), "sarjeta": (150, 170, 190), "guia": (240, 240, 200),
             "calcada": (214, 196, 160), "telha_barro": (200, 110, 70), "telha_zinco": (150, 160, 170),
             "muro": (110, 80, 50)}
    for mat, gs in fused.items():
        cor = cores.get(mat, (170, 170, 220) if mat.startswith("parede_") else (180, 180, 180))
        for g in gs:
            clipped = g.intersection(rect)
            for gg in (list(clipped.geoms) if hasattr(clipped, "geoms") else [clipped]):
                if gg.geom_type == "Polygon" and len(gg.exterior.coords) >= 4:
                    dr.polygon([XY(x, y) for x, y in gg.exterior.coords], fill=cor)
    dr.rectangle([8, S - 92, 720, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "MALHA FUNDIDA por material (bandas+juncoes+telhados+paredes+muros)", fill=(30, 30, 30))
    dr.text((16, S - 64), f"materiais={len(materiais)} partes={partes} tris(terreno2m)={total_2m} (orcamento 400k)", fill=(30, 30, 30))
    dr.text((16, S - 44), f"tris(terreno1m)={total_1m} | dentro do orcamento(2m)={stats['dentro_do_orcamento_2m']}", fill=(30, 30, 30))
    dr.text((16, S - 24), "terreno fora do desenho (grade 1.3 entra na cena como HeightMap)", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
