#!/usr/bin/env python3
"""Rerun R3 ([UPD-342]): pintura raster a 1 m (5000x5000) + mapa em camadas.

Consome o campo R2 (data/swarm_rerun/pheromone.npy, dominio oeste) com
extracao por percentil (padrao 80, como a varredura do UPD-341) e pinta o
mapa absoluto de superficie + subterraneo:

Superficie (map_surface_1m.npy, uint8; linha 0 = NORTE, coluna = leste):
  1 serra/mata (leste x>x-max, sem agua) | 2 solo urbanizavel (oeste)
  3 via | 4 ponte (via sobre agua 10-25 m) | 5 agua (rio/lago >10 m)
  6 parque linear / canal aberto (corrego <=10 m sem via, so no oeste)
  7 zona proibida (formas geometricas do R2, so no oeste)
Subterraneo (map_underground_1m.npy, uint8):
  1 galeria de corrego canalizado (<10 m sob via ou parque linear, oeste)
  (tuneis/redes procedurais entram em etapas proprias; nada inventado aqui)

Regras duras aplicadas na pintura (medidas no stats): via nunca dentro de
zona proibida, via nunca sobre agua >25 m margem-a-margem (ponte so no
cruzamento estreito), zero via/lote no leste. Obstaculos reproduzidos da
seed do R2 via gen_obstacles (mesma reproducao medida no UPD-341).

Uso: python tools/gen_rerun_raster.py [--percentile 80 --seed 20261228
     --x-max 2500 --out data/rerun_raster]
Saida: {map_surface_1m.npy, map_underground_1m.npy, stats.json} +
evidencias/rerun_raster/preview_rerun_raster.png (superficie | subterraneo).
"""
import argparse, json, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_tapera_world as gw  # noqa: E402
from gen_swarm_rerun import gen_obstacles, CELL  # noqa: E402

SURF = {1: "serra_mata", 2: "solo_urbanizavel", 3: "via", 4: "ponte",
        5: "agua", 6: "parque_linear_canal", 7: "zona_proibida"}
RGB = {1: (44, 62, 40), 2: (150, 138, 105), 3: (235, 60, 50), 4: (255, 170, 60),
       5: (60, 120, 210), 6: (90, 200, 180), 7: (180, 40, 180)}


