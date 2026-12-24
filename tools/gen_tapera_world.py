#!/usr/bin/env python3
"""
tools/gen_tapera_world.py — gerador completo de mundo (v8, UPD-120).

Pipeline autônomo e determinístico (uma semente reproduz tudo):
  1) DEM macro com elevações canônicas (Morro do Casarão, Cemitério) esculpidas
     sobre o FBM; 2) hidrologia: calhas escavadas com perfil descendente nos
     guias do JSON (Rio Tapera + tributários + lagos em bacias rebaixadas) e
     córregos menores derivados por acumulação de fluxo (D8) sobre o relevo
     escavado; 3) mosaico programado por quarteirão (comum/condomínio/POI/parque),
     quarteirões fundos divididos por rua interna antes do loteamento, miolo de
     condomínio como lote único com pavimentos de prédio; 4) vias derivadas do
     espaço livre (grafo nó→nó) com vazios profundos virando parques inteiros.
Espinha v4 entra apenas como corredores de travessia/arteriais potenciais.
Saída (spike NW): data/world_v8_spike/ no schema de células v1/v4.

Uso: python tools/gen_tapera_world.py [--seed N] [--crop nw|full]

Espinha dorsal: arteriais/coletoras da v4.3 (data/roadmesh_v4, fragmentos com
largura>=9 = rodadas 0-2) viram corredores fixos. O dominio urbano menos os
corredores se parte em TERRITORIOS (componentes raster >=2 ha); dentro de cada
territorio o mosaico da v5 coloca quarteiroes (anexacao + modo-reserva) e lotes
colados, com POIs grandes reservando quarteirao. Ruas locais = esqueleto do
espaco livre dentro dos territorios (components que tocam corredor). Saida:
data/roadmesh_v6/ no schema de celulas v1/v4. Requer shapely; le o artefato
v4 existente (nao regenera a espinha). Deterministico por semente.

UPD-115: territorios subdivididos por sementes/Voronoi (~500 m, POIs primeiro),
tentativas proporcionais a area, quarteirao-semente junto ao POI e lote de
nucleo sem testada descartado como area comum.
UPD-124: terceiro tipo de via PONTE — conectores que cruzam rio/corrego
sao lancados como classe ponte nas celulas; passada dedicada liga
componentes separadas pela agua ate 250 m, para nenhum trecho do mapa
ficar sem acesso por rua/avenida.
UPD-128: modo --streets frontage (pontos defronte aos lotes, metade do vao
medido; arestas em camadas + Kruskal <=150 m; branco no preview), ponte
tipada por geometria nas celulas e MAT em verde bem escuro no preview.
UPD-127: trilha de caminhada ao redor dos lagos removida (ordem do Mestre);
ponte so nasce com destino urbano dos dois lados (componente >=300 m e
ponta a <=30 m de quarteirao); legenda do preview por largura de via.
UPD-126: ponte tambem cruza LAGO quando a travessia sobre a agua e <=400 m
(lagos canonicos tem ~200 m de largura; 1-2 km permitiria calzada em
qualquer direcao) e as pontas estao a <=700 m — so onde a ponte e o caminho
curto entre margens; classe ponte, para a construcao detalhar pilares.
UPD-123: resolucao global de colisoes entre quarteiroes (incl. vizinhos e
parcelas especiais, com teto de area), fechamento morfologico do espaco
viario, poda de ilhas minusculas e conectores <=45 m so fora de bloco/parque.
UPD-122: parques de vazio profundo passam a usar o dominio URB+PRQ+CAS+CEM
(entorno inteiro dos lagos classificado, nao so o anel de 45 m) e os corregos
derivados nao sao simplificados por cima dos lotes.
UPD-120 (v7): grafo viario construido no esqueleto a 2,5 m com clusters de
juncao contratados (sem quebras), espaco viario limitado a vãos <=34 m
(vao grande vira parque de vazio profundo, nao rua) e arterial = corredor.
UPD-117: vias derivadas DEPOIS do mosaico — grafo nos-interseccao so no espaco
livre (pontes apenas nas travessias da espinha), sem fragmentos da v4 por cima;
miolo de quarteirao grande sem testada vira lote de condominio (predio + area
comum), nao lote comum.
UPD-118: rotatoria so em disco viario (raio <=17 m, disco subtraido dos lotes),
espaco viario restrito a <=20 m dos quarteiroes (vazio grande nao vira rua),
gap minimo entre quarteiroes 9 m e miolo de condominio em pavimentos
quadrados de predio.
UPD-116: quarteiroes passam a usar a familia de formas do mosaico anexo
(quadrados deformados/retangulos/triangulares/pentagonais), quarteiroes-semente
grandes nos POIs de construcao grande, rios/lagos do JSON como zona de
nao-construcao (travessias da espinha = pontes) e rotatorias nos nos largos.

Uso: python tools/gen_roadmesh_v6.py [--seed N]
"""
import argparse
import glob
import hashlib
import json
import math
import os
import random
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw
from shapely import contains_xy
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union, voronoi_diagram
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cityplan import parse_macro, collect_anchors, clip_segment_to_cell, seg_cell_range, MAP_PATH  # noqa: E402
from gen_roadmesh_v4 import build_heightfield, chaikin, dp_simplify  # noqa: MN402,E402
from gen_roadmesh_v5 import (HeightCtx, place_level, lots_in_block, lot_dict,  # noqa: E402
                             thin_zhang_suen, trace_skeleton, as_polys, USO_BY_MACRO, RECUO,
                             can_place, gen_shape_pts, face_weights, LEVELS)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "world_v8_spike")
CROP_BOX = (0.0, 0.0, 2500.0, 2500.0)
V4_CELLS = os.path.join(ROOT, "data", "roadmesh_v4", "cells")
WORLD = 5000.0
TERRAIN_SEED = 20261238
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
LARGE_ANCHOR_KEYS = ("SHOPPING", "PREFEITURA", "BIBLIOTECA", "ESCOLA", "RODOVIARIA")
BIG_ANCHOR_KEYS = LARGE_ANCHOR_KEYS + ("CEMITERIO", "CASARAO")


def prune_spurs(skel, max_cells=5):
    """Remove espinhos de esqueleto < ~25 m terminados em ponta (artefato de canto)."""
    skel = skel.copy()
    for _pass in range(3):
        ys, xs = np.nonzero(skel)
        pix = set(zip(xs.tolist(), ys.tolist()))
        def neigh(p):
            x, y = p
            return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in pix]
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


def square_pads(core, block_poly, rng):
    """UPD-118: miolo de quarteirao grande vira 1-4 pavimentos QUADRADOS de
    predio (condominio), orientados pela aresta dominante do quarteirao,
    com area comum em volta (o restante do nucleo nao vira lote)."""
    if core.area < 2500:
        return []
    ring = list(block_poly.exterior.coords)[:-1]
    best_ang, best_len = 0.0, -1.0
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > best_len:
            best_len, best_ang = L, math.atan2(b[1] - a[1], b[0] - a[0])
    n_pads = max(1, min(4, round(core.area / 3500)))
    side = max(22.0, min(42.0, math.sqrt(core.area * 0.38 / n_pads)))
    minx, miny, maxx, maxy = core.bounds
    xs = np.arange(minx + 8, maxx, 10.0); ys = np.arange(miny + 8, maxy, 10.0)
    if len(xs) == 0 or len(ys) == 0:
        return []
    X, Y = np.meshgrid(xs, ys)
    inside = contains_xy(core, X, Y)
    if not inside.any():
        return []
    cand = np.column_stack([X[inside], Y[inside]])
    ccx, ccy = core.centroid.x, core.centroid.y
    score = np.hypot(cand[:, 0] - ccx, cand[:, 1] - ccy) + np.array([rng.uniform(0, 25) for _ in range(len(cand))])
    cand = cand[np.argsort(score)]
    ct, st = math.cos(best_ang), math.sin(best_ang)
    pads = []
    for cxm, cym in cand:
        corners = []
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            lx, ly = dx * side / 2, dy * side / 2
            corners.append((cxm + lx * ct - ly * st, cym + lx * st + ly * ct))
        pad = Polygon(corners)
        if not core.contains(pad):
            continue
        if any(pad.distance(q) < 8 for q in pads):
            continue
        pads.append(pad)
        if len(pads) >= n_pads:
            break
    return pads


