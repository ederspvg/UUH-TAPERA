#!/usr/bin/env python3
"""Grade de terreno + plataformas da celula GF5 (UPD-268).
Uso: python tools/gen_gf5_terrain.py <cx> <cy>
Saida: data/gf5/cell_<cx>_<cy>/terrain.json {origem, passo, nx, ny, alturas,
plataformas{<lote_id>: elevacao do quarteirao}} — consumido por bake_gf5_cell.gd
(chao em malha com colisao, predio assentado na plataforma, ruas sampleando).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain_field import height_at, lot_plateau_map  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASSO = 2.5
MARGEM_LOTES = 30.0


def main():
    cx, cy = int(sys.argv[1]), int(sys.argv[2])
    x0, y0 = cx * 50.0, cy * 50.0
    nx = int(50 / PASSO) + 1
    ny = nx
    alturas = []
    for j in range(ny):
        for i in range(nx):
            alturas.append(round(height_at(x0 + i * PASSO, y0 + j * PASSO), 3))
    plats = lot_plateau_map()
    d = json.load(open(os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json"), encoding="utf-8"))
    plat_cell = {}
    for l in d["malha_urbana_citygen"]["lotes"]:
        lx, ly = l["centroide"]
        if x0 - MARGEM_LOTES <= lx <= x0 + 50 + MARGEM_LOTES and y0 - MARGEM_LOTES <= ly <= y0 + 50 + MARGEM_LOTES:
            plat_cell[str(l["id"])] = plats.get(int(l["id"]))
    out_dir = os.path.join(ROOT, "data", "gf5", f"cell_{cx}_{cy}")
    os.makedirs(out_dir, exist_ok=True)
    out = {"celula": [cx, cy], "origem": [x0, y0], "passo": PASSO, "nx": nx, "ny": ny,
           "alturas": alturas, "plataformas": plat_cell}
    with open(os.path.join(out_dir, "terrain.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"TERRENO {cx},{cy} verts={len(alturas)} plataformas={len(plat_cell)}")


if __name__ == "__main__":
    main()
