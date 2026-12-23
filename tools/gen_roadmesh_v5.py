#!/usr/bin/env python3
"""
tools/gen_roadmesh_v5.py — malha urbana por MOSAICO / colagem (UPD-113).

Hierarquia do Mestre: (1) BAIRROS sao formatos aleatorios de muitas faces
(30-60) anexados uns aos outros com gaps largos; (2) dentro de cada bairro,
QUARTEIROES de 4-15 faces sao anexados face a face ate preencher — a distancia
entre formas vizinhas e definida por PESOS por face (matriz em cada forma),
prevalecendo o maior entre os dois lados; o gap entre quarteiroes E a rua.
(3) LOTES colados dentro do quarteirao (caminhada de perimetro + nucleo fatiado),
com uso/dimensoes por bairro; POIs grandes reservam o quarteirao inteiro.
Anti-travamento: apos N falhas seguidas, modo-reserva MEDE a folga ao longo de
uma face e encaixa um retangulo (profundidade limitada pelo teto, piso de
lado/area); vazios finais com frente para rua viram praca/parque.
Saida: data/roadmesh_v5/ no MESMO schema de celulas da v1/v4, reusando o
heightfield macro da v4 (comparacao justa) e o write_cells do gerador v4.
Requer shapely (pip install shapely). Deterministico por semente.

Uso: python tools/gen_roadmesh_v5.py [--seed N]
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import contains_xy
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import split, unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cityplan import parse_macro, collect_anchors, MAP_PATH  # noqa: E402
from gen_roadmesh_v2 import macro_code  # noqa: E402
from gen_roadmesh_v4 import build_heightfield, dp_simplify  # noqa: E402
from gen_cityplan import clip_segment_to_cell, seg_cell_range  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "roadmesh_v5")
WORLD = 5000.0
TERRAIN_SEED = 20261238          # mesmo heightfield da v4
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
USO_BY_MACRO = {"URB": "residencial", "COM": "comercial", "ROD": "transporte",
                "SHP": "comercial", "HSP": "hospedagem", "BIB": "civico"}
LOT_CFG = {  # uso: (frente_min, frente_max, prof_min, prof_max, area_max_lote)
    "residencial": (9, 17, 16, 30, 650),
    "comercial": (13, 26, 20, 34, 2000),
    "hospedagem": (11, 20, 18, 32, 1400),
    "transporte": (18, 30, 25, 40, 3000),
    "civico": (14, 24, 20, 36, 2200),
}
RECUO = {"residencial": 2.5, "comercial": 1.5, "hospedagem": 3.0, "transporte": 4.0, "civico": 4.0}
LARGE_ANCHOR_KEYS = ("SHOPPING", "PREFEITURA", "BIBLIOTECA", "ESCOLA", "RODOVIARIA")

LEVELS = {
    "bairro": dict(n_faces=(14, 26), radius=(210, 360), min_area=60000.0, faces_weights=(12, 22),
                   min_gap_other=10.0, max_dim=900.0, min_dim_depth=160.0, height_range=80.0, height_slope=0.26, inside_frac=0.78),
    "block": dict(n_faces=(4, 9), radius=(38, 82), min_area=1300.0, faces_weights=None,
                  min_gap_other=9.0, max_dim=170.0, min_dim_depth=34.0, height_range=30.0, height_slope=0.26),
}


# ------------------------------------------------------------------ formas
def gen_quad_pts(rng, r_min, r_max):
    """Familia do mosaico anexo (UPD-116): quadrados/retangulos deformados —
    quase perfeitos, tortos, alongados, triangulares (canto recolhido) e
    pentagonais (canto cortado). Retorna (pts, poly) locais centrados."""
    for _try in range(40):
        side = rng.uniform(2 * r_min, 2 * r_max)
        variant = rng.random()
        if variant < 0.18:      # alongado
            aspect = rng.uniform(1.5, 2.3)
        elif variant < 0.33:    # quase perfeito
            aspect = rng.uniform(0.9, 1.12)
        else:
            aspect = rng.uniform(0.65, 1.5)
        w = side * math.sqrt(aspect); h = side / math.sqrt(aspect)
        jit = 0.12 if variant < 0.33 else 0.30
        jx = jit * min(w, h)
        corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [(x + rng.uniform(-jx, jx), y + rng.uniform(-jx, jx)) for x, y in corners]
        if variant >= 0.85:     # triangular: recolhe um canto ao centro
            k = rng.randrange(4)
            x, y = pts[k]
            pts[k] = (x * 0.45, y * 0.45)
        elif 0.33 <= variant < 0.45:  # pentagonal: corta um canto
            k = rng.randrange(4)
            prev_pt = pts[k - 1]; cur_pt = pts[k]; next_pt = pts[(k + 1) % 4]
            p_a = (cur_pt[0] + (prev_pt[0] - cur_pt[0]) * 0.32, cur_pt[1] + (prev_pt[1] - cur_pt[1]) * 0.32)
            p_b = (cur_pt[0] + (next_pt[0] - cur_pt[0]) * 0.32, cur_pt[1] + (next_pt[1] - cur_pt[1]) * 0.32)
            pts = pts[:k] + [p_a, p_b] + pts[k + 1:]
        rot = rng.uniform(0, 2 * math.pi)
        pts = [(x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)) for x, y in pts]
        poly = Polygon(pts)
        if not poly.is_valid or poly.area < 0.30 * w * h:
            continue
        m = len(pts)
        edges = [math.hypot(pts[(i + 1) % m][0] - pts[i][0], pts[(i + 1) % m][1] - pts[i][1]) for i in range(m)]
        if min(edges) < 9.0:
            continue
        return pts, poly
    return None, None


def gen_shape_pts(rng, n_faces, r_min, r_max, family="polar"):
    """Poligono estrelar crooked (uma chance de entalhe concavo estilo L/U suave)."""
    if family == "quad":
        return gen_quad_pts(rng, r_min, r_max)
    for _try in range(40):
        weights = [rng.uniform(0.55, 1.45) for _ in range(n_faces)]
        tot = sum(weights)
        gaps = [w / tot * 2 * math.pi for w in weights]
        if min(gaps) < 0.34 * (2 * math.pi / n_faces):
            continue
        angs = []
        a = rng.uniform(0, 2 * math.pi)
        for g in gaps:
            angs.append(a); a += g
        base_r = rng.uniform(r_min, r_max)
        facs = [rng.uniform(0.66, 1.36) for _ in range(n_faces)]
        facs = [(facs[i - 1] + 2 * facs[i] + facs[(i + 1) % n_faces]) / 4 for i in range(n_faces)]
        radii = [base_r * f for f in facs]
        if rng.random() < 0.18:   # entalhe concavo
            k = rng.randrange(n_faces)
            radii[k] *= 0.42
        sx = rng.uniform(0.72, 1.32); sy = rng.uniform(0.72, 1.32)
        pts = [(r * math.cos(t) * sx, r * math.sin(t) * sy) for t, r in zip(angs, radii)]
        poly = Polygon(pts)
        if not poly.is_valid or poly.area < 0.32 * math.pi * base_r * base_r:
            continue
        edges = [math.hypot(pts[(i + 1) % n_faces][0] - pts[i][0], pts[(i + 1) % n_faces][1] - pts[i][1])
                 for i in range(n_faces)]
        if min(edges) < 0.30 * (sum(edges) / n_faces):
            continue
        return pts, poly
    return None, None


def face_weights(rng, level, n_faces):
    if level == "bairro":
        lo, hi = LEVELS["bairro"]["faces_weights"]
        return [rng.uniform(lo, hi) for _ in range(n_faces)]
    w = []
    for _ in range(n_faces):
        u = rng.random()
        w.append(rng.uniform(16, 22) if u < 0.20 else rng.uniform(11, 15) if u < 0.55 else rng.uniform(9, 11))
    return w


def edges_of(poly):
    c = list(poly.exterior.coords)[:-1]
    return [(c[i], c[(i + 1) % len(c)]) for i in range(len(c))]


def outward_normal(a, b, centroid):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if (mx - centroid[0]) * nx + (my - centroid[1]) * ny < 0:
        nx, ny = -nx, -ny
    return nx, ny


# ------------------------------------------------------------------ validacao
class HeightCtx:
    def __init__(self, H):
        self.H = H
        gy, gx = np.gradient(H)
        self.slope = np.hypot(gx, gy) / 10.0

    def check(self, poly, range_max, slope_max):
        minx, miny, maxx, maxy = poly.bounds
        xs = np.arange(minx + 12, maxx, 25.0)
        ys = np.arange(miny + 12, maxy, 25.0)
        if len(xs) == 0 or len(ys) == 0:
            xs = np.array([(minx + maxx) / 2]); ys = np.array([(miny + maxy) / 2])
        X, Y = np.meshgrid(xs, ys)
        inside = contains_xy(poly, X, Y)
        if inside.sum() < 3:
            inside = contains_xy(poly, np.array([(minx + maxx) / 2]), np.array([(miny + maxy) / 2]))
            if not inside[0]:
                return True
            X = np.array([[(minx + maxx) / 2]]); Y = np.array([[(miny + maxy) / 2]]); inside = np.ones((1, 1), bool)
        ix = np.clip((X[inside] // 10).astype(int), 0, 499)
        iy = np.clip((Y[inside] // 10).astype(int), 0, 499)
        if float(self.H[iy, ix].max() - self.H[iy, ix].min()) > range_max:
            return False
        return float(self.slope[iy, ix].mean()) <= slope_max


def can_place(poly, placed, parent, hctx, cfg, target_id=-1, gap=0.0):
    if not poly.is_valid or poly.area < cfg["min_area"]:
        return False
    inter = poly.intersection(parent).area
    if inter < cfg.get("inside_frac", 0.92) * poly.area:
        return False
    if not hctx.check(poly, cfg["height_range"], cfg["height_slope"]):
        return False
    for e in placed:
        d = poly.distance(e["poly"])
        req = gap * 0.8 if e["id"] == target_id else cfg["min_gap_other"]
        if d < req:
            return False
    return True


# ------------------------------------------------------------------ posicionamento
def rotate_pts(pts, theta):
    c, s = math.cos(theta), math.sin(theta)
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def attach_candidate(rng, placed, level, cfg):
    tgt = rng.choice(placed)
    tedges = edges_of(tgt["poly"])
    f = rng.randrange(len(tedges))
    a, b = tedges[f]
    flen = math.hypot(b[0] - a[0], b[1] - a[1])
    tdir = ((b[0] - a[0]) / flen, (b[1] - a[1]) / flen)
    n_out = outward_normal(a, b, (tgt["poly"].centroid.x, tgt["poly"].centroid.y))
    n_faces = rng.randint(*cfg["n_faces"])
    pts, lpoly = gen_shape_pts(rng, n_faces, *cfg["radius"], family=("quad" if level == "block" else "polar"))
    if pts is None:
        return None
    weights = face_weights(rng, level, len(pts))
    ledges = edges_of(lpoly)
    lens = [math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]) for e in ledges]
    ei = rng.choices(range(len(ledges)), weights=lens)[0]
    ea, eb = ledges[ei]
    lc = (lpoly.centroid.x, lpoly.centroid.y)
    nb = outward_normal(ea, eb, lc)
    theta = math.atan2(-n_out[1], -n_out[0]) - math.atan2(nb[1], nb[0])
    rpts = rotate_pts(pts, theta)
    emid = ((rpts[ei][0] + rpts[(ei + 1) % len(rpts)][0]) / 2, (rpts[ei][1] + rpts[(ei + 1) % len(rpts)][1]) / 2)
    gap = max(tgt["weights"][f], weights[ei])
    off = rng.uniform(-0.28, 0.28) * min(flen, lens[ei])
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    want = (mid[0] + n_out[0] * gap + tdir[0] * off, mid[1] + n_out[1] * gap + tdir[1] * off)
    moved = [(x + want[0] - emid[0], y + want[1] - emid[1]) for x, y in rpts]
    return {"poly": Polygon(moved), "weights": weights, "target_id": tgt["id"], "gap": gap}


def first_candidate(rng, center, level, cfg):
    n_faces = rng.randint(*cfg["n_faces"])
    pts, lpoly = gen_shape_pts(rng, n_faces, *cfg["radius"], family=("quad" if level == "block" else "polar"))
    if pts is None:
        return None
    moved = [(x + center[0], y + center[1]) for x, y in pts]
    return {"poly": Polygon(moved), "weights": face_weights(rng, level, len(pts)), "target_id": -1, "gap": 0.0}


def try_fit(rng, placed, parent, level, cfg):
    """Modo-reserva: MEDE a folga ao longo de uma face e encaixa retangulo."""
    if not placed:
        return None
    tgt = rng.choice(placed)
    edges = edges_of(tgt["poly"])
    lens = [math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]) for e in edges]
    f = rng.choices(range(len(edges)), weights=lens)[0]
    a, b = edges[f]
    flen = lens[f]
    tdir = ((b[0] - a[0]) / flen, (b[1] - a[1]) / flen)
    n_out = outward_normal(a, b, (tgt["poly"].centroid.x, tgt["poly"].centroid.y))
    gap = max(tgt["weights"][f], rng.uniform(*cfg["faces_weights"]) if cfg["faces_weights"] else 9.0)
    samples = []
    s = cfg["min_dim_depth"] * 0.5
    while s <= flen - cfg["min_dim_depth"] * 0.5:
        base_pt = (a[0] + tdir[0] * s, a[1] + tdir[1] * s)
        clearance = None
        d = gap
        while d <= cfg["max_dim"] + gap:
            p = Point(base_pt[0] + n_out[0] * d, base_pt[1] + n_out[1] * d)
            if not parent.contains(p) or any(e["poly"].contains(p) for e in placed):
                clearance = d - gap
                break
            d += 10.0
        samples.append((s, clearance if clearance is not None else cfg["max_dim"]))
        s += 10.0
    runs = []
    run = []
    for s_, cl in samples:
        if cl >= cfg["min_dim_depth"]:
            run.append((s_, cl))
        else:
            if run:
                runs.append(run); run = []
    if run:
        runs.append(run)
    if not runs:
        return None
    runs.sort(key=lambda r: (r[-1][0] - r[0][0]), reverse=True)
    run = runs[0]
    width_max = min(run[-1][0] - run[0][0] + 10.0, cfg["max_dim"])
    if width_max < cfg["min_dim_depth"]:
        return None
    width = min(width_max, rng.uniform(max(cfg["min_dim_depth"], width_max * 0.55), width_max))
    depth_cap = min(cl for _s, cl in run)
    depth = min(depth_cap, cfg["max_dim"], rng.uniform(max(cfg["min_dim_depth"], width * 0.6), max(cfg["min_dim_depth"] + 1, min(depth_cap, cfg["max_dim"]))))
    s0 = rng.uniform(run[0][0], max(run[0][0], run[-1][0] - width + 10.0)) if run[-1][0] - width + 10 > run[0][0] else run[0][0]
    while depth >= cfg["min_dim_depth"]:
        p0 = (a[0] + tdir[0] * s0 + n_out[0] * gap, a[1] + tdir[1] * s0 + n_out[1] * gap)
        p1 = (p0[0] + tdir[0] * width, p0[1] + tdir[1] * width)
        p2 = (p1[0] + n_out[0] * depth, p1[1] + n_out[1] * depth)
        p3 = (p0[0] + n_out[0] * depth, p0[1] + n_out[1] * depth)
        cand = {"poly": Polygon([p0, p1, p2, p3]), "weights": [gap] * 4, "target_id": tgt["id"], "gap": gap}
        yield cand
        depth *= 0.8


def place_level(rng, parent, level, hctx, first_center_fn, target_coverage, max_attempts, initial=None):
    cfg = LEVELS[level]
    placed = list(initial or [])
    consec_fail = 0
    fallback_used = fallback_fail = attempts = 0
    parent_area = parent.area
    while attempts < max_attempts:
        attempts += 1
        cand = None
        if not placed:
            cand = first_candidate(rng, first_center_fn(), level, cfg)
        elif consec_fail >= 12 and rng.random() < 0.5:
            cand = first_candidate(rng, first_center_fn(), level, cfg)   # nova ilha em bolso nao coberto
        elif consec_fail >= 40:
            gen = try_fit(rng, placed, parent, level, cfg)
            cand = None
            if gen:
                for cand_try in gen:
                    if can_place(cand_try["poly"], placed, parent, hctx, cfg, cand_try["target_id"], cand_try["gap"]):
                        cand = cand_try
                        break
                if cand is not None:
                    fallback_used += 1
                    cand["id"] = len(placed)
                    placed.append(cand)
                    consec_fail = 0
                    continue
        else:
            cand = attach_candidate(rng, placed, level, cfg)
        ok = cand is not None and can_place(cand["poly"], placed, parent, hctx, cfg, cand["target_id"], cand["gap"])
        if ok:
            cand["id"] = len(placed)
            placed.append(cand)
            consec_fail = 0
            if len(placed) % 10 == 0 and sum(e["poly"].area for e in placed) / parent_area >= target_coverage:
                break
        else:
            consec_fail += 1
            if consec_fail >= 40 and cand is None:
                fallback_fail += 1
                consec_fail = 0
                if fallback_fail >= 20:
                    break
    covered = sum(e["poly"].area for e in placed) / parent_area if parent_area else 0.0
    return placed, {"tentativas": attempts, "fallback_ok": fallback_used, "cobertura": round(covered, 3), "n": len(placed)}


# ------------------------------------------------------------------ lotes
def lot_dict(poly, uso, idx, macro, poi_anchor=None):
    ring = list(poly.exterior.coords)[:-1]
    best = None
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if best is None or L > best[0]:
            best = (L, a, b)
    _L, a, b = best
    cx, cy = poly.centroid.x, poly.centroid.y
    nx, ny = outward_normal(a, b, (cx, cy))
    return {"id": idx, "macro": macro, "uso": uso, "frente": [round(nx, 2), round(ny, 2)],
            "recuo_m": RECUO.get(uso, 2.5), "testada": [[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]],
            "poligono": [[round(x, 2), round(y, 2)] for x, y, *_ in poly.exterior.coords[:-1]],
            "poi_anchor": poi_anchor, "_centro": (cx, cy)}


def as_polys(geom):
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    out = []
    for g in getattr(geom, "geoms", []):
        out.extend(as_polys(g))
    return out


def lots_in_block(block_poly, uso, macro, rng, poi_anchor=None):
    fmin, fmax, dmin, dmax, max_area = LOT_CFG[uso]
    out = []
    if poi_anchor:
        return [block_poly]
    remaining = block_poly
    ring = list(block_poly.exterior.coords)[:-1]
    centroid = (block_poly.centroid.x, block_poly.centroid.y)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg_len < fmin * 0.7:
            continue
        ux, uy = (b[0] - a[0]) / seg_len, (b[1] - a[1]) / seg_len
        nx, ny = -uy, ux
        if (centroid[0] - (a[0] + b[0]) / 2) * nx + (centroid[1] - (a[1] + b[1]) / 2) * ny < 0:
            nx, ny = -nx, -ny
        pos = 0.0
        while pos < seg_len - fmin * 0.6:
            fw = rng.uniform(fmin, fmax)
            if seg_len - pos - fw < fmin * 0.8:
                fw = seg_len - pos
            if fw < fmin * 0.6:
                break
            depth = rng.uniform(dmin, dmax)
            q0 = (a[0] + ux * pos, a[1] + uy * pos)
            q1 = (a[0] + ux * (pos + fw), a[1] + uy * (pos + fw))
            q2 = (q1[0] + nx * depth, q1[1] + ny * depth)
            q3 = (q0[0] + nx * depth, q0[1] + ny * depth)
            cand = Polygon([q0, q1, q2, q3]).intersection(remaining)
            for part in as_polys(cand):
                if part.area >= 110 and part.area >= 0.45 * fw * depth:
                    out.append(part)
                    remaining = remaining.difference(part)
            pos += fw
    stack = as_polys(remaining)
    guard = 0
    while stack and guard < 400:
        guard += 1
        poly = stack.pop()
        if poly.area < 110:
            continue
        if poly.area <= max_area * 1.35:
            out.append(poly)
            continue
        minx, miny, maxx, maxy = poly.bounds
        cx, cy = poly.centroid.x, poly.centroid.y
        if (maxx - minx) >= (maxy - miny):
            fx = minx + rng.uniform(0.38, 0.62) * (maxx - minx)
            line = LineString([(fx, miny - 20), (fx, maxy + 20)])
        else:
            fy = miny + rng.uniform(0.38, 0.62) * (maxy - miny)
            line = LineString([(minx - 20, fy), (maxx + 20, fy)])
        try:
            parts = [g for g in split(poly, line).geoms if isinstance(g, Polygon)]
        except Exception:
            parts = []
        if len(parts) < 2 or min(p.area for p in parts) < 80:
            out.append(poly)
        else:
            stack.extend(parts)
    return out


# ------------------------------------------------------------------ ruas via esqueleto
def thin_zhang_suen(img):
    I = img.astype(np.uint8).copy()
    def neighbours(y, x, I):
        pass
    changed = True
    it = 0
    while changed and it < 400:
        it += 1
        changed = False
        for step in (0, 1):
            P = np.pad(I, 1)
            P2 = P[:-2, 1:-1]; P3 = P[:-2, 2:]; P4 = P[1:-1, 2:]; P5 = P[2:, 2:]
            P6 = P[2:, 1:-1]; P7 = P[2:, :-2]; P8 = P[1:-1, :-2]; P9 = P[:-2, :-2]
            neighbours = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(neighbours)
            seq = neighbours + [P2]
            A = np.zeros_like(I)
            for k in range(8):
                A += ((seq[k] == 0) & (seq[k + 1] == 1)).astype(np.uint8)
            if step == 0:
                cond3 = (P2 * P4 * P6 == 0); cond4 = (P4 * P6 * P8 == 0)
            else:
                cond3 = (P2 * P4 * P8 == 0); cond4 = (P2 * P6 * P8 == 0)
            deletable = (I == 1) & (B >= 2) & (B <= 6) & (A == 1) & cond3 & cond4
            if deletable.any():
                changed = True
                I[deletable] = 0
    return I.astype(bool)


def trace_skeleton(skel, width_grid):
    ys, xs = np.nonzero(skel)
    pix = set(zip(xs.tolist(), ys.tolist()))
    def neigh(p):
        x, y = p
        return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in pix]
    deg = {p: len(neigh(p)) for p in pix}
    nodes = {p for p, d in deg.items() if d != 2}
    visited = set()
    polylines = []
    def walk(start, nxt):
        path = [start, nxt]
        visited.add((start, nxt)); visited.add((nxt, start))
        prev, cur = start, nxt
        while cur not in nodes:
            ns = [q for q in neigh(cur) if q != prev]
            if not ns:
                break
            q = ns[0]
            visited.add((cur, q)); visited.add((q, cur))
            path.append(q)
            prev, cur = cur, q
        return path
    for n0 in nodes:
        for q in neigh(n0):
            if (n0, q) not in visited:
                polylines.append(walk(n0, q))
    for p in pix:
        if deg[p] == 2 and all((p, q) in visited for q in neigh(p)):
            continue
        for q in neigh(p):
            if (p, q) not in visited:
                polylines.append(walk(p, q))
    out = []
    GS = 5.0
    for path in polylines:
        if len(path) < 3:
            continue
        pts_m = [((x + 0.5) * GS, (y + 0.5) * GS) for x, y in path]
        wds = [width_grid[y, x] * 2 * GS for x, y in path]
        simp = dp_simplify(pts_m, 7.0)
        if len(simp) < 2:
            continue
        out.append((simp, float(np.median(wds))))
    return out


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 23)
    rng = random.Random(seed)
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUT_DIR, "cells"), exist_ok=True)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors = collect_anchors(mapa)
    anchor_pts = [(a["cx"] * 50.0 + 25.0, a["cy"] * 50.0 + 25.0, a["id"]) for a in anchors]

    H, _um = build_heightfield(zones, TERRAIN_SEED)
    hctx = HeightCtx(H)
    print(f"[V5] heightfield reutilizado da v4 (seed {TERRAIN_SEED})")

    # dominio urbano (macro-zonas urbanizaveis, suavizado)
    boxes = []
    urban_centers = []
    for cy in range(100):
        for cx in range(100):
            code, _b1, _b2 = macro_code(zones, cx * 50 + 25, cy * 50 + 25)
            if code in URBAN:
                boxes.append(box(cx * 50, cy * 50, cx * 50 + 50, cy * 50 + 50))
                urban_centers.append((cx * 50 + 25, cy * 50 + 25))
    domain = unary_union(boxes).buffer(30).simplify(25, preserve_topology=True)
    print(f"[V5] dominio urbano area={domain.area/1e6:.2f} km2")

    eroded = domain.buffer(-170)
    er_pts = [c for c in urban_centers if eroded.contains(Point(c))]
    if len(er_pts) < 10:
        er_pts = urban_centers
    seed_pool = list(er_pts)
    rng.shuffle(seed_pool)
    bair_seeds = []
    for axp, azp, _aid in anchor_pts:   # POIs primeiro: bairro nasce onde o jogo precisa
        if eroded.contains(Point(axp, azp)):
            bair_seeds.append((axp, azp))
    for c in seed_pool:
        if all(math.hypot(c[0] - s[0], c[1] - s[1]) >= 430 for s in bair_seeds):
            bair_seeds.append(c)
    print(f"[V5] sementes de bairro esparsas: {len(bair_seeds)}")
    def first_center_bairro():
        if bair_seeds:
            return bair_seeds.pop(0)
        return rng.choice(er_pts)

    bairros, bstats = place_level(rng, domain, "bairro", hctx, first_center_bairro, 0.78, 3000)
    print(f"[V5] bairros: {bstats}")

    # nivel de quarteirao (cfg por uso: raio varia pouco)
    all_blocks = []   # entries com bairro_idx e uso
    parks = []
    block_stats = []
    for bi, b in enumerate(bairros):
        bcx, bcy = b["poly"].centroid.x, b["poly"].centroid.y
        code_b, mbx, mby = macro_code(zones, bcx, bcy)
        uso_b = USO_BY_MACRO.get(code_b, "residencial")
        b["_uso"] = uso_b
        b["_macro"] = [mbx, mby]
        def first_center_block(bpoly=b["poly"]):
            for _ in range(200):
                minx, miny, maxx, maxy = bpoly.bounds
                p = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
                if bpoly.contains(p) and bpoly.exterior.distance(p) > 60:
                    return (p.x, p.y)
            c = bpoly.centroid
            return (c.x, c.y)
        blocks, st = place_level(rng, b["poly"], "block", hctx, first_center_block, 0.58, 2500)
        for bl in blocks:
            bl["_bairro"] = bi
            bl["_uso"] = uso_b
            bl["_macro"] = b["_macro"]
        all_blocks.extend(blocks)
        block_stats.append({"bairro": bi, "uso": uso_b, **st})
        # vazios internos (nao tocam a borda do bairro) -> pracas/parques
        leftover = b["poly"].difference(unary_union([bl["poly"] for bl in blocks]) if blocks else b["poly"])
        for part in as_polys(leftover):
            if part.area >= 700 and part.distance(b["poly"].exterior) > 3.0:
                parks.append({"poly": part.simplify(2.0, preserve_topology=True), "_bairro": bi, "_uso": "civico", "_macro": b["_macro"]})
        print(f"[V5] bairro {bi} ({uso_b}): blocks={st['n']} cobertura={st['cobertura']} fallback={st['fallback_ok']}")
    print(f"[V5] quarteiroes total={len(all_blocks)} pracas={len(parks)}")

    # reserva de POIs grandes: quarteirao inteiro mais proximo
    reserved = {}
    for axp, azp, aid in anchor_pts:
        if any(k in aid for k in LARGE_ANCHOR_KEYS):
            pt = Point(axp, azp)
            dists = [(bl["poly"].distance(pt), i) for i, bl in enumerate(all_blocks)]
            dists.sort()
            if dists and dists[0][0] <= 60:
                reserved[dists[0][1]] = aid
    print(f"[V5] POIs grandes reservados: {len(reserved)}")

    lots = []
    lid = 0
    for i, bl in enumerate(all_blocks):
        polys = lots_in_block(bl["poly"], bl["_uso"], bl["_macro"], rng, reserved.get(i))
        for p in polys:
            if p.area < 100:
                continue
            lid += 1
            d = lot_dict(p, bl["_uso"], lid, bl["_macro"], reserved.get(i))
            d["id"] = lid
            lots.append(d)
    for pk in parks:
        if pk["poly"].area < 100:
            continue
        lid += 1
        d = lot_dict(pk["poly"], "civico", lid, pk["_macro"])
        d["id"] = lid
        lots.append(d)
    # lote-ancora dos demais POIs pela frente mais proxima (<=30 m)
    claimed = {l["poi_anchor"] for l in lots if l.get("poi_anchor")}
    for axp, azp, aid in anchor_pts:
        if aid in claimed:
            continue
        pt = Point(axp, azp)
        best, bestd = None, 31.0
        for l in lots:
            if l.get("poi_anchor"):
                continue
            d = Polygon(l["poligono"]).distance(pt)
            if d < bestd:
                bestd, best = d, l
        if best is not None:
            best["poi_anchor"] = aid
            claimed.add(aid)
    anchored = len(claimed)
    print(f"[V5] lotes={len(lots)} anchors_em_lote={anchored}/33")

    # ruas: esqueleto do espaco livre entre quarteiroes dentro do dominio
    GS = 5.0; GN = int(WORLD / GS)
    dom_img = Image.new("L", (GN, GN), 0)
    ImageDraw.Draw(dom_img).polygon([(x / GS, y / GS) for x, y in (domain.exterior.coords if isinstance(domain, Polygon) else [])], fill=1) \
        if isinstance(domain, Polygon) else None
    if not isinstance(domain, Polygon):
        for gp in as_polys(domain):
            ImageDraw.Draw(dom_img).polygon([(x / GS, y / GS) for x, y in gp.exterior.coords], fill=1)
    dom_mask = np.asarray(dom_img) > 0
    # espaco viario so no entorno dos bairros (evita ruas-esqueleto em vazios nao urbanizados)
    near_img = Image.new("L", (GN, GN), 0)
    nd = ImageDraw.Draw(near_img)
    for b in bairros:
        grown = b["poly"].buffer(22)
        for gp in as_polys(grown):
            nd.polygon([(x / GS, y / GS) for x, y in gp.exterior.coords], fill=1)
    dom_mask = dom_mask & (np.asarray(near_img) > 0)
    blk_img = Image.new("L", (GN, GN), 0)
    bd = ImageDraw.Draw(blk_img)
    for bl in all_blocks:
        bd.polygon([(x / GS, y / GS) for x, y in bl["poly"].exterior.coords], fill=1)
    for pk in parks:
        bd.polygon([(x / GS, y / GS) for x, y in pk["poly"].exterior.coords], fill=1)
    blk_mask = np.asarray(blk_img) > 0
    street_space = dom_mask & ~blk_mask
    print("[V5] afinando esqueleto das ruas...")
    skel = thin_zhang_suen(street_space)
    from scipy import ndimage
    dist_grid = ndimage.distance_transform_edt(street_space)
    traced = trace_skeleton(skel, dist_grid)
    arterials = [(pts, w) for pts, w in traced if w >= 17]
    rest = [(pts, w) for pts, w in traced if w < 17]
    print(f"[V5] ruas tracadas={len(traced)} arteriais={len(arterials)}")

    round_metrics = [{"rodada": 0, "nome": "bairros", **bstats},
                     {"rodada": 1, "nome": "quarteiroes", "n": len(all_blocks), "pracas": len(parks),
                      "fallback_total": sum(s["fallback_ok"] for s in block_stats)}]
    for old in os.listdir(os.path.join(OUT_DIR, "cells")):
        os.remove(os.path.join(OUT_DIR, "cells", old))
    write_cells_v5([arterials, rest], lots, zones, anchor_pts, anchors, seed, round_metrics)
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    print(f"[V5] FINAL celulas={len(glob_cells())} lotes={len(lots)} anchors={anchored}/33 SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")
    make_preview(bairros, all_blocks, lots, arterials, rest, anchor_pts, bstats)


def write_cells_v5(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics):
    """Mesmo schema de celulas da v1/v4, gravando em data/roadmesh_v5 (NAO reusar
    o write_cells da v4: ele escreve nos globals dela)."""
    CELL_M = 50.0; GRID = 100
    cells_dir = os.path.join(OUT_DIR, "cells")
    os.makedirs(cells_dir, exist_ok=True)
    for old in os.listdir(cells_dir):
        os.remove(os.path.join(cells_dir, old))
    cells_data = {}
    def entry(cx, cy):
        return cells_data.setdefault((cx, cy), {"lotes": [], "ruas": [], "pois": []})
    for lot in lots:
        cx_lot, cz_lot = lot["_centro"]
        cx = min(GRID - 1, max(0, int(cx_lot // CELL_M))); cy = min(GRID - 1, max(0, int(cz_lot // CELL_M)))
        entry(cx, cy)["lotes"].append({k: v for k, v in lot.items() if k != "_centro"})
    total_km = 0.0
    for r_i, sts in enumerate(streets_by_round):
        classe = "asfalto_novo" if r_i == 0 else "asfalto_gasto"
        for pts, width in sts:
            total_km += sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)) / 1000.0
            seen = set()
            for i in range(len(pts) - 1):
                x0, x1, z0, z1 = seg_cell_range(pts[i], pts[i + 1])
                for cx in range(x0, x1 + 1):
                    for cy in range(z0, z1 + 1):
                        seg = clip_segment_to_cell(pts[i], pts[i + 1], cx, cy)
                        if not seg:
                            continue
                        key = (tuple(seg[0]), tuple(seg[1]))
                        if key in seen:
                            continue
                        seen.add(key)
                        entry(cx, cy)["ruas"].append({"classe": classe, "largura": round(float(width), 1), "pts": [list(seg[0]), list(seg[1])]})
    for axp, azp, aid in anchor_pts:
        cx = min(GRID - 1, int(axp // CELL_M)); cy = min(GRID - 1, int(azp // CELL_M))
        nome = next(a["nome"] for a in anchors if a["id"] == aid)
        entry(cx, cy)["pois"].append({"centro_m": [axp, azp], "id": aid, "nome": nome})
    index_cells = {}
    for (cx, cy), content in sorted(cells_data.items()):
        bx, by = cx // 5, cy // 5
        code = zones.get((bx, by), "")
        cell_obj = {"celula": [cx, cy], "celula_m": CELL_M, "lotes": content["lotes"],
                    "pois": content["pois"], "ruas": content["ruas"], "zona_macro": [bx, by, code]}
        fname = f"cell_{cx:02d}_{cy:02d}.json"
        with open(os.path.join(cells_dir, fname), "w", encoding="utf-8") as fp:
            json.dump(cell_obj, fp, ensure_ascii=False, separators=(",", ":"))
        index_cells[f"{cx},{cy}"] = {"arquivo": f"cells/{fname}", "lotes": len(content["lotes"]),
                                     "pois": [p["id"] for p in content["pois"]], "ruas": len(content["ruas"])}
    anchored = len({lot["poi_anchor"] for lot in lots if lot.get("poi_anchor")})
    index = {"versao": 5, "gerador": "tools/gen_roadmesh_v5.py", "seed": seed,
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": anchored,
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km_total": round(total_km, 1), "rodadas": round_metrics}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))


def glob_cells():
    import glob as _g
    return _g.glob(os.path.join(OUT_DIR, "cells", "*.json"))


def make_preview(bairros, blocks, lots, arterials, rest, anchor_pts, bstats):
    S = 1600
    sc = S / WORLD
    img = Image.new("RGB", (S, S), (22, 26, 22))
    d = ImageDraw.Draw(img, "RGBA")
    for b in bairros:
        d.polygon([(x * sc, y * sc) for x, y in b["poly"].exterior.coords], outline=(255, 210, 90, 200), width=2)
    uso_c = {"residencial": (150, 150, 140), "comercial": (232, 165, 90), "hospedagem": (140, 210, 175),
             "transporte": (120, 165, 255), "civico": (215, 190, 130)}
    for bl in blocks:
        d.polygon([(x * sc, y * sc) for x, y in bl["poly"].exterior.coords], fill=(90, 95, 85, 90), outline=(200, 200, 190, 140), width=1)
    for l in lots:
        pts = [(x * sc, y * sc) for x, y in l["poligono"]]
        col = uso_c.get(l["uso"], (160, 160, 160))
        d.polygon(pts, fill=col + (70,), outline=col + (150,), width=1)
    for pts, _w in rest:
        d.line([(x * sc, y * sc) for x, y in pts], fill=(205, 205, 195, 200), width=1)
    for pts, _w in arterials:
        d.line([(x * sc, y * sc) for x, y in pts], fill=(255, 215, 110, 255), width=2)
    for axp, azp, _aid in anchor_pts:
        d.ellipse([axp * sc - 4, azp * sc - 4, axp * sc + 4, azp * sc + 4], fill=(255, 210, 60), outline=(0, 0, 0))
    d.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    d.text((12, 9), f"MOSAICO V5 — bairros={bstats['n']} quarteiroes={len(blocks)} lotes={len(lots)} (amarelo=avenidas do esqueleto, dots=POIs)", fill=(235, 225, 200))
    img.save(os.path.join(OUT_DIR, "preview_malha_v5.png"))
    print("[V5] preview=data/roadmesh_v5/preview_malha_v5.png")


if __name__ == "__main__":
    main()
