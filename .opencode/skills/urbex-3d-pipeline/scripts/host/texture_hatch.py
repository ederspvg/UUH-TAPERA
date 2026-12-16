"""Urbex stylized 2D textures: cross-hatch ink, grunge, palette posterize, bump.

Pillow/numpy core (OpenCV used opportunistically). Host Python 3.11.

Usage:
  python texture_hatch.py --demo --out output/textures
  python texture_hatch.py --input ref.png --out output/textures
Outputs: *_albedo_hatch.png, *_bump.png, palette.json
"""
import argparse
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

URBEX_PALETTE = {
    "concrete_cold": (74, 82, 92),
    "shadow_ink": (18, 20, 26),
    "rust": (138, 75, 42),
    "amber_lantern": (255, 179, 71),
    "magenta_anomaly": (227, 63, 216),
    "acid_cyan": (64, 224, 208),
    "bone": (216, 205, 184),
    "blood_dim": (122, 32, 40),
    "jacket_teal": (34, 66, 74),
    "canvas_dirty": (92, 82, 68),
}


def make_crosshatch_tile(size=256, spacing=7, width=1, alpha=170):
    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for ang, flip in ((0, False), (90, True)):
        for i in range(-size, size * 2, spacing):
            if flip:
                d.line([(i, 0), (i, size)], fill=(10, 10, 14, alpha), width=width)
            else:
                d.line([(0, i), (size, i)], fill=(10, 10, 14, alpha), width=width)
    return tile


def posterize_to_palette(img, palette):
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    pal = np.array(list(palette.values()), dtype=np.float32)
    flat = arr.reshape(-1, 3)
    idx = np.argmin(((flat[:, None, :] - pal[None, :, :]) ** 2).sum(axis=2), axis=1)
    out = pal[idx].reshape(arr.shape).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def apply_hatch(img, hatch_alpha=200, shadow_threshold=110, hatch_strength=0.75):
    """Multiply cross-hatch into dark areas (inked shadow shading)."""
    base = img.convert("RGB")
    lum = np.asarray(base.convert("L")).astype(np.float32)
    tile = make_crosshatch_tile(size=max(base.size))
    arr = np.asarray(base).astype(np.float32)
    tile_arr = np.asarray(tile).astype(np.float32)
    h, w = lum.shape
    tile_arr = tile_arr[:h, :w]
    ink_mask = np.clip((shadow_threshold - lum) / max(shadow_threshold, 1), 0, 1)
    ink_factor = 1.0 - hatch_strength * ink_mask * (tile_arr[:, :, 3] / 255.0)
    out = np.clip(arr * ink_factor[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def add_grunge(img, seed=7, blotches=260, max_dark=0.45):
    rng = np.random.default_rng(seed)
    w, h = img.size
    noise = Image.fromarray(
        (rng.random((max(h // 16, 2), max(w // 16, 2))) * 255).astype(np.uint8), "L")
    noise = noise.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    n = np.asarray(noise).astype(np.float32) / 255.0
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    factor = 1.0 - max_dark * (1.0 - n)[:, :, None] * (rng.random((h, w, 1)) > 0.35)
    speck = (rng.random((h, w)) > 0.998).astype(np.float32) * 0.5
    out = np.clip(arr * factor - speck[:, :, None] * 120, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def luminance_bump(img):
    return img.convert("L").filter(ImageFilter.GaussianBlur(1))


def demo_image(size=(512, 512)):
    img = Image.new("RGB", size, URBEX_PALETTE["concrete_cold"])
    d = ImageDraw.Draw(img)
    d.rectangle([60, 300, 450, 470], fill=URBEX_PALETTE["jacket_teal"])
    d.ellipse([180, 80, 340, 240], fill=URBEX_PALETTE["rust"])
    d.rectangle([220, 330, 290, 420], fill=URBEX_PALETTE["amber_lantern"])
    for i in range(9):
        d.line([(70 + i * 45, 470), (120 + i * 45, 310)], fill=(20, 20, 24), width=5)
    return img


def process(img, name, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    albedo = apply_hatch(posterize_to_palette(img, URBEX_PALETTE))
    albedo = add_grunge(albedo)
    bump = luminance_bump(albedo)
    albedo_path = os.path.join(out_dir, f"{name}_albedo_hatch.png")
    bump_path = os.path.join(out_dir, f"{name}_bump.png")
    albedo.save(albedo_path)
    bump.save(bump_path)
    palette_path = os.path.join(out_dir, "palette.json")
    with open(palette_path, "w", encoding="utf-8") as fh:
        json.dump(URBEX_PALETTE, fh, indent=2)
    print(f"[hatch] {albedo_path} {bump_path} {palette_path}")
    return albedo_path, bump_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out", default="output/textures")
    args = ap.parse_args()
    if args.demo or not args.input:
        img = demo_image()
        name = "urbex_demo"
    else:
        img = Image.open(args.input).convert("RGB")
        name = os.path.splitext(os.path.basename(args.input))[0]
    process(img, name, args.out)
    print("TEXTURE_SMOKE_PASS")


if __name__ == "__main__":
    try:
        import cv2  # noqa: F401  (optional accelerator; pipeline is Pillow-based)
    except ImportError:
        pass
    main()
