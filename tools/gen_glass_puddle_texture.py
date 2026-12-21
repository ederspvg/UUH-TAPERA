#!/usr/bin/env python3
"""Texturas procedurais de vidro veicular e reflexo de poco (Pillow, seed fixa).

Saidas em assets/textures/:
  vehicle_glass_albedo.png  (512x256) gradiente azul-aco + riscos diagonais de luz
  puddle_streak_albedo.png  (512x512) base azul-escura + feixes ciano/magenta/ambar suaves
Uso: python tools/gen_glass_puddle_texture.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

TEX_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")


def glass_texture():
    w, h = 512, 256
    img = Image.new("RGB", (w, h))
    px = img.load()
    top = (58, 92, 118)
    mid = (26, 52, 74)
    bot = (8, 18, 30)
    for y in range(h):
        t = y / (h - 1)  # 0 topo -> 1 base
        if t < 0.5:
            c = tuple(int(top[i] + (mid[i] - top[i]) * (t * 2)) for i in range(3))
        else:
            c = tuple(int(mid[i] + (bot[i] - mid[i]) * ((t - 0.5) * 2)) for i in range(3))
        for x in range(w):
            px[x, y] = c
    draw = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(1986)
    # riscos diagonais de luz (reflexo de neon/ceu)
    for _ in range(7):
        x0 = rng.uniform(-80, w)
        y0 = rng.uniform(0, h * 0.7)
        ln = rng.uniform(120, 300)
        wd = rng.uniform(5, 16)
        col = rng.choice([(170, 220, 235, 90), (140, 210, 225, 70), (200, 235, 245, 60)])
        draw.line([(x0, y0), (x0 + ln * 0.55, y0 + ln)], fill=col, width=int(wd))
    # brilho de borda superior
    draw.rectangle([0, 0, w, 10], fill=(190, 230, 240, 110))
    return img.filter(ImageFilter.GaussianBlur(1.2))


def puddle_texture():
    s = 512
    rng = random.Random(4242)
    img = Image.new("RGBA", (s, s), (7, 16, 26, 255))
    draw = ImageDraw.Draw(img, "RGBA")
    # manchas suaves de ceu/vidro na superficie
    for _ in range(26):
        x, y = rng.uniform(0, s), rng.uniform(0, s)
        rx, ry = rng.uniform(40, 130), rng.uniform(16, 44)
        col = rng.choice([(18, 44, 66, 120), (14, 36, 56, 120), (22, 56, 78, 110)])
        draw.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)
    # feixes verticais de reflexo (neon/ambar) ao longo de V
    streaks = [(90, 200, 230), (230, 80, 190), (250, 190, 110), (120, 230, 240)]
    for _ in range(16):
        x = rng.uniform(20, s - 20)
        y0 = rng.uniform(0, s * 0.55)
        ln = rng.uniform(120, 330)
        wd = rng.uniform(5, 13)
        c = rng.choice(streaks)
        draw.line([(x, y0), (x + rng.uniform(-14, 14), y0 + ln)], fill=c + (110,), width=int(wd))
    img = img.filter(ImageFilter.GaussianBlur(2.0))
    # alfa suave nas bordas (todo o tile esmaece nas bordas p/ nao cortar seco)
    alpha = Image.new("L", (s, s), 255)
    ad = ImageDraw.Draw(alpha)
    ad.rectangle([0, 0, s, 26], fill=90)
    ad.rectangle([0, s - 26, s, s], fill=90)
    ad.rectangle([0, 0, 26, s], fill=90)
    ad.rectangle([s - 26, 0, s, s], fill=90)
    alpha = alpha.filter(ImageFilter.GaussianBlur(10))
    img.putalpha(alpha)
    return img


def main() -> None:
    os.makedirs(TEX_DIR, exist_ok=True)
    jobs = [("vehicle_glass_albedo.png", glass_texture), ("puddle_streak_albedo.png", puddle_texture)]
    for name, fn in jobs:
        out = os.path.join(TEX_DIR, name)
        fn().save(out)
        print(f"[TEX OK] {out}")


if __name__ == "__main__":
    main()
