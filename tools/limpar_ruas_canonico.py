#!/usr/bin/env python3
"""Aplica a limpeza de ruas (UPD-256) ao canonico atual, sem rerodar o citygen.
Mesma funcao do stage 8 (tools/ruas_limpeza.py). Lotes intocados (SHA confere).
Uso: python tools/limpar_ruas_canonico.py [--dry-run]
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruas_limpeza import limpar_trechos  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")


def main():
    dry = "--dry-run" in sys.argv
    d = json.load(open(CANON, encoding="utf-8"))
    malha = d["malha_urbana_citygen"]
    lots_sha = hashlib.sha256(json.dumps(malha["lotes"], sort_keys=True).encode()).hexdigest()
    polys = [Polygon(l["poligono"]) for l in malha["lotes"]]
    clean, stats = limpar_trechos(malha["ruas"], polys)
    print("stats:", stats)
    # verificacao: nenhum trecho cruza o INTERIOR (erodido 0,3 m — ruas de
    # frente correm coladas na borda do lote, o que e correto) e lotes iguais
    from shapely.ops import unary_union as _uu
    lots_erod = _uu(polys).buffer(-0.3)
    bad = 0
    for r in clean:
        for tr in r["trechos"]:
            from shapely.geometry import LineString
            seg = LineString(tr)
            if seg.intersection(lots_erod).length > 0.5:
                bad += 1
    print("trechos cruzando interior de lote (>0,5 m):", bad)
    assert hashlib.sha256(json.dumps(malha["lotes"], sort_keys=True).encode()).hexdigest() == lots_sha
    if dry:
        print("dry-run: nada gravado")
        return
    malha["ruas"] = clean
    with open(CANON, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print(f"CANONICO atualizado: {len(clean)} ruas (lotes SHA inalterado)")


if __name__ == "__main__":
    main()
