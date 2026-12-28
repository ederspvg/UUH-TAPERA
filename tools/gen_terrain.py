#!/usr/bin/env python3
"""Gerador de relevo procedural por quadrantes + bioma + erosao (separado do CityGen).

Uso:
  python tools/gen_terrain.py --preset tapera --bioma mata-atlantica --erosao-ciclos 6 \
      --quadrantes 10 --semente 1 --saida data/terrain_tapera

Saidas: <saida>_altura.npy (float32, metros), <saida>_altura16.png,
<saida>_umidade.npy/.png (0..1), <saida>_meta.json. Entrada pronta p/ o CityGen
via --height-npy. Perfis por quadrante: plano, ondulado, colinas, planalto,
montanhoso, vale, serra; o preset tapera distribui esses perfis no mapa
(oeste urbano variado, escarpa no centro-leste, planalto/montanha no leste,
faixa do ramal com o vale/platô da foto de Paranapiacaba).
"""
import argparse
import json
import math
import os
import random
import time

import numpy as np
from PIL import Image
from scipy import ndimage

PERFIS = {
    "plano": (30.0, 2.0),
    "ondulado": (45.0, 5.0),
    "colinas": (55.0, 9.0),
    "planalto": (150.0, 8.0),
    "montanhoso": (175.0, 30.0),
    "vale": (25.0, 4.0),
    "serra": (115.0, 22.0),
}


