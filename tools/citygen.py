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
import heapq
import glob
import json
import math
import os
import random
import sys
import time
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
          f"corregos_d8={len(hydro['corregos_derivados'])} | checkpoint_total={time.time() - _t_inicio_cp:.0f}s", flush=True)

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
    out_dir = args.out or os.path.join(ROOT_DIR(), "data", "citygen_spike")
    os.makedirs(out_dir, exist_ok=True)
    # UPD-137 (ordem do Mestre): a cada NOVA simulacao, zerar o feromonio ANTES
    # do ciclo 1 e apagar checkpoints/filter de corridas anteriores — o campo
    # so persiste entre ciclos DENTRO desta simulacao.
    pher = [[0.0] * W for _ in range(Hh)]
    _reuse_pher_path = os.path.join(out_dir, f"pheromone_cycle{args.cycles - 1}.npy")
    _reuse_pher_ok = bool(getattr(args, "reuse_pheromone", False)) and os.path.exists(_reuse_pher_path)
    if _reuse_pher_ok:
        pher = np.load(_reuse_pher_path).tolist()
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
        if cycle > 0:
            pher = (np.asarray(pher) * 0.55).tolist()
        cycle_steps = 0
        _cycle_t0_cp = time.time()
        _cycle_timeout_cp = False
        for _ag in range(int(args.agents * scale)):
            if time.time() - _cycle_t0_cp > 300:
                print(f"[CITYGEN][checkpoint][AVISO] ciclo {cycle} excedeu 300 s no agente {_ag} "
                      f"(passos={cycle_steps}) — encerrando o ciclo e salvando o parcial (possivel looping)", flush=True)
                _cycle_timeout_cp = True
                break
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
              f"feromonio_max={max(max(r) for r in pher):.1f} checkpoint=pheromone_cycle{cycle}.npy "
              f"| ciclo={time.time() - _cycle_t0_cp:.0f}s total={time.time() - _t_inicio_cp:.0f}s timeout={_cycle_timeout_cp}", flush=True)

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
            if len(_xs_t) * 100.0 < 8000:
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
                if _part_t.area >= 2500:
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
                            _pink_ends_g.append((_ep_pt_g, (_ep_dx_g / _ep_len_g, _ep_dy_g / _ep_len_g)))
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
                            _pink_ends_g.append((_ep_pt_g, (_ep_dx_g / _ep_len_g, _ep_dy_g / _ep_len_g)))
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
                                    if _part_g.area < 250:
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
        for _bl in blocks_m2:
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
            if _ep_cand_g.area >= 4500:
                _tipo_cand_g = rng2.choice(["especial_prefeitura", "especial_teatro", "especial_galpao_abandonado",
                                            "especial_ferro_velho", "especial_parque_diversoes"])
            else:
                _tipo_cand_g = rng2.choice(["especial_predios", "especial_galpao_industrial", "especial_comercial"])
            lots_m2.append((_ep_cand_g, _tipo_cand_g, _pads_for_lot(_ep_cand_g)))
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
        for _terr in terr_polys:
            _cand_p = _terr.difference(_built_union_g.buffer(4)).difference(_pink_buf_g).difference(corridor_union).difference(_parks_union_g)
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
                    parks_m2.append(_part_p)
                    continue
                if _part_p.area >= 6000 and _near_water_p and not _near_av_p:
                    _tipo_p = "especial_parque_urbano"
                elif _part_p.area >= 6000 and _near_av_p:
                    _tipo_p = rng2.choice(["especial_rodoviaria", "especial_galpao_industrial",
                                           "especial_comercial", "especial_cemiterio"])
                elif _part_p.area >= 4500:
                    _tipo_p = rng2.choice(["especial_prefeitura", "especial_teatro", "especial_parque_diversoes",
                                           "especial_galpao_abandonado", "especial_ferro_velho"])
                elif _part_p.area >= 1800:
                    _tipo_p = rng2.choice(["especial_predios", "especial_galpao_industrial", "especial_comercial"])
                else:
                    _tipo_p = "especial_predio"
                _pads_p = [] if _tipo_p in ("especial_parque_urbano", "especial_cemiterio") else _pads_for_lot(_part_p)
                lots_m2.append((_part_p, _tipo_p, _pads_p))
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
        _connectors = []; _bridges_m2 = []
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
            if _wl_stub_g > 0:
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
        # UPD-146 (ordem do Mestre): PONTES onde faz sentido — ponta de rua rosa
        # de um lado, ponta alinhada do outro, travessia sobre agua <=80 m e
        # quarteiroes dos dois lados. Sem destino urbano dos dois lados, sem ponte.
        _seen_br_g = set()
        for _i1_br_g, (_p1_br_g, _d1_br_g) in enumerate(_pink_ends_g):
            if _i1_br_g in _seen_br_g:
                continue
            _ray_br_g = LineString([(_p1_br_g.x, _p1_br_g.y),
                                    (_p1_br_g.x + _d1_br_g[0] * 80, _p1_br_g.y + _d1_br_g[1] * 80)])
            if water_union.is_empty or _ray_br_g.intersection(water_union).length < 1:
                continue
            _best_br_g = None
            for _i2_br_g, (_p2_br_g, _d2_br_g) in enumerate(_pink_ends_g):
                if _i2_br_g <= _i1_br_g or _i2_br_g in _seen_br_g:
                    continue
                _vx_br_g = _p2_br_g.x - _p1_br_g.x; _vy_br_g = _p2_br_g.y - _p1_br_g.y
                _dist_br_g = math.hypot(_vx_br_g, _vy_br_g)
                if _dist_br_g < 8 or _dist_br_g > 130:
                    continue
                if (_d1_br_g[0] * _vx_br_g + _d1_br_g[1] * _vy_br_g) / _dist_br_g < 0.35:
                    continue
                if (_d2_br_g[0] * -_vx_br_g + _d2_br_g[1] * -_vy_br_g) / _dist_br_g < -0.2:
                    continue
                _seg_br_g = LineString([(_p1_br_g.x, _p1_br_g.y), (_p2_br_g.x, _p2_br_g.y)])
                _wl_br_g = _seg_br_g.intersection(water_union).length if not water_union.is_empty else 0.0
                if _wl_br_g < 3 or _wl_br_g > 80:
                    continue
                if not blocks_union.is_empty and (_p1_br_g.distance(blocks_union) > 100 or _p2_br_g.distance(blocks_union) > 100):
                    continue
                if _best_br_g is None or _dist_br_g < _best_br_g[0]:
                    _best_br_g = (_dist_br_g, _i2_br_g, _p2_br_g)
            if _best_br_g is not None:
                _bridges_m2.append([(_p1_br_g.x, _p1_br_g.y), (_best_br_g[2].x, _best_br_g[2].y)])
                _seen_br_g.add(_i1_br_g); _seen_br_g.add(_best_br_g[1])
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
        stats["marco2"] = {"territorios": len(terr_polys), "quarteiroes": len(blocks_m2),
                           "cobertura_territorios_pct": round(100.0 * _area_blk2 / _area_terr2, 1) if _area_terr2 > 0 else 0.0,
                           "celulas_grade": _n_cells_g,
                           "celulas_retangulares_pct": round(100.0 * _n_rect_g / max(1, _n_cells_g), 1),
                           "verdes_obrigatorios_celulas": _n_green_cells_g,
                           "lotes": len(lots_m2), "condominios": sum(1 for _u2 in lots_m2 if _u2[1] == "condominio"),
                           "lotes_especiais": sum(1 for _u2 in lots_m2 if _u2[1].startswith("especial")),
                           "parques": len(parks_m2), "contorno_km": round(_km_contour, 1),
                           "conectores": len(_connectors), "conectores_km": round(_km_conn, 1),
                           "pontes": len(_bridges_m2), "completacoes_amarelas": len(_yellow_paths_g),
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
        for _poly_l2, _uso_l2, _pads_l2 in lots_m2:
            if _uso_l2.startswith("especial"):
                _d2.polygon([T(x - ox, y - oy) for x, y in _poly_l2.exterior.coords], fill=(80, 200, 185, 140))
                for _pad2 in _pads_l2:
                    _d2.polygon([T(x - ox, y - oy) for x, y in _pad2.exterior.coords], fill=(255, 120, 60, 220))
            elif _uso_l2 == "condominio":
                _d2.polygon([T(x - ox, y - oy) for x, y in _poly_l2.exterior.coords], fill=(205, 130, 235, 130))
                for _pad2 in _pads_l2:
                    _d2.polygon([T(x - ox, y - oy) for x, y in _pad2.exterior.coords], fill=(255, 120, 60, 220))
            else:
                _d2.polygon([T(x - ox, y - oy) for x, y in _poly_l2.exterior.coords], outline=(170, 170, 170, 90), width=1)
        # UPD-141: agua desenhada por ultimo (rios, lagos e corregos D8 visiveis sobre parques)
        for _gp2 in _as_polys(water_union):
            _d2.polygon([T(x - ox, y - oy) for x, y in _gp2.exterior.coords], fill=(70, 130, 200, 110))
        for _ms3 in hydro["corregos_derivados"]:
            _pp3 = _ms3.get("pts", [])
            if len(_pp3) >= 2:
                _d2.line([T(x - ox, y - oy) for x, y in _pp3], fill=(110, 190, 255, 230), width=2)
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
        _d2.rectangle([0, 0, S, 34], fill=(10, 12, 14))
        _d2.text((12, 9), f"CITYGEN MARCO2 — {len(blocks_m2)} quarteiroes, {len(lots_m2)} lotes | anel laranja | conector amarelo | avenida verde-claro | ponte roxa",
                 fill=(235, 225, 200))
        _img2.save(os.path.join(out_dir, f"preview_citygen2_{args.crop}.png"))
        with open(os.path.join(out_dir, "marco2_lots.json"), "w", encoding="utf-8") as _fp2:
            json.dump([{"uso": _u3, "poligono": [[round(float(x), 1), round(float(y), 1)] for x, y in _p3.exterior.coords[:-1]],
                        "predios": [[[round(float(x), 1), round(float(y), 1)] for x, y in _pd3.exterior.coords[:-1]] for _pd3 in _pd3s]}
                       for _p3, _u3, _pd3s in lots_m2], _fp2, ensure_ascii=False)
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
