#!/usr/bin/env python3
"""Gera variantes ENVELHECIDAS de texturas existentes (passada de acabamento
UPD-241): escurece, dessatura e suja com manchas/escorridos deterministas.

Uso: python tools/make_aged_textures.py
Saidas em assets/textures/urban/: <base>_aged_albedo.png (1024).
So roda sobre copias — as texturas-base do Mestre nunca sao tocadas.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "textures", "urban")

# (origem, destino, escurece, dessatura, manchas, escorridos, ferrugem)
JOBS = [
    ("assets/textures/brick_red_wall_albedo.png", "brick_red_wall_aged_albedo.png", 0.74, 0.72, 26, 10, 0.0),
    ("assets/textures/mansao_board_concrete_albedo.png", "mansao_board_concrete_aged_albedo.png", 0.78, 0.80, 22, 12, 0.0),
    ("assets/textures/roof_fibrocement_albedo.png", "roof_fibrocement_aged_albedo.png", 0.80, 0.75, 20, 6, 0.9),
]


def _find(name):
    for sub in ("assets/textures", "assets/textures/urban"):
        p = os.path.join(ROOT, sub, name)
        if os.path.exists(p):
            return p
    return None


def _seamless_blotch(rng, size, n):
    """Manchas suaves sem emenda visivel: ruido espelhado nas bordas."""
    small = rng.random((16, 16)).astype(np.float32)
    noise = np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), dtype=np.float32) / 255.0
    # espelha e mistura nas bordas p/ o tile fechar
    edge = size // 8
    wrap = np.roll(noise, size // 2, axis=0)
    wrap = np.roll(wrap, size // 2, axis=1)
    w = np.ones(size, dtype=np.float32)
    w[:edge] = np.linspace(0, 1, edge)
    w[-edge:] = np.linspace(1, 0, edge)
    m = noise * w[:, None] * w[None, :] + wrap * (1 - w[:, None] * w[None, :])
    return m


def envelhecer(src, dst, escurece, dessat, n_manchas, n_escorridos, ferrugem, seed):
    rng = np.random.default_rng(seed)
    im = Image.open(src).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    a = np.array(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    a = lum[:, :, None] + (a - lum[:, :, None]) * dessat
    blotch = _seamless_blotch(rng, 1024, n_manchas)
    a *= escurece * (0.72 + 0.28 * blotch)[:, :, None]
    im2 = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    # Sujeira em camada separada e BEM borrada: elipses densas viram mancha
    # irregular difusa (UPD-241: a 1a versao lia como circulos/bolinhas).
    ov = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(n_escorridos):
        x = int(rng.integers(0, 1024))
        w = int(rng.integers(10, 42))
        y0 = int(rng.integers(0, 300))
        y1 = int(rng.integers(y0 + 250, 1024))
        d.rectangle([x, y0, x + w, y1], fill=(38, 34, 28, int(rng.integers(30, 70))))
    for _ in range(n_manchas):
        cx, cy = int(rng.integers(0, 1024)), int(rng.integers(0, 1024))
        r = int(rng.integers(30, 130))
        for _k in range(5):
            ox, oy = int(rng.integers(-r // 2, r // 2)), int(rng.integers(-r // 2, r // 2))
            rr = r + int(rng.integers(-r // 3, r // 3))
            d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=(30, 28, 24, int(rng.integers(18, 48))))
    if ferrugem > 0:
        for _ in range(int(26 * ferrugem)):
            cx, cy = int(rng.integers(0, 1024)), int(rng.integers(0, 1024))
            r = int(rng.integers(10, 55))
            for _k in range(6):
                ox, oy = int(rng.integers(-r // 2, r // 2)), int(rng.integers(-r // 2, r // 2))
                rr = max(4, r + int(rng.integers(-r // 3, r // 3)))
                d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=(148, 82, 42, int(rng.integers(30, 85))))
    ov = ov.filter(ImageFilter.GaussianBlur(14))
    im2 = Image.alpha_composite(im2.convert("RGBA"), ov).convert("RGB")
    im2 = im2.filter(ImageFilter.GaussianBlur(0.6))
    im2.save(os.path.join(OUT, dst), optimize=True)
    print("OK", dst)


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (src_rel, dst, esc, des, nm, ne, fer) in enumerate(JOBS):
        src = os.path.join(ROOT, src_rel)
        if not os.path.exists(src):
            src = _find(os.path.basename(src_rel))
        if src is None:
            print("AUSENTE", src_rel)
            continue
        envelhecer(src, dst, esc, des, nm, ne, fer, seed=7300 + i * 17)


if __name__ == "__main__":
    main()
