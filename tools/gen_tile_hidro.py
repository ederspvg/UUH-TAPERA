#!/usr/bin/env python3
"""Etapas 1.6+1.7 (UPD-289): pontes e hidrografia do tile piloto sobre a
malha nova (corpos_agua do UPD-285) + campo 1.3.

- travessia = trecho de rua sobre a agua (lago | curso bufferizado 3 m);
- ponte (regra): travessia <=80 m E tecido urbano dos dois lados (lote a
  <=30 m de cada margem); deck = maior cota da margem +0,6; pilares nos
  tercos do vao com base enterrada 1,5 m abaixo da grade;
- proibicao: lote construivel sobre a agua = violacao listada.
Saida: pontes_tile.json + stats.json + preview.png
Uso: python tools/gen_tile_hidro.py [--malha mapa-city.json] [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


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
    grid = np.load(a.altura).astype(np.float64) if os.path.exists(a.altura) else None
    n = int(size)

    def grid_h(x, y):
        if grid is None:
            return 0.0
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
    ca = m.get("corpos_agua") or {}
    lakes = []
    for pts in ca.get("lagos", []):
        if len(pts) >= 3:
            p = Polygon([(float(x), float(y)) for x, y in pts]).buffer(0)
            for g in (list(p.geoms) if hasattr(p, "geoms") else [p]):
                if g.geom_type == "Polygon":
                    lakes.append(g)
    cursos = []
    for pts in ca.get("cursos", []):
        if len(pts) >= 2:
            cursos.append(LineString([(float(x), float(y)) for x, y in pts]))
    water = unary_union(list(lakes) + [c.buffer(3.0) for c in cursos]) if (lakes or cursos) else Polygon()
    water_tile = water.intersection(rect.buffer(20))

    lots = [(l, Polygon(l["poligono"]).buffer(0)) for l in m["lotes"]
            if Polygon(l["poligono"]).intersects(rect)]
    tree_lots = STRtree([p for _, p in lots]) if lots else None

    def urban_side(pt):
        if tree_lots is None:
            return False
        return any(lots[int(ti)][1].distance(pt) <= 30.0
                   for ti in tree_lots.query(pt.buffer(30.0)))

    pontes = []
    travessias = []
    if not water_tile.is_empty:
        for r in m.get("ruas", []):
            for tr in r.get("trechos", []):
                if len(tr) < 2:
                    continue
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                inter = ls.intersection(water_tile)
                if inter.is_empty or inter.length < 1.0:
                    continue
                for g in (list(inter.geoms) if hasattr(inter, "geoms") else [inter]):
                    if g.geom_type != "LineString" or g.length < 1.0:
                        continue
                    # extremos da travessia ao longo da rua original
                    t0 = ls.project(g.interpolate(0.0, normalized=True))
                    t1 = ls.project(g.interpolate(1.0, normalized=True))
                    if t0 > t1:
                        t0, t1 = t1, t0
                    p_a = ls.interpolate(max(t0 - 3.0, 0.0))
                    p_b = ls.interpolate(min(t1 + 3.0, ls.length))
                    urb = urban_side(p_a) and urban_side(p_b)
                    rec = {"rua": r.get("nome", ""), "centro": [round(float(g.centroid.x), 1),
                                                               round(float(g.centroid.y), 1)],
                           "comprimento_travessia_m": round(float(g.length), 1),
                           "urbano_dois_lados": bool(urb)}
                    travessias.append(rec)
                    if g.length <= 80.0 and urb:
                        z_deck = max(grid_h(p_a.x, p_a.y), grid_h(p_b.x, p_b.y)) + 0.6
                        pilares = []
                        for f in (1.0 / 3.0, 2.0 / 3.0):
                            pp = g.interpolate(f, normalized=True)
                            pilares.append({"xy": [round(float(pp.x), 1), round(float(pp.y), 1)],
                                            "z_base": round(grid_h(pp.x, pp.y) - 1.5, 2),
                                            "z_topo": round(z_deck, 2)})
                        pontes.append({**rec, "z_deck_m": round(z_deck, 2),
                                       "de": [round(float(p_a.x), 1), round(float(p_a.y), 1)],
                                       "ate": [round(float(p_b.x), 1), round(float(p_b.y), 1)],
                                       "pilares": pilares})
    viol = []
    for l, p in lots:
        if l.get("tipo_lote") in ("parque", "zona_de_mata"):
            continue
        ov = p.intersection(water_tile.buffer(2.0)).area if not water_tile.is_empty else 0.0
        if ov > 1.0:
            viol.append({"lote_id": l.get("id"), "tipo": l.get("tipo_lote"),
                         "area_sobre_agua_m2": round(float(ov), 1)})
    stats = {
        "lagos_no_tile": sum(1 for lk in lakes if lk.intersects(rect)),
        "cursos_no_tile": sum(1 for c in cursos if c.intersects(rect)),
        "travessias": len(travessias),
        "pontes_geradas": len(pontes),
        "lotes_construiveis_sobre_agua": len(viol),
        "violacoes_top": viol[:15],
        "travessias_top": travessias[:15],
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_hidro", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "pontes": pontes,
               "travessias": travessias, "violacoes": viol, "stats": stats},
              open(os.path.join(odir, "pontes_tile.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for l, p in lots:
        if p.geom_type == "Polygon":
            t = l.get("tipo_lote", "")
            fill = (150, 205, 150) if t == "parque" else (205, 210, 200)
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=fill, outline=(170, 175, 165))
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                if ls.intersects(rect):
                    dr.line([XY(x, y) for x, y in ls.coords], fill=(60, 60, 200), width=2)
    for lk in lakes:
        if lk.intersects(rect):
            dr.polygon([XY(x, y) for x, y in lk.exterior.coords], fill=(80, 150, 220), outline=(40, 100, 180))
    for c in cursos:
        if c.intersects(rect):
            dr.line([XY(x, y) for x, y in c.coords], fill=(80, 150, 220), width=3)
    for po in pontes:
        dr.line([XY(*po["de"]), XY(*po["ate"])], fill=(240, 140, 30), width=5)
        for pil in po["pilares"]:
            cx, cy = XY(*pil["xy"])
            dr.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(240, 140, 30), outline=(40, 40, 40))
    for v in viol:
        pass
    dr.rectangle([8, S - 92, 680, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "HIDROGRAFIA do tile: AZUL AGUA lagos/cursos | AZUL rua | LARANJA ponte+pilares", fill=(30, 30, 30))
    dr.text((16, S - 64), f"travessias={len(travessias)} pontes={len(pontes)} lotes construiveis sobre agua={len(viol)}", fill=(30, 30, 30))
    dr.text((16, S - 44), "regra ponte: travessia<=80m E urbano dos dois lados; deck=max(margens)+0,6", fill=(30, 30, 30))
    dr.text((16, S - 24), "sem travessia no tile = nenhuma ponte (regra verificada por contagem)", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
