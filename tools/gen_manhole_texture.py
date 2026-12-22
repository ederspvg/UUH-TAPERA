#!/usr/bin/env python3
"""
tools/gen_manhole_texture.py — tampa de bueiro de ferro (UPD-087).
Uso: python tools/gen_manhole_texture.py
Saidas em assets/textures/: manhole_iron_albedo.png + manhole_iron_normal.png (256px).
Desenho radial pensado p/ o topo do CylinderMesh: aro externo, campo interno,
6 rasgoes de pega, circulo central em relevo, ferrugem esparsa.
"""
import os

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")
SIZE = 256
C = SIZE / 2.0


def main() -> None:
    rng = np.random.default_rng(7701)
    base = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    noise = rng.random((SIZE, SIZE), dtype=np.float32)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    r = np.sqrt((xx - C) ** 2 + (yy - C) ** 2) / (SIZE / 2.0)  # 0 centro -> 1 borda
    # Campo de ferro escuro com variacao radial suave
    lum = 0.20 + 0.05 * (1.0 - r) + (noise - 0.5) * 0.10
    base[..., 0] = lum * 0.95
    base[..., 1] = lum * 1.0
    base[..., 2] = lum * 1.08
    # Aro externo elevado (anel) + filete interno
    ring = ((r > 0.80) & (r < 0.97)).astype(np.float32)
    fillet = ((r > 0.66) & (r < 0.70)).astype(np.float32)
    base += (ring * 0.10 + fillet * 0.06)[..., None]
    img = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    dr = ImageDraw.Draw(img)
    # Rasgoes de pega (6 furos escuros alongados tangenciais)
    for k in range(6):
        ang = k * np.pi / 3.0 + 0.26
        cx = C + np.cos(ang) * SIZE * 0.245
        cy = C + np.sin(ang) * SIZE * 0.245
        dr.ellipse([cx - 13, cy - 5, cx + 13, cy + 5], fill=(12, 13, 15, 255))
    # Circulo central em relevo + ponto de pega
    dr.ellipse([C - 34, C - 34, C + 34, C + 34], outline=(96, 103, 112, 255), width=5)
    dr.ellipse([C - 15, C - 15, C + 15, C + 15], fill=(52, 57, 64, 255), outline=(110, 118, 128, 255), width=3)
    # Ferrugem esparsa (pontinhos marrons)
    for _ in range(420):
        ang = rng.uniform(0, 2 * np.pi)
        rad = rng.uniform(0.15, 0.98) * (SIZE / 2.0)
        x, y = C + np.cos(ang) * rad, C + np.sin(ang) * rad
        s = rng.uniform(1.0, 3.2)
        tone = int(rng.integers(70, 115))
        dr.ellipse([x - s, y - s, x + s, y + s], fill=(tone, int(tone * 0.55), int(tone * 0.3), 160))
    # Fora do circulo: preto (calota do cilindro nao deve aparecer)
    outside = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    od = ImageDraw.Draw(outside)
    od.ellipse([1, 1, SIZE - 1, SIZE - 1], fill=(0, 0, 0, 255))
    img = Image.composite(img, outside, outside.split()[3])

    # Normal derivada do relevo radial (aro alto, furos baixos)
    h = 0.55 + ring * 0.35 + fillet * 0.2 - ((r > 0.60) & (r < 0.72)).astype(np.float32) * 0.12
    gy, gx = np.gradient(h)
    nx, ny, nz = -gx * 3.0, gy * 3.0, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=-1)

    os.makedirs(OUT, exist_ok=True)
    img.convert("RGB").save(os.path.join(OUT, "manhole_iron_albedo.png"))
    Image.fromarray(np.clip(normal * 255, 0, 255).astype(np.uint8), mode="RGB").save(
        os.path.join(OUT, "manhole_iron_normal.png"))
    print("[MANHOLE OK] manhole_iron_albedo.png + manhole_iron_normal.png")


if __name__ == "__main__":
    main()
