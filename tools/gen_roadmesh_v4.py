#!/usr/bin/env python3
"""
tools/gen_roadmesh_v4.py — malha viaria por CAMINHOS DE MENOR CUSTO (UPD-108).

Algoritmo do Mestre (refinado): (0) gera o heightfield macro 5x5 km de Tapera
(reuso do fbm_2d do gen_terrain, platon urbano por macro-zona); (1) rodada-espinha
percorre os 33 POIs; (2) N rodadas com origens/destinos aleatorios, zonas proibidas
temporarias (circulos deformados) refeitas a cada rodada, e caminhos A* sobre o
raster com custo = distancia x zona x penalidade de inclinacao direcional x
desconto sobre rua existente (forma juncoes/loops em vez de trilhas paralelas).
UPD-109: penalidade anti-paralelo no A* (cruzar pode, andar paralelo nao),
zonas tipo 1/2 menores e mais numerosas (tipo 2 sobre caminhos existentes)
e poda de duplicatas coladas ao final.
UPD-110: passo paralelo PROIBIDO no A*, segmento encerrado ao juntar em rua
existente (conector) e volume das rodadas tardias cortado pela metade.
UPD-111: auditoria de conectividade dos destinos (reparo por conectores a
componente principal) e lote-ancora pela frente mais proxima.
Inclinacao acima do grau maximo da rodada = proibida. Falha de um destino ->
registra e segue (retry de outra origem nas rodadas seguintes). Cada rodada grava
preview cumulativo. Saida: data/roadmesh_v4/ (schema de celulas v1 + heightfield).
Deterministico por semente (cityplan_seed + 17).

Uso: python tools/gen_roadmesh_v4.py [--seed N] [--rounds K] [--no-lots]
"""
import argparse
import hashlib
import heapq
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cityplan import parse_macro, collect_anchors, clip_segment_to_cell, seg_cell_range, MAP_PATH  # noqa: E402
from gen_terrain import fbm_2d, box_blur  # noqa: E402
from gen_roadmesh_v2 import macro_code, point_in_quad  # noqa: E402
from gen_roadmesh_v3 import polyline_walker, dist_pt_seg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "roadmesh_v4")
CELLS_DIR = os.path.join(OUT_DIR, "cells")
CELL_M = 50.0
GRID = 100
WORLD = 5000.0
N = 500              # raster de custo: 10 m/celula
CELL = WORLD / N
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
LOTE_FRENTE = {"COM": (14, 26), "URB": (8, 17), "HSP": (11, 21), "SHP": (17, 32), "ROD": (17, 32), "BIB": (13, 24)}
USO = {"COM": "comercial", "URB": "residencial", "HSP": "hospedagem", "SHP": "comercial", "ROD": "transporte", "BIB": "civico"}
RECUO = {"COM": 1.5, "URB": 2.5, "HSP": 3.0, "SHP": 4.0, "ROD": 4.0, "BIB": 4.0}
ZONE_COST = {"URB": 1.0, "COM": 1.0, "ROD": 1.0, "SHP": 1.1, "HSP": 1.1, "BIB": 1.0, "MAT": 2.4, "FER": 3.5}

ROUND_CFG = [
    # nome, origens, destinos/origem, sep_min_m, grau_max, peso_inclinacao, largura,
    # n_tipo1, raio_tipo1, n_tipo2, raio_tipo2, desconto_rua_existente, peso_antiparalelo
    ("arteriais", 4, 12, 800, 0.08, 3.0, 12.0, 14, (70, 170), 6, (50, 120), 0.85, 6.0),
    ("coletoras", 6, 10, 500, 0.10, 2.5, 9.0, 18, (60, 150), 8, (45, 110), 0.70, 7.0),
    ("locais", 7, 6, 260, 0.12, 2.0, 7.0, 22, (50, 130), 10, (40, 100), 0.55, 8.0),
    ("locais_dens", 5, 3, 180, 0.12, 2.0, 7.0, 26, (45, 120), 12, (35, 90), 0.50, 8.0),
    ("vielas", 6, 3, 110, 0.15, 1.6, 5.0, 30, (40, 110), 12, (30, 80), 0.45, 8.0),
    ("conectores", 7, 2, 85, 0.15, 1.6, 5.0, 30, (40, 100), 14, (30, 75), 0.40, 8.0),
]
PARALLEL_RADIUS_CELLS = 2   # ~20 m: alem disso, rua paralela de quarteirao nao e afetada
ROUND_COLORS = [(255, 190, 70), (255, 140, 90), (140, 220, 255), (170, 255, 170), (230, 230, 230), (255, 170, 220), (255, 90, 255)]


# ------------------------------------------------------------------ heightfield
def build_heightfield(zones, seed):
    fbm = fbm_2d(N, octaves=6, base_res=4, seed=seed + 100)
    ridge = 1.0 - np.abs(fbm * 2.0 - 1.0)
    xs = np.linspace(0, 1, N, dtype=np.float32)
    east = (xs ** 2) * 55.0 * (0.45 + fbm)          # serra a leste
    base = 3.0 + 22.0 * fbm + 18.0 * ridge + east
    low = box_blur(fbm.astype(np.float32), 18)
    mid = box_blur(fbm.astype(np.float32), 5)
    plateau = 2.0 + 20.0 * low + 10.0 * mid
    umask = np.zeros((N, N), dtype=np.float32)
    for by in range(20):
        for bx in range(20):
            if zones.get((bx, by), "MAT") in URBAN:
                umask[by * 25:(by + 1) * 25, bx * 25:(bx + 1) * 25] = 1.0
    umask = np.clip(box_blur(box_blur(umask, 10), 10), 0, 1)
    h = base * (1.0 - 0.88 * umask) + plateau * (0.88 * umask)
    return h.astype(np.float32), umask


