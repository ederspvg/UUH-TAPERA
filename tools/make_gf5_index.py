#!/usr/bin/env python3
"""Indice das celulas GF5 bakeadas p/ o GF5Streamer (UPD-247).

Varre data/gf5/cell_*/manifesto.json (lotes com tris != None = GLB existe) +
scenes/gf5/cell_*.tscn montada, e grava data/gf5/index_gf5.json:
  {"celulas": {"<cx>,<cy>": {"cena": "res://scenes/gf5/cell_XY.tscn",
                              "lotes": N, "tris": total}}}
Uso: python tools/make_gf5_index.py
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    celulas = {}
    for man_path in sorted(glob.glob(os.path.join(ROOT, "data", "gf5", "cell_*", "manifesto.json"))):
        man = json.load(open(man_path, encoding="utf-8"))
        cx, cy = man["celula"]
        lotes = [x for x in man["lotes"] if x.get("tris") is not None]
        cena_rel = f"scenes/gf5/cell_{cx:02d}_{cy:02d}.tscn"
        if not lotes or not os.path.exists(os.path.join(ROOT, cena_rel)):
            print(f"pular {cx},{cy}: lotes_bakeados={len(lotes)} cena={os.path.exists(os.path.join(ROOT, cena_rel))}")
            continue
        celulas[f"{cx},{cy}"] = {
            "cena": "res://" + cena_rel,
            "lotes": len(lotes),
            "tris": sum(x["tris"] for x in lotes),
            "lod": bool(lotes[0].get("lod")),
        }
        print(f"{cx},{cy}: lotes={len(lotes)} tris={celulas[f'{cx},{cy}']['tris']}")
    # celulas SO-RUAS (sem manifesto: cena montada so com ruas.json) — entram
    # p/ o streaming nao abrir buraco de rua entre celulas bakeadas (UPD-262)
    for cena_path in sorted(glob.glob(os.path.join(ROOT, "scenes", "gf5", "cell_*.tscn"))):
        base = os.path.basename(cena_path)  # cell_CX_CY.tscn
        partes = base[5:-5].split("_")
        if len(partes) != 2:
            continue
        cx, cy = int(partes[0]), int(partes[1])
        if f"{cx},{cy}" in celulas:
            continue
        celulas[f"{cx},{cy}"] = {
            "cena": "res://scenes/gf5/" + base,
            "lotes": 0,
            "tris": 0,
            "lod": True,
        }
        print(f"{cx},{cy}: SO-RUAS indexada")
    out = os.path.join(ROOT, "data", "gf5", "index_gf5.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"celulas": celulas}, f, ensure_ascii=False, indent=2)
    print(f"INDICE {out} celulas={len(celulas)}")


if __name__ == "__main__":
    main()
