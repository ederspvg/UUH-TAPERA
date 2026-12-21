#!/usr/bin/env python3
"""Zero-dependency 1-command local Blender builder for Goblin Model Studio / CharForge."""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path


def find_blender() -> str | None:
    env_bin = os.environ.get("BLENDER_EXECUTABLE")
    if env_bin and Path(env_bin).exists():
        return env_bin
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    system = platform.system()
    candidates = []
    if system == "Windows":
        for ver in ["5.2", "5.0", "4.5", "4.4", "4.3", "4.2"]:
            candidates.append(rf"C:\Program Files\Blender Foundation\Blender {ver}\blender.exe")
    elif system == "Darwin":
        candidates.append("/Applications/Blender.app/Contents/MacOS/Blender")
    else:
        candidates.extend(["/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender"])
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Build CharForge / Goblin Model Studio character in local Blender")
    parser.add_argument("--manifest", default="job_manifest.json", help="Path to job_manifest.json")
    parser.add_argument("--shader", default=None, help="Override shader preset id")
    parser.add_argument("--godot", action="store_true", help="Export Godot 4.8 project folder")
    parser.add_argument("--render-preview", action="store_true", help="Render PNG preview turntable")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    manifest_path = (root / args.manifest).resolve()
    if not manifest_path.exists():
        print(f"ERROR: Manifest not found: {manifest_path}")
        return 1

    blender_bin = find_blender()
    if not blender_bin:
        print("ERROR: Blender not found. Install Blender 4.2+ or set BLENDER_EXECUTABLE.")
        return 2

    logs_dir = root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "blender_build.log"

    pipeline_script = root / "blender_pipeline" / "run_pipeline.py"
    cmd = [blender_bin, "--background", "--python", str(pipeline_script), "--", "--manifest", str(manifest_path)]
    if args.shader:
        cmd.extend(["--shader", args.shader])
    if args.godot:
        cmd.append("--godot")
    if args.render_preview:
        cmd.append("--render-preview")

    t0 = time.time()
    proc = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, shell=False)
    log_file.write_text((proc.stdout or "") + "\n" + (proc.stderr or ""), encoding="utf-8")
    elapsed = round(time.time() - t0, 2)

    if proc.returncode != 0:
        print(f"BUILD FAILED ({elapsed}s). Inspect last 20 lines of {log_file}")
        return proc.returncode

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    slug = manifest.get("slug", "character")
    print(f"OK: {manifest.get('character_name')} built in {elapsed}s")
    print(f"BLEND: output/{slug}.blend")
    print(f"GLB:   output/godot_4_8_project/models/{slug}_rigged.glb")
    print("GODOT: output/godot_4_8_project/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
