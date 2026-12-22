#!/usr/bin/env python3
"""
tools/make_texture_maps.py — mapas derivados de um albedo (UPD-088).

Uso como CLI:
  python tools/make_texture_maps.py --albedo assets/textures/foo_albedo.png [--seamless] [--normal-strength 3.0]
Uso como biblioteca:
  from make_texture_maps import derive_maps
  derive_maps("foo_albedo.png")  # grava foo_normal.png + foo_roughness.png ao lado

- seamless: blend de bordas com copia deslocada (tileavel sem emenda visivel).
- normal: Sobel sobre a luminancia (gradiente com wrap p/ tilear junto).
- roughness: luminancia remapeada p/ faixa [rough_lo, rough_hi].
"""
import argparse
import os

import numpy as np
from PIL import Image


def load_rgb(path: str) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0


def save_rgb(arr: np.ndarray, path: str) -> None:
    Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGB").save(path)


def make_seamless(arr: np.ndarray, band_frac: float = 0.12) -> np.ndarray:
    """Blend de bordas com a imagem rolada de meia-largura (torna tileavel)."""
    h, w = arr.shape[:2]
    band_x = max(2, int(w * band_frac))
    band_y = max(2, int(h * band_frac))
    rolled = np.roll(arr, shift=(h // 2, w // 2), axis=(0, 1))
    wx = np.clip(1.0 - np.minimum(np.arange(w), w - 1 - np.arange(w)) / band_x, 0.0, 1.0)
    wy = np.clip(1.0 - np.minimum(np.arange(h), h - 1 - np.arange(h)) / band_y, 0.0, 1.0)
    weight = np.maximum(wx[None, :], wy[:, None])[..., None]
    return arr * (1.0 - weight) + rolled * weight


def sobel_normal(height: np.ndarray, strength: float = 3.0) -> np.ndarray:
    """Normal tangente-escala a partir da altura (luminancia), gradiente com wrap."""
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * strength
    gy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * strength
    nx, ny, nz = -gx, gy, np.ones_like(height)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)


def roughness_from_lum(albedo: np.ndarray, lo: float = 0.45, hi: float = 0.95) -> np.ndarray:
    lum = albedo.mean(axis=2, keepdims=True)
    r = lo + (1.0 - lum) * (hi - lo)
    return np.repeat(np.clip(r, 0.0, 1.0), 3, axis=2)


def derive_maps(albedo_path: str, seamless: bool = False, normal_strength: float = 3.0,
                rough_lo: float = 0.45, rough_hi: float = 0.95) -> dict:
    arr = load_rgb(albedo_path)
    if seamless:
        arr = make_seamless(arr)
        save_rgb(arr, albedo_path)  # albedo tileavel substitui o original no mesmo caminho
    lum = arr.mean(axis=2)
    normal = sobel_normal(lum, normal_strength)
    rough = roughness_from_lum(arr, rough_lo, rough_hi)
    base, _ext = os.path.splitext(albedo_path)
    stem = base[:-len("_albedo")] if base.endswith("_albedo") else base
    n_path = stem + "_normal.png"
    r_path = stem + "_roughness.png"
    save_rgb(normal, n_path)
    save_rgb(rough, r_path)
    return {"albedo": albedo_path, "normal": n_path, "roughness": r_path}


def main() -> None:
    ap = argparse.ArgumentParser(description="Derivar normal/roughness de um albedo")
    ap.add_argument("--albedo", type=str, required=True)
    ap.add_argument("--seamless", action="store_true", help="torna o albedo tileavel (blend de bordas)")
    ap.add_argument("--normal-strength", type=float, default=3.0)
    ap.add_argument("--rough-lo", type=float, default=0.45)
    ap.add_argument("--rough-hi", type=float, default=0.95)
    args = ap.parse_args()
    out = derive_maps(args.albedo, seamless=args.seamless, normal_strength=args.normal_strength,
                      rough_lo=args.rough_lo, rough_hi=args.rough_hi)
    print(f"[TEXMAPS OK] normal={out['normal']} roughness={out['roughness']}"
          + (" (albedo tileavel regravado)" if args.seamless else ""))


if __name__ == "__main__":
    main()
