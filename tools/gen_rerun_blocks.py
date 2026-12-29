#!/usr/bin/env python3
"""Rerun R3 (ordem corrigida [UPD-343]): divisao em quarteiroes e lotes.

Sequencia correta do rerun (pixel por ultimo): relevo -> hidro -> enxame ->
avenidas -> TERRITORIOS/QUARTEIROES/LOTES -> plataformas -> nomeacao ->
tipos/POI/validacao/promocao -> pintura raster 1m + camadas (ultima etapa).
O raster 1m do UPD-342 foi prematuro: fica como experimento superado e sera
regenerado no fim, consumindo o candidato final.

Metodo (deterministico, sem RNG): extrai as avenidas p80 do campo R2 como no
UPD-341; o solo urbanizavel (oeste, fora de agua/corredor de avenida) vira
territorios (componentes conexos) — cada territorio e um "distrito" do
esboco do Mestre: dentro dele, linhas retas em grelha (duas familias
ortogonais) desenham os quarteiroes, e cada quarteirao e dividido em lotes.
A direcao da grelha VARIA por distrito: e a direcao dominante das avenidas
que bordam aquele distrito (fallback: direcao principal/PCA do territorio) —
distritos de rumo diferente recebem grelhas horizontais/verticais ou
diagonais diferentes entre si. Os poligonos de "proibicao" do enxame sao
virtuais de modelagem ([UPD-129]: removidos na extracao, viram void
preenchivel) — permanecem fora da extracao de avenidas, mas NAO excluem terra
nem aparecem na divisao ([UPD-343], ordem do Mestre). Em cada territorio
planta-se uma grade rodada pela direcao principal (PCA) do territorio:
quadricula de 83x67 m = quarteirao 70x54 m + rua de 13 m entre quarteiroes
(recuo de meia-rua; a fileira encostada no corredor de avenida herda a frente
para a avenida). Lotes por quarteirao: faixas de frente de 22 m de profundidade
segmentadas em testadas de ~12 m nas 4 bordas + miolo (remainder) como lote de
fundo. Nada e plantado em agua ou no leste.

Saida: data/rerun_blocks/{blocks_lots.json, stats.json} +
evidencias/rerun_blocks/preview_blocks_lots.png (mapa completo | recorte).
Coordenadas de saida em metros canonicos (x leste, y norte do sul).
Uso: python tools/gen_rerun_blocks.py [--percentile 80 --seed 20261228]
"""
import argparse, json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_tapera_world as gw  # noqa: E402
from gen_swarm_rerun import gen_obstacles, CELL  # noqa: E402

PITCH_U, BLOCK_U = 83.0, 70.0
PITCH_V, BLOCK_V = 67.0, 54.0
STREET = 13.0
LOT_DEPTH, LOT_FRONT = 22.0, 12.0
MIN_BLOCK_M2, MIN_LOT_M2 = 1200.0, 60.0


def cell_faces(mask):
    """Faces dos quadrados de celula da mascara (coords u,v em metros):
    arestas de fronteira entre celula land e nao-land -> polygonize.
    (Contorno por centros de pixel do cv2 colapsa em formas complexas —
    medido no debug do UPD-343.)"""
    from shapely.ops import polygonize
    from shapely.geometry import LineString
    segs = []
    ys, xs = np.nonzero(mask)
    Hh, W = mask.shape
    landset = set(zip(xs.tolist(), ys.tolist()))
    for x, y in zip(xs.tolist(), ys.tolist()):
        x0, y0 = x * CELL, y * CELL
        if (x, y - 1) not in landset:
            segs.append(((x0, y0), (x0 + CELL, y0)))
        if (x, y + 1) not in landset:
            segs.append(((x0, y0 + CELL), (x0 + CELL, y0 + CELL)))
        if (x - 1, y) not in landset:
            segs.append(((x0, y0), (x0, y0 + CELL)))
        if (x + 1, y) not in landset:
            segs.append(((x0 + CELL, y0), (x0 + CELL, y0 + CELL)))
    lines = [LineString([a, b]) for a, b in segs]
    return [p for p in polygonize(lines) if p.area > 0]


