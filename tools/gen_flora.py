#!/usr/bin/env python3
"""
tools/gen_flora.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_flora.py -- --out assets/models/flora --tex assets/textures
"""
import argparse
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=str, default="assets/models/flora")
    parser.add_argument("--tex", type=str, default="assets/textures")
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat_factory(name: str, color: tuple[float, float, float, float], roughness: float, tex_dir: str, prefix: str):
    def _create() -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        if not mat.use_nodes:
            mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.25
        albedo_p = os.path.abspath(os.path.join(tex_dir, f"{prefix}_albedo.png"))
        if os.path.exists(albedo_p):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(albedo_p)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        return mat
    return _create


def try_sapling_tree(seed: int) -> bool:
    try:
        import addon_utils
        addon_utils.enable("bl_ext.blender_org.sapling_tree_gen", default_set=False, persistent=False)
    except Exception:
        pass
    if not hasattr(bpy.ops.curve, "tree_add"):
        return False
    try:
        bpy.ops.curve.tree_add(
            do_update=True, bevel=True, bevelRes=2, resU=2, levels=3,
            length=(1.0, 0.45, 0.55, 0.35), branches=(0, 18, 12, 6),
            seed=seed, showLeaves=True, leaves=14, leafScale=0.45,
        )
        bpy.ops.object.select_all(action="SELECT")
        for obj in list(bpy.context.selected_objects):
            if obj.type == "CURVE":
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.convert(target="MESH")
        return True
    except Exception:
        return False


def build_organic_fallback_tree(seed: int, mat_bark_fn, mat_leaf_fn) -> None:
    rng = random.Random(seed)
    mat_bark = mat_bark_fn()
    mat_leaf = mat_leaf_fn()

    mesh = bpy.data.meshes.new("TreeMesh")
    obj = bpy.data.objects.new("TreeAtlantic", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_bark)
    obj.data.materials.append(mat_leaf)

    bm = bmesh.new()
    canopy_centers: list[tuple[Vector, float]] = []

    def grow_branch(start: Vector, direction: Vector, length: float, radius: float, depth: int) -> None:
        steps = 4
        curr = start.copy()
        prev_ring = None
        for s in range(steps + 1):
            t = s / float(steps)
            r = radius * (1.0 - 0.45 * t)
            ring = []
            up = Vector((0, 0, 1)) if abs(direction.z) < 0.9 else Vector((1, 0, 0))
            side1 = direction.cross(up).normalized()
            side2 = direction.cross(side1).normalized()
            segs = 6 if depth == 0 else 5
            for k in range(segs):
                ang = (k / float(segs)) * 2.0 * math.pi
                ring.append(bm.verts.new(curr + (side1 * math.cos(ang) + side2 * math.sin(ang)) * r))
            if prev_ring is not None:
                for k in range(segs):
                    nk = (k + 1) % segs
                    f = bm.faces.new((prev_ring[k], prev_ring[nk], ring[nk], ring[k]))
                    f.material_index = 0
            prev_ring = ring
            drift = Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(0.0, 0.15)))
            direction = (direction + drift).normalized()
            curr = curr + direction * (length / steps)

        if depth < 2:
            for _ in range(3 if depth == 0 else 2):
                new_dir = (direction + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0.1, 0.6)))).normalized()
                grow_branch(curr - direction * 0.25, new_dir, length * 0.68, radius * 0.55, depth + 1)
        else:
            canopy_centers.append((curr, rng.uniform(1.0, 1.65)))

    grow_branch(Vector((0, 0, 0)), Vector((0, 0, 1)), rng.uniform(4.2, 5.8), 0.35, 0)

    for center, rad in canopy_centers:
        for _ in range(3):
            offset = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.5)))
            ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad * rng.uniform(0.65, 1.0))
            for v in ret["verts"]:
                v.co.x *= 1.25
                v.co.y *= 1.25
                v.co.z *= 0.65
                v.co += center + offset
            for f in set(f for v in ret["verts"] for f in v.link_faces):
                f.material_index = 1

    bm.to_mesh(mesh)
    bm.free()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")


def build_fern_clump(out_path: str, mat_leaf_fn) -> None:
    reset_scene()
    mat_leaf = mat_leaf_fn()
    mesh = bpy.data.meshes.new("FernMesh")
    obj = bpy.data.objects.new("FernAtlantic", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_leaf)

    bm = bmesh.new()
    for i in range(7):
        ang = (i / 7.0) * 2.0 * math.pi
        v0 = bm.verts.new((0, 0, 0.05))
        v1 = bm.verts.new((math.cos(ang - 0.25) * 0.55, math.sin(ang - 0.25) * 0.55, 0.45))
        v2 = bm.verts.new((math.cos(ang) * 1.1, math.sin(ang) * 1.1, 0.18))
        v3 = bm.verts.new((math.cos(ang + 0.25) * 0.55, math.sin(ang + 0.25) * 0.55, 0.45))
        bm.faces.new((v0, v1, v2, v3))

    bm.to_mesh(mesh)
    bm.free()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(out_path), export_format="GLB", export_apply=True)
    print(f"[FLORA GLB OK] {out_path}")


def main() -> None:
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    # UPD-090: casca com musgo/liquen do Mestre nos troncos (era wood_rotten)
    mat_bark_fn = make_mat_factory("M_Bark", (0.16, 0.13, 0.10, 1.0), 0.92, args.tex, "bark_moss")
    mat_leaf_fn = make_mat_factory("M_Leaf", (0.08, 0.24, 0.12, 1.0), 0.78, args.tex, "foliage_atlantic")

    for variant in range(1, 4):
        reset_scene()
        used_sapling = try_sapling_tree(seed=100 + variant * 17)
        if not used_sapling:
            build_organic_fallback_tree(100 + variant * 17, mat_bark_fn, mat_leaf_fn)
        else:
            for obj in bpy.context.scene.objects:
                if obj.type == "MESH" and len(obj.data.materials) == 0:
                    obj.data.materials.append(mat_bark_fn())
        out_path = os.path.abspath(os.path.join(args.out, f"tree_atlantic_v{variant}.glb"))
        bpy.ops.export_scene.gltf(filepath=out_path, export_format="GLB", export_apply=True)
        print(f"[FLORA GLB OK ({'Sapling' if used_sapling else 'OrganicFallback'})] {out_path}")

    build_fern_clump(os.path.join(args.out, "fern_atlantic.glb"), mat_leaf_fn)


if __name__ == "__main__":
    main()