# ------------------------------------------------------------------ A*
def astar(H, base_cost, discount, forbidden, start, goal, grade_max, slope_w,
          road_tx=None, road_ty=None, road_dist=None, par_w=0.0):
    """start/goal = (ix, iy) celulas. Retorna lista de celulas ou None.
    Anti-paralelo (UPD-109): perto de rua existente, passo com rumo paralelo a
    tangente dela paga penalidade ~par_w; cruzando (rumo ortogonal) nao paga."""
    sx, sy = start
    gx, gy = goal
    if forbidden[gy, gx] or forbidden[sy, sx]:
        return None
    def h_est(x, y):
        return math.hypot(x - gx, y - gy) * CELL * 0.55   # ponderado (desconto sobre rua < 1)
    gscore = {(sx, sy): 0.0}
    came = {}
    heap = [(h_est(sx, sy), 0.0, sx, sy)]
    dirs = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
            (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))]
    while heap:
        _f, g, x, y = heapq.heappop(heap)
        if g > gscore.get((x, y), math.inf):
            continue
        if (x, y) == (gx, gy):
            path = [(x, y)]
            while (x, y) in came:
                x, y = came[(x, y)]
                path.append((x, y))
            return path[::-1]
        hcur = H[y, x]
        for dx, dy, mult in dirs:
            nx_, ny_ = x + dx, y + dy
            if not (0 <= nx_ < N and 0 <= ny_ < N) or forbidden[ny_, nx_]:
                continue
            step = CELL * mult
            grade = abs(float(H[ny_, nx_]) - float(hcur)) / step
            if grade > grade_max:
                continue
            pen = 1.0 + slope_w * (grade / 0.05) ** 2
            if par_w > 0 and road_dist is not None and road_dist[ny_, nx_] <= PARALLEL_RADIUS_CELLS:
                tx = float(road_tx[ny_, nx_]); ty = float(road_ty[ny_, nx_])
                if tx != 0.0 or ty != 0.0:
                    cosang = abs((dx * tx + dy * ty)) / mult   # tangente unitaria; mult = |passo| em celulas
                    if cosang > 0.90 and (nx_, ny_) != (gx, gy):
                        continue   # UPD-110: passo paralelo a rua existente = PROIBIDO (cruzar pode)
                    near_w = 1.0 - 0.25 * float(road_dist[ny_, nx_])
                    pen *= 1.0 + par_w * (cosang ** 3) * near_w
            ng = g + step * float(base_cost[ny_, nx_]) * pen * float(discount[ny_, nx_])
            if ng < gscore.get((nx_, ny_), math.inf):
                gscore[(nx_, ny_)] = ng
                came[(nx_, ny_)] = (x, y)
                heapq.heappush(heap, (ng + h_est(nx_, ny_), ng, nx_, ny_))
    return None


def cells_to_meters(cells):
    return [((ix + 0.5) * CELL, (iy + 0.5) * CELL) for ix, iy in cells]


def dp_simplify(pts, tol):
    if len(pts) <= 2:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        ax, az = pts[a]; bx, bz = pts[b]
        dx, dz = bx - ax, bz - az
        L = math.hypot(dx, dz) or 1e-9
        worst, wi = tol, -1
        for i in range(a + 1, b):
            d = abs((pts[i][0] - ax) * dz - (pts[i][1] - az) * dx) / L
            if d > worst:
                worst, wi = d, i
        if wi >= 0:
            keep[wi] = True
            stack.append((a, wi)); stack.append((wi, b))
    return [p for p, k in zip(pts, keep) if k]


def chaikin(pts, iters=1):
    for _ in range(iters):
        out = [pts[0]]
        for i in range(len(pts) - 1):
            ax, az = pts[i]; bx, bz = pts[i + 1]
            out.append((0.75 * ax + 0.25 * bx, 0.75 * az + 0.25 * bz))
            out.append((0.25 * ax + 0.75 * bx, 0.25 * az + 0.75 * bz))
        out.append(pts[-1])
        pts = out
    return pts


