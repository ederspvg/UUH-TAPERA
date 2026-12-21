#!/usr/bin/env python3
"""Texturas procedurais (Pillow, seed fixa) para a vegetacao da Rodoviaria.

Saidas em assets/textures/:
  canopy_leaves_albedo.png   - copas broadleaf (folhas em 3 valores + destaques teal)
  palm_frond_albedo.png      - foliolos longos de palmeira (fans verticais)
  ivy_leaf_albedo.png        - folhas pequenas arredondadas de hera
  grass_blade_albedo.png     - laminas verticais de grama de rachadura
  banana_leaf_albedo.png     - folhas largas com nervura central
  vehicle_logo_albedo.png    - placa ficticia "TAPERA BUS" p/ lateral do onibus
Uso: python tools/gen_vegetation_texture.py
"""
import math
import os
import random

from PIL import Image, ImageDraw

SIZE = 512
TEX_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")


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


def draw_leaf_tiled(draw, cx, cy, length, width, ang, color):
    pts = leaf_points(cx, cy, length, width, ang)
    for ox, oy in ((0, 0), (-SIZE, 0), (SIZE, 0), (0, -SIZE), (0, SIZE), (-SIZE, -SIZE), (SIZE, SIZE), (-SIZE, SIZE), (SIZE, -SIZE)):
        draw.polygon([(x + ox, y + oy) for x, y in pts], fill=color)


def canopy():
    rng = random.Random(1986)
    img = Image.new("RGB", (SIZE, SIZE), (13, 32, 20))
    draw = ImageDraw.Draw(img, "RGBA")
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
            draw_leaf_tiled(draw, rng.uniform(0, SIZE), rng.uniform(0, SIZE),
                            rng.uniform(lmin * 3.2, lmax * 3.4), rng.uniform(wmin, wmax) * 0.32,
                            rng.uniform(0, math.pi), color)
    return img


def palm_frond():
    rng = random.Random(4242)
    img = Image.new("RGB", (SIZE, SIZE), (10, 26, 16))
    draw = ImageDraw.Draw(img, "RGBA")
    # foliolos longos partindo da base, inclinando p/ as bordas (V = comprimento)
    for _ in range(90):
        bx = rng.uniform(0, SIZE)
        tilt = rng.uniform(-0.55, 0.55)
        length = rng.uniform(240, 470)
        color = rng.choice([(22, 58, 32), (30, 76, 42), (40, 94, 52), (52, 116, 72)])
        x2 = bx + math.sin(tilt) * length
        y2 = SIZE - math.cos(tilt) * length
        draw.line([(bx, SIZE), (x2, y2)], fill=color, width=rng.randint(5, 9))
        mx = (bx + x2) / 2
        my = (SIZE + y2) / 2
        draw.line([(bx, SIZE), (mx + 10, my)], fill=(12, 30, 18), width=2)
    return img


def ivy_leaf():
    rng = random.Random(777)
    img = Image.new("RGB", (SIZE, SIZE), (11, 28, 18))
    draw = ImageDraw.Draw(img, "RGBA")
    for _ in range(220):
        x, y = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        r = rng.uniform(13, 30)
        color = rng.choice([(20, 54, 30), (28, 72, 40), (38, 94, 52), (24, 64, 38)])
        for ox, oy in ((0, 0), (-SIZE, 0), (SIZE, 0), (0, -SIZE), (0, SIZE)):
            draw.ellipse([x - r + ox, y - r * 0.8 + oy, x + r + ox, y + r + oy], fill=color)
            draw.ellipse([x - r * 0.45 + ox, y - r * 1.05 + oy, x + r * 0.45 + ox, y - r * 0.25 + oy], fill=color)
    return img


def grass_blade():
    rng = random.Random(99)
    img = Image.new("RGB", (SIZE, SIZE), (14, 30, 17))
    draw = ImageDraw.Draw(img, "RGBA")
    for _ in range(260):
        bx = rng.uniform(0, SIZE)
        h = rng.uniform(90, 300)
        tilt = rng.uniform(-0.35, 0.35)
        color = rng.choice([(26, 66, 36), (36, 90, 48), (48, 112, 60), (30, 78, 44)])
        draw.line([(bx, SIZE), (bx + math.sin(tilt) * h, SIZE - h)], fill=color, width=rng.randint(3, 6))
    return img


def banana_leaf():
    rng = random.Random(5150)
    img = Image.new("RGB", (SIZE, SIZE), (16, 42, 24))
    draw = ImageDraw.Draw(img, "RGBA")
    for _ in range(60):
        cx, cy = rng.uniform(0, SIZE), rng.uniform(0, SIZE)
        ang = rng.uniform(0, math.pi)
        color = rng.choice([(28, 78, 42), (38, 98, 54), (24, 66, 36), (46, 116, 66)])
        pts = leaf_points(cx, cy, rng.uniform(180, 330), rng.uniform(34, 58), ang)
        for ox, oy in ((0, 0), (-SIZE, 0), (SIZE, 0), (0, -SIZE), (0, SIZE)):
            draw.polygon([(x + ox, y + oy) for x, y in pts], fill=color)
        # nervura central
        dx = math.cos(ang) * 0.42
        dy = math.sin(ang) * 0.42
        ln = 240
        draw.line([(cx - dx * ln, cy - dy * ln), (cx + dx * ln, cy + dy * ln)], fill=(14, 36, 20), width=3)
    return img


def vehicle_logo():
    img = Image.new("RGB", (512, 128), (232, 236, 238))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 512, 26], fill=(10, 110, 125))
    draw.rectangle([0, 102, 512, 128], fill=(10, 110, 125))
    font = None
    for cand in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(cand):
            from PIL import ImageFont

            font = ImageFont.truetype(cand, 54)
            break
    draw.text((256, 64), "TAPERA BUS", fill=(10, 60, 75), font=font, anchor="mm")
    return img


def main() -> None:
    os.makedirs(TEX_DIR, exist_ok=True)
    jobs = [
        ("canopy_leaves_albedo.png", canopy),
        ("palm_frond_albedo.png", palm_frond),
        ("ivy_leaf_albedo.png", ivy_leaf),
        ("grass_blade_albedo.png", grass_blade),
        ("banana_leaf_albedo.png", banana_leaf),
        ("vehicle_logo_albedo.png", vehicle_logo),
    ]
    for name, fn in jobs:
        out = os.path.join(TEX_DIR, name)
        fn().save(out)
        print(f"[TEX OK] {out}")


if __name__ == "__main__":
    main()
