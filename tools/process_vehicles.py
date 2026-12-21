#!/usr/bin/env python3
"""Pos-processa os GLBs adotados (reodesuxz) em Blender headless:
paint metalico nos materiais de carroceria, vidro escuro, farois emissivos
e placa "TAPERA BUS" nas duas laterais do onibus. Sobrescreve os GLBs em
assets/models/kits/reodesuxz_vehicles/ (licenca: ver REODESUXZ_LICENSE.txt).

Uso: blender -b --python-exit-code 1 -P tools/process_vehicles.py
"""
import os

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.join(ROOT, "assets", "models", "kits", "reodesuxz_vehicles")
LOGO_TEX = os.path.join(ROOT, "assets", "textures", "vehicle_logo_albedo.png")
FILES = ["city_bus.glb", "car_sedan.glb", "pickup_truck.glb", "motorbike.glb", "scooter.glb"]


def principled(mat):
    if not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            return n
    return None


def paint_materials():
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        for mat in ob.data.materials:
            if mat is None:
                continue
            bsdf = principled(mat)
            if bsdf is None:
                continue
            name = mat.name.lower()
            if "glass" in name:
                # vidro "pintado": textura como albedo E emissao (legivel sem IBL no Compatibility;
                # metalness alto aqui so reflete o ceu preto e some — medido em captura)
                tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", "vehicle_glass_albedo.png"))
                mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
                mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 0.45
                bsdf.inputs["Metallic"].default_value = 0.1
                bsdf.inputs["Roughness"].default_value = 0.3
            elif "headlight" in name:
                bsdf.inputs["Base Color"].default_value = (1.0, 0.85, 0.5, 1.0)
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.75, 0.35, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 2.2
            elif "taillight" in name:
                bsdf.inputs["Base Color"].default_value = (0.55, 0.03, 0.03, 1.0)
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.05, 0.05, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 1.6
            elif any(k in name for k in ("tire", "rubber", "dark", "black", "seat")):
                bsdf.inputs["Roughness"].default_value = 0.9
                bsdf.inputs["Metallic"].default_value = 0.0
            else:  # carroceria: tinta metalica
                bsdf.inputs["Metallic"].default_value = 0.8
                bsdf.inputs["Roughness"].default_value = 0.32


def world_bounds():
    dg = bpy.context.evaluated_depsgraph_get()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        eo = ob.evaluated_get(dg)
        for c in eo.bound_box:
            w = eo.matrix_world @ Vector(c)
            mins = Vector((min(mins.x, w.x), min(mins.y, w.y), min(mins.z, w.z)))
            maxs = Vector((max(maxs.x, w.x), max(maxs.y, w.y), max(maxs.z, w.z)))
    return mins, maxs


def add_logo_plates():
    if any(ob.name.startswith("LogoPlate") for ob in bpy.data.objects):
        print("LOGO ja presente, pulando")
        return
    mins, maxs = world_bounds()
    dims = maxs - mins
    center = (mins + maxs) * 0.5
    # eixo de comprimento = maior horizontal; outro horizontal = lateral
    if dims.x >= dims.y:
        length_axis = 0
        side_axis = 1
    else:
        length_axis = 1
        side_axis = 0
    length = dims[length_axis]
    side = dims[side_axis]
    plate_len = length * 0.36
    plate_h = 0.5
    z_c = mins.z + dims.z * 0.62
    mat = bpy.data.materials.new(name="TaperaBusLogo")
    mat.use_nodes = True
    bsdf = principled(mat)
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(LOGO_TEX)
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.3
    bsdf.inputs["Roughness"].default_value = 0.4
    up = Vector((0, 0, 1))
    for sign in (1, -1):
        outward = Vector((0, 0, 0))
        outward[side_axis] = float(sign)
        right = (-outward).cross(up).normalized()
        c = Vector(center)
        c[side_axis] = center[side_axis] + sign * (side * 0.5 + 0.03)
        c.z = z_c
        bl = c - right * (plate_len * 0.5) - up * (plate_h * 0.5)
        br = c + right * (plate_len * 0.5) - up * (plate_h * 0.5)
        tr = c + right * (plate_len * 0.5) + up * (plate_h * 0.5)
        tl = c - right * (plate_len * 0.5) + up * (plate_h * 0.5)
        verts = [(bl.x, bl.y, bl.z), (br.x, br.y, br.z), (tr.x, tr.y, tr.z), (tl.x, tl.y, tl.z)]
        mesh = bpy.data.meshes.new(f"LogoPlate{sign}")
        mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
        uv = mesh.uv_layers.new(name="UVMap")
        for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[i].uv = co
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(f"LogoPlate{sign}", mesh)
        bpy.context.collection.objects.link(ob)
    print("LOGO bounds", tuple(round(v, 2) for v in dims), "length_axis", length_axis)


def main() -> None:
    for fname in FILES:
        src = os.path.join(SRC_DIR, fname)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=src)
        paint_materials()
        if fname == "city_bus.glb":
            add_logo_plates()
        bpy.ops.export_scene.gltf(filepath=src, export_format="GLB", use_selection=False, export_apply=True)
        print(f"[VEH PROCESSED] {src}")


if __name__ == "__main__":
    main()
