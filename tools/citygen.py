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
import hashlib
import heapq
import glob
import json
import math
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely import set_precision
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import triangulate, unary_union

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


def _smooth_pts(pts, iters=2):
    """Chaikin aberto: guia em escada de celulas vira traco natural curvo."""
    pts = list(pts)
    for _ in range(iters):
        if len(pts) < 3:
            break
        out = [pts[0]]
        for i in range(len(pts) - 1):
            ax, ay = pts[i]; bx, by = pts[i + 1]
            out.append((0.75 * ax + 0.25 * bx, 0.75 * ay + 0.25 * by))
            out.append((0.25 * ax + 0.75 * bx, 0.25 * ay + 0.75 * by))
        out.append(pts[-1])
        pts = out
    return pts


def lake_contour_pts(lake, seed):
    x0 = lake["x_range"][0] * 50; x1 = (lake["x_range"][1] + 1) * 50
    y0 = lake["y_range"][0] * 50; y1 = (lake["y_range"][1] + 1) * 50
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    rng = random.Random(seed ^ (zlib.crc32(str(lake.get("id", "lago")).encode()) & 0xFFFFFFFF))
    ks = (2, 3, 5, 8, 13); amps = (0.16, 0.11, 0.07, 0.045, 0.025)
    ph = [rng.uniform(0, 2 * math.pi) for _ in ks]
    th0 = rng.uniform(0, math.pi); elong = rng.uniform(1.05, 1.25)
    ca0, sa0 = math.cos(th0), math.sin(th0)
    pts = []
    for k in range(72):
        th = 2 * math.pi * k / 72
        rm = 1.0 + sum(a * math.sin(h * th + p) for a, h, p in zip(amps, ks, ph))
        lx = rx * rm * math.cos(th) * elong
        ly = ry * rm * math.sin(th) / math.sqrt(elong)
        pts.append((cx + lx * ca0 - ly * sa0, cy + lx * sa0 + ly * ca0))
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
        guides.append({"id": rp.get("id", "RIO"), "pts": _smooth_pts([cell_pt(c) for c in rp["percurso_celulas"]], 2),
                       "depth": 4.0, "half": 16.0, "bank": 9.0})
    for t in hydro.get("tributarios", []):
        if t.get("percurso_celulas"):
            guides.append({"id": t.get("id", "TRIB"), "pts": _smooth_pts([cell_pt(c) for c in t["percurso_celulas"]], 2),
                           "depth": 2.5, "half": 8.0, "bank": 6.0})
    offsets = [(dx, dz, math.hypot(dx, dz)) for dz in range(-70, 71, 10) for dx in range(-70, 71, 10)
               if math.hypot(dx, dz) <= 70]
    for g in guides:
        pts = list(g["pts"])
        # UPD-147 (ordem do Mestre): MEANDRO — desloca o guia perpendicularmente
        # com senos suaves (desaparece nas pontas); rio/guia reto nao existe.
        _seglen0_m = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
        _cum0_m = np.concatenate([[0.0], np.cumsum(_seglen0_m)])
        _tot0_m = float(_cum0_m[-1]) or 1.0
        _rng_m = random.Random(seed ^ (zlib.crc32(str(g.get("id", "rio")).encode()) & 0xFFFFFFFF))
        _amp_m = 26.0 if g["depth"] >= 4 else 16.0
        _wl_m = _rng_m.uniform(170, 260); _ph_m = _rng_m.uniform(0, 6.28); _ph2_m = _rng_m.uniform(0, 6.28)
        _pts_m = [pts[0]]
        for _i_m in range(1, len(pts) - 1):
            _ax_m, _ay_m = pts[_i_m - 1]; _bx_m, _by_m = pts[_i_m + 1]
            _tx_m, _ty_m = _bx_m - _ax_m, _by_m - _ay_m
            _tl_m = math.hypot(_tx_m, _ty_m) or 1.0
            _tap_m = max(0.0, min(1.0, _cum0_m[_i_m] / 150.0, (_tot0_m - _cum0_m[_i_m]) / 150.0))
            _off_m = _tap_m * _amp_m * (math.sin(2 * math.pi * _cum0_m[_i_m] / _wl_m + _ph_m)
                                        + 0.4 * math.sin(2 * math.pi * _cum0_m[_i_m] / (_wl_m / 2.7) + _ph2_m))
            _pts_m.append((pts[_i_m][0] - _ty_m / _tl_m * _off_m, pts[_i_m][1] + _tx_m / _tl_m * _off_m))
        _pts_m.append(pts[-1])
        pts = _pts_m; g["pts"] = pts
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
            _half_m = g["half"] * ((0.65 + 0.35 * (s / total)) if g["depth"] >= 4 else (0.45 + 0.55 * (s / total)))
            samples.append((pts[seg_i][0] + (pts[seg_i + 1][0] - pts[seg_i][0]) * tt,
                            pts[seg_i][1] + (pts[seg_i + 1][1] - pts[seg_i][1]) * tt,
                            float(np.interp(s, cum, target)), _half_m))
            s += 10.0
        g["perfil_m"] = [[round(float(a), 1), round(float(b), 1), round(float(c), 1)] for a, b, c, _h in samples]
        for (x, z, e, _half_s) in samples:
            cx_i = int(x // CELL); cz_i = int(z // CELL)
            for dx, dz, dist in offsets:
                ix = cx_i + dx // 10; iy = cz_i + dz // 10
                if not (0 <= ix < n and 0 <= iy < n):
                    continue
                if dist <= _half_s:
                    cand = e
                else:
                    tt2 = (dist - _half_s) / (70.0 - _half_s)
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
    # tracinhos a MONTANTE a partir dos outlets (maior acumulacao): segue o
    # vizinho que desagua na celula corrente de maior acumulacao (tributario
    # principal) ate a nascente — tracar a jusante morria curto no outlet.
    # UPD-147 (ordem do Mestre): nascentes em terras altas descendo e se juntando
    # ao rio — limiar baixo (150 cel = 1,5 ha), outlets separados no espaco,
    # tracos longos a montante; sobreposicao alta com corrego ja tracado descarta.
    starts = np.argsort(acc)[::-1]
    starts = [int(s) for s in starts if acc[s] >= 150][:400]
    _starts_sep = []
    for _s_sep in starts:
        _sx_sep = _s_sep % nw; _sy_sep = _s_sep // nw
        if all(((_sx_sep - (_o_sep % nw)) * CELL) ** 2 + ((_sy_sep - (_o_sep // nw)) * CELL) ** 2 > 120.0 ** 2
               for _o_sep in _starts_sep):
            _starts_sep.append(_s_sep)
        if len(_starts_sep) >= 24:
            break
    visited = set()
    streams = []
    for s0 in _starts_sep:
        path = []
        cur = s0
        _prev_visited_cp = set(visited)
        _path_set = set()
        while cur >= 0 and cur not in _path_set:
            _path_set.add(cur)
            visited.add(cur)
            path.append((float((cur % nw) * CELL + 5), float((cur // nw) * CELL + 5)))
            _cy, _cx = int(cur // nw), int(cur % nw)
            _best_up = -1; _best_acc_up = -1.0
            for _dy, _dx in nbrs:
                _ny, _nx = _cy + _dy, _cx + _dx
                if 0 <= _nx < nw and 0 <= _ny < nh:
                    _nidx = _ny * nw + _nx
                    if int(down[_nidx]) == cur and acc[_nidx] > _best_acc_up:
                        _best_acc_up = float(acc[_nidx]); _best_up = _nidx
            if _best_up < 0 or len(path) > 800:
                break
            cur = _best_up
        path.reverse()
        if len(path) >= 12 and len(_path_set & _prev_visited_cp) < 0.8 * len(_path_set):
            visited |= _path_set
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


def _split_holes(poly):
    """Divide um poligono com furos em pecas simples sem furos (extracao por
    triangulacao + fusao gulosa de vizinhos). A exportacao do citygen grava
    um anel por lote: furo exportado cheio virava lote sobreposto (UPD-298)."""
    if not poly.interiors:
        return [poly]
    pieces = []
    for tri in triangulate(poly):
        for part in _as_polys(tri.intersection(poly)):
            if part.area > 1e-9 and not part.interiors:
                pieces.append(part)
    if not pieces:
        return []
    pieces.sort(key=lambda p: -p.area)
    merged = []
    for piece in pieces:
        touched = [i for i, m in enumerate(merged) if m.distance(piece) <= 1e-7]
        placed = False
        if touched:
            cand = piece
            for i in touched:
                cand = cand.union(merged[i])
            if cand.geom_type == "Polygon" and cand.is_valid and not cand.interiors:
                for i in sorted(touched, reverse=True):
                    del merged[i]
                merged.append(cand)
                placed = True
        if not placed:
            merged.append(piece)
    total = sum(p.area for p in merged)
    if abs(total - poly.area) > 0.001 * max(poly.area, 1.0):
        return pieces
    return merged


def _simple_polys(g, min_area=0.05):
    """Geometria -> lista de poligonos simples validos em grade de 1 mm
    (precisao de exportacao), sem furos e sem multipoligonos."""
    if g is None or g.is_empty:
        return []
    base = g if g.is_valid else g.buffer(0)
    out = []
    for part in _as_polys(base):
        if part.area < min_area:
            continue
        precise = set_precision(part, 0.001, mode="valid_output")
        for q in _as_polys(precise):
            if q.area >= min_area:
                out.extend(_split_holes(q))
    return [p for p in out if p.is_valid and p.area >= min_area and not p.interiors]


def _sanitize_lots(entries, flags=None):
    """Particao limpa dos lotes na fonte (UPD-298): prioridade a ancora e aos
    lotes construidos sobre parques/mata; cada lote entra subtraindo a uniao
    ja aceita (grade espacial), sai valido/sem furo/sem sobreposicao e com os
    pads recortados p/ dentro do fragmento. Retorna (novos, flags, stats)."""
    n = len(entries)
    flags = list(flags) if flags is not None else [False] * n
    if len(flags) < n:
        flags += [False] * (n - len(flags))

    def _prio(i):
        if flags[i]:
            return (0, i)
        uso = entries[i][1]
        if uso not in ("parque", "zona_mata"):
            return (1, i)
        return (2, i) if uso == "zona_mata" else (3, i)

    accepted = []
    grid = {}
    cell = 50.0

    def _grid_add(idx, poly):
        minx, miny, maxx, maxy = poly.bounds
        for cx in range(int(math.floor(minx / cell)), int(math.floor(maxx / cell)) + 1):
            for cy in range(int(math.floor(miny / cell)), int(math.floor(maxy / cell)) + 1):
                grid.setdefault((cx, cy), []).append(idx)

    def _overlapping(poly):
        minx, miny, maxx, maxy = poly.bounds
        seen = set()
        for cx in range(int(math.floor(minx / cell)), int(math.floor(maxx / cell)) + 1):
            for cy in range(int(math.floor(miny / cell)), int(math.floor(maxy / cell)) + 1):
                seen.update(grid.get((cx, cy), ()))
        return sorted(i for i in seen
                      if poly.intersects(accepted[i]) and poly.intersection(accepted[i]).area > 0.01)

    by_orig = [[] for _ in range(n)]
    clipped = 0
    for oi in sorted(range(n), key=_prio):
        poly, uso, pads = entries[oi]
        pieces = []
        for piece0 in _simple_polys(poly):
            cur = [piece0]
            for _pass in range(2):  # 2a passada mata o residuo do arredondamento
                nxt = []
                for frag in cur:
                    diff = frag
                    hits = _overlapping(diff) if accepted else []
                    for ai in hits:
                        if diff.intersection(accepted[ai]).area > 0.01:
                            diff = diff.difference(accepted[ai])
                    if diff.area < frag.area - 0.01 and hits:
                        clipped += 1
                    nxt.extend(_simple_polys(diff))
                cur = nxt
                if not hits:
                    break
            pieces.extend(cur)
        pad_map = [[] for _ in pieces]
        for pad in (pads or []):
            for pi, frag in enumerate(pieces):
                inter = pad.intersection(frag)
                if inter.area >= 0.05:
                    pad_map[pi].extend(_simple_polys(inter))
        flagged = None
        if flags[oi] and pieces:
            flagged = max(range(len(pieces)), key=lambda pi: pieces[pi].area)
        for pi, frag in enumerate(pieces):
            ent = (frag, uso, pad_map[pi])
            by_orig[oi].append((ent, bool(flags[oi] and pi == flagged)))
            _grid_add(len(accepted), frag)
            accepted.append(frag)
    novos = []
    novas_flags = []
    for lst in by_orig:
        for ent, fl in lst:
            novos.append(ent)
            novas_flags.append(fl)
    stats = {"entrada": n, "saida": len(novos), "recortados": clipped,
             "fragmentados": sum(1 for lst in by_orig if len(lst) > 1),
             "descartados": sum(1 for lst in by_orig if not lst)}
    return novos, novas_flags, stats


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
            r0 = rng.uniform(72, 119)  # UPD-160: obstaculos x0,85
            for k in range(14):
                th = 2 * math.pi * k / 14
                r = r0 * rng.uniform(0.75, 1.25)
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        elif kind == "quad":
            hw, hh = rng.uniform(68, 110), rng.uniform(68, 110)  # UPD-160: x0,85
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
                jx, jy = dx * rng.uniform(0.8, 1.2), dy * rng.uniform(0.8, 1.2)
                pts.append((cx + jx * math.cos(ang0) - jy * math.sin(ang0),
                            cy + jx * math.sin(ang0) + jy * math.cos(ang0)))
        else:
            for k in range(3):
                th = ang0 + 2 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
                r = rng.uniform(93, 140)  # UPD-160: x0,85
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        poly = Polygon(pts)
        if not poly.is_valid or poly.area < 8700:  # UPD-160: limiar de area x0,72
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
    ap.add_argument("--reuse-pheromone", action="store_true",
                    help="reaproveita pheromone_cycle<N-1>.npy existente e pula os ciclos do enxame (teste rapido do Marco 2)")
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
    ap.add_argument("--marco2", action="store_true",
                    help="estagio 5: territorios a partir das avenidas + quarteiroes com anel de contorno + conectores")
    ap.add_argument("--contexto-cidade", default="",
                    help="frase com palavras-chave do lugar (natureza, ferrovia, usina, personagens...) que orienta a nomeacao de bairros e ruas no estagio 7")
    ap.add_argument("--decay", type=float, default=0.775,
                    help="fator de retencao do feromonio entre ciclos (0,775 = perde 22,5%%/ciclo; era 0,55 fixo)")
    ap.add_argument("--laps", type=int, default=1,
                    help="voltas do circuito de destinos (destinos -> volta ao nascimento -> repete)")
    ap.add_argument("--pontes-raycast", action="store_true",
                    help="UPD-160: sem esta flag, pontes SO onde o enxame ja cruza agua (<=80 m)")
    ap.add_argument("--sem-ia", action="store_true",
                    help="UPD-162: nomeacao 100% deterministica (sem Ollama/Gemini)")
    ap.add_argument("--modelo-ia", default="qwen2.5:7b",
                    help="modelo Ollama local p/ nomeacao em lote por bairro")
    ap.add_argument("--ia-timeout", type=float, default=180.0,
                    help="timeout (s) por chamada Ollama de nomeacao")
    ap.add_argument("--atualizar-canonico", action="store_true",
                    help="UPD-162: mescla o mapa-city.json no JSON canonico (chave malha_urbana_citygen)")
    ap.add_argument("--fecho-max-m", type=float, default=600.0,
                    help="fecha pontas soltas das avenidas ate esta distancia (pareamento guloso + caminho por custo); 0 desliga")
    ap.add_argument("--preview-cada-ciclo", action="store_true",
                    help="desenha preview_parcial (avenidas extraidas) ao fim de cada ciclo do enxame")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    sys.stdout.reconfigure(line_buffering=True)

    seed = args.seed or 20261229
    _t_inicio_cp = time.time()
    print(f"[CITYGEN][checkpoint] inicio crop={args.crop} marco2={args.marco2} reuse={args.reuse_pheromone} "
          f"ciclos={args.cycles} agentes={args.agents} alvos={args.targets}", flush=True)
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
          f"cota=[{H.min():.1f},{H.max():.1f}] | checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)

    # ---- Estagio 2: hidrografia
    H, hydro = build_hydrography(H, mapa, seed)
    print(f"[CITYGEN][2-hidrografia] guias={len(hydro['guias'])} lagos={len(hydro['lagos'])} "
          f"corregos_d8={len(hydro['corregos_derivados'])} ({sum(float(_m.get('comprimento_m', 0)) for _m in hydro['corregos_derivados']) / 1000:.1f} km) | checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)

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
        for _gi_g, _ginfo_g in enumerate(hydro.get("guias", [])):
            _gpts_g = [(float(_a), float(_b)) for _a, _b, _c in _ginfo_g.get("perfil_m", [])]
            if len(_gpts_g) >= 2:
                water_parts.append(LineString(_gpts_g).buffer(14.0 if _gi_g == 0 else 8.0))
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
    print(f"[CITYGEN][3-dominio] celulas de dominio={int(dev_mask.sum())} de {W * Hh} | checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)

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
    # UPD-159 (ordem do Mestre): rastreador de destinos por agente/ciclo
    _dest_tot_atrib = 0; _dest_tot_alc = 0; _dest_tot_teto = 0; _dest_tot_nao = 0
    _dest_ciclos = []
    out_dir = args.out or os.path.join(ROOT_DIR(), "data", "citygen_spike")
    os.makedirs(out_dir, exist_ok=True)
    # UPD-137 (ordem do Mestre): a cada NOVA simulacao, zerar o feromonio ANTES
    # do ciclo 1 e apagar checkpoints/filter de corridas anteriores — o campo
    # so persiste entre ciclos DENTRO desta simulacao.
    pher = [[0.0] * W for _ in range(Hh)]
    _reuse_pher_path = os.path.join(out_dir, f"pheromone_cycle{args.cycles - 1}.npy")
    _reuse_pher_ok = bool(getattr(args, "reuse_pheromone", False)) and os.path.exists(_reuse_pher_path)
    if _reuse_pher_ok:
        _pher_ld = np.load(_reuse_pher_path)
        if _pher_ld.shape != (Hh, W):  # UPD-283: campo salvo full, recorte nw precisa da fatia
            _pher_ld = _pher_ld[iy0:iy1, ix0:ix1]
        pher = _pher_ld.tolist()
        print(f"[CITYGEN][4-malha] feromonio reutilizado de {_reuse_pher_path} (sem rodar ciclos)", flush=True)
    else:
        for _stale_fw in glob.glob(os.path.join(out_dir, "pheromone_cycle*.npy")) + \
                glob.glob(os.path.join(out_dir, f"pheromone_{args.crop}.npy")):
            os.remove(_stale_fw)
        print("[CITYGEN][4-malha] feromonio zerado antes do ciclo 1 (simulacao nova)", flush=True)
    for cycle in (range(0) if _reuse_pher_ok else range(args.cycles)):
        pois = gen_pois(rng, int(args.pois * scale))
        last_pois = pois
        if len(pois) < 30:
            print(f"[CITYGEN][4-malha] ciclo {cycle}: POIs insuficientes ({len(pois)})")
            break
        by_zone = {}
        for p in pois:
            by_zone.setdefault(p[2], []).append(p)
        # UPD-161: adjacencia da rede de POIs (saltos <=450 m) p/ rota Dijkstra por perna
        _poi_adj = [[] for _ in pois]
        for _i_adj in range(len(pois)):
            for _j_adj in range(_i_adj + 1, len(pois)):
                _d_adj = math.hypot(pois[_i_adj][0] - pois[_j_adj][0], pois[_i_adj][1] - pois[_j_adj][1])
                if _d_adj <= 450.0:
                    _poi_adj[_i_adj].append((_j_adj, _d_adj)); _poi_adj[_j_adj].append((_i_adj, _d_adj))
        if cycle > 0:
            pher = (np.asarray(pher) * float(args.decay)).tolist()  # UPD-160: antes fixo 0,55
        cycle_steps = 0
        _cycle_t0_cp = time.time()
        _cycle_timeout_cp = False
        _dest_c_alc = 0; _dest_c_teto = 0; _dest_c_atrib = 0
        # UPD-158 (ordem do Mestre): alarme de tempo e' APENAS aviso (nao
        # interrompe o fluxo); limiar escalado pela quantidade de agentes.
        # Looping real e' avaliado caso a caso (perna ja tem teto de passos).
        _limiar_s_cp = 300.0 * scale * max(1, int(args.agents * scale)) / 30.0
        _aviso_cp = False
        for _ag in range(int(args.agents * scale)):
            if not _aviso_cp and time.time() - _cycle_t0_cp > _limiar_s_cp:
                print(f"[CITYGEN][checkpoint][AVISO] ciclo {cycle} excedeu {_limiar_s_cp:.0f} s no agente {_ag} "
                      f"(passos={cycle_steps}) — alarme apenas, fluxo NAO interrompido (avaliar looping caso a caso)", flush=True)
                _aviso_cp = True
                _cycle_timeout_cp = True
            # UPD-138 (ordem do Mestre): agente nasce na BORDA do mapa, nunca no centro
            _edge_pois = [p for p in pois if p[0] <= crop_box[0] + 200 or p[0] >= crop_box[2] - 200
                          or p[1] <= crop_box[1] + 200 or p[1] >= crop_box[3] - 200]
            spawn = (_edge_pois[rng.randrange(len(_edge_pois))] if _edge_pois
                     else pois[rng.randrange(len(pois))])
            # UPD-160 (ordem do Mestre): destinos no EXTREMO OPOSTO ao nascimento
            # (metade do mapa alem do centro, no eixo dominante do spawn), a
            # >=1500 m do spawn (recua p/ 1250 so se faltar POI) e >=500 m
            # entre si dois a dois (faixas 500/400/300 so se faltar ponto).
            # Circuito: destinos -> volta ao nascimento, repetido --laps vezes.
            _cx_t = (crop_box[0] + crop_box[2]) / 2.0; _cy_t = (crop_box[1] + crop_box[3]) / 2.0
            _dom_x_t = abs(spawn[0] - _cx_t) >= abs(spawn[1] - _cy_t)
            def _opp_t(_p):
                if _dom_x_t:
                    return _p[0] >= _cx_t if spawn[0] < _cx_t else _p[0] < _cx_t
                return _p[1] >= _cy_t if spawn[1] < _cy_t else _p[1] < _cy_t
            _pool_t = [p for p in pois if _opp_t(p)
                       and math.hypot(p[0] - spawn[0], p[1] - spawn[1]) >= 1500.0]
            if len(_pool_t) < int(args.targets):
                _pool_t = [p for p in pois if _opp_t(p)
                           and math.hypot(p[0] - spawn[0], p[1] - spawn[1]) >= 1250.0]
            rng.shuffle(_pool_t)
            targets = []; _melhor_t = []
            for _sep_t in (500.0, 400.0, 300.0):
                _sel_t = []
                for _p in _pool_t:
                    if all(math.hypot(_p[0] - _q[0], _p[1] - _q[1]) >= _sep_t for _q in _sel_t):
                        _sel_t.append(_p)
                    if len(_sel_t) >= int(args.targets):
                        break
                if len(_sel_t) > len(_melhor_t):
                    _melhor_t = _sel_t
                if len(_sel_t) >= int(args.targets):
                    targets = _sel_t; break
            if len(targets) < int(args.targets):
                targets = _melhor_t
            _laps_t = max(1, int(getattr(args, "laps", 1)))
            ordered = (list(targets) + [spawn]) * _laps_t if targets else []
            _dest_c_atrib += len(ordered)
            _dest_tot_nao += max(0, int(args.targets) - len(targets)) * _laps_t
            px, py = spawn[0], spawn[1]
            _tabu_agent = collections.deque(maxlen=60)
            heading = rng.uniform(0, math.pi * 2)
            for (tx, ty, _tz) in ordered:
                # UPD-135 (ordem do Mestre): navegar pela REDE de POIs — entre
                # o alvo da perna e a posicao atual, saltar de POI em POI (o
                # mais proximo a <=450 m que reduz a distancia ao alvo);
                # a direcao continua decidida pelo cone de custos local.
                leg = 0
                # UPD-161 (ordem do Mestre): rota Dijkstra pela rede de POIs
                # (saltos <=450 m) ate o destino — sem beco sem saida do salto
                # guloso; o cone local continua decidindo o traco entre waypoints.
                _n_poi = len(pois); _TGT = _n_poi
                _dist_r = [1e18] * (_n_poi + 1); _prev_r = [-1] * (_n_poi + 1)
                _pq_r = []
                for _i_r, _p_r in enumerate(pois):
                    _d_r = math.hypot(_p_r[0] - px, _p_r[1] - py)
                    if _d_r <= 450.0:
                        _dist_r[_i_r] = _d_r; heapq.heappush(_pq_r, (_d_r, _i_r))
                _d_dir_r = math.hypot(tx - px, ty - py)
                _dist_r[_TGT] = _d_dir_r; _prev_r[_TGT] = -2
                heapq.heappush(_pq_r, (_d_dir_r, _TGT))
                _fechado_r = set()
                while _pq_r:
                    _du, _u = heapq.heappop(_pq_r)
                    if _u in _fechado_r:
                        continue
                    _fechado_r.add(_u)
                    if _u == _TGT:
                        break
                    for (_v, _w_r) in _poi_adj[_u]:
                        _nd = _du + _w_r
                        if _nd < _dist_r[_v] - 1e-9:
                            _dist_r[_v] = _nd; _prev_r[_v] = _u; heapq.heappush(_pq_r, (_nd, _v))
                    _d_t = math.hypot(tx - pois[_u][0], ty - pois[_u][1])
                    if _d_t <= 450.0 and _du + _d_t < _dist_r[_TGT] - 1e-9:
                        _dist_r[_TGT] = _du + _d_t; _prev_r[_TGT] = _u
                        heapq.heappush(_pq_r, (_dist_r[_TGT], _TGT))
                _rota = collections.deque()
                _cur_r = _TGT; _rev_r = []
                while _prev_r[_cur_r] >= 0:
                    _cur_r = _prev_r[_cur_r]; _rev_r.append(pois[_cur_r])
                _rota.extend(reversed(_rev_r))
                _wp = _rota.popleft() if _rota else (tx, ty, _tz)
                _best_d = math.hypot(_wp[0] - px, _wp[1] - py); _stagn = 0
                while math.hypot(tx - px, ty - py) > 40 and leg < 4800:  # UPD-161: chegada 18->40 m
                    if math.hypot(_wp[0] - px, _wp[1] - py) <= 40:
                        _wp = _rota.popleft() if _rota else (tx, ty, _tz)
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
                # UPD-161: destino alcancado (<=40 m) ou perdido no teto de passos
                if math.hypot(tx - px, ty - py) <= 40:
                    _dest_c_alc += 1
                else:
                    _dest_c_teto += 1
        total_steps += cycle_steps
        # checkpoint por ciclo: feromonio em disco + log imediato (nunca mais progresso invisivel)
        np.save(os.path.join(out_dir, f"pheromone_cycle{cycle}.npy"), np.asarray(pher, dtype=np.float32))
        print(f"[CITYGEN][4-malha] ciclo {cycle}: POIs={len(pois)} passos={cycle_steps} "
              f"feromonio_max={max(max(r) for r in pher):.1f} checkpoint=pheromone_cycle{cycle}.npy "
              f"| ciclo={time.time() - _cycle_t0_cp:.0f}s total={time.time() - _t_inicio_cp:.0f}s timeout={_cycle_timeout_cp}", flush=True)
        _dest_tot_atrib += _dest_c_atrib; _dest_tot_alc += _dest_c_alc; _dest_tot_teto += _dest_c_teto
        _pct_dest = (100.0 * _dest_c_alc / _dest_c_atrib) if _dest_c_atrib else 0.0
        print(f"[CITYGEN][4-malha] ciclo {cycle} destinos: alcancados {_dest_c_alc}/{_dest_c_atrib} "
              f"({_pct_dest:.1f}%) teto={_dest_c_teto} nao_atribuidos_acum={_dest_tot_nao}", flush=True)
        _dest_ciclos.append({"ciclo": int(cycle), "alcancados": int(_dest_c_alc),
                             "atribuidos": int(_dest_c_atrib), "teto": int(_dest_c_teto)})
        if getattr(args, "preview_cada_ciclo", False):
            # UPD-158 (ordem do Mestre): print a cada ciclo, extraido do campo
            # atual (mesma extracao do preview final), sem parar o fluxo.
            try:
                _fld_c = ndimage.gaussian_filter(np.asarray(pher, dtype=np.float32), 0.8)
                if args.thr_abs is not None and args.thr_abs >= 0:
                    _thr_c = float(args.thr_abs)
                else:
                    _pv_c = _fld_c[_fld_c > 0]
                    _thr_c = float(np.percentile(_pv_c, args.pct)) if _pv_c.size else 0.0
                _msk_c = (_fld_c >= _thr_c) & ~lake_mask & ~obs_mask
                _lab_c, _n_c = ndimage.label(_msk_c, structure=np.ones((3, 3), dtype=int))
                if _n_c:
                    _sz_c = np.bincount(_lab_c.ravel()); _sz_c[0] = 0
                    _msk_c = _sz_c[_lab_c] >= 40
                _skel_c = prune_spurs(thin_zhang_suen(_msk_c), max_cells=12)
                _edges_c = build_graph(_skel_c, ndimage.distance_transform_edt(_msk_c))
                _km_c = sum(sum(math.hypot(_p[i + 1][0] - _p[i][0], _p[i + 1][1] - _p[i][1])
                                for i in range(len(_p) - 1)) for _p, _w in _edges_c)
                _S_c = 1200
                _sc_c = _S_c / max(1.0, (crop_box[2] - crop_box[0]))
                _img_c = Image.new("RGB", (_S_c, _S_c), (22, 26, 22))
                _d_c = ImageDraw.Draw(_img_c, "RGBA")
                _hn_c = ((Hc - Hc.min()) / max(1e-6, (Hc.max() - Hc.min())) * 255).astype(np.uint8)
                _cpx_c = CELL * _sc_c
                for _iy in range(Hh):
                    for _ix in range(W):
                        _v = int(_hn_c[_iy, _ix])
                        _d_c.rectangle([_ix * _cpx_c, _iy * _cpx_c, _ix * _cpx_c + _cpx_c + 1, _iy * _cpx_c + _cpx_c + 1],
                                       fill=(30 + _v // 3, 38 + _v // 3, 30 + _v // 4))
                for _iy in range(Hh):
                    for _ix in range(W):
                        _pv2 = float(_fld_c[_iy, _ix])
                        if _pv2 > _thr_c * 0.35:
                            _a2 = min(1.0, _pv2 / max(_thr_c, 1e-6))
                            _d_c.rectangle([_ix * _cpx_c, _iy * _cpx_c, _ix * _cpx_c + _cpx_c + 1, _iy * _cpx_c + _cpx_c + 1],
                                           fill=(255, int(140 * _a2), int(40 * (1 - _a2)), int(200 * _a2)))
                for _pts_c, _w_c in _edges_c:
                    _d_c.line([(_x * _sc_c, _y * _sc_c) for _x, _y in _pts_c], fill=(130, 255, 150, 255), width=2)
                _d_c.rectangle([0, 0, _S_c, 34], fill=(10, 12, 14))
                _d_c.text((12, 9), f"PARCIAL ciclo {cycle} — avenidas {_km_c / 1000:.1f} km (verde-claro) | limiar {_thr_c:.2f}",
                          fill=(235, 225, 200))
                _img_c.save(os.path.join(out_dir, f"preview_ciclo{cycle}.png"))
                print(f"[CITYGEN][checkpoint] preview do ciclo {cycle}: avenidas parciais {_km_c / 1000:.1f} km "
                      f"-> preview_ciclo{cycle}.png", flush=True)
            except Exception as _e_prev:
                print(f"[CITYGEN][checkpoint][AVISO] preview do ciclo {cycle} falhou: {_e_prev}", flush=True)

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
    # UPD-159 (ordem do Mestre): fecha pontas soltas (grau 1 do esqueleto) —
    # pareamento guloso pela menor distancia ate --fecho-max-m, ligacao por
    # caminho minimo de custo no terreno (organica, evita lago/corrego).
    _fechos_n = 0; _fechos_km = 0.0
    if float(getattr(args, "fecho_max_m", 0.0) or 0.0) > 0:
        _ys_s, _xs_s = np.nonzero(skel)
        _pix_s = set(zip(_xs_s.tolist(), _ys_s.tolist()))
        _eps_s = []
        for (_ex, _ey) in _pix_s:
            _deg = 0
            for _dy in (-1, 0, 1):
                for _dx in (-1, 0, 1):
                    if (_dx or _dy) and (_ex + _dx, _ey + _dy) in _pix_s:
                        _deg += 1
            if _deg == 1:
                _eps_s.append(((_ex + 0.5) * CELL - ox, (_ey + 0.5) * CELL - oy))
        _eps_s.sort()
        _custo_f = cost + obs_pen + np.where(lake_mask, 500.0, 0.0) + np.where(water_mask, 50.0, 0.0)
        def _astar_f(_p0, _p1):
            _s = (min(W - 1, max(0, int(_p0[0] // CELL))), min(Hh - 1, max(0, int(_p0[1] // CELL))))
            _g = (min(W - 1, max(0, int(_p1[0] // CELL))), min(Hh - 1, max(0, int(_p1[1] // CELL))))
            _ab = {_s: 0.0}; _veio = {}; _pq = [(0.0, _s)]; _exp = 0
            while _pq and _exp < 250000:
                _f, _c = heapq.heappop(_pq); _exp += 1
                if _c == _g:
                    _caminho = [_c]
                    while _c in _veio:
                        _c = _veio[_c]; _caminho.append(_c)
                    return list(reversed(_caminho))
                for _dx, _dy, _dc in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
                                      (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)):
                    _nx, _ny = _c[0] + _dx, _c[1] + _dy
                    if not (0 <= _nx < W and 0 <= _ny < Hh):
                        continue
                    _ng = _ab[_c] + _dc * (0.2 + float(_custo_f[_ny, _nx]))
                    if _ng < _ab.get((_nx, _ny), 1e18):
                        _ab[(_nx, _ny)] = _ng; _veio[(_nx, _ny)] = _c
                        heapq.heappush(_pq, (_ng + math.hypot(_g[0] - _nx, _g[1] - _ny), (_nx, _ny)))
            return None
        _usadas_f = set()
        while True:
            _melhor = None; _melhor_d = float(args.fecho_max_m)
            for _i in range(len(_eps_s)):
                if _i in _usadas_f:
                    continue
                for _j in range(_i + 1, len(_eps_s)):
                    if _j in _usadas_f:
                        continue
                    _d = math.hypot(_eps_s[_i][0] - _eps_s[_j][0], _eps_s[_i][1] - _eps_s[_j][1])
                    if _d < _melhor_d:
                        _melhor_d = _d; _melhor = (_i, _j)
            if _melhor is None:
                break
            _i, _j = _melhor; _usadas_f.add(_i); _usadas_f.add(_j)
            _cam = _astar_f(_eps_s[_i], _eps_s[_j])
            if not _cam or len(_cam) < 2:
                continue
            _pts_f = [((_cx + 0.5) * CELL, (_cy + 0.5) * CELL) for _cx, _cy in _cam]
            _pts_f = list(LineString(_pts_f).simplify(6.0).coords)
            if len(_pts_f) < 2:
                continue
            _L_f = sum(math.hypot(_pts_f[k + 1][0] - _pts_f[k][0], _pts_f[k + 1][1] - _pts_f[k][1])
                       for k in range(len(_pts_f) - 1))
            edges_w.append(([(round(float(x), 1), round(float(y), 1)) for x, y in _pts_f], 10.0))
            _fechos_n += 1; _fechos_km += _L_f; _km += _L_f
        print(f"[CITYGEN][fechos] pontas={len(_eps_s)} fechos={_fechos_n} (+{_fechos_km / 1000:.1f} km, "
              f"teto {float(args.fecho_max_m):.0f} m)", flush=True)
    # UPD-160 (ordem do Mestre): pontes SO onde a propria avenida/fecho do
    # enxame ja cruza agua — trecho dentro da agua (<=80 m), terra dos dois
    # lados por construcao; entram em _bridges_m2 (pintadas roxas no preview).
    _swarm_bridges = []
    if not water_union.is_empty:
        for _pts_sb, _w_sb in edges_w:
            _ln_sb = LineString([(_x + ox, _y + oy) for _x, _y in _pts_sb])
            _inter_sb = _ln_sb.intersection(water_union)
            if _inter_sb.geom_type == "MultiLineString":
                _partes_sb = list(_inter_sb.geoms)
            elif _inter_sb.geom_type == "LineString":
                _partes_sb = [_inter_sb]
            else:
                _partes_sb = []
            for _pt_sb in _partes_sb:
                if 3.0 <= _pt_sb.length <= 80.0:
                    _swarm_bridges.append([(float(x), float(y)) for x, y in _pt_sb.coords])
    print(f"[CITYGEN][pontes-travessia] travessias do enxame sobre agua <=80 m: {len(_swarm_bridges)}", flush=True)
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
             "destinos": {"alcancados": int(_dest_tot_alc), "atribuidos": int(_dest_tot_atrib),
                          "teto": int(_dest_tot_teto), "nao_atribuidos": int(_dest_tot_nao),
                          "por_ciclo": _dest_ciclos},
             "fechos": int(_fechos_n), "fechos_km": round(_fechos_km / 1000, 2),
             "pontes_travessia_enxame": len(_swarm_bridges), "decaimento": float(args.decay),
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
    if args.marco2:
        print("[CITYGEN][5-marco2] territorios a partir das avenidas + quarteiroes...", flush=True)
        from shapely.geometry import box as _box_m2
        from shapely.ops import split as _shp_split, nearest_points as _nearest_pts
        from shapely.strtree import STRtree as _STRTreeM2
        # UPD-143 (ordem do Mestre): NOVO Marco2 = QUADRICULA por lobo. ANTES da
        # grade, AREAS VERDES OBRIGATORIAS subtraidas: mata do lago com raio
        # variavel por azimute (organica, nunca elipse perfeita) + corredores
        # verdes de corrego/rio com largura modulada espacialmente.
        _grad_y_g, _grad_x_g = np.gradient(_hn, CELL)
        _Xg_g, _Yg_g = np.meshgrid(ox + np.arange(W) * CELL, oy + np.arange(Hh) * CELL)
        _dist_shore_g = ndimage.distance_transform_edt(~lake_mask) * CELL
        _lab_lk_g, _n_lk_g = ndimage.label(lake_mask, structure=np.ones((3, 3), dtype=int))
        _lake_cents_g = []
        for _lk_g in range(1, _n_lk_g + 1):
            _ys_lk, _xs_lk = np.nonzero(_lab_lk_g == _lk_g)
            if len(_xs_lk) >= 40:
                _lake_cents_g.append((ox + float(_xs_lk.mean()) * CELL, oy + float(_ys_lk.mean()) * CELL))
        _green_mask_g = np.zeros((Hh, W), dtype=bool)
        if _lake_cents_g:
            _dstack_g = []
            _astack_g = []
            _rstack_g = []
            for _ci_g, (_lcx_g, _lcy_g) in enumerate(_lake_cents_g):
                _ang_g = np.arctan2(_Yg_g - _lcy_g, _Xg_g - _lcx_g)
                _dstack_g.append(np.hypot(_Xg_g - _lcx_g, _Yg_g - _lcy_g))
                _astack_g.append(_ang_g)
                _ph_g = 1.7 * (_ci_g + 1)
                _rstack_g.append(88.0 * (1.0 + 0.30 * np.sin(3 * _ang_g + _ph_g)
                                         + 0.18 * np.sin(7 * _ang_g + 2 * _ph_g)
                                         + 0.12 * np.sin(11 * _ang_g + _ph_g)))
            _dstack_g = np.stack(_dstack_g); _astack_g = np.stack(_astack_g); _rstack_g = np.stack(_rstack_g)
            _near_lk_g = np.argmin(_dstack_g, axis=0)
            _rad_lk_g = np.take_along_axis(_rstack_g, _near_lk_g[None, :, :], axis=0)[0]
            _green_mask_g |= _dist_shore_g < _rad_lk_g
        _stream_mask_g = water_mask & ~lake_mask
        if _stream_mask_g.any():
            _dist_stream_g = ndimage.distance_transform_edt(~_stream_mask_g) * CELL
            _thr_stream_g = 22.0 * (1.0 + 0.30 * np.sin(_Xg_g / 170.0) + 0.20 * np.sin(_Yg_g / 130.0))
            _green_mask_g |= _dist_stream_g < _thr_stream_g
        _n_green_cells_g = int(_green_mask_g.sum())
        corridor_union = unary_union([LineString([(x + ox, y + oy) for x, y in pts]).buffer(wd / 2 + 1.5)
                                      for pts, wd in edges_w]) if edges_w else Polygon()
        # UPD-145 (critica do Mestre): LOBO = area vazia inteira (dominio − verdes
        # − agua), SEM recorte pela dilatacao raster das avenidas — o corredor so
        # interrompe a linha da grade no encontro (portal), nao fragmenta o lobo.
        _terr_mask = dev_mask & ~ndimage.binary_dilation(mask, iterations=1) & ~water_mask & ~lake_mask & ~_green_mask_g
        _lab_t, _n_t = ndimage.label(_terr_mask, structure=np.ones((3, 3), dtype=int))
        terr_polys = []
        _group_polys_g = []
        _group_cells_g = []
        for _li in range(1, _n_t + 1):
            _ys_t, _xs_t = np.nonzero(_lab_t == _li)
            if len(_xs_t) * 100.0 < 400:  # UPD-283: lobo nenhum e descartado (vira face)
                continue
            _comp_t = unary_union([_box_m2(ox + ix * CELL, oy + iy * CELL, ox + ix * CELL + CELL, oy + iy * CELL + CELL)
                                   for iy, ix in zip(_ys_t.tolist(), _xs_t.tolist())])
            _poly_t = _comp_t.buffer(8).simplify(6, preserve_topology=True)
            if not _poly_t.is_valid:
                _poly_t = _poly_t.buffer(0)
            _group_polys_g.append(_poly_t)
            _group_cells_g.append((_xs_t, _ys_t))
            _frag_src_g = _poly_t.difference(corridor_union.buffer(2)) if not corridor_union.is_empty else _poly_t
            for _part_t in _as_polys(_frag_src_g):
                if _part_t.area >= 400:  # UPD-283: fragmento vira face (classificado depois)
                    terr_polys.append(_part_t)
        rng2 = random.Random(seed + 777)
        blocks_m2 = []; placed_u = None
        # UPD-143 (ordem do Mestre): QUADRICULA por lobo SUBSTITUI a colagem.
        # Cada lobo (componente apos verdes/avenidas/agua) recebe grade ortogonal
        # propria: sentido escolhido por escore (avenidas vizinhas + encaixe do
        # lobo + declive), passo = rua (13 m) + quarteirao (55-85 x 42-68 m) com
        # jitter por linha. Celula retangular vira quarteirao recuado de MEIA-RUA
        # (o anel e a linha da grade); celula nao-retangular vira praca/verde.
        parks_m2 = []
        _lab_gr_g, _n_gr_g = ndimage.label(_green_mask_g, structure=np.ones((3, 3), dtype=int))
        for _lg_g in range(1, _n_gr_g + 1):
            _ys_gr, _xs_gr = np.nonzero(_lab_gr_g == _lg_g)
            if len(_xs_gr) * 100.0 < 20000:
                continue
            _comp_gr = unary_union([_box_m2(ox + ix * CELL, oy + iy * CELL, ox + ix * CELL + CELL, oy + iy * CELL + CELL)
                                    for iy, ix in zip(_ys_gr.tolist(), _xs_gr.tolist())])
            _poly_gr = _comp_gr.buffer(6).simplify(8, preserve_topology=True)
            if not _poly_gr.is_valid:
                _poly_gr = _poly_gr.buffer(0)
            parks_m2.extend(_as_polys(_poly_gr))
        _portal_pts_g = []
        _pink_lines_g = []
        _pink_ends_g = []
        _yellow_paths_g = []
        _fine_rects_g = []
        _open_blocks_g = set()
        _especial_candidates_g = []
        _groups_with_blocks_g = set()
        _n_cells_g = 0; _n_rect_g = 0
        _av_segs_g = []
        for _pts_av, _w_av in edges_w:
            _world_av = [(x + ox, y + oy) for x, y in _pts_av]
            for _si_av in range(len(_world_av) - 1):
                _ax_av, _ay_av = _world_av[_si_av]; _bx_av, _by_av = _world_av[_si_av + 1]
                _len_av = math.hypot(_bx_av - _ax_av, _by_av - _ay_av)
                if _len_av > 1:
                    _av_segs_g.append(((_ax_av + _bx_av) / 2, (_ay_av + _by_av) / 2,
                                       math.atan2(_by_av - _ay_av, _bx_av - _ax_av), _len_av))
        _avenue_lines_g = [LineString([(x + ox, y + oy) for x, y in _pts_av]) for _pts_av, _w_av in edges_w]
        _order_g = sorted(range(len(_group_polys_g)), key=lambda _i_g: -_group_polys_g[_i_g].area)
        for _li_g in _order_g:
            _terr_full_g = _group_polys_g[_li_g]
            _terr = _terr_full_g.difference(corridor_union.buffer(2)) if not corridor_union.is_empty else _terr_full_g
            _xs_g, _ys_g = _group_cells_g[_li_g]
            _gx_g = _grad_x_g[_ys_g, _xs_g]; _gy_g = _grad_y_g[_ys_g, _xs_g]
            _coords_g = []
            for _part_cg in _as_polys(_terr_full_g):
                _coords_g.extend(list(_part_cg.exterior.coords))
            _step_g = max(1, len(_coords_g) // 200)
            _sample_g = _coords_g[::_step_g]
            _near_av_g = []
            for _seg_av_g in _av_segs_g:
                _d_av_g = _terr.distance(Point(_seg_av_g[0], _seg_av_g[1]))
                if _d_av_g < 140:
                    _near_av_g.append((_d_av_g, _seg_av_g))
            _best_g = None
            for _deg_g in range(0, 180, 5):
                _th_g = math.radians(_deg_g)
                _ux_o, _uy_o = math.cos(_th_g), math.sin(_th_g)
                _vx_o, _vy_o = -_uy_o, _ux_o
                _ss_o = [_x_o * _ux_o + _y_o * _uy_o for _x_o, _y_o in _sample_g]
                _tt_o = [_x_o * _vx_o + _y_o * _vy_o for _x_o, _y_o in _sample_g]
                _fill_o = _terr.area / max(1.0, (max(_ss_o) - min(_ss_o)) * (max(_tt_o) - min(_tt_o)))
                _av_o = 0.0; _avw_o = 0.0
                for _d_o, (_mx_o, _my_o, _ang_o, _ln_o) in _near_av_g:
                    _wgt_o = _ln_o * math.exp(-_d_o / 140.0)
                    _aa_o = abs(math.cos(_ang_o - _th_g))
                    _al_o = max(_aa_o, math.sqrt(max(0.0, 1.0 - _aa_o * _aa_o)))
                    _av_o += _wgt_o * _al_o; _avw_o += _wgt_o
                _av_o = ((_av_o / _avw_o) - 0.7071) / 0.2929 if _avw_o > 0 else 0.0
                _su_o = float(abs(_gx_g * _ux_o + _gy_g * _uy_o).mean()) if len(_gx_g) else 0.0
                _sv_o = float(abs(_gx_g * _vx_o + _gy_g * _vy_o).mean()) if len(_gx_g) else 0.0
                _score_o = 2.2 * _av_o + 1.6 * _fill_o + 1.1 * (1.0 - min(1.0, min(_su_o, _sv_o) / 0.08))
                if _best_g is None or _score_o > _best_g[0]:
                    _best_g = (_score_o, _th_g)
            _th_g = _best_g[1] + rng2.uniform(-0.55, 0.55) + \
                (rng2.choice([-1, 1]) * rng2.uniform(0.45, 0.85) if rng2.random() < 0.30 else 0.0)
            _ux_g, _uy_g = math.cos(_th_g), math.sin(_th_g)
            _vx_g, _vy_g = -_uy_g, _ux_g
            _ss_g = [_x_g * _ux_g + _y_g * _uy_g for _x_g, _y_g in _coords_g]
            _tt_g = [_x_g * _vx_g + _y_g * _vy_g for _x_g, _y_g in _coords_g]
            _smin_g, _smax_g = min(_ss_g), max(_ss_g)
            _tmin_g, _tmax_g = min(_tt_g), max(_tt_g)
            # UPD-144 (correcao do Mestre): dois niveis — passo GROSSO = ruas rosas
            # que dividem o lobo em QUADRANTES (150-210 x 130-180 m + rua 16 m);
            # a subdivisao fina (ruas vermelhas + lotes) acontece DENTRO do quadrante.
            _pu_g = rng2.uniform(150, 210) + 16.0
            _pv_g = rng2.uniform(130, 180) + 16.0
            def _edges_g(_mn_g, _mx_g, _pitch_g):
                _e_g = [_mn_g]
                _v_g = _mn_g + _pitch_g
                while _v_g < _mx_g - 24:
                    _e_g.append(_v_g + rng2.uniform(-5, 5))
                    _v_g += _pitch_g
                _e_g.append(_mx_g)
                return _e_g
            _s_edges_g = _edges_g(_smin_g, _smax_g, _pu_g)
            _t_edges_g = _edges_g(_tmin_g, _tmax_g, _pv_g)
            def _wpt_g(_s_g, _t_g):
                return (_s_g * _ux_g + _t_g * _vx_g, _s_g * _uy_g + _t_g * _vy_g)
            _terr_buf_g = _terr
            for _s_e_g in _s_edges_g:
                _clip_ln_g = LineString([_wpt_g(_s_e_g, _tmin_g - 10), _wpt_g(_s_e_g, _tmax_g + 10)]).intersection(_terr_buf_g)
                _ln_parts_g = [_clip_ln_g] if _clip_ln_g.geom_type == "LineString" else \
                    [g for g in getattr(_clip_ln_g, "geoms", []) if g.geom_type == "LineString"]
                for _ln_g in _ln_parts_g:
                    if _ln_g.is_empty or len(_ln_g.coords) < 2:
                        continue
                    _pink_lines_g.append(list(_ln_g.coords))
                    _cs_pink_g = list(_ln_g.coords)
                    if len(_cs_pink_g) >= 2:
                        for _ep_i_g, _ep_o_g in ((0, 1), (-1, -2)):
                            _ep_pt_g = Point(_cs_pink_g[_ep_i_g])
                            _ep_dx_g = _ep_pt_g.x - _cs_pink_g[_ep_o_g][0]
                            _ep_dy_g = _ep_pt_g.y - _cs_pink_g[_ep_o_g][1]
                            _ep_len_g = math.hypot(_ep_dx_g, _ep_dy_g) or 1.0
                            _pink_ends_g.append((_ep_pt_g, (_ep_dx_g / _ep_len_g, _ep_dy_g / _ep_len_g), len(_pink_lines_g) - 1))
                    for _ep_g in (_ln_g.coords[0], _ln_g.coords[-1]):
                        _pt_ep_g = Point(_ep_g)
                        if not corridor_union.is_empty and _pt_ep_g.distance(corridor_union) < 3:
                            _portal_pts_g.append(_pt_ep_g)
            for _t_e_g in _t_edges_g:
                _clip_ln_g = LineString([_wpt_g(_smin_g - 10, _t_e_g), _wpt_g(_smax_g + 10, _t_e_g)]).intersection(_terr_buf_g)
                _ln_parts_g = [_clip_ln_g] if _clip_ln_g.geom_type == "LineString" else \
                    [g for g in getattr(_clip_ln_g, "geoms", []) if g.geom_type == "LineString"]
                for _ln_g in _ln_parts_g:
                    if _ln_g.is_empty or len(_ln_g.coords) < 2:
                        continue
                    _pink_lines_g.append(list(_ln_g.coords))
                    _cs_pink_g = list(_ln_g.coords)
                    if len(_cs_pink_g) >= 2:
                        for _ep_i_g, _ep_o_g in ((0, 1), (-1, -2)):
                            _ep_pt_g = Point(_cs_pink_g[_ep_i_g])
                            _ep_dx_g = _ep_pt_g.x - _cs_pink_g[_ep_o_g][0]
                            _ep_dy_g = _ep_pt_g.y - _cs_pink_g[_ep_o_g][1]
                            _ep_len_g = math.hypot(_ep_dx_g, _ep_dy_g) or 1.0
                            _pink_ends_g.append((_ep_pt_g, (_ep_dx_g / _ep_len_g, _ep_dy_g / _ep_len_g), len(_pink_lines_g) - 1))
                    for _ep_g in (_ln_g.coords[0], _ln_g.coords[-1]):
                        _pt_ep_g = Point(_ep_g)
                        if not corridor_union.is_empty and _pt_ep_g.distance(corridor_union) < 3:
                            _portal_pts_g.append(_pt_ep_g)
            for _i_g in range(len(_s_edges_g) - 1):
                for _j_g in range(len(_t_edges_g) - 1):
                    _s0_g, _s1_g = _s_edges_g[_i_g], _s_edges_g[_i_g + 1]
                    _t0_g, _t1_g = _t_edges_g[_j_g], _t_edges_g[_j_g + 1]
                    if _s1_g - _s0_g < 40 or _t1_g - _t0_g < 40:
                        continue
                    _cell_g = Polygon([_wpt_g(_s0_g, _t0_g), _wpt_g(_s1_g, _t0_g),
                                       _wpt_g(_s1_g, _t1_g), _wpt_g(_s0_g, _t1_g)])
                    _den_g = (_s1_g - _s0_g) * (_t1_g - _t0_g)
                    for _quad_g in _as_polys(_cell_g.intersection(_terr)):
                        if _quad_g.area < 900:
                            continue
                        _n_cells_g += 1
                        _fillq_g = _quad_g.area / _den_g if _den_g > 0 else 0.0
                        _bndq_g = _quad_g.distance(_terr.boundary) < 0.6
                        if _fillq_g >= 0.62 or (_bndq_g and _fillq_g >= 0.45):
                            _n_rect_g += 1
                        # quadrante-condominio ocasional (predios no miolo, desenho do Mestre)
                        if rng2.random() < 0.10 and _fillq_g >= 0.80:
                            _bpq_g = _quad_g.buffer(-8.0)
                            _bpq_parts_g = [q for q in _as_polys(_bpq_g) if q.area >= 2500]
                            if _bpq_parts_g:
                                blocks_m2.append(max(_bpq_parts_g, key=lambda q: q.area))
                                # UPD-149 (critica do Mestre): U/C revertido — o O fechado
                                # com miolo sem acesso nao faz sentido; volta o condominio
                                # cheio de predios ate o U ser desenhado com abertura real.
                                _fine_rects_g.append(_quad_g)
                                _groups_with_blocks_g.add(_li_g)
                                continue
                        # subdivisao FINA dentro do quadrante: ruas vermelhas + lotes cinza
                        _qcoords_g = list(_quad_g.exterior.coords)
                        _qs_g = [_qx_g * _ux_g + _qy_g * _uy_g for _qx_g, _qy_g in _qcoords_g]
                        _qt_g = [_qx_g * _vx_g + _qy_g * _vy_g for _qx_g, _qy_g in _qcoords_g]
                        _pfu_g = rng2.uniform(55, 85) + 13.0
                        _pfv_g = rng2.uniform(42, 68) + 13.0
                        _fs_edges_g = _edges_g(min(_qs_g), max(_qs_g), _pfu_g)
                        _ft_edges_g = _edges_g(min(_qt_g), max(_qt_g), _pfv_g)
                        for _fi_g in range(len(_fs_edges_g) - 1):
                            for _fj_g in range(len(_ft_edges_g) - 1):
                                _fs0_g, _fs1_g = _fs_edges_g[_fi_g], _fs_edges_g[_fi_g + 1]
                                _ft0_g, _ft1_g = _ft_edges_g[_fj_g], _ft_edges_g[_fj_g + 1]
                                if _fs1_g - _fs0_g < 20 or _ft1_g - _ft0_g < 20:
                                    continue
                                _fcell_g = Polygon([_wpt_g(_fs0_g, _ft0_g), _wpt_g(_fs1_g, _ft0_g),
                                                    _wpt_g(_fs1_g, _ft1_g), _wpt_g(_fs0_g, _ft1_g)])
                                _fden_g = (_fs1_g - _fs0_g) * (_ft1_g - _ft0_g)
                                for _part_g in _as_polys(_fcell_g.intersection(_quad_g)):
                                    if _part_g.area < 80:  # UPD-283: resto vira face no fecho de vazios
                                        continue
                                    # UPD-144b: classifica o PEDACO REAL no referencial (s,t)
                                    # da grade — borda sinuosa do lobo nao rejeita mais a celula.
                                    _pcoords_g = list(_part_g.exterior.coords)
                                    _ps_g = [_px_g * _ux_g + _py_g * _uy_g for _px_g, _py_g in _pcoords_g]
                                    _pt_g = [_px_g * _vx_g + _py_g * _vy_g for _px_g, _py_g in _pcoords_g]
                                    _sr_g = max(_ps_g) - min(_ps_g); _tr_g = max(_pt_g) - min(_pt_g)
                                    _bboxfill_g = _part_g.area / (_sr_g * _tr_g) if _sr_g > 0 and _tr_g > 0 else 0.0
                                    _is_rect_g = _bboxfill_g >= 0.72 and min(_sr_g, _tr_g) >= 24
                                    _placed_g = False
                                    if _is_rect_g:
                                        _bp_g = _part_g.buffer(-7.0)
                                        _bp_parts_g = [q for q in _as_polys(_bp_g) if q.area >= 900]
                                        if _bp_parts_g:
                                            blocks_m2.append(max(_bp_parts_g, key=lambda q: q.area))
                                            _fine_rects_g.append(_fcell_g)
                                            _groups_with_blocks_g.add(_li_g)
                                            _placed_g = True
                                    if not _placed_g and _part_g.area >= 500 and _bboxfill_g >= 0.45:
                                        if _part_g.area >= 1800:
                                            _especial_candidates_g.append(_part_g)
                                        else:
                                            parks_m2.append(_part_g)
        blocks_union = unary_union(blocks_m2) if blocks_m2 else Polygon()
        lots_m2 = []
        def _pads_for_lot(_lp):
            _coreb_l = _lp.buffer(-10)
            if _coreb_l.is_empty:
                return []
            _pads_l = []
            _mnx_l, _mny_l, _mxx_l, _mxy_l = _coreb_l.bounds
            _gx_l = _mnx_l + 15
            while _gx_l < _mxx_l:
                _gy_l = _mny_l + 15
                while _gy_l < _mxy_l:
                    _sq_l = _box_m2(_gx_l - 9, _gy_l - 9, _gx_l + 9, _gy_l + 9)
                    if _coreb_l.covers(_sq_l.buffer(2)):
                        _pads_l.append(_sq_l)
                    _gy_l += 30
                _gx_l += 30
            return _pads_l
        # UPD-142 (critica do Mestre): SEM lotes no meio do quarteirao.
        # Quarteirao GRANDE (area >=6.500 m2 ou profundidade >68 m) = lote-unico
        # condominio com PREDIOS (pads), como no desenho do Mestre (fundo branco).
        # Quarteirao comum = 2 faixas frente/fundos (lotes so na borda, com testada).
        for _bi_b, _bl in enumerate(blocks_m2):
            # UPD-148 (ordem do Mestre): quadrante ABERTO em U — lotes no perimetro
            # com testada, miolo = patio interno (cortico) ou praca acessivel pela abertura.
            if _bi_b in _open_blocks_g:
                _mrr_u = _bl.minimum_rotated_rectangle
                _mc_u = list(_mrr_u.exterior.coords)
                _p0u_u = _mc_u[0]; _p1u_u = _mc_u[1]
                _uu_u = (_p1u_u[0] - _p0u_u[0], _p1u_u[1] - _p0u_u[1])
                _ul_u = math.hypot(*_uu_u) or 1.0
                _uu_u = (_uu_u[0] / _ul_u, _uu_u[1] / _ul_u)
                _vu_u = (-_uu_u[1], _uu_u[0])
                def _wpt_u(_s_u, _t_u):
                    return (_p0u_u[0] + _s_u * _uu_u[0] + _t_u * _vu_u[0],
                            _p0u_u[1] + _s_u * _uu_u[1] + _t_u * _vu_u[1])
                _coords_u = list(_bl.exterior.coords)
                _ss_u = [(x - _p0u_u[0]) * _uu_u[0] + (y - _p0u_u[1]) * _uu_u[1] for x, y in _coords_u]
                _tt_u = [(x - _p0u_u[0]) * _vu_u[0] + (y - _p0u_u[1]) * _vu_u[1] for x, y in _coords_u]
                _smin_u, _smax_u = min(_ss_u), max(_ss_u)
                _tmin_u, _tmax_u = min(_tt_u), max(_tt_u)
                _depth_u = 32.0
                if _smax_u - _smin_u > 2 * _depth_u + 20 and _tmax_u - _tmin_u > 2 * _depth_u + 15:
                    _strips_u = [(_smin_u, _tmin_u, _smax_u, _tmin_u + _depth_u),
                                 (_smin_u, _tmax_u - _depth_u, _smax_u, _tmax_u),
                                 (_smin_u, _tmin_u + _depth_u, _smin_u + _depth_u, _tmax_u - _depth_u),
                                 (_smax_u - _depth_u, _tmin_u + _depth_u, _smax_u, _tmax_u - _depth_u)]
                    for _ss0_u, _tt0_u, _ss1_u, _tt1_u in _strips_u:
                        _strip_poly_u = Polygon([_wpt_u(_ss0_u, _tt0_u), _wpt_u(_ss1_u, _tt0_u),
                                                 _wpt_u(_ss1_u, _tt1_u), _wpt_u(_ss0_u, _tt1_u)])
                        for _strip_part_u in _as_polys(_bl.intersection(_strip_poly_u)):
                            if _strip_part_u.area < 120:
                                continue
                            _along_s_u = (_ss1_u - _ss0_u) >= (_tt1_u - _tt0_u)
                            _cuts_u = [_ss0_u if _along_s_u else _tt0_u]
                            _cur_u = _cuts_u[0]
                            _end_u = _ss1_u if _along_s_u else _tt1_u
                            while _cur_u < _end_u - 6:
                                _fw_u = rng2.uniform(11, 19)
                                if _end_u - _cur_u - _fw_u < 9:
                                    _fw_u = _end_u - _cur_u
                                _cur_u += _fw_u; _cuts_u.append(_cur_u)
                            for _ci_u in range(len(_cuts_u) - 1):
                                if _along_s_u:
                                    _cs0_u, _cs1_u, _ct0_u, _ct1_u = _cuts_u[_ci_u], _cuts_u[_ci_u + 1], _tt0_u - 10, _tt1_u + 10
                                else:
                                    _cs0_u, _cs1_u, _ct0_u, _ct1_u = _ss0_u - 10, _ss1_u + 10, _cuts_u[_ci_u], _cuts_u[_ci_u + 1]
                                _cell_u = Polygon([_wpt_u(_cs0_u, _ct0_u), _wpt_u(_cs1_u, _ct0_u),
                                                   _wpt_u(_cs1_u, _ct1_u), _wpt_u(_cs0_u, _ct1_u)])
                                for _lot_u in _as_polys(_strip_part_u.intersection(_cell_u)):
                                    if _lot_u.area >= 100:
                                        lots_m2.append((_lot_u, "residencial", []))
                    _core_box_u = Polygon([_wpt_u(_smin_u + _depth_u, _tmin_u + _depth_u),
                                           _wpt_u(_smax_u - _depth_u, _tmin_u + _depth_u),
                                           _wpt_u(_smax_u - _depth_u, _tmax_u - _depth_u),
                                           _wpt_u(_smin_u + _depth_u, _tmax_u - _depth_u)])
                    for _core_u in _as_polys(_bl.intersection(_core_box_u)):
                        if _core_u.area >= 900:
                            if rng2.random() < 0.6:
                                lots_m2.append((_core_u, "especial", []))
                            else:
                                lots_m2.append((_core_u, "especial", []))
                    continue
            _is_large_b = _bl.area >= 6500 or not _bl.buffer(-34).is_empty
            if _is_large_b:
                lots_m2.append((_bl, "condominio", _pads_for_lot(_bl)))
                continue
            _mnx_b, _mny_b, _mxx_b, _mxy_b = _bl.bounds
            _along_x = (_mxx_b - _mnx_b) >= (_mxy_b - _mny_b)
            _lo_b = _mny_b if _along_x else _mnx_b
            _hi_b = _mxy_b if _along_x else _mxx_b
            _mid_b = (_lo_b + _hi_b) / 2 + rng2.uniform(-3, 3)
            _strip_edges = [_lo_b, min(_hi_b, _mid_b), _hi_b]
            for _si_b in range(2):
                if _along_x:
                    _strip_box_b = _box_m2(_mnx_b - 10, _strip_edges[_si_b], _mxx_b + 10, _strip_edges[_si_b + 1])
                    _alo_b, _ahi_b = _mnx_b - 10, _mxx_b + 10
                else:
                    _strip_box_b = _box_m2(_strip_edges[_si_b], _mny_b - 10, _strip_edges[_si_b + 1], _mxy_b + 10)
                    _alo_b, _ahi_b = _mny_b - 10, _mxy_b + 10
                for _strip_p_b in _as_polys(_bl.intersection(_strip_box_b)):
                    if _strip_p_b.area < 80:
                        continue
                    _cuts_b = [_alo_b]; _cur_b = _alo_b
                    while _cur_b < _ahi_b - 6:
                        _fw_b = rng2.uniform(11, 19)
                        if _ahi_b - _cur_b - _fw_b < 9:
                            _fw_b = _ahi_b - _cur_b
                        _cur_b += _fw_b; _cuts_b.append(_cur_b)
                    for _ci_b in range(len(_cuts_b) - 1):
                        if _along_x:
                            _box_l_b = _box_m2(_cuts_b[_ci_b], _strip_edges[_si_b] - 10, _cuts_b[_ci_b + 1], _strip_edges[_si_b + 1] + 10)
                        else:
                            _box_l_b = _box_m2(_strip_edges[_si_b] - 10, _cuts_b[_ci_b], _strip_edges[_si_b + 1] + 10, _cuts_b[_ci_b + 1])
                        for _lot_p_b in _as_polys(_strip_p_b.intersection(_box_l_b)):
                            if _lot_p_b.area < 80:
                                continue
                            lots_m2.append((_lot_p_b, "residencial", []))
        for _ep_cand_g in _especial_candidates_g:
            lots_m2.append((_ep_cand_g, "especial", _pads_for_lot(_ep_cand_g)))
        # UPD-152 (ordem do Mestre): ZONA-DE-MATA — sobras dentro do dominio que
        # nao viraram zona (componentes descartadas <8.000 m2 entre avenidas)
        # viram lotes zona_mata: resto de floresta na malha, nao parque/praca.
        _terr_raster_zm = rasterize_polys(terr_polys, W, Hh, ox, oy)
        _zona_mask_zm = _terr_mask & ~_terr_raster_zm & ~water_mask
        # UPD-176 (Mestre: lotes sobrepostos): a zona-de-mata e a sobra NAO podem
        # invadir lotes ja criados (quarteirao/candidato especial) — subtrai a uniao deles.
        _zm_excl_g = (unary_union([_pl_zm for _pl_zm, _, _ in lots_m2]).buffer(2)
                      if lots_m2 else Polygon())
        _lab_zm, _n_zm = ndimage.label(_zona_mask_zm, structure=np.ones((3, 3), dtype=int))
        for _lz_zm in range(1, _n_zm + 1):
            _ys_zm, _xs_zm = np.nonzero(_lab_zm == _lz_zm)
            if len(_xs_zm) * 100.0 < 700:
                continue
            _comp_zm = unary_union([_box_m2(ox + ix * CELL, oy + iy * CELL, ox + ix * CELL + CELL, oy + iy * CELL + CELL)
                                    for iy, ix in zip(_ys_zm.tolist(), _xs_zm.tolist())])
            _poly_zm = _comp_zm.buffer(4).simplify(6, preserve_topology=True)
            if not _poly_zm.is_valid:
                _poly_zm = _poly_zm.buffer(0)
            for _part_zm in _as_polys(_poly_zm):
                for _pz_cl in _as_polys(_part_zm.difference(_zm_excl_g)):
                    if _pz_cl.area >= 700:
                        lots_m2.append((_pz_cl, "zona_mata", []))
        _parks_union_g = unary_union(parks_m2) if parks_m2 else Polygon()
        # UPD-147 (ordem do Mestre): areas que seguem sem lote viram LOTES GRANDES
        # de equipamentos/complexos (predios, galpoes, prefeitura, rodoviaria,
        # cemiterio, ferro-velho, comercial, parques) por contexto (avenida/agua/
        # tamanho); so vazio profundo e natural isolado segue parque.
        # UPD-148: a sobra exclui a rede de ruas (celulas construidas + rosas
        # bufferizadas) e exige compacidade — faixa de rua nao vira lote especial.
        _built_union_g = unary_union(_fine_rects_g) if _fine_rects_g else Polygon()
        _pink_union_g = unary_union([LineString(_pl) for _pl in _pink_lines_g if len(_pl) >= 2]) if _pink_lines_g else Polygon()
        _pink_buf_g = _pink_union_g.buffer(8) if not _pink_union_g.is_empty else Polygon()
        # UPD-176: sobra subtrai TODOS os lotes ja criados (blocos, candidatos especiais
        # das celulas finas nao-retangulares e zona-de-mata) — era isso que duplicava
        # lotes (171 pares / 373 mil m2 sobrepostos na malha UPD-169).
        _sobra_excl_g = (unary_union([_pl_sb for _pl_sb, _, _ in lots_m2]).buffer(2)
                         if lots_m2 else Polygon())
        for _terr in terr_polys:
            _cand_p = _terr.difference(_built_union_g.buffer(4)).difference(_pink_buf_g).difference(corridor_union).difference(_parks_union_g).difference(_sobra_excl_g)
            for _part_p in _as_polys(_cand_p):
                if _part_p.area < 700:
                    continue
                _deep_p = not _part_p.buffer(-22).is_empty
                _near_av_p = (not corridor_union.is_empty and _part_p.distance(corridor_union) < 45)
                _near_water_p = (not water_union.is_empty and _part_p.distance(water_union) < 60)
                if _deep_p and _part_p.area >= 5000 and not _near_av_p:
                    parks_m2.append(_part_p)
                    continue
                if _part_p.area < 1200 or _part_p.buffer(-12).is_empty:
                    continue
                if _part_p.area > 14000 and not _near_av_p:
                    lots_m2.append((_part_p, "zona_mata", []))
                    continue
                _pads_p = _pads_for_lot(_part_p)
                lots_m2.append((_part_p, "especial", _pads_p))
        if parks_m2:
            _parks_merged_g = _as_polys(unary_union([_pk_mg.buffer(1) for _pk_mg in parks_m2]).buffer(-1))
            parks_m2 = [q for q in _parks_merged_g if q.area >= 200]
        # UPD-283: parque vira LOTE exportado (tipo parque) — area verde nao pode
        # existir fora da malha de lotes (era invisivel no mapa-city)
        for _pk283 in parks_m2:
            lots_m2.append((_pk283, "parque", []))
        # UPD-298 (ordem do Mestre): NENHUM POI/tipo e travado a lugar nenhum.
        # A rodoviaria (e qualquer tipo) nasce so do merito do lote no estagio
        # 6, em qualquer ponto da cidade nova.
        _lot_flags_g = [False] * len(lots_m2)
        # UPD-298: particao limpa antes do fecho de vazios (sem lote invalido,
        # sem furo exportado cheio, sem sobreposicao parque x construido).
        lots_m2, _lot_flags_g, _san1_g = _sanitize_lots(lots_m2, _lot_flags_g)
        print(f"[CITYGEN][5b-saneamento1] {_san1_g}", flush=True)
        _tree_b = _STRTreeM2(blocks_m2) if blocks_m2 else None
        rings_m2 = []
        # UPD-145 (critica do Mestre): SEM anel individual por raycast e SEM
        # mosaico colado — o anel E a linha da grade: perimetro da celula fina
        # (rua vermelha) ou do quadrante (rua rosa), compartilhado com o vizinho.
        for _rect_r in _fine_rects_g:
            _simpl_r = _rect_r.simplify(2.0, preserve_topology=True)
            for _part_r in _as_polys(_simpl_r):
                _ring_b = list(_part_r.exterior.coords)
                if len(_ring_b) >= 4:
                    rings_m2.append(_ring_b)
        _kept_seg = []; _seg_grid = {}
        for _ring_b in rings_m2:
            for _si_b in range(len(_ring_b) - 1):
                _sa_b, _sb_b = _ring_b[_si_b], _ring_b[_si_b + 1]
                _smx = (_sa_b[0] + _sb_b[0]) / 2; _smy = (_sa_b[1] + _sb_b[1]) / 2
                _bk_b = (int(_smx // 5), int(_smy // 5))
                _dup_b = False
                for _dgx in (-1, 0, 1):
                    for _dgy in (-1, 0, 1):
                        for _kseg in _seg_grid.get((_bk_b[0] + _dgx, _bk_b[1] + _dgy), []):
                            _ka_b, _kb_b = _kept_seg[_kseg]
                            if math.hypot((_ka_b[0] + _kb_b[0]) / 2 - _smx, (_ka_b[1] + _kb_b[1]) / 2 - _smy) < 3.5:
                                _v1 = (_sb_b[0] - _sa_b[0], _sb_b[1] - _sa_b[1]); _v2 = (_kb_b[0] - _ka_b[0], _kb_b[1] - _ka_b[1])
                                _l1 = math.hypot(*_v1) or 1.0; _l2 = math.hypot(*_v2) or 1.0
                                if abs((_v1[0] * _v2[0] + _v1[1] * _v2[1]) / (_l1 * _l2)) > 0.9:
                                    _dup_b = True; break
                        if _dup_b:
                            break
                    if _dup_b:
                        break
                if not _dup_b:
                    _seg_grid.setdefault(_bk_b, []).append(len(_kept_seg))
                    _kept_seg.append((_sa_b, _sb_b))
        # UPD-145: REMOVIDO o sistema bloco-a-bloco (Kruskal + A* entre aneis) —
        # as ruazinhas de conexao NAO existem no exemplo do Mestre: quem conecta
        # e a propria grade (rosa/vermelha) cruzando os quarteiroes.
        _par_c = list(range(len(blocks_m2)))
        def _find_c(_a_c):
            while _par_c[_a_c] != _a_c:
                _par_c[_a_c] = _par_c[_par_c[_a_c]]; _a_c = _par_c[_a_c]
            return _a_c
        # UPD-141 (ordem do Mestre): conector NAO e reta — caminho A* no relevo
        # (agente da avenida ao anel), suavizado; ponte so fundindo componentes.
        _blk_mask10 = rasterize_polys(blocks_m2, W, Hh, ox, oy)
        _park_mask10 = rasterize_polys(parks_m2, W, Hh, ox, oy)
        def _astar_conn(_pa_c, _pb_c):
            _sa_c = (min(W - 1, max(0, int((_pa_c.x - ox) // CELL))), min(Hh - 1, max(0, int((_pa_c.y - oy) // CELL))))
            _sb_c = (min(W - 1, max(0, int((_pb_c.x - ox) // CELL))), min(Hh - 1, max(0, int((_pb_c.y - oy) // CELL))))
            _mx0 = max(0, min(_sa_c[0], _sb_c[0]) - 12); _mx1 = min(W - 1, max(_sa_c[0], _sb_c[0]) + 12)
            _my0 = max(0, min(_sa_c[1], _sb_c[1]) - 12); _my1 = min(Hh - 1, max(_sa_c[1], _sb_c[1]) + 12)
            _open_c = [(0.0, _sa_c)]; _gs_c = {_sa_c: 0.0}; _came_c = {}
            while _open_c:
                _f_c, _cur_c = heapq.heappop(_open_c)
                if _cur_c == _sb_c:
                    break
                _g_c = _gs_c.get(_cur_c, 1e18)
                for _dy_c, _dx_c, _dc_c in ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                                            (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)):
                    _nx_c, _ny_c = _cur_c[0] + _dx_c, _cur_c[1] + _dy_c
                    if not (_mx0 <= _nx_c <= _mx1 and _my0 <= _ny_c <= _my1):
                        continue
                    if (_blk_mask10[_ny_c, _nx_c] or lake_mask[_ny_c, _nx_c]) and (_nx_c, _ny_c) != _sb_c:
                        continue
                    _cc_c = float(cost[_ny_c, _nx_c]) + (25.0 if water_mask[_ny_c, _nx_c] else 0.0) \
                        + (2.0 if _park_mask10[_ny_c, _nx_c] else 0.0)
                    _ng_c = _g_c + _dc_c * _cc_c
                    if _ng_c < _gs_c.get((_nx_c, _ny_c), 1e18):
                        _gs_c[(_nx_c, _ny_c)] = _ng_c; _came_c[(_nx_c, _ny_c)] = _cur_c
                        heapq.heappush(_open_c, (_ng_c + math.hypot(_sb_c[0] - _nx_c, _sb_c[1] - _ny_c), (_nx_c, _ny_c)))
            if _sb_c not in _came_c and _sb_c != _sa_c:
                return None
            _cells_c = [_sb_c]; _cur_c2 = _sb_c
            while _cur_c2 != _sa_c:
                _cur_c2 = _came_c.get(_cur_c2, _sa_c)
                _cells_c.append(_cur_c2)
            _cells_c.reverse()
            _pts_c = [(ox + _ix_c * CELL + 5, oy + _iy_c * CELL + 5) for _ix_c, _iy_c in _cells_c]
            _pts_c = [(_pa_c.x, _pa_c.y)] + _dp_simplify(_pts_c, 10.0) + [(_pb_c.x, _pb_c.y)]
            _out_c = []
            for _q_c in _pts_c:
                if not _out_c or math.hypot(_q_c[0] - _out_c[-1][0], _q_c[1] - _out_c[-1][1]) > 1.0:
                    _out_c.append(_q_c)
            return _out_c
        _connectors = []; _bridges_m2 = list(_swarm_bridges)  # UPD-160: comeca so com travessias do enxame
        # UPD-143: CONEXAO grade -> avenidas do enxame (hoje desconexas): portal =
        # ponta de linha da grade dentro do corredor; stub A* organico ate o eixo.
        _seen_stub_g = set()
        for _pt_stub_g in _portal_pts_g:
            _key_stub_g = (round(_pt_stub_g.x / 120), round(_pt_stub_g.y / 120))
            if _key_stub_g in _seen_stub_g:
                continue
            _seen_stub_g.add(_key_stub_g)
            if not _avenue_lines_g:
                break
            _best_stub_g = None
            for _ln_av_g in _avenue_lines_g:
                _d_stub_g = _ln_av_g.distance(_pt_stub_g)
                if _best_stub_g is None or _d_stub_g < _best_stub_g[0]:
                    _best_stub_g = (_d_stub_g, _ln_av_g)
            if _best_stub_g is None or _best_stub_g[0] > 180:
                continue
            _near_stub_g = _nearest_pts(_pt_stub_g, _best_stub_g[1])[1]
            _path_stub_g = _astar_conn(_pt_stub_g, _near_stub_g)
            if _path_stub_g is None or len(_path_stub_g) < 2:
                continue
            _wl_stub_g = LineString(_path_stub_g).intersection(water_union).length if not water_union.is_empty else 0.0
            if _wl_stub_g > 80:
                continue
            _connectors.append((_path_stub_g, _wl_stub_g > 0))
            if _wl_stub_g > 0 and getattr(args, "pontes_raycast", False):
                _bridges_m2.append(_path_stub_g)
        # UPD-144: LINHA AMARELA do Mestre — completar via principal que termina
        # em nada: ponta solta de avenida ligada a rua rosa mais proxima via A*.
        _av_endpoints_g = {}
        for _ln_av_y in _avenue_lines_g:
            _cs_av_y = list(_ln_av_y.coords)
            if len(_cs_av_y) < 2:
                continue
            for _ep_av_y in (_cs_av_y[0], _cs_av_y[-1]):
                _key_av_y = (round(_ep_av_y[0] / 5), round(_ep_av_y[1] / 5))
                if _key_av_y in _av_endpoints_g:
                    _av_endpoints_g[_key_av_y][1] += 1
                else:
                    _av_endpoints_g[_key_av_y] = [Point(_ep_av_y), 1]
        _pink_lines_obj_g = [LineString(_pl_g) for _pl_g in _pink_lines_g if len(_pl_g) >= 2]
        for _pt_y_g, _cnt_y_g in _av_endpoints_g.values():
            if _cnt_y_g != 1:
                continue
            _best_y_g = None
            for _ln_pink_y_g in _pink_lines_obj_g:
                _d_y_g = _ln_pink_y_g.distance(_pt_y_g)
                if _best_y_g is None or _d_y_g < _best_y_g[0]:
                    _best_y_g = (_d_y_g, _ln_pink_y_g)
            if _best_y_g is None or _best_y_g[0] > 450:
                continue
            _near_y_g = _nearest_pts(_pt_y_g, _best_y_g[1])[1]
            _path_y_g = _astar_conn(_pt_y_g, _near_y_g)
            if _path_y_g is None or len(_path_y_g) < 2:
                continue
            _len_y_g = sum(math.hypot(_pb2[0] - _pa2[0], _pb2[1] - _pa2[1])
                           for _pa2, _pb2 in zip(_path_y_g, _path_y_g[1:]))
            if _len_y_g > 550:
                continue
            _yellow_paths_g.append(_path_y_g)
        # UPD-150 (ordem do Mestre): RECONEXAO de componente isolado — quarteirao
        # cuja rede (vermelhas+rosas+portais) nao toca avenida alguma ganha UMA
        # ligacao pelo lado de ca ate a via principal proxima, sem cruzar agua
        # (a ponte nao e o unico acesso de um quarteirao).
        _node_g2 = {}
        _par_g2 = []
        def _node_g2f(_x_g2, _y_g2):
            _k_g2 = (round(_x_g2 / 12), round(_y_g2 / 12))
            if _k_g2 not in _node_g2:
                _node_g2[_k_g2] = len(_par_g2)
                _par_g2.append(len(_par_g2))
            return _node_g2[_k_g2]
        def _find_g2f(_a_g2):
            while _par_g2[_a_g2] != _a_g2:
                _par_g2[_a_g2] = _par_g2[_par_g2[_a_g2]]
                _a_g2 = _par_g2[_a_g2]
            return _a_g2
        def _union_g2f(_a_g2, _b_g2):
            _ra_g2, _rb_g2 = _find_g2f(_a_g2), _find_g2f(_b_g2)
            if _ra_g2 != _rb_g2:
                _par_g2[_ra_g2] = _rb_g2
        def _link_g2f(_pts_g2):
            _prev_g2 = None
            for _x_g2, _y_g2 in _pts_g2:
                _nd_g2 = _node_g2f(float(_x_g2), float(_y_g2))
                if _prev_g2 is not None:
                    _union_g2f(_prev_g2, _nd_g2)
                _prev_g2 = _nd_g2
        for _sa_g2, _sb_g2 in _kept_seg:
            _link_g2f([_sa_g2, _sb_g2])
        for _pl_g2 in _pink_lines_g:
            _link_g2f(_pl_g2)
        for _path_g2, _br_g2 in _connectors:
            _link_g2f(_path_g2)
        _av_first_g2 = []
        for _ln_g2 in _avenue_lines_g:
            _cs_g2 = list(_ln_g2.coords)
            if _cs_g2:
                _av_first_g2.append(_node_g2f(float(_cs_g2[0][0]), float(_cs_g2[0][1])))
                _link_g2f(_cs_g2)
        _av_roots_g2 = {_find_g2f(_n_g2) for _n_g2 in _av_first_g2}
        _root_blocks_g2 = {}
        for _bi_g2, _rect_g2 in enumerate(_fine_rects_g):
            _rc_g2 = list(_rect_g2.exterior.coords)
            if not _rc_g2:
                continue
            _k_g2 = (round(float(_rc_g2[0][0]) / 12), round(float(_rc_g2[0][1]) / 12))
            if _k_g2 in _node_g2:
                _root_blocks_g2.setdefault(_find_g2f(_node_g2[_k_g2]), []).append(_bi_g2)
        _n_reconn_g2 = 0
        for _root_g2, _bis_g2 in _root_blocks_g2.items():
            if _root_g2 in _av_roots_g2:
                continue
            _best_iso_g2 = None
            for _bi_g2 in _bis_g2:
                if _bi_g2 >= len(blocks_m2):
                    continue
                _cen_g2 = blocks_m2[_bi_g2].centroid
                for _ln_g2 in _avenue_lines_g:
                    if _ln_g2.is_empty:
                        continue
                    _bx_g2 = _ln_g2.bounds
                    if _cen_g2.x < _bx_g2[0] - 320 or _cen_g2.x > _bx_g2[2] + 320 or \
                       _cen_g2.y < _bx_g2[1] - 320 or _cen_g2.y > _bx_g2[3] + 320:
                        continue
                    _near_g2 = _nearest_pts(_cen_g2, _ln_g2)[1]
                    _dist_g2 = _cen_g2.distance(_near_g2)
                    if _best_iso_g2 is None or _dist_g2 < _best_iso_g2[0]:
                        _best_iso_g2 = (_dist_g2, _bi_g2, _near_g2)
            if _best_iso_g2 is None or _best_iso_g2[0] > 320:
                continue
            _rect_iso_g2 = _fine_rects_g[_best_iso_g2[1]]
            _perim_iso_g2 = LineString(list(_rect_iso_g2.exterior.coords))
            _start_iso_g2 = _nearest_pts(_best_iso_g2[2], _perim_iso_g2)[1]
            _path_iso_g2 = _astar_conn(_start_iso_g2, _best_iso_g2[2])
            if _path_iso_g2 is None or len(_path_iso_g2) < 2:
                continue
            _wl_iso_g2 = LineString(_path_iso_g2).intersection(water_union).length if not water_union.is_empty else 0.0
            _len_iso_g2 = sum(math.hypot(_pb2[0] - _pa2[0], _pb2[1] - _pa2[1])
                              for _pa2, _pb2 in zip(_path_iso_g2, _path_iso_g2[1:]))
            if _wl_iso_g2 >= 3 or _len_iso_g2 > 340:
                continue
            _connectors.append((_path_iso_g2, False))
            _n_reconn_g2 += 1
        # UPD-146 (ordem do Mestre): PONTES onde faz sentido — ponta de rua rosa
        # de um lado, ponta alinhada do outro, travessia sobre agua <=80 m e
        # quarteiroes dos dois lados. Sem destino urbano dos dois lados, sem ponte.
        # UPD-150: registro unico com ESPACAMENTO MINIMO entre pontes (meio a
        # meio >=70 m, ponta a ponta >=30 m) — nunca duas nascendo/terminando
        # no mesmo ponto ou vizinhas.
        _accepted_br_g = []
        for _pb0_g in _bridges_m2:
            _pts0_g = list(_pb0_g)
            if len(_pts0_g) >= 2:
                _a0_g = (float(_pts0_g[0][0]), float(_pts0_g[0][1]))
                _b0_g = (float(_pts0_g[-1][0]), float(_pts0_g[-1][1]))
                _accepted_br_g.append((((_a0_g[0] + _b0_g[0]) / 2, (_a0_g[1] + _b0_g[1]) / 2), _a0_g, _b0_g))
        def _accept_bridge_g(_pa_br, _pb_br):
            if not getattr(args, "pontes_raycast", False):  # UPD-160: raycast desligado por padrao
                return False
            _ax_br, _ay_br = float(_pa_br.x), float(_pa_br.y)
            _bx_br, _by_br = float(_pb_br.x), float(_pb_br.y)
            _mx_br, _my_br = (_ax_br + _bx_br) / 2, (_ay_br + _by_br) / 2
            for (_m0_br, _a0_br, _b0_br) in _accepted_br_g:
                if math.hypot(_mx_br - _m0_br[0], _my_br - _m0_br[1]) < 70:
                    return False
                if min(math.hypot(_ax_br - _a0_br[0], _ay_br - _a0_br[1]),
                       math.hypot(_ax_br - _b0_br[0], _ay_br - _b0_br[1]),
                       math.hypot(_bx_br - _a0_br[0], _by_br - _a0_br[1]),
                       math.hypot(_bx_br - _b0_br[0], _by_br - _b0_br[1])) < 30:
                    return False
            _accepted_br_g.append(((_mx_br, _my_br), (_ax_br, _ay_br), (_bx_br, _by_br)))
            _bridges_m2.append([(_ax_br, _ay_br), (_bx_br, _by_br)])
            return True
        _seen_br_g = set()
        for _i1_br_g, (_p1_br_g, _d1_br_g, _li1_br_g) in enumerate(_pink_ends_g):
            if _i1_br_g in _seen_br_g:
                continue
            _ray_br_g = LineString([(_p1_br_g.x, _p1_br_g.y),
                                    (_p1_br_g.x + _d1_br_g[0] * 80, _p1_br_g.y + _d1_br_g[1] * 80)])
            if water_union.is_empty or _ray_br_g.intersection(water_union).length < 1:
                continue
            _cands_br_g = []
            for _i2_br_g, (_p2_br_g, _d2_br_g, _li2_br_g) in enumerate(_pink_ends_g):
                if _i2_br_g <= _i1_br_g or _i2_br_g in _seen_br_g:
                    continue
                _vx_br_g = _p2_br_g.x - _p1_br_g.x; _vy_br_g = _p2_br_g.y - _p1_br_g.y
                _dist_br_g = math.hypot(_vx_br_g, _vy_br_g)
                if _dist_br_g < 8 or _dist_br_g > 130:
                    continue
                if (_d1_br_g[0] * _vx_br_g + _d1_br_g[1] * _vy_br_g) / _dist_br_g < 0.5:
                    continue
                if (_d2_br_g[0] * -_vx_br_g + _d2_br_g[1] * -_vy_br_g) / _dist_br_g < 0.2:
                    continue
                _seg_br_g = LineString([(_p1_br_g.x, _p1_br_g.y), (_p2_br_g.x, _p2_br_g.y)])
                _wl_br_g = _seg_br_g.intersection(water_union).length if not water_union.is_empty else 0.0
                if _wl_br_g < 3 or _wl_br_g > 80:
                    continue
                _inter_br_g = _seg_br_g.intersection(water_union)
                _parts_br_g = [_inter_br_g] if _inter_br_g.geom_type == "LineString" else \
                    [g for g in getattr(_inter_br_g, "geoms", []) if getattr(g, "length", 0) > 0.5]
                if len(_parts_br_g) != 1:
                    continue
                if not blocks_union.is_empty and (_p1_br_g.distance(blocks_union) > 100 or _p2_br_g.distance(blocks_union) > 100):
                    continue
                _cands_br_g.append((_dist_br_g, _i2_br_g, _p2_br_g))
            _cands_br_g.sort(key=lambda _t_br: _t_br[0])
            for _dist_br_g, _i2_br_g, _p2_br_g in _cands_br_g:
                if _accept_bridge_g(_p1_br_g, _p2_br_g):
                    _seen_br_g.add(_i1_br_g); _seen_br_g.add(_i2_br_g)
                    break
        # UPD-148: ponte em T — ponta rosa voltada a agua pousando numa rua rosa
        # do outro lado (nao so ponta-a-ponta), travessia <=80 m sobre a agua.
        _pink_objs_g = [LineString(_pl) for _pl in _pink_lines_g if len(_pl) >= 2]
        for _i1_t_g, (_p1_t_g, _d1_t_g, _li1_t_g) in enumerate(_pink_ends_g):
            if _i1_t_g in _seen_br_g:
                continue
            _ray_t_g = LineString([(_p1_t_g.x, _p1_t_g.y),
                                   (_p1_t_g.x + _d1_t_g[0] * 80, _p1_t_g.y + _d1_t_g[1] * 80)])
            if water_union.is_empty or _ray_t_g.intersection(water_union).length < 1:
                continue
            _cands_t_g = []
            for _li2_t_g, _ln2_t_g in enumerate(_pink_objs_g):
                if _li2_t_g == _li1_t_g or _ln2_t_g.is_empty:
                    continue
                _bx_t_g = _ln2_t_g.bounds
                if _p1_t_g.x < _bx_t_g[0] - 140 or _p1_t_g.x > _bx_t_g[2] + 140 or \
                   _p1_t_g.y < _bx_t_g[1] - 140 or _p1_t_g.y > _bx_t_g[3] + 140:
                    continue
                _near_t_g = _nearest_pts(_p1_t_g, _ln2_t_g)[1]
                _dist_t_g = _p1_t_g.distance(_near_t_g)
                if _dist_t_g < 8 or _dist_t_g > 140:
                    continue
                _vx_t_g = _near_t_g.x - _p1_t_g.x; _vy_t_g = _near_t_g.y - _p1_t_g.y
                if (_d1_t_g[0] * _vx_t_g + _d1_t_g[1] * _vy_t_g) / _dist_t_g < 0.55:
                    continue
                _seg_t_g = LineString([(_p1_t_g.x, _p1_t_g.y), (_near_t_g.x, _near_t_g.y)])
                _wl_t_g = _seg_t_g.intersection(water_union).length if not water_union.is_empty else 0.0
                if _wl_t_g < 3 or _wl_t_g > 80:
                    continue
                _inter_t_g = _seg_t_g.intersection(water_union)
                _parts_t_g = [_inter_t_g] if _inter_t_g.geom_type == "LineString" else \
                    [g for g in getattr(_inter_t_g, "geoms", []) if getattr(g, "length", 0) > 0.5]
                if len(_parts_t_g) != 1:
                    continue
                if not blocks_union.is_empty and (_p1_t_g.distance(blocks_union) > 100 or _near_t_g.distance(blocks_union) > 100):
                    continue
                _cands_t_g.append((_dist_t_g, _near_t_g))
            _cands_t_g.sort(key=lambda _t_t: _t_t[0])
            for _dist_t_g, _near_t_g in _cands_t_g:
                if _accept_bridge_g(_p1_t_g, _near_t_g):
                    _seen_br_g.add(_i1_t_g)
                    break
        _simg2 = Image.new("L", (W, Hh), 0); _sd2 = ImageDraw.Draw(_simg2)
        def _draw_seg2(_a2, _b2, _wd2=1):
            _sd2.line([((_a2[0] - ox) / CELL, (_a2[1] - oy) / CELL), ((_b2[0] - ox) / CELL, (_b2[1] - oy) / CELL)],
                      fill=1, width=_wd2)
        for _sa2, _sb2 in _kept_seg:
            _draw_seg2(_sa2, _sb2, 1)
        for _path_c2, _br_c2 in _connectors:
            for _si_c2 in range(len(_path_c2) - 1):
                _draw_seg2(_path_c2[_si_c2], _path_c2[_si_c2 + 1], 1)
        for _pts_e2, _w_e2 in edges_w:
            for _si_e2 in range(len(_pts_e2) - 1):
                _draw_seg2((_pts_e2[_si_e2][0] + ox, _pts_e2[_si_e2][1] + oy),
                           (_pts_e2[_si_e2 + 1][0] + ox, _pts_e2[_si_e2 + 1][1] + oy),
                           max(1, int(round(_w_e2 / CELL))))
        for _pl2 in _pink_lines_g:
            for _si_p2 in range(len(_pl2) - 1):
                _draw_seg2(_pl2[_si_p2], _pl2[_si_p2 + 1], 1)
        for _path_y2 in _yellow_paths_g:
            for _si_y2 in range(len(_path_y2) - 1):
                _draw_seg2(_path_y2[_si_y2], _path_y2[_si_y2 + 1], 1)
        for _path_b2 in _bridges_m2:
            for _si_b2 in range(len(_path_b2) - 1):
                _draw_seg2(_path_b2[_si_b2], _path_b2[_si_b2 + 1], 1)
        _dist_st2 = ndimage.distance_transform_edt(np.asarray(_simg2) == 0) * CELL
        _served2 = 0
        for _poly_s2, _uso_s2, _pads_s2 in lots_m2:
            _cx_s2, _cy_s2 = _poly_s2.centroid.x, _poly_s2.centroid.y
            _ix_s2 = min(W - 1, max(0, int((_cx_s2 - ox) // CELL))); _iy_s2 = min(Hh - 1, max(0, int((_cy_s2 - oy) // CELL)))
            if _dist_st2[_iy_s2, _ix_s2] <= 25:
                _served2 += 1
        _ncomp2 = len(_groups_with_blocks_g)
        _km_contour = sum(math.hypot(_b2[0] - _a2[0], _b2[1] - _a2[1]) for _a2, _b2 in _kept_seg) / 1000.0
        _km_conn = sum(sum(math.hypot(_pq2[0] - _pq1[0], _pq2[1] - _pq1[1]) for _pq1, _pq2 in zip(_pth2, _pth2[1:]))
                       for _pth2, _br2 in _connectors) / 1000.0
        _area_terr2 = sum(_t2.area for _t2 in terr_polys)
        _area_blk2 = sum(_b2.area for _b2 in blocks_m2)
        # UPD-283 FECHO DE VAZIOS NA FONTE (decisao do Mestre): dentro do dominio
        # urbano NAO existe area sem lote. Sobra fina -> absorve no vizinho de
        # maior divisa; relevo acidentado (declive medio >=12% ou max >=30%) ->
        # zona de mata; plano encostando em avenida ou grande -> lote especial;
        # plano restante -> parque urbano (barato agora, predio publico depois).
        _gradHy_v, _gradHx_v = np.gradient(Hc, CELL)
        _slope_v = np.hypot(_gradHx_v, _gradHy_v) * 100.0
        # UPD-284: dominio SEM subtrair o corredor de avenidas — o miolo da
        # juncao entre avenidas largas era invisivel ao fecho (area branca sem
        # lote); o corredor entra como espaco viario e o miolo E classificado.
        _domain_v = unary_union(_group_polys_g) if _group_polys_g else Polygon()
        _ss_parts_v = [LineString(_pl).buffer(8) for _pl in _pink_lines_g if len(_pl) >= 2]
        if not corridor_union.is_empty:
            _ss_parts_v.append(corridor_union.buffer(2))
        _ss_parts_v += [LineString([_sa_v, _sb_v]).buffer(7) for _sa_v, _sb_v in _kept_seg]
        _ss_parts_v += [LineString(_pth_v).buffer(7) for _pth_v, _br_v in _connectors if len(_pth_v) >= 2]
        _ss_parts_v += [LineString(_pth_v).buffer(7) for _pth_v in _yellow_paths_g if len(_pth_v) >= 2]
        _street_space_v = unary_union(_ss_parts_v) if _ss_parts_v else Polygon()

        _street_extra_v = []  # UPD-283b: franjas de corredor viram reserva viaria

        def _residual_v():
            _cov_v = unary_union([_pl_v for _pl_v, _u_v, _p_v in lots_m2]) if lots_m2 else Polygon()
            _r_v = _domain_v.difference(_cov_v).difference(_street_space_v)
            if _street_extra_v:
                _r_v = _r_v.difference(unary_union(_street_extra_v))
            return _r_v

        _resid_stats_v = {"absorvidos": 0, "mata": 0, "parque": 0, "especial": 0,
                          "franja_viario": 0, "area_restante_m2": 0.0}
        from shapely import contains_xy as _contains_v
        for _pass_v in range(4):
            _parts_v = sorted([_q_v for _q_v in _as_polys(_residual_v()) if _q_v.area >= 1],
                              key=lambda _q_v: _q_v.area)
            if not _parts_v:
                break
            _tree_v = _STRTreeM2([_pl_v for _pl_v, _u_v, _p_v in lots_m2]) if lots_m2 else None
            _n_lots0_v = len(lots_m2)
            for _part_v in _parts_v:
                _mnx_v, _mny_v, _mxx_v, _mxy_v = _part_v.bounds
                _ix0_v = max(0, int((_mnx_v - ox) // CELL)); _ix1_v = min(W, int((_mxx_v - ox) // CELL) + 1)
                _iy0_v = max(0, int((_mny_v - oy) // CELL)); _iy1_v = min(Hh, int((_mxy_v - oy) // CELL) + 1)
                if _ix1_v <= _ix0_v or _iy1_v <= _iy0_v:
                    _smean_v = _smax_v = 0.0
                else:
                    _xs_v = ox + (np.arange(_ix0_v, _ix1_v) + 0.5) * CELL
                    _ys_v = oy + (np.arange(_iy0_v, _iy1_v) + 0.5) * CELL
                    _XX_v, _YY_v = np.meshgrid(_xs_v, _ys_v)
                    _in_v = _contains_v(_part_v, _XX_v, _YY_v)
                    _vals_v = _slope_v[_iy0_v:_iy1_v, _ix0_v:_ix1_v][_in_v] \
                        if _in_v.any() else np.array([0.0])
                    _smean_v = float(_vals_v.mean()); _smax_v = float(_vals_v.max())
                if _part_v.area < 700 or _part_v.buffer(-12).is_empty:
                    _best_v = None; _bestlen_v = -1.0
                    if _tree_v is not None:
                        for _ti_v in _tree_v.query(_part_v.buffer(2)):
                            _ti_v = int(_ti_v)
                            if _ti_v >= _n_lots0_v:
                                continue
                            _bl_v = _part_v.boundary.intersection(lots_m2[_ti_v][0].boundary).length
                            if _bl_v > _bestlen_v:
                                _bestlen_v = _bl_v; _best_v = _ti_v
                    if _best_v is None and _tree_v is not None:
                        _cand_v = [int(_ti_v) for _ti_v in _tree_v.query(_part_v.centroid.buffer(600))
                                   if int(_ti_v) < _n_lots0_v]
                        if _cand_v:
                            _best_v = min(_cand_v,
                                          key=lambda _ti_v: _part_v.distance(lots_m2[_ti_v][0]))
                    if _best_v is None:
                        continue
                    # UPD-283b: lasca longe do lote (>0,5 m) e franja de corredor
                    # (diagnostico NW: miolo 0-1,3 m a 8-15 m do lote) — fundir
                    # desconexa e descartar pedaco <80 m2 renascia o residuo.
                    if _part_v.distance(lots_m2[_best_v][0]) > 0.5:
                        # UPD-328: franja entre lote e corredor NAO descarta —
                        # fatia pelas testadas dos vizinhos (buffer 12) e funde
                        # em quem encosta (o descarte deixava o vao sem dono
                        # que o mapa HTML desenhava como faixa de mata).
                        _fatias_v = 0
                        _claimed_v = Polygon()
                        _cands_v = [int(_ti_v) for _ti_v in _tree_v.query(_part_v.buffer(12)) if int(_ti_v) < _n_lots0_v] if _tree_v is not None else []
                        _cands_v.sort(key=lambda _ti_v: -_part_v.boundary.intersection(lots_m2[_ti_v][0].buffer(12).boundary).length)
                        for _ci_v in _cands_v:
                            _piece_v = _part_v.intersection(lots_m2[_ci_v][0].buffer(12)).difference(_claimed_v)
                            if _piece_v.is_empty or _piece_v.area < 0.5:
                                continue
                            _claimed_v = _claimed_v.union(_piece_v)
                            _merged2_v = lots_m2[_ci_v][0].union(_piece_v)
                            if not _merged2_v.is_valid:
                                _merged2_v = _merged2_v.buffer(0)
                            _mp2_v = sorted(_as_polys(_merged2_v), key=lambda _q_v: -_q_v.area)
                            if _mp2_v:
                                lots_m2[_ci_v] = (_mp2_v[0], lots_m2[_ci_v][1], lots_m2[_ci_v][2])
                                _fatias_v += 1
                        _rest_v = _part_v.difference(_claimed_v if _fatias_v else Polygon())
                        if not _rest_v.is_empty and _rest_v.area >= 0.5:
                            _street_extra_v.append(_rest_v.buffer(0.05))
                        _resid_stats_v["franja_viario"] += 1
                        _resid_stats_v["absorvidos"] += 1
                        continue
                    _merged_v = lots_m2[_best_v][0].union(_part_v)
                    if not _merged_v.is_valid:
                        _merged_v = _merged_v.buffer(0)
                    _mparts_v = sorted(_as_polys(_merged_v), key=lambda _q_v: -_q_v.area)
                    if _mparts_v:
                        lots_m2[_best_v] = (_mparts_v[0], lots_m2[_best_v][1], lots_m2[_best_v][2])
                        for _mp_v in _mparts_v[1:]:
                            if _mp_v.area >= 700:  # UPD-328: <700 nao vira lote fantasma (era o "103" ilha)
                                lots_m2.append((_mp_v, lots_m2[_best_v][1], []))
                                _lot_flags_g.append(False)
                            else:
                                _street_extra_v.append(_mp_v.buffer(0.05))
                                _resid_stats_v["franja_viario"] += 1
                    _resid_stats_v["absorvidos"] += 1
                    continue
                if _smean_v >= 12.0 or _smax_v >= 30.0:
                    lots_m2.append((_part_v, "zona_mata", []))
                    _lot_flags_g.append(False)
                    _resid_stats_v["mata"] += 1
                elif (not corridor_union.is_empty and _part_v.distance(corridor_union) < 45) \
                        or _part_v.area >= 8000:
                    lots_m2.append((_part_v, "especial", _pads_for_lot(_part_v)))
                    _lot_flags_g.append(False)
                    _resid_stats_v["especial"] += 1
                else:
                    lots_m2.append((_part_v, "parque", []))
                    _lot_flags_g.append(False)
                    _resid_stats_v["parque"] += 1
        _resid_final_v = _residual_v()
        _resid_stats_v["area_restante_m2"] = round(float(_resid_final_v.area), 1)
        # diagnostico do residuo (UPD-283b): o que sobrou e onde encosta
        _rparts_v = sorted(_as_polys(_resid_final_v), key=lambda _q_v: -_q_v.area)
        _diag_v = []
        _tree_diag_v = _STRTreeM2([_pl_v for _pl_v, _u_v, _p_v in lots_m2]) if lots_m2 else None
        for _q_v in _rparts_v[:12]:
            _dmin_v = None
            if _tree_diag_v is not None:
                _cands_v = [int(_ti_v) for _ti_v in _tree_diag_v.query(_q_v.centroid.buffer(600))]
                if _cands_v:
                    _dmin_v = round(min(_q_v.distance(lots_m2[_ti_v][0]) for _ti_v in _cands_v), 1)
            _diag_v.append({"area": round(_q_v.area, 1),
                            "centroide": [round(_q_v.centroid.x), round(_q_v.centroid.y)],
                            "largura_miolo_m": round(2 * _q_v.buffer(-1).area / max(_q_v.length, 1), 1)
                            if _q_v.buffer(-1).area > 0 else 0.0,
                            "dist_lote_mais_perto_m": _dmin_v})
        _resid_stats_v["componentes_restantes"] = len(_rparts_v)
        print(f"[CITYGEN][5b-vazios] {_resid_stats_v} lotes={len(lots_m2)}", flush=True)
        print(f"[CITYGEN][5b-residuo] top={_diag_v}", flush=True)
        # UPD-298: saneamento final da particao (absorcoes do 5b podem recriar
        # furo/invalido) + residuo recalculado sobre a particao que vai ao mapa.
        lots_m2, _lot_flags_g, _san2_g = _sanitize_lots(lots_m2, _lot_flags_g)
        _resid_stats_v["area_restante_m2"] = round(float(_residual_v().area), 1)
        print(f"[CITYGEN][5b-saneamento2] {_san2_g} residuo={_resid_stats_v['area_restante_m2']}m2 "
              f"ancoras={sum(_lot_flags_g)}", flush=True)

        # ESTAGIO 6 — tipo_lote: funcao de cada lote com cotas debitaveis derivadas
        # de Santos (fator 0,20 = area urbanizada Tapera/Santos); cota e TETO.
        _tipos_cfg_g = [
            ("prefeitura_atual", 1, 6000, {"centro": .35, "avenida": .35, "frente": .30}),
            ("prefeitura_abandonada", 1, 4000, {"centro": .25, "ruina": .35, "frente": .20, "avenida": .20}),
            ("rodoviaria", 1, 8000, {"avenida": .50, "centro": .20, "frente": .30}),
            ("estadio", 1, 15000, {"centro": .20, "avenida": .30, "frente": .20, "area": .30}),
            ("aquario", 1, 6000, {"agua": .60, "avenida": .20, "frente": .20}),
            ("shopping_ativo", 1, 10000, {"avenida": .50, "centro": .30, "frente": .20}),
            ("shopping_abandonado", 1, 8000, {"ruina": .40, "avenida": .30, "frente": .30}),
            ("teatro_abandonado", 1, 3000, {"ruina": .50, "centro": .30, "frente": .20}),
            ("parque_diversoes", 1, 8000, {"avenida": .30, "centro": .20, "area": .30, "frente": .20}),
            ("cinema", 1, 3000, {"centro": .40, "avenida": .30, "frente": .30}),
            ("cemiterio", 1, 8000, {"alto": .35, "longe": .30, "avenida": .20, "area": .15}),
            ("teatro_ativo", 2, 3000, {"centro": .40, "frente": .30, "avenida": .30}),
            ("hospital", 2, 4000, {"centro": .30, "avenida": .40, "frente": .30}),
            ("biblioteca", 4, 2500, {"centro": .30, "avenida": .30, "frente": .40}),
            ("museu", 4, 3000, {"centro": .40, "avenida": .30, "frente": .30}),
            ("ferro_velho", 3, 4500, {"ruina": .40, "avenida": .30, "area": .30}),
            ("equipamento_publico", 6, 2500, {"centro": .40, "frente": .30, "avenida": .30}),
            ("industria_abandonada", 6, 5000, {"ruina": .50, "avenida": .30, "area": .20}),
            ("centro_esportivo", 7, 4000, {"centro": .30, "avenida": .30, "area": .40}),
            ("industria_ativa", 12, 6000, {"avenida": .40, "area": .40, "centro": .20}),
            ("galpao_abandonado", 15, 2500, {"ruina": .50, "avenida": .20, "area": .30}),
            ("posto_saude", 18, 1200, {"frente": .40, "centro": .30, "avenida": .30}),
            ("galpao_ativo", 35, 3000, {"avenida": .40, "area": .30, "frente": .30}),
            ("escola", 75, 1800, {"frente": .40, "centro": .20, "area": .40}),
            ("igreja", 75, 1000, {"frente": .30, "centro": .30, "area": .40}),
            ("casa_abandonada", 30, 100, {"ruina": .70, "frente": .10, "avenida": .20}),
            ("comercio_abandonado", 15, 120, {"ruina": .60, "frente": .20, "avenida": .20}),
            ("cortico", 300, 150, {"centro": .40, "frente": .30, "avenida": .30}),
            ("predio_residencial", 1500, 250, {"centro": .30, "avenida": .30, "frente": .20, "area": .20}),
            ("comercio_pequeno", 6600, 120, {"frente": .50, "avenida": .30, "centro": .20}),
        ]
        _amax_tipos_g = {"casa_abandonada": 900, "comercio_abandonado": 1200, "comercio_pequeno": 1500, "cortico": 2500}
        _fator_run_g = (_area_terr2 / 18.0e6) if _area_terr2 > 0 else 0.0
        def _quota_run_g(_q_g):
            return 1 if _q_g <= 2 else max(0, int(round(_q_g * _fator_run_g)))
        _hmin_g6, _hmax_g6 = float(_hn.min()), float(_hn.max())
        _lot_attrs_g = []
        for _poly_a6, _uso_a6, _pads_a6 in lots_m2:
            _cen_a6 = _poly_a6.centroid
            _ix_a6 = min(W - 1, max(0, int((_cen_a6.x - ox) // CELL)))
            _iy_a6 = min(Hh - 1, max(0, int((_cen_a6.y - oy) // CELL)))
            _coords_a6 = list(_poly_a6.exterior.coords)
            _testada_a6 = max([math.hypot(_coords_a6[_i_a6][0] - _coords_a6[_i_a6 - 1][0],
                                         _coords_a6[_i_a6][1] - _coords_a6[_i_a6 - 1][1])
                               for _i_a6 in range(1, len(_coords_a6))] or [0.0])
            _dcentro_a6 = math.hypot(_cen_a6.x - WORLD_M / 2, _cen_a6.y - WORLD_M / 2)
            _comp_a6 = {
                "centro": max(0.0, 1.0 - _dcentro_a6 / 3500.0),
                "longe": max(0.0, min(1.0, _dcentro_a6 / 3500.0)),
                "avenida": 0.0 if corridor_union.is_empty else max(0.0, 1.0 - _cen_a6.distance(corridor_union) / 400.0),
                "agua": 0.0 if water_union.is_empty else max(0.0, 1.0 - _cen_a6.distance(water_union) / 500.0),
                "frente": min(1.0, _testada_a6 / 25.0),
                "alto": ((_hn[_iy_a6, _ix_a6] - _hmin_g6) / (_hmax_g6 - _hmin_g6)) if _hmax_g6 > _hmin_g6 else 0.0,
                "ruina": max(0.0, min(1.0, _dcentro_a6 / 3500.0 * 0.7 +
                                      min(1.0, math.hypot(float(_grad_x_g[_iy_a6, _ix_a6]),
                                                          float(_grad_y_g[_iy_a6, _ix_a6])) / 0.15) * 0.3)),
            }
            _lot_attrs_g.append({"area": float(_poly_a6.area), "cen": _cen_a6, "comp": _comp_a6,
                                 # UPD-298: altitude EM METROS do campo Hc (era o
                                 # _hn normalizado 0-255 — bug pre-existente)
                                 "alt": float(Hc[_iy_a6, _ix_a6]), "testada": _testada_a6})
        _tipos_lote_g = [None] * len(lots_m2)
        for _iz6, _lt6 in enumerate(lots_m2):
            if _lt6[1] == "zona_mata":
                _tipos_lote_g[_iz6] = "zona_de_mata"
            elif _lt6[1] == "parque":  # UPD-283: parque urbano exportado como lote
                _tipos_lote_g[_iz6] = "parque"
        _quota_rest_g = { _n_t6: _quota_run_g(_q_t6) for _n_t6, _q_t6, _a_t6, _p_t6 in _tipos_cfg_g }
        _ordem_t6 = sorted(_tipos_cfg_g, key=lambda _t_t6: (_quota_rest_g[_t_t6[0]], -_t_t6[2]))
        for _nome_t6, _qfull_t6, _amin_t6, _pesos_t6 in _ordem_t6:
            _q_t6 = _quota_rest_g[_nome_t6]
            if _q_t6 <= 0:
                continue
            _wsum_t6 = sum(_pesos_t6.values()) or 1.0
            _amax_t6 = _amax_tipos_g.get(_nome_t6)
            _cands_t6 = []
            for _i_t6, _at_t6 in enumerate(_lot_attrs_g):
                if _tipos_lote_g[_i_t6] is not None or _at_t6["area"] < _amin_t6:
                    continue
                if _amax_t6 is not None and _at_t6["area"] > _amax_t6:
                    continue
                _sc_t6 = sum(_w_t6 * _at_t6["comp"].get(_k_t6, 0.0) for _k_t6, _w_t6 in _pesos_t6.items() if _k_t6 != "area") / _wsum_t6
                _sc_t6 += (_pesos_t6.get("area", 0.0) / _wsum_t6) * min(1.0, _at_t6["area"] / (_amin_t6 * 3.0))
                _sc_t6 += rng2.uniform(0, 0.04)
                _cands_t6.append((_sc_t6, _i_t6))
            _cands_t6.sort(reverse=True)
            _n_t6 = 0
            for _sc_t6, _i_t6 in _cands_t6:
                if _n_t6 >= _q_t6:
                    break
                if _qfull_t6 <= 2 and _sc_t6 < 0.55:
                    break
                _tipos_lote_g[_i_t6] = _nome_t6
                _n_t6 += 1
            _quota_rest_g[_nome_t6] -= _n_t6
        for _i_f6 in range(len(lots_m2)):
            if _tipos_lote_g[_i_f6] is None:
                _uso_f6 = lots_m2[_i_f6][1]
                _tipos_lote_g[_i_f6] = "condominio_residencial" if _uso_f6 == "condominio" else \
                    ("terreno_vago_especial" if _uso_f6 == "especial" else "casa")
        _conta_tipos_g6 = collections.Counter(_tipos_lote_g)
        print(f"[CITYGEN][6-tipos] fator_run={_fator_run_g:.3f} atribuidos={sum(1 for _t in _tipos_lote_g if _t)} "
              f"tipos={dict(sorted(_conta_tipos_g6.items()))}", flush=True)
        # ESTAGIO 7 — nomeacao generica orientada por palavras-chave (contexto da cidade)
        _ctx_raw_g7 = (args.contexto_cidade or "")
        _ctx_low_g7 = _ctx_raw_g7.lower()
        def _ctx_has_g7(*_ks_g7):
            return any(_k_g7 in _ctx_low_g7 for _k_g7 in _ks_g7)
        _pool_bairro_g7 = ["Boa Vista", "Santa Clara", "Jardim Aurora", "Vila Nova", "Bela Vista",
                           "Jardim das Palmeiras", "Vila Esperanca", "Jardim Primavera", "Vila Progresso"]
        if _ctx_has_g7("mata", "floresta", "arvore", "árvore", "serra", "morro"):
            _pool_bairro_g7 += ["Jatoba", "Ipe Rosa", "Cedro", "Figueira", "Jequitiba", "Jacaranda", "Pau-Brasil", "Aroeira"]
        if _ctx_has_g7("ferrovia", "trilho", "estacao", "estação", "trem"):
            _pool_bairro_g7 += ["Estacao Velha", "Vila Ferroviaria", "Patio Ferroviario", "Mandacaru"]
        if _ctx_has_g7("usina", "energia", "represa", "hidrel", "barragem"):
            _pool_bairro_g7 += ["Usina Velha", "Vila Represa", "Alto da Energia", "Barragem"]
        if _ctx_has_g7("rio", "corrego", "córrego", "lago", "ponte", "cachoeira"):
            _pool_bairro_g7 += ["Beira-Rio", "Largo do Lago", "Ponte Alta", "Vale Verde"]
        if _ctx_has_g7("industrial", "fabrica", "fábrica", "galpao", "galpão", "operaria"):
            _pool_bairro_g7 += ["Distrito Industrial", "Vila Operaria", "Patio Norte"]
        _pool_rua_g7 = ["das Acacias", "das Palmeiras", "do Ipe", "das Hortencias", "dos Cedros",
                        "das Figueiras", "do Jatoba", "dos Jasmins", "das Camélias", "do Alecrim",
                        "dos Pinheiros", "das Orquideas", "do Manaca", "das Bromelias"]
        _proper_g7 = []
        for _w_g7 in _ctx_raw_g7.split():
            _w_g7 = _w_g7.strip(".,;:()\"'")
            if _w_g7[:1].isupper() and len(_w_g7) > 2 and _w_g7.lower() not in ("tapera",):
                _proper_g7.append(_w_g7)
        _pool_rua_g7 += ["do " + _pn_g7 for _pn_g7 in _proper_g7[:12]]
        _rng_n7 = random.Random(seed + 4242)
        _rng_n7.shuffle(_pool_bairro_g7)
        _rng_n7.shuffle(_pool_rua_g7)
        _idx_nome_b7 = [0]
        _idx_nome_r7 = [0]
        def _proximo_nome_g7(_pool_g7, _idx_g7):
            _n_g7 = _pool_g7[_idx_g7[0] % len(_pool_g7)]
            _volta_g7 = _idx_g7[0] // len(_pool_g7)
            _idx_g7[0] += 1
            return _n_g7 + (f" {_volta_g7 + 1}" if _volta_g7 > 0 else "")
        _blk_alt_g7 = []
        _blk_agua_g7 = []
        for _bl_g7 in blocks_m2:
            _cen_g7 = _bl_g7.centroid
            _ix_g7 = min(W - 1, max(0, int((_cen_g7.x - ox) // CELL)))
            _iy_g7 = min(Hh - 1, max(0, int((_cen_g7.y - oy) // CELL)))
            _blk_alt_g7.append(float(_hn[_iy_g7, _ix_g7]))
            _blk_agua_g7.append(9999.0 if water_union.is_empty else float(_cen_g7.distance(water_union)))
        _par7 = list(range(len(blocks_m2)))
        def _find7(_a7):
            while _par7[_a7] != _a7:
                _par7[_a7] = _par7[_par7[_a7]]
                _a7 = _par7[_a7]
            return _a7
        if _tree_b is not None:
            for _i7 in range(len(blocks_m2)):
                _ci7 = blocks_m2[_i7].centroid
                for _j7 in [int(_x7) for _x7 in _tree_b.query(blocks_m2[_i7].buffer(90))]:
                    if _j7 <= _i7:
                        continue
                    _cj7 = blocks_m2[_j7].centroid
                    if int(_ci7.x // 500) == int(_cj7.x // 500) and int(_ci7.y // 500) == int(_cj7.y // 500):
                        _ra7, _rb7 = _find7(_i7), _find7(_j7)
                        if _ra7 != _rb7:
                            _par7[_ra7] = _rb7
        _comps7 = {}
        for _i7 in range(len(blocks_m2)):
            _comps7.setdefault(_find7(_i7), []).append(_i7)
        _comp_list7 = sorted(_comps7.values(),
                             key=lambda _ids7: (_blk_alt_g7[_ids7[0]] if _ids7 else 0.0))
        _alt_thr7 = sorted(_blk_alt_g7)[int(len(_blk_alt_g7) * 0.7)] if _blk_alt_g7 else 0.0
        # UPD-162 (ordem do Mestre): nomeacao hibrida em lote por bairro, DENTRO
        # do CityGen — contexto deterministico do mapa -> Ollama -> deterministico
        # melhorado -> Gemini (ultimo recurso). Cache naming_ia.json por contexto.
        _fontes_nome7 = {"ollama": 0, "deterministico": 0, "gemini": 0, "cache": 0}
        _usados_bairro7 = set(); _usados_rua7 = set()
        # UPD-163: dicionario congelado (tools/collect_names.py) p/ combinatoria deterministica
        _nomes_dados7 = {}
        _nd_path7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "names_data.json")
        if os.path.exists(_nd_path7):
            try:
                with open(_nd_path7, encoding="utf-8") as _fnd7:
                    _nomes_dados7 = json.load(_fnd7)
            except Exception:
                _nomes_dados7 = {}
        _pre7 = list(_nomes_dados7.get("prenomes", [])); _sob7 = list(_nomes_dados7.get("sobrenomes", []))
        _rng_n7.shuffle(_pre7); _rng_n7.shuffle(_sob7)
        _pessoas7 = []
        if _pre7 and _sob7:
            for _ip7 in range(len(_pre7) * len(_sob7)):
                _pessoas7.append(f"{_pre7[_ip7 % len(_pre7)]} {_sob7[(_ip7 // len(_pre7)) % len(_sob7)]}")
        def _nome_ok7(_n7, _usados7):
            return (isinstance(_n7, str) and 3 <= len(_n7.strip()) <= 42
                    and not any(c.isdigit() for c in _n7)
                    and _n7.strip().lower() not in _usados7
                    and all(c.isalpha() or c in " -'." for c in _n7.strip()))
        _flora7 = ["Jatobá", "Ipê", "Cedro", "Figueira", "Jequitibá", "Palmeira", "Araucária",
                   "Pitanga", "Jabuticaba", "Aroeira", "Manacá", "Camélia", "Hortência", "Orquídea",
                   "Bromélia", "Samambaia", "Pinheiro", "Acácia", "Jasmim", "Alecrim", "Bambu", "Jacarandá"]
        _fauna7 = ["Beija-Flor", "Bem-te-vi", "Sabiá", "Tucano", "Preguiça", "Tatu", "Quati", "Sagui"]
        _santos7 = ["Santa Clara", "São Benedito", "Santa Luzia", "São Jorge", "Santa Bárbara",
                    "São Sebastião", "Santa Rita", "São Roque"]
        _sufixos7 = ["das Acácias", "das Palmeiras", "do Ipê", "das Hortênsias", "dos Cedros",
                     "das Figueiras", "do Jatobá", "dos Jasmíins", "das Camélias", "do Alecrim",
                     "dos Pinheiros", "das Orquídeas", "do Manacá", "das Bromélias", "das Araucárias",
                     "da Pitanga", "do Beija-Flor", "do Bem-te-vi", "do Sabiá", "do Tucano",
                     "do Tatu", "da Preguiça", "do Ferreiro", "do Tecelão", "do Pescador",
                     "do Carpinteiro", "da Feira", "do Mercado", "da Estação Velha", "do Cruzeiro",
                     "da Lapa", "do Mirante", "da Cachoeira", "do Portal", "da Matriz", "das Quitandas",
                     "dos Operários", "do Ramal Ferroviário", "da Ponte Velha", "do Largo",
                     "da Vila Nova", "das Samambaias", "do Banhado", "das Jabuticabeiras"]
        _sufixos7 += _pool_rua_g7
        _sufixos7 += (_nomes_dados7.get("arvores", []) + _nomes_dados7.get("fauna", [])
                      + _nomes_dados7.get("santos", []) + _nomes_dados7.get("plantas", [])
                      + _nomes_dados7.get("natureza", [])
                      + ["do " + _p for _p in _nomes_dados7.get("profissoes", [])])
        _rng_suf7 = list(dict.fromkeys(_sufixos7)); _rng_n7.shuffle(_rng_suf7)
        # UPD-283 REDE FINAL DE RUAS NA FONTE: uma so malha (avenidas + rosas +
        # vermelhas + conectores/portais/amarelas que antes se perdiam na
        # exportacao), nodeada, clipada pelos lotes, snap guloso 2 m pelo centro
        # (sem encadear), dedupe de paralelas sobrepostas e poda de cadeias
        # terminais sem lote servido e fora da borda. Substitui o registro em
        # tres fontes + baldes por angulo do estagio 7.
        _src_lines_v = list(_avenue_lines_g)
        for _pl_v in _pink_lines_g:
            if len(_pl_v) >= 2:
                _src_lines_v.append(LineString(_pl_v))
        for _sa_v, _sb_v in _kept_seg:
            _src_lines_v.append(LineString([_sa_v, _sb_v]))
        # UPD-284: conector redundante nao entra — se as duas pontas ja estao
        # na MESMA componente da rede base (avenidas+grade) ele so corta
        # quina em X. Teste por componente (union-find sobre segmentos
        # nodeados); ligacao entre componentes distintas e mantida.
        _base_u_v = unary_union(_src_lines_v) if _src_lines_v else Polygon()
        _base_segs_v = [g_v for g_v in (list(_base_u_v.geoms) if hasattr(_base_u_v, "geoms") else [_base_u_v])
                        if g_v.geom_type == "LineString"]
        _dsu_v = {}

        def _dsu_find_v(_k_v):
            _dsu_v.setdefault(_k_v, _k_v)
            _r_v = _k_v
            while _dsu_v[_r_v] != _r_v:
                _r_v = _dsu_v[_r_v]
            while _dsu_v[_k_v] != _r_v:
                _dsu_v[_k_v], _k_v = _r_v, _dsu_v[_k_v]
            return _r_v

        def _dsu_union_v(_a_v, _b_v):
            _ra_v, _rb_v = _dsu_find_v(_a_v), _dsu_find_v(_b_v)
            if _ra_v != _rb_v:
                _dsu_v[_rb_v] = _ra_v

        def _nkey_v(_p_v):
            return (round(float(_p_v[0]), 1), round(float(_p_v[1]), 1))

        for _bs_v in _base_segs_v:
            _bcs_v = list(_bs_v.coords)
            _dsu_union_v(_nkey_v(_bcs_v[0]), _nkey_v(_bcs_v[-1]))
        _base_tree_v = _STRTreeM2(_base_segs_v) if _base_segs_v else None

        def _comp_at_v(_pt_v, _tol_v=3.0):
            if _base_tree_v is None:
                return None
            _cands_v = [int(_ti_v) for _ti_v in _base_tree_v.query(Point(_pt_v).buffer(_tol_v))]
            if not _cands_v:
                return None
            _bi_v = min(_cands_v, key=lambda _ti_v: _base_segs_v[_ti_v].distance(Point(_pt_v)))
            if _base_segs_v[_bi_v].distance(Point(_pt_v)) > _tol_v:
                return None
            _bcs_v = list(_base_segs_v[_bi_v].coords)
            return _dsu_find_v(_nkey_v(_bcs_v[0]))

        _n_conn_keep_v = 0; _n_conn_drop_v = 0
        _cand_paths_v = [list(_pth_v) for _pth_v, _br_v in _connectors if len(_pth_v) >= 2] + \
                        [list(_pth_v) for _pth_v in _yellow_paths_g if len(_pth_v) >= 2]
        for _pth_v in _cand_paths_v:
            _c0_v = _comp_at_v(_pth_v[0])
            _c1_v = _comp_at_v(_pth_v[-1])
            if _c0_v is not None and _c0_v == _c1_v:
                _n_conn_drop_v += 1
                continue
            _src_lines_v.append(LineString(_pth_v))
            _n_conn_keep_v += 1
            _join_v = []
            if _c0_v is not None:
                _join_v.append(_c0_v)
            if _c1_v is not None:
                _join_v.append(_c1_v)
            if _base_tree_v is not None:
                _ln_v = LineString(_pth_v)
                for _ti_v in _base_tree_v.query(_ln_v.buffer(0.5)):
                    _bcs_v = list(_base_segs_v[int(_ti_v)].coords)
                    _join_v.append(_dsu_find_v(_nkey_v(_bcs_v[0])))
            for _cj_v in _join_v[1:]:
                _dsu_union_v(_join_v[0], _cj_v)
        print(f"[CITYGEN][7-conectores] mantidos={_n_conn_keep_v} redundantes_removidos={_n_conn_drop_v}", flush=True)
        _lots_u_v = unary_union([_pl_v for _pl_v, _u_v, _p_v in lots_m2]) if lots_m2 else Polygon()
        _lots_er_v = _lots_u_v.buffer(-0.3)
        _fsegs_v = []
        _uni_v = unary_union(_src_lines_v) if _src_lines_v else Polygon()
        for _g_v in (list(_uni_v.geoms) if hasattr(_uni_v, "geoms") else [_uni_v]):
            if _g_v.geom_type != "LineString":
                continue
            _df_v = _g_v.difference(_lots_er_v)
            for _h_v in (list(_df_v.geoms) if hasattr(_df_v, "geoms") else [_df_v]):
                if _h_v.geom_type == "LineString" and _h_v.length > 1.0:
                    _fsegs_v.append(_h_v)
        # snap guloso pelo centro (2 m): junta pontas da mesma juncao sem
        # encadear cluster (o transitivo colapsava juncoes — UPD-282)
        _allp_v = []
        for _g_v in _fsegs_v:
            _allp_v.extend([(float(x), float(y)) for x, y in _g_v.coords])
        _centers_v = []; _grid_v = {}; _assign_v = {}
        for _p_v in _allp_v:
            if _p_v in _assign_v:
                continue
            _found_v = None
            _gx_v, _gy_v = int(_p_v[0] // 2.0), int(_p_v[1] // 2.0)
            for _dj_v in (-1, 0, 1):
                for _di_v in (-1, 0, 1):
                    for _ci_v in _grid_v.get((_gx_v + _di_v, _gy_v + _dj_v), []):
                        _c_v = _centers_v[_ci_v]
                        if math.hypot(_p_v[0] - _c_v[0], _p_v[1] - _c_v[1]) <= 2.0:
                            _found_v = _ci_v
                            break
                    if _found_v is not None:
                        break
                if _found_v is not None:
                    break
            if _found_v is None:
                _found_v = len(_centers_v)
                _centers_v.append([_p_v[0], _p_v[1], 1])
                _grid_v.setdefault((_gx_v, _gy_v), []).append(_found_v)
            else:
                _c_v = _centers_v[_found_v]
                _c_v[2] += 1
                _c_v[0] += (_p_v[0] - _c_v[0]) / _c_v[2]
                _c_v[1] += (_p_v[1] - _c_v[1]) / _c_v[2]
            _assign_v[_p_v] = _found_v
        _snapmap_v = {_p_v: (_centers_v[_ci_v][0], _centers_v[_ci_v][1])
                      for _p_v, _ci_v in _assign_v.items()}
        _fsegs2_v = []
        for _g_v in _fsegs_v:
            _coords_v = []
            for _x_v, _y_v in _g_v.coords:
                _s_v = _snapmap_v.get((float(_x_v), float(_y_v)), (float(_x_v), float(_y_v)))
                if not _coords_v or math.hypot(_s_v[0] - _coords_v[-1][0],
                                                _s_v[1] - _coords_v[-1][1]) > 0.05:
                    _coords_v.append(_s_v)
            if len(_coords_v) >= 2:
                _nl_v = LineString(_coords_v)
                if _nl_v.length > 0.5:
                    _fsegs2_v.append(_nl_v)
        _fsegs_v = [g_v for g_v in (list(unary_union(_fsegs2_v).geoms)
                                    if hasattr(unary_union(_fsegs2_v), "geoms")
                                    else [unary_union(_fsegs2_v)])
                    if g_v.geom_type == "LineString"]
        # UPD-283b: snap move vertices ate 2 m e pode empurrar trecho p/ dentro
        # do miolo do lote — clip final garante zero por construcao
        _fsegs3_v = []
        for _g_v in _fsegs_v:
            _df_v = _g_v.difference(_lots_er_v)
            for _h_v in (list(_df_v.geoms) if hasattr(_df_v, "geoms") else [_df_v]):
                if _h_v.geom_type == "LineString" and _h_v.length > 1.0:
                    _fsegs3_v.append(_h_v)
        _u3_v = unary_union(_fsegs3_v) if _fsegs3_v else Polygon()
        _fsegs_v = [g_v for g_v in (list(_u3_v.geoms) if hasattr(_u3_v, "geoms") else [_u3_v])
                    if g_v.geom_type == "LineString"]
        # dedupe de paralelas sobrepostas (mesma rua desenhada 2x a <1,2 m)
        if _fsegs_v:
            _tree_f_v = _STRTreeM2(_fsegs_v)
            _drop_v = set()
            for _i_v, _sg_v in enumerate(_fsegs_v):
                if _sg_v.length > 150.0:  # UPD-283b: duplicata nasce em trecho curto
                    continue
                for _j_v in _tree_f_v.query(_sg_v.buffer(1.2)):
                    _j_v = int(_j_v)
                    if _j_v == _i_v or _fsegs_v[_j_v].length <= _sg_v.length:
                        continue
                    if _sg_v.intersection(_fsegs_v[_j_v].buffer(1.2)).length > 0.8 * _sg_v.length:
                        _drop_v.add(_i_v)
                        break
            if _drop_v:
                _fsegs_v = [_sg_v for _i_v, _sg_v in enumerate(_fsegs_v) if _i_v not in _drop_v]
                _u2_v = unary_union(_fsegs_v)
                _fsegs_v = [g_v for g_v in (list(_u2_v.geoms) if hasattr(_u2_v, "geoms") else [_u2_v])
                            if g_v.geom_type == "LineString"]

        print(f"[CITYGEN][7-ruas] apos snap+dedupe: segmentos={len(_fsegs_v)} "
              f"| checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)

        def _key_v(_p_v):
            return (round(float(_p_v[0]), 1), round(float(_p_v[1]), 1))

        def _build_adj_v(_segs_v):
            _adj_r = {}
            for _si_v, _sg_v in enumerate(_segs_v):
                _cs_v = list(_sg_v.coords)
                _adj_r.setdefault(_key_v(_cs_v[0]), []).append((_si_v, _key_v(_cs_v[-1])))
                _adj_r.setdefault(_key_v(_cs_v[-1]), []).append((_si_v, _key_v(_cs_v[0])))
            return _adj_r

        _lots_tree_v = _STRTreeM2([_pl_v for _pl_v, _u_v, _p_v in lots_m2]) if lots_m2 else None

        def _chain_serves_v(_pts_v):
            if _lots_tree_v is None or len(_pts_v) < 2:
                return False
            _ln_v = LineString(_pts_v)
            return any(_ln_v.distance(lots_m2[int(_ti_v)][0]) <= 10.0
                       for _ti_v in _lots_tree_v.query(_ln_v.buffer(10.0)))

        _rect_v = (ox, oy, ox + W * CELL, oy + Hh * CELL)

        def _is_border_v(_p_v):
            return (_p_v[0] < _rect_v[0] + 6 or _p_v[0] > _rect_v[2] - 6
                    or _p_v[1] < _rect_v[1] + 6 or _p_v[1] > _rect_v[3] - 6)

        # poda de cadeias terminais injustificadas (inteiras, juncao a ponta):
        # sem lote servido a <=10 m e fora da borda = nao e rua, e resto de traco
        for _iter_v in range(300):
            _adj_cur_v = _build_adj_v(_fsegs_v)
            _removed_v = False
            _terms_v = [(_k_v, _v[0][0]) for _k_v, _v in _adj_cur_v.items() if len(_v) == 1]
            for _tk_v, _tseg_v in _terms_v:
                _chain_v = []; _pts_v = []; _cur_v = _tk_v; _seg_v = _tseg_v; _prev_v = -1
                _start_pt_v = None
                while True:
                    _chain_v.append(_seg_v)
                    _cs_v = list(_fsegs_v[_seg_v].coords)
                    _seq_v = _cs_v if _key_v(_cs_v[0]) == _cur_v else _cs_v[::-1]
                    _pts_v.extend(_seq_v if not _pts_v else _seq_v[1:])
                    _cur_v = _key_v(_seq_v[-1])
                    if len(_adj_cur_v.get(_cur_v, [])) != 2:
                        break
                    _nxt_v = [_si2_v for _si2_v, _ok2_v in _adj_cur_v[_cur_v] if _si2_v != _seg_v]
                    if not _nxt_v:
                        break
                    _prev_v = _seg_v
                    _seg_v = _nxt_v[0]
                if _is_border_v(_pts_v[0]) or _chain_serves_v(_pts_v):
                    continue
                _kill_v = set(_chain_v)
                _fsegs_v = [_sg_v for _si_v, _sg_v in enumerate(_fsegs_v) if _si_v not in _kill_v]
                _removed_v = True
                break
            if not _removed_v:
                break
        print(f"[CITYGEN][7-ruas] apos poda de cadeias: segmentos={len(_fsegs_v)} "
              f"| checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)
        _adj_fim_v = _build_adj_v(_fsegs_v)
        _dead_just_v = sum(1 for _k_v, _v_v in _adj_fim_v.items()
                            if len(_v_v) == 1 and not _is_border_v(_k_v))
        # agrupamento em vias: caminha cumprindo a CONTINUACAO MAIS RETA nas
        # juncoes (o resto — avenida que cruza rua — vira outra via que cruza)
        _adj_w_v = _build_adj_v(_fsegs_v)
        _used_w_v = set()
        _node_pt_v = {}
        for _sg_v in _fsegs_v:
            _cs_v = list(_sg_v.coords)
            _node_pt_v[_key_v(_cs_v[0])] = (float(_cs_v[0][0]), float(_cs_v[0][1]))
            _node_pt_v[_key_v(_cs_v[-1])] = (float(_cs_v[-1][0]), float(_cs_v[-1][1]))

        def _walk_w_v(_start_k_v, _first_seg_v):
            _pts_w = []
            _cur_w = _start_k_v
            _seg_w = _first_seg_v
            while True:
                _used_w_v.add(_seg_w)
                _cs_w = list(_fsegs_v[_seg_w].coords)
                _seq_w = _cs_w if _key_v(_cs_w[0]) == _cur_w else _cs_w[::-1]
                _pts_w.extend(_seq_w if not _pts_w else _seq_w[1:])
                _cur_w = _key_v(_seq_w[-1])
                if _cur_w == _start_k_v:
                    break
                _cands_w = [(_si_w, _ok_w) for _si_w, _ok_w in _adj_w_v.get(_cur_w, [])
                            if _si_w not in _used_w_v]
                if not _cands_w:
                    break
                if len(_adj_w_v.get(_cur_w, [])) == 1:
                    break
                _din_w = (_pts_w[-1][0] - _pts_w[-2][0], _pts_w[-1][1] - _pts_w[-2][1]) \
                    if len(_pts_w) >= 2 else (1.0, 0.0)
                _nd_w = math.hypot(*_din_w) or 1.0
                _din_w = (_din_w[0] / _nd_w, _din_w[1] / _nd_w)

                def _dot_w(_cand_w):
                    _si_w, _ok_w = _cand_w
                    _op_w = _node_pt_v[_ok_w]
                    _vw = (_op_w[0] - _pts_w[-1][0], _op_w[1] - _pts_w[-1][1])
                    _nw = math.hypot(*_vw) or 1.0
                    return (_vw[0] * _din_w[0] + _vw[1] * _din_w[1]) / _nw

                _seg_w = max(_cands_w, key=_dot_w)[0]
            return _pts_w

        _final_walks_v = []
        _avenue_u_v = unary_union(_avenue_lines_g) if _avenue_lines_g else Polygon()
        for _k_v in sorted(_adj_w_v, key=lambda _k_v: (_k_v[0], _k_v[1])):
            if len(_adj_w_v[_k_v]) != 1:
                continue
            for _si_v, _ok_v in list(_adj_w_v[_k_v]):
                if _si_v not in _used_w_v:
                    _pts_w = _walk_w_v(_k_v, _si_v)
                    if len(_pts_w) >= 2:
                        _ln_w = LineString(_pts_w)
                        _tipo_w = "Rua"
                        if not _avenue_u_v.is_empty and _ln_w.length > 0 and \
                                _ln_w.intersection(_avenue_u_v.buffer(7)).length > 0.5 * _ln_w.length:
                            _tipo_w = "Avenida"
                        _final_walks_v.append((_tipo_w, [(float(_x_w), float(_y_w)) for _x_w, _y_w in _pts_w]))
        for _si_v in range(len(_fsegs_v)):
            if _si_v in _used_w_v:
                continue
            _cs_v = list(_fsegs_v[_si_v].coords)
            _pts_w = _walk_w_v(_key_v(_cs_v[0]), _si_v)
            if len(_pts_w) >= 2:
                _ln_w = LineString(_pts_w)
                _tipo_w = "Rua"
                if not _avenue_u_v.is_empty and _ln_w.length > 0 and \
                        _ln_w.intersection(_avenue_u_v.buffer(7)).length > 0.5 * _ln_w.length:
                    _tipo_w = "Avenida"
                _final_walks_v.append((_tipo_w, [(float(_x_w), float(_y_w)) for _x_w, _y_w in _pts_w]))
        print(f"[CITYGEN][7-ruas-finais] vias={len(_final_walks_v)} segmentos={len(_fsegs_v)} "
              f"pontas_justificadas={_dead_just_v} fontes={len(_src_lines_v)}", flush=True)
        # UPD-298 (ordem do Mestre): PONTE x RUA reconciliadas na FONTE — a
        # lista exportada nasce das travessias da REDE FINAL sobre a agua
        # (<=80 m e urbano a <=30 m das duas margens), nao do enxame preliminar
        # (28 pontes do UPD-285 sem rua embaixo; travessia fora da regra vira
        # violacao que reprova no estagio 8).
        _final_bridges_v = []
        _bridge_violations_v = []
        if not water_union.is_empty:
            for _tipo_b8, _pts_b8 in _final_walks_v:
                _ln_b8 = LineString([(float(_x_b8), float(_y_b8)) for _x_b8, _y_b8 in _pts_b8])
                if _ln_b8.length < 1:
                    continue
                _inter_b8 = _ln_b8.intersection(water_union)
                _comps_b8 = []
                for _g_b8 in (list(_inter_b8.geoms) if hasattr(_inter_b8, "geoms") else [_inter_b8]):
                    if _g_b8.geom_type == "LineString" and _g_b8.length > 3.0:
                        _comps_b8.append(_g_b8)
                for _comp_b8 in _comps_b8:
                    # UPD-298b: urbano = ponta DA TRAVESSIA (margem) a <=30 m de
                    # lote — medir 5 m alem empurrava a Av. Amazonia p/ 30,7 m
                    # com a margem a 26,6 m (falso positivo de criterio).
                    _pa_b8 = Point(_comp_b8.coords[0])
                    _pb_b8 = Point(_comp_b8.coords[-1])
                    _urb_b8 = (not _lots_u_v.is_empty and _pa_b8.distance(_lots_u_v) <= 30.0
                               and _pb_b8.distance(_lots_u_v) <= 30.0)
                    _rec_b8 = [[round(float(_x_b8), 2), round(float(_y_b8), 2)]
                               for _x_b8, _y_b8 in _comp_b8.coords]
                    if _comp_b8.length <= 80.0 and _urb_b8:
                        _final_bridges_v.append(_rec_b8)
                    else:
                        _bridge_violations_v.append(
                            {"via": _tipo_b8, "comprimento_m": round(float(_comp_b8.length), 1),
                             "urbano_duas_margens": bool(_urb_b8), "trecho": _rec_b8})
        print(f"[CITYGEN][7-pontes] finais={len(_final_bridges_v)} "
              f"violacoes={len(_bridge_violations_v)} (preliminares do enxame={len(_bridges_m2)})",
              flush=True)

        _street_groups7 = []
        def _reg_street7(_tipo7, _pts7):
            _mx7 = sum(float(_p[0]) for _p in _pts7) / len(_pts7)
            _my7 = sum(float(_p[1]) for _p in _pts7) / len(_pts7)
            _ln7 = sum(math.hypot(float(_pts7[_k][0]) - float(_pts7[_k - 1][0]),
                                  float(_pts7[_k][1]) - float(_pts7[_k - 1][1])) for _k in range(1, len(_pts7)))
            _ag7 = 9999.0 if water_union.is_empty else float(Point(_mx7, _my7).distance(water_union))
            _street_groups7.append({"gid": len(_street_groups7), "tipo": _tipo7, "x": _mx7, "y": _my7,
                                    "len": _ln7, "agua": _ag7})
        # UPD-283: vias registradas = caminhadas da rede final (uma por via)
        for _tipo_v7, _pts_v7 in _final_walks_v:
            _reg_street7(_tipo_v7, _pts_v7)
        _comp_ctx7 = []
        for _ids7 in _comp_list7:
            _cx7 = sum(blocks_m2[_i7].centroid.x for _i7 in _ids7) / len(_ids7)
            _cy7 = sum(blocks_m2[_i7].centroid.y for _i7 in _ids7) / len(_ids7)
            _card7 = "Centro"
            if _cx7 < WORLD_M / 2 - 300 and _cy7 < WORLD_M / 2 - 300:
                _card7 = "Noroeste"
            elif _cx7 > WORLD_M / 2 + 300 and _cy7 > WORLD_M / 2 + 300:
                _card7 = "Sudeste"
            elif _cx7 < WORLD_M / 2 - 300 and _cy7 > WORLD_M / 2 + 300:
                _card7 = "Sudoeste"
            elif _cx7 > WORLD_M / 2 + 300 and _cy7 < WORLD_M / 2 - 300:
                _card7 = "Nordeste"
            elif _cx7 < WORLD_M / 2 - 300:
                _card7 = "Oeste"
            elif _cx7 > WORLD_M / 2 + 300:
                _card7 = "Leste"
            elif _cy7 < WORLD_M / 2 - 300:
                _card7 = "Norte"
            elif _cy7 > WORLD_M / 2 + 300:
                _card7 = "Sul"
            _comp_ctx7.append({"root": _find7(_ids7[0]), "x": _cx7, "y": _cy7,
                               "alt": sum(_blk_alt_g7[_i7] for _i7 in _ids7) / len(_ids7),
                               "agua": sum(min(_blk_agua_g7[_i7], 2000.0) for _i7 in _ids7) / len(_ids7),
                               "nblocos": len(_ids7), "cardinal": _card7, "ruas": []})
        for _sg7 in _street_groups7:
            _melhor_c7 = min(_comp_ctx7, key=lambda _c7: (_c7["x"] - _sg7["x"]) ** 2 + (_c7["y"] - _sg7["y"]) ** 2)
            _melhor_c7["ruas"].append(_sg7)
        def _cand_bairros7(_ctx7):
            _cands = []
            if _ctx7["agua"] < 250:
                _cands += ["Beira-Rio", "Largo do Lago", "Ponte Alta", "Vale Verde", "Margem do Lago",
                           "Praia do Rio", "Enseada Verde", "Corrego Fundo"]
            if _ctx7["alt"] >= _alt_thr7:
                _cands += ["Alto do Morro", "Mirante", "Vista Alegre", "Alto da Serra", "Espigão"]
            if _ctx_has_g7("ferrovia", "trilho", "estacao", "estação", "trem"):
                _cands += ["Estação Velha", "Vila Ferroviária", "Pátio Ferroviário"]
            if _ctx_has_g7("usina", "energia", "represa", "hidrel", "barragem"):
                _cands += ["Usina Velha", "Vila Represa", "Alto da Energia"]
            if _ctx_has_g7("industrial", "fabrica", "fábrica", "galpao", "galpão", "operaria"):
                _cands += ["Distrito Industrial", "Vila Operária"]
            _cands += _flora7 + ["Vila " + _f for _f in _flora7] + _fauna7 + _santos7
            _cands += ["Vila " + _s for _s in _sob7[:40]] + list(_nomes_dados7.get("natureza", []))
            _cands += ["Vila Nova", "Bela Vista", "Boa Vista", "Jardim Aurora", "Vila Esperança",
                       "Jardim Primavera", "Vila Progresso", "Santa Clara"]
            _rng_n7.shuffle(_cands)
            return _cands
        def _pick_bairro7(_ctx7, _pend7):
            for _cand7 in _cand_bairros7(_ctx7):
                for _variante7 in (_cand7, _cand7 + " do Norte", _cand7 + " do Sul",
                                   _cand7 + " do Leste", _cand7 + " do Oeste"):
                    if _nome_ok7(_variante7, _usados_bairro7 | _pend7):
                        return _variante7
            return None
        def _pick_rua7(_g7, _pend7):
            _usados7 = _usados_rua7 | _pend7
            for _suf7 in _rng_suf7:
                _nome7 = _g7["tipo"] + " " + _suf7
                if _nome_ok7(_nome7, _usados7):
                    return _nome7
            for _pn7 in _pessoas7:  # UPD-163: prenome+sobrenome (combinatoria grande)
                _nome7 = _g7["tipo"] + " " + _pn7
                if _nome_ok7(_nome7, _usados7):
                    return _nome7
            for _suf7 in _rng_suf7:
                for _card7 in (" do Norte", " do Sul", " do Leste", " do Oeste"):
                    _nome7 = _g7["tipo"] + " " + _suf7 + _card7
                    if _nome_ok7(_nome7, _usados7):
                        return _nome7
            return None
        def _parse_json7(_txt7):
            _a7, _b7 = _txt7.find("{"), _txt7.rfind("}")
            if _a7 < 0 or _b7 <= _a7:
                return None
            try:
                return json.loads(_txt7[_a7:_b7 + 1])
            except Exception:
                return None
        def _ollama_batch7(_prompt7):
            _req7 = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=json.dumps({"model": args.modelo_ia,
                                 "messages": [{"role": "user", "content": _prompt7}],
                                 "stream": False, "options": {"temperature": 0.7, "num_predict": 900}}).encode("utf-8"),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(_req7, timeout=float(args.ia_timeout)) as _resp7:
                _data7 = json.loads(_resp7.read().decode("utf-8"))
            return str(_data7.get("message", {}).get("content", ""))
        def _gemini_batch7(_prompt7):
            try:
                _tdir7 = os.path.dirname(os.path.abspath(__file__))
                if _tdir7 not in sys.path:
                    sys.path.insert(0, _tdir7)
                from gen_image_gemini import load_gemini_key
                from goblin_prompt_architect import call_gemini
                _key7 = load_gemini_key()
                if not _key7:
                    return ""
                _mod7 = os.environ.get("GEMINI_TEXT_MODEL", "").strip() or "gemini-3.5-flash"
                return call_gemini(_mod7, "", _prompt7, [], _key7)
            except Exception:
                return ""
        def _prompt_bairro7(_ctx7, _ruas7):
            _linhas7 = "; ".join(
                f'{_i + 1}) {_g["tipo"]} (~{int(_g["len"])} m, a {int(_g["agua"])} m da agua)'
                for _i, _g in enumerate(_ruas7))
            return (f"Voce nomeia bairros e ruas de uma cidade ficticia brasileira noir/urbex. "
                    f"Contexto da cidade: {_ctx_raw_g7 or 'cidade ficticia na mata atlantica'}. "
                    f"Bairro: {int(_ctx7['nblocos'])} quarteiroes, altitude media {int(_ctx7['alt'])} m, "
                    f"distancia media a agua {int(_ctx7['agua'])} m, regiao {_ctx7['cardinal']}. "
                    f"De 1 nome de bairro (sem numero) e nomes para estas {len(_ruas7)} vias, NA MESMA ORDEM, "
                    f"cada nome comecando com o tipo indicado, sem numeros, sem repetir, sem marcas nem "
                    f"nomes de pessoas ou lugares reais: {_linhas7}. "
                    f'Responda SOMENTE JSON: {{"bairro": "...", "ruas": ["...", ...]}}')
        _nomes_bairro_pre7 = {}; _nomes_rua_pre7 = {}
        def _aplicar_nomes7(_ctx7, _bairro_n7, _ruas_n7, _fonte7, _force7=False, _salvage7=False):
            if not isinstance(_ruas_n7, list) or len(_ruas_n7) != len(_ctx7["ruas"]):
                return None
            _b7 = str(_bairro_n7).strip() if _bairro_n7 is not None else ""
            _lista7 = []
            for _g7, _rn7 in zip(_ctx7["ruas"], _ruas_n7):
                _rn7 = str(_rn7).strip()
                _partes7 = _rn7.split()
                if _partes7 and _partes7[0] in ("Rua", "Avenida", "Travessa"):
                    _partes7[0] = _g7["tipo"]; _rn7 = " ".join(_partes7)
                elif not _rn7.startswith(_g7["tipo"]):
                    _rn7 = _g7["tipo"] + " " + _rn7
                _lista7.append(_rn7)
            _orig_b7 = _fonte7; _origs7 = [_fonte7] * len(_lista7)
            if not _force7:
                if not _nome_ok7(_b7, _usados_bairro7):
                    if not _salvage7:
                        return None
                    _b7 = _pick_bairro7(_ctx7, set()) or _b7; _orig_b7 = "deterministico"
                    if not _nome_ok7(_b7, _usados_bairro7):
                        return None
                _vistos7 = set(); _novas7 = []
                for _k7, _rn7 in enumerate(_lista7):
                    if _nome_ok7(_rn7, _usados_rua7 | _vistos7):
                        _novas7.append(_rn7)
                    elif _salvage7:  # UPD-163: salva o lote inteiro, troca so o nome ruim
                        _det7 = _pick_rua7(_ctx7["ruas"][_k7], _usados_rua7 | _vistos7 | {_b7.lower()})
                        if not _det7:
                            return None
                        _novas7.append(_det7); _origs7[_k7] = "deterministico"
                    else:
                        return None
                    _vistos7.add(_novas7[-1].lower())
                _lista7 = _novas7
            _usados_bairro7.add(_b7.lower())
            for _rn7 in _lista7:
                _usados_rua7.add(_rn7.lower())
            _nomes_bairro_pre7[_ctx7["root"]] = _b7
            for _g7, _rn7 in zip(_ctx7["ruas"], _lista7):
                _nomes_rua_pre7[_g7["gid"]] = _rn7
            _fontes_nome7[_orig_b7] = _fontes_nome7.get(_orig_b7, 0) + 1
            for _o7 in _origs7:
                _fontes_nome7[_o7] = _fontes_nome7.get(_o7, 0) + 1
            return {"bairro": _b7, "ruas": _lista7}
        _cache_nome7 = {}
        _cache_path7 = os.path.join(out_dir, "naming_ia.json")
        if os.path.exists(_cache_path7):
            try:
                with open(_cache_path7, encoding="utf-8") as _fc7:
                    _cache_nome7 = json.load(_fc7)
            except Exception:
                _cache_nome7 = {}
        _ollama_falhas7 = 0; _ollama_aberto7 = False
        for _ctx7 in _comp_ctx7:
            _ruas7 = _ctx7["ruas"]
            _chave7 = hashlib.sha1(json.dumps(
                {"ctx": _ctx_raw_g7, "x": round(_ctx7["x"]), "y": round(_ctx7["y"]),
                 "alt": int(_ctx7["alt"]), "agua": int(_ctx7["agua"]),
                 "ruas": [[_g["tipo"], int(_g["len"])] for _g in _ruas7]},
                sort_keys=True).encode("utf-8")).hexdigest()[:16]
            _aplicado7 = None
            if not args.sem_ia and _chave7 in _cache_nome7:
                _c7 = _cache_nome7[_chave7]
                _aplicado7 = _aplicar_nomes7(_ctx7, _c7.get("bairro"), _c7.get("ruas"), "cache")
            if _aplicado7 is None and not args.sem_ia and not _ollama_aberto7:
                # UPD-163: lotes de ate 12 vias/chamada (resposta curta cabe no timeout)
                _ruas_ai7 = [None] * len(_ruas7); _bairro_ai7 = None; _falha_ollama7 = False
                for _ci7 in range(0, max(1, len(_ruas7)), 12):
                    _lote7 = _ruas7[_ci7:_ci7 + 12]
                    try:
                        _obj7 = _parse_json7(_ollama_batch7(_prompt_bairro7(_ctx7, _lote7)))
                    except Exception:
                        _obj7 = None
                    if not _obj7 or not isinstance(_obj7.get("ruas"), list) or len(_obj7.get("ruas")) != len(_lote7):
                        _falha_ollama7 = True; break
                    if _ci7 == 0:
                        _bairro_ai7 = _obj7.get("bairro")
                    for _k7, _rn7 in enumerate(_obj7.get("ruas")):
                        _ruas_ai7[_ci7 + _k7] = _rn7
                if not _falha_ollama7 and (_ruas_ai7 or _bairro_ai7):
                    _aplicado7 = _aplicar_nomes7(_ctx7, _bairro_ai7, _ruas_ai7, "ollama", _salvage7=True)
                if _aplicado7 is not None:
                    _ollama_falhas7 = 0
                else:
                    _ollama_falhas7 += 1
                    if _ollama_falhas7 >= 3 and not _ollama_aberto7:
                        _ollama_aberto7 = True
                        print("[CITYGEN][7-nomeacao] Ollama falhou 3x seguidas — disjuntor aberto, resto deterministico", flush=True)
            _det_bairro7 = None; _det_ruas7 = None
            if _aplicado7 is None:
                _pend7 = set()
                _det_bairro7 = _pick_bairro7(_ctx7, _pend7)
                if _det_bairro7:
                    _pend7.add(_det_bairro7.lower())
                _det_ruas7 = []
                for _g7 in _ruas7:
                    _rn7 = _pick_rua7(_g7, _pend7)
                    _det_ruas7.append(_rn7)
                    if _rn7:
                        _pend7.add(_rn7.lower())
                if _det_bairro7 and all(_det_ruas7):
                    _aplicado7 = _aplicar_nomes7(_ctx7, _det_bairro7, _det_ruas7, "deterministico")
            if _aplicado7 is None and not args.sem_ia:
                try:
                    _obj7 = _parse_json7(_gemini_batch7(_prompt_bairro7(_ctx7, _ruas7)))
                    if _obj7:
                        _aplicado8 = _aplicar_nomes7(_ctx7, _obj7.get("bairro"), _obj7.get("ruas"), "gemini")
                        if _aplicado8 is not None:
                            _aplicado7 = _aplicado8
                except Exception:
                    pass
                time.sleep(2.0)  # respiro entre requisicoes (limite por minuto)
            if _aplicado7 is None:
                _b7 = _det_bairro7 or "Centro"
                _rn7s = []
                for _g7, _rn7 in zip(_ruas7, (_det_ruas7 or [])):
                    _rn7s.append(_rn7 or (_g7["tipo"] + " Sem Nome"))
                _aplicado7 = _aplicar_nomes7(_ctx7, _b7, _rn7s, "deterministico", _force7=True)
            if _aplicado7 is not None:
                _cache_nome7[_chave7] = _aplicado7
        try:
            with open(_cache_path7, "w", encoding="utf-8") as _fc7:
                json.dump(_cache_nome7, _fc7, ensure_ascii=False)
        except Exception:
            pass
        print(f"[CITYGEN][7-nomeacao] fontes={_fontes_nome7} bairros={len(_comp_ctx7)} vias={len(_street_groups7)}", flush=True)
        _bairro_por_bloco7 = [None] * len(blocks_m2)
        _nomes_bairro_usados7 = set()
        for _ids7 in _comp_list7:
            _cenx7 = sum(blocks_m2[_i7].centroid.x for _i7 in _ids7) / len(_ids7)
            _ceny7 = sum(blocks_m2[_i7].centroid.y for _i7 in _ids7) / len(_ids7)
            _altm7 = sum(_blk_alt_g7[_i7] for _i7 in _ids7) / len(_ids7)
            _aguam7 = sum(min(_blk_agua_g7[_i7], 2000.0) for _i7 in _ids7) / len(_ids7)
            _nome_b7 = _nomes_bairro_pre7[_find7(_ids7[0])]  # UPD-162: nome hibrido pre-gerado
            _nomes_bairro_usados7.add(_nome_b7)
            for _i7 in _ids7:
                _bairro_por_bloco7[_i7] = _nome_b7
        _named_segs_g7 = []
        def _add_named_polyline_g7(_pts_g7, _nome_g7, _gid_g7):
            _dirx_g7, _diry_g7 = _pts_g7[-1][0] - _pts_g7[0][0], _pts_g7[-1][1] - _pts_g7[0][1]
            _dl_g7 = math.hypot(_dirx_g7, _diry_g7) or 1.0
            _ux_g7, _uy_g7 = _dirx_g7 / _dl_g7, _diry_g7 / _dl_g7
            for _ia_g7 in range(len(_pts_g7) - 1):
                _ax_g7, _ay_g7 = float(_pts_g7[_ia_g7][0]), float(_pts_g7[_ia_g7][1])
                _bx_g7, _by_g7 = float(_pts_g7[_ia_g7 + 1][0]), float(_pts_g7[_ia_g7 + 1][1])
                _seglen_g7 = math.hypot(_bx_g7 - _ax_g7, _by_g7 - _ay_g7)
                _nseg_g7 = max(1, int(math.ceil(_seglen_g7 / 60.0)))
                for _ks7 in range(_nseg_g7):
                    _t0_g7, _t1_g7 = _ks7 / _nseg_g7, (_ks7 + 1) / _nseg_g7
                    _named_segs_g7.append((_ax_g7 + (_bx_g7 - _ax_g7) * _t0_g7, _ay_g7 + (_by_g7 - _ay_g7) * _t0_g7,
                                           _ax_g7 + (_bx_g7 - _ax_g7) * _t1_g7, _ay_g7 + (_by_g7 - _ay_g7) * _t1_g7,
                                           _nome_g7, _gid_g7, _ux_g7, _uy_g7))
        # UPD-283: segmentos nomeados saem das caminhadas da rede final
        _gid7 = 0
        for _tipo_v7, _pts_v7 in _final_walks_v:
            _add_named_polyline_g7(_pts_v7, _nomes_rua_pre7[_gid7], _gid7)
            _gid7 += 1
        _seg_buckets7 = {}
        for _si7, _sg7 in enumerate(_named_segs_g7):
            _mx7, _my7 = (_sg7[0] + _sg7[2]) / 2, (_sg7[1] + _sg7[3]) / 2
            _seg_buckets7.setdefault((int(_mx7 // 120), int(_my7 // 120)), []).append(_si7)
        def _dist_pseg_g7(_px7, _py7, _sg7):
            _ax7, _ay7, _bx7, _by7 = _sg7[0], _sg7[1], _sg7[2], _sg7[3]
            _dx7, _dy7 = _bx7 - _ax7, _by7 - _ay7
            _l2_7 = _dx7 * _dx7 + _dy7 * _dy7 or 1.0
            _t7 = max(0.0, min(1.0, ((_px7 - _ax7) * _dx7 + (_py7 - _ay7) * _dy7) / _l2_7))
            _qx7, _qy7 = _ax7 + _dx7 * _t7, _ay7 + _dy7 * _t7
            return math.hypot(_px7 - _qx7, _py7 - _qy7), _qx7, _qy7
        _lot_rua_g7 = [None] * len(lots_m2)
        _lot_num_g7 = [0] * len(lots_m2)
        _lot_bairro_g7 = [None] * len(lots_m2)
        for _il7, (_poly_l7, _uso_l7, _pads_l7) in enumerate(lots_m2):
            _cen_l7 = _lot_attrs_g[_il7]["cen"]
            _best7 = None
            _bcx7, _bcy7 = int(_cen_l7.x // 120), int(_cen_l7.y // 120)
            for _ring7 in range(0, 4):
                _seen7 = set()
                for _dbx7 in range(-_ring7, _ring7 + 1):
                    for _dby7 in range(-_ring7, _ring7 + 1):
                        if max(abs(_dbx7), abs(_dby7)) != _ring7:
                            continue
                        for _si7 in _seg_buckets7.get((_bcx7 + _dbx7, _bcy7 + _dby7), []):
                            if _si7 in _seen7:
                                continue
                            _seen7.add(_si7)
                            _sg7 = _named_segs_g7[_si7]
                            _d7, _qx7, _qy7 = _dist_pseg_g7(_cen_l7.x, _cen_l7.y, _sg7)
                            if _best7 is None or _d7 < _best7[0]:
                                _best7 = (_d7, _sg7, _qx7, _qy7)
                if _best7 is not None and (_ring7 >= 1 or _best7[0] < 120):
                    break
            if _best7 is None:
                _lot_rua_g7[_il7] = ("Sem rua definida", -1, 0.0, 0)
            else:
                _sg7 = _best7[1]
                _side7 = 1 if (_sg7[6] * (_cen_l7.y - _best7[3]) - _sg7[7] * (_cen_l7.x - _best7[2])) >= 0 else -1
                _s7 = _cen_l7.x * _sg7[6] + _cen_l7.y * _sg7[7]
                _lot_rua_g7[_il7] = (_sg7[4], _sg7[5], _s7, _side7)
            _blk7 = None
            if _tree_b is not None:
                for _j7 in [int(_x7) for _x7 in _tree_b.query(_cen_l7)]:
                    if blocks_m2[_j7].covers(_cen_l7):
                        _blk7 = _j7
                        break
            if _blk7 is None and blocks_m2:
                _blk7 = min(range(len(blocks_m2)),
                            key=lambda _j7: (_cen_l7.x - blocks_m2[_j7].centroid.x) ** 2 +
                                            (_cen_l7.y - blocks_m2[_j7].centroid.y) ** 2)
            _lot_bairro_g7[_il7] = _bairro_por_bloco7[_blk7] if _blk7 is not None else "Centro"
        _por_rua7 = {}
        for _il7 in range(len(lots_m2)):
            _nome7, _gid_l7, _s7, _side7 = _lot_rua_g7[_il7]
            _por_rua7.setdefault((_gid_l7, _nome7), []).append((_s7, _side7, _il7))
        for (_gid_l7, _nome7), _lst7 in _por_rua7.items():
            _lst7.sort()
            _rank7 = {}
            for _s7, _side7, _il7 in _lst7:
                _rank7[_side7] = _rank7.get(_side7, 0) + 1
                _lot_num_g7[_il7] = 100 + 2 * _rank7[_side7] + (1 if _side7 > 0 else 2)
        _lot_nomeacao_g7 = [{"bairro": _lot_bairro_g7[_i7], "rua": _lot_rua_g7[_i7][0],
                             "numero": _lot_num_g7[_i7]} for _i7 in range(len(lots_m2))]
        print(f"[CITYGEN][7-nomeacao] bairros={len(_nomes_bairro_usados7)} ruas_nomeadas={_gid7} "
              f"contexto={'sim' if _ctx_raw_g7 else 'generico'}", flush=True)
        stats["marco2"] = {"territorios": len(terr_polys), "quarteiroes": len(blocks_m2),
                           "cobertura_territorios_pct": round(100.0 * _area_blk2 / _area_terr2, 1) if _area_terr2 > 0 else 0.0,
                           "celulas_grade": _n_cells_g, "quadrantes_abertos_uc": len(_open_blocks_g),
                           "celulas_retangulares_pct": round(100.0 * _n_rect_g / max(1, _n_cells_g), 1),
                           "verdes_obrigatorios_celulas": _n_green_cells_g,
                           "lotes": len(lots_m2), "condominios": sum(1 for _u2 in lots_m2 if _u2[1] == "condominio"),
                           "lotes_especiais": sum(1 for _u2 in lots_m2 if _u2[1].startswith("especial")),
                           "tipos_lote_contagem": dict(sorted(collections.Counter(_tipos_lote_g).items())),
                           "bairros": len(_nomes_bairro_usados7),
                           "parques": len(parks_m2), "contorno_km": round(_km_contour, 1),
                           "conectores": len(_connectors), "conectores_km": round(_km_conn, 1),
                           "pontes": len(_final_bridges_v), "nomeacao_fontes": dict(_fontes_nome7),
                           "mapa_city": "mapa-city.json",
                           "vazios_5b": _resid_stats_v, "vias_finais": len(_final_walks_v),
                           "pontas_justificadas": _dead_just_v,
                           "completacoes_amarelas": len(_yellow_paths_g),
                           "reconexoes_isolados": _n_reconn_g2,
                           "componentes_aneis": _ncomp2,
                           "lotes_servidos": f"{_served2}/{len(lots_m2)}"}
        print(f"[CITYGEN][5-marco2] {stats['marco2']} | checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)
        _img2 = Image.new("RGB", (S, S), (22, 26, 22)); _d2 = ImageDraw.Draw(_img2, "RGBA")
        for _iy2 in range(Hh):
            for _ix2 in range(W):
                _v2 = int(_hn[_iy2, _ix2])
                _d2.rectangle([_ix2 * _cpx, _iy2 * _cpx, _ix2 * _cpx + _cpx + 1, _iy2 * _cpx + _cpx + 1],
                              fill=(30 + _v2 // 3, 38 + _v2 // 3, 30 + _v2 // 4))
        for _terr2 in terr_polys:
            _d2.polygon([T(x - ox, y - oy) for x, y in _terr2.exterior.coords], outline=(150, 150, 150, 110), width=1)
        for _pk2 in parks_m2:
            _d2.polygon([T(x - ox, y - oy) for x, y in _pk2.exterior.coords], fill=(60, 160, 90, 130))
        for _bl2 in blocks_m2:
            _d2.polygon([T(x - ox, y - oy) for x, y in _bl2.exterior.coords], outline=(200, 200, 200, 120), width=1)
        for _il2, (_poly_l2, _uso_l2, _pads_l2) in enumerate(lots_m2):
            _tipo_l2 = _tipos_lote_g[_il2] if _il2 < len(_tipos_lote_g) else _uso_l2
            if _tipo_l2.endswith("_abandonado") or _tipo_l2.endswith("_abandonada"):
                _fill_l2 = (175, 115, 75, 150)
            elif _tipo_l2 in ("prefeitura_atual", "biblioteca", "museu", "teatro_ativo", "rodoviaria",
                              "cemiterio", "escola", "igreja", "posto_saude", "hospital", "cinema",
                              "centro_esportivo", "equipamento_publico"):
                _fill_l2 = (120, 150, 235, 150)
            elif _tipo_l2 in ("industria_ativa", "galpao_ativo", "ferro_velho", "shopping_ativo",
                              "estadio", "aquario", "parque_diversoes"):
                _fill_l2 = (80, 200, 185, 150)
            elif _tipo_l2 == "comercio_pequeno":
                _fill_l2 = (235, 200, 110, 150)
            elif _tipo_l2 == "condominio_residencial":
                _fill_l2 = (205, 130, 235, 140)
            elif _tipo_l2 == "zona_de_mata":
                _fill_l2 = (35, 95, 55, 210)
            elif _tipo_l2 == "terreno_vago_especial":
                _fill_l2 = (120, 125, 125, 130)
            elif _tipo_l2 in ("predio_residencial", "cortico"):
                _fill_l2 = (170, 170, 170, 110)
            else:
                _fill_l2 = None
            if _fill_l2 is not None:
                _d2.polygon([T(x - ox, y - oy) for x, y in _poly_l2.exterior.coords], fill=_fill_l2)
            else:
                _d2.polygon([T(x - ox, y - oy) for x, y in _poly_l2.exterior.coords], outline=(170, 170, 170, 90), width=1)
            for _pad2 in _pads_l2:
                _d2.polygon([T(x - ox, y - oy) for x, y in _pad2.exterior.coords], fill=(255, 120, 60, 220))
        # UPD-141: agua desenhada por ultimo (rios, lagos e corregos D8 visiveis sobre parques)
        for _gp2 in _as_polys(water_union):
            _d2.polygon([T(x - ox, y - oy) for x, y in _gp2.exterior.coords], fill=(70, 130, 200, 110))
        for _ms3 in hydro["corregos_derivados"]:
            _pp3 = _ms3.get("pts", [])
            if len(_pp3) >= 2:
                _wd3 = max(1, int(round(1 + min(3.0, float(_ms3.get("acumulacao_max_celulas", 0)) / 2500.0))))
                _d2.line([T(x - ox, y - oy) for x, y in _pp3], fill=(190, 235, 255, 255), width=_wd3)
                _nx3, _ny3 = T(_pp3[0][0] - ox, _pp3[0][1] - oy)
                _d2.ellipse([_nx3 - 3, _ny3 - 3, _nx3 + 3, _ny3 + 3], fill=(255, 255, 255, 255))
        for _sa3, _sb3 in _kept_seg:
            _d2.line([T(_sa3[0] - ox, _sa3[1] - oy), T(_sb3[0] - ox, _sb3[1] - oy)], fill=(255, 170, 60, 255), width=2)
        for _path_c3, _br_c3 in _connectors:
            if not _br_c3:
                _d2.line([T(x - ox, y - oy) for x, y in _path_c3], fill=(255, 150, 195, 255), width=2)
        for _pts_e3, _w_e3 in edges_w:
            _d2.line([T(x, y) for x, y in _pts_e3], fill=(130, 255, 150, 255), width=2)
        for _path_b3 in _bridges_m2:
            _d2.line([T(x - ox, y - oy) for x, y in _path_b3], fill=(170, 90, 255, 255), width=4)
        for _pl3 in _pink_lines_g:
            if len(_pl3) >= 2:
                _d2.line([T(x - ox, y - oy) for x, y in _pl3], fill=(255, 150, 195, 255), width=3)
        for _path_y3 in _yellow_paths_g:
            _d2.line([T(x - ox, y - oy) for x, y in _path_y3], fill=(255, 235, 80, 255), width=4)
        for _tipo_v3, _pts_v3 in _final_walks_v:  # UPD-283: rede final por cima
            _d2.line([T(x - ox, y - oy) for x, y in _pts_v3], fill=(255, 255, 255, 255), width=2)
        _d2.rectangle([0, 0, S, 34], fill=(10, 12, 14))
        _d2.text((12, 9), f"CITYGEN MARCO2 — {len(blocks_m2)} quarteiroes, {len(lots_m2)} lotes | anel laranja | conector amarelo | avenida verde-claro | ponte roxa",
                 fill=(235, 225, 200))
        _img2.save(os.path.join(out_dir, f"preview_citygen2_{args.crop}.png"))
        with open(os.path.join(out_dir, "marco2_lots.json"), "w", encoding="utf-8") as _fp2:
            json.dump([{"uso": _u3, "tipo_lote": _tipos_lote_g[_i3],
                        "bairro": _lot_nomeacao_g7[_i3]["bairro"], "rua": _lot_nomeacao_g7[_i3]["rua"],
                        "numero": _lot_nomeacao_g7[_i3]["numero"], "altitude_m": round(_lot_attrs_g[_i3]["alt"], 1),
                        "poligono": [[round(float(x), 3), round(float(y), 3)] for x, y in _p3.exterior.coords[:-1]],
                        "predios": [[[round(float(x), 3), round(float(y), 3)] for x, y in _pd3.exterior.coords[:-1]] for _pd3 in _pd3s]}
                       for _i3, (_p3, _u3, _pd3s) in enumerate(lots_m2)], _fp2, ensure_ascii=False)
        # ESTAGIO 8 (UPD-162) — mapa-city.json: mapa completo da cidade gerada
        # (lotes com geometria/area/numero/rua/bairro/tipo + indices de vias).
        _ruas_idx8 = {}
        for _sg8 in _named_segs_g7:
            _e8 = _ruas_idx8.setdefault(_sg8[5], {"nome": _sg8[4], "trechos": [], "comprimento_m": 0.0})
            _e8["trechos"].append([[round(float(_sg8[0]), 1), round(float(_sg8[1]), 1)],
                                   [round(float(_sg8[2]), 1), round(float(_sg8[3]), 1)]])
            _e8["comprimento_m"] += math.hypot(_sg8[2] - _sg8[0], _sg8[3] - _sg8[1])
        # UPD-283: SEM cirurgia de ruas (ruas_limpeza aposentada como corretora).
        # A rede ja nasce final no estagio 7; aqui so VALIDA e reprova a geracao.
        _ruas_clean8 = list(_ruas_idx8.values())
        _lots_u8 = unary_union([_poly8 for _poly8, _u8, _pd8 in lots_m2]) if lots_m2 else Polygon()
        _miolo8 = 0.0
        _allsegs8 = []
        _lots_er8 = _lots_u8.buffer(-0.3)  # UPD-283b: uma vez so (era por segmento)
        for _v8 in _ruas_clean8:
            for _tr8 in _v8["trechos"]:
                _ls8 = LineString([tuple(_tr8[0]), tuple(_tr8[1])])
                _allsegs8.append(_ls8)
                _miolo8 += _ls8.intersection(_lots_er8).length
        _deg8 = collections.Counter()
        for _ls8 in _allsegs8:
            _cs8 = list(_ls8.coords)
            _deg8[(round(_cs8[0][0], 1), round(_cs8[0][1], 1))] += 1
            _deg8[(round(_cs8[-1][0], 1), round(_cs8[-1][1], 1))] += 1
        _rect8 = _box_m2(ox, oy, ox + W * CELL, oy + Hh * CELL)
        _dead8 = [_k8 for _k8, _dv8 in _deg8.items()
                  if _dv8 == 1 and _rect8.buffer(-6).contains(Point(_k8))]
        # UPD-298: portoes de EXPORTACAO (ordem do Mestre) — geometria que vai
        # p/ o arquivo (anel a 3 casas) valida/sem furo/sem sobreposicao, trava
        # da rodoviaria, altitude em metros do Hc e ponte x rua reconciliada.
        _exp8 = []; _invalid8 = 0; _furos8 = 0
        for _poly8, _u8, _pd8 in lots_m2:
            _ep8 = Polygon([[round(float(_x8), 3), round(float(_y8), 3)]
                            for _x8, _y8 in _poly8.exterior.coords[:-1]])
            if not _ep8.is_valid:
                _invalid8 += 1
                _ep8 = _ep8.buffer(0)
            _furos8 += len(_poly8.interiors)
            _exp8.append(_ep8)
        _overlap8 = 0
        _tree8 = _STRTreeM2(_exp8) if _exp8 else None
        if _tree8 is not None:
            for _i8o, _p8o in enumerate(_exp8):
                for _j8o in _tree8.query(_p8o):
                    if int(_j8o) > _i8o and _p8o.intersection(_exp8[int(_j8o)]).area > 1.0:
                        _overlap8 += 1
        _alt8 = [float(_a8["alt"]) for _a8 in _lot_attrs_g]
        _alt_ok8 = bool(_alt8) and min(_alt8) >= float(Hc.min()) - 0.01 and \
            max(_alt8) <= float(Hc.max()) + 0.01
        _rod_n8 = sum(1 for _t8 in _tipos_lote_g if _t8 == "rodoviaria")
        # UPD-298: sem trava de lugar — no mapa inteiro so se exige que o tipo
        # exista uma vez (cota do estagio 6), onde o merito apontar.
        _rod_ok8 = (_rod_n8 == 1) if args.crop == "full" else True
        _stats_lim8 = {"modo": "validacao-sem-cirurgia", "rua_no_miolo_m": round(_miolo8, 2),
                       "lotes_invalidos_export": _invalid8, "furos_na_fonte": _furos8,
                       "sobreposicoes_export": _overlap8, "rodoviaria_unica": bool(_rod_ok8),
                       "altitude_em_metros": bool(_alt_ok8),
                       "pontes_finais": len(_final_bridges_v),
                       "pontes_violacoes": len(_bridge_violations_v),
                       "pontas_internas": len(_dead8),
                       "pontas_justificadas": _dead_just_v,
                       "vazio_residual_m2": _resid_stats_v["area_restante_m2"]}
        print(f"[stage8] validacao: {_stats_lim8}", flush=True)
        if _invalid8 or _furos8 or _overlap8 or not _rod_ok8 or not _alt_ok8 \
                or _bridge_violations_v or _miolo8 > 50.0 \
                or _resid_stats_v["area_restante_m2"] > 1000.0 \
                or len(_dead8) > _dead_just_v:
            raise SystemExit(f"[VALIDACAO] geracao REPROVADA: invalidos={_invalid8} "
                             f"furos={_furos8} sobreposicoes={_overlap8} "
                             f"rodoviaria_ok={_rod_ok8} altitude_ok={_alt_ok8} "
                             f"pontes_violacoes={len(_bridge_violations_v)} "
                             f"miolo={_miolo8:.1f}m "
                             f"vazio={_resid_stats_v['area_restante_m2']}m2 "
                             f"pontas={len(_dead8)} justificadas={_dead_just_v} — "
                             f"corrigir o ALGORITMO, nunca remendar o desenho")
        stats["marco2"]["pontes"] = len(_final_bridges_v)
        stats["marco2"]["validacao8"] = _stats_lim8
        _bairros_idx8 = {}
        for _nm8 in _lot_nomeacao_g7:
            _bairros_idx8[_nm8["bairro"]] = _bairros_idx8.get(_nm8["bairro"], 0) + 1
        _mapa_city8 = {
            "meta": {"projeto": "UUH-TAPERA", "fonte": "tools/citygen.py estagios 1-8",
                     "crop": args.crop, "seed": int(seed), "contexto_cidade": args.contexto_cidade,
                     "decaimento": float(args.decay), "ciclos": int(args.cycles),
                     "agentes": int(args.agents * scale), "destinos_por_volta": int(args.targets),
                     "voltas": int(args.laps), "fontes_nomeacao": dict(_fontes_nome7)},
            "bairros": [{"nome": _n8, "lotes": _c8} for _n8, _c8 in sorted(_bairros_idx8.items())],
            "ruas": [{"nome": _v8["nome"], "trechos": _v8["trechos"],
                      "comprimento_m": round(_v8["comprimento_m"], 1)} for _v8 in _ruas_clean8],
            "pontes": _final_bridges_v,  # UPD-298: derivadas da rede final
            # UPD-284 (ideia do Mestre): corpos de agua DENTRO da malha — um
            # unico arquivo canonico carrega terreno/lotes/ruas/agua; consumidor
            # nao depende de hydro.json lateral (gitignored).
            "corpos_agua": {
                "lagos": [[[round(float(x), 1), round(float(y), 1)] for x, y in _lp8.exterior.coords]
                          for _lp8 in (lambda _ps: [p for p in _ps if p.geom_type == "Polygon"])(
                              _as_polys(unary_union([Polygon(_lk8["contorno_m"]).buffer(0)
                                                     for _lk8 in hydro.get("lagos", [])])
                                        if hydro.get("lagos") else Polygon()))],
                "cursos": [[[round(float(x), 1), round(float(y), 1)] for x, y in _cp8]
                           for _cp8 in ([_s8["pts"] for _s8 in hydro.get("corregos_derivados", [])
                                         if len(_s8.get("pts", [])) >= 2] +
                                        [[(float(_a8), float(_b8)) for _a8, _b8, _c8 in _g8.get("perfil_m", [])]
                                         for _g8 in hydro.get("guias", [])
                                         if len(_g8.get("perfil_m", [])) >= 2])],
            },
            "lotes": []}
        for _i8, (_poly8, _uso8, _pads8) in enumerate(lots_m2):
            _nom8 = _lot_nomeacao_g7[_i8]
            _mapa_city8["lotes"].append({
                "id": _i8 + 1, "numero": _nom8["numero"], "bairro": _nom8["bairro"], "rua": _nom8["rua"],
                "tipo_lote": _tipos_lote_g[_i8], "uso": _uso8,
                "area_m2": round(float(_poly8.area), 1),
                "centroide": [round(float(_poly8.centroid.x), 1), round(float(_poly8.centroid.y), 1)],
                "altitude_m": round(float(_lot_attrs_g[_i8]["alt"]), 1),
                "poligono": [[round(float(x), 3), round(float(y), 3)] for x, y in _poly8.exterior.coords[:-1]],
                "predios": [[[round(float(x), 3), round(float(y), 3)] for x, y in _pd8.exterior.coords[:-1]]
                            for _pd8 in (_pads8 or [])]})
        _mapa_path8 = os.path.join(out_dir, "mapa-city.json")
        with open(_mapa_path8, "w", encoding="utf-8") as _fp8:
            json.dump(_mapa_city8, _fp8, ensure_ascii=False)
        print(f"[CITYGEN][8-mapa] mapa-city.json: {len(_mapa_city8['lotes'])} lotes, "
              f"{len(_mapa_city8['bairros'])} bairros, {len(_mapa_city8['ruas'])} vias, "
              f"pontes {len(_final_bridges_v)}", flush=True)
        if getattr(args, "atualizar_canonico", False) and args.map and os.path.exists(args.map):
            with open(args.map, encoding="utf-8") as _fpc8:
                _canon8 = json.load(_fpc8)
            _canon8["malha_urbana_citygen"] = _mapa_city8
            with open(args.map, "w", encoding="utf-8") as _fpc8:
                json.dump(_canon8, _fpc8, ensure_ascii=False, indent=2)
            print("[CITYGEN][8-mapa] canonico atualizado (chave malha_urbana_citygen)", flush=True)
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
