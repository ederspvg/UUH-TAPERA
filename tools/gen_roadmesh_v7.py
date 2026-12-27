#!/usr/bin/env python3
"""
tools/gen_roadmesh_v6.py — HIBRIDO v4+v5 (UPD-114).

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
OUT_DIR = os.path.join(ROOT, "data", "roadmesh_v7")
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
    out = []
    for path in edges:
        pts_m = [((x + 0.5) * GS, (y + 0.5) * GS) for x, y in path]
        simp = dp_simplify(pts_m, 5.0)
        if len(simp) < 2:
            continue
        wds = [float(dist_grid[y, x]) * 2 * GS for x, y in path]
        frac_corr = float(np.mean([bool(corr_mask[y, x]) for x, y in path])) if path else 0.0
        out.append((simp, float(np.median(wds)), frac_corr))
    return out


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
        x0, y0 = l["x_range"][0] * 50, l["y_range"][0] * 50
        x1, y1 = (l["x_range"][1] + 1) * 50, (l["y_range"][1] + 1) * 50
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        ellipse = [(cx + rx * math.cos(2 * math.pi * k / 28), cy + ry * math.sin(2 * math.pi * k / 28)) for k in range(28)]
        lp = Polygon(ellipse)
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
    args = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 29)
    rng = random.Random(seed)
    os.makedirs(os.path.join(OUT_DIR, "cells"), exist_ok=True)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors = collect_anchors(mapa)
    anchor_pts = [(a["cx"] * 50.0 + 25.0, a["cy"] * 50.0 + 25.0, a["id"]) for a in anchors]
    H, _um = build_heightfield(zones, TERRAIN_SEED)
    hctx = HeightCtx(H)

    backbone = load_backbone()
    bb_km = sum(math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]) for p, _w in backbone) / 1000.0
    print(f"[V6] espinha v4 (largura>=9): {len(backbone)} fragmentos, {bb_km:.1f} km")
    river_zone, lake_polys = load_rivers(mapa)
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
            for sp2 in as_polys(sp.difference(river_zone)):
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
    # UPD-120: vazios PROFUNDOS (longe de quarteirao/corredor) viram parque/mata
    # inteiros — inclusive todo o vazio ao redor dos lagos, nao so um anel.
    if all_blocks:
        G10 = 500
        terr10_img = Image.new("L", (G10, G10), 0)
        td10 = ImageDraw.Draw(terr10_img)
        for t in territories:
            td10.polygon([(x / 10.0, y / 10.0) for x, y in t["poly"].exterior.coords], fill=1)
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
            if len(xs_c) * 100.0 < 2500:
                continue
            comp = unary_union([box(ix * 10, iy * 10, ix * 10 + 10, iy * 10 + 10) for iy, ix in zip(ys_c.tolist(), xs_c.tolist())])
            cand = comp.buffer(8).simplify(6, preserve_topology=True).difference(river_zone).difference(blocks_union)
            for part in as_polys(cand):
                if part.area < 1200:
                    continue
                if existing_parks is not None and part.intersection(existing_parks).area > 0.3 * part.area:
                    continue
                _c, mbx, mby = macro_at(zones, part.centroid.x, part.centroid.y)
                parks.append({"poly": part, "_uso": "parque", "_macro": [mbx, mby]})
                added_deep += 1
        print(f"[V6] parques de vazio profundo adicionados={added_deep}; pracas/parques total={len(parks)}")

    # ---- reserva de POIs grandes (quarteirao inteiro mais proximo)
    reserved = {}
    for axp, azp, aid in anchor_pts:
        if any(k in aid for k in LARGE_ANCHOR_KEYS):
            pt = Point(axp, azp)
            dists = sorted((bl["poly"].distance(pt), i) for i, bl in enumerate(all_blocks))
            if dists and dists[0][0] <= 60:
                reserved[dists[0][1]] = aid

    # ---- lotes
    lots = []
    lid = 0
    core_dropped = 0
    condo_count = 0
    for i, bl in enumerate(all_blocks):
        core_parts = []
        for p in lots_in_block(bl["poly"], bl["_uso"], bl["_macro"], rng, reserved.get(i)):
            if p.area < 100:
                continue
            if not reserved.get(i) and p.distance(bl["poly"].exterior) > 1.5:
                core_parts.append(p)   # nucleo sem testada: candidato a condominio (UPD-117)
                continue
            lid += 1
            d = lot_dict(p, bl["_uso"], lid, bl["_macro"], reserved.get(i))
            d["id"] = lid
            lots.append(d)
        if core_parts:
            placed_condo = False
            if bl["poly"].area >= 7000 and sum(p.area for p in core_parts) >= 2500:
                cu = unary_union(core_parts)
                for pad in square_pads(cu, bl["poly"], rng):
                    lid += 1
                    d = lot_dict(pad, "condominio", lid, bl["_macro"])
                    d["id"] = lid
                    lots.append(d)
                    condo_count += 1
                    placed_condo = True
                if not placed_condo:
                    for part in as_polys(cu):
                        if part.area >= 1200:
                            lid += 1
                            d = lot_dict(part, "condominio", lid, bl["_macro"])
                            d["id"] = lid
                            lots.append(d)
                            condo_count += 1
                            placed_condo = True
                        else:
                            core_dropped += 1
            if not placed_condo:
                core_dropped += len(core_parts)
    for pk in parks:
        if pk["poly"].area < 100:
            continue
        lid += 1
        d = lot_dict(pk["poly"], pk.get("_uso", "civico"), lid, pk["_macro"])
        d["id"] = lid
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
    print(f"[V6] lotes={len(lots)} anchors_em_lote={len(claimed)}/33 nucleo_sem_testada_descartados={core_dropped} condominios={condo_count}")

    # ---- ruas locais: grafo do esqueleto a 2,5 m (UPD-120: sem quebras de raster)
    GN = 2000; GS = WORLD / GN
    dom5 = np.zeros((GN, GN), dtype=bool)
    _bm = GN // 20
    for (bx, by), code in zones.items():
        if code in URBAN:
            dom5[by * _bm:(by + 1) * _bm, bx * _bm:(bx + 1) * _bm] = True
    corr5 = rasterize_segments(backbone, GN, width_extra=10.0)
    blk_img = Image.new("L", (GN, GN), 0)
    bd = ImageDraw.Draw(blk_img)
    for bl in all_blocks:
        bd.polygon([(x / GS, y / GS) for x, y in bl["poly"].exterior.coords], fill=1)
    for pk in parks:
        bd.polygon([(x / GS, y / GS) for x, y in pk["poly"].exterior.coords], fill=1)
    blk5 = np.asarray(blk_img) > 0
    riv_img = Image.new("L", (GN, GN), 0)
    rvd = ImageDraw.Draw(riv_img)
    for gp in as_polys(river_zone):
        rvd.polygon([(x / GS, y / GS) for x, y in gp.exterior.coords], fill=1)
    river5 = np.asarray(riv_img) > 0
    # UPD-117: TODAS as vias nascem do mosaico — grafo nos-interseccao so no
    # espaco livre (sem exportar fragmentos da espinha por cima dos quarteiroes).
    # A espinha entra apenas como faixa de travessia sobre os rios (pontes).
    terr_img = Image.new("L", (GN, GN), 0)
    td = ImageDraw.Draw(terr_img)
    for t in territories:
        td.polygon([(x / GS, y / GS) for x, y in t["poly"].exterior.coords], fill=1)
    street_domain = ndimage.binary_dilation(np.asarray(terr_img) > 0, iterations=6) | corr5
    near_blocks = ndimage.binary_dilation(blk5, iterations=8)   # ~20 m dos quarteiroes (grade 2,5 m)
    free_raw = street_domain & ~blk5 & (~river5 | corr5)
    width_field = ndimage.distance_transform_edt(free_raw) * GS * 2
    street_space = free_raw & (near_blocks | corr5) & ((width_field <= 34) | corr5)
    lab2, _n2 = ndimage.label(street_space, structure=np.ones((3, 3), dtype=int))
    corr_dil = ndimage.binary_dilation(corr5, iterations=4)
    keep_ids = set(np.unique(lab2[corr_dil & (lab2 > 0)]).tolist())
    keep_ids.discard(0)
    street_keep = np.isin(lab2, list(keep_ids)) if keep_ids else np.zeros_like(street_space)
    print("[V6] afinando esqueleto das vias do mosaico (2,5 m)...")
    skel = prune_spurs(thin_zhang_suen(street_keep), max_cells=10)
    dist_grid = ndimage.distance_transform_edt(street_space)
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
    # trilhas ao redor dos lagos (anel a 28 m da margem) entram como vias locais
    for lp in lake_polys:
        tr = lp.buffer(28).exterior.coords
        trail = [(round(x, 1), round(y, 1)) for x, y in list(tr)[:-1]]
        if len(trail) >= 8:
            final_streets.append((trail, 3.5, 0.0))
    arterials = [(p, w) for p, w, f in final_streets if f >= 0.4 or w >= 26]
    local_streets = [(p, w) for p, w, f in final_streets if not (f >= 0.4 or w >= 26)]
    print(f"[V6] arterial = >=40% no corredor da espinha ou largura>=26 m")
    def _km(lst):
        return sum(sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(len(p) - 1)) for p, _w in lst) / 1000.0
    art_km = _km(arterials); local_km = _km(local_streets)
    bridges_final = sum(1 for pts, _w, _f in final_streets if LineString(pts).intersects(river_zone))
    print(f"[V6] vias derivadas do mosaico: arteriais={len(arterials)} ({art_km:.1f} km) locais={len(local_streets)} ({local_km:.1f} km) pontes={bridges_final}")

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
        roundabouts.append((cxm, cym, r_out, r_in))
        r_mid = (r_out + r_in) / 2
        ring_pts = [(cxm + r_mid * math.cos(2 * math.pi * k / 24), cym + r_mid * math.sin(2 * math.pi * k / 24)) for k in range(24)]
        for k in range(24):
            roundabout_streets.append(([ring_pts[k], ring_pts[(k + 1) % 24]], 8.0))
        if len(roundabouts) >= 14:
            break
    if roundabouts:
        disc_union = unary_union([Point(c[0], c[1]).buffer(c[2]) for c in roundabouts])
        clipped_lots = []
        for l in lots:
            poly_l = Polygon(l["poligono"])
            if not poly_l.intersects(disc_union):
                clipped_lots.append(l)
                continue
            parts = sorted([p for p in as_polys(poly_l.difference(disc_union)) if p.area >= 100],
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
                      "pontes": bridges_final}]
    streets_by_round = [arterials, local_streets, roundabout_streets]
    write_cells_v6(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics)
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    print(f"[V6] FINAL celulas={len(glob_cells())} lotes={len(lots)} anchors={len(claimed)}/33 SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")
    make_preview(territories, all_blocks, lots, arterials, local_streets, anchor_pts, river_zone, roundabouts)


def glob_cells():
    return glob.glob(os.path.join(OUT_DIR, "cells", "*.json"))


def write_cells_v6(streets_by_round, lots, zones, anchor_pts, anchors, seed, round_metrics):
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
    index = {"versao": 7, "gerador": "tools/gen_roadmesh_v7.py", "seed": seed,
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": anchored,
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km_total": round(total_km, 1), "rodadas": round_metrics}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))


def make_preview(territories, blocks, lots, backbone, local_streets, anchor_pts, river_zone=None, roundabouts=()):
    S = 1600
    sc = S / WORLD
    img = Image.new("RGB", (S, S), (22, 26, 22))
    d = ImageDraw.Draw(img, "RGBA")
    uso_c = {"residencial": (150, 150, 140), "comercial": (232, 165, 90), "hospedagem": (140, 210, 175),
             "transporte": (120, 165, 255), "civico": (215, 190, 130), "condominio": (205, 130, 235),
             "parque": (120, 220, 150)}
    if river_zone is not None:
        for gp in as_polys(river_zone):
            d.polygon([(x * sc, y * sc) for x, y in gp.exterior.coords], fill=(70, 130, 200, 130))
    for bl in blocks:
        d.polygon([(x * sc, y * sc) for x, y in bl["poly"].exterior.coords], fill=(90, 95, 85, 90), outline=(200, 200, 190, 130), width=1)
    for l in lots:
        pts = [(x * sc, y * sc) for x, y in l["poligono"]]
        col = uso_c.get(l["uso"], (160, 160, 160))
        d.polygon(pts, fill=col + (70,), outline=col + (150,), width=1)
    for pts, _w in local_streets:
        d.line([(x * sc, y * sc) for x, y in pts], fill=(205, 205, 195, 200), width=1)
    for pts, _w in backbone:
        d.line([(x * sc, y * sc) for x, y in pts], fill=(255, 215, 110, 255), width=2)
    for (cxm, cym, r_out, r_in) in roundabouts:
        d.ellipse([(cxm - r_out) * sc, (cym - r_out) * sc, (cxm + r_out) * sc, (cym + r_out) * sc],
                  outline=(255, 90, 255, 255), width=3)
        d.ellipse([(cxm - r_in) * sc, (cym - r_in) * sc, (cxm + r_in) * sc, (cym + r_in) * sc],
                  fill=(60, 90, 60, 220))
    for axp, azp, _aid in anchor_pts:
        d.ellipse([axp * sc - 4, azp * sc - 4, axp * sc + 4, azp * sc + 4], fill=(255, 210, 60), outline=(0, 0, 0))
    d.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    d.text((12, 9), f"HIBRIDO V7 — vias derivadas do mosaico (amarelo=arteriais): {len(territories)} territorios, {len(blocks)} quarteiroes, {len(lots)} lotes", fill=(235, 225, 200))
    img.save(os.path.join(OUT_DIR, "preview_malha_v7.png"))
    print("[V7] preview=data/roadmesh_v7/preview_malha_v7.png")


if __name__ == "__main__":
    main()