def build_street_graph(skel, GS, dist_grid, corr_mask):
    """UPD-120: constroi o grafo no→no do esqueleto contratando clusters de
    juncao (pixels grau≠2); arestas sao cadeias pixel-a-pixel entre clusters,
    entao nos adjacentes compartilham endpoints exatos por construcao.
    Retorna [(pts_m, largura_m, fracao_no_corredor), ...]."""
    ys, xs = np.nonzero(skel)
    pix = set(zip(xs.tolist(), ys.tolist()))
    def neigh(p):
        x, y = p
        return [(x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in pix]
    deg = {p: len(neigh(p)) for p in pix}
    node_pix = {p for p, d in deg.items() if d != 2}
    cluster_id = {}
    clusters = []
    for p in node_pix:
        if p in cluster_id:
            continue
        cid = len(clusters)
        stack = [p]; cluster_id[p] = cid; members = []
        while stack:
            q = stack.pop(); members.append(q)
            for r in neigh(q):
                if r in node_pix and r not in cluster_id:
                    cluster_id[r] = cid; stack.append(r)
        clusters.append(members)
    edges = []
    visited = set()
    covered = set()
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
        path = [start]
        prev = None; cur = start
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
    cent_by_pixel = {}
    for members in clusters:
        cxm = sum(p[0] for p in members) / len(members)
        cym = sum(p[1] for p in members) / len(members)
        cen_m = ((cxm + 0.5) * GS, (cym + 0.5) * GS)
        for p in members:
            cent_by_pixel[p] = cen_m
    out = []
    for path in edges:
        pts_m = [((x + 0.5) * GS, (y + 0.5) * GS) for x, y in path]
        if path and path[0] in cent_by_pixel:
            pts_m[0] = cent_by_pixel[path[0]]
        if path and path[-1] in cent_by_pixel:
            pts_m[-1] = cent_by_pixel[path[-1]]
        simp = dp_simplify(pts_m, 5.0)
        if len(simp) < 2:
            continue
        wds = [float(dist_grid[y, x]) * 2 * GS for x, y in path]
        frac_corr = float(np.mean([bool(corr_mask[y, x]) for x, y in path])) if path else 0.0
        out.append((simp, float(np.median(wds)), frac_corr))
    return out


def _isotonic_decreasing(y, w):
    vals = [float(v) for v in y]; wts = [float(v) for v in w]; cnts = [1] * len(y)
    i = 0
    while i < len(vals) - 1:
        if vals[i] < vals[i + 1]:
            tw = wts[i] + wts[i + 1]
            vals[i] = (vals[i] * wts[i] + vals[i + 1] * wts[i + 1]) / tw
            wts[i] = tw; cnts[i] += cnts[i + 1]
            del vals[i + 1], wts[i + 1], cnts[i + 1]
            if i > 0:
                i -= 1
        else:
            i += 1
    out = []
    for v, c in zip(vals, cnts):
        out.extend([v] * c)
    return np.array(out)


def lake_contour_pts(lake):
    """UPD-125: contorno ORGANICO do lago (nao-elipse): raio modulado por
    harmonicas angulares (2,3,5,8) com fases deterministas pelo ID do lago.
    Mesma funcao alimenta a escavacao do DEM e o poligono nas celulas, para
    o terreno da Godot reproduzir exatamente o contorno do mapeamento."""
    x0 = lake["x_range"][0] * 50; x1 = (lake["x_range"][1] + 1) * 50
    y0 = lake["y_range"][0] * 50; y1 = (lake["y_range"][1] + 1) * 50
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    _rng_lk = random.Random(TERRAIN_SEED ^ (zlib.crc32(str(lake.get("id", "lago")).encode()) & 0xFFFFFFFF))
    _ks = (2, 3, 5, 8); _amps = (0.16, 0.11, 0.07, 0.04)
    _phases = [_rng_lk.uniform(0, 2 * math.pi) for _ in _ks]
    pts = []
    for k in range(48):
        th = 2 * math.pi * k / 48
        r_mod = 1.0 + sum(a * math.sin(h * th + ph) for a, h, ph in zip(_amps, _ks, _phases))
        pts.append((cx + rx * r_mod * math.cos(th), cy + ry * r_mod * math.sin(th)))
    return pts


def shaped_dem(zones, seed, mapa, crop_box):
    """DEM macro (10 m) com elevações canônicas, calhas escavadas de perfil
    descendente, bacias de lago rebaixadas e córregos menores por D8 (UPD-120)."""
    H, _um = build_heightfield(zones, seed)
    Hg, _xg = np.gradient(H)
    Yg, Xg = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    X = Xg * 10.0 + 5.0; Z = Yg * 10.0 + 5.0

    def bump(cx, cz, sx, sz, amp, ang):
        dx = X - cx; dz = Z - cz
        ca, sa = math.cos(ang), math.sin(ang)
        xr = dx * ca + dz * sa; zr = -dx * sa + dz * ca
        return amp * np.exp(-((xr ** 2) / (2 * sx ** 2) + (zr ** 2) / (2 * sz ** 2)))

    H = H + bump(1725, 225, 540, 360, 24.0, 0.5)     # Morro Velho / Casarão
    H = H + bump(1225, 225, 380, 280, 9.0, -0.3)     # Cemitério (elevação suave)
    # platô do topo do casarão (blend suave, sem cone artificial)
    d2 = (X - 1725) ** 2 + (Z - 225) ** 2
    disc = d2 <= 170 ** 2
    if disc.any():
        top = float(np.median(H[disc]))
        mask = np.exp(-d2 / (2 * 190 ** 2))
        H = H * (1 - 0.65 * mask) + top * (0.65 * mask)

    Hs = ndimage.uniform_filter(H, size=5)
    def sample_h(x, z):
        ix = min(499, max(0, int(x // 10))); iy = min(499, max(0, int(z // 10)))
        return float(Hs[iy, ix])

    hydro = mapa.get("hidrografia_camada_0", {})
    def cell_pt(c):
        return (c[0] * 50 + 25.0, c[1] * 50 + 25.0)
    guides = []
    rp = hydro.get("rio_principal", {})
    if rp.get("percurso_celulas"):
        guides.append({"id": rp.get("id", "RIO"), "pts": [cell_pt(c) for c in rp["percurso_celulas"]], "depth": 4.0, "half": 16.0, "bank": 9.0})
    for t in hydro.get("tributarios", []):
        if t.get("percurso_celulas"):
            guides.append({"id": t.get("id", "TRIB"), "pts": [cell_pt(c) for c in t["percurso_celulas"]], "depth": 2.5, "half": 8.0, "bank": 6.0})

    offsets = [(dx, dz, math.hypot(dx, dz)) for dz in range(-70, 71, 10) for dx in range(-70, 71, 10) if math.hypot(dx, dz) <= 70]
    for g in guides:
        pts = g["pts"]
        raw = np.array([sample_h(x, z) for x, z in pts])
        seglen = np.array([math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)])
        w = np.maximum(seglen, 1.0)
        iso = _isotonic_decreasing(raw, np.concatenate([[w[0]], w]))
        target = np.minimum(iso - g["depth"], raw)
        for i in range(len(target) - 2, -1, -1):   # garante descida estrita a jusante
            if target[i] < target[i + 1] + 0.2:
                target[i] = target[i + 1] + 0.2
        cum = np.concatenate([[0.0], np.cumsum(seglen)])
        total = cum[-1] or 1.0
        samples = []
        s = 0.0
        while s <= total:
            seg_i = int(np.searchsorted(cum, s, side="right") - 1)
            seg_i = min(seg_i, len(pts) - 2)
            t = (s - cum[seg_i]) / (seglen[seg_i] or 1.0)
            x = pts[seg_i][0] + (pts[seg_i + 1][0] - pts[seg_i][0]) * t
            z = pts[seg_i][1] + (pts[seg_i + 1][1] - pts[seg_i][1]) * t
            e = float(np.interp(s, cum, target))
            samples.append((x, z, e))
            s += 10.0
        g["perfil"] = samples
        g["target_vertices"] = target.tolist()
        for (x, z, e) in samples:
            cx_i = int(x // 10); cz_i = int(z // 10)
            for dx, dz, dist in offsets:
                ix = cx_i + dx // 10; iy = cz_i + dz // 10
                if not (0 <= ix < 500 and 0 <= iy < 500):
                    continue
                if dist <= g["half"]:
                    cand = e
                else:
                    tt = (dist - g["half"]) / (70.0 - g["half"])
                    cand = e + g["bank"] * (tt * tt * (3 - 2 * tt))
                if cand < H[iy, ix]:
                    H[iy, ix] = cand

    lakes_info = []
    for l in hydro.get("lagos", []):
        x0 = l["x_range"][0] * 50; x1 = (l["x_range"][1] + 1) * 50
        y0 = l["y_range"][0] * 50; y1 = (l["y_range"][1] + 1) * 50
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        ix0, ix1 = int(x0 // 10), int(x1 // 10); iy0, iy1 = int(y0 // 10), int(y1 // 10)
        floor = float(np.percentile(H[iy0:iy1, ix0:ix1], 7)) - 6.0
        # UPD-125: bacia segue o contorno organico (mesmo poligono das celulas):
        # dentro = piso; fora ate 110 m = rim em smoothstep sobre a distancia
        # a margem (baia/ponta acompanham o desenho em qualquer cota).
        _lpoly = Polygon(lake_contour_pts(l))
        _lring = _lpoly.exterior
        _bx0, _by0, _bx1, _by1 = _lpoly.bounds
        pad = 110
        jx0 = max(0, int((_bx0 - pad) // 10)); jx1 = min(499, int((_bx1 + pad) // 10))
        jy0 = max(0, int((_by0 - pad) // 10)); jy1 = min(499, int((_by1 + pad) // 10))
        for iy in range(jy0, jy1 + 1):
            for ix in range(jx0, jx1 + 1):
                _pt_l = Point(ix * 10 + 5, iy * 10 + 5)
                if _lpoly.covers(_pt_l):
                    cand = floor
                else:
                    _d_l = _lring.distance(_pt_l)
                    if _d_l > pad:
                        continue
                    _t_l = _d_l / pad
                    cand = floor + 15.0 * (_t_l * _t_l * (3 - 2 * _t_l))
                if cand < H[iy, ix]:
                    H[iy, ix] = cand
        lakes_info.append({"id": l.get("id"), "centro_m": [cx, cy], "piso_m": round(floor, 1),
                           "contorno_m": [[round(float(_lx), 1), round(float(_ly), 1)] for _lx, _ly in lake_contour_pts(l)]})

    H = 0.85 * H + 0.15 * ndimage.uniform_filter(H, size=3)

    metrics = {}
    for li in lakes_info:
        cx, cy = li["centro_m"]
        ring = [float(H[min(499, max(0, int((cy + 260 * math.sin(math.radians(a))) // 10))), min(499, max(0, int((cx + 260 * math.cos(math.radians(a))) // 10)))]) for a in range(0, 360, 30)]
        metrics[li["id"]] = {"centro_m": round(float(H[min(499, int(cy // 10)), min(499, int(cx // 10))]), 1),
                             "anel260_mediana_m": round(float(np.median(ring)), 1)}
    viol = 0; tot_s = 0
    for g in guides:
        prof = [float(H[min(499, max(0, int(z // 10))), min(499, max(0, int(x // 10)))]) for x, z, _e in g["perfil"][::5]]
        for a, b in zip(prof, prof[1:]):
            tot_s += 1
            if b > a + 0.5:
                viol += 1
    metrics["_perfil"] = {"amostras": tot_s, "subidas_major_0_5m": viol}

    # córregos menores por acumulação D8 no recorte (célula 10 m)
    minors = derive_minor_streams(H, crop_box, guides)
    info = {"guias": [{"id": g["id"], "target_vertices_m": [round(float(v), 1) for v in g["target_vertices"]]} for g in guides],
            "lagos": lakes_info, "metricas": metrics, "corregos_derivados": minors}
    return H, info


def derive_minor_streams(H, crop_box, guides):
    x0, z0, x1, z1 = crop_box
    ix0, ix1 = int(x0 // 10), int(x1 // 10); iy0, iy1 = int(z0 // 10), int(z1 // 10)
    sub = H[iy0:iy1, ix0:ix1]
    nh, nw = sub.shape
    order = np.argsort(sub.ravel())[::-1]
    down = np.full(sub.size, -1, dtype=np.int32)
    acc = np.ones(sub.size, dtype=np.float64)
    for flat in order:
        y = int(flat // nw); x = int(flat % nw)
        cur = sub[y, x]; best = -1; besth = cur - 1e-6
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx_, ny_ = x + dx, y + dy
                if 0 <= nx_ < nw and 0 <= ny_ < nh and sub[ny_, nx_] < besth:
                    besth = float(sub[ny_, nx_]); best = ny_ * nw + nx_
        if best >= 0:
            down[flat] = best
            acc[best] += acc[flat]
    major_lines = []
    for g in guides:
        major_lines.append(LineString([cell_pt for cell_pt in g["pts"]]))
    major_union = unary_union(major_lines) if major_lines else None
    stream_mask = acc >= 700
    upstream = np.zeros(sub.size, dtype=np.int32)
    for f in range(sub.size):
        d = int(down[f])
        if d >= 0 and stream_mask[f]:
            upstream[d] += 1
    paths = []
    seen_keys = set()
    for f in range(sub.size):
        if not stream_mask[f] or upstream[f] > 0:
            continue
        path = []; cur = f; guard = 0
        while cur >= 0 and guard < 5000:
            path.append(cur)
            cur = int(down[cur]) if cur >= 0 else -1
            guard += 1
            if cur >= 0 and not stream_mask[cur]:
                break
        if len(path) < 16:
            continue
        pts_m = [((ix0 + (p % nw)) * 10 + 5.0, (iy0 + (p // nw)) * 10 + 5.0) for p in path]
        if major_union is not None:
            far = sum(1 for (x, z) in pts_m[::3] if major_union.distance(Point(x, z)) > 25)
            if far < 0.75 * max(1, len(pts_m[::3])):
                continue
        simp = dp_simplify(pts_m, 4.0)
        if len(simp) < 4:
            continue
        key = (round(simp[0][0] / 50), round(simp[0][1] / 50), round(simp[-1][0] / 50), round(simp[-1][1] / 50), len(simp))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        mx = float(max(acc[p] for p in path))
        width = 6.0 if mx >= 8000 else 4.5 if mx >= 2500 else 3.0
        paths.append({"pts": [[round(x, 1), round(z, 1)] for x, z in simp], "largura_m": width,
                      "acumulacao_max_celulas": int(mx), "comprimento_m": round(sum(math.hypot(simp[i + 1][0] - simp[i][0], simp[i + 1][1] - simp[i][1]) for i in range(len(simp) - 1)), 1)})
    paths.sort(key=lambda p: -p["comprimento_m"])
    return paths[:24]


def erosion_depth(poly, step=4.0):
    lo, hi = 0.0, 90.0
    if poly.buffer(-1.0).is_empty:
        return 0.0
    for _ in range(7):
        mid = (lo + hi) / 2
        if poly.buffer(-mid).is_empty:
            hi = mid
        else:
            lo = mid
    return lo


def split_deep_blocks(blocks, rng):
    out = []
    def rec(poly):
        if erosion_depth(poly) <= 38.0:
            return [poly]
        ring = list(poly.exterior.coords)[:-1]
        angs = []
        if len(ring) >= 2:
            best = max(range(len(ring)), key=lambda i: math.hypot(ring[(i + 1) % len(ring)][0] - ring[i][0], ring[(i + 1) % len(ring)][1] - ring[i][1]))
            a = ring[best]; b = ring[(best + 1) % len(ring)]
            base_ang = math.atan2(b[1] - a[1], b[0] - a[0])
            angs = [base_ang, base_ang + math.pi / 2, base_ang + math.pi / 4, base_ang - math.pi / 4]
        cen = poly.centroid
        diag = math.hypot(poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1])
        for ang in angs:
            dx, dy = math.cos(ang), math.sin(ang)
            line = LineString([(cen.x - dx * diag, cen.y - dy * diag), (cen.x + dx * diag, cen.y + dy * diag)])
            parts = [p for p in as_polys(poly.difference(line.buffer(6.0))) if p.area >= 1300]
            if len(parts) >= 2 and all(erosion_depth(p) >= 16.0 for p in parts):
                res = []
                for p in parts:
                    res.extend(rec(p))
                return res
        return [poly]
    for bl in blocks:
        for p in rec(bl["poly"]):
            nb = dict(bl); nb["poly"] = p
            nb["_programa"] = "condominio" if (p.area >= 7000 and erosion_depth(p) >= 28.0) else "comum"
            out.append(nb)
    return out


def resolve_block_collisions(blocks):
    """UPD-123: nenhum quarteirao sobrepoe outro (inclusive entre subterritorios
    vizinhos e parcelas especiais). Os maiores vencem; o perdedor e recortado
    pelo buffer de 6 m dos vencedores e so sobrevive se a maior parte couber."""
    kept = []
    kept_u = None
    for bl in sorted(blocks, key=lambda b: -b["poly"].area):
        poly = bl["poly"]
        if not poly.is_valid:
            _pp = [q for q in as_polys(poly.buffer(0)) if q.area >= 1300]
            if not _pp:
                continue
            poly = max(_pp, key=lambda q: q.area)
        if kept_u is not None:
            try:
                poly = poly.difference(kept_u.buffer(6))
            except Exception:
                # UPD-123c: nunca manter o original sobreposto — saneia e
                # recorta de novo; se a topologia recusar, DESCARTA o quarteirao.
                try:
                    _kp = [q for q in as_polys(poly.buffer(0)) if q.area >= 1.0]
                    if not _kp:
                        continue
                    poly = max(_kp, key=lambda q: q.area).difference(kept_u.buffer(6))
                except Exception:
                    continue
        parts = [p for p in as_polys(poly) if p.area >= 1300]
        if not parts:
            continue
        p = max(parts, key=lambda q: q.area)
        if not p.is_valid:
            _pp = [q for q in as_polys(p.buffer(0)) if q.area >= 1300]
            if not _pp:
                continue
            p = max(_pp, key=lambda q: q.area)
        nb = dict(bl); nb["poly"] = p
        kept.append(nb)
        kept_u = p if kept_u is None else unary_union([kept_u, p])
    return kept


def load_rivers(mapa):
    """Malha hidrográfica do JSON do jogo (UPD-116): rio principal + tributários
    (buffer) e lagos (retângulos de células) — zona de NÃO-construção; travessias
    da espinha sobre ela são as pontes."""
    h = mapa.get("hidrografia_camada_0", {})
    zones_g = []
    def cell_pt(c):
        return (c[0] * 50 + 25, c[1] * 50 + 25)
    rp = h.get("rio_principal", {})
    if rp.get("percurso_celulas"):
        zones_g.append(LineString([cell_pt(c) for c in rp["percurso_celulas"]]).buffer(15))
    for t in h.get("tributarios", []):
        if t.get("percurso_celulas"):
            zones_g.append(LineString([cell_pt(c) for c in t["percurso_celulas"]]).buffer(9))
    lakes = []
    for l in h.get("lagos", []):
        lp = Polygon(lake_contour_pts(l))  # UPD-125: mesmo contorno da escavacao
        lakes.append(lp)
        zones_g.append(lp.buffer(6))
    return (unary_union(zones_g) if zones_g else Polygon()), lakes


def macro_at(zones, x, z):
    bx = min(19, max(0, int(x // 250))); by = min(19, max(0, int(z // 250)))
    return zones.get((bx, by), "MAT"), bx, by


def load_backbone():
    segs = {}
    for f in sorted(glob.glob(os.path.join(V4_CELLS, "*.json"))):
        c = json.load(open(f, encoding="utf-8"))
        for r in c["ruas"]:
            if r["largura"] >= 9:
                pts = r["pts"]
                for i in range(len(pts) - 1):
                    a = (round(pts[i][0], 1), round(pts[i][1], 1))
                    b = (round(pts[i + 1][0], 1), round(pts[i + 1][1], 1))
                    if a != b:
                        segs[(a, b) if a < b else (b, a)] = r["largura"]
    return [([a, b], w) for (a, b), w in sorted(segs.items())]


def rasterize_segments(segs_pts_width, gn, width_extra=0.0):
    img = Image.new("L", (gn, gn), 0)
    d = ImageDraw.Draw(img)
    GS = WORLD / gn
    for pts, w in segs_pts_width:
        for i in range(len(pts) - 1):
            d.line([(pts[i][0] / GS, pts[i][1] / GS), (pts[i + 1][0] / GS, pts[i + 1][1] / GS)],
                   fill=1, width=max(1, int(round((w + width_extra) / GS))))
    return np.asarray(img) > 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--crop", choices=["nw", "full"], default="nw")
    ap.add_argument("--streets", choices=["skeleton", "frontage"], default="skeleton",
                    help="UPD-128: skeleton=esqueleto do espaco livre (atual); frontage=pontos defronte aos lotes")
    args = ap.parse_args()
    global CROP_BOX
    CROP_BOX = (0.0, 0.0, 2500.0, 2500.0) if args.crop == "nw" else (0.0, 0.0, WORLD, WORLD)
    crop_poly = box(*CROP_BOX)
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 29)
    rng = random.Random(seed)
    os.makedirs(os.path.join(OUT_DIR, "cells"), exist_ok=True)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors_all = collect_anchors(mapa)
    anchors = [a for a in anchors_all if CROP_BOX[0] <= a["cx"] * 50.0 + 25.0 < CROP_BOX[2] and CROP_BOX[1] <= a["cy"] * 50.0 + 25.0 < CROP_BOX[3]]
    anchor_pts = [(a["cx"] * 50.0 + 25.0, a["cy"] * 50.0 + 25.0, a["id"]) for a in anchors]
    H, hydro_info = shaped_dem(zones, TERRAIN_SEED, mapa, CROP_BOX)
    hctx = HeightCtx(H)
    minor_streams = hydro_info.get("corregos_derivados", [])
    print(f"[V8] DEM moldado: lagos={hydro_info.get('lagos')} metricas={hydro_info.get('metricas')} corregos_derivados={len(minor_streams)}")
    with open(os.path.join(OUT_DIR, "hydro.json"), "w", encoding="utf-8") as fp:
        json.dump(hydro_info, fp, ensure_ascii=False, separators=(",", ":"))
    _hc = H[int(CROP_BOX[1] // 10):int(CROP_BOX[3] // 10), int(CROP_BOX[0] // 10):int(CROP_BOX[2] // 10)]
    _hn = ((_hc - _hc.min()) / max(1e-6, (_hc.max() - _hc.min())) * 255).astype(np.uint8)
    Image.fromarray(_hn).save(os.path.join(OUT_DIR, "heightfield_crop.png"))

    backbone = load_backbone()
    bb_km = sum(math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]) for p, _w in backbone) / 1000.0
    print(f"[V6] espinha v4 (largura>=9): {len(backbone)} fragmentos, {bb_km:.1f} km")
    river_zone, lake_polys = load_rivers(mapa)
    minor_lines = []
    for _ms in minor_streams:
        if len(_ms.get("pts", [])) >= 2:
            minor_lines.append(LineString(_ms["pts"]).buffer(float(_ms.get("largura_m", 4.0)) * 1.8 + 4.0))
    minor_zone = unary_union(minor_lines) if minor_lines else Polygon()
    lake_park_zone = unary_union([lp.buffer(45).difference(lp) for lp in lake_polys]) if lake_polys else Polygon()
    hydro_no_build = unary_union([river_zone, minor_zone, lake_park_zone])
    print(f"[V8] hidrografia de nao-construcao: rios/lagos + {len(minor_lines)} corregos derivados + anel-parque dos lagos")
    corridor_union = unary_union([LineString(pts).buffer(w / 2 + 5) for pts, w in backbone])
    bridge_frags = sum(1 for pts, _w in backbone if LineString(pts).intersects(river_zone))
    print(f"[V6] hidrografia: travessias da espinha sobre rios/lagos = {bridge_frags} fragmentos (pontes)")

    # ---- territorios: dominio urbano (25 m) menos corredores da espinha
    G25 = 200
    dom25 = np.zeros((G25, G25), dtype=bool)
    for iy in range(G25):
        for ix in range(G25):
            code, _bx, _by = macro_at(zones, ix * 25 + 12.5, iy * 25 + 12.5)
            dom25[iy, ix] = code in URBAN
    corr25 = rasterize_segments(backbone, G25, width_extra=10.0)
    terr_mask = dom25 & ~corr25
    lab, _n = ndimage.label(terr_mask, structure=np.ones((3, 3), dtype=int))
    territories = []
    for li in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == li)
        area = len(xs) * 625.0
        if area < 20000:
            continue
        boxes = [box(ix * 25, iy * 25, ix * 25 + 25, iy * 25 + 25) for iy, ix in zip(ys.tolist(), xs.tolist())]
        poly = unary_union(boxes).buffer(8).simplify(14, preserve_topology=True)
        if not poly.is_valid:
            poly = poly.buffer(0)
        for gp in as_polys(poly):
            if gp.area >= 16000:
                cx, cy = gp.centroid.x, gp.centroid.y
                code_b, mbx, mby = macro_at(zones, cx, cy)
                territories.append({"poly": gp, "uso": USO_BY_MACRO.get(code_b, "residencial"), "macro": [mbx, mby]})
    territories.sort(key=lambda t: (-t["poly"].area, t["poly"].centroid.x, t["poly"].centroid.y))
    clipped = []
    for t in territories:
        for gp in as_polys(t["poly"].intersection(crop_poly)):
            if gp.area >= 12000:
                clipped.append({"poly": gp if gp.is_valid else gp.buffer(0), "uso": t["uso"], "macro": t["macro"]})
    territories = clipped
    # UPD-115: subdividir por sementes/Voronoi (~500 m; POIs sao sementes prioritarias)
    subdivided = []
    for terr in territories:
        tpoly = terr["poly"]
        seeds = [(axp, azp) for axp, azp, _aid in anchor_pts if tpoly.contains(Point(axp, azp))]
        cand = []
        minx, miny, maxx, maxy = tpoly.bounds
        for _ in range(900):
            p = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
            if tpoly.contains(p):
                cand.append((p.x, p.y))
        rng.shuffle(cand)
        for c in cand:
            if all(math.hypot(c[0] - s[0], c[1] - s[1]) >= 500 for s in seeds):
                seeds.append(c)
        if len(seeds) <= 1 or tpoly.area <= 450000:
            subs = [tpoly]
        else:
            subs = []
            for cell in voronoi_diagram(MultiPoint(seeds), envelope=tpoly.buffer(600)).geoms:
                for part in as_polys(cell.intersection(tpoly)):
                    if part.area >= 12000:
                        subs.append(part if part.is_valid else part.buffer(0))
            if not subs:
                subs = [tpoly]
        for sp in subs:
            for sp2 in as_polys(sp.difference(hydro_no_build)):
                if sp2.area < 12000 and len(subs) > 1:
                    continue
                code_b, mbx, mby = macro_at(zones, sp2.centroid.x, sp2.centroid.y)
                subdivided.append({"poly": sp2 if sp2.is_valid else sp2.buffer(0),
                                   "uso": USO_BY_MACRO.get(code_b, terr["uso"]), "macro": [mbx, mby]})
    territories = subdivided
    territories.sort(key=lambda t: (-t["poly"].area, t["poly"].centroid.x, t["poly"].centroid.y))
    terr_area = sum(t["poly"].area for t in territories)
    print(f"[V6] territorios: {len(territories)} (subdivididos por Voronoi) area_total={terr_area/1e6:.2f} km2")

    # ---- mosaico dentro de cada territorio
    all_blocks = []
    parks = []
    for _gp in as_polys(lake_park_zone.intersection(crop_poly)):
        if _gp.area >= 700:
            _cl, _mbx, _mby = macro_at(zones, _gp.centroid.x, _gp.centroid.y)
            parks.append({"poly": _gp, "_uso": "parque", "_macro": [_mbx, _mby]})
    terr_stats = []
    for ti, terr in enumerate(territories):
        tpoly = terr["poly"]
        # semente-POI deslocada p/ DENTRO do territorio (ponto interno mais proximo do POI)
        anchor_q = []
        for axp, azp, _aid in anchor_pts:
            if tpoly.distance(Point(axp, azp)) > 120:
                continue
            minx, miny, maxx, maxy = tpoly.bounds
            xs = np.arange(minx + 10, maxx, 20.0); ys = np.arange(miny + 10, maxy, 20.0)
            if len(xs) == 0 or len(ys) == 0:
                continue
            X, Y = np.meshgrid(xs, ys)
            inside = contains_xy(tpoly, X, Y)
            if not inside.any():
                continue
            pts_in = np.column_stack([X[inside], Y[inside]])
            j = int(np.argmin((pts_in[:, 0] - axp) ** 2 + (pts_in[:, 1] - azp) ** 2))
            anchor_q.append((float(pts_in[j, 0]), float(pts_in[j, 1])))
        # quarteiroes-semente GRANDES nos POIs de construcao grande (cemiterio, prefeitura, rodoviaria...)
        seeds_init = []
        cfg_big = dict(LEVELS["block"]); cfg_big["height_range"] = 45.0
        for axp, azp, aid in anchor_pts:
            if not any(k in aid for k in BIG_ANCHOR_KEYS):
                continue
            if tpoly.distance(Point(axp, azp)) > 120:
                continue
            minx, miny, maxx, maxy = tpoly.bounds
            xs = np.arange(minx + 10, maxx, 20.0); ys = np.arange(miny + 10, maxy, 20.0)
            if len(xs) == 0 or len(ys) == 0:
                continue
            X, Y = np.meshgrid(xs, ys)
            inside = contains_xy(tpoly, X, Y)
            if not inside.any():
                continue
            pts_in = np.column_stack([X[inside], Y[inside]])
            order = np.argsort((pts_in[:, 0] - axp) ** 2 + (pts_in[:, 1] - azp) ** 2)[:40]
            for j in order:
                cen = (float(pts_in[j, 0]), float(pts_in[j, 1]))
                pts_q, lpoly = gen_shape_pts(rng, 4, 78, 118, family="quad")
                if pts_q is None:
                    continue
                moved = [(x + cen[0] - lpoly.centroid.x, y + cen[1] - lpoly.centroid.y) for x, y in pts_q]
                poly_q = Polygon(moved)
                if can_place(poly_q, seeds_init, tpoly, hctx, cfg_big, -1, 0.0):
                    seeds_init.append({"poly": poly_q, "weights": face_weights(rng, "block", len(pts_q)), "id": len(seeds_init)})
                    break
        def first_center(tpoly=tpoly, anchor_q=anchor_q):
            if anchor_q:
                return anchor_q.pop(0)
            for _ in range(200):
                minx, miny, maxx, maxy = tpoly.bounds
                p = Point(rng.uniform(minx, maxx), rng.uniform(miny, maxy))
                if tpoly.contains(p) and tpoly.exterior.distance(p) > 45:
                    return (p.x, p.y)
            c = tpoly.centroid
            return (c.x, c.y)
        max_att = int(min(4000, max(700, tpoly.area / 350)))
        blocks = []
        st = {"cobertura": 0.0}
        for _pass in range(3):
            blocks, st = place_level(rng, tpoly, "block", hctx, first_center, 0.58, max_att,
                                     initial=(seeds_init if _pass == 0 else blocks))
            if st["cobertura"] >= 0.58:
                break
        for bl in blocks:
            bl["_uso"] = terr["uso"]
            bl["_macro"] = terr["macro"]
        all_blocks.extend(blocks)
        bu = unary_union([b["poly"] for b in blocks]) if blocks else None
        leftover = tpoly.difference(bu) if bu else tpoly
        bu_buf = bu.buffer(1.5) if bu else None
        npark = 0
        for part in as_polys(leftover):
            if part.area >= 700 and bu_buf is not None and part.distance(corridor_union) > 5.0:
                adj_len = part.boundary.intersection(bu_buf).length
                if adj_len > 0.45 * part.boundary.length:   # bolsao entre quarteiroes, longe da arterial = praca/parque
                    parks.append({"poly": part.simplify(2.0, preserve_topology=True), "_uso": "civico", "_macro": terr["macro"]})
                    npark += 1
        terr_stats.append({"territorio": ti, "uso": terr["uso"], "area_ha": round(tpoly.area / 10000, 1), **st, "pracas": npark})
    print(f"[V6] quarteiroes={len(all_blocks)} pracas={len(parks)}")
    _before_split = len(all_blocks)
    all_blocks = split_deep_blocks(all_blocks, rng)
    print(f"[V8] split de quarteiroes profundos: {_before_split} -> {len(all_blocks)}")
    # UPD-121: passe de preenchimento — vazio que CABE quarteirao recebe
    # quarteirao (erodido do gap minimo); rua so no que sobrar disso.
    if all_blocks:
        _bu_fill = unary_union([b["poly"] for b in all_blocks])
        _terr_fill = unary_union([t["poly"] for t in territories])
        _parks_fill = unary_union([pk["poly"] for pk in parks]) if parks else None
        _left_fill = _terr_fill.difference(_bu_fill).difference(hydro_no_build)
        if _parks_fill is not None:
            _left_fill = _left_fill.difference(_parks_fill)
        _added_fill = 0
        for _part in as_polys(_left_fill):
            if _part.area < 1600:
                continue
            _er = _part.buffer(-9)
            for _ep in as_polys(_er):
                if _ep.area < 1300:
                    continue
                def _fc(_p=_ep):
                    for _t in range(120):
                        _minx, _miny, _maxx, _maxy = _p.bounds
                        _pt = Point(rng.uniform(_minx, _maxx), rng.uniform(_miny, _maxy))
                        if _p.contains(_pt):
                            return (_pt.x, _pt.y)
                    _c = _p.centroid
                    return (_c.x, _c.y)
                _nb, _stf = place_level(rng, _ep, "block", hctx, _fc, 0.55, int(min(1500, max(300, _ep.area / 300))))
                if _nb:
                    _code_f, _mbx_f, _mby_f = macro_at(zones, _ep.centroid.x, _ep.centroid.y)
                    for _bl in _nb:
                        _bl["_uso"] = USO_BY_MACRO.get(_code_f, "residencial")
                        _bl["_macro"] = [_mbx_f, _mby_f]
                    all_blocks.extend(_nb)
                    _added_fill += len(_nb)
        if _added_fill:
            all_blocks = split_deep_blocks(all_blocks, rng)
        print(f"[V8] passe de preenchimento: +{_added_fill} quarteiroes em vazios (total {len(all_blocks)})")
    _before_resolve = len(all_blocks)
    all_blocks = resolve_block_collisions(all_blocks)
    print(f"[V8] resolucao de colisoes entre quarteiroes: {_before_resolve} -> {len(all_blocks)}")
    # UPD-120: vazios PROFUNDOS (longe de quarteirao/corredor) viram parque/mata
    # inteiros — inclusive todo o vazio ao redor dos lagos, nao so um anel.
    if all_blocks:
        G10 = 500
        terr10_img = Image.new("L", (G10, G10), 0)
        td10 = ImageDraw.Draw(terr10_img)
        for (_bx2, _by2), _code2 in zones.items():
            if _code2 in URBAN or _code2 in ("PRQ", "CAS", "CEM"):
                td10.rectangle([_bx2 * 25, _by2 * 25, (_bx2 + 1) * 25, (_by2 + 1) * 25], fill=1)
        blk10_img = Image.new("L", (G10, G10), 0)
        bd10 = ImageDraw.Draw(blk10_img)
        for bl in all_blocks:
            bd10.polygon([(x / 10.0, y / 10.0) for x, y in bl["poly"].exterior.coords], fill=1)
        corr10 = rasterize_segments(backbone, G10, width_extra=10.0)
        riv10_img = Image.new("L", (G10, G10), 0)
        rvd10 = ImageDraw.Draw(riv10_img)
        for gp in as_polys(river_zone):
            rvd10.polygon([(x / 10.0, y / 10.0) for x, y in gp.exterior.coords], fill=1)
        blk10 = np.asarray(blk10_img) > 0
        dist_blk10 = ndimage.distance_transform_edt(~blk10) * 10.0
        deep = (np.asarray(terr10_img) > 0) & ~blk10 & ~corr10 & ~(np.asarray(riv10_img) > 0) & (dist_blk10 > 22)
        lab_d, _nd = ndimage.label(deep, structure=np.ones((3, 3), dtype=int))
        blocks_union = unary_union([b["poly"] for b in all_blocks])
        existing_parks = unary_union([pk["poly"] for pk in parks]) if parks else None
        added_deep = 0
        for li in range(1, lab_d.max() + 1):
            ys_c, xs_c = np.nonzero(lab_d == li)
            if len(xs_c) * 100.0 < 700:
                continue
            comp = unary_union([box(ix * 10, iy * 10, ix * 10 + 10, iy * 10 + 10) for iy, ix in zip(ys_c.tolist(), xs_c.tolist())])
            cand = comp.buffer(20).simplify(6, preserve_topology=True).difference(hydro_no_build).difference(corridor_union.buffer(10)).difference(blocks_union)
            if existing_parks is not None:
                cand = cand.difference(existing_parks)
            for part in as_polys(cand):
                _near_lake = part.distance(unary_union(lake_polys)) <= 5.0 if lake_polys else False
                if part.area < (700 if _near_lake else 2000):
                    continue
                _c, mbx, mby = macro_at(zones, part.centroid.x, part.centroid.y)
                parks.append({"poly": part, "_uso": "parque", "_macro": [mbx, mby]})
                existing_parks = part if existing_parks is None else unary_union([existing_parks, part])
                added_deep += 1
        print(f"[V6] parques de vazio profundo adicionados={added_deep}; pracas/parques total={len(parks)}")

    # ---- parcelas especiais de topo (Casarão/Cemitério): ponto snapado ao relevo
    special_parcels = []
    if all_blocks:
        _bu = unary_union([b["poly"] for b in all_blocks])
        _Hs = ndimage.uniform_filter(H, size=5)
        _gy, _gx = np.gradient(_Hs)
        _slope = np.hypot(_gx, _gy) / 10.0
        for axp, azp, aid in anchor_pts:
            if "CASARAO" not in aid and "CEMITERIO" not in aid:
                continue
            best_c, best_s = None, -1e18
            for gx in range(int((axp - 250) // 20), int((axp + 250) // 20) + 1):
                for gz in range(int((azp - 250) // 20), int((azp + 250) // 20) + 1):
                    x, z = gx * 20.0 + 10, gz * 20.0 + 10
                    if not (CROP_BOX[0] <= x < CROP_BOX[2] and CROP_BOX[1] <= z < CROP_BOX[3]):
                        continue
                    ix = min(499, max(0, int(x // 10))); iy = min(499, max(0, int(z // 10)))
                    mode = 0.03 if "CASARAO" in aid else 0.25
                    score = float(_Hs[iy, ix]) - mode * float(_slope[iy, ix]) * 100.0 - 0.004 * math.hypot(x - axp, z - azp)
                    if score > best_s:
                        best_s, best_c = score, (x, z)
            if best_c is None:
                continue
            r_big = (52.0, 72.0) if "CASARAO" in aid else (60.0, 84.0)
            pts_q, lpoly_q = gen_shape_pts(rng, 4, *r_big, family="quad")
            if pts_q is None:
                continue
            moved = [(x + best_c[0] - lpoly_q.centroid.x, y + best_c[1] - lpoly_q.centroid.y) for x, y in pts_q]
            # UPD-123: parcela especial nunca sobrepoe quarteirao, parque ja
            # lancado nem parcela especial anterior; teto de area encolhe o resto.
            _excl_sp = _bu.buffer(2)
            if special_parcels:
                _excl_sp = unary_union([_excl_sp, unary_union([s["poly"] for s in special_parcels])])
            poly_sp = Polygon(moved).intersection(crop_poly).difference(hydro_no_build).difference(_excl_sp)
            _cap_sp = 12000.0 if "CASARAO" in aid else 22000.0
            for gp in as_polys(poly_sp):
                if gp.area >= (7000 if "CASARAO" in aid else 3500):
                    while gp.area > _cap_sp:
                        _shr = gp.buffer(-4)
                        _parts_shr = [q for q in as_polys(_shr) if q.area >= 1000]
                        if not _parts_shr:
                            break
                        gp = max(_parts_shr, key=lambda q: q.area)
                    _code_sp, mbx_sp, mby_sp = macro_at(zones, gp.centroid.x, gp.centroid.y)
                    special_parcels.append({"poly": gp, "aid": aid, "macro": [mbx_sp, mby_sp], "centro_snap": [best_c[0], best_c[1]]})
                    break
    print(f"[V8] parcelas especiais de topo: {[(s['aid'], round(s['poly'].area)) for s in special_parcels]}")
    # UPD-123: parcela especial (Casarão/Cemitério) vence parque genérico:
    # recorta todo parque/praca lancado que cruzar a parcela especial.
    if special_parcels and parks:
        _su_sp = unary_union([s["poly"].buffer(2) for s in special_parcels])
        _new_parks_sp = []
        for pk in parks:
            _diff_sp = pk["poly"].difference(_su_sp)
            for _part_sp in as_polys(_diff_sp):
                if _part_sp.area >= 100:
                    _npk = dict(pk); _npk["poly"] = _part_sp
                    _new_parks_sp.append(_npk)
        parks = _new_parks_sp
        print(f"[V8] parques recortados pelas parcelas especiais: {len(parks)}")

    # ---- reserva de POIs grandes (quarteirao inteiro mais proximo)
    reserved = {}
    for axp, azp, aid in anchor_pts:
        if any(k in aid for k in LARGE_ANCHOR_KEYS):
            pt = Point(axp, azp)
            dists = sorted((bl["poly"].distance(pt), i) for i, bl in enumerate(all_blocks))
            if dists and dists[0][0] <= 60:
                reserved[dists[0][1]] = aid

    # ---- lotes (UPD-120: programa por quarteirao; nucleo vira condominio ou e anexado)
    lots = []
    lid = 0
    core_dropped = 0
    condo_count = 0
    condo_lots = 0
    for i, bl in enumerate(all_blocks):
        programa = bl.get("_programa", "comum")
        if reserved.get(i):
            lid += 1
            d = lot_dict(bl["poly"], bl["_uso"], lid, bl["_macro"], reserved.get(i))
            d["id"] = lid; d["_poly"] = bl["poly"]; d["programa"] = "institucional"
            lots.append(d)
            continue
        if programa == "condominio":
            parcel = bl["poly"]
            core_for_pads = parcel.buffer(-12)
            if core_for_pads.is_empty:
                core_for_pads = parcel
            pads = square_pads(core_for_pads, parcel, rng)
            if pads:
                lid += 1
                d = lot_dict(parcel, "condominio", lid, bl["_macro"])
                d["id"] = lid; d["_poly"] = parcel; d["programa"] = "condominio"
                d["edificios"] = [[[round(x, 1), round(y, 1)] for x, y in pad.exterior.coords[:-1]] for pad in pads]
                lots.append(d)
                condo_lots += 1
                condo_count += len(pads)
                continue
            programa = "comum"   # sem encaixe de predios: cai para parcelamento comum
        perim = []   # (dict, Polygon)
        core_parts = []
        for p in lots_in_block(bl["poly"], bl["_uso"], bl["_macro"], rng, None):
            if p.area < 100:
                continue
            if p.distance(bl["poly"].exterior) > 1.5:
                core_parts.append(p)
                continue
            lid += 1
            d = lot_dict(p, bl["_uso"], lid, bl["_macro"], None)
            d["id"] = lid; d["_poly"] = p; d["programa"] = "comum"
            perim.append((d, p))
        handled_core = False
        if core_parts:
            cu = unary_union(core_parts)
            total_core = sum(p.area for p in core_parts)
            if bl["poly"].area >= 5500 and total_core >= 2500:
                pads = square_pads(cu, bl["poly"], rng)
                if pads:
                    for part in as_polys(cu):
                        if part.area < 1200:
                            continue
                        pp = square_pads(part, bl["poly"], rng)
                        if not pp:
                            continue
                        lid += 1
                        d = lot_dict(part, "condominio", lid, bl["_macro"])
                        d["id"] = lid; d["_poly"] = part; d["programa"] = "condominio"
                        d["edificios"] = [[[round(x, 1), round(y, 1)] for x, y in pad.exterior.coords[:-1]] for pad in pp]
                        lots.append(d)
                        condo_lots += 1
                        condo_count += len(pp)
                    handled_core = True
            if not handled_core:
                # UPD-123: cada nucleo e anexado UMA unica vez, ao lote
                # perimetral de MAIOR contato (o desenho antigo anexava o mesmo
                # nucleo a todo lote que o tocava -> lotes sobrepostos).
                _assign_core = {}
                for _ci, part in enumerate(core_parts):
                    _best_i, _best_shared = None, 0.5
                    for _pi, (_d_c, p_c) in enumerate(perim):
                        shared = part.boundary.intersection(p_c.buffer(1.5)).length
                        if shared > _best_shared:
                            _best_shared = shared; _best_i = _pi
                    if _best_i is not None:
                        _assign_core.setdefault(_best_i, []).append(part)
                new_perim = []
                for _pi, (d, p) in enumerate(perim):
                    newp = p
                    for part in _assign_core.get(_pi, []):
                        u = newp.union(part)
                        cand = as_polys(u)
                        if cand:
                            newp = max(cand, key=lambda q: q.area)
                    if newp is not p:
                        nd_ = lot_dict(newp, d["uso"], d["id"], d["macro"], d.get("poi_anchor"))
                        nd_["id"] = d["id"]; nd_["_poly"] = newp; nd_["programa"] = "comum"
                        new_perim.append((nd_, newp))
                    else:
                        new_perim.append((d, p))
                perim = new_perim
                for part in core_parts:
                    if not any(part.intersects(p.buffer(1.5)) for _d, p in perim):
                        core_dropped += 1
                handled_core = True
        for d, _p in perim:
            lots.append(d)
    for pk in parks:
        if pk["poly"].area < 100:
            continue
        lid += 1
        d = lot_dict(pk["poly"], pk.get("_uso", "civico"), lid, pk["_macro"])
        d["id"] = lid; d["_poly"] = pk["poly"]
        lots.append(d)
    for sp in special_parcels:
        lid += 1
        d = lot_dict(sp["poly"], "institucional", lid, sp["macro"], sp["aid"])
        d["id"] = lid; d["_poly"] = sp["poly"]; d["programa"] = "institucional"
        d["centro_snap_m"] = sp["centro_snap"]
        lots.append(d)
    claimed = {l["poi_anchor"] for l in lots if l.get("poi_anchor")}
    for axp, azp, aid in anchor_pts:
        if aid in claimed:
            continue
        pt = Point(axp, azp)
        best, bestd = None, 51.0
        for l in lots:
            if l.get("poi_anchor"):
                continue
            d = Polygon(l["poligono"]).distance(pt)
            if d < bestd:
                bestd, best = d, l
        if best is not None:
            best["poi_anchor"] = aid
            claimed.add(aid)
    print(f"[V8] lotes={len(lots)} anchors_em_lote={len(claimed)}/{len(anchor_pts)} nucleo_descartado={core_dropped} condominios={condo_count} predios={condo_lots}")

    # ---- ruas locais: grafo do esqueleto a 2,5 m (UPD-120: sem quebras de raster)
    GN = int((CROP_BOX[2] - CROP_BOX[0]) / 2.5); GS = (CROP_BOX[2] - CROP_BOX[0]) / GN
    dom5 = np.zeros((GN, GN), dtype=bool)
    for (bx, by), code in zones.items():
        if code in URBAN:
            ix0 = int((bx * 250 - CROP_BOX[0]) / GS); iy0 = int((by * 250 - CROP_BOX[1]) / GS)
            ix1 = ix0 + int(round(250 / GS)); iy1 = iy0 + int(round(250 / GS))
            ix0c, iy0c = max(0, ix0), max(0, iy0); ix1c, iy1c = min(GN, ix1), min(GN, iy1)
            if ix1c > ix0c and iy1c > iy0c:
                dom5[iy0c:iy1c, ix0c:ix1c] = True
    corr5 = rasterize_segments(backbone, GN, width_extra=10.0)
    blk_img = Image.new("L", (GN, GN), 0)
    bd = ImageDraw.Draw(blk_img)
    for bl in all_blocks:
        bd.polygon([(x / GS, y / GS) for x, y in bl["poly"].exterior.coords], fill=1)
    for pk in parks:
        bd.polygon([(x / GS, y / GS) for x, y in pk["poly"].exterior.coords], fill=1)
    for sp in special_parcels:
        bd.polygon([(x / GS, y / GS) for x, y in sp["poly"].exterior.coords], fill=1)
    blk5 = np.asarray(blk_img) > 0
    # UPD-123b: raster SO de quarteiroes+parcelas especiais (sem parques) —
    # conector pode cruzar parque (acesso), nunca quarteirao/parcela.
    blk_only_img = Image.new("L", (GN, GN), 0)
    bod = ImageDraw.Draw(blk_only_img)
    for bl in all_blocks:
        bod.polygon([(x / GS, y / GS) for x, y in bl["poly"].exterior.coords], fill=1)
    for sp in special_parcels:
        bod.polygon([(x / GS, y / GS) for x, y in sp["poly"].exterior.coords], fill=1)
    blk_only5 = np.asarray(blk_only_img) > 0
    _dist_blk_only = ndimage.distance_transform_edt(~blk_only5) * GS
    riv_img = Image.new("L", (GN, GN), 0)
    rvd = ImageDraw.Draw(riv_img)
    for gp in as_polys(hydro_no_build):
        rvd.polygon([(x / GS, y / GS) for x, y in gp.exterior.coords], fill=1)
    river5 = np.asarray(riv_img) > 0
    # UPD-124: agua (rios+corregos, sem anel-parque) e lago separados —
    # ponte cruza agua, nunca lago.
    _water_src = unary_union([g for g in (river_zone, minor_zone) if g is not None and not g.is_empty])
    _wimg = Image.new("L", (GN, GN), 0); _wd = ImageDraw.Draw(_wimg)
    for gp in as_polys(_water_src):
        _wd.polygon([(x / GS, y / GS) for x, y in gp.exterior.coords], fill=1)
    water5 = np.asarray(_wimg) > 0
    _limg = Image.new("L", (GN, GN), 0); _ld = ImageDraw.Draw(_limg)
    for lp in lake_polys:
        _lb = lp.buffer(8)
        _ld.polygon([(x / GS, y / GS) for x, y in _lb.exterior.coords], fill=1)
    lake_w5 = np.asarray(_limg) > 0
    # UPD-117: TODAS as vias nascem do mosaico — grafo nos-interseccao so no
    # espaco livre (sem exportar fragmentos da espinha por cima dos quarteiroes).
    # A espinha entra apenas como faixa de travessia sobre os rios (pontes).
    terr_img = Image.new("L", (GN, GN), 0)
    td = ImageDraw.Draw(terr_img)
    for t in territories:
        td.polygon([(x / GS, y / GS) for x, y in t["poly"].exterior.coords], fill=1)
    street_domain = ndimage.binary_dilation(np.asarray(terr_img) > 0, iterations=6) | corr5
    # UPD-121: via so no VAO entre blocos/parques/rios — sem filtro de corredor:
    # todo componente de espaco livre viario e mantido (blocos/parques ja excluidos).
    street_space = street_domain & ~blk5 & (~river5 | corr5)
    # UPD-123: fechamento morfologico (5 m) — ponto de estrangulamento onde
    # quarteirao/parque se encosta nao parte mais a via em dois tocos.
    street_space = ndimage.binary_closing(street_space, iterations=2)
    street_space &= ~blk5
    street_space &= (~river5 | corr5)
    street_space &= (street_domain | corr5)
    # poda de ilhas minusculas de espaco viario (artefato de canto): <2.500 m2
    _lab_s, _n_s = ndimage.label(street_space, structure=np.ones((3, 3), dtype=int))
    if _n_s:
        _sizes_s = np.bincount(_lab_s.ravel())
        _sizes_s[0] = 0
        street_space = (_sizes_s[_lab_s] * (GS * GS)) >= 2500.0
    street_keep = street_space
    print("[V6] afinando esqueleto das vias do mosaico (2,5 m)...")
    skel = prune_spurs(thin_zhang_suen(street_keep), max_cells=10)
    dist_grid = ndimage.distance_transform_edt(street_space)
    _frontage_pts = []
    if args.streets == "frontage":
        # UPD-128: vias nascem dos lotes — ponto defronte a cada lote (testada
        # subdividida a cada ~30 m), deslocado de metade do vao medido ate a
        # face oposta; arestas entre pontos em camadas de distancia, segmento
        # sempre dentro do espaco livre; ligacao final tipo Kruskal (<=150 m,
        # rio = ponte pelo destino, lago nunca nesta camada).
        _fp_nodes = []
        # UPD-128b: frente real = trecho da fronteira do lote SOBRE a fronteira
        # do quarteirao (a "testada" do lot_dict e a maior aresta, que em geral
        # e o FUNDO do lote — normal para dentro do miolo, ponto rejeitado).
        def _line_parts_fp(_g_fp):
            if _g_fp.is_empty:
                return []
            if _g_fp.geom_type == "LineString":
                return [_g_fp]
            _out_fp = []
            for _sg_fp in getattr(_g_fp, "geoms", []):
                _out_fp.extend(_line_parts_fp(_sg_fp))
            return _out_fp
        _blk_grid_fp = {}
        for _bi_fp, _bl_fp in enumerate(all_blocks):
            _bx0_fp, _by0_fp, _bx1_fp, _by1_fp = _bl_fp["poly"].bounds
            for _gx_fp in range(int(_bx0_fp // 200), int(_bx1_fp // 200) + 1):
                for _gy_fp in range(int(_by0_fp // 200), int(_by1_fp // 200) + 1):
                    _blk_grid_fp.setdefault((_gx_fp, _gy_fp), []).append(_bi_fp)
        for _lot_fp in lots:
            if _lot_fp.get("uso") in ("parque", "civico"):
                continue
            # UPD-128c: poligono original do lote (_poly, coincidente exato com
            # o quarteirao); o "poligono" das celulas e arredondado a 2 casas e
            # a intersecao de fronteiras degenera em pontos (so 40 pontos).
            _src_fp = _lot_fp.get("_poly")
            try:
                _lpoly_fp = _src_fp if (_src_fp is not None and not _src_fp.is_empty) else Polygon(_lot_fp["poligono"])
            except Exception:
                continue
            if _lpoly_fp.geom_type == "MultiPolygon":
                _mp_fp = [q for q in as_polys(_lpoly_fp) if q.area >= 1.0]
                if not _mp_fp:
                    continue
                _lpoly_fp = max(_mp_fp, key=lambda q: q.area)
            if not _lpoly_fp.is_valid and not _lpoly_fp.is_empty:
                _lp_parts_fp = [q for q in as_polys(_lpoly_fp.buffer(0)) if q.area >= 1.0]
                if not _lp_parts_fp:
                    continue
                _lpoly_fp = max(_lp_parts_fp, key=lambda q: q.area)
            if _lpoly_fp.is_empty or _lpoly_fp.area < 1.0:
                continue
            _cen_fp = _lpoly_fp.centroid
            _blkpoly_fp = None
            for _bi_fp in _blk_grid_fp.get((int(_cen_fp.x // 200), int(_cen_fp.y // 200)), []):
                if all_blocks[_bi_fp]["poly"].covers(_cen_fp):
                    _blkpoly_fp = all_blocks[_bi_fp]["poly"]
                    break
            _segs_fp = []
            if _blkpoly_fp is not None:
                try:
                    _bnd_fp = _blkpoly_fp.boundary if _src_fp is not None and not _src_fp.is_empty else _blkpoly_fp.boundary.buffer(0.75)
                    _inter_fp = _lpoly_fp.boundary.intersection(_bnd_fp)
                except Exception:
                    _inter_fp = None
                if _inter_fp is not None:
                    for _lp_fp in _line_parts_fp(_inter_fp):
                        _coords_fp = list(_lp_fp.coords)
                        for _ci_fp in range(len(_coords_fp) - 1):
                            if math.hypot(_coords_fp[_ci_fp + 1][0] - _coords_fp[_ci_fp][0],
                                          _coords_fp[_ci_fp + 1][1] - _coords_fp[_ci_fp][1]) >= 4.0:
                                _segs_fp.append((_coords_fp[_ci_fp], _coords_fp[_ci_fp + 1]))
            else:
                _coords_fp = list(_lpoly_fp.exterior.coords)[:-1]
                for _ci_fp in range(len(_coords_fp)):
                    _segs_fp.append((_coords_fp[_ci_fp], _coords_fp[(_ci_fp + 1) % len(_coords_fp)]))
            for (_ax_fp, _ay_fp), (_bx_fp, _by_fp) in _segs_fp:
                _tl_fp = math.hypot(_bx_fp - _ax_fp, _by_fp - _ay_fp)
                if _tl_fp < 4.0:
                    continue
                _nx_fp, _ny_fp = -( _by_fp - _ay_fp) / _tl_fp, (_bx_fp - _ax_fp) / _tl_fp
                _mx_fp = (_ax_fp + _bx_fp) / 2; _my_fp = (_ay_fp + _by_fp) / 2
                if (_mx_fp - _cen_fp.x) * _nx_fp + (_my_fp - _cen_fp.y) * _ny_fp < 0:
                    _nx_fp, _ny_fp = -_nx_fp, -_ny_fp
                _nsub_fp = max(1, int(math.ceil(_tl_fp / 30.0)))
                for _si_fp in range(_nsub_fp):
                    _tt_fp = (_si_fp + 0.5) / _nsub_fp
                    _px_fp = _ax_fp + (_bx_fp - _ax_fp) * _tt_fp; _py_fp = _ay_fp + (_by_fp - _ay_fp) * _tt_fp
                    _gap_fp = None; _d_fp = 3.0
                    while _d_fp <= 63.0:
                        _xx_fp = _px_fp + _nx_fp * _d_fp; _yy_fp = _py_fp + _ny_fp * _d_fp
                        _ix_fp = int(_xx_fp // GS); _iy_fp = int(_yy_fp // GS)
                        if not (0 <= _ix_fp < GN and 0 <= _iy_fp < GN):
                            break
                        if blk_only5[_iy_fp, _ix_fp] or water5[_iy_fp, _ix_fp] or lake_w5[_iy_fp, _ix_fp]:
                            _gap_fp = _d_fp; break
                        _d_fp += 3.0
                    _off_fp = 6.0 if _gap_fp is None else min(22.0, max(3.5, _gap_fp / 2))
                    _qx_fp = _px_fp + _nx_fp * _off_fp; _qy_fp = _py_fp + _ny_fp * _off_fp
                    _ix_fp = int(_qx_fp // GS); _iy_fp = int(_qy_fp // GS)
                    if not (0 <= _ix_fp < GN and 0 <= _iy_fp < GN):
                        continue
                    if blk_only5[_iy_fp, _ix_fp] or water5[_iy_fp, _ix_fp] or lake_w5[_iy_fp, _ix_fp]:
                        continue
                    if _lpoly_fp.covers(Point(_qx_fp, _qy_fp)):
                        continue
                    _fp_nodes.append((_qx_fp, _qy_fp, _nx_fp, _ny_fp))
        _frontage_pts = [(round(_x, 1), round(_y, 1)) for _x, _y, _nx2, _ny2 in _fp_nodes]
        _Nfp = len(_fp_nodes)
        print(f"[V8] frontage: pontos={_Nfp}")
        def _fp_seg_ok(_pa_fp, _pb_fp, _allow_w):
            _d_fp2 = math.hypot(_pb_fp[0] - _pa_fp[0], _pb_fp[1] - _pa_fp[1])
            _st_fp = max(1, int(_d_fp2 // 4))
            for _si2_fp in range(_st_fp + 1):
                _sx_fp = _pa_fp[0] + (_pb_fp[0] - _pa_fp[0]) * _si2_fp / _st_fp
                _sy_fp = _pa_fp[1] + (_pb_fp[1] - _pa_fp[1]) * _si2_fp / _st_fp
                _ix2_fp = min(GN - 1, max(0, int(_sx_fp // GS))); _iy2_fp = min(GN - 1, max(0, int(_sy_fp // GS)))
                if blk_only5[_iy2_fp, _ix2_fp] or lake_w5[_iy2_fp, _ix2_fp]:
                    return False
                if water5[_iy2_fp, _ix2_fp] and not _allow_w:
                    return False
            return True
        _grid_fp = {}
        for _i_fp, (_x_fp, _y_fp, _nx2_fp, _ny2_fp) in enumerate(_fp_nodes):
            _grid_fp.setdefault((int(_x_fp // 150), int(_y_fp // 150)), []).append(_i_fp)
        _cands_fp = []
        for _i_fp in range(_Nfp):
            _x_fp, _y_fp = _fp_nodes[_i_fp][0], _fp_nodes[_i_fp][1]
            _cx_fp, _cy_fp = int(_x_fp // 150), int(_y_fp // 150)
            for _dxg_fp in (-1, 0, 1):
                for _dyg_fp in (-1, 0, 1):
                    for _j_fp in _grid_fp.get((_cx_fp + _dxg_fp, _cy_fp + _dyg_fp), []):
                        if _j_fp <= _i_fp:
                            continue
                        _d_fp3 = math.hypot(_fp_nodes[_j_fp][0] - _x_fp, _fp_nodes[_j_fp][1] - _y_fp)
                        if _d_fp3 <= 150.0:
                            _cands_fp.append((_d_fp3, _i_fp, _j_fp))
        _cands_fp.sort()
        _par_fp = list(range(_Nfp))
        def _find_fp(_a_fp):
            while _par_fp[_a_fp] != _a_fp:
                _par_fp[_a_fp] = _par_fp[_par_fp[_a_fp]]; _a_fp = _par_fp[_a_fp]
            return _a_fp
        def _union_fp(_a_fp, _b_fp):
            _ra_fp, _rb_fp = _find_fp(_a_fp), _find_fp(_b_fp)
            if _ra_fp != _rb_fp:
                _par_fp[_ra_fp] = _rb_fp
                return True
            return False
        _edges_fp = set()
        for _d_fp4, _i_fp, _j_fp in _cands_fp:
            if _d_fp4 > 70.0:
                break
            _pa_fp = _fp_nodes[_i_fp]; _pb_fp = _fp_nodes[_j_fp]
            _dx_fp = _pb_fp[0] - _pa_fp[0]; _dy_fp = _pb_fp[1] - _pa_fp[1]
            _L_fp = _d_fp4 or 1.0; _ux_fp = _dx_fp / _L_fp; _uy_fp = _dy_fp / _L_fp
            if (_ux_fp * _pa_fp[2] + _uy_fp * _pa_fp[3] > 0.65) and (_ux_fp * (-_pb_fp[2]) + _uy_fp * (-_pb_fp[3]) > 0.65):
                continue  # degrau de frente um para o outro: nao e via
            if not _fp_seg_ok(_pa_fp, _pb_fp, False):
                continue
            _edges_fp.add((_i_fp, _j_fp)); _union_fp(_i_fp, _j_fp)
        _ncomp_fp = len({_find_fp(_i_fp) for _i_fp in range(_Nfp)})
        for _d_fp4, _i_fp, _j_fp in _cands_fp:
            if _ncomp_fp <= 1:
                break
            if _find_fp(_i_fp) == _find_fp(_j_fp):
                continue
            if (_i_fp, _j_fp) in _edges_fp:
                continue
            if not _fp_seg_ok(_fp_nodes[_i_fp], _fp_nodes[_j_fp], True):
                continue
            _edges_fp.add((_i_fp, _j_fp))
            if _union_fp(_i_fp, _j_fp):
                _ncomp_fp -= 1
        final_streets = []
        for (_i_fp, _j_fp) in _edges_fp:
            _pa_fp = _fp_nodes[_i_fp]; _pb_fp = _fp_nodes[_j_fp]
            _pts_fp = [(round(_pa_fp[0], 1), round(_pa_fp[1], 1)), (round(_pb_fp[0], 1), round(_pb_fp[1], 1))]
            _frac_fp = 0.0; _onw_fp = False
            for _sf_fp in range(9):
                _sx_fp = _pa_fp[0] + (_pb_fp[0] - _pa_fp[0]) * _sf_fp / 8
                _sy_fp = _pa_fp[1] + (_pb_fp[1] - _pa_fp[1]) * _sf_fp / 8
                _ix3_fp = min(GN - 1, max(0, int(_sx_fp // GS))); _iy3_fp = min(GN - 1, max(0, int(_sy_fp // GS)))
                if corr5[_iy3_fp, _ix3_fp]:
                    _frac_fp += 0.125
                if water5[_iy3_fp, _ix3_fp]:
                    _onw_fp = True
            _mx_fp = (_pa_fp[0] + _pb_fp[0]) / 2; _my_fp = (_pa_fp[1] + _pb_fp[1]) / 2
            _imx_fp = min(GN - 1, max(0, int(_mx_fp // GS))); _imy_fp = min(GN - 1, max(0, int(_my_fp // GS)))
            _w_fp = min(40.0, max(6.0, float(dist_grid[_imy_fp, _imx_fp]) * 2 * GS))
            if _onw_fp:
                _w_fp = max(_w_fp, 11.0)
            final_streets.append((_pts_fp, _w_fp, _frac_fp))
        print(f"[V8] frontage: vias={len(final_streets)} componentes={_ncomp_fp}")
    else:
        raw_edges = build_street_graph(skel, GS, dist_grid, corr5)
        dil1 = ndimage.binary_dilation(street_space, iterations=2)
        final_streets = []
        for pts, w, frac in raw_edges:
            sm = chaikin(pts, 1)
            ok = True
            for (x, z) in sm:
                ix = min(GN - 1, max(0, int(x // GS))); iy = min(GN - 1, max(0, int(z // GS)))
                if not dil1[iy, ix]:
                    ok = False; break
            final_streets.append((sm if ok else pts, w, frac))
    # UPD-127: trilha/anel de caminhada ao redor dos lagos REMOVIDA por ordem
    # do Mestre (resquicio de interpretacao anterior): lago nao ganha pista em
    # anel; o entorno segue parque de margem, sem via lancada.
    # UPD-123: conectores de fechamento — componente isolada a <=120 m da rede
    # ganha trecho reto de ligacao SO se o segmento nao cruza quarteirao nem
    # parcela especial (blk_only5) nem rio fora de corredor (ponte so no corredor);
    # cruzar parque e permitido (via de acesso/sub-rede de lago).
    def _comp_roots(streets):
        par = {}
        def fd(x):
            par.setdefault(x, x)
            while par[x] != x:
                par[x] = par[par[x]]; x = par[x]
            return x
        for pts_l, _w_l, *_r_l in streets:
            for a_l, b_l in zip(pts_l, pts_l[1:]):
                ka = (round(float(a_l[0]), 1), round(float(a_l[1]), 1)); kb = (round(float(b_l[0]), 1), round(float(b_l[1]), 1))
                ra, rb = fd(ka), fd(kb)
                if ra != rb:
                    par[ra] = rb
            fd((round(float(pts_l[0][0]), 1), round(float(pts_l[0][1]), 1)))
        return fd
    _bridge_pt_ids = set()
    _rejected_link = set()
    _n_link = 0
    for _attempt in range(160):
        _fd = _comp_roots(final_streets)
        _ends = []  # (x, y, root) — pontas de cada trecho (tips onde a sub-rede morre)
        _seen_e = set()
        for pts_l, _w_l, *_r_l in final_streets:
            _rt = _fd((round(float(pts_l[0][0]), 1), round(float(pts_l[0][1]), 1)))
            for _px, _py in (pts_l[0], pts_l[-1]):
                _ke = (round(float(_px), 1), round(float(_py), 1), _rt)
                if _ke in _seen_e:
                    continue
                _seen_e.add(_ke)
                _ends.append((float(_px), float(_py), _rt))
        _grid45 = {}
        for _i_e, (_ex, _ey, _er) in enumerate(_ends):
            _grid45.setdefault((int(_ex // 120), int(_ey // 120)), []).append(_i_e)
        _cands = []
        for _i_e, (_ex, _ey, _er) in enumerate(_ends):
            _cx, _cy = int(_ex // 120), int(_ey // 120)
            for _dx in (-1, 0, 1):
                for _dy in (-1, 0, 1):
                    for _j_e in _grid45.get((_cx + _dx, _cy + _dy), []):
                        if _j_e <= _i_e:
                            continue
                        _fx, _fy, _fr = _ends[_j_e]
                        if _fr == _er:
                            continue
                        _d_e = math.hypot(_fx - _ex, _fy - _ey)
                        if _d_e <= 120.0:
                            _key_e = tuple(sorted([(_ex, _ey), (_fx, _fy)]))
                            if _key_e not in _rejected_link:
                                _cands.append((_d_e, _key_e))
        if not _cands:
            break
        _cands.sort()
        _linked = False
        for _d_e, (_pa, _pb) in _cands:
            _steps = max(2, int(_d_e // 5) + 1)
            _ok_e = True
            _river_run = 0; _river_max = 0
            for _si in range(_steps + 1):
                _sx = _pa[0] + (_pb[0] - _pa[0]) * _si / _steps
                _sy = _pa[1] + (_pb[1] - _pa[1]) * _si / _steps
                _ix = min(GN - 1, max(0, int(_sx // GS))); _iy = min(GN - 1, max(0, int(_sy // GS)))
                if blk_only5[_iy, _ix]:
                    _ok_e = False; break
                # ponte sobre corrego menor: travessia <=25 m de hidro fora do
                # corredor e aceita (ponte); rio grande continua proibindo.
                if river5[_iy, _ix] and not corr5[_iy, _ix]:
                    _river_run += 1; _river_max = max(_river_max, _river_run)
                else:
                    _river_run = 0
            if _river_max > 5:
                _ok_e = False
            if not _ok_e:
                _rejected_link.add((_pa, _pb))
                continue
            _cpts_e = [(round(_pa[0], 1), round(_pa[1], 1)), (round(_pb[0], 1), round(_pb[1], 1))]
            final_streets.append((_cpts_e, 9.0, 0.0))
            _st_w = max(2, int(_d_e // 5) + 1); _on_w = False
            for _si2 in range(_st_w + 1):
                _sx2 = _pa[0] + (_pb[0] - _pa[0]) * _si2 / _st_w
                _sy2 = _pa[1] + (_pb[1] - _pa[1]) * _si2 / _st_w
                _ix2 = min(GN - 1, max(0, int(_sx2 // GS))); _iy2 = min(GN - 1, max(0, int(_sy2 // GS)))
                if water5[_iy2, _ix2]:
                    _on_w = True; break
            if _on_w:
                _bridge_pt_ids.add(id(_cpts_e))
            _n_link += 1
            _linked = True
            break
        if not _linked:
            break
    # UPD-124: pontes — componentes separadas por RIO/CORREGO (nunca lago)
    # ganham travessia propria ate 250 m entre pontas, sem cruzar quarteirao/
    # parcela especial; travessia sobre a agua limitada a 80 m (buffer de rio).
    _n_bridge = 0
    _rej_bridge = set()
    for _attempt_b in range(48):
        _fd_b = _comp_roots(final_streets)
        _clen_b = {}
        for _pts_cb, _w_cb, *_r_cb in final_streets:
            _rt_cb = _fd_b((round(float(_pts_cb[0][0]), 1), round(float(_pts_cb[0][1]), 1)))
            _clen_b[_rt_cb] = _clen_b.get(_rt_cb, 0.0) + sum(math.hypot(_pts_cb[i + 1][0] - _pts_cb[i][0], _pts_cb[i + 1][1] - _pts_cb[i][1]) for i in range(len(_pts_cb) - 1))
        _ends_b = []
        _seen_b = set()
        for pts_l, _w_l, *_r_l in final_streets:
            _rt_b = _fd_b((round(float(pts_l[0][0]), 1), round(float(pts_l[0][1]), 1)))
            for _px_b, _py_b in (pts_l[0], pts_l[-1]):
                _ke_b = (round(float(_px_b), 1), round(float(_py_b), 1), _rt_b)
                if _ke_b in _seen_b:
                    continue
                _seen_b.add(_ke_b)
                _ends_b.append((float(_px_b), float(_py_b), _rt_b))
        _grid_b = {}
        for _i_b, (_ex_b, _ey_b, _er_b) in enumerate(_ends_b):
            _grid_b.setdefault((int(_ex_b // 250), int(_ey_b // 250)), []).append(_i_b)
        _cands_b = []
        for _i_b, (_ex_b, _ey_b, _er_b) in enumerate(_ends_b):
            _cx_b, _cy_b = int(_ex_b // 250), int(_ey_b // 250)
            for _dx_b in (-1, 0, 1):
                for _dy_b in (-1, 0, 1):
                    for _j_b in _grid_b.get((_cx_b + _dx_b, _cy_b + _dy_b), []):
                        if _j_b <= _i_b:
                            continue
                        _fx_b, _fy_b, _fr_b = _ends_b[_j_b]
                        if _fr_b == _er_b:
                            continue
                        _d_b = math.hypot(_fx_b - _ex_b, _fy_b - _ey_b)
                        if _d_b <= 250.0:
                            _key_b = tuple(sorted([(_ex_b, _ey_b), (_fx_b, _fy_b)]))
                            if _key_b not in _rej_bridge:
                                _cands_b.append((_d_b, _key_b))
        if not _cands_b:
            break
        _cands_b.sort()
        _linked_b = False
        for _d_b, (_pa_b, _pb_b) in _cands_b:
            # UPD-127 destino: ponte so entre componentes urbanas reais
            # (>=300 m de rede) com as duas pontas coladas em quarteirao
            # (<=30 m) — nunca para trilha/parque/vazio.
            _ra_b = _fd_b((round(_pa_b[0], 1), round(_pa_b[1], 1))); _rb_b = _fd_b((round(_pb_b[0], 1), round(_pb_b[1], 1)))
            _ixa_b = min(GN - 1, max(0, int(_pa_b[0] // GS))); _iya_b = min(GN - 1, max(0, int(_pa_b[1] // GS)))
            _ixb_b = min(GN - 1, max(0, int(_pb_b[0] // GS))); _iyb_b = min(GN - 1, max(0, int(_pb_b[1] // GS)))
            if _clen_b.get(_ra_b, 0.0) < 300.0 or _clen_b.get(_rb_b, 0.0) < 300.0 or _dist_blk_only[_iya_b, _ixa_b] > 30.0 or _dist_blk_only[_iyb_b, _ixb_b] > 30.0:
                _rej_bridge.add((_pa_b, _pb_b))
                continue
            _steps_b = max(2, int(_d_b // 5) + 1)
            _ok_b = True; _cross_b = False
            _wrun_b = 0; _wmax_b = 0
            for _si_b in range(_steps_b + 1):
                _sx_b = _pa_b[0] + (_pb_b[0] - _pa_b[0]) * _si_b / _steps_b
                _sy_b = _pa_b[1] + (_pb_b[1] - _pa_b[1]) * _si_b / _steps_b
                _ix_b = min(GN - 1, max(0, int(_sx_b // GS))); _iy_b = min(GN - 1, max(0, int(_sy_b // GS)))
                if blk_only5[_iy_b, _ix_b] or lake_w5[_iy_b, _ix_b]:
                    _ok_b = False; break
                if water5[_iy_b, _ix_b]:
                    _cross_b = True; _wrun_b += 1; _wmax_b = max(_wmax_b, _wrun_b)
                else:
                    _wrun_b = 0
            if not _ok_b or not _cross_b or _wmax_b > 16:
                _rej_bridge.add((_pa_b, _pb_b))
                continue
            _bpts_e = [(round(_pa_b[0], 1), round(_pa_b[1], 1)), (round(_pb_b[0], 1), round(_pb_b[1], 1))]
            final_streets.append((_bpts_e, 11.0, 0.0))
            _bridge_pt_ids.add(id(_bpts_e))
            _n_bridge += 1
            _linked_b = True
            break
        if not _linked_b:
            break
    print(f"[V8] pontes (tipo ponte) ligando componentes: {_n_bridge}")
    # UPD-126: ponte sobre LAGO — travessia <=400 m sobre a agua (largura util
    # dos lagos canonicos ~200 m na parte estreita) entre pontas a <=700 m,
    # sem cruzar quarteirao/parcela especial. So forma onde e o caminho curto
    # entre margens; na construcao do cenario, pilares detalhados.
    _LAKE_BRIDGE_MAX_M = 400.0
    _LAKE_BRIDGE_REACH_M = 700.0
    _n_bridge_lake = 0
    if lake_polys:
        _lake_union_w = unary_union([lp.buffer(8) for lp in lake_polys])
        _rej_lake_b = set()
        for _attempt_lb in range(24):
            _fd_lb = _comp_roots(final_streets)
            _clen_lb = {}
            for _pts_clb, _w_clb, *_r_clb in final_streets:
                _rt_clb = _fd_lb((round(float(_pts_clb[0][0]), 1), round(float(_pts_clb[0][1]), 1)))
                _clen_lb[_rt_clb] = _clen_lb.get(_rt_clb, 0.0) + sum(math.hypot(_pts_clb[i + 1][0] - _pts_clb[i][0], _pts_clb[i + 1][1] - _pts_clb[i][1]) for i in range(len(_pts_clb) - 1))
            _ends_lb = []
            _seen_lb = set()
            for pts_l, _w_l, *_r_l in final_streets:
                _rt_lb = _fd_lb((round(float(pts_l[0][0]), 1), round(float(pts_l[0][1]), 1)))
                for _px_lb, _py_lb in (pts_l[0], pts_l[-1]):
                    _ke_lb = (round(float(_px_lb), 1), round(float(_py_lb), 1), _rt_lb)
                    if _ke_lb in _seen_lb:
                        continue
                    _seen_lb.add(_ke_lb)
                    _ends_lb.append((float(_px_lb), float(_py_lb), _rt_lb))
            _grid_lb = {}
            for _i_lb, (_ex_lb, _ey_lb, _er_lb) in enumerate(_ends_lb):
                _grid_lb.setdefault((int(_ex_lb // _LAKE_BRIDGE_REACH_M), int(_ey_lb // _LAKE_BRIDGE_REACH_M)), []).append(_i_lb)
            _cands_lb = []
            for _i_lb, (_ex_lb, _ey_lb, _er_lb) in enumerate(_ends_lb):
                _cx_lb, _cy_lb = int(_ex_lb // _LAKE_BRIDGE_REACH_M), int(_ey_lb // _LAKE_BRIDGE_REACH_M)
                for _dx_lb in (-1, 0, 1):
                    for _dy_lb in (-1, 0, 1):
                        for _j_lb in _grid_lb.get((_cx_lb + _dx_lb, _cy_lb + _dy_lb), []):
                            if _j_lb <= _i_lb:
                                continue
                            _fx_lb, _fy_lb, _fr_lb = _ends_lb[_j_lb]
                            if _fr_lb == _er_lb:
                                continue
                            _d_lb = math.hypot(_fx_lb - _ex_lb, _fy_lb - _ey_lb)
                            if _d_lb <= _LAKE_BRIDGE_REACH_M:
                                _key_lb = tuple(sorted([(_ex_lb, _ey_lb), (_fx_lb, _fy_lb)]))
                                if _key_lb not in _rej_lake_b:
                                    _cands_lb.append((_d_lb, _key_lb))
            if not _cands_lb:
                break
            _cands_lb.sort()
            _linked_lb = False
            for _d_lb, (_pa_lb, _pb_lb) in _cands_lb:
                # UPD-127 destino (idem rio): so entre redes urbanas reais,
                # pontas coladas em quarteirao dos dois lados do lago.
                _ra_lb = _fd_lb((round(_pa_lb[0], 1), round(_pa_lb[1], 1))); _rb_lb = _fd_lb((round(_pb_lb[0], 1), round(_pb_lb[1], 1)))
                _ixa_lb = min(GN - 1, max(0, int(_pa_lb[0] // GS))); _iya_lb = min(GN - 1, max(0, int(_pa_lb[1] // GS)))
                _ixb_lb = min(GN - 1, max(0, int(_pb_lb[0] // GS))); _iyb_lb = min(GN - 1, max(0, int(_pb_lb[1] // GS)))
                if _clen_lb.get(_ra_lb, 0.0) < 300.0 or _clen_lb.get(_rb_lb, 0.0) < 300.0 or _dist_blk_only[_iya_lb, _ixa_lb] > 30.0 or _dist_blk_only[_iyb_lb, _ixb_lb] > 30.0:
                    _rej_lake_b.add((_pa_lb, _pb_lb))
                    continue
                _ls_lb = LineString([_pa_lb, _pb_lb])
                try:
                    _len_lake_lb = _ls_lb.intersection(_lake_union_w).length
                except Exception:
                    _rej_lake_b.add((_pa_lb, _pb_lb))
                    continue
                if _len_lake_lb <= 0 or _len_lake_lb > _LAKE_BRIDGE_MAX_M:
                    _rej_lake_b.add((_pa_lb, _pb_lb))
                    continue
                _steps_lb = max(2, int(_d_lb // 5) + 1)
                _ok_lb = True
                for _si_lb in range(_steps_lb + 1):
                    _sx_lb = _pa_lb[0] + (_pb_lb[0] - _pa_lb[0]) * _si_lb / _steps_lb
                    _sy_lb = _pa_lb[1] + (_pb_lb[1] - _pa_lb[1]) * _si_lb / _steps_lb
                    _ix_lb = min(GN - 1, max(0, int(_sx_lb // GS))); _iy_lb = min(GN - 1, max(0, int(_sy_lb // GS)))
                    if blk_only5[_iy_lb, _ix_lb]:
                        _ok_lb = False; break
                if not _ok_lb:
                    _rej_lake_b.add((_pa_lb, _pb_lb))
                    continue
                _bpts_lb = [(round(_pa_lb[0], 1), round(_pa_lb[1], 1)), (round(_pb_lb[0], 1), round(_pb_lb[1], 1))]
                final_streets.append((_bpts_lb, 12.0, 0.0))
                _bridge_pt_ids.add(id(_bpts_lb))
                _n_bridge_lake += 1
                _linked_lb = True
                break
            if not _linked_lb:
                break
    print(f"[V8] pontes sobre lago (<=400 m): {_n_bridge_lake}")
    # poda final: componente <50 m sem ligacao = artefato (toco de esqueleto)
    _fd = _comp_roots(final_streets)
    _comp_len = {}
    for pts_l, _w_l, *_r_l in final_streets:
        _rt = _fd((round(float(pts_l[0][0]), 1), round(float(pts_l[0][1]), 1)))
        _comp_len[_rt] = _comp_len.get(_rt, 0.0) + sum(math.hypot(pts_l[i + 1][0] - pts_l[i][0], pts_l[i + 1][1] - pts_l[i][1]) for i in range(len(pts_l) - 1))
    final_streets = [s_l for s_l in final_streets if _comp_len.get(_fd((round(float(s_l[0][0][0]), 1), round(float(s_l[0][0][1]), 1))), 0.0) >= 50.0]
    print(f"[V8] conectores de fechamento={_n_link} componentes restantes={len(_comp_len)}")
    arterials = [(p, w) for p, w, f in final_streets if (f >= 0.4 or w >= 26) and id(p) not in _bridge_pt_ids]
    local_streets = [(p, w) for p, w, f in final_streets if not (f >= 0.4 or w >= 26) and id(p) not in _bridge_pt_ids]
    bridge_streets = [(p, w) for p, w, f in final_streets if id(p) in _bridge_pt_ids]
    print(f"[V6] arterial = >=40% no corredor da espinha ou largura>=26 m")
    def _km(lst):
        return sum(sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)) for p, _w in lst) / 1000.0
    art_km = _km(arterials); local_km = _km(local_streets)
    bridges_final = sum(1 for pts, _w, _f in final_streets if LineString(pts).intersects(river_zone))
    print(f"[V6] vias derivadas do mosaico: arteriais={len(arterials)} ({art_km:.1f} km) locais={len(local_streets)} ({local_km:.1f} km) pontes={bridges_final} pontes_tipo={len(bridge_streets)} ({_km(bridge_streets):.1f} km)")
    _parent = {}
    def _find(x):
        while _parent[x] != x:
            _parent[x] = _parent[_parent[x]]; x = _parent[x]
        return x
    for _pts, _w, *_r in final_streets:
        for _a, _b in zip(_pts, _pts[1:]):
            _ka = (round(float(_a[0]), 1), round(float(_a[1]), 1)); _kb = (round(float(_b[0]), 1), round(float(_b[1]), 1))
            _parent.setdefault(_ka, _ka); _parent.setdefault(_kb, _kb)
            _ra, _rb = _find(_ka), _find(_kb)
            if _ra != _rb:
                _parent[_ra] = _rb
    _comp_km = {}
    for _pts, _w, *_r in final_streets:
        for _a, _b in zip(_pts, _pts[1:]):
            _ka = (round(float(_a[0]), 1), round(float(_a[1]), 1))
            _root = _find(_ka)
            _comp_km[_root] = _comp_km.get(_root, 0.0) + math.hypot(_b[0] - _a[0], _b[1] - _a[1]) / 1000.0
    _sizes = sorted(_comp_km.values(), reverse=True)
    print(f"[V8] grafo viario: componentes={len(_sizes)} maior={(_sizes[0] if _sizes else 0):.1f} km | <200m={sum(1 for s in _sizes if s < 0.2)}")

    # ---- rotatorias: nos largos do esqueleto (gap grande entre quarteiroes)
    roundabouts = []
    roundabout_streets = []
    ys_s, xs_s = np.nonzero(skel)
    pix_set = set(zip(xs_s.tolist(), ys_s.tolist()))
    def _deg(x, y):
        return sum(1 for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy) and (x + dx, y + dy) in pix_set)
    node_cands = []
    for x, y in pix_set:
        if _deg(x, y) >= 3:
            w_m = float(dist_grid[y, x]) * 2 * GS
            if w_m >= 19:
                node_cands.append((w_m, x, y))
    node_cands.sort(reverse=True)
    for w_m, x, y in node_cands:
        cxm, cym = (x + 0.5) * GS, (y + 0.5) * GS
        if any(math.hypot(cxm - c0, cym - c1) < 90 for c0, c1, _ro, _ri in roundabouts):
            continue
        r_out = min(w_m / 2.0, 17.0)
        r_in = r_out - 8.0
        if r_in < 4:
            continue
        xs_d = np.arange(cxm - r_out, cxm + r_out, 5.0); ys_d = np.arange(cym - r_out, cym + r_out, 5.0)
        if len(xs_d) == 0 or len(ys_d) == 0:
            continue
        Xd, Yd = np.meshgrid(xs_d, ys_d)
        md = (Xd - cxm) ** 2 + (Yd - cym) ** 2 <= r_out ** 2
        if md.sum() == 0:
            continue
        ixd = np.clip((Xd[md] // GS).astype(int), 0, GN - 1); iyd = np.clip((Yd[md] // GS).astype(int), 0, GN - 1)
        if float(street_space[iyd, ixd].mean()) < 0.8:
            continue   # disco sobre quarteirao nao e rotatoria: era vazio largo
        _disc = Point(cxm, cym).buffer(r_out)
        if _disc.intersection(hydro_no_build).area > 0.10 * math.pi * r_out ** 2:
            continue   # rotatoria nao senta sobre rio/lago/parque de anel
        roundabouts.append((cxm, cym, r_out, r_in))
        r_mid = (r_out + r_in) / 2
        ring_pts = [(cxm + r_mid * math.cos(2 * math.pi * k / 24), cym + r_mid * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        for k in range(24):
            roundabout_streets.append(([ring_pts[k], ring_pts[(k + 1) % 24]], 8.0))
        if len(roundabouts) >= 14:
            break
    if roundabouts:
        # UPD-123: o anel COMPARTILHA nos com as vias radiais — ponto de
        # intersecao radial×anel e inserido nos dois lados (mesma coordenada),
        # senao cada rotatoria vira componente isolada no grafo das celulas.
        def _ip_coords(_g):
            if _g.is_empty:
                return []
            _t = _g.geom_type
            if _t == "Point":
                return [tuple(_g.coords[0])]
            if _t == "LineString":
                return [tuple(c) for c in _g.coords]
            if _t == "MultiPoint":
                return [tuple(g.coords[0]) for g in _g.geoms]
            _out = []
            for _sg in getattr(_g, "geoms", []):
                _out.extend(_ip_coords(_sg))
            return _out
        for (cxm, cym, r_out, r_in) in roundabouts:
            r_mid = (r_out + r_in) / 2.0
            _ring_pts = [(cxm + r_mid * math.cos(2 * math.pi * k / 24), cym + r_mid * math.sin(2 * math.pi * k / 24)) for k in range(24)]
            _ring_line = LineString(_ring_pts + [_ring_pts[0]])
            _all_ips = []
            for _st in final_streets:
                _pts = _st[0]
                if len(_pts) < 2:
                    continue
                try:
                    _ls = LineString(_pts)
                    _inter = _ls.intersection(_ring_line)
                except Exception:
                    continue
                _s_ips = []
                for (_ix, _iy) in _ip_coords(_inter):
                    _ip = (round(float(_ix), 1), round(float(_iy), 1))
                    if _ip not in _s_ips:
                        _s_ips.append(_ip)
                    if _ip not in _all_ips:
                        _all_ips.append(_ip)
                if not _s_ips:
                    continue
                _new_pts = []
                for _si in range(len(_pts) - 1):
                    _a, _b = _pts[_si], _pts[_si + 1]
                    _new_pts.append(_a)
                    _seg = LineString([_a, _b]); _Lseg = _seg.length
                    if _Lseg < 1e-6:
                        continue
                    _cand_ip = []
                    for _ip in _s_ips:
                        _pt_ip = Point(_ip); _d_ip = _seg.project(_pt_ip)
                        if _seg.distance(_pt_ip) <= 0.8 and 1.0 < _d_ip < _Lseg - 1.0:
                            _cand_ip.append((_d_ip, _ip))
                    for _d_ip, _ip in sorted(_cand_ip):
                        if _ip != _new_pts[-1]:
                            _new_pts.append(_ip)
                _new_pts.append(_pts[-1])
                _pts[:] = _new_pts  # no lugar: arterials/locais guardam a mesma lista
            if _all_ips:
                _new_rs = []
                for _seg_pts, _w_rs in roundabout_streets:
                    _sa, _sb = _seg_pts[0], _seg_pts[-1]
                    _mid_r = math.hypot((_sa[0] + _sb[0]) / 2 - cxm, (_sa[1] + _sb[1]) / 2 - cym)
                    if abs(_mid_r - r_mid) > 3.0:
                        _new_rs.append((_seg_pts, _w_rs))
                        continue
                    _seg = LineString([_sa, _sb]); _Lseg = _seg.length
                    _cand_ip = []
                    for _ip in _all_ips:
                        _pt_ip = Point(_ip); _d_ip = _seg.project(_pt_ip)
                        if _seg.distance(_pt_ip) <= 0.8 and 1.0 < _d_ip < _Lseg - 1.0:
                            _cand_ip.append((_d_ip, _ip))
                    _chain = [_sa] + [_ip for _d_ip, _ip in sorted(_cand_ip)] + [_sb]
                    for _ci2 in range(len(_chain) - 1):
                        _new_rs.append(([_chain[_ci2], _chain[_ci2 + 1]], _w_rs))
                roundabout_streets[:] = _new_rs
        disc_union = unary_union([Point(c[0], c[1]).buffer(c[2]) for c in roundabouts])
        clipped_lots = []
        for l in lots:
            poly_l = Polygon(l["poligono"])
            if not poly_l.is_valid:
                poly_l = poly_l.buffer(0)
            if not poly_l.is_valid or poly_l.is_empty:
                clipped_lots.append(l)
                continue
            if not poly_l.intersects(disc_union):
                clipped_lots.append(l)
                continue
            try:
                diff_geom = poly_l.difference(disc_union)
            except Exception:
                clipped_lots.append(l)
                continue
            parts = sorted([p for p in as_polys(diff_geom) if p.area >= 100],
                           key=lambda p: -p.area)
            for j, part in enumerate(parts):
                clipped_lots.append(lot_dict(part, l["uso"], 0, l["macro"],
                                             l.get("poi_anchor") if j == 0 else None))
        lots = clipped_lots
        for i_l, l in enumerate(lots):
            l["id"] = i_l + 1
    print(f"[V6] rotatorias={len(roundabouts)}")

    # ---- auditoria: lotes a <=25 m de alguma via derivada do mosaico
    simg = Image.new("L", (GN, GN), 0)
    sd = ImageDraw.Draw(simg)
    for pts, w, *_r in final_streets + roundabout_streets:
        for i in range(len(pts) - 1):
            sd.line([(pts[i][0] / GS, pts[i][1] / GS), (pts[i + 1][0] / GS, pts[i + 1][1] / GS)],
                    fill=1, width=max(1, int(round(w / GS))))
    street_mask = np.asarray(simg) > 0
    dist_to_street = ndimage.distance_transform_edt(~street_mask) * GS
    served = 0
    for l in lots:
        cx, cy = l["_centro"]
        ix = min(GN - 1, max(0, int(cx // GS))); iy = min(GN - 1, max(0, int(cy // GS)))
        if dist_to_street[iy, ix] <= 25:
            served += 1
    print(f"[V6] lotes servidos (<=25 m de rua): {served}/{len(lots)}")

    round_metrics = [{"rodada": 0, "nome": "vias_arteriais_derivadas", "n": len(arterials), "km": round(art_km, 1)},
                     {"rodada": 1, "nome": "mosaico_territorios", "territorios": len(territories),
                      "quarteiroes": len(all_blocks), "pracas": len(parks),
                      "cobertura_media": round(sum(s["cobertura"] for s in terr_stats) / max(1, len(terr_stats)), 3)},
                     {"rodada": 2, "nome": "ruas_locais", "n": len(local_streets), "km": round(local_km, 1),
                      "lotes_servidos": f"{served}/{len(lots)}"},
                     {"rodada": 3, "nome": "rotatorias", "n": len(roundabouts),
                      "pontes": bridges_final},
                     {"rodada": 4, "nome": "pontes_tipo_ponte", "n": len(bridge_streets),
                      "km": round(_km(bridge_streets), 1)}]
    # UPD-123d: resolucao global de sobreposicao ENTRE LOTES (mesma regra dos
    # quarteiroes): lotes maiores vencem; perdedor e recortado pela uniao dos
    # vencedores; resto <80 m2 e descartado. Garante zero sobreposicao no artefato
    # independente da fonte (perimetrais de frentes vizinhas em canto de bloco).
    _lot_polys = []
    for l in lots:
        try:
            _pp_l = Polygon(l["poligono"])
        except Exception:
            _pp_l = Polygon()
        if not _pp_l.is_valid and not _pp_l.is_empty:
            _pl_l = [q for q in as_polys(_pp_l.buffer(0)) if q.area >= 1.0]
            _pp_l = max(_pl_l, key=lambda q: q.area) if _pl_l else Polygon()
        _lot_polys.append(_pp_l)
    _grid_lot = {}
    def _cells_of(_b):
        return [(_gx, _gy) for _gx in range(int(_b[0] // 100), int(_b[2] // 100) + 1)
                for _gy in range(int(_b[1] // 100), int(_b[3] // 100) + 1)]
    def _grid_add_lot(_ki, _poly_k):
        _x0, _y0, _x1, _y1 = _poly_k.bounds
        for _gx in range(int(_x0 // 100), int(_x1 // 100) + 1):
            for _gy in range(int(_y0 // 100), int(_y1 // 100) + 1):
                _grid_lot.setdefault((_gx, _gy), []).append(_ki)
    _kept_polys_l = []
    _new_lots_l = {}
    _dropped_l = 0
    for _li in sorted(range(len(lots)), key=lambda i: -_lot_polys[i].area):
        _pl_l = _lot_polys[_li]
        if _pl_l.is_empty or _pl_l.area < 1.0:
            _dropped_l += 1
            continue
        _cand_k = set()
        for _cell_l in _cells_of(_pl_l.bounds):
            _cand_k.update(_grid_lot.get(_cell_l, []))
        for _ki in _cand_k:
            _kp_l = _kept_polys_l[_ki]
            if _pl_l.intersects(_kp_l):
                try:
                    _pl_l = _pl_l.difference(_kp_l.buffer(0.2))
                except Exception:
                    _pl_l = _pl_l.buffer(0).difference(_kp_l.buffer(0.2))
                if _pl_l.is_empty:
                    break
        _parts_l = [q for q in as_polys(_pl_l) if q.area >= 80.0]
        if not _parts_l:
            _dropped_l += 1
            continue
        _pl_l = max(_parts_l, key=lambda q: q.area)
        if not _pl_l.is_valid:
            _pl2_l = [q for q in as_polys(_pl_l.buffer(0)) if q.area >= 80.0]
            if not _pl2_l:
                _dropped_l += 1
                continue
            _pl_l = max(_pl2_l, key=lambda q: q.area)
        _orig_l = lots[_li]
        _nd_l = lot_dict(_pl_l, _orig_l["uso"], _orig_l["id"], _orig_l["macro"], _orig_l.get("poi_anchor"))
        for _key_l in ("programa", "centro_snap_m"):
            if _key_l in _orig_l:
                _nd_l[_key_l] = _orig_l[_key_l]
        if "edificios" in _orig_l:
            _pads_l = [_pad for _pad in _orig_l["edificios"] if _pl_l.contains(Polygon(_pad).centroid)]
            if _pads_l:
                _nd_l["edificios"] = _pads_l
        _nd_l["_poly"] = _pl_l
        _new_lots_l[_li] = _nd_l
        _grid_add_lot(len(_kept_polys_l), _pl_l)
        _kept_polys_l.append(_pl_l)
    lots = [_new_lots_l[_li] for _li in range(len(lots)) if _li in _new_lots_l]
    for _ii_l, _ll_l in enumerate(lots):
        _ll_l["id"] = _ii_l + 1
    print(f"[V8] resolucao de sobreposicao entre lotes: mantidos={len(lots)} descartados={_dropped_l}")
    # UPD-123b: sanitiza poligono de lote invalido (auto-intersecao de tangencia
    # no recorte) — buffer(0) devolve o(s) lobo(s) como poligono valido; o maior
    # lobo vira o poligono do lote (sem lobo = sem area, mantem o original).
    _n_sanit = 0
    for l in lots:
        try:
            _pl = Polygon(l["poligono"])
        except Exception:
            continue
        if _pl.is_valid or _pl.is_empty:
            continue
        _parts_s = [q for q in as_polys(_pl.buffer(0)) if q.area >= 1.0]
        if not _parts_s:
            continue
        _pl = max(_parts_s, key=lambda q: q.area)
        if not _pl.is_valid:
            _parts_s = [q for q in as_polys(_pl.buffer(0)) if q.area >= 1.0]
            if not _parts_s:
                continue
            _pl = max(_parts_s, key=lambda q: q.area)
        l["poligono"] = [[round(x, 2), round(y, 2)] for x, y, *_ in _pl.exterior.coords[:-1]]
        _n_sanit += 1
    if _n_sanit:
        print(f"[V8] lotes sanitizados (poligono invalido corrigido): {_n_sanit}")
    streets_by_round = [arterials, local_streets, roundabout_streets, bridge_streets]
    write_cells_v6(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics, water_union=_water_src)
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    print(f"[V6] FINAL celulas={len(glob_cells())} lotes={len(lots)} anchors={len(claimed)}/33 SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")
    make_preview(territories, all_blocks, lots, arterials, local_streets, anchor_pts, river_zone, roundabouts, minors=minor_streams, bridges=bridge_streets, zones=zones, frontage_pts=_frontage_pts, water_union=_water_src)


def glob_cells():
    return glob.glob(os.path.join(OUT_DIR, "cells", "*.json"))


def write_cells_v6(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics, water_union=None):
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
        entry(cx, cy)["lotes"].append({k: v for k, v in lot.items() if not k.startswith("_")})
    total_km = 0.0
    _water_prep = None
    if water_union is not None and not water_union.is_empty:
        from shapely.prepared import prep as _prep_water
        _water_prep = _prep_water(water_union)
    for r_i, sts in enumerate(streets_by_round):
        classe = "asfalto_novo" if r_i == 0 else "ponte" if r_i == 3 else "asfalto_gasto"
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
                        # UPD-128: ponte por GEOMETRIA — segmento sobre a agua
                        # e classe ponte, venha da rodada que vier.
                        _classe_seg = classe
                        if _water_prep is not None and _water_prep.intersects(LineString(seg)):
                            _classe_seg = "ponte"
                        entry(cx, cy)["ruas"].append({"classe": _classe_seg, "largura": round(float(width), 1), "pts": [list(seg[0]), list(seg[1])]})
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
    index = {"versao": 8, "gerador": "tools/gen_tapera_world.py", "seed": seed, "recorte_m": list(CROP_BOX),
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": anchored,
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km_total": round(total_km, 1), "rodadas": round_metrics}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))


def make_preview(territories, blocks, lots, backbone, local_streets, anchor_pts, river_zone=None, roundabouts=(), minors=(), bridges=(), zones=None, frontage_pts=(), water_union=None):
    S = 1600
    span = max(CROP_BOX[2] - CROP_BOX[0], CROP_BOX[3] - CROP_BOX[1]) or WORLD
    sc = S / span
    ox0, oy0 = CROP_BOX[0], CROP_BOX[1]
    def T(x, y):
        return ((x - ox0) * sc, (y - oy0) * sc)
    img = Image.new("RGB", (S, S), (22, 26, 22))
    d = ImageDraw.Draw(img, "RGBA")
    # UPD-128: macro MAT em verde bem escuro (mata canonica sem lotes/vias)
    if zones:
        for (_mbx, _mby), _mcode in zones.items():
            if _mcode == "MAT":
                _x0, _y0 = T(_mbx * 250, _mby * 250); _x1, _y1 = T((_mbx + 1) * 250, (_mby + 1) * 250)
                d.rectangle([_x0, _y0, _x1, _y1], fill=(13, 51, 27, 255))
    uso_c = {"residencial": (150, 150, 140), "comercial": (232, 165, 90), "hospedagem": (140, 210, 175),
             "transporte": (120, 165, 255), "civico": (215, 190, 130), "condominio": (205, 130, 235),
             "parque": (120, 220, 150), "institucional": (235, 205, 170)}
    if river_zone is not None:
        for gp in as_polys(river_zone):
            d.polygon([T(x, y) for x, y in gp.exterior.coords], fill=(70, 130, 200, 130))
    for bl in blocks:
        d.polygon([T(x, y) for x, y in bl["poly"].exterior.coords], fill=(90, 95, 85, 90), outline=(200, 200, 190, 130), width=1)
    halo = {id(l): l for l in lots}
    for l in lots:
        pts = [T(x, y) for x, y in l["poligono"]]
        col = uso_c.get(l["uso"], (160, 160, 160))
        d.polygon(pts, fill=col + (70,), outline=col + (150,), width=1)
        for pad in l.get("edificios", []):
            d.polygon([T(x, y) for x, y in pad], fill=(255, 120, 60, 220), outline=(255, 230, 180, 255), width=1)
    for _fx, _fy in frontage_pts:
        _pxf, _pyf = T(_fx, _fy)
        d.ellipse([_pxf - 1, _pyf - 1, _pxf + 1, _pyf + 1], fill=(255, 255, 255, 255))
    for st in minors:
        pts = st.get("pts", []) if isinstance(st, dict) else []
        if len(pts) >= 2:
            d.line([T(x, y) for x, y in pts], fill=(110, 190, 255, 230), width=2)
    # UPD-127/128: legenda do preview — ruela/beco rosa (<14 m), rua laranja
    # (>=14 m), avenida vermelha (arterial), ponte ROXA por geometria
    # (segmento sobre a agua, de qualquer lista).
    _wprep_pv = None
    if water_union is not None and not water_union.is_empty:
        from shapely.prepared import prep as _prep_pv
        _wprep_pv = _prep_pv(water_union)
    def _draw_street_pv(_pts, _col, _wid):
        for _i_pv in range(len(_pts) - 1):
            _seg_pv = [_pts[_i_pv], _pts[_i_pv + 1]]
            if _wprep_pv is not None and _wprep_pv.intersects(LineString(_seg_pv)):
                d.line([T(x, y) for x, y in _seg_pv], fill=(170, 90, 255, 255), width=3)
            else:
                d.line([T(x, y) for x, y in _seg_pv], fill=_col, width=_wid)
    for pts, _w in local_streets:
        _col_l = (255, 130, 180, 230) if _w < 14 else (255, 165, 60, 230)
        _draw_street_pv(pts, _col_l, 1 if _w < 14 else 2)
    for pts, _w in bridges:
        d.line([T(x, y) for x, y in pts], fill=(170, 90, 255, 255), width=3)
    for pts, _w in backbone:
        _draw_street_pv(pts, (255, 45, 45, 255), 2)
    for (cxm, cym, r_out, r_in) in roundabouts:
        x0r, y0r = T(cxm - r_out, cym - r_out); x1r, y1r = T(cxm + r_out, cym + r_out)
        d.ellipse([x0r, y0r, x1r, y1r], outline=(255, 90, 255, 255), width=3)
        x0i, y0i = T(cxm - r_in, cym - r_in); x1i, y1i = T(cxm + r_in, cym + r_in)
        d.ellipse([x0i, y0i, x1i, y1i], fill=(60, 90, 60, 220))
    for axp, azp, _aid in anchor_pts:
        px, py = T(axp, azp)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 210, 60), outline=(0, 0, 0))
    # UPD-127: anel no centroide do lote atribuido ao ancora — o afastamento
    # ponto amarelo (JSON canonico) x anel (lote) mostra o desvio de snap.
    for l in lots:
        if l.get("poi_anchor") and l.get("_centro"):
            _px2, _py2 = T(l["_centro"][0], l["_centro"][1])
            d.ellipse([_px2 - 7, _py2 - 7, _px2 + 7, _py2 + 7], outline=(255, 255, 255, 255), width=2)
    d.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    d.text((12, 9), f"WORLD V8 SPIKE NW — {len(territories)} territorios, {len(blocks)} quarteiroes, {len(lots)} lotes (laranja=predios condominio, azul=corgos)", fill=(235, 225, 200))
    img.save(os.path.join(OUT_DIR, "preview_world_v8_nw.png"))
    print("[V8] preview=data/world_v8_spike/preview_world_v8_nw.png")


if __name__ == "__main__":
    main()