def up10(a):
    return np.repeat(np.repeat(a, 10, axis=0), 10, axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "terrain_tapera_agua.npy"))
    ap.add_argument("--pheromone", default=os.path.join(ROOT, "data", "swarm_rerun", "pheromone.npy"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "rerun_raster"))
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=False,
                    help="etapa Pintura raster 1 m do FLUXO_RERUN2; rodada atual: DESLIGADA (default False)")
    ap.add_argument("--percentile", type=float, default=80.0)
    ap.add_argument("--x-max", type=float, default=2500.0)
    ap.add_argument("--obstacles", type=int, default=96)
    args = ap.parse_args()
    if not args.ativo:
        print("[RASTER] etapa DESATIVADA (--no-ativo / default): nada gerado", flush=True)
        return
    os.makedirs(args.out, exist_ok=True)

    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    pher = np.load(args.pheromone).astype(np.float32)
    Hh, W = H.shape
    size_m = W * CELL
    assert water.shape == H.shape == pher.shape
    gy, gx = np.gradient(H, CELL)
    grade = np.hypot(gx, gy)
    edtd = ndimage.distance_transform_edt(water)
    width_m = np.where(water, np.maximum(0.0, (2.0 * edtd - 1.0) * CELL), 0.0)
    wide_water = water & (width_m > CELL)
    water_block = water & (width_m > 25.0)

    # obstaculos reproduzidos da seed do R2 (reproducao medida no UPD-341)
    dom_mask = (np.arange(W)[None, :] * CELL < args.x_max) & (grade <= 0.28) & ~wide_water
    ys_d, xs_d = np.nonzero(dom_mask)
    obstacles = gen_obstacles(random.Random(args.seed), args.obstacles,
                              list(zip(xs_d.tolist(), ys_d.tolist())), wide_water,
                              args.x_max, size_m)
    assert len(obstacles) == args.obstacles, f"obstaculos reproduzidos {len(obstacles)} != {args.obstacles}"

    # extracao das avenidas por percentil (mesma do tmp_check do UPD-341)
    field = ndimage.gaussian_filter(pher, 0.8)
    thr = float(np.percentile(field[field > 0], args.percentile))
    _img_obs = Image.new("L", (W, Hh), 0)
    _dr = ImageDraw.Draw(_img_obs)
    for _ob in obstacles:
        _dr.polygon([(x / CELL, y / CELL) for x, y in _ob.exterior.coords], fill=1)
    obs_mask = np.asarray(_img_obs) > 0
    mask = (field >= thr) & ~wide_water & ~obs_mask & ~water_block
    mask[:, int(args.x_max // CELL):] = False
    lab, nn = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
    if nn:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        mask = sizes[lab] >= 40
    skel = gw.prune_spurs(gw.thin_zhang_suen(mask), max_cells=12)
    dgrid = ndimage.distance_transform_edt(mask)
    edges = gw.build_street_graph(skel, CELL, dgrid, np.zeros_like(mask))
    km = 0.0
    for e in edges:
        pts = e[0]
        km += sum(float(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]))
                  for i in range(len(pts) - 1))

    # ---- raster 1 m (5000x5000) ----
    water1 = up10(water); width1 = up10(width_m)
    canal1 = water1 & (width1 <= CELL)
    wide1 = water1 & (width1 > CELL)
    block1 = water1 & (width1 > 25.0)
    east1 = np.zeros((5000, 5000), dtype=bool); east1[:, int(args.x_max):] = True
    west1 = ~east1

    img_obs = Image.new("L", (5000, 5000), 0)
    dr_o = ImageDraw.Draw(img_obs)
    for _ob in obstacles:
        dr_o.polygon([(float(x), float(y)) for x, y in _ob.exterior.coords], fill=1)
    obs1 = (np.asarray(img_obs) > 0) & west1

    img_rd = Image.new("L", (5000, 5000), 0)
    dr_r = ImageDraw.Draw(img_rd)
    for e in edges:
        wtot = int(round(float(np.clip(e[1] if len(e) > 1 else 12.0, 8.0, 22.0))))
        pts = [(float(u), float(v)) for u, v in e[0]]
        if len(pts) >= 2:
            dr_r.line(pts, fill=1, width=wtot, joint="curve")
    road1 = (np.asarray(img_rd) > 0) & west1 & ~obs1 & ~block1

    surf = np.where(east1, 1, 2).astype(np.uint8)
    surf[obs1] = 7
    surf[canal1 & west1] = 6
    surf[wide1] = 5
    surf[water1 & east1] = 5
    surf[road1 & wide1] = 4
    surf[road1 & ~wide1] = 3
    under = np.zeros((5000, 5000), dtype=np.uint8)
    under[canal1 & west1 & (road1 | (surf == 6))] = 1

    np.save(os.path.join(args.out, "map_surface_1m.npy"), surf)
    np.save(os.path.join(args.out, "map_underground_1m.npy"), under)

    def km2(m):
        return round(float(m.sum()) / 1e6, 3)

    stats = {
        "passo": "rerun R3 — pintura raster 1m + mapa em camadas",
        "seed": args.seed, "percentile_extracao": args.percentile, "thr_extracao": round(thr, 3),
        "grade_origem": [W, Hh], "celula_origem_m": CELL, "grade_saida": [5000, 5000], "celula_saida_m": 1.0,
        "convencao_arrays": "linha 0 = NORTE; coluna = leste (x em metros)",
        "dominio": {"x_max_m": args.x_max, "quadrantes_urbanos": ["NW", "SW"], "leste": "so serra/mata/agua (codigos 1/5)"},
        "avenidas_extraidas": {"km": round(km / 1000.0, 1), "segmentos": len(edges)},
        "superficie_km2": {SURF[c]: km2(surf == c) for c in sorted(SURF)},
        "subterraneo_km2": {"galeria_corrego_canalizado": km2(under == 1)},
        "hidro": {
            "agua_total_km2": km2(water1),
            "agua_oeste_km2": km2(water1 & west1), "agua_leste_km2": km2(water1 & east1),
            "canalizavel_le10m_oeste_km2": km2(canal1 & west1),
            "galeria_sob_via_km2": km2((under == 1) & road1),
            "parque_linear_km2": km2(surf == 6),
        },
        "violacoes_medidas": {
            "via_no_leste_celulas": int((road1 & east1).sum()),
            "via_em_zona_proibida_celulas": int((road1 & obs1).sum()),
            "via_em_agua_gt25m_celulas": int((road1 & block1).sum()),
            "ponte_celulas": int((surf == 4).sum()),
        },
        "obstaculos": {"n": len(obstacles),
                       "area_ha": round(sum(p.area for p in obstacles) / 10000.0, 1)},
        "nota_larguras_via": "largura total por segmento = mediana 2*EDT do corredor, clipada em [8,22] m (classes da secao 1.4)",
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)

    # ---- preview: superficie (esq.) | subterraneo (dir.), 1500 px cada ----
    def colorize(arr, under_mode):
        im = np.zeros((5000, 5000, 3), dtype=np.uint8)
        if under_mode:
            im[under == 1] = (70, 210, 255)
        else:
            for c, rgb in RGB.items():
                im[arr == c] = rgb
            im[obs1] = (180, 40, 180)
        return Image.fromarray(im).resize((1500, 1500), Image.NEAREST)

    comp = Image.new("RGB", (3000, 1540), (12, 14, 16))
    comp.paste(colorize(surf, False), (0, 40))
    comp.paste(colorize(under, True), (1500, 40))
    dr_c = ImageDraw.Draw(comp)
    dr_c.text((12, 12), f"R3 SUPERFICIE 1m — avenidas p{args.percentile:g} {stats['avenidas_extraidas']['km']:.1f} km | "
                        "verde=serra/leste solo=oeste vermelho=via laranja=ponte azul=agua ciano=parque linear magenta=proibida",
              fill=(235, 225, 200))
    dr_c.text((1512, 12), "R3 SUBTERRANEO — ciano = galeria de corrego canalizado (<10m sob via/parque linear)",
              fill=(235, 225, 200))
    dr_c.line([(1500, 0), (1500, 1540)], fill=(255, 255, 255), width=3)
    ev = os.path.join(ROOT, "evidencias", "rerun_raster")
    os.makedirs(ev, exist_ok=True)
    out_png = os.path.join(ev, "preview_rerun_raster.png")
    comp.save(out_png)
    print(json.dumps(stats["violacoes_medidas"], ensure_ascii=False))
    print(f"[R3] avenidas={stats['avenidas_extraidas']} superficie_km2={stats['superficie_km2']} "
          f"subterraneo_km2={stats['subterraneo_km2']} hidro={stats['hidro']}")
    print(f"[R3] preview={out_png}")


if __name__ == "__main__":
    main()
