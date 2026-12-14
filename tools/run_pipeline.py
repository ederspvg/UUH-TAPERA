#!/usr/bin/env python3
"""
tools/run_pipeline.py
Uso:
  python tools/run_pipeline.py --blender blender --step all
"""
import argparse
import shutil
import subprocess
import sys


def run(cmd: list[str]) -> None:
    print(f"[EXEC] {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", type=str, default="blender")
    parser.add_argument("--step", type=str, default="all", choices=["all", "textures", "terrain", "flora", "architecture", "characters", "audio"])
    args = parser.parse_args()

    if args.step in ("all", "textures"):
        run([sys.executable, "tools/gen_textures.py", "--all", "--out", "assets/textures"])
    if args.step in ("all", "terrain"):
        run([sys.executable, "tools/gen_terrain.py", "--all", "--out", "assets/terrain"])
    if args.step in ("all", "audio"):
        run([sys.executable, "tools/gen_audio.py", "--all", "--out", "assets/audio"])

    if args.step in ("all", "flora", "architecture", "characters"):
        if not shutil.which(args.blender):
            raise FileNotFoundError(f"Blender não encontrado: {args.blender}")
    if args.step in ("all", "flora"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_flora.py", "--", "--out", "assets/models/flora", "--tex", "assets/textures"])
    if args.step in ("all", "architecture"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_architecture.py", "--", "--kit", "all", "--out", "assets/models/kits", "--tex", "assets/textures"])
    if args.step in ("all", "characters"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_characters.py", "--", "--preset", "all", "--out", "assets/models/characters"])

    print("[PIPELINE UUH COMPLETO COM SUCESSO]")


if __name__ == "__main__":
    main()
