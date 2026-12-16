"""Text/Image -> 3D orchestrator with honest hardware fallback.

Detection order:
  1. External CLI found (env URBEX_TRIPO_CLI / URBEX_HUNYUAN_CLI, or PATH):
     run it, expect .glb/.obj output, done.
  2. torch + CUDA available and TripoSR-style model dir present: (documented
     path; weights are user-supplied, never auto-downloaded here).
  3. Otherwise (this machine: Intel Iris Xe, no CUDA, 36 GB disk free):
     emit a procedural-fallback spec JSON consumed by urbex_pipeline.py
     blockout + reference extraction. This is the supported local path.

Usage:
  python gen3d_wrapper.py --prompt "urbex scavenger with gas mask"
  python gen3d_wrapper.py --image ref.png --prompt "same pose, rust lantern"
Outputs spec JSON to --out (default output/gen3d_spec.json).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys


def detect_cuda():
    try:
        import torch
        return bool(torch.cuda.is_available())
    except Exception:
        return False


def find_cli():
    for env in ("URBEX_TRIPO_CLI", "URBEX_HUNYUAN_CLI", "URBEX_INSTANTMESH_CLI"):
        val = os.environ.get(env)
        if val and os.path.exists(val):
            return val
    for name in ("triposr", "hunyuan3d", "instantmesh"):
        found = shutil.which(name)
        if found:
            return found
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="")
    ap.add_argument("--image")
    ap.add_argument("--out", default="output/gen3d_spec.json")
    args = ap.parse_args()

    has_cuda = detect_cuda()
    cli = find_cli()
    spec = {
        "prompt": args.prompt,
        "image": os.path.abspath(args.image) if args.image else None,
        "hardware": {"cuda": has_cuda, "external_3d_cli": cli},
    }

    if cli:
        out_glb = os.path.splitext(args.out)[0] + ".glb"
        cmd = [cli]
        if args.image:
            cmd += ["--image", os.path.abspath(args.image)]
        if args.prompt:
            cmd += ["--prompt", args.prompt]
        cmd += ["--out", out_glb]
        print("[gen3d] running external generator:", " ".join(cmd))
        subprocess.run(cmd, check=True)
        spec.update(mode="external_cli", glb=os.path.abspath(out_glb))
    else:
        ref_spec = None
        if args.image and os.path.exists(args.image):
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import reference_extract
            from PIL import Image
            ref_spec = reference_extract.extract(Image.open(args.image))
        spec.update(
            mode="procedural_fallback",
            reason=(
                "No CUDA GPU / no local text-to-3D weights on this machine "
                "(Intel Iris Xe, ~16 GB RAM, limited disk). Hunyuan3D/TripoSR/"
                "InstantMesh local weights would need multi-GB downloads and "
                "CUDA-class VRAM; instead generate a parametric bpy blockout "
                "plus cel/hatch textures from the reference/prompt."
            ),
            next_steps=[
                "blender --background --python urbex_pipeline.py -- --character blockout --out output",
                "python texture_hatch.py --input <ref-or-demo> --out output/textures",
                "Optional cloud path: enable Tripo/Hunyuan/Meshy in the "
                "MCP for Blender sidebar (API key / premium) and use its "
                "generate_3d tool -- no local weights required.",
            ],
            reference_spec=ref_spec,
        )
        print("[gen3d] FALLBACK: no local text-to-3D engine. See spec JSON.")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, indent=2, ensure_ascii=False)
    print(json.dumps(spec, indent=2, ensure_ascii=False))
    print("GEN3D_WRAPPER_PASS mode=" + spec["mode"])


if __name__ == "__main__":
    main()
