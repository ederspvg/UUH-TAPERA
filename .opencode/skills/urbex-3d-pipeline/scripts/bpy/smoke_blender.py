"""Smoke test: Blender Python pipeline end-to-end (headless).

Run: blender --background --python smoke_blender.py -- --out <dir>
Asserts: MPFB-or-fallback human built, lantern + backpack built, cel
materials exist, GLB exported with sane size. Prints SMOKE_PASS.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import urbex_pipeline as up  # noqa: E402


def main():
    out_dir = "output"
    if "--" in sys.argv:
        argv = sys.argv[sys.argv.index("--") + 1:]
        if "--out" in argv:
            out_dir = argv[argv.index("--out") + 1]

    up.build_demo(out_dir)

    glb = os.path.join(out_dir, "urbex_demo.glb")
    assert os.path.exists(glb), "GLB missing"
    assert os.path.getsize(glb) > 20_000, f"GLB too small: {os.path.getsize(glb)}"

    mat_names = {m.name for m in bpy.data.materials}
    assert any("Lantern_" in n for n in mat_names), mat_names
    assert any(n.startswith("Urbex_Ink") for n in mat_names), mat_names
    mesh_count = sum(1 for o in bpy.data.objects if o.type == "MESH")
    assert mesh_count >= 15, f"expected >=15 meshes, got {mesh_count}"
    print(f"SMOKE_OBJECTS meshes={mesh_count} materials={len(mat_names)}")
    print("SMOKE_PASS")


if __name__ == "__main__":
    main()
