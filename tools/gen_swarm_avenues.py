#!/usr/bin/env python3
"""
tools/gen_swarm_avenues.py — Marco 1 [UPD-129]: camada de AVENIDAS por
inteligencia de enxame sobre o DEM moldado (experimento isolado, nao mexe
no mosaico). Agentes nascem em pontos aleatorios, visitam uma lista de
Pontos de Interesse (nao sao os POIs do jogo) guiados por cone de direcao
com custo de declive/curva/obstaculo/agua olhando varios passos a frente,
e depositam feromonio ponderado pela planicidade. Apos n ciclos (com
evaporacao), as avenidas sao extraidas do campo acumulado (limiar +
esqueleto + grafo), nao do trajeto de um agente so.
Uso: python tools/gen_swarm_avenues.py [--seed N] [--crop nw|full]
       [--cycles 4] [--pois 120] [--agents 30] [--targets 15] [--obstacles 24]
Saida: data/swarm_spike/preview_swarm_nw.png + stats.json
"""
import argparse
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_tapera_world as gw  # noqa: E402
from gen_cityplan import parse_macro, MAP_PATH  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "swarm_spike")
CELL = 10.0


def rasterize(polys, W, Hh, ox, oy):
    img = Image.new("L", (W, Hh), 0)
    dr = ImageDraw.Draw(img)
    for gp in polys:
        if gp is None or gp.is_empty:
            continue
        for part in gw.as_polys(gp):
            pts = [((x - ox) / CELL, (y - oy) / CELL) for x, y in part.exterior.coords]
            if len(pts) >= 3:
                dr.polygon(pts, fill=1)
    return np.asarray(img) > 0