def path_valid(pts, H, forbidden, grade_max):
    """Amostra a polilinha a cada ~10 m: fora de proibida e inclinacao <= 1,5x o grau."""
    for i in range(len(pts) - 1):
        ax, az = pts[i]; bx, bz = pts[i + 1]
        L = math.hypot(bx - ax, bz - az)
        steps = max(1, int(L / CELL))
        for j in range(steps + 1):
            x = ax + (bx - ax) * j / steps
            z = az + (bz - az) * j / steps
            ix = min(N - 1, max(0, int(x // CELL))); iy = min(N - 1, max(0, int(z // CELL)))
            if forbidden[iy, ix]:
                return False
            if j > 0:
                px, pz = ax + (bx - ax) * (j - 1) / steps, az + (bz - az) * (j - 1) / steps
                pix = min(N - 1, max(0, int(px // CELL))); piy = min(N - 1, max(0, int(pz // CELL)))
                step = math.hypot(x - px, z - pz) or CELL
                if abs(float(H[iy, ix]) - float(H[piy, pix])) / step > grade_max * 1.5:
                    return False
    return True


def smooth_path(cells, H, forbidden, grade_max):
    pts = cells_to_meters(cells)
    simp = dp_simplify(pts, 9.0)
    smooth = chaikin(simp, 1)
    if path_valid(smooth, H, forbidden, grade_max):
        return smooth
    if path_valid(simp, H, forbidden, grade_max):
        return simp
    return pts[::3] + [pts[-1]]


def apply_discount(discount, cells, value=0.38):
    for ix, iy in cells:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                x, y = ix + dx, iy + dy
                if 0 <= x < N and 0 <= y < N:
                    if discount[y, x] > value:
                        discount[y, x] = value


def apply_road(road_tx, road_ty, road_dist, cells):
    """Rasteriza a tangente do caminho e dilata a distancia ate PARALLEL_RADIUS_CELLS."""
    n = len(cells)
    for i, (ix, iy) in enumerate(cells):
        ax, ay = cells[max(0, i - 1)]
        bx, by = cells[min(n - 1, i + 1)]
        vx, vy = bx - ax, by - ay
        L = math.hypot(vx, vy)
        if L < 1e-9:
            continue
        tx, ty = vx / L, vy / L
        if road_dist[iy, ix] > 0:
            road_dist[iy, ix] = 0
            road_tx[iy, ix] = tx; road_ty[iy, ix] = ty
    for ix, iy in cells:
        for dy in range(-PARALLEL_RADIUS_CELLS, PARALLEL_RADIUS_CELLS + 1):
            for dx in range(-PARALLEL_RADIUS_CELLS, PARALLEL_RADIUS_CELLS + 1):
                d = int(round(math.hypot(dx, dy)))
                if d > PARALLEL_RADIUS_CELLS or d == 0:
                    continue
                x, y = ix + dx, iy + dy
                if 0 <= x < N and 0 <= y < N and d < road_dist[y, x]:
                    road_dist[y, x] = d
                    road_tx[y, x] = road_tx[iy, ix]; road_ty[y, x] = road_ty[iy, ix]


def truncate_on_merge(cells, road_tx, road_ty, road_dist):
    """UPD-110: se o caminho JUNTA numa rua existente (contato com angulo <45 deg
    com a tangente dela), o segmento encerra ali como conector — nao continua
    junto. Cruzamento ortogonal atravessa e segue. Retorna (cells, truncou)."""
    if len(cells) < 8:
        return cells, False
    for i in range(3, len(cells) - 1):
        ix, iy = cells[i]
        if road_dist[iy, ix] != 0:
            continue
        tx = float(road_tx[iy, ix]); ty = float(road_ty[iy, ix])
        if tx == 0.0 and ty == 0.0:
            continue
        ax, ay = cells[i - 3]
        vx, vy = ix - ax, iy - ay
        L = math.hypot(vx, vy)
        if L < 1e-9:
            continue
        if abs(vx * tx + vy * ty) / L > 0.7:
            return cells[:i + 1], True
    return cells, False


# ------------------------------------------------------------------ zonas proibidas
def deformed_zone(rng, rmin, rmax, center=None, jitter=80.0):
    if center is not None:
        cx = min(WORLD - 60, max(60, center[0] + rng.uniform(-jitter, jitter)))
        cz = min(WORLD - 60, max(60, center[1] + rng.uniform(-jitter, jitter)))
    else:
        cx = rng.uniform(150, WORLD - 150)
        cz = rng.uniform(150, WORLD - 150)
    R = rng.uniform(rmin, rmax)
    harm = [(rng.uniform(0.08, 0.28), rng.randint(2, 4), rng.uniform(0, 2 * math.pi)) for _ in range(3)]
    pts = []
    for k in range(48):
        th = 2 * math.pi * k / 48
        r = R * (1.0 + sum(a * math.sin(n * th + ph) for a, n, ph in harm))
        pts.append((cx + r * math.cos(th), cz + r * math.sin(th)))
    return pts


def rasterize_zones(zones_pts):
    mask = np.zeros((N, N), dtype=bool)
    from PIL import Image as _Img, ImageDraw as _Draw
    img = _Img.new("L", (N, N), 0)
    d = _Draw.Draw(img)
    for pts in zones_pts:
        d.polygon([(x / CELL, z / CELL) for x, z in pts], fill=1)
    return np.asarray(img) > 0


# ------------------------------------------------------------------ previews
def base_image(H):
    S = 1500
    hn = (H - H.min()) / max(1e-6, (H.max() - H.min()))
    img = np.zeros((N, N, 3), dtype=np.uint8)
    for c in range(3):
        lo = [46, 58, 48][c]; hi = [196, 182, 148][c]
        img[:, :, c] = (lo + (hi - lo) * hn * 255 / 255).astype(np.uint8)
    im = Image.fromarray(img).resize((S, S), Image.Resampling.BILINEAR).convert("RGBA")
    return im, S


def draw_preview(base, S, streets_by_round, cur_idx, zones_pts, origins, dests, anchor_pts, title, out_path):
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    sc = S / WORLD
    for r_i, sts in enumerate(streets_by_round):
        for pts, _w in sts:
            col = ROUND_COLORS[r_i % len(ROUND_COLORS)] if r_i == cur_idx else (205, 205, 195, 110)
            wd = 3 if r_i == cur_idx else 1
            d.line([(x * sc, z * sc) for x, z in pts], fill=col + (255,) if r_i == cur_idx else col, width=wd)
    for pts in zones_pts:
        d.polygon([(x * sc, z * sc) for x, z in pts], fill=(255, 60, 60, 70), outline=(255, 80, 80, 220), width=2)
    for (ox, oz) in origins:
        d.ellipse([ox * sc - 6, oz * sc - 6, ox * sc + 6, oz * sc + 6], fill=(255, 60, 200), outline=(0, 0, 0))
    for (dx_, dz_) in dests:
        d.ellipse([dx_ * sc - 5, dz_ * sc - 5, dx_ * sc + 5, dz_ * sc + 5], fill=(255, 220, 60), outline=(0, 0, 0))
    for axp, azp, _aid in anchor_pts:
        d.ellipse([axp * sc - 3, azp * sc - 3, axp * sc + 3, azp * sc + 3], fill=(255, 255, 255), outline=(0, 0, 0))
    d.rectangle([0, 0, S, 36], fill=(12, 14, 18))
    d.text((14, 10), title, fill=(235, 225, 200))
    img.convert("RGB").save(out_path)


def poly_len(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--rounds", type=int, default=len(ROUND_CFG), help="quantas rodadas aleatorias rodar (apos a espinha)")
    ap.add_argument("--no-lots", action="store_true")
    args = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 17)
    rng = random.Random(seed)
    os.makedirs(CELLS_DIR, exist_ok=True)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors = collect_anchors(mapa)
    anchor_pts = [(a["cx"] * CELL_M + 25.0, a["az"] if False else a["cy"] * CELL_M + 25.0, a["id"]) for a in anchors]

    H, _um = build_heightfield(zones, seed)
    hmin, hmax = float(H.min()), float(H.max())
    Image.fromarray(((H - hmin) / (hmax - hmin) * 65535).astype(np.uint16)).save(os.path.join(OUT_DIR, "heightfield16.png"))
    with open(os.path.join(OUT_DIR, "heightfield_meta.json"), "w", encoding="utf-8") as fp:
        json.dump({"mundo_m": WORLD, "celula_m": CELL, "grade": N, "h_min": round(hmin, 1), "h_max": round(hmax, 1),
                   "seed_heightfield": seed + 100, "nota": "relevo macro pre-achatamento (UPD-108); tiles 256m existentes seguem em assets/terrain"}, fp, ensure_ascii=False, indent=1)
    print(f"[V4] heightfield {N}x{N} h={hmin:.1f}..{hmax:.1f} m")

    base_cost = np.ones((N, N), dtype=np.float32)
    urban_points = []
    gy, gx = np.gradient(H)
    slope_mag = np.hypot(gx, gy) / CELL
    for iy in range(N):
        for ix in range(N):
            code, _b1, _b2 = macro_code(zones, (ix + 0.5) * CELL, (iy + 0.5) * CELL)
            base_cost[iy, ix] = ZONE_COST.get(code, 1.8)
            if code in URBAN and slope_mag[iy, ix] < 0.30:
                urban_points.append((ix, iy))

    trunc_counter = [0]
    discount = np.ones((N, N), dtype=np.float32)
    road_tx = np.zeros((N, N), dtype=np.float32)
    road_ty = np.zeros((N, N), dtype=np.float32)
    road_dist = np.full((N, N), 99, dtype=np.int16)
    streets_by_round = []   # lista de listas de (pts_m, largura)
    round_metrics = []
    base_img, S = base_image(H)

    def run_chain(origin_cell, dest_cells, cfg_grade, cfg_slope, forbidden, width, disc_value=0.5, par_w=5.0):
        """Cadeia gulosa: sempre o destino nao-visitado mais proximo do ponto atual."""
        cur = origin_cell
        todo = list(dest_cells)
        polylines = []
        reached = failed = 0
        while todo:
            cur_m = ((cur[0] + 0.5) * CELL, (cur[1] + 0.5) * CELL)
            todo.sort(key=lambda dc: math.hypot((dc[0] + 0.5) * CELL - cur_m[0], (dc[1] + 0.5) * CELL - cur_m[1]))
            goal = todo.pop(0)
            cells = astar(H, base_cost, discount, forbidden, cur, goal, cfg_grade, cfg_slope,
                          road_tx, road_ty, road_dist, par_w)
            if cells is None:
                failed += 1
                continue
            reached += 1
            cells, truncou = truncate_on_merge(cells, road_tx, road_ty, road_dist)
            if truncou:
                trunc_counter[0] += 1
            apply_discount(discount, cells, disc_value)
            apply_road(road_tx, road_ty, road_dist, cells)
            polylines.append((smooth_path(cells, H, forbidden, cfg_grade), width))
            cur = goal
        return polylines, reached, failed

    def cell_of(x, z):
        return min(N - 1, max(0, int(x // CELL))), min(N - 1, max(0, int(z // CELL)))

    audit_points = []   # destinos amostrados (auditoria de conectividade, UPD-111)

    # ---- rodada 0: espinha dos 33 POIs a partir da Rodoviaria
    rod = min(anchor_pts, key=lambda a: math.hypot(a[0] - 575, a[1] - 2575))
    spine_dests = [cell_of(axp, azp) for axp, azp, aid in anchor_pts if aid != rod[2]]
    audit_points.extend(spine_dests)
    forbidden0 = rasterize_zones([])
    polylines, reached, failed = run_chain(cell_of(rod[0], rod[1]), spine_dests, 0.10, 2.5, forbidden0, 12.0, 0.70, par_w=5.0)
    streets_by_round.append(polylines)
    km = sum(poly_len(p) for p, _w in polylines) / 1000.0
    round_metrics.append({"rodada": 0, "nome": "espinha_POI", "destinos_ok": reached, "falhas": failed, "km": round(km, 1), "encerrados_em_juncao": trunc_counter[0]})
    draw_preview(base_img, S, streets_by_round, 0, [], [rod[:2]], [(a[0], a[1]) for a in anchor_pts], anchor_pts,
                 f"V4 RODADA 0 espinha POI — {reached}/33 destinos · {km:.1f} km", os.path.join(OUT_DIR, "preview_v4_round0.png"))
    print(f"[V4] rodada 0 espinha_POI: ok={reached} falhas={failed} km={km:.1f}")

    # ---- rodadas aleatorias do Mestre
    for r_i, cfg in enumerate(ROUND_CFG[:args.rounds]):
        name, n_org, n_dst, sep, grade_max, slope_w, width, n1, r1, n2, r2, disc_value, par_w = cfg
        zones_pts = build_round_zones(rng, n1, r1, n2, r2, urban_points, streets_by_round)
        forbidden = rasterize_zones(zones_pts)
        origins = sample_points(rng, urban_points, n_org, sep, forbidden, taken=[])
        taken = list(origins)
        all_streets = []
        tot_ok = tot_fail = 0
        dests_draw = []
        origins_m = [((ix + 0.5) * CELL, (iy + 0.5) * CELL) for ix, iy in origins]
        for org in origins:
            dests = sample_points(rng, urban_points, n_dst, sep * 0.6, forbidden, taken=taken)
            taken.extend(dests)
            audit_points.extend(dests)
            dests_draw.extend(((ix + 0.5) * CELL, (iy + 0.5) * CELL) for ix, iy in dests)
            pls, ok, fail = run_chain(org, dests, grade_max, slope_w, forbidden, width, disc_value, par_w)
            all_streets.extend(pls)
            tot_ok += ok; tot_fail += fail
        streets_by_round.append(all_streets)
        km_r = sum(poly_len(p) for p, _w in all_streets) / 1000.0
        km_tot = sum(poly_len(p) for sts in streets_by_round for p, _w in sts) / 1000.0
        round_metrics.append({"rodada": r_i + 1, "nome": name, "destinos_ok": tot_ok, "falhas": tot_fail,
                              "km_rodada": round(km_r, 1), "km_acumulado": round(km_tot, 1),
                              "encerrados_em_juncao": trunc_counter[0]})
        draw_preview(base_img, S, streets_by_round, r_i + 1, zones_pts, origins_m, dests_draw, anchor_pts,
                     f"V4 RODADA {r_i+1} {name} — ok={tot_ok} falhas={tot_fail} · +{km_r:.1f} km (acum. {km_tot:.1f} km) · vermelho=proibidas da rodada",
                     os.path.join(OUT_DIR, f"preview_v4_round{r_i+1}.png"))
        print(f"[V4] rodada {r_i+1} {name}: ok={tot_ok} falhas={tot_fail} km={km_r:.1f} acum={km_tot:.1f}")
        sys.stdout.flush()

    # ---- auditoria de conectividade: reparo dos destinos sem servico (UPD-111)
    repair_streets, repair_stats = connectivity_repair(streets_by_round, audit_points, H, base_cost,
                                                       discount, road_tx, road_ty, road_dist)
    print(f"[V4] conectividade: auditados={repair_stats['auditados']} sem_servico={repair_stats['sem_servico_inicial']} "
          f"conectores={repair_stats['conectores']} restantes={repair_stats['restantes']} km_reparo={repair_stats['km']}")
    if repair_streets:
        streets_by_round.append(repair_streets)
        r_idx = len(streets_by_round) - 1
        round_metrics.append({"rodada": r_idx, "nome": "reparo_conectividade", **repair_stats})
        draw_preview(base_img, S, streets_by_round, r_idx, [], [], [], anchor_pts,
                     f"V4 RODADA {r_idx} reparo_conectividade — sem_servico={repair_stats['sem_servico_inicial']} "
                     f"conectores={repair_stats['conectores']} restantes={repair_stats['restantes']} · +{repair_stats['km']:.1f} km · magenta=reparo",
                     os.path.join(OUT_DIR, f"preview_v4_round{r_idx}.png"))
    else:
        round_metrics.append({"rodada": len(streets_by_round), "nome": "reparo_conectividade", **repair_stats})

    # ---- poda de duplicatas coladas/paralelas + lotes finais
    streets_by_round, pruned_km = prune_duplicates(streets_by_round)
    print(f"[V4] poda anti-paralelo: {pruned_km:.1f} km fundidos em caminhos anteriores")
    lots = []
    if not args.no_lots:
        lots = build_lots(streets_by_round, zones, anchor_pts, rng)
    write_cells(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics, pruned_km)
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    anchored = len({lot["poi_anchor"] for lot in lots if lot.get("poi_anchor")})
    print(f"[V4] FINAL lotes={len(lots)} anchors_em_lote={anchored}/33 SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")


def build_round_zones(rng, n1, r1, n2, r2, urban_points, streets_by_round):
    """Tipo 1: aleatorias na area urbana. Tipo 2 (UPD-109): centradas SOBRE
    caminhos ja gerados (amostra ponderada por comprimento) — nao movem o
    caminho existente, forcam os proximos a desviar e cruzar escalonado."""
    pts = []
    for _ in range(n1):
        pix, piy = rng.choice(urban_points)
        pts.append(deformed_zone(rng, r1[0], r1[1], ((pix + 0.5) * CELL, (piy + 0.5) * CELL)))
    segs = []
    for sts in streets_by_round:
        for poly, _w in sts:
            for i in range(len(poly) - 1):
                L = math.hypot(poly[i + 1][0] - poly[i][0], poly[i + 1][1] - poly[i][1])
                if L > 0:
                    segs.append((poly[i], poly[i + 1], L))
    if segs:
        total = sum(s[2] for s in segs)
        cum = []
        acc = 0.0
        for s in segs:
            acc += s[2]; cum.append(acc)
        for _ in range(n2):
            target = rng.uniform(0, total)
            lo, hi = 0, len(cum) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cum[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid
            (ax, az), (bx, bz), L = segs[lo]
            t = rng.uniform(0, 1)
            center = (ax + (bx - ax) * t, az + (bz - az) * t)
            pts.append(deformed_zone(rng, r2[0], r2[1], center, jitter=15.0))
    return pts


def prune_duplicates(streets_by_round):
    """Poda (UPD-109): trecho que corre colado (<=14 m) e paralelo (<28 graus)
    a caminho anterior por >=50 m e fundido no anterior — sobram os conectores."""
    BS = 25.0
    buckets = {}
    segs = []

    def add_seg(a, b):
        idx = len(segs)
        segs.append((a, b))
        x0 = int(min(a[0], b[0]) // BS) - 1; x1 = int(max(a[0], b[0]) // BS) + 1
        z0 = int(min(a[1], b[1]) // BS) - 1; z1 = int(max(a[1], b[1]) // BS) + 1
        for cx in range(x0, x1 + 1):
            for cy in range(z0, z1 + 1):
                buckets.setdefault((cx, cy), []).append(idx)

    def add_polyline(pts):
        for i in range(len(pts) - 1):
            if math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) > 0.5:
                add_seg(pts[i], pts[i + 1])

    def is_covered(px, pz, dx, dz):
        bx = int(px // BS); bz = int(pz // BS)
        for cx in (bx - 1, bx, bx + 1):
            for cy in (bz - 1, bz, bz + 1):
                for idx in buckets.get((cx, cy), []):
                    a, b = segs[idx]
                    d, _q = dist_pt_seg(px, pz, a, b)
                    if d <= 14.0:
                        vx, vz = b[0] - a[0], b[1] - a[1]
                        L = math.hypot(vx, vz) or 1.0
                        if abs(dx * vx + dz * vz) / L > 0.883:
                            return True
        return False

    out_by_round = []
    pruned_km = 0.0
    STEP = 10.0
    for r_i, sts in enumerate(streets_by_round):
        out = []
        for pts, width in sts:
            if r_i == 0 or len(pts) < 2:
                out.append((pts, width)); add_polyline(pts)
                continue
            at, total = polyline_walker(pts)
            samples = []
            s = 0.0
            while s < total:
                p, d = at(s)
                samples.append((s, p, d)); s += STEP
            p, d = at(total); samples.append((total, p, d))
            covered = [is_covered(p[0], p[1], d[0], d[1]) for _s, p, d in samples]
            drop = [False] * len(samples)
            i = 0
            while i < len(samples):
                if covered[i]:
                    j = i
                    while j + 1 < len(samples) and covered[j + 1]:
                        j += 1
                    run_len = samples[j][0] - samples[i][0] + STEP
                    if run_len >= 50.0:
                        for k in range(i, j + 1):
                            drop[k] = True
                        pruned_km += (samples[j][0] - samples[i][0]) / 1000.0
                    i = j + 1
                else:
                    i += 1
            if not any(drop):
                out.append((pts, width)); add_polyline(pts)
                continue
            chunk = []
            def flush(chunk):
                if len(chunk) >= 2 and poly_len(chunk) >= 25.0:
                    out.append((chunk, width)); add_polyline(chunk)
            for k, (_s, p, _d) in enumerate(samples):
                if drop[k]:
                    flush(chunk); chunk = []
                else:
                    chunk.append(p)
            flush(chunk)
        out_by_round.append(out)
    return out_by_round, pruned_km


def connectivity_repair(streets_by_round, audit_points, H, base_cost, discount, road_tx, road_ty, road_dist):
    """UPD-111: destino amostrado so conta servido se uma rua passa a <=20 m dele
    na componente principal da rede. Sem servico -> conector A* da rua principal
    ate o ponto (passe 1 com encerramento em juncao; passe 2 sem truncar)."""
    empty = np.zeros((N, N), dtype=bool)
    points = list(dict.fromkeys(audit_points))

    def build_mask(extra_rounds):
        mask = np.zeros((N, N), dtype=bool)
        for sts in list(streets_by_round) + list(extra_rounds):
            for pts, _w in sts:
                for i in range(len(pts) - 1):
                    ax, az = pts[i]; bx, bz = pts[i + 1]
                    L = math.hypot(bx - ax, bz - az)
                    steps = max(1, int(L / 5.0))
                    for j in range(steps + 1):
                        x = ax + (bx - ax) * j / steps; z = az + (bz - az) * j / steps
                        ix = min(N - 1, max(0, int(x // CELL))); iy = min(N - 1, max(0, int(z // CELL)))
                        mask[iy, ix] = True
        return mask

    def main_mask_of(mask):
        labels = np.zeros((N, N), dtype=np.int32)
        best_label, best_size, cur = 0, -1, 0
        for sy in range(N):
            for sx in range(N):
                if not mask[sy, sx] or labels[sy, sx]:
                    continue
                cur += 1
                stack = [(sx, sy)]; labels[sy, sx] = cur; size = 0
                while stack:
                    x, y = stack.pop(); size += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            nx_, ny_ = x + dx, y + dy
                            if 0 <= nx_ < N and 0 <= ny_ < N and mask[ny_, nx_] and not labels[ny_, nx_]:
                                labels[ny_, nx_] = cur; stack.append((nx_, ny_))
                if size > best_size:
                    best_size, best_label = size, cur
        return labels == best_label

    def dilate(mask, r=2):
        pad = np.pad(mask, r)
        out = np.zeros_like(mask)
        for dy in range(2 * r + 1):
            for dx in range(2 * r + 1):
                out |= pad[dy:dy + N, dx:dx + N]
        return out

    def unserved(mm):
        dil = dilate(mm, 2)
        return [c for c in points if not dil[c[1], c[0]]]

    def nearest_road(mm, cell):
        gx, gy = cell
        if mm[gy, gx]:
            return cell
        for r in range(1, 81):
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dy)) != r:
                        continue
                    x, y = gx + dx, gy + dy
                    if 0 <= x < N and 0 <= y < N and mm[y, x]:
                        return (x, y)
        return None

    repair = []
    mm = main_mask_of(build_mask([]))
    initial_unserved = len(unserved(mm))
    for allow_trunc in (True, False):
        for dest in unserved(mm):
            start = nearest_road(mm, dest)
            if start is None:
                continue
            cells = astar(H, base_cost, discount, empty, start, dest, 0.15, 1.6,
                          road_tx, road_ty, road_dist, 8.0)
            if cells is None:
                continue
            if allow_trunc:
                cells, _t = truncate_on_merge(cells, road_tx, road_ty, road_dist)
            apply_discount(discount, cells, 0.5)
            apply_road(road_tx, road_ty, road_dist, cells)
            repair.append((smooth_path(cells, H, empty, 0.15), 5.0))
        mm = main_mask_of(build_mask([repair]))
    remaining = len(unserved(mm))
    stats = {"auditados": len(points), "sem_servico_inicial": initial_unserved,
             "conectores": len(repair), "restantes": remaining,
             "km": round(sum(poly_len(p) for p, _w in repair) / 1000.0, 1)}
    return repair, stats


def sample_points(rng, pool, n, sep, forbidden, taken):
    out = []
    tries = 0
    taken = list(taken)
    while len(out) < n and tries < n * 60 + 60:
        tries += 1
        ix, iy = rng.choice(pool)
        if forbidden[iy, ix]:
            continue
        x, z = (ix + 0.5) * CELL, (iy + 0.5) * CELL
        if any(math.hypot(x - tx, z - tz) < sep for tx, tz in [((a + 0.5) * CELL, (b + 0.5) * CELL) for a, b in taken]):
            continue
        out.append((ix, iy))
        taken.append((ix, iy))
    return out


def build_lots(streets_by_round, zones, anchor_pts, rng):
    from PIL import Image as _Img, ImageDraw as _Draw
    GS = 0.5
    mask = _Img.new("L", (int(WORLD * GS), int(WORLD * GS)), 0)
    md = _Draw.Draw(mask)

    def quad_ok(quad):
        pts = [(x * GS, z * GS) for x, z in quad]
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        x0, x1 = max(0, int(min(xs))), min(mask.width - 1, int(max(xs)) + 1)
        z0, z1 = max(0, int(min(zs))), min(mask.height - 1, int(max(zs)) + 1)
        if x1 <= x0 or z1 <= z0:
            return False
        if mask.crop((x0, z0, x1 + 1, z1 + 1)).getextrema()[1] > 0:
            return False
        md.polygon(pts, fill=1)
        return True

    lots = []
    lid = 0
    claimed = set()

    def try_lot(quad, testada, frente, macro, uso, recuo, centro):
        nonlocal lid
        for axp, azp, aid in anchor_pts:
            if point_in_quad(axp, azp, quad) and aid in claimed:
                return False
        if not quad_ok(quad):
            return False
        poi = None
        for axp, azp, aid in anchor_pts:
            if aid not in claimed and point_in_quad(axp, azp, quad):
                poi = aid; claimed.add(aid); break
        lid += 1
        lots.append({"id": lid, "macro": macro, "uso": uso, "frente": frente, "recuo_m": recuo,
                     "testada": [[round(testada[0][0], 2), round(testada[0][1], 2)], [round(testada[1][0], 2), round(testada[1][1], 2)]],
                     "poligono": [[round(q[0], 2), round(q[1], 2)] for q in quad],
                     "poi_anchor": poi, "_centro": centro})
        return True

    for sts in streets_by_round:
        for pts, width in sts:
            if len(pts) < 2:
                continue
            at, total = polyline_walker(pts)
            for side in (1, -1):
                s = rng.uniform(4, 14)
                while s < total - 10:
                    (mx, mz), (dx, dz) = at(s)
                    code_c, mbx, mby = macro_code(zones, mx - dz * side * 14, mz + dx * side * 14)
                    if code_c not in URBAN:
                        s += rng.uniform(12, 22)
                        continue
                    wmin, wmax = LOTE_FRENTE.get(code_c, (10, 18))
                    fw = rng.uniform(wmin, wmax)
                    if s + fw > total - 2:
                        break
                    depth = rng.uniform(18, 34)
                    pA, dA = at(s); pB, dB = at(s + fw)
                    def off(p, d, dist):
                        return (p[0] - d[1] * side * dist, p[1] + d[0] * side * dist)
                    q0 = off(pA, dA, width / 2 + 0.4); q1 = off(pB, dB, width / 2 + 0.4)
                    q2 = off(pB, dB, width / 2 + 0.4 + depth); q3 = off(pA, dA, width / 2 + 0.4 + depth)
                    centro = ((q0[0] + q2[0]) / 2, (q0[1] + q2[1]) / 2)
                    if try_lot([q0, q1, q2, q3], (q0, q1), [round(-dA[1] * side, 2), round(dA[0] * side, 2)],
                               [mbx, mby], USO.get(code_c, "residencial"), RECUO.get(code_c, 2.5), centro):
                        depth2 = rng.uniform(18, 30)
                        r0 = off(pA, dA, width / 2 + 0.4 + depth + 0.4); r1 = off(pB, dB, width / 2 + 0.4 + depth + 0.4)
                        r2 = off(pB, dB, width / 2 + 0.4 + depth + 0.4 + depth2); r3 = off(pA, dA, width / 2 + 0.4 + depth + 0.4 + depth2)
                        rc = ((r0[0] + r2[0]) / 2, (r0[1] + r2[1]) / 2)
                        code_r, rbx, rby = macro_code(zones, rc[0], rc[1])
                        if code_r in URBAN:
                            try_lot([r0, r1, r2, r3], (r0, r1), [round(dA[1] * side, 2), round(-dA[0] * side, 2)],
                                    [rbx, rby], USO.get(code_r, "residencial"), RECUO.get(code_r, 2.5), rc)
                    s += fw
    # UPD-111: lote-ancora pela FRENTE MAIS PROXIMA — o ponto do POI fica no eixo
    # da rua (a meia-largura do lote), entao a guarda por contencao nunca casa.
    for axp, azp, aid in anchor_pts:
        if aid in claimed:
            continue
        best_lot, best_d = None, 31.0
        for lot in lots:
            if lot.get("poi_anchor"):
                continue
            poly = [tuple(p) for p in lot["poligono"]]
            if point_in_quad(axp, azp, poly):
                d = 0.0
            else:
                d = min(dist_pt_seg(axp, azp, poly[i], poly[(i + 1) % 4])[0] for i in range(4))
            if d < best_d:
                best_d, best_lot = d, lot
        if best_lot is not None:
            best_lot["poi_anchor"] = aid
            claimed.add(aid)
    return lots


def write_cells(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics, pruned_km=0.0):
    for old in os.listdir(CELLS_DIR):
        os.remove(os.path.join(CELLS_DIR, old))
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
            total_km += poly_len(pts) / 1000.0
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
                        entry(cx, cy)["ruas"].append({"classe": classe, "largura": width, "pts": [list(seg[0]), list(seg[1])]})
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
        with open(os.path.join(CELLS_DIR, fname), "w", encoding="utf-8") as fp:
            json.dump(cell_obj, fp, ensure_ascii=False, separators=(",", ":"))
        index_cells[f"{cx},{cy}"] = {"arquivo": f"cells/{fname}", "lotes": len(content["lotes"]),
                                     "pois": [p["id"] for p in content["pois"]], "ruas": len(content["ruas"])}
    anchored = len({lot["poi_anchor"] for lot in lots if lot.get("poi_anchor")})
    index = {"versao": 4, "gerador": "tools/gen_roadmesh_v4.py", "seed": seed,
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": anchored,
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km_total": round(total_km, 1), "poda_km": round(pruned_km, 1), "rodadas": round_metrics}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
