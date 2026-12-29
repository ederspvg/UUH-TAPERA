#!/usr/bin/env python3
"""tools/gen_terrain_grid.py — relevo a partir da grade NxN de códigos do Mestre (UPD-330/331).

Substitui o preset por quadrantes do gen_terrain.py: cada célula de 250 m do
CSV do Mestre declara um perfil (M montanhoso, O ondulado, A abismos com
depressões, P planalto, L lago/bacia funda). Perfis interpolados entre
centros de célula (sem penhasco nas divisas), recalibrados ao datum do
FLUXO_RERUN2 (abismo -200..0, planalto 0..80, ondulado 80..140, montanhas
+130..230, anel de borda +230..410 via --anel-borda-m). Nascentes só em
terreno montanhoso (altitude >= --montanha-min-m); o fluxo D8 (8 vizinhos
— a água corre na diagonal)
escava rios das nascentes pelos A até as bacias L; lagos = depressões
preenchidas (priority-flood) que tocam células L, com nível por bacia.

Saidas (mesmo formato do gen_terrain.py): <saida>_altura.npy/.png,
<saida>_umidade.npy/.png, <saida>_agua.npy (máscara de água derivada),
<saida>_meta.json. Previews em evidencias/relevo_grid/ via --preview.
"""
import argparse
import csv
import heapq
import json
import math
import os
import random
import time

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# código -> (base_m, amplitude_m) — datum FLUXO_RERUN2: Y=0 no planalto;
# abismo -200..0 (A/L), planalto 0..80 (P), ondulado 80..140 (O),
# montanhas internas +130..230 (M); anel de borda (M) sobe a +230..410.
PERFIS = {
    "M": (180.0, 18.0),
    "O": (105.0, 10.0),
    "A": (-80.0, 22.0),
    "P": (40.0, 8.0),
    "L": (-70.0, 5.0),
}


def esquema_hidro(forca):
    """CityGenMapPlan: forca hidro 0..100 -> esquema interno deterministico.

    0 = deserto arido (sem nascentes/chuva/escavacao/lagos/rios);
    100 = diluvio (nascentes em todo montanhoso, chuva alta, limiares baixos).
    Valores intermediarios interpolam linearmente os sub-parametros.
    """
    f = max(0.0, min(100.0, float(forca))) / 100.0
    return {
        "ativo": f > 0.0,
        "chuva_unidades": 1.5 * f,
        "nascente_min_m": float("inf") if f == 0 else 260.0 - 130.0 * f,
        "carve_factor": 1.0 * f,
        "carve_cap": 6.0 * f,
        "lake_depth_min": float("inf") if f == 0 else 3.0 - 2.5 * f,
        "stream_core": float("inf") if f == 0 else 300.0 - 260.0 * f,
        "stream_dilate1": float("inf") if f == 0 else 900.0 - 750.0 * f,
        "stream_dilate2": float("inf") if f == 0 else 3000.0 - 2500.0 * f,
    }


def ler_grade(path):
    with open(path, encoding="latin-1", newline="") as fp:
        rows = list(csv.reader(fp, delimiter=";"))
    raw = []
    for r in rows[1:]:
        if not r or not r[0].strip().isdigit():
            continue
        cells = [c.strip() for c in r[1:]]
        while cells and cells[-1] == "":
            cells.pop()
        if cells:
            raw.append(cells)
    if not raw:
        raise SystemExit("[GRID] nenhuma linha na grade")
    # largura = moda das larguras (linhas com anotação não esticam a grade)
    from collections import Counter as _Counter
    W = _Counter(len(c) for c in raw).most_common(1)[0][0]
    grid = []
    for cells in raw:
        out = []
        for k in range(W):
            c = cells[k] if k < len(cells) else ""
            if c not in ("M", "O", "A", "P", "L"):
                c = out[-1] if out else "O"
            out.append(c)
        grid.append(out)
    return grid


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