def gen_obstacles(rng, count, crop_box, water_union):
    obs = []
    tries = 0
    while len(obs) < count and tries < count * 40:
        tries += 1
        cx = rng.uniform(crop_box[0] + 160, crop_box[2] - 160)
        cy = rng.uniform(crop_box[1] + 160, crop_box[3] - 160)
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
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--crop", choices=["nw", "full"], default="nw")
    ap.add_argument("--cycles", type=int, default=4)
    ap.add_argument("--pois", type=int, default=120)
    ap.add_argument("--agents", type=int, default=30)
    ap.add_argument("--targets", type=int, default=15)
    ap.add_argument("--obstacles", type=int, default=24)
    ap.add_argument("--pct", type=float, default=80.0, help="percentil do limiar de feromonio p/ extrair avenidas")
    args = ap.parse_args()

    seed = args.seed or 20261229
    rng = random.Random(seed)
    crop_box = (0.0, 0.0, 2500.0, 2500.0) if args.crop == "nw" else (0.0, 0.0, 5000.0, 5000.0)
    scale = (crop_box[2] - crop_box[0]) * (crop_box[3] - crop_box[1]) / 6.25e6
    n_pois = int(args.pois * scale)
    n_agents = int(args.agents * scale)
    n_obs = int(args.obstacles * scale)

    with open(MAP_PATH, encoding="utf-8") as fp:
        mapa = json.load(fp)
    zones = parse_macro(mapa)
    H, hydro_info = gw.shaped_dem(zones, gw.TERRAIN_SEED, mapa, crop_box)
    river_zone, lake_polys = gw.load_rivers(mapa)
    minor_lines = []
    for _ms in hydro_info.get("corregos_derivados", []):
        if len(_ms.get("pts", [])) >= 2:
            minor_lines.append(LineString(_ms["pts"]).buffer(float(_ms.get("largura_m", 4.0)) * 1.8 + 4.0))
    minor_zone = unary_union(minor_lines) if minor_lines else Polygon()
    water_union = unary_union([g for g in (river_zone, minor_zone) if g is not None and not g.is_empty])
    lake_union = unary_union([lp.buffer(8) for lp in lake_polys]) if lake_polys else Polygon()

    ix0, iy0 = int(crop_box[0] // CELL), int(crop_box[1] // CELL)
    ix1, iy1 = int(crop_box[2] // CELL), int(crop_box[3] // CELL)
    Hc = H[iy0:iy1, ix0:ix1]
    Hh, W = Hc.shape
    ox, oy = crop_box[0], crop_box[1]
    gy, gx = np.gradient(Hc)
    grade = np.hypot(gx, gy)  # por celula de 10 m
    cost = np.minimum(1.0 + 60.0 * grade ** 2, 30.0)

    obstacles = gen_obstacles(rng, n_obs, crop_box, water_union)
    obs_mask = rasterize(obstacles, W, Hh, ox, oy)
    water_mask = rasterize([water_union], W, Hh, ox, oy)
    lake_mask = rasterize([lake_union], W, Hh, ox, oy)
    dev_mask = np.zeros((Hh, W), dtype=bool)
    for iy in range(Hh):
        for ix in range(W):
            _code, _bx, _by = gw.macro_at(zones, ox + ix * CELL + 5, oy + iy * CELL + 5)
            dev_mask[iy, ix] = _code in gw.URBAN or _code in ("PRQ", "CAS", "CEM")
    print(f"[SWARM] crop={args.crop} grade={W}x{Hh} obstaculos={len(obstacles)} "
          f"area_obs={sum(p.area for p in obstacles)/10000:.1f} ha")

    costL = cost.tolist()
    gradeL = grade.tolist()
    obsL = obs_mask.tolist()
    waterL = water_mask.tolist()
    lakeL = lake_mask.tolist()
    pher = [[0.0] * W for _ in range(Hh)]

    def gen_pois(rng_p, count):
        pts = []
        tries = 0
        while len(pts) < count and tries < count * 200:
            tries += 1
            x = rng_p.uniform(crop_box[0] + 30, crop_box[2] - 30)
            y = rng_p.uniform(crop_box[1] + 30, crop_box[3] - 30)
            code, _bx, _by = gw.macro_at(zones, x, y)
            p_accept = 1.0 if code in gw.URBAN else 0.5 if code in ("PRQ", "CAS", "CEM") else 0.12 if code == "MAT" else 0.0
            if rng_p.random() > p_accept:
                continue
            ix, iy = int((x - ox) // CELL), int((y - oy) // CELL)
            if not (0 <= ix < W and 0 <= iy < Hh):
                continue
            if obs_mask[iy, ix] or water_mask[iy, ix] or lake_mask[iy, ix]:
                continue
            if grade[iy, ix] > 0.40:
                continue
            if any(math.hypot(x - px, y - py) < 120 for px, py in pts):
                continue
            pts.append((x, y))
        return pts

    offsets_deg = (-70, -52, -35, -17, 0, 17, 35, 52, 70)
    total_steps = 0
    last_pois = []
    for cycle in range(args.cycles):
        pois = gen_pois(rng, n_pois)
        last_pois = pois
        if len(pois) < 20:
            print(f"[SWARM] ciclo {cycle}: POIs insuficientes ({len(pois)})")
            break
        # evaporacao entre ciclos
        if cycle > 0:
            pher_arr = np.asarray(pher) * 0.55
            pher = pher_arr.tolist()
        cycle_steps = 0
        for _ag in range(n_agents):
            spawn = pois[rng.randrange(len(pois))]
            pool = [p for p in pois if math.hypot(p[0] - spawn[0], p[1] - spawn[1]) > 60]
            rng.shuffle(pool)
            targets = pool[:args.targets]
            # ordem gulosa vizinho-mais-proximo a partir do spawn
            ordered = []
            cur = spawn
            rest = list(targets)
            while rest:
                nxt = min(rest, key=lambda p: (p[0] - cur[0]) ** 2 + (p[1] - cur[1]) ** 2)
                ordered.append(nxt); rest.remove(nxt); cur = nxt
            px, py = spawn
            heading = rng.uniform(0, math.pi * 2)
            for (tx, ty) in ordered:
                leg = 0
                _best_d_leg = math.hypot(tx - px, ty - py); _stagn = 0
                while math.hypot(tx - px, ty - py) > 18 and leg < 600:
                    leg += 1; cycle_steps += 1
                    _d_now = math.hypot(tx - px, ty - py)
                    if _d_now < _best_d_leg - 5:
                        _best_d_leg = _d_now; _stagn = 0
                    else:
                        _stagn += 1
                        if _stagn > 120:  # preso num minino local (loop de obstaculo): salta a direcao
                            heading += rng.choice([-1.9, -1.2, 1.2, 1.9])
                            _stagn = 0; _best_d_leg = _d_now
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
                            c += costL[iy][ix]
                            if obsL[iy][ix]:
                                c += 30.0
                            if lakeL[iy][ix]:
                                c += 120.0
                            elif waterL[iy][ix]:
                                c += 25.0
                            _pv = pher[iy][ix]
                            c -= 4.0 * (_pv / (_pv + 4.0)) if _pv > 0 else 0.0
                        _ex_h = px + ch * CELL * 5; _ey_h = py + sh * CELL * 5
                        c += 0.35 * math.hypot(tx - _ex_h, ty - _ey_h)
                        if best_c is None or c < best_c:
                            best_c, best_h = c, hh
                    heading = best_h
                    px += math.cos(heading) * CELL; py += math.sin(heading) * CELL
                    ix = int((px - ox) // CELL); iy = int((py - oy) // CELL)
                    if 0 <= ix < W and 0 <= iy < Hh:
                        g = gradeL[iy][ix]
                        pher[iy][ix] += 1.0 / (1.0 + 30.0 * g * g)
                # alvo nao alcancado no teto de passos: agente perde o ponto e segue
            total_steps += cycle_steps
        print(f"[SWARM] ciclo {cycle}: POIs={len(pois)} agentes={n_agents} passos={cycle_steps} "
              f"feromonio_max={max(max(r) for r in pher):.1f}")

    pher_np = np.asarray(pher, dtype=np.float32)
    # UPD-129: blur gaussiano funde trilhas paralelas de agentes diferentes
    # numa banda unica (sem blur: 54 componentes; sigma=1,5/p80: 17 km, 9 comp)
    field = ndimage.gaussian_filter(pher_np, 1.5)
    pos_vals = field[field > 0]
    thr = float(np.percentile(pos_vals, args.pct)) if pos_vals.size else 0.0
    mask = (field >= thr) & ~lake_mask & ~obs_mask
    _lab_e, _n_e = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
    if _n_e:
        _sizes_e = np.bincount(_lab_e.ravel()); _sizes_e[0] = 0
        mask = _sizes_e[_lab_e] >= 40
    skel = gw.prune_spurs(gw.thin_zhang_suen(mask), max_cells=10)
    dist_grid = ndimage.distance_transform_edt(mask)
    edges = gw.build_street_graph(skel, CELL, dist_grid, np.zeros_like(mask))
    # componentes por pontas exatas
    parent = {}
    def _find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    _km = 0.0
    for _pts, _w, _f in edges:
        _km += sum(math.hypot(_pts[i + 1][0] - _pts[i][0], _pts[i + 1][1] - _pts[i][1]) for i in range(len(_pts) - 1))
        for _a, _b in zip(_pts, _pts[1:]):
            _ka = (round(float(_a[0]), 1), round(float(_a[1]), 1)); _kb = (round(float(_b[0]), 1), round(float(_b[1]), 1))
            _ra, _rb = _find(_ka), _find(_kb)
            if _ra != _rb:
                parent[_ra] = _rb
    _comps = {}
    for _x0 in list(parent):
        _r0 = _find(_x0)
        _comps[_r0] = _comps.get(_r0, 0) + 1
    stats = {"limiar_feromonio": round(thr, 2), "avenidas_km": round(_km / 1000, 2),
             "segmentos": len(edges), "componentes_pontas": len(_comps),
             "feromonio_max": round(float(pher_np.max()), 1),
             "obstaculos": len(obstacles), "ciclos": args.cycles,
             "agentes_por_ciclo": n_agents, "pois_por_ciclo": len(last_pois),
             "passos_totais": int(total_steps)}
    print(f"[SWARM] limiar={thr:.2f} avenidas={_km/1000:.1f} km segmentos={len(edges)} componentes={len(_comps)}")
    os.makedirs(OUT_DIR, exist_ok=True)
    np.save(os.path.join(OUT_DIR, f"pheromone_{args.crop}.npy"), pher_np)

    # ---- preview
    S = 1500
    sc = S / (crop_box[2] - crop_box[0])
    def T(x, y):
        return ((x - crop_box[0]) * sc, (y - crop_box[1]) * sc)
    img = Image.new("RGB", (S, S), (22, 26, 22))
    d = ImageDraw.Draw(img, "RGBA")
    # fundo DEM (sombreado simples por cota)
    _hn = ((Hc - Hc.min()) / max(1e-6, (Hc.max() - Hc.min())) * 255).astype(np.uint8)
    for iy in range(Hh):
        for ix in range(W):
            v = int(_hn[iy, ix])
            x0, y0 = ix * CELL * sc, iy * CELL * sc
            d.rectangle([x0, y0, x0 + CELL * sc + 1, y0 + CELL * sc + 1],
                        fill=(30 + v // 3, 38 + v // 3, 30 + v // 4))
    for (_mbx, _mby), _mcode in zones.items():
        if _mcode == "MAT":
            _x0, _y0 = T(_mbx * 250, _mby * 250); _x1, _y1 = T((_mbx + 1) * 250, (_mby + 1) * 250)
            d.rectangle([_x0, _y0, _x1, _y1], outline=(90, 110, 90, 120), width=1)
    # calor do feromonio (acima de 35% do limiar)
    _cell_px = CELL * sc
    for iy in range(Hh):
        for ix in range(W):
            _pv = field[iy, ix]
            if _pv > thr * 0.35:
                _a = min(1.0, _pv / max(thr, 1e-6))
                d.rectangle([ix * _cell_px, iy * _cell_px, ix * _cell_px + _cell_px + 1, iy * _cell_px + _cell_px + 1],
                            fill=(255, int(140 * _a), int(40 * (1 - _a)), int(200 * _a)))
    for gp in gw.as_polys(river_zone):
        d.polygon([T(x, y) for x, y in gp.exterior.coords], fill=(70, 130, 200, 120))
    for _ms in hydro_info.get("corregos_derivados", []):
        _pp = _ms.get("pts", [])
        if len(_pp) >= 2:
            d.line([T(x, y) for x, y in _pp], fill=(110, 190, 255, 230), width=2)
    for ob in obstacles:
        d.polygon([T(x, y) for x, y in ob.exterior.coords], outline=(255, 70, 70, 255), width=2)
    try:
        for _pts_bb, _w_bb in gw.load_backbone():
            if all(crop_box[0] <= x < crop_box[2] and crop_box[1] < crop_box[3] for x, _y in _pts_bb[:1]):
                d.line([T(x, y) for x, y in _pts_bb], fill=(170, 170, 170, 130), width=1)
    except Exception:
        pass
    for _pts_e, _w_e, _f_e in edges:
        d.line([T(x, y) for x, y in _pts_e], fill=(255, 45, 45, 255), width=2)
    for (pxx, pyy) in last_pois:
        _pxx, _pyy = T(pxx, pyy)
        d.ellipse([_pxx - 3, _pyy - 3, _pxx + 3, _pyy + 3], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    d.text((12, 9), f"SWARM MARCO1 — avenidas {_km/1000:.1f} km (vermelho) | feromonio limiar p{args.pct:.0f}={thr:.1f} | obstaculos virtuais em vermelho | POIs brancos",
           fill=(235, 225, 200))
    os.makedirs(OUT_DIR, exist_ok=True)
    out_png = os.path.join(OUT_DIR, f"preview_swarm_{args.crop}.png")
    img.save(out_png)
    with open(os.path.join(OUT_DIR, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)
    print(f"[SWARM] preview={out_png} stats={stats}")


if __name__ == "__main__":
    main()
