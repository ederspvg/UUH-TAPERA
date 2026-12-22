#!/usr/bin/env python3
"""
tools/process_manhole_texture.py — recorta a tampa de bueiro gerada p/ o UV da calota (UPD-088).

Uso: python tools/process_manhole_texture.py <origem.jpeg> <destino.png> [--size 512]
Detecta o disco contra o fundo uniforme (cor do canto), recorta a caixa do disco
centralizada e redimensiona p/ quadrado. O UV da calota do CylinderMesh mapeia o
circulo inscrito — cantos da textura nao aparecem.
"""
import argparse
import os

import numpy as np
from PIL import Image


def crop_disc(src: str, dst: str, size: int = 512) -> dict:
    img = Image.open(src).convert("RGB")
    arr = np.asarray(img, dtype=np.float32)
    h, w = arr.shape[:2]
    bg = arr[2, 2].copy()
    dist = np.abs(arr - bg).max(axis=2)
    mask = dist > 18.0
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        raise RuntimeError("disco nao encontrado (fundo uniforme nao detectado)")
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    side = max(x1 - x0, y1 - y0) + 4
    left = int(round(cx - side / 2))
    top = int(round(cy - side / 2))
    cropped = img.crop((left, top, left + side, top + side)).resize((size, size), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    cropped.save(dst)
    return {"origem": src, "destino": dst, "bbox": [x0, y0, x1, y1], "centro": [round(cx, 1), round(cy, 1)]}


def main() -> None:
    ap = argparse.ArgumentParser(description="Recortar disco de bueiro p/ textura de calota")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--size", type=int, default=512)
    args = ap.parse_args()
    info = crop_disc(args.src, args.dst, args.size)
    print(f"[MANHOLE PROC OK] {info['destino']} bbox={info['bbox']} centro={info['centro']}")


if __name__ == "__main__":
    main()
