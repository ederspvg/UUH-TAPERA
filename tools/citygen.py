#!/usr/bin/env python3
"""
tools/citygen.py — CITYGEN: gerador unico e isolado de malha urbana ficcional.

Um algoritmo so, do inicio ao fim, em 4 estagios sequenciais (nenhuma
importacao de geradores anteriores; entradas sao apenas DADOS espaciais):

  1) ALTITUDE   Extrai o heightfield de um terreno: PNG 16-bit ou .npy
                exportados da Godot (Terrain3D), diretorio de regioes
                Terrain3D (.res — formato binario do editor; a extracao
                direta exige o terreno construido/exportado, ver
                --height-png/--height-npy), ou sintese procedural FBM
                com elevacoes nomeadas quando nao ha terreno pronto.
  2) HIDROGRAFIA Desenha rios e lagos naturais: calhas escavadas com
                perfil descendente nos guias (JSON canonico) ou, sem
                guias, fluxo D8 sobre o DEM; lagos em bacias com
                contorno organico (harmonicas angulares deterministas).
  3) AREA URBANA Delimita o dominio a partir do zoneamento em quadrantes
                do JSON do mapa (macro_celulas de 250 m: URB/COM/.../MAT).
  4) MALHA      Enxame de agentes: obstaculos virtuais e POIs sorteados
                no MESMO dominio, POIs etiquetados por zona (grade de
                500 m); cada agente nasce numa zona e so visita alvos em
                >=5 outras zonas (10 alvos distantes), navegando por cone
                de direcao com custo de declive/curva/obstaculo/agua e
                deposito de feromonio ponderado pela planicidade.
                Apos n ciclos com evaporacao, as avenidas sao extraidas
                do campo (blur + limiar + esqueleto + grafo proprios).

Uso:
  python tools/citygen.py --map GDD-UUH-TAPERA/mapa-level-design-tapera.json \
      [--crop nw|full] [--seed N] [--cycles 5] [--pois 240] [--agents 30] \
      [--targets 30] [--obstacles 24] [--pct 80] [--thr-abs 0.7] \
      [--height-png f.png | --height-exr f.exr | --height-npy f.npy] \
      [--height-scale 60] [--height-min M] [--height-max M]
Saida: data/citygen_spike/preview_citygen_<crop>.png, stats.json,
       avenues.json, pheromone_<crop>.npy, obstacles.json
"""
import argparse
import collections
import glob
import json
import math
import os
import random
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

CELL = 10.0
WORLD_M = 5000.0
URBAN_CODES = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
DOMAIN_CODES = URBAN_CODES | {"PRQ", "CAS", "CEM"}
ZONE_M = 500.0


# --------------------------------------------------------------------------
# Estagio 1 — altitude (extracao da Godot ou sintese procedural)
# --------------------------------------------------------------------------
def _resample_to(arr, shape):
    if arr.shape == shape:
        return arr.astype(np.float64)
    img = Image.fromarray(((arr - arr.min()) / max(1e-9, arr.max() - arr.min()) * 65535).astype(np.uint16))
    # PIL nao salva I;16 de forma consistente; usa zoom bilinear numerico
    zy = shape[0] / arr.shape[0]; zx = shape[1] / arr.shape[1]
    return ndimage.zoom(arr.astype(np.float64), (zy, zx), order=1)[:shape[0], :shape[1]]


def extract_heightmap(args, n_cells):
    """Retorna H (n x n, metros) e a fonte do dado."""
    shape = (n_cells, n_cells)
    if args.height_npy:
        arr = np.load(args.height_npy)
        return _resample_to(arr, shape), f"npy:{args.height_npy}"
    if args.height_exr:
        # Leitor EXR (float) via OpenCV — exportacao do Terrain3D em EXR
        # preserva a altura absoluta; PNG 16-bit normalizado usa a faixa.
        import cv2
        arr = cv2.imread(args.height_exr, cv2.IMREAD_UNCHANGED)
        if arr is None:
            raise SystemExit(f"[CITYGEN][1-altitude] nao consegui ler EXR: {args.height_exr}")
        arr = arr.astype(np.float64)
        if arr.ndim == 3:
            arr = arr[..., 0]
        if args.height_min is not None and args.height_max is not None and float(arr.max()) <= 1.001:
            arr = args.height_min + arr * (args.height_max - args.height_min)
        return _resample_to(arr, shape), f"exr:{args.height_exr}"
    if args.height_png:
        im = Image.open(args.height_png)
        arr = np.asarray(im).astype(np.float64)
        if arr.ndim == 3:
            arr = arr[..., 0]
        if args.height_min is not None and args.height_max is not None:
            _mx_png = float(arr.max())
            _norm_png = arr / 65535.0 if _mx_png > 255 else arr / 255.0 if _mx_png > 1.001 else arr
            arr = args.height_min + _norm_png * (args.height_max - args.height_min)
        else:
            arr = arr / max(1.0, arr.max()) * args.height_scale
        return _resample_to(arr, shape), f"png:{args.height_png}"
    if args.godot_terrain_dir:
        # Terrain3D guarda a altura em regioes .res (formato binario do
        # editor). A extracao fiel pede o heightmap exportado pela Godot;
        # sem ele, seguimos para a sintese e avisamos.
        res_files = [f for f in os.listdir(args.godot_terrain_dir) if f.endswith(".res")]
        print(f"[CITYGEN][estagio1] diretorio Godot com {len(res_files)} regioes .res: "
              "extracao direta do binario nao suportada; exporte o heightmap "
              "(PNG 16-bit ou .npy) ou use a sintese procedural.")
    # Sintese procedural FBM (qualquer cidade: relevo + elevacoes nomeadas)
    rng = np.random.RandomState(args.seed % (2 ** 31))
    H = np.zeros(shape)
    total_w = 0.0
    for res, wgt in ((4, 1.0), (8, 0.8), (16, 0.6), (32, 0.45), (64, 0.3), (128, 0.2), (256, 0.12)):
        small = rng.rand(res, res)
        zoomed = ndimage.zoom(small, (shape[0] / res, shape[1] / res), order=3)
        H += wgt * zoomed[:shape[0], :shape[1]]
        total_w += wgt
    H = H / total_w
    H = 6.0 + H * 46.0
    H = ndimage.uniform_filter(H, size=3)
    return H, "sintese-procedural"


