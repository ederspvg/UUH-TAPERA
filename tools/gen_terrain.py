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
        h = h * (1.0 - road_mask * 0.9) + 0.18 * (road_mask * 0.9)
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

    h = np.clip(h, 0.0, 1.0)
    h16 = (h * 65535.0).astype(np.uint16)
    Image.fromarray(h16).save(os.path.join(out_dir, f"{zone}_height16.png"))  # Pillow 13: mode="I;16" explicito quebra no fromarray (Spike S0.4)

    gy, gx = np.gradient(h)
    slope = np.clip(np.sqrt(gx * gx + gy * gy) * 18.0, 0.0, 1.0)
    rock = np.clip((slope - 0.30) * 2.5, 0.0, 1.0)
    road = road_mask * (1.0 - rock)
    mud = np.clip(1.0 - road - rock, 0.0, 1.0)
    splat = np.stack([mud, road, rock], axis=-1)
    Image.fromarray((np.clip(splat, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGB").save(
        os.path.join(out_dir, f"{zone}_splat.png")
    )

    rng = np.random.default_rng(seed + 500)
    trees: list[dict[str, float]] = []
    for _ in range(420):
        px = int(rng.integers(12, size - 12))
        py = int(rng.integers(12, size - 12))
        if road_mask[py, px] > 0.15 or slope[py, px] > 0.55 or dist_center[py, px] < flat_radius:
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