def _rep_cell(poly, shape):
    rp = poly.representative_point()
    iy = min(shape[0] - 1, max(0, int(rp.y // CELL)))
    ix = min(shape[1] - 1, max(0, int(rp.x // CELL)))
    return iy, ix


def mask_union(mask):
    faces = cell_faces(mask)
    sel = [f for f in faces if mask[_rep_cell(f, mask.shape)]]
    return unary_union(sel) if sel else Polygon()


def segments(total, target):
    n = max(1, int(round(total / target)))
    return [total / n] * n


def canon_pts(poly, size_m):
    """Exterior em metros canonicos (x, y do sul), arredondado a 2 casas
    (1 casa criava auto-intersecoes e estouros de borda no poligono — UPD-343)."""
    if not poly.is_valid:
        poly = poly.buffer(0)
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda q: q.area)
    ext = list(poly.exterior.coords)[:-1]
    pts = [[round(float(x), 2), round(float(size_m - y), 2)] for x, y in ext]
    pg = Polygon(pts)
    if not pg.is_valid:  # saneamento pos-arredondamento (lascas de borda)
        pg = pg.buffer(0)
        if pg.geom_type == "MultiPolygon":
            pg = max(pg.geoms, key=lambda q: q.area)
        if not pg.is_empty and pg.geom_type == "Polygon":
            pts = [[round(float(x), 2), round(float(y), 2)] for x, y in list(pg.exterior.coords)[:-1]]
    return pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "terrain_tapera_agua.npy"))
    ap.add_argument("--pheromone", default=os.path.join(ROOT, "data", "swarm_rerun", "pheromone.npy"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "rerun_blocks"))
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--percentile", type=float, default=80.0)
    ap.add_argument("--x-max", type=float, default=2500.0)
    ap.add_argument("--obstacles", type=int, default=96)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    pher = np.load(args.pheromone).astype(np.float32)
    Hh, W = H.shape
    size_m = W * CELL
    gy, gx = np.gradient(H, CELL)
    grade = np.hypot(gx, gy)
    edtd = ndimage.distance_transform_edt(water)
    width_m = np.where(water, np.maximum(0.0, (2.0 * edtd - 1.0) * CELL), 0.0)
    wide_water = water & (width_m > CELL)
    water_block = water & (width_m > 25.0)

    dom_mask = (np.arange(W)[None, :] * CELL < args.x_max) & (grade <= 0.28) & ~wide_water
    ys_d, xs_d = np.nonzero(dom_mask)
    obstacles = gen_obstacles(random.Random(args.seed), args.obstacles,
                              list(zip(xs_d.tolist(), ys_d.tolist())), wide_water,
                              args.x_max, size_m)
    assert len(obstacles) == args.obstacles
    _img = Image.new("L", (W, Hh), 0); _dr = ImageDraw.Draw(_img)
    for _ob in obstacles:
        _dr.polygon([(x / CELL, y / CELL) for x, y in _ob.exterior.coords], fill=1)
    obs_mask = np.asarray(_img) > 0

    field = ndimage.gaussian_filter(pher, 0.8)
    thr = float(np.percentile(field[field > 0], args.percentile))
    mask = (field >= thr) & ~wide_water & ~obs_mask & ~water_block
    mask[:, int(args.x_max // CELL):] = False
    lab, nn = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
    if nn:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        mask = sizes[lab] >= 40
    skel = gw.prune_spurs(gw.thin_zhang_suen(mask), max_cells=12)
    dgrid = ndimage.distance_transform_edt(mask)
    edges = gw.build_street_graph(skel, CELL, dgrid, np.zeros_like(mask))

    # corredor de avenida (10 m) p/ separar territorios
    img_rd = Image.new("L", (W, Hh), 0); dr_r = ImageDraw.Draw(img_rd)
    for e in edges:
        wtot = max(1, int(round(float(np.clip(e[1] if len(e) > 1 else 12.0, 8.0, 22.0)) / CELL)))
        pts = [(float(u) / CELL, float(v) / CELL) for u, v in e[0]]
        if len(pts) >= 2:
            dr_r.line(pts, fill=1, width=wtot, joint="curve")
    road_mask = np.asarray(img_rd) > 0

    # declive NAO filtra territorio (e custo de plataforma na R4, nao criterio de divisao)
    land = (np.arange(W)[None, :] * CELL < args.x_max) & ~water & ~road_mask
    lab_t, n_t = ndimage.label(land, structure=np.ones((3, 3), dtype=int))
    terr_sizes = np.bincount(lab_t.ravel()); terr_sizes[0] = 0
    _terr_faces = {}
    for _f in cell_faces(land):
        _iy, _ix = _rep_cell(_f, land.shape)
        _tid = int(lab_t[_iy, _ix])
        if _tid > 0:
            _terr_faces.setdefault(_tid, []).append(_f)
    terr_polys = {t: unary_union(fs) for t, fs in _terr_faces.items()}
    water_poly = mask_union(water)

    # segmentos das avenidas (p/ direcao dominante por distrito)
    avenue_segs = []
    for _e in edges:
        _pts = _e[0]
        for _i in range(len(_pts) - 1):
            _dx = float(_pts[_i + 1][0] - _pts[_i][0]); _dy = float(_pts[_i + 1][1] - _pts[_i][1])
            _L = math.hypot(_dx, _dy)
            if _L > 0:
                avenue_segs.append((float(_pts[_i][0]), float(_pts[_i][1]),
                                    float(_pts[_i + 1][0]), float(_pts[_i + 1][1]),
                                    _L, math.atan2(_dy, _dx) % math.pi))

    blocks_raw = []  # (poly array-coords, rect_local, theta, origin)
    territ_stats = []
    for tid in range(1, n_t + 1):
        if terr_sizes[tid] * CELL * CELL < 4000:
            continue
        ys, xs = np.nonzero(lab_t == tid)
        pts = np.column_stack([xs * CELL, ys * CELL]).astype(np.float64)
        cen = pts.mean(axis=0)
        cov = np.cov((pts - cen).T)
        evals, evecs = np.linalg.eigh(cov)
        axis_u = evecs[:, int(np.argmax(evals))]
        if axis_u[0] < 0 or (axis_u[0] == 0 and axis_u[1] < 0):
            axis_u = -axis_u
        theta = math.atan2(float(axis_u[1]), float(axis_u[0])) % math.pi
        # direcao dominante das avenidas no entorno do distrito (esboco do Mestre):
        # histograma ponderado por comprimento, bins de 5 graus em [0, pi)
        _mnx, _mny = pts.min(axis=0) - 60.0; _mxx, _mxy = pts.max(axis=0) + 60.0
        _hist = np.zeros(36)
        for (ax_, ay_, bx_, by_, _L, _ang) in avenue_segs:
            if _mnx <= (ax_ + bx_) / 2 <= _mxx and _mny <= (ay_ + by_) / 2 <= _mxy:
                _hist[min(35, int(_ang / math.pi * 36))] += _L
        if _hist.max() > 0:
            theta = (int(np.argmax(_hist)) + 0.5) * math.pi / 36.0
        terr_poly = terr_polys.get(tid, Polygon())
        terr_poly = terr_poly.difference(water_poly.buffer(2.0))
        if terr_poly.is_empty or terr_poly.area < 4000:
            continue
        # frame local: gira -theta em torno do centroide
        local = affinity.rotate(terr_poly, -math.degrees(theta), origin=tuple(cen))
        minx, miny, maxx, maxy = local.bounds
        iu0 = math.floor(minx / PITCH_U); iu1 = math.ceil(maxx / PITCH_U)
        iv0 = math.floor(miny / PITCH_V); iv1 = math.ceil(maxy / PITCH_V)
        made = 0
        for iu in range(iu0, iu1 + 1):
            for iv in range(iv0, iv1 + 1):
                cx = iu * PITCH_U + PITCH_U / 2.0; cy = iv * PITCH_V + PITCH_V / 2.0
                rect = Polygon([(cx - BLOCK_U / 2, cy - BLOCK_V / 2),
                                (cx + BLOCK_U / 2, cy - BLOCK_V / 2),
                                (cx + BLOCK_U / 2, cy + BLOCK_V / 2),
                                (cx - BLOCK_U / 2, cy + BLOCK_V / 2)])
                inter = rect.intersection(local)
                if inter.is_empty or inter.area < MIN_BLOCK_M2:
                    continue
                if inter.geom_type == "MultiPolygon":
                    inter = max(inter.geoms, key=lambda g: g.area)
                if inter.area < 0.5 * BLOCK_U * BLOCK_V:
                    continue
                world = affinity.rotate(inter, math.degrees(theta), origin=tuple(cen))
                if world.is_empty or world.area < MIN_BLOCK_M2:
                    continue
                if world.geom_type == "MultiPolygon":
                    world = max(world.geoms, key=lambda g: g.area)
                blocks_raw.append((world, rect, theta, tuple(cen)))
                made += 1
        territ_stats.append({"territorio_celulas": int(terr_sizes[tid]),
                            "area_m2": int(terr_sizes[tid] * CELL * CELL), "quarteiroes": made,
                            "theta_grau": round(math.degrees(theta) % 180.0, 1)})

    # ordena por centroide (linha norte->sul, depois leste) e nomeia
    blocks_raw.sort(key=lambda b: (round(b[0].centroid.y, 1), round(b[0].centroid.x, 1)))
    blocks_out, lots_out = [], []
    unassigned_m2 = 0.0
    for bi, (bpoly, rect, theta, cen) in enumerate(blocks_raw, start=1):
        # lotes no frame local do retangulo plantado
        rx0, ry0, rx1, ry1 = rect.bounds
        local_block = affinity.rotate(bpoly, -math.degrees(theta), origin=cen)
        lot_polys = []  # (poly_local, frente_m ou None)
        used = Polygon()
        # faixas inferior/superior (testada ao longo de x)
        for (ya, yb) in ((ry0, ry0 + LOT_DEPTH), (ry1 - LOT_DEPTH, ry1)):
            xx = rx0
            for seg in segments(rx1 - rx0, LOT_FRONT):
                cell = Polygon([(xx, ya), (xx + seg, ya), (xx + seg, yb), (xx, yb)])
                g = cell.intersection(local_block).difference(used)
                if not g.is_empty and g.area >= MIN_LOT_M2:
                    if g.geom_type == "MultiPolygon":
                        g = max(g.geoms, key=lambda q: q.area)
                    lot_polys.append((g, round(seg, 1))); used = used.union(g)
                xx += seg
        # faixas laterais (entre as faixas horizontais)
        for (xa, xb) in ((rx0, rx0 + LOT_DEPTH), (rx1 - LOT_DEPTH, rx1)):
            yy = ry0 + LOT_DEPTH
            for seg in segments((ry1 - ry0) - 2 * LOT_DEPTH, LOT_FRONT):
                cell = Polygon([(xa, yy), (xb, yy), (xb, yy + seg), (xa, yy + seg)])
                g = cell.intersection(local_block).difference(used)
                if not g.is_empty and g.area >= MIN_LOT_M2:
                    if g.geom_type == "MultiPolygon":
                        g = max(g.geoms, key=lambda q: q.area)
                    lot_polys.append((g, round(seg, 1))); used = used.union(g)
                yy += seg
        rest = local_block.difference(used)
        if not rest.is_empty and rest.area >= MIN_LOT_M2:
            parts = list(rest.geoms) if rest.geom_type == "MultiPolygon" else [rest]
            core = max(parts, key=lambda q: q.area)
            lot_polys.append((core, None))
            unassigned_m2 += float(rest.area - core.area)
        blocks_out.append({"id": bi, "pts": canon_pts(bpoly, size_m),
                           "area_m2": round(float(bpoly.area), 1),
                           "centroide": [round(float(bpoly.centroid.x), 1),
                                         round(float(size_m - bpoly.centroid.y), 1)]})
        for li, (lp, front) in enumerate(lot_polys, start=1):
            wp = affinity.rotate(lp, math.degrees(theta), origin=cen)
            if not wp.is_valid:
                wp = wp.buffer(0)
            if wp.geom_type == "MultiPolygon":
                wp = max(wp.geoms, key=lambda q: q.area)
            if wp.is_empty or wp.area < MIN_LOT_M2:
                continue
            lots_out.append({"id": f"B{bi:04d}-L{li:02d}", "quarteirao": bi,
                             "pts": canon_pts(wp, size_m), "area_m2": round(float(wp.area), 1),
                             "frente_m": front,
                             "centroide": [round(float(wp.centroid.x), 1),
                                           round(float(size_m - wp.centroid.y), 1)]})

    with open(os.path.join(args.out, "blocks_lots.json"), "w", encoding="utf-8") as fp:
        json.dump({"quarteiroes": blocks_out, "lotes": lots_out}, fp, ensure_ascii=False)
    stats = {
        "passo": "rerun R3 corrigido [UPD-343] — quarteiroes e lotes (pixel vem depois de tudo)",
        "ordem_correta": ["R0 relevo", "R1 hidro", "R2 enxame/avenidas",
                          "R3 quarteiroes/lotes", "R4 plataformas", "R5 nomeacao",
                          "R6 tipos/POI/validacao/promocao", "R7 pintura raster 1m + camadas"],
        "seed": args.seed, "percentile_extracao": args.percentile, "thr_extracao": round(thr, 3),
        "convencao_arrays": "linha 0 = NORTE nas mascaras; saida em metros canonicos (x leste, y norte do sul)",
        "parametros": {"pitch_m": [PITCH_U, PITCH_V], "quarteirao_m": [BLOCK_U, BLOCK_V],
                       "rua_entre_quarteiroes_m": STREET, "lote_profundidade_m": LOT_DEPTH,
                       "lote_testada_alvo_m": LOT_FRONT, "area_min_quarteirao_m2": MIN_BLOCK_M2,
                       "area_min_lote_m2": MIN_LOT_M2},
        "territorios": len(territ_stats), "territorios_detalhe": territ_stats,
        "quarteiroes": len(blocks_out), "lotes": len(lots_out),
        "lotes_com_frente": int(sum(1 for l in lots_out if l["frente_m"])),
        "lotes_miolo": int(sum(1 for l in lots_out if not l["frente_m"])),
        "area_quarteiroes_ha": round(sum(b["area_m2"] for b in blocks_out) / 10000.0, 1),
        "area_lotes_ha": round(sum(l["area_m2"] for l in lots_out) / 10000.0, 1),
        "residuo_nao_atribuido_m2": round(unassigned_m2, 1),
        "obstaculos_enxame": {"n": len(obstacles),
                              "area_ha": round(sum(p.area for p in obstacles) / 10000.0, 1),
                              "regra": "virtuais de modelagem [UPD-129/343]: fora da extracao de avenidas, REMOVIDOS na divisao (void preenchivel); nao excluem lotes"},
        "nota": "miolo = lote de fundo por quarteirao (sem testada propria); raster UPD-342 superado, pintura final e R7",
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)

    # ---- preview: mapa completo (esq.) | recorte no maior territorio (dir.) ----
    def draw_panel(panel, ox, oy, sc):
        dr = ImageDraw.Draw(panel, "RGBA")
        hn = ((H - H.min()) / max(1e-6, (H.max() - H.min())) * 255)
        step = max(1, int(10 * sc)) if sc < 1 else 1
        for iy in range(0, Hh, step):
            for ix in range(0, W, step):
                if not (0 <= (ix * CELL - ox) * sc < panel.width and 0 <= (iy * CELL - oy) * sc < panel.height):
                    continue
                v = int(hn[iy, ix])
                x0, y0 = (ix * CELL - ox) * sc, (iy * CELL - oy) * sc
                s = max(1.0, CELL * sc)
                dr.rectangle([x0, y0, x0 + s, y0 + s], fill=(52 + v // 4, 66 + v // 4, 52 + v // 5))
        for iy in range(0, Hh, step):
            for ix in range(0, W, step):
                if water[iy, ix]:
                    x0, y0 = (ix * CELL - ox) * sc, (iy * CELL - oy) * sc
                    s = max(1.0, CELL * sc)
                    dr.rectangle([x0, y0, x0 + s, y0 + s], fill=(70, 130, 200, 170))
        def T(p):
            return ((p[0] - ox) * sc, (p[1] - oy) * sc)
        for e in edges:
            dr.line([T((u, v)) for u, v in e[0]], fill=(255, 45, 45, 255),
                    width=max(1, int(2.2 * sc)))
        for b in blocks_out:
            pts = [(float(x) - 0, float(size_m - y)) for x, y in b["pts"]]
            dr.polygon([T(p) for p in pts], outline=(240, 240, 240, 255),
                       width=max(1, int(1.6 * sc)))
        for l in lots_out:
            pts = [(float(x), float(size_m - y)) for x, y in l["pts"]]
            dr.polygon([T(p) for p in pts], outline=(255, 215, 90, 160),
                       width=max(1, int(0.8 * sc)))

    S = 1500
    full = Image.new("RGB", (S, S), (18, 22, 18))
    draw_panel(full, 0.0, 0.0, S / size_m)
    # recorte: centroide do territorio de maior area
    big = max(territ_stats, key=lambda t: t["area_m2"]) if territ_stats else None
    crop = Image.new("RGB", (S, S), (18, 22, 18))
    if blocks_out:
        bc = max(blocks_out, key=lambda b: b["area_m2"])
        cxm, cym = bc["centroide"][0], size_m - bc["centroide"][1]
        win = 900.0
        ox = min(max(cxm - win / 2, 0.0), size_m - win); oy = min(max(cym - win / 2, 0.0), size_m - win)
        draw_panel(crop, ox, oy, S / win)
        crop_txt = f"RECORTE 900m em torno do maior quarteirao (B{bc['id']}) — branco=quarteirao amarelo=lote"
    else:
        crop_txt = "sem quarteiroes"
    comp = Image.new("RGB", (3000, 1540), (12, 14, 16))
    comp.paste(full, (0, 40)); comp.paste(crop, (1500, 40))
    dr_c = ImageDraw.Draw(comp)
    dr_c.text((12, 12), f"R3 CORRIGIDO [UPD-343] — {len(blocks_out)} quarteiroes / {len(lots_out)} lotes | vermelho=avenida azul=agua branco=quarteirao amarelo=lote (poligonos virtuais do enxame removidos)",
              fill=(235, 225, 200))
    dr_c.text((1512, 12), crop_txt, fill=(235, 225, 200))
    dr_c.line([(1500, 0), (1500, 1540)], fill=(255, 255, 255), width=3)
    ev = os.path.join(ROOT, "evidencias", "rerun_blocks")
    os.makedirs(ev, exist_ok=True)
    out_png = os.path.join(ev, "preview_blocks_lots.png")
    comp.save(out_png)
    print(json.dumps({k: stats[k] for k in ("territorios", "quarteiroes", "lotes",
                                             "lotes_com_frente", "lotes_miolo", "area_quarteiroes_ha",
                                             "area_lotes_ha", "residuo_nao_atribuido_m2")}, ensure_ascii=False))
    print(f"[R3B] preview={out_png}")


if __name__ == "__main__":
    main()