def apply_named_elevations(H, zones, seed):
    """Elevacoes canonicas Tapera a partir dos quadrantes CAS/CEM do JSON."""
    cents = {}
    for (bx, by), code in zones.items():
        cents.setdefault(code, []).append((bx * 250 + 125.0, by * 250 + 125.0))
    Yg, Xg = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    X = Xg * CELL + CELL / 2; Z = Yg * CELL + CELL / 2
    def bump(cx, cz, sx, sz, amp, ang):
        dx = X - cx; dz = Z - cz
        ca, sa = math.cos(ang), math.sin(ang)
        xr = dx * ca + dz * sa; zr = -dx * sa + dz * ca
        return amp * np.exp(-((xr ** 2) / (2 * sx ** 2) + (zr ** 2) / (2 * sz ** 2)))
    for code, (sx, sz, amp, ang) in {"CAS": (540, 360, 24.0, 0.5), "CEM": (380, 280, 9.0, -0.3)}.items():
        pts = cents.get(code)
        if not pts:
            continue
        cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
        H = H + bump(cx, cz, sx, sz, amp, ang)
    # plato suave no topo CAS (centroide dos quadrantes CAS)
    pts = cents.get("CAS")
    if pts:
        cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
        d2 = (X - cx) ** 2 + (Z - cz) ** 2
        disc = d2 <= 170 ** 2
        if disc.any():
            top = float(np.median(H[disc]))
            mask = np.exp(-d2 / (2 * 190 ** 2))
            H = H * (1 - 0.65 * mask) + top * (0.65 * mask)
    return H


# --------------------------------------------------------------------------
# Estagio 2 — hidrografia natural (guias do JSON + D8)
# --------------------------------------------------------------------------
def _isotonic_decreasing(y, w):
    # PAVA com pilha: funde blocos enquanto houver violacao (prev < atual)
    vals = []; wts = []; cnts = []
    for yi, wi in zip(y, w):
        vals.append(float(yi)); wts.append(float(wi)); cnts.append(1)
        while len(vals) >= 2 and vals[-2] < vals[-1]:
            tw = wts[-2] + wts[-1]
            vals[-2] = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / tw
            wts[-2] = tw; cnts[-2] += cnts[-1]
            vals.pop(); wts.pop(); cnts.pop()
    out = []
    for v, c in zip(vals, cnts):
        out.extend([v] * c)
    return out


def lake_contour_pts(lake, seed):
    x0 = lake["x_range"][0] * 50; x1 = (lake["x_range"][1] + 1) * 50
    y0 = lake["y_range"][0] * 50; y1 = (lake["y_range"][1] + 1) * 50
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    rng = random.Random(seed ^ (zlib.crc32(str(lake.get("id", "lago")).encode()) & 0xFFFFFFFF))
    ks = (2, 3, 5, 8); amps = (0.16, 0.11, 0.07, 0.04)
    ph = [rng.uniform(0, 2 * math.pi) for _ in ks]
    pts = []
    for k in range(48):
        th = 2 * math.pi * k / 48
        rm = 1.0 + sum(a * math.sin(h * th + p) for a, h, p in zip(amps, ks, ph))
        pts.append((cx + rx * rm * math.cos(th), cy + ry * rm * math.sin(th)))
    return pts


