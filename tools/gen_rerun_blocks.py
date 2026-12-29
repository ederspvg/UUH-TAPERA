#!/usr/bin/env python3
"""Rerun R3 (ordem corrigida [UPD-343]): divisao em quarteiroes e lotes.

Sequencia correta do rerun (pixel por ultimo): relevo -> hidro -> enxame ->
avenidas -> TERRITORIOS/QUARTEIROES/LOTES -> plataformas -> nomeacao ->
tipos/POI/validacao/promocao -> pintura raster 1m + camadas (ultima etapa).
O raster 1m do UPD-342 foi prematuro: fica como experimento superado e sera
regenerado no fim, consumindo o candidato final.

Metodo (deterministico, sem RNG — hash por subdistrito): extrai as avenidas
p80 do campo R2 como no UPD-341. Regras [UPD-344] (ordem do Mestre):
  - DECLIVE decide: solo loteavel so com declive suavizado <=0,28; 0,28-0,50
    vira mata urbana (parque/reserva/baldio); >0,50 reserva de serra.
    Altitude NAO exclui (planaltos planos loteiam).
  - MARGEM CILIAR sem quarteiroes: lago 300 m, rio 30 m, corrego 15 m.
  - Os poligonos de "proibicao" do enxame sao temporarios ([UPD-129/343]):
    fora da extracao de avenidas, removidos aqui (void preenchivel).
Territorios loteaveis sao recortados em subdistritos de 500 m; em cada um,
linhas retas em grelha desenham os quarteiroes (rua de 13 m entre eles) com
RUMO VARIADO: rumo dominante local das avenidas desviado por hash
deterministico (paleta de 22,5 graus) e pitch variado por subdistrito.
Lotes por quarteirao: duas fileiras (frente/fundos) na linha central ([UPD-349]). Mata/margens
saem como poligonos de zoneamento em blocks_lots.json (zonas_mata).
Nada e plantado em agua, margem, encosta ou no leste. Sem lote no miolo
([UPD-345/349]): fileiras se encontrando no meio (sem miolo). As linhas retas da
grelha viram ruas desenhadas (dado ruas_retas + preview).

Saida: data/rerun_blocks/{blocks_lots.json, stats.json} +
evidencias/rerun_blocks/preview_blocks_lots.png (mapa completo | recorte).
Coordenadas de saida em metros canonicos (x leste, y norte do sul).
Uso: python tools/gen_rerun_blocks.py [--percentile 80 --seed 20261228]
"""
import argparse, hashlib, json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_tapera_world as gw  # noqa: E402
from gen_swarm_rerun import gen_obstacles, CELL  # noqa: E402

