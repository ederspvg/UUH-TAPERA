#!/usr/bin/env python3
"""Gera assets/textures/canopy_leaves_albedo.png (512, tileable, seed 1986).

Folhagem pintada estilo graphic novel: fundo escuro + aglomerados de folhas
em 3 valores (sombra/meio/luz) + destaques teal esparsos. Uso:
  python tools/gen_vegetation_texture.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

SIZE = 512
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures", "canopy_leaves_albedo.png")


def leaf_points(cx, cy, length, width, ang):
    pts = []
    steps = 10
    for i in range(steps + 1):
        t = i / steps
        w = width * math.sin(math.pi * t) ** 0.8
        pts.append((cx + (t - 0.5) * length * math.cos(ang) - w * math.sin(ang),
                    cy + (t - 0.5) * length * math.sin(ang) + w * math.cos(ang)))
    for i in range(steps, -1, -1):
        t = i / steps
        w = width * math.sin(math.pi * t) ** 0.8
        pts.append((cx + (t - 0.5) * length * math.cos(ang) + w * math.sin(ang),
                    cy + (t - 0.5) * length * math.sin(ang) - w * math.cos(ang)))
    return pts


def draw_leaf(draw, cx, cy, length, width, ang, color):
    pts = leaf_points(cx, cy, length, width, ang)
    for ox, oy in ((0, 0), (-SIZE, 0), (SIZE, 0), (0, -SIZE), (0, SIZE), (-SIZE, -SIZE), (SIZE, SIZE), (-SIZE, SIZE), (SIZE, -SIZE)):
        draw.polygon([(x + ox, y + oy) for x, y in pts], fill=color)


def main() -> None:
    rng = random.Random(1986)
    img = Image.new("RGB", (SIZE, SIZE), (13, 32, 20))
    draw = ImageDraw.Draw(img, "RGBA")
    # aglomerados escuros de sombra entre as folhas
    for _ in range(46):
        x, y = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        r = rng.uniform(28, 78)
        for ox, oy in ((0, 0), (-SIZE, 0), (SIZE, 0), (0, -SIZE), (0, SIZE)):
            draw.ellipse([x - r + ox, y - r * 0.7 + oy, x + r + ox, y + r * 0.7 + oy], fill=(9, 24, 15, 160))
    layers = [
        (340, (18, 48, 28), 30, 62, 8, 12),
        (300, (27, 74, 40), 24, 52, 7, 10),
        (170, (43, 102, 54), 18, 42, 6, 9),
        (70, (58, 128, 84), 13, 32, 5, 8),
        (26, (86, 160, 140), 10, 24, 4, 7),
    ]
    for count, color, wmin, wmax, lmin, lmax in layers:
        for _ in range(count):
            draw_leaf(draw, rng.uniform(0, SIZE), rng.uniform(0, SIZE),
                      rng.uniform(lmin * 3.2, lmax * 3.4), rng.uniform(wmin, wmax) * 0.32,
                      rng.uniform(0, math.pi), color)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print(f"[CANOPY TEX OK] {OUT} {SIZE}x{SIZE}")


if __name__ == "__main__":
    main()