# UPD-335: fbm_2d/box_blur restaurados da versao pre-UPD-153 (97128ff4) — a
# reescrita do relevo direcionado os removeu e quebrou a cadeia de imports
# gen_roadmesh_v4 -> gen_tapera_world -> ferramentas do enxame. Restauracao
# fiel: fbm semeado (default_rng) e deterministico por construcao.
def fbm_2d(size: int, octaves: int = 6, base_res: int = 4, seed: int = 1986) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    for i in range(octaves):
        res = min(size, base_res * (2 ** i))
        grid = rng.random((res, res), dtype=np.float32)
        up = np.asarray(
            Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize((size, size),
                                                                               Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        acc += up * amp
        total += amp
        amp *= 0.5
    acc /= max(total, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def box_blur(h: np.ndarray, radius: int) -> np.ndarray:
    """Blur de caixa por soma cumulativa (bordas replicadas)."""
    pad = np.pad(h, radius, mode="edge")
    c = np.pad(pad, ((1, 0), (1, 0)), mode="constant").cumsum(axis=0).cumsum(axis=1)
    k = 2 * radius + 1
    out = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / float(k * k)
    return out[: h.shape[0], : h.shape[1]]


def _preset_tapera(G, rng):
    types = [["ondulado"] * G for _ in range(G)]
    bases = np.full((G, G), 45.0)
    smooth_rand = ndimage.gaussian_filter(np.random.RandomState(rng.randrange(1 << 30)).rand(G, G), 1.5)
    for j in range(G):
        for i in range(G):
            fx = (i + 0.5) / G
            fy = (j + 0.5) / G
            if fx >= 0.80:
                t = "montanhoso"
                b = 165.0 + 45.0 * fx
            elif fx >= 0.64:
                t = "montanhoso" if (i + j) % 3 == 0 else "serra"
                b = 105.0 + 70.0 * (fx - 0.64) / 0.16
            elif 0.44 <= fy <= 0.56:
                t = "planalto" if fx < 0.38 else "colinas"
                b = 78.0 if fx < 0.38 else 58.0
            else:
                v = float(smooth_rand[j, i])
                if v < 0.45:
                    t, b = "plano", 34.0
                elif v < 0.82:
                    t, b = "ondulado", 46.0
                elif v < 0.92:
                    t, b = "colinas", 58.0
                else:
                    t, b = "vale", 27.0
            types[j][i] = t
            bases[j, i] = b
    # UPD-155 (ordem do Mestre): lagos/vales por ENDERECO de quadrante — o gerador
    # cria a depressao aleatoriamente DENTRO desses quadrantes (nada de pintura).
    _lagos_t = [(0.15, 0.21, 2, 14.0), (0.66, 0.34, 2, 42.0), (0.76, 0.74, 2, 58.0)]
    for (_lfx_t, _lfy_t, _lr_t, _lb_t) in _lagos_t:
        for _j in range(G):
            for _i in range(G):
                if math.hypot((_i + 0.5) / G - _lfx_t, (_j + 0.5) / G - _lfy_t) <= _lr_t / G:
                    types[_j][_i] = "vale"
                    bases[_j, _i] = _lb_t + rng.uniform(-4, 8)
    _caminhos_t = [
        ([(0.85, 0.12), (0.55, 0.16), (0.30, 0.20), (0.15, 0.21), (0.0, 0.26)], 150.0, 18.0),
        ([(0.92, 0.30), (0.78, 0.33), (0.66, 0.34), (0.45, 0.42), (0.20, 0.48), (0.0, 0.52)], 165.0, 25.0),
        ([(0.95, 0.70), (0.84, 0.73), (0.76, 0.74), (0.62, 0.84), (0.48, 0.90)], 170.0, 40.0),
    ]
    for (_path_t, _h0_t, _h1_t) in _caminhos_t:
        _segs_t = []
        _tot_t = 0.0
        for _si_t in range(len(_path_t) - 1):
            _l_t = math.hypot(_path_t[_si_t + 1][0] - _path_t[_si_t][0], _path_t[_si_t + 1][1] - _path_t[_si_t][1])
            _segs_t.append((_path_t[_si_t], _path_t[_si_t + 1], _tot_t, _l_t))
            _tot_t += _l_t
        for _j in range(G):
            for _i in range(G):
                _px_t, _py_t = (_i + 0.5) / G, (_j + 0.5) / G
                if any(math.hypot(_px_t - _lfx_t, _py_t - _lfy_t) <= _lr_t / G for (_lfx_t, _lfy_t, _lr_t, _lb_t) in _lagos_t):
                    continue
                _best_t = None
                for (_pa_t, _pb_t, _s0_t, _l_t) in _segs_t:
                    _vx_t, _vy_t = _pb_t[0] - _pa_t[0], _pb_t[1] - _pa_t[1]
                    _tt_t = max(0.0, min(1.0, ((_px_t - _pa_t[0]) * _vx_t + (_py_t - _pa_t[1]) * _vy_t) / ((_vx_t ** 2 + _vy_t ** 2) or 1.0)))
                    _qx_t, _qy_t = _pa_t[0] + _vx_t * _tt_t, _pa_t[1] + _vy_t * _tt_t
                    _dd_t = math.hypot(_px_t - _qx_t, _py_t - _qy_t)
                    _ss_t = (_s0_t + _tt_t * _l_t) / (_tot_t or 1.0)
                    if _best_t is None or _dd_t < _best_t[0]:
                        _best_t = (_dd_t, _ss_t)
                if _best_t is not None and _best_t[0] < 0.75 / G:
                    types[_j][_i] = "vale"
                    bases[_j, _i] = _h0_t + (_h1_t - _h0_t) * _best_t[1] + rng.uniform(-6, 6)
    return types, bases


def _zoom_to(arr, shape):
    zy = shape[0] / arr.shape[0]
    zx = shape[1] / arr.shape[1]
    out = ndimage.zoom(arr.astype(np.float64), (zy, zx), order=3)
    res = np.zeros(shape)
    h = min(shape[0], out.shape[0])
    w = min(shape[1], out.shape[1])
    res[:h, :w] = out[:h, :w]
    if h < shape[0]:
        res[h:, :] = res[h - 1:h, :]
    if w < shape[1]:
        res[:, w:] = res[:, w - 1:w]
    return res


def _flow_acc(H):
    nh, nw = H.shape
    order = np.argsort(H.ravel())[::-1]
    acc = np.ones(H.size)
    down = np.full(H.size, -1, dtype=np.int32)
    nbrs = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    for flat in order:
        y = int(flat // nw); x = int(flat % nw)
        cur = H[y, x]
        best = -1; besth = cur - 1e-6
        for dy, dx in nbrs:
            ny, nx = y + dy, x + dx
            if 0 <= nx < nw and 0 <= ny < nh and H[ny, nx] < besth:
                besth = H[ny, nx]; best = ny * nw + nx
        down[flat] = best
        if best >= 0:
            acc[best] += acc[flat]
    return acc.reshape(H.shape)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="tapera", choices=["tapera", "plano", "ondulado", "montanhoso", "vales"])
    ap.add_argument("--bioma", default="mata-atlantica")
    ap.add_argument("--biomas-arquivo", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "biomas.json"))
    ap.add_argument("--quadrantes", type=int, default=10, help="grade de controle NxN de perfis (10x10 padrao; 100x100 = pintura fina)")
    ap.add_argument("--perfil-json", default="", help="matriz NxN de nomes de perfil (NxN do --quadrantes) sobrescrevendo o preset")
    ap.add_argument("--erosao-ciclos", type=int, default=6)
    ap.add_argument("--semente", type=int, default=1)
    ap.add_argument("--tamanho", type=float, default=5000.0)
    ap.add_argument("--celula", type=float, default=10.0)
    ap.add_argument("--saida", default=os.path.join("data", "terrain_tapera"))
    args = ap.parse_args()

    t0 = time.time()
    print(f"[TERRAIN][checkpoint] inicio preset={args.preset} bioma={args.bioma} quadrantes={args.quadrantes}x{args.quadrantes} erosao={args.erosao_ciclos}", flush=True)
    with open(args.biomas_arquivo, encoding="utf-8") as fp:
        biomas = json.load(fp)
    _bio_key = args.bioma.replace("-", "_")
    if _bio_key not in biomas:
        raise SystemExit(f"[TERRAIN] bioma '{args.bioma}' nao existe em {args.biomas_arquivo}: {sorted(biomas)}")
    args.bioma = _bio_key
    bio = biomas[_bio_key]

    n = int(round(args.tamanho / args.celula))
    G = max(2, args.quadrantes)
    rng = random.Random(args.semente * 7919 + 13)
    if args.perfil_json:
        with open(args.perfil_json, encoding="utf-8") as fp:
            perfil_data = json.load(fp)
        types = [[str(c) for c in row] for row in perfil_data]
        if len(types) != G or any(len(r) != G for r in types):
            raise SystemExit("[TERRAIN] perfil-json deve ser matriz quadrantes x quadrantes")
    elif args.preset == "tapera":
        types, bases = _preset_tapera(G, rng)
    else:
        tname = {"plano": "plano", "ondulado": "ondulado", "montanhoso": "montanhoso", "vales": "vale"}[args.preset]
        types = [[tname] * G for _ in range(G)]
        bases = np.full((G, G), PERFIS[tname][0])
    if args.perfil_json:
        bases = np.array([[PERFIS.get(str(c), PERFIS["ondulado"])[0] for c in row] for row in types], dtype=float)
    amps = np.array([[PERFIS.get(str(c), PERFIS["ondulado"])[1] for c in row] for row in types], dtype=float)

    base_up = _zoom_to(ndimage.gaussian_filter(bases, 0.8, mode="nearest"), (n, n))
    amp_up = _zoom_to(ndimage.gaussian_filter(amps, 0.8, mode="nearest"), (n, n))
    rs = np.random.RandomState(args.semente % (2 ** 31))
    noise = np.zeros((n, n))
    for sigma, wgt in ((6, 0.50), (14, 0.35), (35, 0.25), (80, 0.18)):
        nz = ndimage.gaussian_filter(rs.rand(n, n), sigma)
        nz = (nz - nz.mean()) / (nz.std() or 1.0)
        noise += wgt * nz
    noise /= (noise.std() or 1.0)
    H = base_up + amp_up * noise
    print(f"[TERRAIN][checkpoint] base+ruido por quadrante ok ({time.time() - t0:.0f}s) faixa={H.min():.0f}..{H.max():.0f} m", flush=True)

    # faixa do ramal: corredor nivelado seguindo um perfil suavizado (platô/vales)
    Hs = ndimage.gaussian_filter(H, 12)
    path_mask = np.zeros((n, n), dtype=bool)
    path_elev_raster = np.zeros((n, n))
    xs_path = np.linspace(0, n - 1, int(n // 2) + 1).astype(int)
    ph1, ph2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)
    for xp in xs_path:
        yp = int((n - 1) / 2 + (n * 0.045) * math.sin(xp / (n / 9) + ph1) + (n * 0.018) * math.sin(xp / (n / 23) + ph2))
        yp = max(0, min(n - 1, yp))
        path_mask[yp, xp] = True
        path_elev_raster[yp, xp] = Hs[yp, xp]
    # suaviza a elevacao ao longo do caminho (media movel simples sobre os pixels do trajeto por coluna)
    col_elev = np.zeros(n)
    last = Hs[path_mask.any(axis=0)][0] if path_mask.any() else 0.0
    cols = np.where(path_mask.any(axis=0))[0]
    raw_elev = np.array([path_elev_raster[path_mask[:, c], c][0] for c in cols])
    kern = np.ones(31) / 31.0
    smooth_elev = np.convolve(np.pad(raw_elev, 15, mode="edge"), kern, mode="valid")
    for k, c in enumerate(cols):
        col_elev[c] = smooth_elev[min(k, len(smooth_elev) - 1)]
    dist_path, inds = ndimage.distance_transform_edt(~path_mask, return_indices=True)
    target = col_elev[inds[1]]
    wgt_path = 0.85 * np.exp(-((dist_path * args.celula / 45.0) ** 2))
    H = H * (1 - wgt_path) + target * wgt_path
    print(f"[TERRAIN][checkpoint] faixa do ramal nivelada ok ({time.time() - t0:.0f}s)", flush=True)

    # zona urbana (oeste) mais suave: mistura com versao bem suavizada
    _fxg = np.linspace(0.0, 1.0, n)[None, :]
    _wurb = np.clip((0.68 - _fxg) / 0.08, 0.0, 1.0)
    H = H * (1 - 0.35 * _wurb) + ndimage.gaussian_filter(H, 6) * (0.35 * _wurb)
    H = ndimage.gaussian_filter(H, 1.2)
    if H.min() < 12.0:
        H += 12.0 - float(H.min())
    _cap_g = 190.0
    H = np.where(H > _cap_g, _cap_g + (H - _cap_g) * 0.25, H)

    k_ero = 0.35 * (1.0 - float(bio.get("resistencia_erosao", 0.5))) * (0.5 + float(bio.get("escoamento", 0.5)))
    for cyc in range(max(0, args.erosao_ciclos)):
        tc = time.time()
        acc = _flow_acc(H)
        inc = k_ero * np.sqrt(np.maximum(acc - 20.0, 0.0) / 500.0)
        inc = np.minimum(inc, 0.8)
        H = H - inc
        H = 0.9 * H + 0.1 * ndimage.gaussian_filter(H, 0.8)
        print(f"[TERRAIN][checkpoint] erosao ciclo {cyc}: {time.time() - tc:.0f}s faixa={H.min():.0f}..{H.max():.0f} m", flush=True)

    acc_f = _flow_acc(H)
    water = acc_f > 300
    dist_water = ndimage.distance_transform_edt(~water) * args.celula
    gy, gx = np.gradient(H, args.celula)
    decl = np.hypot(gx, gy)
    alt_n = (H - H.min()) / max(1e-9, H.max() - H.min())
    base_um = float(bio.get("precipitacao_mm", 1200)) / (float(bio.get("precipitacao_mm", 1200)) + float(bio.get("evapotranspiracao_mm", 1000)))
    umidade = (base_um * 0.55 + alt_n * 0.20 + np.maximum(0.0, 1.0 - dist_water / 1500.0) * 0.35
               - np.minimum(decl / 0.45, 1.0) * 0.15)
    umidade = np.clip(umidade, 0.0, 1.0).astype(np.float32)

    os.makedirs(os.path.dirname(os.path.abspath(args.saida)), exist_ok=True)
    np.save(args.saida + "_altura.npy", H.astype(np.float32))
    np.save(args.saida + "_umidade.npy", umidade)
    lo, hi = float(H.min()), float(H.max())
    Image.fromarray(((H - lo) / max(1e-9, hi - lo) * 65535).astype(np.uint16)).save(args.saida + "_altura16.png")
    Image.fromarray((umidade * 255).astype(np.uint8)).save(args.saida + "_umidade.png")
    meta = {"preset": args.preset, "bioma": args.bioma, "bioma_params": bio, "quadrantes": G,
            "semente": args.semente, "erosao_ciclos": args.erosao_ciclos,
            "tamanho_m": args.tamanho, "celula_m": args.celula, "grade": [int(n), int(n)],
            "min_m": round(lo, 1), "max_m": round(hi, 1),
            "tempo_total_s": round(time.time() - t0, 1)}
    with open(args.saida + "_meta.json", "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)
    print(f"[TERRAIN][checkpoint] fim em {time.time() - t0:.0f}s altura={lo:.0f}..{hi:.0f} m umidade_media={float(umidade.mean()):.2f} saida={args.saida}", flush=True)


if __name__ == "__main__":
    main()
