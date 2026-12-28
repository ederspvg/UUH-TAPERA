#!/usr/bin/env python3
"""Preview do mapa COMPLETO a partir do mapa-city exportado:
lotes + ruas + corpos_agua (lagos/cursos da propria malha).
Uso: python preview_full.py <mapa-city.json> <out.png> [ox oy size]"""
import json, sys
from shapely.geometry import Polygon, LineString, box as _box
from PIL import Image, ImageDraw

path, out = sys.argv[1], sys.argv[2]
ox, oy, size = (float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.0, 5000.0)
d = json.load(open(path, encoding="utf-8"))
m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
S = 1600
img = Image.new("RGB", (S, S), (238, 238, 232))
dr = ImageDraw.Draw(img)

def XY(x, y):
    return ((x - ox) / size * S, S - (y - oy) / size * S)

rect = _box(ox, oy, ox + size, oy + size)
for l in m["lotes"]:
    p = Polygon(l["poligono"])
    if not p.intersects(rect):
        continue
    t = l.get("tipo_lote", "")
    if t == "parque":
        fill = (150, 205, 150)
    elif t == "zona_de_mata":
        fill = (90, 140, 90)
    elif t == "rodoviaria":
        fill = (240, 200, 120)
    else:
        fill = (205, 210, 200)
    dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=fill, outline=(170, 175, 165))
for r in m.get("ruas", []):
    for tr in r.get("trechos", []):
        if len(tr) >= 2:
            ls = LineString([(float(a), float(b)) for a, b in tr])
            if ls.intersects(rect):
                dr.line([XY(x, y) for x, y in ls.coords], fill=(50, 50, 200), width=2)
ca = m.get("corpos_agua") or {}
for pts in ca.get("lagos", []):
    if len(pts) >= 3:
        dr.polygon([XY(float(x), float(y)) for x, y in pts], fill=(80, 150, 220), outline=(40, 100, 180))
for pts in ca.get("cursos", []):
    if len(pts) >= 2:
        dr.line([XY(float(x), float(y)) for x, y in pts], fill=(80, 150, 220), width=3)
dr.rectangle([8, S - 112, 640, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
dr.text((16, S - 104), "AZUL ESCURO = rua | AZUL AGUA = lago/corregos (corpos_agua)", fill=(40, 80, 160))
dr.text((16, S - 84), "CINZA = lotes | VERDE = parque/mata | LARANJA = rodoviaria", fill=(60, 90, 60))
dr.text((16, S - 64), f"recorte x {ox:.0f}-{ox+size:.0f} y {oy:.0f}-{oy+size:.0f}", fill=(40, 40, 40))
dr.text((16, S - 44), f"lotes={len(m['lotes'])} vias={len(m.get('ruas', []))} "
                      f"lagos={len(ca.get('lagos', []))} cursos={len(ca.get('cursos', []))}", fill=(40, 40, 40))
dr.text((16, S - 24), "fonte: mapa-city exportado (sem fontes antigas por baixo)", fill=(40, 40, 40))
img.save(out)
print("ok", out)