PITCH_U, BLOCK_U = 83.0, 70.0
PITCH_V, BLOCK_V = 67.0, 54.0
STREET = 13.0
SLOPE_LOT, SLOPE_FOREST_MAX = 0.28, 0.50
MARGIN_LAKE, MARGIN_RIVER, MARGIN_STREAM = 300.0, 30.0, 15.0
SUBDISTRICT_M = 500.0
PITCHES = [(83.0, 67.0), (95.0, 75.0), (75.0, 60.0), (105.0, 80.0)]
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
    if poly.geom_type != "Polygon":  # GeometryCollection pos-buffer(0)
        _parts = []
        for _g in getattr(poly, "geoms", []):
            if _g.geom_type == "Polygon":
                _parts.append(_g)
            elif _g.geom_type == "MultiPolygon":
                _parts.extend(list(_g.geoms))
        poly = max(_parts, key=lambda q: q.area)
    ext = list(poly.exterior.coords)[:-1]
    pts = [[round(float(x), 2), round(float(size_m - y), 2)] for x, y in ext]
    for _ in range(3):  # saneamento pos-arredondamento (lascas de borda)
        pg = Polygon(pts)
        if pg.is_valid:
            break
        pg = pg.buffer(0)
        if pg.geom_type == "MultiPolygon":
            pg = max(pg.geoms, key=lambda q: q.area)
        if pg.is_empty or pg.geom_type != "Polygon":
            break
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
    ap.add_argument("--thr-abs", type=float, default=0.7,
                    help="extracao primaria do enxame (aprovada [UPD-341]); [UPD-345] distritos consomem esta, nao o p80")
    ap.add_argument("--x-max", type=float, default=2500.0)
    ap.add_argument("--obstacles", type=int, default=38)
    ap.add_argument("--obstacle-escala", type=float, default=3.366,
                    help="mesma escala do enxame ([UPD-348]) p/ reproduzir as formas temporarias")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    pher = np.load(args.pheromone).astype(np.float32)
    Hh, W = H.shape
    size_m = W * CELL
    gy, gx = np.gradient(H, CELL)
    grade = np.hypot(gx, gy)
    grade_smooth = ndimage.uniform_filter(grade, size=5, mode="nearest")
    edtd = ndimage.distance_transform_edt(water)
    width_m = np.where(water, np.maximum(0.0, (2.0 * edtd - 1.0) * CELL), 0.0)
    wide_water = water & (width_m > CELL)
    water_block = water & (width_m > 25.0)

    dom_mask = (np.arange(W)[None, :] * CELL < args.x_max) & (grade <= 0.28) & ~wide_water
    ys_d, xs_d = np.nonzero(dom_mask)
    obstacles = gen_obstacles(random.Random(args.seed), args.obstacles,
                              list(zip(xs_d.tolist(), ys_d.tolist())), wide_water,
                              args.x_max, size_m, escala=args.obstacle_escala)
    # sem assert de contagem: formas gigantes podem nao fechar a cota de
    # tentativas — a reproducao fiel da seed da o MESMO conjunto do enxame
    _img = Image.new("L", (W, Hh), 0); _dr = ImageDraw.Draw(_img)
    for _ob in obstacles:
        _dr.polygon([(x / CELL, y / CELL) for x, y in _ob.exterior.coords], fill=1)
    obs_mask = np.asarray(_img) > 0

    field = ndimage.gaussian_filter(pher, 0.8)
    thr = float(args.thr_abs)  # extracao primaria aprovada no UPD-341 (nunca o p80 esparso)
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

    # [UPD-344] regras do Mestre: declive decide loteavel x mata; margem ciliar
    # por classe de agua (lago 300 m, rio 30 m, corrego 15 m) sem quarteiroes.
    # Altitude NAO exclui: planalto plano (declive baixo) continua loteavel.
    _yy, _xx = np.ogrid[-3:4, -3:4]
    _disk = (_xx ** 2 + _yy ** 2) <= 9
    _opened = ndimage.binary_opening(water, structure=_disk)
    _labw, _nw = ndimage.label(_opened, structure=np.ones((3, 3), dtype=int))
    _szw = np.bincount(_labw.ravel()); _szw[0] = 0
    lake_bodies = np.isin(_labw, [i for i in range(1, _nw + 1) if _szw[i] >= 100])
    stream_water = water & (width_m <= CELL)
    river_water = water & ~lake_bodies & (width_m > CELL)

    def buffer_mask(m, dist_m):
        return ndimage.distance_transform_edt(~m) * CELL <= dist_m

    margin_lake = buffer_mask(lake_bodies, MARGIN_LAKE) & ~water
    margin_river = buffer_mask(river_water, MARGIN_RIVER) & ~water & ~margin_lake
    margin_stream = buffer_mask(stream_water, MARGIN_STREAM) & ~water & ~margin_lake & ~margin_river
    west = (np.arange(W)[None, :] * CELL < args.x_max)
    any_margin = margin_lake | margin_river | margin_stream
    land = west & (grade_smooth <= SLOPE_LOT) & ~water & ~any_margin & ~road_mask
    mata_rugged = west & ~water & ~any_margin & (grade_smooth > SLOPE_LOT) & (grade_smooth <= SLOPE_FOREST_MAX)
    reserva_serra = west & ~water & ~any_margin & (grade_smooth > SLOPE_FOREST_MAX)
    mata_classes = {"mata_ciliar_lago": margin_lake, "mata_ciliar_rio": margin_river,
                    "mata_ciliar_corrego": margin_stream,
                    "mata_urbana_parque_baldio": mata_rugged, "reserva_serra": reserva_serra}
    class_raster = np.zeros((Hh, W), dtype=np.int32)
    for _ci, _cm in enumerate(mata_classes.values(), start=1):
        class_raster[_cm & west] = _ci
    lab_t, n_t = ndimage.label(land, structure=np.ones((3, 3), dtype=int))
    terr_sizes = np.bincount(lab_t.ravel()); terr_sizes[0] = 0
    _terr_faces = {}
    for _f in cell_faces(land):
        _iy, _ix = _rep_cell(_f, land.shape)
        _tid = int(lab_t[_iy, _ix])
        if _tid > 0:
            _terr_faces.setdefault(_tid, []).append(_f)
    terr_polys = {t: unary_union(fs) for t, fs in _terr_faces.items()}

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
    streets_raw = []  # ruas retas da grelha (LineStrings em coords de array)
    subdist_stats = []

    def _collect_street(_g):
        if _g.is_empty:
            return
        if _g.geom_type == "LineString":
            streets_raw.append(affinity.rotate(_g, math.degrees(theta), origin=tuple(cen)))
        elif _g.geom_type == "MultiLineString":
            for _p in _g.geoms:
                streets_raw.append(affinity.rotate(_p, math.degrees(theta), origin=tuple(cen)))
    rumo_expected = {i: 0.0 for i in range(8)}
    n_territorios = 0
    for tid in range(1, n_t + 1):
        if terr_sizes[tid] * CELL * CELL < 4000:
            continue
        terr_poly_full = terr_polys.get(tid, Polygon())
        if terr_poly_full.is_empty:
            continue
        ys, xs = np.nonzero(lab_t == tid)
        pts_all = np.column_stack([xs * CELL, ys * CELL]).astype(np.float64)
        # subdistritos: recorte do territorio pela grade canonica de 500 m
        _subs = {}
        for _i in range(len(pts_all)):
            _k = (int(pts_all[_i][0] // SUBDISTRICT_M), int(pts_all[_i][1] // SUBDISTRICT_M))
            _subs.setdefault(_k, []).append(_i)
        n_territorios += 1
        for (gx_, gy_) in sorted(_subs.keys()):
            idxs = _subs[(gx_, gy_)]
            if len(idxs) * CELL * CELL < 4000:
                continue
            pts = pts_all[idxs]
            cen = pts.mean(axis=0)
            # rumo: dominante local das avenidas, desviado por hash deterministico
            # (paleta de 22,5 graus; desvio 0-67,5 graus) — variacao por subdistrito
            cov = np.cov((pts - cen).T)
            evals, evecs = np.linalg.eigh(cov)
            axis_u = evecs[:, int(np.argmax(evals))]
            theta_dom = math.atan2(float(axis_u[1]), float(axis_u[0])) % math.pi
            _mnx, _mny = pts.min(axis=0) - 60.0; _mxx, _mxy = pts.max(axis=0) + 60.0
            _hist = np.zeros(36)
            for (ax_, ay_, bx_, by_, _L, _ang) in avenue_segs:
                if _mnx <= (ax_ + bx_) / 2 <= _mxx and _mny <= (ay_ + by_) / 2 <= _mxy:
                    _hist[min(35, int(_ang / math.pi * 36))] += _L
            if _hist.max() > 0:
                theta_dom = (int(np.argmax(_hist)) + 0.5) * math.pi / 36.0
            _h = int(hashlib.md5(f"{args.seed}:{tid}:{gx_}:{gy_}".encode()).hexdigest()[:8], 16)
            _pal = int(round(math.degrees(theta_dom) / 22.5)) % 8
            pitch_u, pitch_v = PITCHES[_h % 4]
            # balanceamento guloso: entre os rumos vizinhos ao dominante local,
            # escolhe o de menor contagem esperada de quarteiroes (teto no stats)
            _cand = {(_pal - 1) % 8, _pal, (_pal + 1) % 8}
            _idx = min(sorted(_cand), key=lambda k: rumo_expected[k])
            rumo_expected[_idx] += len(idxs) * CELL * CELL / (pitch_u * pitch_v)
            theta = _idx * math.pi / 8.0
            bu, bv = pitch_u - STREET, pitch_v - STREET
            from shapely.geometry import box as _box
            sub_poly = terr_poly_full.intersection(
                _box(gx_ * SUBDISTRICT_M, gy_ * SUBDISTRICT_M,
                     (gx_ + 1) * SUBDISTRICT_M, (gy_ + 1) * SUBDISTRICT_M))
            if sub_poly.is_empty or sub_poly.area < 4000:
                continue
            if sub_poly.geom_type == "MultiPolygon":
                sub_poly = max(sub_poly.geoms, key=lambda q: q.area)
            # frame local: gira -theta em torno do centroide
            local = affinity.rotate(sub_poly, -math.degrees(theta), origin=tuple(cen))
            minx, miny, maxx, maxy = local.bounds
            iu0 = math.floor(minx / pitch_u); iu1 = math.ceil(maxx / pitch_u)
            iv0 = math.floor(miny / pitch_v); iv1 = math.ceil(maxy / pitch_v)
            made = 0
            _sub_blocks_local = []
            for iu in range(iu0, iu1 + 1):
                for iv in range(iv0, iv1 + 1):
                    cx = iu * pitch_u + pitch_u / 2.0; cy = iv * pitch_v + pitch_v / 2.0
                    rect = Polygon([(cx - bu / 2, cy - bv / 2),
                                    (cx + bu / 2, cy - bv / 2),
                                    (cx + bu / 2, cy + bv / 2),
                                    (cx - bu / 2, cy + bv / 2)])
                    inter = rect.intersection(local)
                    if inter.is_empty or inter.area < MIN_BLOCK_M2:
                        continue
                    if inter.geom_type == "MultiPolygon":
                        inter = max(inter.geoms, key=lambda g: g.area)
                    if inter.area < 0.5 * bu * bv:
                        continue
                    world = affinity.rotate(inter, math.degrees(theta), origin=tuple(cen))
                    if world.is_empty or world.area < MIN_BLOCK_M2:
                        continue
                    if world.geom_type == "MultiPolygon":
                        world = max(world.geoms, key=lambda g: g.area)
                    blocks_raw.append((world, rect, theta, tuple(cen)))
                    _sub_blocks_local.append(inter)
                    made += 1
            # ruas retas so onde ha quarteirao: linhas de pitch recortadas a
            # uniao dos quarteiroes do subdistrito (+meia-rua) — [UPD-348]
            if _sub_blocks_local:
                _bufr = unary_union(_sub_blocks_local).buffer(STREET / 2.0)
                for _iu in range(iu0, iu1 + 1):
                    _collect_street(LineString([(_iu * pitch_u, miny - 5.0),
                                                (_iu * pitch_u, maxy + 5.0)]).intersection(_bufr))
                for _iv in range(iv0, iv1 + 1):
                    _collect_street(LineString([(minx - 5.0, _iv * pitch_v),
                                                (maxx + 5.0, _iv * pitch_v)]).intersection(_bufr))
            subdist_stats.append({"distrito": int(tid), "gx": int(gx_), "gy": int(gy_),
                                  "area_m2": int(len(idxs) * CELL * CELL), "quarteiroes": made,
                                  "theta_grau": round(math.degrees(theta) % 180.0, 1),
                                  "pitch_m": [pitch_u, pitch_v]})

    # ordena por centroide (linha norte->sul, depois leste) e nomeia
    blocks_raw.sort(key=lambda b: (round(b[0].centroid.y, 1), round(b[0].centroid.x, 1)))
    blocks_out, lots_out = [], []
    unassigned_m2 = 0.0
    for bi, (bpoly, rect, theta, cen) in enumerate(blocks_raw, start=1):
        # lotes no frame local do retangulo plantado
        rx0, ry0, rx1, ry1 = rect.bounds
        local_block = affinity.rotate(bpoly, -math.degrees(theta), origin=cen)
        if not local_block.is_valid:
            local_block = local_block.buffer(0)
        if local_block.geom_type == "MultiPolygon":
            local_block = max(local_block.geoms, key=lambda q: q.area)
        lot_polys = []  # (poly_local, frente_m ou None)
        used = Polygon()
        # [UPD-349] fatiar no comprimento (esboco do Mestre): linha central ao
        # longo do quarteirao; duas fileiras de lotes se encontram no meio —
        # frente de um lado, fundos do outro, sem miolo vazio nem lote solto.
        _mid = (ry0 + ry1) / 2.0
        for (ya, yb) in ((ry0, _mid), (_mid, ry1)):
            xx = rx0
            for seg in segments(rx1 - rx0, LOT_FRONT):
                cell = Polygon([(xx, ya), (xx + seg, ya), (xx + seg, yb), (xx, yb)])
                try:
                    g = cell.intersection(local_block).difference(used)
                except Exception:
                    g = Polygon()
                if not g.is_empty and g.area >= MIN_LOT_M2:
                    if g.geom_type == "MultiPolygon":
                        g = max(g.geoms, key=lambda q: q.area)
                    if g.geom_type != "Polygon":
                        g = g.buffer(0)
                        if g.geom_type == "MultiPolygon":
                            g = max(g.geoms, key=lambda q: q.area)
                    if g.geom_type == "Polygon" and not g.is_empty:
                        lot_polys.append((g, round(seg, 1)))
                        try:
                            used = used.union(g)
                        except Exception:
                            used = used.buffer(0)
                        if not used.is_valid:
                            used = used.buffer(0)
                xx += seg
        unassigned_m2 += float(max(0.0, local_block.area - used.area))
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

    # zonas de mata/margem como dado (classes disjuntas, so oeste)
    zonas_out = []
    for _nome, _m in mata_classes.items():
        _u = mask_union(_m & west)
        _parts = list(_u.geoms) if _u.geom_type == "MultiPolygon" else ([_u] if not _u.is_empty else [])
        for _p in _parts:
            _sp = _p.simplify(8.0, preserve_topology=True)
            if _sp.is_empty or _sp.area < 1000:
                continue
            if _sp.geom_type == "MultiPolygon":
                _sp = max(_sp.geoms, key=lambda q: q.area)
            if not _sp.is_valid:
                _sp = _sp.buffer(0)
            if _sp.is_empty or _sp.geom_type != "Polygon":
                continue
            zonas_out.append({"classe": _nome, "pts": canon_pts(_sp, size_m),
                              "area_m2": round(float(_sp.area), 1)})
    rumo_blocks = {}
    for _b in blocks_raw:
        _k = str(round(math.degrees(_b[2]) % 180.0, 1))
        rumo_blocks[_k] = rumo_blocks.get(_k, 0) + 1
    # [UPD-347] nenhuma rua reta solta: cada ponta encosta em avenida ou em
    # outra rua (snap ate 30 m / extensao ate 80 m); o que nao conectar sai.
    from shapely.strtree import STRtree as _STRtree
    _avenues = [LineString([(float(u), float(v)) for u, v in e[0]])
                for e in edges if len(e[0]) >= 2]
    _atree = _STRtree(_avenues) if _avenues else None
    _stree0 = _STRtree(streets_raw) if streets_raw else None

    def _snap_target(pt, self_idx):
        if _atree is not None:
            _i = int(np.atleast_1d(_atree.nearest(pt))[0]); _g = _avenues[_i]
            if _g.distance(pt) <= 30.0:
                return _g.interpolate(_g.project(pt)), True
        if _stree0 is not None:
            _best = None
            for _j in _stree0.query(pt.buffer(30.0), predicate="intersects"):
                if int(_j) == self_idx:
                    continue
                _g = streets_raw[int(_j)]; _dist = _g.distance(pt)
                if _dist <= 30.0 and (_best is None or _dist < _best[0]):
                    _best = (_dist, _g)
            if _best is not None:
                return _best[1].interpolate(_best[1].project(pt)), False
        return None, False

    _kept = []  # (geom, encosta_direto_em_avenida)
    ruas_estendidas = ruas_curtas = 0
    for _si, _sl in enumerate(streets_raw):
        if _sl.length < 25.0:
            ruas_curtas += 1
            continue
        _coords = list(_sl.coords)
        _direct = False
        for _end_i in (0, -1):
            _ep = Point(_coords[_end_i])
            _adj = _coords[1] if _end_i == 0 else _coords[-2]
            _dx, _dy = _ep.x - _adj[0], _ep.y - _adj[1]
            _Lh = math.hypot(_dx, _dy)
            if _Lh == 0:
                continue
            _dx, _dy = _dx / _Lh, _dy / _Lh
            # [UPD-348] so estende AO LONGO do rumo da rua (sem snap lateral
            # entortado); ponta ja encostada nao ganha emenda nenhuma
            _tgt0, _is_av0 = _snap_target(_ep, _si)
            _ext = None
            if _tgt0 is not None and _ep.distance(_tgt0) <= 2.0:
                _direct = _direct or _is_av0
            else:
                for _t in range(5, 85, 5):
                    _cand = Point(_ep.x + _dx * _t, _ep.y + _dy * _t)
                    _tgt2, _is_av2 = _snap_target(_cand, _si)
                    if _tgt2 is not None and _cand.distance(_tgt2) <= 3.0:
                        _ext = [(_ep.x + _dx * _s, _ep.y + _dy * _s) for _s in range(5, _t, 5)]
                        _ext.append((_tgt2.x, _tgt2.y)); _direct = _direct or _is_av2
                        break
            if _ext:
                ruas_estendidas += 1
                _coords = (_ext[::-1] + _coords) if _end_i == 0 else (_coords + _ext)
        _nl = LineString(_coords)
        if _nl.is_valid and _nl.length >= 25.0:
            _kept.append((_nl, _direct))
    # componentes ligadas a avenida ficam; isoladas saem (sem migalhas)
    _parent = list(range(len(_kept)))

    def _find(x):
        while _parent[x] != x:
            _parent[x] = _parent[_parent[x]]; x = _parent[x]
        return x

    if _kept:
        _ktree = _STRtree([k[0] for k in _kept])
        for _i, (_g, _d) in enumerate(_kept):
            for _j in _ktree.query(_g.buffer(1.0), predicate="intersects"):
                _j = int(_j)
                if _kept[_j][0].distance(_g) <= 1.0 and _find(_i) != _find(_j):
                    _parent[_find(_i)] = _find(_j)
    _comp_direct = {}
    for _i, (_g, _d) in enumerate(_kept):
        _r = _find(_i); _comp_direct[_r] = _comp_direct.get(_r, False) or _d
    ruas_desconectadas = sum(1 for _i in range(len(_kept)) if not _comp_direct.get(_find(_i), False))
    streets_raw = [_g for _i, (_g, _d) in enumerate(_kept) if _comp_direct.get(_find(_i), False)]
    # poda iterativa: rua sem NENHUMA ponta encostada (avenida/outra rua) sai,
    # ate estabilizar — nenhuma migalha sobra no dado [UPD-347]
    ruas_sem_ponta = 0
    while streets_raw:
        _tree = _STRtree(streets_raw)
        _drop = []
        for _i, _g in enumerate(streets_raw):
            _cs = list(_g.coords)
            _ok = False
            for _ep in (Point(_cs[0]), Point(_cs[-1])):
                if _atree is not None:
                    _ai = int(np.atleast_1d(_atree.nearest(_ep))[0])
                    if _avenues[_ai].distance(_ep) <= 2.0:
                        _ok = True; break
                for _j in _tree.query(_ep.buffer(2.0), predicate="intersects"):
                    if int(_j) != _i and streets_raw[int(_j)].distance(_ep) <= 2.0:
                        _ok = True; break
                if _ok:
                    break
            if not _ok:
                _drop.append(_i)
        if not _drop:
            break
        ruas_sem_ponta += len(_drop)
        _ds = set(_drop)
        streets_raw = [_g for _i, _g in enumerate(streets_raw) if _i not in _ds]
    streets_raw.sort(key=lambda s: (round(s.centroid.y, 1), round(s.centroid.x, 1)))
    streets_out, streets_km = [], 0.0
    for _si, _sl in enumerate(streets_raw, start=1):
        if _sl.length < 1.0:
            continue
        streets_km += float(_sl.length)
        streets_out.append({"id": f"SR-{_si:04d}",
                            "pts": [[round(float(x), 2), round(float(size_m - y), 2)]
                                    for x, y in _sl.coords],
                            "comprimento_m": round(float(_sl.length), 1)})
    with open(os.path.join(args.out, "blocks_lots.json"), "w", encoding="utf-8") as fp:
        json.dump({"quarteiroes": blocks_out, "lotes": lots_out, "zonas_mata": zonas_out,
                   "ruas_retas": streets_out}, fp, ensure_ascii=False)
    stats = {
        "passo": "rerun R3 [UPD-349] — corte no comprimento (fileiras frente/fundos), ruas conectadas",
        "ordem_correta": ["R0 relevo", "R1 hidro", "R2 enxame/avenidas",
                          "R3 quarteiroes/lotes", "R4 plataformas", "R5 nomeacao",
                          "R6 tipos/POI/validacao/promocao", "R7 pintura raster 1m + camadas"],
        "seed": args.seed, "extracao": "thr_abs primario do enxame (UPD-345)", "thr_extracao": round(thr, 3),
        "convencao_arrays": "linha 0 = NORTE nas mascaras; saida em metros canonicos (x leste, y norte do sul)",
        "parametros": {"pitches_m": PITCHES, "rua_entre_quarteiroes_m": STREET,
                       "corte_quarteirao": "duas fileiras frente/fundos na linha central ([UPD-349])", "lote_testada_alvo_m": LOT_FRONT,
                       "area_min_quarteirao_m2": MIN_BLOCK_M2, "area_min_lote_m2": MIN_LOT_M2,
                       "declive_loteavel_max": SLOPE_LOT, "declive_mata_max": SLOPE_FOREST_MAX,
                       "margens_m": {"lago": MARGIN_LAKE, "rio": MARGIN_RIVER, "corrego": MARGIN_STREAM},
                       "subdistrito_m": SUBDISTRICT_M,
                       "nota_altitude": "altitude nao exclui loteamento; so o declive suavizado exclui"},
        "territorios": n_territorios, "subdistritos": len(subdist_stats),
        "subdistritos_detalhe": subdist_stats,
        "rumo_distribuicao_quarteiroes": dict(sorted(rumo_blocks.items(), key=lambda kv: -kv[1])),
        "rumo_max_pct": round(100.0 * max(rumo_blocks.values()) / max(1, len(blocks_out)), 1),
        "ruas_retas": {"segmentos": len(streets_out), "km": round(streets_km / 1000.0, 1),
                       "pontas_estendidas_ate_encostar": ruas_estendidas,
                       "curtas_removidas_lt25m": ruas_curtas,
                       "desconectadas_removidas": ruas_desconectadas,
                       "sem_ponta_removidas": ruas_sem_ponta},
        "lotes_sem_frente": int(sum(1 for l in lots_out if not l["frente_m"])),
        "areas_km2": {**{k: round(float((v & west).sum() * CELL * CELL / 1e6), 3)
                         for k, v in mata_classes.items()},
                      "solo_loteavel": round(float(land.sum() * CELL * CELL / 1e6), 3)},
        "quarteiroes": len(blocks_out), "lotes": len(lots_out),
        "lotes_com_frente": int(sum(1 for l in lots_out if l["frente_m"])),
        "lotes_miolo": int(sum(1 for l in lots_out if not l["frente_m"])),
        "area_quarteiroes_ha": round(sum(b["area_m2"] for b in blocks_out) / 10000.0, 1),
        "area_lotes_ha": round(sum(l["area_m2"] for l in lots_out) / 10000.0, 1),
        "residuo_nao_atribuido_m2": round(unassigned_m2, 1),
        "obstaculos_enxame": {"n": len(obstacles),
                              "area_ha": round(sum(p.area for p in obstacles) / 10000.0, 1),
                              "regra": "virtuais de modelagem [UPD-129/343]: fora da extracao de avenidas, REMOVIDOS na divisao (void preenchivel); nao excluem lotes"},
        "nota": "miolo = lote de fundo (sem testada); mata/margens sao dado de zoneamento p/ R6/R7, sem quarteiroes",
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
                _cores = [(70, 140, 90), (60, 120, 80), (80, 160, 110), (45, 80, 50), (35, 60, 45)]
                _cc = int(class_raster[iy, ix])
                _fill = _cores[_cc - 1] if _cc > 0 else (52 + v // 4, 66 + v // 4, 52 + v // 5)
                dr.rectangle([x0, y0, x0 + s, y0 + s], fill=_fill)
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
        for s in streets_out:
            dr.line([T((float(x), float(size_m - y))) for x, y in s["pts"]],
                    fill=(255, 230, 150, 255), width=max(1, int(1.8 * sc)))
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
    big = max(subdist_stats, key=lambda t: t["area_m2"]) if subdist_stats else None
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
    dr_c.text((12, 12), f"R3 [UPD-345] — {len(blocks_out)} quarteiroes / {len(lots_out)} lotes, rumo max {stats['rumo_max_pct']}% | vermelho=avenida creme=rua reta azul=agua branco=quarteirao amarelo=lote verde=mata/margens",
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
