"""Reference image -> modeling spec (palette, silhouette bbox, proportions).

Usage:
  python reference_extract.py --input ref.png --out output/ref_spec.json
  python reference_extract.py --demo --out output/ref_spec.json
"""
import argparse
import json
import os

import numpy as np
from PIL import Image


def extract(img):
    rgb = img.convert("RGB")
    w, h = rgb.size
    small = rgb.resize((max(w // 8, 1), max(h // 8, 1)))
    q = small.quantize(colors=8)
    palette = q.getpalette()[:24]
    counts = sorted(q.getcolors(max(w, h) * max(w, h)) or [], reverse=True)
    dominant = []
    for count, idx in counts[:8]:
        hexcol = "#%02X%02X%02X" % tuple(palette[idx * 3:idx * 3 + 3])
        dominant.append({"hex": hexcol, "share": round(count / (small.size[0] * small.size[1]), 3)})

    arr = np.asarray(rgb).astype(np.int16)
    corner = arr[0, 0].astype(np.int16)
    dist = np.abs(arr - corner).sum(axis=2)
    mask = dist > 60
    ys, xs = np.where(mask)
    if len(xs):
        bbox = {"x0": int(xs.min()), "y0": int(ys.min()), "x1": int(xs.max()), "y1": int(ys.max())}
        bw, bh = bbox["x1"] - bbox["x0"], bbox["y1"] - bbox["y0"]
    else:
        bbox, bw, bh = None, w, h
    lum = float(np.asarray(rgb.convert("L")).mean())
    return {
        "image_size": [w, h],
        "aspect": round(w / max(h, 1), 3),
        "dominant_palette": dominant,
        "silhouette_bbox": bbox,
        "silhouette_aspect": round(bw / max(bh, 1), 3) if bh else None,
        "mean_luminance": round(lum, 1),
        "proportion_hint": (
            "tall_heroic" if bh and bw / max(bh, 1) < 0.45 else
            "compact_stocky" if bh and bw / max(bh, 1) > 0.8 else "balanced"),
        "notes_for_modeler": (
            "Translate palette into cel ramp bands (dark/mid/light per material); "
            "silhouette_aspect <0.45 -> lean heroic proportions (head_scale ~1.1, "
            "shoulder_w ~1.2); wide -> stocky (head_scale ~1.3)."),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out", default="output/ref_spec.json")
    args = ap.parse_args()
    if args.demo or not args.input:
        import texture_hatch
        img = texture_hatch.demo_image()
    else:
        img = Image.open(args.input)
    spec = extract(img)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=2, ensure_ascii=False)
    print(json.dumps(spec, indent=2, ensure_ascii=False))
    print("REF_EXTRACT_PASS")


if __name__ == "__main__":
    main()
