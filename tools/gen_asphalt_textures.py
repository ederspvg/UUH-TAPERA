#!/usr/bin/env python3
"""
tools/gen_asphalt_textures.py — texturas de piso urbano p/ splat da Z01 (UPD-082).
Uso: python tools/gen_asphalt_textures.py
Saidas (512px, seed fixa): asphalt_new/_normal, asphalt_worn/_normal, sidewalk/_normal
em assets/textures/. Asfalto novo: escuro e fino. Gasto: claro, remendos, buracos e
rachaduras. Calcada: concreto claro com juntas de placas.
"""
import os

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")
SIZE = 512


def fbm(size: int, seed: int, octaves: int = 5) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp, total, res = 1.0, 0.0, 4
    for _ in range(octaves):
        grid = rng.random((res, res), dtype=np.float32)
        up = np.asarray(
            Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize((size, size), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        acc += up * amp
        total += amp
        amp *= 0.55
        res *= 2
    acc /= total
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def noise_speckle(rng: np.random.Generator, amp: float) -> np.ndarray:
    return (rng.random((SIZE, SIZE), dtype=np.float32) - 0.5) * 2.0 * amp


def to_image(rgb: np.ndarray) -> Image.Image:
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def normal_from_height(h: np.ndarray, strength: float = 2.0) -> np.ndarray:
    gy, gx = np.gradient(h)
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    return (n * 0.5 + 0.5) * 255.0


def asphalt_new() -> tuple[Image.Image, Image.Image]:
    rng = np.random.default_rng(4101)
    base = np.array([38.0, 40.0, 45.0], dtype=np.float32)
    low = fbm(SIZE, 4102) - 0.5
    grain = noise_speckle(rng, 7.0)
    lum = low * 14.0 + grain
    rgb = base[None, None, :] + lum[:, :, None]
    return to_image(rgb), to_image(normal_from_height(low * 0.6 + grain * 0.15, 1.2))


def asphalt_worn() -> tuple[Image.Image, Image.Image]:
    rng = np.random.default_rng(4201)
    base = np.array([62.0, 64.0, 68.0], dtype=np.float32)
    low = fbm(SIZE, 4202) - 0.5
    grain = noise_speckle(rng, 11.0)
    lum = low * 20.0 + grain
    height = low * 0.8 + grain * 0.2
    img = to_image(base[None, None, :] + lum[:, :, None]).convert("RGBA")
    ov = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    # Remendos de reparo (retangulos mais claros/escuros)
    for _ in range(14):
        x0, y0 = int(rng.integers(0, SIZE - 90)), int(rng.integers(0, SIZE - 60))
        w, h = int(rng.integers(30, 95)), int(rng.integers(25, 70))
        tone = int(rng.integers(48, 92))
        dr.rectangle([x0, y0, x0 + w, y0 + h], fill=(tone, tone, tone + 3, 110))
    # Buracos (elipses escuras afundadas)
    for _ in range(11):
        cx, cy = int(rng.integers(20, SIZE - 20)), int(rng.integers(20, SIZE - 20))
        rx, ry = int(rng.integers(9, 30)), int(rng.integers(7, 22))
        for shrink, alpha in [(1.0, 70), (0.7, 120), (0.45, 190)]:
            dr.ellipse(
                [cx - rx * shrink, cy - ry * shrink, cx + rx * shrink, cy + ry * shrink],
                fill=(22, 23, 25, alpha),
            )
        height[max(0, cy - ry): cy + ry, max(0, cx - rx): cx + rx] -= 0.35
    # Rachaduras (caminhadas aleatorias)
    for _ in range(16):
        x, y = float(rng.integers(0, SIZE)), float(rng.integers(0, SIZE))
        ang = float(rng.uniform(0, 6.28))
        pts = [(x, y)]
        for _step in range(int(rng.integers(14, 40))):
            ang += float(rng.uniform(-0.5, 0.5))
            x += float(np.cos(ang) * 7.0)
            y += float(np.sin(ang) * 7.0)
            pts.append((x, y))
        dr.line(pts, fill=(30, 31, 33, 200), width=2)
    img.alpha_composite(ov)
    return img.convert("RGB"), to_image(normal_from_height(height, 2.2))


def sidewalk() -> tuple[Image.Image, Image.Image]:
    rng = np.random.default_rng(4301)
    base = np.array([126.0, 128.0, 130.0], dtype=np.float32)
    low = fbm(SIZE, 4302) - 0.5
    grain = noise_speckle(rng, 8.0)
    rgb = base[None, None, :] + (low * 16.0 + grain)[:, :, None]
    img = to_image(rgb)
    dr = ImageDraw.Draw(img)
    seam = (64, 65, 66)
    for p in range(0, SIZE + 1, 128):
        dr.line([(p, 0), (p, SIZE)], fill=seam, width=3)
        dr.line([(0, p), (SIZE, p)], fill=seam, width=3)
    height = low * 0.5 + grain * 0.1
    height[np.arange(0, SIZE, 128), :] -= 0.4
    height[:, np.arange(0, SIZE, 128)] -= 0.4
    return img, to_image(normal_from_height(height, 1.6))


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    jobs = [
        ("asphalt_new", asphalt_new),
        ("asphalt_worn", asphalt_worn),
        ("sidewalk", sidewalk),
    ]
    for name, fn in jobs:
        alb, nrm = fn()
        alb.save(os.path.join(OUT, f"{name}_albedo.png"))
        nrm.save(os.path.join(OUT, f"{name}_normal.png"))
        print(f"[ASPHALT OK] {name}_albedo.png + {name}_normal.png")


if __name__ == "__main__":
    main()
