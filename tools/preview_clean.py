#!/usr/bin/env python3
"""Preview LIMPO de um mapa-city exportado: so lotes + rede final de ruas.
Uso: python preview_clean.py <mapa-city.json> <ox> <oy> <size> <out.png>"""
import json, sys
from shapely.geometry import Polygon, LineString
from PIL import Image, ImageDraw

path, ox, oy, size, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
d = json.load(open(path, encoding="utf-8"))
m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
S = 1200
img = Image.new("RGB", (S, S), (238, 238, 232))
dr = ImageDraw.Draw(img)

def XY(x, y):
    return ((x - ox) / size * S, S - (y - oy) / size * S)

box = (ox, oy, ox + size, oy + size)
from shapely.geometry import box as _box
rect = _box(*box)
for l in m["lotes"]:
    p = Polygon(l["poligono"])
    if not p.intersects(rect):
        continue
    t = l.get("tipo_lote", "")
    if t == "parque":
        fill = (150, 205, 150)
    elif t == "zona_de_mata":
        fill = (90, 140, 90)
    elif t in ("rodoviaria",):
        fill = (240, 200, 120)
    else:
        fill = (205, 210, 200)
    dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=fill, outline=(150, 155, 145))
for r in m.get("ruas", []):
    for tr in r.get("trechos", []):
        if len(tr) < 2:
            continue
        ls = LineString([(float(a), float(b)) for a, b in tr])
        if ls.intersects(rect):
            dr.line([XY(x, y) for x, y in ls.coords], fill=(50, 50, 200), width=3)
dr.rectangle([8, S - 92, 560, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
dr.text((16, S - 84), "AZUL = rua (rede final exportada)", fill=(50, 50, 200))
dr.text((16, S - 64), "CINZA = lotes | VERDE = parque/mata", fill=(60, 90, 60))
dr.text((16, S - 44), f"recorte x {ox:.0f}-{ox+size:.0f} y {oy:.0f}-{oy+size:.0f}", fill=(40, 40, 40))
dr.text((16, S - 24), f"lotes={len(m['lotes'])} vias={len(m.get('ruas', []))}", fill=(40, 40, 40))
img.save(out)
print("ok", out)