def build_hydrography(H, mapa, seed):
    """Escava calhas/lagos dos guias e devolve (H2, info) com corregos D8."""
    H = H.copy()
    n = H.shape[0]
    Yg, Xg = np.mgrid[0:n, 0:n]
    X = Xg * CELL + CELL / 2; Z = Yg * CELL + CELL / 2
    Hs = ndimage.uniform_filter(H, size=5)
    def sample_h(x, z):
        ix = min(n - 1, max(0, int(x // CELL))); iy = min(n - 1, max(0, int(z // CELL)))
        return float(Hs[iy, ix])
    hydro = mapa.get("hidrografia_camada_0", {}) if mapa else {}
    def cell_pt(c):
        return (c[0] * 50 + 25.0, c[1] * 50 + 25.0)
    guides = []
    rp = hydro.get("rio_principal", {})
    if rp.get("percurso_celulas"):
        guides.append({"id": rp.get("id", "RIO"), "pts": [cell_pt(c) for c in rp["percurso_celulas"]],
                       "depth": 4.0, "half": 16.0, "bank": 9.0})
    for t in hydro.get("tributarios", []):
        if t.get("percurso_celulas"):
            guides.append({"id": t.get("id", "TRIB"), "pts": [cell_pt(c) for c in t["percurso_celulas"]],
                           "depth": 2.5, "half": 8.0, "bank": 6.0})
    offsets = [(dx, dz, math.hypot(dx, dz)) for dz in range(-70, 71, 10) for dx in range(-70, 71, 10)
               if math.hypot(dx, dz) <= 70]
    for g in guides:
        pts = g["pts"]
        raw = np.array([sample_h(x, z) for x, z in pts])
        seglen = np.array([math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                           for i in range(len(pts) - 1)])
        w = np.maximum(seglen, 1.0)
        iso = np.array(_isotonic_decreasing(raw, np.concatenate([[w[0]], w])), dtype=np.float64)
        target = np.minimum(iso - g["depth"], raw)
        for i in range(len(target) - 2, -1, -1):
            if target[i] < target[i + 1] + 0.2:
                target[i] = target[i + 1] + 0.2
        cum = np.concatenate([[0.0], np.cumsum(seglen)])
        total = cum[-1] or 1.0
        samples = []
        s = 0.0
        while s <= total:
            seg_i = min(len(pts) - 2, int(np.searchsorted(cum, s, side="right") - 1))
            tt = (s - cum[seg_i]) / (seglen[seg_i] or 1.0)
            samples.append((pts[seg_i][0] + (pts[seg_i + 1][0] - pts[seg_i][0]) * tt,
                            pts[seg_i][1] + (pts[seg_i + 1][1] - pts[seg_i][1]) * tt,
                            float(np.interp(s, cum, target))))
            s += 10.0
        g["perfil_m"] = [[round(float(a), 1), round(float(b), 1), round(float(c), 1)] for a, b, c in samples]
        for (x, z, e) in samples:
            cx_i = int(x // CELL); cz_i = int(z // CELL)
            for dx, dz, dist in offsets:
                ix = cx_i + dx // 10; iy = cz_i + dz // 10
                if not (0 <= ix < n and 0 <= iy < n):
                    continue
                if dist <= g["half"]:
                    cand = e
                else:
                    tt2 = (dist - g["half"]) / (70.0 - g["half"])
                    cand = e + g["bank"] * (tt2 * tt2 * (3 - 2 * tt2))
                if cand < H[iy, ix]:
                    H[iy, ix] = cand
    lakes_info = []
    for l in hydro.get("lagos", []):
        x0 = l["x_range"][0] * 50; x1 = (l["x_range"][1] + 1) * 50
        y0 = l["y_range"][0] * 50; y1 = (l["y_range"][1] + 1) * 50
        ix0, ix1 = int(x0 // CELL), int(x1 // CELL); iy0, iy1 = int(y0 // CELL), int(y1 // CELL)
        floor = float(np.percentile(H[iy0:iy1, ix0:ix1], 7)) - 6.0
        contour = lake_contour_pts(l, seed)
        lpoly = Polygon(contour); lring = lpoly.exterior
        bx0, by0, bx1, by1 = lpoly.bounds
        pad = 110
        jx0 = max(0, int((bx0 - pad) // CELL)); jx1 = min(n - 1, int((bx1 + pad) // CELL))
        jy0 = max(0, int((by0 - pad) // CELL)); jy1 = min(n - 1, int((by1 + pad) // CELL))
        for iy in range(jy0, jy1 + 1):
            for ix in range(jx0, jx1 + 1):
                pt = Point(ix * CELL + 5, iy * CELL + 5)
                if lpoly.covers(pt):
                    cand = floor
                else:
                    dd = lring.distance(pt)
                    if dd > pad:
                        continue
                    tt3 = dd / pad
                    cand = floor + 15.0 * (tt3 * tt3 * (3 - 2 * tt3))
                if cand < H[iy, ix]:
                    H[iy, ix] = cand
        lakes_info.append({"id": l.get("id"), "piso_m": round(floor, 1),
                           "contorno_m": [[round(float(a), 1), round(float(b), 1)] for a, b in contour]})
    H = 0.85 * H + 0.15 * ndimage.uniform_filter(H, size=3)
    minors = derive_streams_d8(H)
    return H, {"guias": [{"id": g["id"], "perfil_m": g["perfil_m"]} for g in guides],
               "lagos": lakes_info, "corregos_derivados": minors}


def derive_streams_d8(H):
    nh, nw = H.shape
    order = np.argsort(H.ravel())[::-1]
    down = np.full(H.size, -1, dtype=np.int32)
    acc = np.ones(H.size, dtype=np.float64)
    nbrs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    for flat in order:
        y = int(flat // nw); x = int(flat % nw)
        cur = H[y, x]; best = -1; besth = cur - 1e-6
        for dy, dx in nbrs:
            ny, nx = y + dy, x + dx
            if 0 <= nx < nw and 0 <= ny < nh and H[ny, nx] < besth:
                besth = H[ny, nx]; best = ny * nw + nx
        down[flat] = best
        if best >= 0:
            acc[best] += acc[flat]
    # tracinhos a jusante a partir das celulas de maior acumulacao
    starts = np.argsort(acc)[::-1]
    starts = [int(s) for s in starts if acc[s] >= 1500][:400]
    visited = set()
    streams = []
    for s0 in starts:
        if s0 in visited:
            continue
        path = []
        cur = s0
        while cur >= 0 and cur not in visited:
            visited.add(cur)
            path.append((float((cur % nw) * CELL + 5), float((cur // nw) * CELL + 5)))
            if len(path) > 4 and acc[cur] < 300:
                break
            cur = int(down[cur])
            if len(path) > 600:
                break
        if len(path) >= 8:
            _acc_max = float(acc[s0])
            streams.append({"pts": [[round(a, 1), round(b, 1)] for a, b in path],
                            "comprimento_m": round(sum(math.hypot(path[i+1][0]-path[i][0], path[i+1][1]-path[i][1])
                                                        for i in range(len(path)-1))),
                            "acumulacao_max_celulas": int(_acc_max),
                            "largura_m": round(3.0 + min(4.0, _acc_max / 3000.0), 1)})
    return streams


# --------------------------------------------------------------------------
# Estagio 3 — delimitacao da area urbana (quadrantes do JSON)
# --------------------------------------------------------------------------
def parse_quadrants(mapa):
    """(bx, by) -> codigo a partir de macro_malha_camada_0.linhas_y (250 m)."""
    zones = {}
    linhas = mapa["macro_malha_camada_0"]["linhas_y"]
    for row_i, line in enumerate(linhas):
        codes = []; tok = ""
        for ch in str(line):
            if ch == "[":
                tok = ""
            elif ch == "]":
                codes.append(tok.strip())
            elif ch.isalpha():
                tok += ch
        for bx, code in enumerate(codes[:20]):
            zones[(bx, row_i)] = code
    return zones


def macro_at(zones, x, z):
    bx = min(19, max(0, int(x // 250))); by = min(19, max(0, int(z // 250)))
    return zones.get((bx, by), "MAT")


# --------------------------------------------------------------------------
# Estagio 4 — malha urbana por enxame (dominio unico, zonas, feromonio)
# --------------------------------------------------------------------------
def rasterize_polys(polys, W, Hh, ox, oy):
    img = Image.new("L", (W, Hh), 0)
    dr = ImageDraw.Draw(img)
    for gp in polys:
        if gp is None or gp.is_empty:
            continue
        geoms = list(gp.geoms) if gp.geom_type == "MultiPolygon" else [gp]
        for part in geoms:
            pts = [((x - ox) / CELL, (y - oy) / CELL) for x, y in part.exterior.coords]
            if len(pts) >= 3:
                dr.polygon(pts, fill=1)
    return np.asarray(img) > 0


def _as_polys(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    out = []
    for part in getattr(g, "geoms", []):
        out.extend(_as_polys(part))
    return out


def thin_zhang_suen(img):
    I = img.astype(np.uint8).copy()
    changed = True
    it = 0
    while changed and it < 400:
        it += 1; changed = False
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


def prune_spurs(skel, max_cells=12):
    skel = skel.copy()
    for _pass in range(3):
        ys, xs = np.nonzero(skel)
        pix = set(zip(xs.tolist(), ys.tolist()))
        def neigh(p):
            x, y = p
            return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                    if (dx or dy) and (x + dx, y + dy) in pix]
        deg = {p: len(neigh(p)) for p in pix}
        to_remove = set()
        for p in pix:
            if deg[p] != 1:
                continue
            path = [p]; prev = None; cur = p; steps = 0
            while True:
                ns = [q for q in neigh(cur) if q != prev]
                if not ns:
                    break
                q = ns[0]
                if deg[q] >= 3:
                    if steps + 1 <= max_cells:
                        to_remove.update(path)
                    break
                path.append(q); prev, cur = cur, q; steps += 1
                if steps > max_cells:
                    break
        if not to_remove:
            break
        for (x, y) in to_remove:
            skel[y, x] = False
    return skel


def _dp_simplify(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1.0
        dmax, imax = -1.0, -1
        for i in range(a + 1, b):
            d = abs((pts[i][0] - ax) * dy - (pts[i][1] - ay) * dx) / L
            if d > dmax:
                dmax, imax = d, i
        if dmax > tol and imax > 0:
            keep[imax] = True
            stack.append((a, imax)); stack.append((imax, b))
    return [pts[i] for i in range(len(pts)) if keep[i]]


def build_graph(skel, dist_grid):
    """Grafo no→no do esqueleto (clusters de juncao contraidos)."""
    ys, xs = np.nonzero(skel)
    pix = set(zip(xs.tolist(), ys.tolist()))
    def neigh(p):
        x, y = p
        return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                if (dx or dy) and (x + dx, y + dy) in pix]
    deg = {p: len(neigh(p)) for p in pix}
    node_pix = {p for p, d in deg.items() if d != 2}
    cluster_id = {}; clusters = []
    for p in node_pix:
        if p in cluster_id:
            continue
        cid = len(clusters); stack = [p]; cluster_id[p] = cid; members = []
        while stack:
            q = stack.pop(); members.append(q)
            for r in neigh(q):
                if r in node_pix and r not in cluster_id:
                    cluster_id[r] = cid; stack.append(r)
        clusters.append(members)
    edges = []; visited = set(); covered = set()
    for ci, members in enumerate(clusters):
        for p in members:
            covered.add(p)
            for q in neigh(p):
                if cluster_id.get(q) == ci or (p, q) in visited:
                    continue
                path = [p, q]
                visited.add((p, q)); visited.add((q, p)); covered.add(q)
                prev, cur = p, q
                while cluster_id.get(cur) is None:
                    ns = [r for r in neigh(cur) if r != prev]
                    if not ns:
                        break
                    r = ns[0]
                    visited.add((cur, r)); visited.add((r, cur))
                    path.append(r); covered.add(r)
                    prev, cur = cur, r
                    if len(path) > 20000:
                        break
                edges.append(path)
    remaining = set(pix) - covered
    while remaining:
        start = next(iter(remaining))
        path = [start]; prev = None; cur = start
        while True:
            ns = [r for r in neigh(cur) if r != prev]
            if not ns:
                break
            r = ns[0]
            if r == start:
                break
            path.append(r); prev, cur = cur, r
            if len(path) > 20000:
                break
        for p in path:
            remaining.discard(p)
        if len(path) >= 3:
            edges.append(path)
    cent = {}
    for members in clusters:
        cxm = sum(p[0] for p in members) / len(members)
        cym = sum(p[1] for p in members) / len(members)
        cen_m = ((cxm + 0.5) * CELL, (cym + 0.5) * CELL)
        for p in members:
            cent[p] = cen_m
    out = []
    for path in edges:
        pts_m = [((x + 0.5) * CELL, (y + 0.5) * CELL) for x, y in path]
        if path and path[0] in cent:
            pts_m[0] = cent[path[0]]
        if path and path[-1] in cent:
            pts_m[-1] = cent[path[-1]]
        simp = _dp_simplify(pts_m, 8.0)
        if len(simp) < 2:
            continue
        wds = [float(dist_grid[min(dist_grid.shape[0] - 1, max(0, y)), min(dist_grid.shape[1] - 1, max(0, x))]) * 2 * CELL
               for x, y in path]
        out.append((simp, float(np.median(wds)) if wds else 10.0))
    return out


def gen_obstacles(rng, count, domain_cells, water_union):
    """Obstaculos virtuais sorteados SOBRE o mesmo dominio dos POIs."""
    obs = []
    tries = 0
    cells = list(domain_cells)
    while len(obs) < count and tries < count * 60:
        tries += 1
        cx_i, cy_i = cells[rng.randrange(len(cells))]
        cx, cy = cx_i * CELL + 5, cy_i * CELL + 5
        kind = rng.choice(["quad", "tri", "disk"])
        ang0 = rng.uniform(0, math.pi)
        pts = []
        if kind == "disk":
            r0 = rng.uniform(85, 140)
            for k in range(14):
                th = 2 * math.pi * k / 14
                r = r0 * rng.uniform(0.75, 1.25)
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        elif kind == "quad":
            hw, hh = rng.uniform(80, 130), rng.uniform(80, 130)
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
                jx, jy = dx * rng.uniform(0.8, 1.2), dy * rng.uniform(0.8, 1.2)
                pts.append((cx + jx * math.cos(ang0) - jy * math.sin(ang0),
                            cy + jx * math.sin(ang0) + jy * math.cos(ang0)))
        else:
            for k in range(3):
                th = ang0 + 2 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
                r = rng.uniform(110, 165)
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        poly = Polygon(pts)
        if not poly.is_valid or poly.area < 12000:
            continue
        if poly.intersects(water_union.buffer(25)):
            continue
        if any(poly.intersection(q).area > 0.25 * poly.area for q in obs):
            continue
        obs.append(poly)
    return obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--map", default=os.path.join(ROOT_DIR(), "GDD-UUH-TAPERA", "mapa-level-design-tapera.json"))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--crop", choices=["nw", "full"], default="nw")
    ap.add_argument("--cycles", type=int, default=5)
    ap.add_argument("--pois", type=int, default=240)
    ap.add_argument("--agents", type=int, default=30)
    ap.add_argument("--targets", type=int, default=30)
    ap.add_argument("--obstacles", type=int, default=24)
    ap.add_argument("--pct", type=float, default=80.0)
    ap.add_argument("--thr-abs", type=float, default=0.7,
                    help="limiar absoluto de feromonio (blur); negativo usa o percentil --pct")
    ap.add_argument("--height-png", default="")
    ap.add_argument("--height-exr", default="")
    ap.add_argument("--height-npy", default="")
    ap.add_argument("--height-scale", type=float, default=60.0)
    ap.add_argument("--height-min", type=float, default=None)
    ap.add_argument("--height-max", type=float, default=None)
    ap.add_argument("--godot-terrain-dir", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    sys.stdout.reconfigure(line_buffering=True)

    seed = args.seed or 20261229
    rng = random.Random(seed)
    crop_box = (0.0, 0.0, 2500.0, 2500.0) if args.crop == "nw" else (0.0, 0.0, WORLD_M, WORLD_M)
    scale = (crop_box[2] - crop_box[0]) * (crop_box[3] - crop_box[1]) / 6.25e6
    n_cells = int(WORLD_M // CELL)

    mapa = None
    zones = {}
    if args.map and os.path.exists(args.map):
        with open(args.map, encoding="utf-8") as fp:
            mapa = json.load(fp)
        zones = parse_quadrants(mapa)

    # ---- Estagio 1: altitude
    H, fonte_alt = extract_heightmap(args, n_cells)
    if zones:
        H = apply_named_elevations(H, zones, seed)
    print(f"[CITYGEN][1-altitude] fonte={fonte_alt} grade={H.shape} "
          f"cota=[{H.min():.1f},{H.max():.1f}]")

    # ---- Estagio 2: hidrografia
    H, hydro = build_hydrography(H, mapa, seed)
    print(f"[CITYGEN][2-hidrografia] guias={len(hydro['guias'])} lagos={len(hydro['lagos'])} "
          f"corregos_d8={len(hydro['corregos_derivados'])}")

    # recorte de trabalho
    ix0, iy0 = int(crop_box[0] // CELL), int(crop_box[1] // CELL)
    ix1, iy1 = int(crop_box[2] // CELL), int(crop_box[3] // CELL)
    Hc = H[iy0:iy1, ix0:ix1]
    Hh, W = Hc.shape
    ox, oy = crop_box[0], crop_box[1]

    # poligonos de agua (guias + lagos organicos + corregos D8)
    def cell_pt(c):
        return (c[0] * 50 + 25.0, c[1] * 50 + 25.0)
    water_parts = []
    if mapa:
        hydro_in = mapa.get("hidrografia_camada_0", {})
        rp = hydro_in.get("rio_principal", {})
        if rp.get("percurso_celulas"):
            water_parts.append(LineString([cell_pt(c) for c in rp["percurso_celulas"]]).buffer(15))
        for t in hydro_in.get("tributarios", []):
            if t.get("percurso_celulas"):
                water_parts.append(LineString([cell_pt(c) for c in t["percurso_celulas"]]).buffer(9))
    lake_polys = [Polygon(l["contorno_m"]) for l in hydro["lagos"]]
    for lp in lake_polys:
        water_parts.append(lp.buffer(6))
    for _ms in hydro["corregos_derivados"]:
        if len(_ms.get("pts", [])) >= 2:
            water_parts.append(LineString(_ms["pts"]).buffer(float(_ms.get("largura_m", 4.0)) * 1.8 + 4.0))
    water_union = unary_union(water_parts) if water_parts else Polygon()
    lake_union = unary_union([lp.buffer(8) for lp in lake_polys]) if lake_polys else Polygon()

    # ---- Estagio 3: dominio urbano unico (quadrantes do JSON)
    dev_mask = np.zeros((Hh, W), dtype=bool)
    for iy in range(Hh):
        for ix in range(W):
            dev_mask[iy, ix] = macro_at(zones, ox + ix * CELL + 5, oy + iy * CELL + 5) in DOMAIN_CODES
    print(f"[CITYGEN][3-dominio] celulas de dominio={int(dev_mask.sum())} de {W * Hh}")

    # ---- Estagio 4: malha por enxame sobre o dominio
    gy, gx = np.gradient(Hc)
    grade = np.hypot(gx, gy)
    cost = np.minimum(1.0 + 60.0 * grade ** 2, 30.0)
    domain_cells = [(ix, iy) for iy in range(Hh) for ix in range(W) if dev_mask[iy, ix]]
    obstacles = gen_obstacles(rng, int(args.obstacles * scale), domain_cells, water_union)
    obs_mask = rasterize_polys(obstacles, W, Hh, ox, oy)
    water_mask = rasterize_polys([water_union], W, Hh, ox, oy)
    lake_mask = rasterize_polys([lake_union], W, Hh, ox, oy)
    # repulsor de obstaculo com gradiente (nao abraça a borda)
    dist_obs = ndimage.distance_transform_edt(~obs_mask) * CELL
    obs_pen = np.where(obs_mask, 30.0, np.where(dist_obs < 40.0, 30.0 * (1.0 - dist_obs / 40.0), 0.0))
    print(f"[CITYGEN][4-malha] obstaculos={len(obstacles)} area={sum(p.area for p in obstacles)/10000:.1f} ha")

    costL = cost.tolist(); gradeL = grade.tolist()
    obsPenL = obs_pen.tolist()
    waterL = water_mask.tolist(); lakeL = lake_mask.tolist()
    pher = [[0.0] * W for _ in range(Hh)]

    def zone_of(x, y):
        return (int(x // ZONE_M), int(y // ZONE_M))

    def gen_pois(rng_p, count):
        pts = []  # (x, y, zona)
        buckets = {}
        tries = 0
        dom = domain_cells
        while len(pts) < count and tries < count * 60:
            tries += 1
            cx_i, cy_i = dom[rng_p.randrange(len(dom))]
            x = ox + cx_i * CELL + rng_p.uniform(0, CELL)
            y = oy + cy_i * CELL + rng_p.uniform(0, CELL)
            ix, iy = int((x - ox) // CELL), int((y - oy) // CELL)
            if obs_mask[iy, ix] or water_mask[iy, ix] or lake_mask[iy, ix]:
                continue
            if grade[iy, ix] > 0.40:
                continue
            _bk = (int(x // 120), int(y // 120)); _ok = True
            for _dx in (-1, 0, 1):
                for _dy in (-1, 0, 1):
                    for (pxx, pyy, _zz) in buckets.get((_bk[0] + _dx, _bk[1] + _dy), []):
                        if math.hypot(x - pxx, y - pyy) < 120:
                            _ok = False; break
            if not _ok:
                continue
            z = zone_of(x, y)
            pts.append((x, y, z))
            buckets.setdefault(_bk, []).append((x, y, z))
        return pts

    offsets_deg = (-70, -52, -35, -17, 0, 17, 35, 52, 70)
    total_steps = 0
    last_pois = []
    out_dir = args.out or os.path.join(ROOT_DIR(), "data", "citygen_spike")
    os.makedirs(out_dir, exist_ok=True)
    # UPD-137 (ordem do Mestre): a cada NOVA simulacao, zerar o feromonio ANTES
    # do ciclo 1 e apagar checkpoints/filter de corridas anteriores — o campo
    # so persiste entre ciclos DENTRO desta simulacao.
    pher = [[0.0] * W for _ in range(Hh)]
    for _stale_fw in glob.glob(os.path.join(out_dir, "pheromone_cycle*.npy")) + \
            glob.glob(os.path.join(out_dir, f"pheromone_{args.crop}.npy")):
        os.remove(_stale_fw)
    print("[CITYGEN][4-malha] feromonio zerado antes do ciclo 1 (simulacao nova)", flush=True)
    for cycle in range(args.cycles):
        pois = gen_pois(rng, int(args.pois * scale))
        last_pois = pois
        if len(pois) < 30:
            print(f"[CITYGEN][4-malha] ciclo {cycle}: POIs insuficientes ({len(pois)})")
            break
        by_zone = {}
        for p in pois:
            by_zone.setdefault(p[2], []).append(p)
        if cycle > 0:
            pher = (np.asarray(pher) * 0.55).tolist()
        cycle_steps = 0
        for _ag in range(int(args.agents * scale)):
            # UPD-138 (ordem do Mestre): agente nasce na BORDA do mapa, nunca no centro
            _edge_pois = [p for p in pois if p[0] <= crop_box[0] + 200 or p[0] >= crop_box[2] - 200
                          or p[1] <= crop_box[1] + 200 or p[1] >= crop_box[3] - 200]
            spawn = (_edge_pois[rng.randrange(len(_edge_pois))] if _edge_pois
                     else pois[rng.randrange(len(pois))])
            z0 = spawn[2]
            other_zones = [z for z in by_zone if z != z0]
            rng.shuffle(other_zones)
            # UPD-134 (ordem do Mestre): sequencia sorteada E a rota obrigatoria
            # (alvo1 -> alvo2 -> ... -> ultimo), sem reordenar por proximidade;
            # alvos consecutivos a >=600 m (recua p/ 450/300/150 so se a zona
            # nao tiver candidato), medidos a partir do ponto anterior (spawn).
            targets = []
            _prev_t = (spawn[0], spawn[1])
            zi = 0; _guard_t = 0
            while len(targets) < args.targets and other_zones and _guard_t < 600:
                _guard_t += 1
                z = other_zones[zi % len(other_zones)]; zi += 1
                pick = None
                for _min_d_t in (800.0, 600.0, 400.0, 250.0):
                    cand = [p for p in by_zone[z]
                            if math.hypot(p[0] - _prev_t[0], p[1] - _prev_t[1]) >= _min_d_t and p not in targets]
                    if cand:
                        pick = cand[rng.randrange(len(cand))]
                        break
                if pick is None:
                    continue
                targets.append(pick); _prev_t = (pick[0], pick[1])
            ordered = targets
            px, py = spawn[0], spawn[1]
            _tabu_agent = collections.deque(maxlen=60)
            heading = rng.uniform(0, math.pi * 2)
            for (tx, ty, _tz) in ordered:
                # UPD-135 (ordem do Mestre): navegar pela REDE de POIs — entre
                # o alvo da perna e a posicao atual, saltar de POI em POI (o
                # mais proximo a <=450 m que reduz a distancia ao alvo);
                # a direcao continua decidida pelo cone de custos local.
                leg = 0
                _visited_wp = set()
                def _next_hop(_posx, _posy):
                    _d_tgt_h = math.hypot(tx - _posx, ty - _posy)
                    _best_hop = None
                    for _cand_p in pois:
                        _key_h = (round(_cand_p[0]), round(_cand_p[1]))
                        if _key_h in _visited_wp:
                            continue
                        _d_p_h = math.hypot(_cand_p[0] - _posx, _cand_p[1] - _posy)
                        if _d_p_h > 450.0 or _d_p_h < 45.0:
                            continue
                        _d_pt_h = math.hypot(_cand_p[0] - tx, _cand_p[1] - ty)
                        if _d_pt_h >= _d_tgt_h - 20.0:
                            continue
                        _score_h = _d_p_h + 0.5 * _d_pt_h
                        if _best_hop is None or _score_h < _best_hop[0]:
                            _best_hop = (_score_h, _cand_p)
                    return _best_hop[1] if _best_hop else (tx, ty, _tz)
                _wp = _next_hop(px, py)
                _best_d = math.hypot(_wp[0] - px, _wp[1] - py); _stagn = 0
                while math.hypot(tx - px, ty - py) > 18 and leg < 1200:
                    if math.hypot(_wp[0] - px, _wp[1] - py) <= 40:
                        _visited_wp.add((round(_wp[0]), round(_wp[1])))
                        _wp = _next_hop(px, py)
                        _best_d = math.hypot(_wp[0] - px, _wp[1] - py); _stagn = 0
                    leg += 1; cycle_steps += 1
                    _d_now = math.hypot(_wp[0] - px, _wp[1] - py)
                    if _d_now < _best_d - 5:
                        _best_d = _d_now; _stagn = 0
                    else:
                        _stagn += 1
                        if _stagn > 120:
                            heading += rng.choice([-1.9, -1.2, 1.2, 1.9])
                            _stagn = 0; _best_d = _d_now
                    best_c, best_h = None, heading
                    for off_deg in offsets_deg:
                        hh = heading + math.radians(off_deg)
                        ch, sh = math.cos(hh), math.sin(hh)
                        c = abs(off_deg) * 0.02
                        for k in range(1, 6):
                            xx = px + ch * CELL * k; yy = py + sh * CELL * k
                            ix = int((xx - ox) // CELL); iy = int((yy - oy) // CELL)
                            if not (0 <= ix < W and 0 <= iy < Hh):
                                c += 1000.0; break
                            c += costL[iy][ix] + obsPenL[iy][ix]
                            if lakeL[iy][ix]:
                                c += 120.0
                            elif waterL[iy][ix]:
                                c += 25.0
                            _pv = pher[iy][ix]
                            c -= 4.0 * (_pv / (_pv + 4.0)) if _pv > 0 else 0.0
                        c += 0.35 * math.hypot(_wp[0] - (px + ch * CELL * 5), _wp[1] - (py + sh * CELL * 5))
                        if best_c is None or c < best_c:
                            best_c, best_h = c, hh
                    heading = best_h
                    px += math.cos(heading) * CELL; py += math.sin(heading) * CELL
                    ix = int((px - ox) // CELL); iy = int((py - oy) // CELL)
                    # UPD-133 (ordem do Mestre): sem deposito em passo sem
                    # progresso rumo ao alvo — rondar nao vota no mapa.
                    if 0 <= ix < W and 0 <= iy < Hh:
                        # UPD-134: sem redeposito nas ultimas 60 celulas do mesmo agente (tabu)
                        _cell_tabu = (ix, iy)
                        if math.hypot(_wp[0] - px, _wp[1] - py) < _d_now - 0.01 and _cell_tabu not in _tabu_agent:
                            g = gradeL[iy][ix]
                            pher[iy][ix] += 1.0 / (1.0 + 30.0 * g * g)
                        _tabu_agent.append(_cell_tabu)
        total_steps += cycle_steps
        # checkpoint por ciclo: feromonio em disco + log imediato (nunca mais progresso invisivel)
        np.save(os.path.join(out_dir, f"pheromone_cycle{cycle}.npy"), np.asarray(pher, dtype=np.float32))
        print(f"[CITYGEN][4-malha] ciclo {cycle}: POIs={len(pois)} passos={cycle_steps} "
              f"feromonio_max={max(max(r) for r in pher):.1f} checkpoint=pheromone_cycle{cycle}.npy", flush=True)

    pher_np = np.asarray(pher, dtype=np.float32)
    field = ndimage.gaussian_filter(pher_np, 0.8)
    if args.thr_abs is not None and args.thr_abs >= 0:
        thr = float(args.thr_abs)
        _thr_mode = "absoluto"
    else:
        pos_vals = field[field > 0]
        thr = float(np.percentile(pos_vals, args.pct)) if pos_vals.size else 0.0
        _thr_mode = f"percentil{args.pct:.0f}"
    mask = (field >= thr) & ~lake_mask & ~obs_mask
    _lab_e, _n_e = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
    if _n_e:
        _sizes_e = np.bincount(_lab_e.ravel()); _sizes_e[0] = 0
        mask = _sizes_e[_lab_e] >= 40
    skel = prune_spurs(thin_zhang_suen(mask), max_cells=12)
    dist_grid = ndimage.distance_transform_edt(mask)
    edges = build_graph(skel, dist_grid)
    edges_w = [([(round(float(x - ox), 1), round(float(y - oy), 1)) for x, y in pts], w) for pts, w in edges]
    _km = sum(sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1))
              for p, _w in edges_w)
    parent = {}
    def _find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    _comp_km = {}
    for _pts_e, _w_e in edges_w:
        for _a_e, _b_e in zip(_pts_e, _pts_e[1:]):
            _ka_e = (round(float(_a_e[0]), 1), round(float(_a_e[1]), 1)); _kb_e = (round(float(_b_e[0]), 1), round(float(_b_e[1]), 1))
            _ra_e, _rb_e = _find(_ka_e), _find(_kb_e)
            if _ra_e != _rb_e:
                parent[_ra_e] = _rb_e
    for _pts_e, _w_e in edges_w:
        _r_e = _find((round(float(_pts_e[0][0]), 1), round(float(_pts_e[0][1]), 1)))
        _comp_km[_r_e] = _comp_km.get(_r_e, 0.0) + sum(
            math.hypot(_pts_e[i + 1][0] - _pts_e[i][0], _pts_e[i + 1][1] - _pts_e[i][1]) for i in range(len(_pts_e) - 1))
    _sizes_e = sorted(_comp_km.values(), reverse=True)
    stats = {"fonte_altitude": fonte_alt, "limiar_feromonio": round(thr, 2), "limiar_modo": _thr_mode,
             "avenidas_km": round(_km / 1000, 2), "segmentos": len(edges_w),
             "componentes": len(_sizes_e), "maior_componente_km": round((_sizes_e[0] / 1000 if _sizes_e else 0), 2),
             "obstaculos": len(obstacles), "ciclos": args.cycles,
             "pois_por_ciclo": len(last_pois), "passos_totais": int(total_steps),
             "corregos_d8": len(hydro["corregos_derivados"])}
    print(f"[CITYGEN] limiar={thr:.2f} avenidas={_km/1000:.1f} km segmentos={len(edges_w)} "
          f"componentes={len(_sizes_e)} maior={(_sizes_e[0]/1000 if _sizes_e else 0):.1f} km")

    # ---- preview limpo (so camadas desta ferramenta)
    S = 1500
    sc = S / (crop_box[2] - crop_box[0])
    def T(x, y):
        return ((x - crop_box[0]) * sc, (y - crop_box[1]) * sc)
    img = Image.new("RGB", (S, S), (22, 26, 22))
    d = ImageDraw.Draw(img, "RGBA")
    _hn = ((Hc - Hc.min()) / max(1e-6, (Hc.max() - Hc.min())) * 255).astype(np.uint8)
    _cpx = CELL * sc
    for iy in range(Hh):
        for ix in range(W):
            v = int(_hn[iy, ix])
            d.rectangle([ix * _cpx, iy * _cpx, ix * _cpx + _cpx + 1, iy * _cpx + _cpx + 1],
                        fill=(30 + v // 3, 38 + v // 3, 30 + v // 4))
    for (_mbx, _mby), _mcode in zones.items():
        if _mcode == "MAT":
            _x0, _y0 = T(_mbx * 250, _mby * 250); _x1, _y1 = T((_mbx + 1) * 250, (_mby + 1) * 250)
            if _x1 > 0 and _y1 > 0 and _x0 < S and _y0 < S:
                d.rectangle([_x0, _y0, _x1, _y1], outline=(90, 110, 90, 120), width=1)
    for iy in range(Hh):
        for ix in range(W):
            _pv = float(field[iy, ix])
            if _pv > thr * 0.35:
                _a = min(1.0, _pv / max(thr, 1e-6))
                d.rectangle([ix * _cpx, iy * _cpx, ix * _cpx + _cpx + 1, iy * _cpx + _cpx + 1],
                            fill=(255, int(140 * _a), int(40 * (1 - _a)), int(200 * _a)))
    for gp in _as_polys(water_union):
        d.polygon([T(x, y) for x, y in gp.exterior.coords], fill=(70, 130, 200, 120))
    for ob in obstacles:
        d.polygon([T(x - ox, y - oy) for x, y in ob.exterior.coords], outline=(255, 70, 70, 255), width=2)
    for _pts_e, _w_e in edges_w:
        d.line([T(x, y) for x, y in _pts_e], fill=(130, 255, 150, 255), width=2)
    _zone_colors = [(255, 255, 255), (255, 90, 90), (90, 200, 255), (255, 220, 90), (140, 255, 140),
                    (255, 140, 255), (255, 170, 90), (160, 160, 255), (120, 255, 220), (255, 110, 170),
                    (190, 255, 120), (200, 200, 200)]
    for (pxx, pyy, _zz) in last_pois:
        _col_pv = _zone_colors[(_zz[0] * 7 + _zz[1] * 3) % len(_zone_colors)]
        _pxx, _pyy = T(pxx - ox, pyy - oy)
        d.ellipse([_pxx - 3, _pyy - 3, _pxx + 3, _pyy + 3], fill=_col_pv + (255,))
    d.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    d.text((12, 9), f"CITYGEN MARCO1 — avenidas {_km/1000:.1f} km (verde claro) | feromonio {_thr_mode}={thr:.2f} | obstaculos virtuais | POIs coloridos por zona",
           fill=(235, 225, 200))
    out_dir = args.out or os.path.join(ROOT_DIR(), "data", "citygen_spike")
    os.makedirs(out_dir, exist_ok=True)
    out_png = os.path.join(out_dir, f"preview_citygen_{args.crop}.png")
    img.save(out_png)
    np.save(os.path.join(out_dir, f"pheromone_{args.crop}.npy"), pher_np)
    with open(os.path.join(out_dir, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "avenues.json"), "w", encoding="utf-8") as fp:
        json.dump([{"pts": [[round(float(x), 1), round(float(y), 1)] for x, y in p], "largura": round(float(w), 1)}
                   for p, w in edges_w], fp, ensure_ascii=False)
    with open(os.path.join(out_dir, "obstacles.json"), "w", encoding="utf-8") as fp:
        json.dump([[[round(float(x), 1), round(float(y), 1)] for x, y in ob.exterior.coords] for ob in obstacles],
                  fp, ensure_ascii=False)
    with open(os.path.join(out_dir, "hydro.json"), "w", encoding="utf-8") as fp:
        json.dump(hydro, fp, ensure_ascii=False)
    print(f"[CITYGEN] preview={out_png} stats={stats}")


def ROOT_DIR():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    main()
