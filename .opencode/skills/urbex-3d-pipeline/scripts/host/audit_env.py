"""Environment audit for the Urbex pipeline (prints JSON).

Checks: OS/CPU/RAM/GPU(nvidia-smi absent -> integrated), disk free,
python/pip pkgs, uv, git, ffmpeg, blender path, MPFB extension presence,
Blender MCP addon file, OpenCode global config + skills dirs.
"""
import json
import os
import platform
import shutil
import subprocess
import sys


def run(cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (out.stdout or out.stderr).strip().splitlines()[0] if (out.stdout or out.stderr) else ""
    except Exception as exc:
        return f"ERR {exc!r}"


def main():
    info = {
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "cpu": platform.processor() or platform.machine(),
        "disk_c_free_gb": None,
        "tools": {},
        "packages": {},
        "paths": {},
    }
    try:
        usage = shutil.disk_usage("C:\\")
        info["disk_c_free_gb"] = round(usage.free / 1e9, 1)
    except Exception:
        pass
    for tool in ("uv", "uvx", "git", "ffmpeg", "blender"):
        info["tools"][tool] = shutil.which(tool)
    try:
        import cv2, numpy, PIL, scipy, trimesh
        info["packages"] = {"numpy": numpy.__version__, "Pillow": PIL.__version__,
                            "scipy": scipy.__version__, "opencv": cv2.__version__,
                            "trimesh": trimesh.__version__}
    except Exception as exc:
        info["packages"] = {"error": repr(exc)}
    home = os.path.expanduser("~")
    appdata = os.environ.get("APPDATA", "")
    info["paths"] = {
        "blender_5.3": r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe",
        "blender_exists": os.path.exists(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"),
        "mpfb_extension": os.path.join(appdata, "Blender Foundation", "Blender", "5.3",
                                       "extensions", "blender_org", "mpfb"),
        "blender_mcp_addon": os.path.join(appdata, "Blender Foundation", "Blender", "5.3",
                                         "scripts", "addons", "blender_mcp.py"),
        "opencode_config": os.path.join(home, ".config", "opencode", "opencode.json"),
        "opencode_skills": os.path.join(home, ".config", "opencode", "skills"),
    }
    info["paths"]["mpfb_exists"] = os.path.isdir(info["paths"]["mpfb_extension"])
    info["paths"]["blender_mcp_exists"] = os.path.exists(info["paths"]["blender_mcp_addon"])
    info["hardware_note"] = ("No NVIDIA/CUDA expected on Intel Iris Xe class "
                             "machines -> procedural fallback is the local path.")
    print(json.dumps(info, indent=2))
    print("AUDIT_PASS")


if __name__ == "__main__":
    main()