def _flow_acc(H, source_mask=None):
    """D8 (8 vizinhos) com semente só nas nascentes quando source_mask given."""
    nh, nw = H.shape
    order = np.argsort(H.ravel())[::-1]
    if source_mask is None:
        acc = np.ones(H.size)
    else:
        acc = source_mask.ravel().astype(float)
    down = np.full(H.size, -1, dtype=np.int32)
    nbrs = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    for flat in order:
        y = int(flat // nw)
        x = int(flat % nw)
        cur = H[y, x]
        best = -1
        besth = cur - 1e-6
        for dy, dx in nbrs:
            ny, nx = y + dy, x + dx
            if 0 <= nx < nw and 0 <= ny < nh and H[ny, nx] < besth:
                besth = H[ny, nx]
                best = ny * nw + nx
        down[flat] = best
        if best >= 0:
            acc[best] += acc[flat]
    return acc.reshape(H.shape)


def _priority_flood(H):
    """Preenche depressões (Wang & Liu com epsilon): retorna DEM preenchido."""
    nh, nw = H.shape
    filled = H.copy()
    closed = np.zeros(H.shape, dtype=bool)
    heap = []
    eps = 1e-4
    for x in range(nw):
        for y in (0, nh - 1):
            heapq.heappush(heap, (H[y, x], y, x))
            closed[y, x] = True
    for y in range(nh):
        for x in (0, nw - 1):
            if not closed[y, x]:
                heapq.heappush(heap, (H[y, x], y, x))
                closed[y, x] = True
    nbrs = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    while heap:
        h, y, x = heapq.heappop(heap)
        for dy, dx in nbrs:
            ny, nx = y + dy, x + dx
            if 0 <= nx < nw and 0 <= ny < nh and not closed[ny, nx]:
                closed[ny, nx] = True
                nhgt = max(H[ny, nx], h + eps)
                filled[ny, nx] = nhgt
                heapq.heappush(heap, (nhgt, ny, nx))
    return filled


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(ROOT, "data", "mapa-v2-relevo-legenda.csv"))
    ap.add_argument("--saida", default=os.path.join(ROOT, "data", "terrain_tapera"))
    ap.add_argument("--tamanho", type=float, default=5000.0)
    ap.add_argument("--celula", type=float, default=10.0)
    ap.add_argument("--semente", type=int, default=7)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="liga/desliga esta etapa do fluxo (FLUXO_RERUN2); --no-ativo pula sem escrever nada")
    ap.add_argument("--anel-borda-m", type=float, default=500.0,
                    help="largura do anel de borda elevado (+230..410 m nas celulas M); 0 desliga o anel")
    ap.add_argument("--montanha-min-m", type=float, default=130.0,
                    help="altitude minima p/ nascentes (so terreno montanhoso recebe chuva)")
    ap.add_argument("--hidro-forca", type=float, default=15.0,
                    help="CityGenMapPlan 0..100: 0=deserto arido, 100=diluvio; cada valor usa um esquema interno pre-configurado (chuva/nascentes/escavacao/lagos/rios)")
    ap.add_argument("--preview", action="store_true", help="grava PNGs de auditoria em --preview-dir")
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "relevo_grid"))
    args = ap.parse_args()
    if not args.ativo:
        print("[GRID] etapa DESATIVADA (--no-ativo): nada gerado", flush=True)
        return
    t0 = time.time()
    grid = ler_grade(args.csv)
    GY = len(grid)
    GX = len(grid[0])
    n = int(round(args.tamanho / args.celula))
    rng = random.Random(args.semente * 7919 + 13)
    print(f"[GRID] grade {GY}x{GX} celula DEM {args.celula}m ({n}x{n})", flush=True)

    bases = np.array([[PERFIS[c][0] for c in row] for row in grid], dtype=float)
    amps = np.array([[PERFIS[c][1] for c in row] for row in grid], dtype=float)
    base_up = _zoom_to(ndimage.gaussian_filter(bases, 0.8, mode="nearest"), (n, n))
    amp_up = _zoom_to(ndimage.gaussian_filter(amps, 0.8, mode="nearest"), (n, n))
    code_up = ndimage.zoom(np.array([[PERFIS[c][0] for c in row] for row in grid]), (n / GY, n / GX), order=0)[:n, :n]
    mask_code = {}
    for code in PERFIS:
        sel = np.array([[c == code for c in row] for row in grid], dtype=float)
        mask_code[code] = _zoom_to(sel, (n, n)) > 0.5

    rs = np.random.RandomState(args.semente % (2 ** 31))
    noise = np.zeros((n, n))
    for sigma, wgt in ((6, 0.50), (14, 0.35), (35, 0.25), (80, 0.18)):
        nz = ndimage.gaussian_filter(rs.rand(n, n), sigma)
        nz = (nz - nz.mean()) / (nz.std() or 1.0)
        noise += wgt * nz
    noise /= (noise.std() or 1.0)
    H = base_up + amp_up * noise

    # A: depressões extras (vales profundos) — ruído negativo de média frequência
    dip = ndimage.gaussian_filter(rs.rand(n, n), 9)
    dip = (dip - dip.mean()) / (dip.std() or 1.0)
    dip_field = np.clip(-dip, 0.0, None) * 13.0 * mask_code["A"]
    H = H - dip_field

    # anel de borda (FLUXO_RERUN2): M perto da extremidade sobe a +230..410 m,
    # com mistura suave pela distancia a borda (sem paredao na divisa)
    if args.anel_borda_m > 0:
        _yyb, _xxb = np.mgrid[0:n, 0:n]
        _d_edge = np.minimum(np.minimum(_xxb, _yyb),
                             np.minimum(n - 1 - _xxb, n - 1 - _yyb)) * args.celula
        _w_ring = np.clip((args.anel_borda_m - _d_edge) / args.anel_borda_m, 0.0, 1.0) * mask_code["M"]
        _ring_field = 320.0 + 80.0 * np.tanh(noise)
        H = H * (1.0 - _w_ring) + _ring_field * _w_ring
        print(f"[GRID] anel de borda {args.anel_borda_m:.0f} m aplicado nas celulas M", flush=True)

    # L: bacias fundas e planas — achata cada cluster na cota do seu ponto mais baixo vizinho - 4 m
    from collections import deque
    seen = np.zeros((GY, GX), dtype=bool)
    lake_clusters = []
    for i in range(GY):
        for j in range(GX):
            if grid[i][j] == "L" and not seen[i, j]:
                q = deque([(i, j)])
                seen[i, j] = True
                cells = []
                while q:
                    x, y = q.popleft()
                    cells.append((x, y))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < GY and 0 <= ny < GX and not seen[nx, ny] and grid[nx][ny] == "L":
                            seen[nx, ny] = True
                            q.append((nx, ny))
                lake_clusters.append(cells)
    cell_py = max(n // GY, 1)
    cell_px = max(n // GX, 1)
    _shore = ndimage.gaussian_filter(rs.rand(n, n), 2)
    _shore = (_shore - _shore.min()) / max(1e-9, _shore.max() - _shore.min())
    _shore_big = ndimage.gaussian_filter(rs.rand(n, n), 5)
    _shore_big = (_shore_big - _shore_big.min()) / max(1e-9, _shore_big.max() - _shore_big.min())
    _yy_grid, _xx_grid = np.mgrid[0:n, 0:n]
    lake_bottoms = []
    for cells in lake_clusters:
        mask_c = np.zeros((n, n), dtype=bool)
        for (ci, cj) in cells:
            mask_c[ci * cell_py:(ci + 1) * cell_py, cj * cell_px:(cj + 1) * cell_px] = True
        ring = ndimage.binary_dilation(mask_c, iterations=3) & ~mask_c
        bottom = float(np.percentile(H[ring], 10)) - 5.0 if ring.any() else -60.0
        dist_out = ndimage.distance_transform_edt(~mask_c) * args.celula
        dist_in = ndimage.distance_transform_edt(mask_c) * args.celula
        # tigela deformada angularmente (lobos harmônicos por bacia): a
        # iso-curva da sangria não herda mais o retângulo do cluster (UPD-332)
        _ys_c, _xs_c = np.where(mask_c)
        _cy, _cx = float(_ys_c.mean()), float(_xs_c.mean())
        _theta = np.arctan2(_yy_grid - _cy, _xx_grid - _cx)
        _p1, _p2, _p3 = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)
        _mod = 1.0 + 0.38 * np.sin(3 * _theta + _p1) + 0.22 * np.sin(5 * _theta + _p2) + 0.12 * np.sin(8 * _theta + _p3)
        _eff = dist_in * _mod
        _maxd = max(float(_eff[mask_c].max()) if mask_c.any() else 1.0, 1.0)
        _bowl = 9.0 * (1.0 - np.clip(_eff / _maxd, 0.0, 1.0)) ** 2
        wgt = np.clip(1.0 - dist_out / 120.0, 0.0, 1.0)
        H = H * (1 - wgt) + (bottom + _bowl + _shore * 1.2 + _shore_big * 2.0) * wgt
        lake_bottoms.append(bottom)
        print(f"[GRID] lago cluster {cells}: fundo {bottom:.1f} m", flush=True)
    # entalhes de saida: de cada bacia L, desce pelo vizinho mais baixo (8-conn)
    # ate a borda e rebaixa o caminho em perfil monotono — o lago sangra por
    # ali em vez de represar a bacia inteira (UPD-330).
    Hs0 = ndimage.gaussian_filter(H, 6.0)
    for ci_l, cells in enumerate(lake_clusters):
        mask_c = np.zeros((n, n), dtype=bool)
        for (ci, cj) in cells:
            mask_c[ci * cell_py:(ci + 1) * cell_py, cj * cell_px:(cj + 1) * cell_px] = True
        ring = ndimage.binary_dilation(mask_c, iterations=2) & ~mask_c
        if not ring.any():
            continue
        # Dijkstra ate a borda: custo ~ elevacao^2 -> sai pelo passo mais baixo do rim
        _dist = {}
        _par = {}
        _heap = []
        _ys, _xs = np.where(ring)
        for _yy, _xx in zip(_ys, _xs):
            _dist[(int(_yy), int(_xx))] = 0.0
            heapq.heappush(_heap, (0.0, int(_yy), int(_xx)))
        _goal = None
        while _heap:
            _c, _y, _x = heapq.heappop(_heap)
            if _c > _dist.get((_y, _x), 1e18):
                continue
            if _y <= 1 or _x <= 1 or _y >= n - 2 or _x >= n - 2:
                _goal = (_y, _x)
                break
            for _dy in (-1, 0, 1):
                for _dx in (-1, 0, 1):
                    if _dx == 0 and _dy == 0:
                        continue
                    _ny, _nx = _y + _dy, _x + _dx
                    if not (0 <= _ny < n and 0 <= _nx < n):
                        continue
                    _w = 1.0 + ((max(float(Hs0[_ny, _nx]), -200.0) + 200.0) / 100.0) ** 2
                    _nc = _c + _w
                    if _nc < _dist.get((_ny, _nx), 1e18):
                        _dist[(_ny, _nx)] = _nc
                        _par[(_ny, _nx)] = (_y, _x)
                        heapq.heappush(_heap, (_nc, _ny, _nx))
        if _goal is None:
            continue
        path = [_goal]
        while path[-1] in _par:
            path.append(_par[path[-1]])
        path.reverse()
        if len(path) < 3:
            continue
        e0 = lake_bottoms[ci_l] + 2.5
        e1 = lake_bottoms[ci_l] + 0.5
        delta = np.zeros((n, n))
        for pi, (py, px) in enumerate(path):
            tgt = e0 + (e1 - e0) * (pi / max(len(path) - 1, 1))
            delta[py, px] = max(0.0, H[py, px] - tgt)
        H = H - ndimage.gaussian_filter(ndimage.maximum_filter(delta, size=5), 1.0)
        print(f"[GRID] entalhe lago {ci_l}: caminho {len(path)} celulas -> borda", flush=True)
    # P plano de verdade: mistura com versão suavizada dentro das células P
    _wp = ndimage.gaussian_filter(mask_code["P"].astype(float), 2.0) * 0.7
    H = H * (1 - _wp) + ndimage.gaussian_filter(H, 3.0) * _wp
    H = ndimage.gaussian_filter(H, 1.2)
    H = np.clip(H, -200.0, 410.0)  # datum FLUXO_RERUN2: extrema dos abismos/cristas
    print(f"[GRID] base+perfis ok faixa={H.min():.0f}..{H.max():.0f} m ({time.time()-t0:.0f}s)", flush=True)

    # CityGenMapPlan: esquema hidro 0..100 (0=deserto, 100=diluvio)
    _hid = esquema_hidro(args.hidro_forca)
    _spring_min = max(args.montanha_min_m, _hid["nascente_min_m"]) if _hid["ativo"] else float("inf")
    spring_mask = (H >= _spring_min) if _hid["ativo"] else np.zeros(H.shape, dtype=bool)
    spring_src = spring_mask.astype(float) * _hid["chuva_unidades"]
    print(f"[GRID] hidro-forca={args.hidro_forca:g} esquema={ {k: (round(v, 3) if isinstance(v, float) and v == v and abs(v) != float('inf') else v) for k, v in _hid.items()} } "
          f"celulas-nascente={int(spring_mask.sum())}", flush=True)
    for cyc in range(3):
        # roteia no DEM PREENCHIDO: caminho contínuo até lago/sangria, sem
        # morrer em poço de ruído (era o rio picotado — UPD-333)
        acc = _flow_acc(_priority_flood(ndimage.gaussian_filter(H, 2.0)), spring_src)
        if _hid["ativo"] and _hid["chuva_unidades"] > 0:
            _u = 10.0 * _hid["chuva_unidades"]
            carve = np.minimum(1.1 * np.log10(np.maximum(acc - _u, 0.0) / _u + 1.0), _hid["carve_cap"])
        else:
            carve = np.zeros_like(H)
        carve = ndimage.gaussian_filter(carve, 1.0)
        H = H - carve * _hid["carve_factor"]
        H = 0.92 * H + 0.08 * ndimage.gaussian_filter(H, 0.8)
        print(f"[GRID] escavação ciclo {cyc}: acc_max={acc.max():.0f} ({time.time()-t0:.0f}s)", flush=True)
    acc_f = _flow_acc(_priority_flood(ndimage.gaussian_filter(H, 2.0)), spring_src)

    # lagos: depressões preenchidas perto dos L (bacia com entalhe sangra;
    # longe de L só poço fundo grande nos A conta como lagoa)
    filled = _priority_flood(H)
    depth = filled - H
    _near_l = ndimage.binary_dilation(mask_code["L"], iterations=35)
    lake_mask = (depth > _hid["lake_depth_min"]) & (_near_l | (depth > _hid["lake_depth_min"] + 2.2)) if _hid["ativo"] else np.zeros(H.shape, dtype=bool)
    lab, nlab = ndimage.label(lake_mask)
    keep = np.zeros_like(lake_mask)
    lake_info = []
    for li in range(1, nlab + 1):
        comp = lab == li
        area_m2 = float(comp.sum() * args.celula * args.celula)
        toca_l = bool((comp & mask_code["L"]).any())
        if toca_l or area_m2 <= 60000:
            keep |= comp
            lake_info.append({"celulas": int(comp.sum()), "area_m2": round(area_m2), "toca_L": toca_l,
                              "nivel_m": round(float(filled[comp].max()), 1)})
    # rios por classe de vazão do esquema hidro (nucleo + dilatacoes por vazao)
    _core = acc_f > _hid["stream_core"] if _hid["ativo"] else np.zeros(H.shape, dtype=bool)
    stream_mask = _core.copy()
    if _hid["ativo"]:
        stream_mask |= ndimage.binary_dilation(acc_f > _hid["stream_dilate1"], iterations=1)
        stream_mask |= ndimage.binary_dilation(acc_f > _hid["stream_dilate2"], iterations=2)
    stream_mask &= ~keep
    water_mask = keep | stream_mask
    print(f"[GRID] lagos mantidos={len(lake_info)} areas={[x['area_m2'] for x in lake_info]} "
          f"rios_cel={int(_core.sum())} (~{int(_core.sum()) * args.celula / 1000:.0f} km de eixo)", flush=True)

    gy, gx = np.gradient(H, args.celula)
    decl = np.hypot(gx, gy)
    dist_water = ndimage.distance_transform_edt(~water_mask) * args.celula
    alt_n = (H - H.min()) / max(1e-9, H.max() - H.min())
    umidade = np.clip(0.55 + alt_n * 0.20 + np.maximum(0.0, 1.0 - dist_water / 1500.0) * 0.35
                      - np.minimum(decl / 0.45, 1.0) * 0.15, 0.0, 1.0).astype(np.float32)

    # auditoria: borda (anel de 250 m) vs miolo P; fluxo atingindo L
    rim = np.zeros((n, n), dtype=bool)
    b = max(1, int(round(args.anel_borda_m / args.celula))) if args.anel_borda_m > 0 else 1
    rim[:b, :] = rim[-b:, :] = rim[:, :b] = rim[:, -b:] = True
    def _slope_stats(mask, nome):
        if mask.sum() == 0:
            print(f"[GRID-AUDIT] {nome}: vazio")
            return
        s = decl[mask] * 100.0
        print(f"[GRID-AUDIT] {nome}: declive% medio={s.mean():.1f} p90={np.percentile(s, 90):.1f}")
    _slope_stats(rim & ~water_mask, f"borda {args.anel_borda_m:.0f}m")
    _slope_stats(mask_code["P"], "celulas P")
    _slope_stats(mask_code["M"], "celulas M")
    acc_l = float(acc_f[mask_code["L"]].max()) if mask_code["L"].any() else 0.0
    print(f"[GRID-AUDIT] acc maximo nas celulas L: {acc_l:.0f} (nascentes drenando p/ lagos)")

    os.makedirs(os.path.dirname(os.path.abspath(args.saida)), exist_ok=True)
    np.save(args.saida + "_altura.npy", H.astype(np.float32))
    np.save(args.saida + "_umidade.npy", umidade)
    np.save(args.saida + "_agua.npy", water_mask.astype(np.uint8))
    lo, hi = float(H.min()), float(H.max())
    Image.fromarray(((H - lo) / max(1e-9, hi - lo) * 65535).astype(np.uint16)).save(args.saida + "_altura16.png")
    Image.fromarray((umidade * 255).astype(np.uint8)).save(args.saida + "_umidade.png")
    meta = {"fonte": f"grade {GY}x{GX} CSV do Mestre ({os.path.basename(args.csv)})", "semente": args.semente,
            "grade_codigo": [GY, GX],
            "tamanho_m": args.tamanho, "celula_m": args.celula, "grade": [n, n],
            "min_m": round(lo, 1), "max_m": round(hi, 1), "lagos": lake_info,
            "rios_celulas": int(stream_mask.sum()), "rios_eixo_km": round(float(_core.sum()) * args.celula / 1000.0, 1),
            "nascentes_celulas": int(spring_mask.sum()),
            "fluxo": {"anel_borda_m": args.anel_borda_m, "montanha_min_m": args.montanha_min_m,
                      "hidro_forca": args.hidro_forca,
                      "hidro_esquema": {k: (None if isinstance(v, float) and v == float("inf") else v)
                                        for k, v in _hid.items()},
                      "perfis_base_amp": {k: list(v) for k, v in PERFIS.items()},
                      "faixa_por_codigo_m": {c: [round(float(np.percentile(H[mask_code[c]], q)), 1)
                                                 for q in (0, 50, 100)] if mask_code[c].any() else None
                                             for c in PERFIS}},
            "tempo_total_s": round(time.time() - t0, 1)}
    with open(args.saida + "_meta.json", "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)
    print(f"[GRID] fim em {time.time()-t0:.0f}s altura={lo:.0f}..{hi:.0f} m saida={args.saida}", flush=True)

    if args.preview:
        outdir = args.preview_dir if os.path.isabs(args.preview_dir) else os.path.join(ROOT, args.preview_dir)
        os.makedirs(outdir, exist_ok=True)
        def _shade(Hh):
            gy2, gx2 = np.gradient(Hh, args.celula)
            sh = np.clip(0.55 + (-gx2 * 0.7 - gy2 * 0.7) * 2.2, 0.2, 1.05)
            hn = np.clip((Hh - Hh.min()) / max(1e-9, Hh.max() - Hh.min()), 0, 1)
            stops = [(0.0, (46, 107, 52)), (0.3, (122, 169, 92)), (0.55, (194, 178, 128)),
                     (0.78, (154, 107, 79)), (1.0, (245, 240, 230))]
            rgb = np.zeros(Hh.shape + (3,), dtype=np.float32)
            for ci in range(3):
                rgb[..., ci] = np.interp(hn, [s[0] for s in stops], [s[1][ci] for s in stops])
            return np.clip(rgb * sh[..., None], 0, 255).astype(np.uint8)
        dr_im = Image.fromarray(_shade(H)).resize((1000, 1000))
        _arr = np.array(dr_im).astype(np.float32)
        _wm = np.array(Image.fromarray((water_mask * 255).astype(np.uint8)).resize((1000, 1000), Image.NEAREST)) > 0
        _arr[_wm] = _arr[_wm] * 0.45 + np.array([60, 140, 220], dtype=np.float32) * 0.55
        Image.fromarray(np.clip(_arr, 0, 255).astype(np.uint8)).save(os.path.join(outdir, "relevo_grid40_hillshade.png"))
        sl = np.clip(decl * 100 / 60.0, 0, 1)
        Image.fromarray((sl * 255).astype(np.uint8)).resize((1000, 1000)).save(os.path.join(outdir, "relevo_grid_declive.png"))
        print("[GRID] previews em", outdir, flush=True)


if __name__ == "__main__":
    main()
