#!/usr/bin/env python3
"""
tools/gen_terrain.py
Uso:
  python tools/gen_terrain.py --all --out assets/terrain --size 513
"""
import argparse
import json
import os
import numpy as np
from PIL import Image


def fbm_2d(size: int, octaves: int = 6, base_res: int = 4, seed: int = 1986) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    for i in range(octaves):
        res = min(size, base_res * (2 ** i))
        grid = rng.random((res, res), dtype=np.float32)
        up = np.asarray(
            Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize((size, size), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        acc += up * amp
        total += amp
        amp *= 0.5
    acc /= max(total, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def seg_closest_dist(wx: np.ndarray, wz: np.ndarray, ax: float, az: float, bx: float, bz: float):
    """Distancia (m) e ponto mais proximo do segmento AB para cada pixel (grade world X/Z)."""
    dx, dz = bx - ax, bz - az
    length2 = max(dx * dx + dz * dz, 1e-9)
    t = np.clip(((wx - ax) * dx + (wz - az) * dz) / length2, 0.0, 1.0)
    cx = ax + t * dx
    cz = az + t * dz
    return np.sqrt((wx - cx) ** 2 + (wz - cz) ** 2), cx, cz


def box_blur(h: np.ndarray, radius: int) -> np.ndarray:
    """Blur de caixa por soma cumulativa (bordas replicadas)."""
    pad = np.pad(h, radius, mode="edge")
    c = np.pad(pad, ((1, 0), (1, 0)), mode="constant").cumsum(axis=0).cumsum(axis=1)
    k = 2 * radius + 1
    out = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / float(k * k)
    return out[: h.shape[0], : h.shape[1]]


def street_masks(plan: dict, wx: np.ndarray, wz: np.ndarray) -> dict:
    """Mascaras rasterizadas da planta (UPD-082): blends de asfalto novo/gasto, calcada,
    corredor de achatamento e folga (dist - semi-largura) p/ exclusao de arvores."""
    novo = np.zeros_like(wx)
    gasto = np.zeros_like(wx)
    calcada = np.zeros_like(wx)
    corredor = np.zeros_like(wx)
    folga = np.full_like(wx, 1e6)
    side_vecs = {"leste": (1.0, 0.0), "oeste": (-1.0, 0.0), "norte": (0.0, -1.0), "sul": (0.0, 1.0)}
    for st in plan.get("streets", []):
        half = float(st["largura_m"]) * 0.5
        pts = st["points"]
        dmin = np.full_like(wx, 1e6)
        cxg = np.zeros_like(wx)
        czg = np.zeros_like(wx)
        for i in range(len(pts) - 1):
            d, cx, cz = seg_closest_dist(wx, wz, float(pts[i][0]), float(pts[i][1]), float(pts[i + 1][0]), float(pts[i + 1][1]))
            upd = d < dmin
            dmin = np.where(upd, d, dmin)
            cxg = np.where(upd, cx, cxg)
            czg = np.where(upd, cz, czg)
        blend = np.clip(1.0 - (dmin - (half - 0.8)) / 1.6, 0.0, 1.0)
        if st["classe"] == "asfalto_novo":
            novo = np.maximum(novo, blend)
        else:
            gasto = np.maximum(gasto, blend)
        corredor = np.maximum(corredor, np.clip(1.0 - (dmin - (half + 1.5)) / 3.5, 0.0, 1.0))
        folga = np.minimum(folga, dmin - half)
        sw = st.get("calcadas")
        if sw:
            sw_w = float(sw["largura_m"])
            lados = sw["lados"]
            names = ["leste", "oeste", "norte", "sul"] if lados == "ambos" else [lados]
            band = np.clip((dmin - (half - 0.4)) / 0.8, 0.0, 1.0) * np.clip(((half + sw_w + 0.4) - dmin) / 0.8, 0.0, 1.0)
            side_ok = np.ones_like(wx, dtype=bool)
            for nm in names:
                vx, vz = side_vecs[nm]
                lat = (wx - cxg) * vx + (wz - czg) * vz
                side_ok = side_ok | (lat > 0)
            calcada = np.maximum(calcada, band * side_ok)
    # UPD-091 (correcao do Mestre): calcada NAO cruza asfalto — nos cruzamentos a
    # faixa de uma rua era desenhada por cima da pista da outra. folga<0 = dentro
    # de alguma pista (qualquer rua); suprime a calcada ai (rampa de 0,8 m na borda).
    calcada = calcada * np.clip((folga + 0.2) / 0.8, 0.0, 1.0)
    return {"novo": novo, "gasto": gasto, "calcada": calcada, "corredor": corredor, "folga": folga}


def generate_zone_terrain(zone: str, size: int, world_size: float, max_height: float, seed: int, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    y_i, x_i = np.mgrid[0:size, 0:size]
    nx = (x_i / (size - 1)) * 2.0 - 1.0
    ny = (y_i / (size - 1)) * 2.0 - 1.0

    fbm = fbm_2d(size, octaves=6, base_res=4, seed=seed)
    ridge = 1.0 - np.abs(fbm * 2.0 - 1.0)
    dist_center = np.sqrt(nx * nx + ny * ny)
    road_curve_x = 0.14 * np.sin(ny * 3.2)
    road_mask = np.clip(1.0 - (np.abs(nx - road_curve_x) / 0.07), 0.0, 1.0)

    if zone == "z01_cidade_osasco":
        # Centro urbano plano estilo Osasco-SP cercado pelos morros sombrios da Serra
        hills = np.clip((dist_center - 0.30) * 1.45, 0.0, 1.0) ** 1.6
        h = 0.18 + hills * (0.45 * fbm + 0.35 * ridge) + 0.015 * fbm
        flat_city = np.clip(1.0 - dist_center / 0.34, 0.0, 1.0)
        h = h * (1.0 - flat_city * 0.94) + 0.18 * (flat_city * 0.94)
        # UPD-082: sem a curva senoidal antiga — o achatamento segue os corredores da planta (z01_cityplan.json)
        flat_radius = 0.28
    elif zone == "z02_morro_velho":
        # Colina isolada com platô no topo para o Antigo Casarão do Morro Velho
        slope_hill = np.clip(1.0 - dist_center * 0.85, 0.0, 1.0)
        plateau = np.clip(1.0 - dist_center / 0.20, 0.0, 1.0)
        h = 0.15 + slope_hill * 0.32 + 0.12 * fbm
        h = h * (1.0 - plateau * 0.9) + 0.42 * (plateau * 0.9)
        h = h * (1.0 - road_mask * 0.5) + 0.28 * (road_mask * 0.5)
        flat_radius = 0.18
    elif zone == "z03_estacao":
        # Corredor ferroviário Leste-Oeste estilo Paranapiacaba com taludes íngremes
        corridor = np.clip(1.0 - np.abs(ny) / 0.26, 0.0, 1.0)
        h = 0.20 + (1.0 - corridor) * (0.55 * ridge + 0.25 * fbm)
        road_mask = corridor * 0.72
        flat_radius = 0.24
    elif zone == "z04_mata_catacumbas":
        # Selva fechada com depressão para entrada das galerias fluviais e catacumbas
        h = 0.22 + 0.55 * ridge + 0.20 * fbm
        h = h * (1.0 - road_mask * 0.7) + 0.24 * (road_mask * 0.7)
        flat_radius = 0.14
    else:  # z05_usina_atlantica
        # Vale com barragem/depressão alagada e paredes da Serra do Mar
        valley = np.clip(dist_center / 0.45, 0.0, 1.0)
        h = 0.14 + valley * (0.55 * ridge + 0.25 * fbm)
        h = h * (1.0 - road_mask * 0.65) + 0.20 * (road_mask * 0.65)
        flat_radius = 0.22

    # UPD-082: planta baixa da Z01 — achata os corredores de rua e rasteriza o splat por classe
    plan_masks = None
    if zone == "z01_cidade_osasco":
        plan_path = os.path.join(out_dir, "z01_cityplan.json")
        if os.path.exists(plan_path):
            with open(plan_path, encoding="utf-8") as fp:
                plan = json.load(fp)
            wx = (x_i / (size - 1) - 0.5) * world_size
            wz = (y_i / (size - 1) - 0.5) * world_size
            plan_masks = street_masks(plan, wx.astype(np.float32), wz.astype(np.float32))
            blurred = box_blur(h, 10)
            corr = plan_masks["corredor"] * 0.85
            h = h * (1.0 - corr) + blurred * corr

    h = np.clip(h, 0.0, 1.0)
    h16 = (h * 65535.0).astype(np.uint16)
    Image.fromarray(h16).save(os.path.join(out_dir, f"{zone}_height16.png"))  # Pillow 13: mode="I;16" explicito quebra no fromarray (Spike S0.4)

    gy, gx = np.gradient(h)
    slope = np.clip(np.sqrt(gx * gx + gy * gy) * 18.0, 0.0, 1.0)
    if plan_masks is not None:
        # Canais do splat v2 (loader UPD-082): R=mata base, G=asfalto novo, B=asfalto gasto, A=calcada
        g_ch = plan_masks["novo"] * (1.0 - plan_masks["calcada"])
        b_ch = plan_masks["gasto"] * (1.0 - plan_masks["calcada"])
        a_ch = plan_masks["calcada"]
        mud = np.clip(1.0 - np.maximum(np.maximum(g_ch, b_ch), a_ch), 0.0, 1.0)
        splat = np.stack([mud, g_ch, b_ch, a_ch], axis=-1)
        Image.fromarray((np.clip(splat, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGBA").save(
            os.path.join(out_dir, f"{zone}_splat.png")
        )
    else:
        rock = np.clip((slope - 0.30) * 2.5, 0.0, 1.0)
        road = road_mask * (1.0 - rock)
        mud = np.clip(1.0 - road - rock, 0.0, 1.0)
        splat = np.stack([mud, road, rock, np.zeros_like(mud)], axis=-1)
        Image.fromarray((np.clip(splat, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGBA").save(
            os.path.join(out_dir, f"{zone}_splat.png")
        )

    rng = np.random.default_rng(seed + 500)
    trees: list[dict[str, float]] = []
    for _ in range(420):
        px = int(rng.integers(12, size - 12))
        py = int(rng.integers(12, size - 12))
        if road_mask[py, px] > 0.15 or slope[py, px] > 0.55 or dist_center[py, px] < flat_radius:
            continue
        if plan_masks is not None and plan_masks["folga"][py, px] < 2.0:
            continue
        wx = (px / (size - 1) - 0.5) * world_size
        wz = (py / (size - 1) - 0.5) * world_size
        wy = float(h[py, px]) * max_height
        trees.append({
            "x": round(wx, 2),
            "y": round(wy, 2),
            "z": round(wz, 2),
            "scale": round(float(rng.uniform(0.85, 1.50)), 2),
            "rot_y": round(float(rng.uniform(0.0, 6.28)), 2),
        })

    meta = {
        "zone": zone,
        "world_size": world_size,
        "max_height": max_height,
        "center_y": round(float(h[size // 2, size // 2]) * max_height, 3),
        "tree_spawns": trees,
    }
    with open(os.path.join(out_dir, f"{zone}_meta.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, indent=2)
    print(f"[TERRAIN OK] {zone}: height16 + splat + {len(trees)} árvores mapeadas")


def main() -> None:
    zones = ["z01_cidade_osasco", "z02_morro_velho", "z03_estacao", "z04_mata_catacumbas", "z05_usina_atlantica"]
    parser = argparse.ArgumentParser()
    parser.add_argument("--zone", type=str, default="z01_cidade_osasco", choices=zones)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=str, default="assets/terrain")
    parser.add_argument("--size", type=int, default=513)
    parser.add_argument("--world-size", type=float, default=256.0)
    parser.add_argument("--max-height", type=float, default=28.0)
    parser.add_argument("--seed", type=int, default=1986)
    args = parser.parse_args()

    targets = zones if args.all else [args.zone]
    for idx, z in enumerate(targets):
        generate_zone_terrain(z, args.size, args.world_size, args.max_height, args.seed + idx * 77, args.out)


if __name__ == "__main__":
    main()
