#!/usr/bin/env python3
"""Campo de altura urbana + plataformas por quarteirao (UPD-268, pedido do Mestre).

Base: DEM do citygen (data/terrain_tapera_altura.npy, 500x500 a 10 m, linha=y,
coluna=x — calibragem vs altitude_m dos lotes: erro mediano ~7,5 m) suavizado.
Plataforma: lotes vizinhos encostados (distancia <=2,5 m) formam o quarteirao;
a elevacao dele e a MEDIANA de altitude_m dos seus lotes (aterro de loteamento).
height_at(x, y): dentro do quarteirao -> plataforma exata; fora -> IDW das
plataformas vizinhas + DEM (ruas interpolam entre quarteiroes, sem costura).
Cache em
data/gf5/terrain_components.pkl (derivado, gitignored).
"""
import json
import os
import pickle
import statistics

import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
DEM_P = os.path.join(ROOT, "data", "terrain_tapera_altura.npy")
CACHE = os.path.join(ROOT, "data", "gf5", "terrain_components.pkl")
# (blend antigo removido na UPD-269 — ver height_at/IDW)

_dem = None
_comps = None  # list[(polygon, plateau)]
_comp_tree = None
_lot_plateau = None


def _load_dem():
    global _dem
    if _dem is not None:
        return _dem
    a = np.load(DEM_P).astype(np.float64)
    for _ in range(2):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] +
             p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:] +
             p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]) / 9.0
    _dem = a
    return a


def dem_height(x, y):
    a = _load_dem()
    gx = min(max(x / 10.0, 0.0), 499.0)
    gy = min(max(y / 10.0, 0.0), 499.0)
    x0, y0 = int(gx), int(gy)
    x1, y1 = min(x0 + 1, 499), min(y0 + 1, 499)
    fx, fy = gx - x0, gy - y0
    return float(a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x1] * fx * (1 - fy) +
                 a[y1, x0] * (1 - fx) * fy + a[y1, x1] * fx * fy)


def build_components():
    global _comps, _comp_tree, _lot_plateau
    if os.path.exists(CACHE):
        with open(CACHE, "rb") as f:
            _comps, _lot_plateau = pickle.load(f)
        _comp_tree = STRtree([c[0] for c in _comps])
        return _comps, _lot_plateau
    d = json.load(open(CANON, encoding="utf-8"))
    lots = d["malha_urbana_citygen"]["lotes"]
    polys = [Polygon(l["poligono"]) for l in lots]
    tree = STRtree(polys)
    parent = list(range(len(lots)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, p in enumerate(polys):
        for j in tree.query(p.buffer(2.5)):
            if j > i and p.distance(polys[j]) <= 2.5:
                ri, rj = find(i), find(j)
                if ri != rj:
                    parent[rj] = ri
    groups = {}
    for i in range(len(lots)):
        groups.setdefault(find(i), []).append(i)
    _comps = []
    _lot_plateau = {}
    for idxs in groups.values():
        alts = [lots[i].get("altitude_m") for i in idxs if lots[i].get("altitude_m") is not None]
        if alts:
            plateau = float(statistics.median(alts))
        else:
            plateau = float(statistics.median(
                [dem_height(lots[i]["centroide"][0], lots[i]["centroide"][1]) for i in idxs]))
        poly = unary_union([polys[i] for i in idxs])
        if poly.geom_type == "MultiPolygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        _comps.append((poly, plateau))
        for i in idxs:
            _lot_plateau[int(lots[i]["id"])] = round(plateau, 3)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "wb") as f:
        pickle.dump((_comps, _lot_plateau), f)
    _comp_tree = STRtree([c[0] for c in _comps])
    return _comps, _lot_plateau


def _ensure():
    if _comps is None:
        build_components()


def lot_plateau_map():
    _ensure()
    return _lot_plateau


IDW_R = 48.0
IDW_DEM_DIST = 14.0


def height_at(x, y):
    # UPD-269: IDW entre plataformas vizinhas + DEM. O blend pelo componente
    # mais proximo criava penhasco na linha media da rua (costura entre
    # quarteiroes de cotas diferentes) e rua em "dique" sobre os lotes
    # (puxada ao DEM). Dentro do quarteirao: plataforma exata. Fora:
    # media ponderada por 1/(d+0,5)^2 dos quarteiroes a <=48 m + peso do DEM
    # — rua entre dois quarteiroes interpola as duas plataformas, sem costura.
    _ensure()
    base = dem_height(x, y)
    pt = Point(x, y)
    sw = 1.0 / (IDW_DEM_DIST * IDW_DEM_DIST)
    sh = sw * base
    for ci in _comp_tree.query(pt.buffer(IDW_R)):
        poly, plateau = _comps[ci]
        if poly.covers(pt):
            return plateau
        d = poly.distance(pt)
        w = 1.0 / ((d + 0.5) * (d + 0.5))
        sw += w
        sh += w * plateau
    return sh / sw
