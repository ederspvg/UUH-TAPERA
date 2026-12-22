#!/usr/bin/env python3
"""
tools/gen_roadmesh_v2.py — gerador de malha viaria ORGANICA v2 (UPD-106).

Melhora sobre o gen_cityplan.py (v1, BSP ortogonal): arteriais CURVAS
(Catmull-Rom sobre pontos de controle com jitter semeado), ruas locais por
macro-bloco com trajetorias curvas/ diagonais/terminais, e lotes
TRAPEZOIDAIS ao longo das testadas (poligonos quad ao longo de cada trecho
de rua curva). Saida: data/roadmesh_v2/ (index + cells no MESMO schema da
v1 + preview PNG) — NAO substitui data/cityplan/ ate aprovacao do Mestre.
Deterministico por semente (tools/cityplan_seed.json, seed+7).

Uso: python tools/gen_roadmesh_v2.py [--seed N] [--no-preview]
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_cityplan import parse_macro, collect_anchors, clip_segment_to_cell, seg_cell_range, MAP_PATH  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "roadmesh_v2")
CELLS_DIR = os.path.join(OUT_DIR, "cells")
CELL_M = 50.0
GRID = 100
WORLD = 5000.0
URBAN = {"URB", "COM", "ROD", "SHP", "HSP", "BIB"}
LOTE_FRENTE = {"COM": (15, 25), "URB": (9, 16), "HSP": (12, 20), "SHP": (18, 30), "ROD": (18, 30), "BIB": (14, 22)}
USO = {"COM": "comercial", "URB": "residencial", "HSP": "hospedagem", "SHP": "comercial", "ROD": "transporte", "BIB": "civico"}
RECUO = {"COM": 1.5, "URB": 2.5, "HSP": 3.0, "SHP": 4.0, "ROD": 4.0, "BIB": 4.0}
RUA_LARG = {"arterial": 12.0, "local": 7.0, "viela": 4.5}


def macro_code(zones, x, z):
    bx = min(19, max(0, int(x // 250)))
    by = min(19, max(0, int(z // 250)))
    return zones.get((bx, by), "MAT"), bx, by


def catmull_rom(points, step=25.0):
    if len(points) < 2:
        return list(points)
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        n = max(1, int(seg_len / step))
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            z = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((round(x, 1), round(z, 1)))
    out.append(points[-1])
    return out


def jittered_line(rng, a, b, amp, step_pts=9):
    """Polilinha a->b com jitter perpendicular suavizado (random walk limitado)."""
    pts = []
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz) or 1.0
    nx, nz = -dz / L, dx / L
    off = 0.0
    for i in range(step_pts + 1):
        t = i / step_pts
        off += rng.uniform(-amp * 0.55, amp * 0.55)
        off = max(-amp, min(amp, off))
        fade = math.sin(math.pi * t) ** 0.7
        pts.append((round(a[0] + dx * t + nx * off * fade, 1), round(a[1] + dz * t + nz * off * fade, 1)))
    return pts


def point_in_quad(px, pz, quad):
    signs = []
    for i in range(4):
        x1, z1 = quad[i]
        x2, z2 = quad[(i + 1) % 4]
        signs.append((x2 - x1) * (pz - z1) - (z2 - z1) * (px - x1))
    return all(s >= 0 for s in signs) or all(s <= 0 for s in signs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0, help="0 = semente do cityplan_seed + 7")
    ap.add_argument("--no-preview", action="store_true")
    args = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "cityplan_seed.json"), encoding="utf-8") as fp:
        seed_cfg = json.load(fp)
    seed = args.seed or (int(seed_cfg.get("seed", 20261221)) + 7)
    rng = random.Random(seed)
    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    anchors = collect_anchors(mapa)
    anchor_pts = [(a["cx"] * CELL_M + 25.0, a["cy"] * CELL_M + 25.0, a["id"]) for a in anchors]

    # ---------------------------------------------------------------- ruas
    streets = []  # {classe, largura, pts}
    def add_street(pts, classe):
        if len(pts) >= 2:
            streets.append({"classe": classe, "largura": RUA_LARG[classe if classe in RUA_LARG else "local"], "pts": [(float(x), float(z)) for x, z in pts]})

    # arteriais curvas
    art_ctrl = []
    for x0 in (700, 1700, 2700, 3700):
        ctrl = [(x0 + rng.uniform(-30, 30) if 0 < z < WORLD else x0, z) for z in range(0, 5001, 500)]
        art_ctrl.append(ctrl)
    for z0 in (700, 1700, 2700, 3700):
        ctrl = [(x, z0 + rng.uniform(-30, 30) if 0 < x < WORLD else z0) for x in range(0, 5001, 500)]
        art_ctrl.append(ctrl)
    art_ctrl.append([(0, 4700), (1250, 3650), (2500, 2550), (3750, 1450), (5000, 350)])
    for ctrl in art_ctrl:
        add_street(catmull_rom(ctrl, 25.0), "arterial")
    # ruas locais por macro-bloco urbanizavel
    for (bx, by), code in sorted(zones.items()):
        if code not in URBAN:
            continue
        x0, z0 = bx * 250.0, by * 250.0
        amp = 22.0 if code in ("URB", "HSP") else 12.0
        if rng.random() < 0.92:
            zm = z0 + rng.uniform(90, 160)
            add_street(jittered_line(rng, (x0, zm), (x0 + 250, zm + rng.uniform(-25, 25)), amp), "local")
        if rng.random() < 0.92:
            xm = x0 + rng.uniform(90, 160)
            add_street(jittered_line(rng, (xm, z0), (xm + rng.uniform(-25, 25), z0 + 250), amp), "local")
        if rng.random() < 0.38:  # diagonal de esquina (organico)
            add_street(jittered_line(rng, (x0, z0 + rng.uniform(60, 120)), (x0 + rng.uniform(140, 190), z0 + 250), amp * 0.7, step_pts=7), "viela")
        if rng.random() < 0.25:  # beco sem saida a partir da rua EW
            zm2 = z0 + 125
            add_street(jittered_line(rng, (x0 + rng.uniform(60, 190), zm2), (x0 + rng.uniform(60, 190), z0 + 250), amp * 0.5, step_pts=5), "viela")

    # ---------------------------------------------------------------- lotes
    from PIL import Image, ImageDraw
    GS = 0.4  # raster 2,5 m/px p/ overlap
    mask = Image.new("L", (int(WORLD * GS), int(WORLD * GS)), 0)
    mask_d = ImageDraw.Draw(mask)
    lots = []
    rejected_anchor = rejected_overlap = rejected_zone = 0
    lid = 0

    def quad_ok(quad):
        pts = [(x * GS, z * GS) for x, z in quad]
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        x0, x1 = max(0, int(min(xs))), min(mask.width - 1, int(max(xs)) + 1)
        z0, z1 = max(0, int(min(zs))), min(mask.height - 1, int(max(zs)) + 1)
        if x1 <= x0 or z1 <= z0:
            return False
        crop = mask.crop((x0, z0, x1 + 1, z1 + 1))
        if crop.getextrema()[1] > 0:
            return False
        mask_d.polygon(pts, fill=1)
        return True

    for st in streets:
        pts = st["pts"]
        for i in range(len(pts) - 1):
            ax, az = pts[i]
            bx2, bz2 = pts[i + 1]
            seg_len = math.hypot(bx2 - ax, bz2 - az)
            if seg_len < 4:
                continue
            ux, uz = (bx2 - ax) / seg_len, (bz2 - az) / seg_len
            nx, nz = -uz, ux
            for side in (1, -1):
                half = st["largura"] / 2
                t = rng.uniform(2, 6)
                while t < seg_len - 8:
                    mx = (ax + bx2) / 2
                    mz = (az + bz2) / 2
                    code_c, mbx, mby = macro_code(zones, mx + nx * side * 14, mz + nz * side * 14)
                    if code_c not in URBAN:
                        rejected_zone += 1
                        t += rng.uniform(12, 20)
                        continue
                    wmin, wmax = LOTE_FRENTE.get(code_c, (10, 18))
                    fw = rng.uniform(wmin, wmax)
                    depth = rng.uniform(18, 32)
                    if t + fw > seg_len - 2:
                        break
                    p0 = (ax + ux * t, az + uz * t)
                    p1 = (ax + ux * (t + fw), az + uz * (t + fw))
                    q0 = (p0[0] + nx * side * (half + 0.4), p0[1] + nz * side * (half + 0.4))
                    q1 = (p1[0] + nx * side * (half + 0.4), p1[1] + nz * side * (half + 0.4))
                    q2 = (q1[0] + nx * side * depth, q1[1] + nz * side * depth)
                    q3 = (q0[0] + nx * side * depth, q0[1] + nz * side * depth)
                    quad = [q0, q1, q2, q3]
                    cx_lot = sum(q[0] for q in quad) / 4
                    cz_lot = sum(q[1] for q in quad) / 4
                    hit_anchor = next((aid for axp, azp, aid in anchor_pts if point_in_quad(axp, azp, quad)), None)
                    if hit_anchor:
                        rejected_anchor += 1
                        t += fw
                        continue
                    if not quad_ok(quad):
                        rejected_overlap += 1
                        t += fw * 0.6
                        continue
                    lid += 1
                    lots.append({
                        "id": lid, "macro": [mbx, mby], "uso": USO.get(code_c, "residencial"),
                        "frente": [round(nx * side, 2), round(nz * side, 2)],
                        "recuo_m": RECUO.get(code_c, 2.5),
                        "testada": [[round(q0[0], 2), round(q0[1], 2)], [round(q1[0], 2), round(q1[1], 2)]],
                        "poligono": [[round(q[0], 2), round(q[1], 2)] for q in quad],
                        "poi_anchor": None,
                        "_centro": (cx_lot, cz_lot),
                    })
                    # serie traseira back-to-back (densidade de quarteirao, preview v2)
                    depth2 = rng.uniform(18, 30)
                    r0 = (q2[0] + nx * side * 0.4, q2[1] + nz * side * 0.4)
                    r1 = (q3[0] + nx * side * 0.4, q3[1] + nz * side * 0.4)
                    r2 = (r1[0] + nx * side * depth2, r1[1] + nz * side * depth2)
                    r3 = (r0[0] + nx * side * depth2, r0[1] + nz * side * depth2)
                    quad2 = [r0, r1, r2, r3]
                    # ordem do anel: r0(shared q2) -> r1(shared q3) -> r2 -> r3
                    quad2 = [r0, r1, r2, r3]
                    rcx = sum(q[0] for q in quad2) / 4
                    rcz = sum(q[1] for q in quad2) / 4
                    code_r, rbx, rby = macro_code(zones, rcx, rcz)
                    if code_r in URBAN and not any(point_in_quad(axp, azp, quad2) for axp, azp, _ in anchor_pts) and quad_ok(quad2):
                        lid += 1
                        lots.append({
                            "id": lid, "macro": [rbx, rby], "uso": USO.get(code_r, "residencial"),
                            "frente": [round(-nx * side, 2), round(-nz * side, 2)],
                            "recuo_m": RECUO.get(code_r, 2.5),
                            "testada": [[round(r0[0], 2), round(r0[1], 2)], [round(r1[0], 2), round(r1[1], 2)]],
                            "poligono": [[round(q[0], 2), round(q[1], 2)] for q in quad2],
                            "poi_anchor": None,
                            "_centro": (rcx, rcz),
                        })
                    t += fw

    # anchor lots: marca o lote que contem o centro do POI (se existir)
    anchor_lot_count = 0
    for axp, azp, aid in anchor_pts:
        for lot in lots:
            if point_in_quad(axp, azp, [tuple(p) for p in lot["poligono"]]):
                lot["poi_anchor"] = aid
                anchor_lot_count += 1
                break

    # ---------------------------------------------------------------- celulas (schema v1)
    os.makedirs(CELLS_DIR, exist_ok=True)
    for old in os.listdir(CELLS_DIR):
        os.remove(os.path.join(CELLS_DIR, old))
    cells_data = {}
    for lot in lots:
        cx_lot, cz_lot = lot["_centro"]
        cx = min(GRID - 1, max(0, int(cx_lot // CELL_M)))
        cy = min(GRID - 1, max(0, int(cz_lot // CELL_M)))
        cells_data.setdefault((cx, cy), {"lotes": [], "ruas": [], "pois": []})["lotes"].append(lot)
    for st in streets:
        pts = st["pts"]
        classe = "asfalto_novo" if st["classe"] == "arterial" else "asfalto_gasto"
        seen = set()
        for i in range(len(pts) - 1):
            x0, x1, z0, z1 = seg_cell_range(pts[i], pts[i + 1])
            for cx in range(x0, x1 + 1):
                for cy in range(z0, z1 + 1):
                    seg = clip_segment_to_cell(pts[i], pts[i + 1], cx, cy)
                    seg_key = (tuple(seg[0]), tuple(seg[1])) if seg else None
                    if seg and seg_key not in seen:
                        seen.add(seg_key)
                        cells_data.setdefault((cx, cy), {"lotes": [], "ruas": [], "pois": []})["ruas"].append(
                            {"classe": classe, "largura": st["largura"], "pts": [list(seg[0]), list(seg[1])]})
    for axp, azp, aid in anchor_pts:
        cx = min(GRID - 1, int(axp // CELL_M)); cy = min(GRID - 1, int(azp // CELL_M))
        nome = next(a["nome"] for a in anchors if a["id"] == aid)
        cells_data.setdefault((cx, cy), {"lotes": [], "ruas": [], "pois": []})["pois"].append(
            {"centro_m": [axp, azp], "id": aid, "nome": nome})
    index_cells = {}
    for (cx, cy), content in sorted(cells_data.items()):
        bx, by = cx // 5, cy // 5
        code = zones.get((bx, by), "")
        cell_lots = []
        for lot in content["lotes"]:
            entry = {k: v for k, v in lot.items() if k != "_centro"}
            cell_lots.append(entry)
        cell_obj = {"celula": [cx, cy], "celula_m": CELL_M, "lotes": cell_lots,
                    "pois": content["pois"], "ruas": content["ruas"], "zona_macro": [bx, by, code]}
        fname = f"cell_{cx:02d}_{cy:02d}.json"
        with open(os.path.join(CELLS_DIR, fname), "w", encoding="utf-8") as fp:
            json.dump(cell_obj, fp, ensure_ascii=False, separators=(",", ":"))
        index_cells[f"{cx},{cy}"] = {"arquivo": f"cells/{fname}", "lotes": len(cell_lots),
                                     "pois": [p["id"] for p in content["pois"]], "ruas": len(content["ruas"])}
    total_km = {"arterial": 0.0, "local": 0.0, "viela": 0.0}
    for st in streets:
        for i in range(len(st["pts"]) - 1):
            total_km[st["classe"]] += math.hypot(st["pts"][i + 1][0] - st["pts"][i][0], st["pts"][i + 1][1] - st["pts"][i][1]) / 1000.0
    index = {"versao": 2, "gerador": "tools/gen_roadmesh_v2.py", "seed": seed,
             "grade": {"celula_m": CELL_M, "celulas_x": GRID, "celulas_y": GRID, "largura_m": WORLD, "profundidade_m": WORLD},
             "celulas": index_cells,
             "totais": {"anchors": len(anchors), "anchors_em_lote": anchor_lot_count,
                        "celulas_com_conteudo": len(index_cells), "lotes": len(lots),
                        "ruas_km": {k: round(v, 1) for k, v in total_km.items()},
                        "rejeitados": {"zona_nao_urbana": rejected_zone, "ancora": rejected_anchor, "sobreposicao": rejected_overlap}}}
    with open(os.path.join(OUT_DIR, "index.json"), "w", encoding="utf-8") as fp:
        json.dump(index, fp, ensure_ascii=False, separators=(",", ":"))
    idx_bytes = open(os.path.join(OUT_DIR, "index.json"), "rb").read()
    print(f"[ROADMESH V2] seed={seed} celulas={len(index_cells)} lotes={len(lots)} "
          f"ruas_km={index['totais']['ruas_km']} anchors_em_lote={anchor_lot_count}/{len(anchors)} "
          f"SHA256(index)={hashlib.sha256(idx_bytes).hexdigest()[:12]}")

    if not args.no_preview:
        make_preview(zones, streets, lots, anchor_pts, os.path.join(OUT_DIR, "preview_malha_v2.png"))
        print("[ROADMESH V2] preview=data/roadmesh_v2/preview_malha_v2.png")
        make_preview(zones, streets, lots, anchor_pts, os.path.join(OUT_DIR, "preview_malha_v2_zoom.png"),
                     x_max=2200, z_max=2200, suffix=" ZOOM 2,2x2,2 km")
        print("[ROADMESH V2] preview_zoom=data/roadmesh_v2/preview_malha_v2_zoom.png")


def make_preview(zones, streets, lots, anchor_pts, out_path, x_max=None, z_max=None, suffix=""):
    from PIL import Image, ImageDraw
    S = 1800
    span = max(x_max or WORLD, z_max or WORLD)
    scale = S / span
    off_x, off_z = 0.0, 0.0
    img = Image.new("RGB", (S, S), (24, 30, 26))
    d = ImageDraw.Draw(img, "RGBA")
    zone_colors = {"URB": (58, 62, 58), "COM": (84, 62, 52), "ROD": (52, 58, 84), "SHP": (72, 58, 80),
                   "HSP": (52, 74, 66), "BIB": (62, 66, 84), "MAT": (34, 48, 36), "FER": (70, 60, 48)}
    for (bx, by), code in zones.items():
        d.rectangle([bx * 250 * scale, by * 250 * scale, (bx + 1) * 250 * scale, (by + 1) * 250 * scale],
                    fill=zone_colors.get(code, (40, 44, 40)))
    uso_colors = {"residencial": (150, 150, 140), "comercial": (220, 160, 90), "transporte": (120, 160, 220),
                  "hospedagem": (140, 200, 170), "civico": (200, 180, 120)}
    for lot in lots:
        pts = [(x * scale, z * scale) for x, z in lot["poligono"]]
        col = uso_colors.get(lot["uso"], (150, 150, 150))
        d.polygon(pts, outline=col + (110,), width=1)
    for st in reversed(streets):
        pts = [(x * scale, z * scale) for x, z in st["pts"]]
        if st["classe"] == "arterial":
            d.line(pts, fill=(235, 220, 170), width=3)
        elif st["classe"] == "local":
            d.line(pts, fill=(190, 190, 180), width=2)
        else:
            d.line(pts, fill=(140, 140, 130), width=1)
    for axp, azp, _aid in anchor_pts:
        x, z = axp * scale, azp * scale
        d.ellipse([x - 5, z - 5, x + 5, z + 5], fill=(255, 210, 60), outline=(20, 20, 20))
    d.rectangle([0, 0, S, 34], fill=(12, 14, 18))
    d.text((14, 9), f"MALHA VIARIA V2{suffix} — Tapera (amarelo=arteriais curvas · dots=ancoras POI · contornos=lotes por uso)", fill=(235, 225, 200))
    img.save(out_path)


if __name__ == "__main__":
    main()
