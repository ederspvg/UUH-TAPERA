#!/usr/bin/env python3
"""
tools/gen_textures.py
Uso:
  python tools/gen_textures.py --all --out assets/textures --size 512
"""
import argparse
import os
import numpy as np
from PIL import Image


def tileable_fbm(size: int, octaves: int = 5, base_res: int = 4, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total_amp = 0.0
    for i in range(octaves):
        grid_res = min(size, base_res * (2 ** i))
        noise_small = rng.random((grid_res, grid_res), dtype=np.float32)
        padded = np.pad(noise_small, 2, mode="wrap")
        img = Image.fromarray((padded * 255.0).astype(np.uint8), mode="L")
        scale = size / grid_res
        up_size = int(round((grid_res + 4) * scale))
        up = np.asarray(img.resize((up_size, up_size), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
        crop_offset = int(round(2 * scale))
        layer = up[crop_offset:crop_offset + size, crop_offset:crop_offset + size]
        if layer.shape != (size, size):
            layer = np.asarray(
                Image.fromarray((layer * 255.0).astype(np.uint8)).resize((size, size), Image.Resampling.BILINEAR),
                dtype=np.float32,
            ) / 255.0
        acc += layer * amp
        total_amp += amp
        amp *= 0.5
    acc /= max(total_amp, 1e-6)
    return np.clip((acc - acc.min()) / max(acc.max() - acc.min(), 1e-6), 0.0, 1.0)


def height_to_normal(height: np.ndarray, strength: float = 5.2) -> np.ndarray:
    p = np.pad(height, 1, mode="wrap")
    dx = ((p[:-2, 2:] + 2.0 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[1:-1, :-2] + p[2:, :-2])) * strength
    dy = ((p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[:-2, 1:-1] + p[:-2, 2:])) * strength
    nx, ny, nz = -dx, -dy, np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    rgb = np.stack([(nx / norm) * 0.5 + 0.5, (ny / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def apply_noir_european_ink(base: np.ndarray, height: np.ndarray, size: int, mood: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Aplica estética 2D europeia / Wolf Among Us / Gotham / Bloodstained:
    - Bandas cinematográficas + sombras profundas em preto absoluto
    - Hachuras de nanquim nos vales
    - Realce de borda de caneta + color grading (cyberpunk neon / gótico tropical)
    """
    y_idx, x_idx = np.mgrid[0:size, 0:size]
    hatch1 = (((x_idx + y_idx) % 8) < 2).astype(np.float32)
    hatch2 = (((x_idx - y_idx) % 14) < 1).astype(np.float32)
    ink = np.clip(hatch1 * 0.6 + hatch2 * 0.5, 0.0, 1.0)

    quant = np.floor(base * 5.0) / 5.0
    styled = base * 0.40 + quant * 0.60

    shadow_mask = np.clip((0.40 - height) * 3.4, 0.0, 1.0)[..., None]
    # Preto quase absoluto nos sulcos e sombras pintadas
    styled = styled * (1.0 - shadow_mask * 0.85)
    styled = styled * (1.0 - shadow_mask * ink[..., None] * 0.88)

    if mood == "cyberpunk":
        styled[..., 2] = np.clip(styled[..., 2] * 1.20 + shadow_mask[..., 0] * 0.02, 0.0, 1.0)
        styled[..., 0] = np.clip(styled[..., 0] * 1.06, 0.0, 1.0)
    elif mood == "tropical":
        styled[..., 1] = np.clip(styled[..., 1] * 1.16, 0.0, 1.0)
        styled[..., 2] = np.clip(styled[..., 2] * 1.08, 0.0, 1.0)
        styled[..., 0] = np.clip(styled[..., 0] * 0.88, 0.0, 1.0)
    elif mood == "gothic":
        # Contraste carmesim/ferrugem sombrio (Casarão / Catacumbas / Bloodstained)
        styled[..., 0] = np.clip(styled[..., 0] * 1.12, 0.0, 1.0)
        styled[..., 2] = np.clip(styled[..., 2] * 1.05, 0.0, 1.0)

    gx = np.abs(np.roll(height, -1, axis=1) - height)
    gy = np.abs(np.roll(height, -1, axis=0) - height)
    edge = np.clip((gx + gy - 0.045) * 15.0, 0.0, 1.0)[..., None]
    styled = styled * (1.0 - edge * 0.80)
    return np.clip(styled, 0.0, 1.0), height


def generate_preset(preset: str, size: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    fbm1 = tileable_fbm(size, octaves=5, base_res=4, seed=seed)
    fbm2 = tileable_fbm(size, octaves=4, base_res=8, seed=seed + 101)
    y_idx, x_idx = np.mgrid[0:size, 0:size]
    mood = "tropical"

    if preset == "concrete_mold":
        height = 0.65 * fbm1 + 0.35 * fbm2
        mold = np.clip((fbm2 - 0.54) * 3.0, 0.0, 1.0)
        base = np.stack([
            0.30 + 0.16 * fbm1 - 0.14 * mold,
            0.33 + 0.15 * fbm1 - 0.03 * mold,
            0.34 + 0.14 * fbm1 - 0.12 * mold,
        ], axis=-1)
        rough = np.clip(0.84 - 0.35 * mold + 0.1 * fbm2, 0.22, 0.98)

    elif preset == "osasco_neon_wall":
        # UPD-084: concreto urbano escuro desgastado (painéis + manchas sutis).
        # Antes: blobs magenta saturados do grafite — a "luz roxa espectral" das paredes.
        mood = "cyberpunk"
        panel_seam = (((x_idx % (size // 4)) < 3) | ((y_idx % (size // 2)) < 3)).astype(np.float32)
        stain = np.clip((fbm2 - 0.66) * 2.4, 0.0, 1.0) * 0.5
        graffiti = np.clip((fbm2 - 0.82) * 3.0, 0.0, 1.0) * 0.35
        height = (1.0 - panel_seam) * (0.62 + 0.28 * fbm1) + panel_seam * 0.30
        # Cinza neutro suave (sem posterizar — ver bypass no fim do gerador, UPD-085)
        gray = 0.38 + 0.12 * fbm1 - 0.08 * stain
        base = np.stack([gray, gray, gray], axis=-1)
        base[..., 1] = np.clip(base[..., 1] + 0.03 * graffiti, 0.0, 1.0)
        base = base * (1.0 - panel_seam[:, :, None] * 0.35)
        rough = np.clip(0.72 - 0.25 * panel_seam + 0.1 * stain, 0.25, 0.95)

    elif preset == "gothic_plaster":
        # Reboco antigo descascado para Casarão do Morro Velho e Criptas
        mood = "gothic"
        peel = np.clip((fbm1 - 0.52) * 3.5, 0.0, 1.0)
        height = 0.6 * fbm2 + 0.4 * peel
        base = np.stack([
            0.36 * (1.0 - peel) + 0.24 * peel,
            0.30 * (1.0 - peel) + 0.16 * peel,
            0.28 * (1.0 - peel) + 0.15 * peel,
        ], axis=-1)
        rough = np.clip(0.82 + 0.12 * peel, 0.4, 0.98)

    elif preset == "brick_railway":
        mood = "gothic"
        rows, cols = 8, 4
        bh, bw = size // rows, size // cols
        row_id = y_idx // bh
        x_shifted = (x_idx + (row_id % 2) * (bw // 2)) % size
        mortar = (((y_idx % bh) < 3) | ((x_shifted % bw) < 3)).astype(np.float32)
        height = (1.0 - mortar) * (0.65 + 0.35 * fbm1) + mortar * (0.18 + 0.15 * fbm2)
        bvar = ((row_id * 17 + (x_shifted // bw) * 31) % 7) / 25.0
        base = np.stack([
            (1.0 - mortar) * (0.45 + bvar + 0.12 * fbm1) + mortar * 0.18,
            (1.0 - mortar) * (0.19 + bvar * 0.5 + 0.08 * fbm1) + mortar * 0.18,
            (1.0 - mortar) * (0.17 + 0.06 * fbm1) + mortar * 0.20,
        ], axis=-1)
        rough = np.clip(0.76 + 0.18 * mortar + 0.08 * fbm2, 0.4, 0.98)

    elif preset == "rusted_iron":
        mood = "gothic"
        streaks = tileable_fbm(size, octaves=5, base_res=2, seed=seed + 7)
        rust = np.clip((fbm1 * 0.6 + streaks * 0.4 - 0.35) * 2.2, 0.0, 1.0)
        height = 0.5 * fbm2 + 0.5 * rust
        base = np.stack([
            0.15 * (1.0 - rust) + 0.50 * rust,
            0.18 * (1.0 - rust) + 0.21 * rust,
            0.22 * (1.0 - rust) + 0.10 * rust,
        ], axis=-1)
        rough = np.clip(0.32 + 0.60 * rust, 0.2, 0.96)

    elif preset == "wood_rotten":
        mood = "gothic"
        grain = np.sin((x_idx / size) * 48.0 * np.pi + fbm1 * 10.0) * 0.5 + 0.5
        plank = ((x_idx % (size // 4)) < 2).astype(np.float32)
        height = grain * 0.6 + fbm2 * 0.4 - plank * 0.38
        base = np.stack([
            0.28 + 0.12 * grain - 0.14 * plank,
            0.19 + 0.09 * grain - 0.10 * plank,
            0.14 + 0.06 * grain - 0.07 * plank,
        ], axis=-1)
        rough = np.clip(0.75 + 0.2 * fbm2, 0.45, 0.98)

    elif preset == "forest_mud":
        mood = "tropical"
        height = 0.7 * fbm1 + 0.3 * fbm2
        puddle = np.clip((0.38 - height) * 4.0, 0.0, 1.0)
        base = np.stack([
            0.14 + 0.10 * fbm2 - 0.08 * puddle,
            0.18 + 0.16 * fbm1 - 0.07 * puddle,
            0.10 + 0.08 * fbm2 - 0.05 * puddle,
        ], axis=-1)
        rough = np.clip(0.88 - 0.75 * puddle, 0.10, 0.98)

    elif preset == "foliage_atlantic":
        mood = "tropical"
        vein = np.abs(np.sin((x_idx / size) * 18.0 * np.pi + fbm1 * 4.0))
        height = 0.5 * fbm1 + 0.5 * vein
        base = np.stack([
            0.05 + 0.06 * fbm2,
            0.26 + 0.24 * fbm1 + 0.10 * vein,
            0.11 + 0.09 * fbm2,
        ], axis=-1)
        rough = np.clip(0.65 + 0.25 * fbm2, 0.3, 0.95)

    elif preset == "lab_tile":
        mood = "cyberpunk"
        tile = size // 8
        grout = (((x_idx % tile) < 2) | ((y_idx % tile) < 2)).astype(np.float32)
        grime = np.clip((fbm1 - 0.48) * 2.4, 0.0, 1.0)
        height = (1.0 - grout) * 0.8 + grout * 0.2 - grime * 0.15
        base = np.stack([
            (1.0 - grout) * (0.50 - 0.26 * grime) + grout * 0.12,
            (1.0 - grout) * (0.64 - 0.20 * grime) + grout * 0.16,
            (1.0 - grout) * (0.66 - 0.22 * grime) + grout * 0.20,
        ], axis=-1)
        rough = np.clip(0.18 + 0.55 * grime + 0.2 * grout, 0.12, 0.95)

    elif preset == "cobble_road":
        mood = "cyberpunk"
        grid_x = np.sin((x_idx / size) * 20.0 * np.pi + fbm2 * 2.0)
        grid_y = np.sin((y_idx / size) * 20.0 * np.pi + fbm1 * 2.0)
        stone = np.clip((grid_x * grid_y + 0.4) * 1.2, 0.0, 1.0)
        height = stone * (0.65 + 0.35 * fbm1)
        base = np.stack([
            0.14 + 0.14 * stone + 0.06 * fbm2,
            0.15 + 0.14 * stone + 0.06 * fbm2,
            0.20 + 0.17 * stone + 0.07 * fbm2,
        ], axis=-1)
        rough = np.clip(0.24 + 0.58 * (1.0 - stone), 0.12, 0.95)

    else:
        raise ValueError(f"Preset desconhecido: {preset}")

    if preset == "osasco_neon_wall":
        # UPD-085: parede de concreto lisa — o posterizado do pipeline noir manchava de roxo
        albedo_u8 = np.clip(base * 255.0, 0, 255).astype(np.uint8)
    else:
        base, height = apply_noir_european_ink(base, height, size, mood=mood)
        albedo_u8 = np.clip(base * 255.0, 0, 255).astype(np.uint8)
    normal_u8 = height_to_normal(height, strength=5.4)
    rough_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    return albedo_u8, normal_u8, rough_u8


def main() -> None:
    presets = [
        "concrete_mold", "osasco_neon_wall", "gothic_plaster", "brick_railway",
        "rusted_iron", "wood_rotten", "forest_mud", "foliage_atlantic",
        "lab_tile", "cobble_road",
    ]
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", type=str, default="concrete_mold", choices=presets)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=str, default="assets/textures")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    targets = presets if args.all else [args.preset]
    for idx, name in enumerate(targets):
        albedo, normal, rough = generate_preset(name, args.size, args.seed + idx * 13)
        Image.fromarray(albedo, mode="RGB").save(os.path.join(args.out, f"{name}_albedo.png"))
        Image.fromarray(normal, mode="RGB").save(os.path.join(args.out, f"{name}_normal.png"))
        Image.fromarray(rough, mode="L").save(os.path.join(args.out, f"{name}_roughness.png"))
        print(f"[TEXTURE NOIR OK] {name} ({args.size}x{args.size})")


if __name__ == "__main__":
    main()
