"""Urbex 3D Pipeline -- Blender (bpy) library + CLI.

Art direction: comic-noir cel shading (inked outlines, hard shadow bands,
cross-hatch textures), NEVER clean PBR as final look. Targets Godot 4 (GLB).

Usage (headless):
  blender --background --python urbex_pipeline.py -- --demo --out <dir>
  blender --background --python urbex_pipeline.py -- --prop lantern --out <dir>
  blender --background --python urbex_pipeline.py -- --prop backpack --out <dir>
  blender --background --python urbex_pipeline.py -- --character blockout --out <dir>
  blender --background --python urbex_pipeline.py -- --character mpfb --out <dir>

MPFB-first rule: humanoid characters try MPFB2 (bpy.ops.mpfb.create_human).
If no target/base/asset fits, fall back to the parameterized procedural
blockout below (bmesh-style direct vertex edits + primitives + curves).
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Euler, Vector


# --------------------------------------------------------------------------- #
# small helpers
# --------------------------------------------------------------------------- #
def srgb_to_linear(hex_color):
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return (*lin, 1.0)


def clean_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                  bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def set_active(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def shade_flat(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = False


def shade_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def parent_to(obj, root):
    obj.parent = root
    obj.matrix_parent_inverse.identity()


def new_empty(name, loc=(0, 0, 0)):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    bpy.context.collection.objects.link(root)
    return root


def assign_mat(obj, mat):
    if obj is not None and hasattr(obj.data, "materials"):
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
        else:
            obj.data.materials[0] = mat
    return obj


def apply_all_modifiers(obj):
    set_active(obj)
    for mod in list(obj.modifiers):
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except RuntimeError:
            break


# --------------------------------------------------------------------------- #
# materials: cel shading + inverted-hull outline material
# --------------------------------------------------------------------------- #
def ramp_colors(base_hex, shadow_factor=0.35, light_factor=1.25):
    """Derive 3 hard cel bands from a base sRGB hex color."""
    base = srgb_to_linear(base_hex)

    def scaled(f):
        return tuple(min(1.0, c * f) for c in base[:3]) + (1.0,)

    return scaled(shadow_factor), scaled(1.0), scaled(light_factor)


def make_cel_material(name, base_hex, shadow_factor=0.32, light_factor=1.3,
                      texture_path=None):
    """Eevee cel shader: Diffuse -> ShaderToRGB -> CONSTANT ColorRamp.

    Bands are painted colors (not PBR), matching the graphic-novel brief.
    Optionally multiply an image texture (hatch/grunge albedo) over the ramp.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (260, 0)
    ramp.color_ramp.interpolation = "CONSTANT"
    shadow, mid, light = ramp_colors(base_hex, shadow_factor, light_factor)
    elems = ramp.color_ramp.elements
    elems[0].position = 0.0
    elems[0].color = shadow
    elems[1].position = 0.55
    elems[1].color = light
    mid_el = elems.new(0.30)
    mid_el.color = mid

    to_rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    to_rgb.location = (40, 0)

    diffuse = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.location = (-220, 0)
    diffuse.inputs["Color"].default_value = srgb_to_linear(base_hex)
    diffuse.inputs["Roughness"].default_value = 1.0

    nt.links.new(diffuse.outputs["BSDF"], to_rgb.inputs["Shader"])
    nt.links.new(to_rgb.outputs["Color"], ramp.inputs["Fac"])

    final_input = ramp.outputs["Color"]
    if texture_path and os.path.exists(texture_path):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.location = (-220, -260)
        tex.image = bpy.data.images.load(os.path.abspath(texture_path))
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.location = (430, 0)
        mix.blend_type = "MULTIPLY"
        mix.inputs["Fac"].default_value = 0.85
        nt.links.new(final_input, mix.inputs["Color1"])
        nt.links.new(tex.outputs["Color"], mix.inputs["Color2"])
        final_input = mix.outputs["Color"]

    nt.links.new(final_input, out.inputs["Surface"])
    return mat


def make_emission_material(name, hex_color, strength=3.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.location = (0, 0)
    emit.inputs["Color"].default_value = srgb_to_linear(hex_color)
    emit.inputs["Strength"].default_value = strength
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_outline_material(name="Urbex_Ink"):
    """Flat black material for inverted-hull shells (backface culled in engine)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (0.01, 0.01, 0.012, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    # Blender >=4.2 EEVEE Next replaced use_backface_culling for meshes;
    # geometry (flipped normals + solidify) carries the effect to GLB/Godot.
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True
    return mat


def add_inverted_hull_outline(obj, outline_mat, thickness=0.012):
    """Duplicate -> flip normals -> Solidify outward. Exports to GLB/Godot."""
    if obj.type != "MESH":
        return None
    shell = obj.copy()
    shell.data = obj.data.copy()
    shell.name = obj.name + "_INK"
    bpy.context.collection.objects.link(shell)
    shell.data.flip_normals()
    assign_mat(shell, outline_mat)
    mod = shell.modifiers.new("InkShell", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    if hasattr(mod, "use_flip_normals"):
        mod.use_flip_normals = True
    shell.parent = obj.parent
    return shell


def outline_group(objects, outline_mat, thickness=0.012):
    shells = []
    for obj in list(objects):
        shell = add_inverted_hull_outline(obj, outline_mat, thickness)
        if shell is not None:
            shells.append(shell)
    return shells


# --------------------------------------------------------------------------- #
# procedural primitives (fallback modeling toolkit)
# --------------------------------------------------------------------------- #
def rounded_box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.02, subdiv=2):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = bevel
    bev.segments = 2
    if subdiv:
        sub = obj.modifiers.new("Subdiv", "SUBSURF")
        sub.levels = subdiv
        sub.render_levels = subdiv
    assign_mat(obj, mat)
    return obj


def cylinder_between(name, start, direction_euler, length, radius, mat,
                     radius2=None, vertices=12):
    """Cylinder/cone whose geometry runs from origin down -Z (joint origin)."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=radius,
        radius2=radius if radius2 is None else radius2,
        depth=length, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    # shift geometry so origin sits at the top joint, body extends along -Z
    for vert in obj.data.vertices:
        vert.co.z -= length / 2.0
    obj.location = start
    obj.rotation_euler = Euler(direction_euler, "XYZ")
    shade_smooth(obj)
    assign_mat(obj, mat)
    return obj


def limb_end(start, direction_euler, length):
    rot = Euler(direction_euler, "XYZ").to_matrix()
    return Vector(start) + rot @ Vector((0, 0, -length))


def cable_curve(name, points, radius, mat):
    """Bezier cable/tube/strap with bevel -- kitbash staple for Urbex gear."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, co in zip(spline.bezier_points, points):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    set_active(obj)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.active_object
    shade_smooth(obj)
    assign_mat(obj, mat)
    return obj


def sphere_part(name, loc, scale, mat, ico=False, flat=True):
    if ico:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=loc)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if flat:
        shade_flat(obj)
    else:
        shade_smooth(obj)
    assign_mat(obj, mat)
    return obj


# --------------------------------------------------------------------------- #
# Urbex props (procedural -- used whenever assets/targets are missing)
# --------------------------------------------------------------------------- #
def make_lantern(root_name="Urbex_Lantern"):
    root = new_empty(root_name)
    metal = make_cel_material("Lantern_Metal", "#3A4149")
    dark = make_cel_material("Lantern_Dark", "#22262B")
    lens = make_emission_material("Lantern_Lens", "#FFB347", 3.5)
    ink = make_outline_material()
    parts = []

    body = cylinder_between("Lantern_Body", (0, 0, 0.16), (0, 0, 0), 0.12, 0.085, metal, vertices=16)
    base = cylinder_between("Lantern_Base", (0, 0, 0.05), (0, 0, 0), 0.05, 0.095, dark, vertices=16)
    glass = cylinder_between("Lantern_Glass", (0, 0, 0.265), (0, 0, 0), 0.09, 0.062, lens, vertices=16)
    cap = cylinder_between("Lantern_Cap", (0, 0, 0.35), (0, 0, 0), 0.07, 0.045, metal, radius2=0.075, vertices=16)
    parts += [body, base, glass, cap]
    for i in range(4):
        ang = math.radians(45 + i * 90)
        bar = cylinder_between(f"Lantern_Bar{i}", (0.078 * math.cos(ang), 0.078 * math.sin(ang), 0.31),
                               (0, 0, 0), 0.19, 0.006, dark, vertices=6)
        parts.append(bar)
    handle = cable_curve("Lantern_Handle", [
        (-0.07, 0, 0.38), (-0.075, 0, 0.47), (0, 0, 0.50), (0.075, 0, 0.47), (0.07, 0, 0.38),
    ], 0.008, dark)
    parts.append(handle)
    for p in parts:
        parent_to(p, root)
    outline_group([body, base, cap], ink, thickness=0.006)
    return root


def make_sensor_backpack(root_name="Urbex_SensorPack"):
    root = new_empty(root_name)
    canvas = make_cel_material("Pack_Canvas", "#5C5244")
    strap = make_cel_material("Pack_Strap", "#33291D")
    rust = make_cel_material("Pack_Rust", "#8A4B2A")
    glow = make_emission_material("Pack_AnomalyLED", "#E33FD8", 2.5)
    ink = make_outline_material()
    parts = []

    pack = rounded_box("Pack_Body", (0.34, 0.22, 0.46), (0, 0, 0.28), canvas, bevel=0.045)
    flap = rounded_box("Pack_Flap", (0.36, 0.24, 0.16), (0, 0.01, 0.50), rust, bevel=0.03)
    pocket = rounded_box("Pack_Pocket", (0.20, 0.05, 0.20), (0, 0.14, 0.24), strap, bevel=0.015)
    parts += [pack, flap, pocket]
    for sx in (-1, 1):
        strap_obj = cable_curve(f"Pack_Strap{sx}", [
            (0.10 * sx, -0.12, 0.46), (0.15 * sx, -0.17, 0.30), (0.10 * sx, -0.12, 0.10),
        ], 0.018, strap)
        parts.append(strap_obj)
    antenna = cylinder_between("Pack_Antenna", (0.12, -0.03, 0.56), (math.radians(12), 0, 0), 0.30, 0.006,
                               strap, vertices=6)
    tip = sphere_part("Pack_AntennaTip", (0.12, -0.03 - math.sin(math.radians(12)) * 0.30, 0.56 + 0.29),
                      (0.016, 0.016, 0.016), glow, flat=False)
    parts += [antenna, tip]
    sensor = rounded_box("Pack_SensorBox", (0.13, 0.07, 0.18), (0.24, 0.10, 0.30), rust, bevel=0.012)
    parts.append(sensor)
    cable = cable_curve("Pack_Cable", [
        (0.15, 0.08, 0.34), (0.24, 0.16, 0.26), (0.22, 0.10, 0.34), (0.24, 0.10, 0.38),
    ], 0.009, strap)
    parts.append(cable)
    for p in parts:
        parent_to(p, root)
    outline_group([pack, flap, sensor], ink, thickness=0.008)
    return root


# --------------------------------------------------------------------------- #
# characters: MPFB-first, procedural blockout fallback
# --------------------------------------------------------------------------- #
def try_mpfb_human():
    """Create a base human via MPFB2. Returns root/object or None."""
    if not hasattr(bpy.ops, "mpfb") or not hasattr(bpy.ops.mpfb, "create_human"):
        print("[urbex] MPFB operators unavailable -> procedural fallback")
        return None
    before = set(bpy.data.objects)
    try:
        bpy.ops.mpfb.create_human()
    except Exception as exc:  # headless context differences
        print(f"[urbex] MPFB create_human failed ({exc!r}) -> procedural fallback")
        return None
    new_objs = [o for o in bpy.data.objects if o not in before]
    humans = [o for o in new_objs if o.type == "MESH"]
    if not humans:
        print("[urbex] MPFB created no mesh -> procedural fallback")
        return None
    root = new_empty("Urbex_Human_MPFB")
    for obj in humans:
        parent_to(obj, root)
    print(f"[urbex] MPFB human created: {[o.name for o in humans]}")
    return root


def make_blockout_human(height=1.78, head_scale=1.18, shoulder_w=1.15,
                        root_name="Urbex_Human_Blockout"):
    """Stylized graphic-novel humanoid blockout (exaggerated proportions).

    Separate joint-origin limbs so it can be posed/rigged later. Angular
    flat-shaded head (KoF/JoJo planar structure), streetwear volumes.
    """
    root = new_empty(root_name)
    skin = make_cel_material("Skin", "#C98D64")
    jacket = make_cel_material("Jacket", "#22424A")
    pants = make_cel_material("Pants", "#2B2E33")
    boots_m = make_cel_material("Boots", "#1E1B18")
    hair_m = make_cel_material("Hair_AshLavender", "#8E8AA8")
    ink = make_outline_material()
    u = height / 1.78  # unit scale
    parts = []

    pelvis = rounded_box("Pelvis", (0.34 * u, 0.22 * u, 0.20 * u), (0, 0, 0.98 * u),
                         pants, bevel=0.045 * u)
    torso = cylinder_between("Torso", (0, 0, 1.62 * u), (0, 0, 0), 0.52 * u,
                             0.165 * u * shoulder_w, jacket, radius2=0.145 * u * shoulder_w,
                             vertices=10)
    torso.scale = (1.18, 0.72, 1.0)  # broad shoulders, shallow chest
    neck = cylinder_between("Neck", (0, 0, 1.66 * u), (0, 0, 0), 0.09 * u, 0.045 * u, skin, vertices=10)
    head = sphere_part("Head", (0, 0.01 * u, 1.78 * u),
                       (0.105 * u * head_scale, 0.115 * u * head_scale, 0.135 * u * head_scale),
                       skin, ico=True, flat=True)
    jaw = rounded_box("Jaw", (0.13 * u * head_scale, 0.10 * u * head_scale, 0.09 * u * head_scale),
                      (0, 0.045 * u, 1.685 * u), skin, bevel=0.02 * u)
    nose = cylinder_between("Nose", (0, 0.105 * u * head_scale, 1.79 * u),
                            (math.radians(78), 0, 0), 0.045 * u, 0.016 * u, skin,
                            radius2=0.004 * u, vertices=4)
    hair = sphere_part("HairCap", (0, -0.02 * u, 1.845 * u),
                       (0.115 * u * head_scale, 0.12 * u * head_scale, 0.115 * u * head_scale),
                       hair_m, ico=True, flat=True)
    parts += [pelvis, torso, neck, head, jaw, nose, hair]
    for i, (hx, hz) in enumerate([(-0.07, 1.93), (-0.02, 1.96), (0.05, 1.94)]):
        spike = cylinder_between(f"HairSpike{i}", (hx * u * head_scale, -0.03 * u, hz * u),
                                 (math.radians(-14), 0, math.radians(hx * 90)), 0.085 * u,
                                 0.022 * u, hair_m, radius2=0.002 * u, vertices=5)
        parts.append(spike)

    for side in (-1, 1):
        sx = 0.20 * u * shoulder_w * side
        upper_dir = (0, 0, math.radians(24 * -side))
        upper = cylinder_between(f"UpperArm{side}", (sx, 0, 1.56 * u), upper_dir, 0.30 * u,
                                 0.055 * u, jacket, radius2=0.045 * u, vertices=10)
        elbow = limb_end((sx, 0, 1.56 * u), upper_dir, 0.30 * u)
        fore_dir = (math.radians(-16), 0, math.radians(24 * -side))
        fore = cylinder_between(f"Forearm{side}", tuple(elbow), fore_dir, 0.27 * u,
                                0.042 * u, jacket, radius2=0.034 * u, vertices=10)
        wrist = limb_end(tuple(elbow), fore_dir, 0.27 * u)
        hand = rounded_box(f"Hand{side}", (0.055 * u, 0.035 * u, 0.11 * u), tuple(wrist),
                           skin, rot=fore_dir, bevel=0.012 * u)
        thigh = cylinder_between(f"Thigh{side}", (0.095 * u * side, 0, 0.95 * u),
                                 (0, 0, math.radians(4 * -side)), 0.44 * u,
                                 0.075 * u, pants, radius2=0.055 * u, vertices=10)
        knee = limb_end((0.095 * u * side, 0, 0.95 * u), (0, 0, math.radians(4 * -side)), 0.44 * u)
        shin = cylinder_between(f"Shin{side}", tuple(knee), (0, 0, 0), 0.42 * u,
                                0.05 * u, pants, radius2=0.038 * u, vertices=10)
        boot = rounded_box(f"Boot{side}", (0.09 * u, 0.26 * u, 0.09 * u),
                           (knee.x, 0.045 * u, 0.045 * u), boots_m, bevel=0.02 * u)
        parts += [upper, fore, hand, thigh, shin, boot]

    for p in parts:
        parent_to(p, root)
    outline_group([torso, head, pelvis, hair], ink, thickness=0.010 * u)
    return root


def add_lattice_expression(obj, name="Expr_Lattice", push=0.03):
    """Lattice deformer over obj bbox -- sculpt-by-code for grimace/volume."""
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
    center = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))
    size = Vector((max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))
    lat = bpy.data.lattices.new(name)
    lat.points_u, lat.points_v, lat.points_w = 2, 2, 3
    lat.interpolation_type = "LINEAR"
    lobj = bpy.data.objects.new(name, lat)
    bpy.context.collection.objects.link(lobj)
    lobj.location = center
    lobj.dimensions = size
    mod = obj.modifiers.new(name, "LATTICE")
    mod.object = lobj
    mod.vertex_group = None
    return lobj


# --------------------------------------------------------------------------- #
# export
# --------------------------------------------------------------------------- #
def finalize_and_export(out_path, roots, apply_modifiers=True):
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    root_names = {r.name for r in roots}

    def under_roots(obj):
        cur = obj
        while cur is not None:
            if cur.name in root_names:
                return True
            cur = cur.parent
        return False

    for obj in bpy.data.objects:
        obj.select_set(under_roots(obj))
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(out_path),
                              export_format="GLB", use_selection=True,
                              export_apply=apply_modifiers, export_yup=True)
    size = os.path.getsize(out_path)
    print(f"[urbex] exported {out_path} ({size} bytes)")
    if size < 5000:
        raise RuntimeError(f"GLB suspiciously small: {size} bytes")
    return out_path


# --------------------------------------------------------------------------- #
# demo / CLI
# --------------------------------------------------------------------------- #
def build_demo(out_dir):
    clean_scene()
    # engine: prefer EEVEE (ShaderToRGB requirement), tolerate naming changes
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
        try:
            bpy.context.scene.render.engine = engine
            break
        except TypeError:
            continue

    lantern = make_lantern()
    backpack = make_sensor_backpack()
    backpack.location = (0.55, -0.15, 0)

    human = try_mpfb_human()
    if human is None:
        human = make_blockout_human()
    human.location = (-0.55, 0, 0)

    glb = finalize_and_export(os.path.join(out_dir, "urbex_demo.glb"),
                              [lantern, backpack, human])
    blend = os.path.join(out_dir, "urbex_demo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend))
    print(f"[urbex] saved {blend}")
    print("SMOKE_PASS glb=" + glb)
    return glb


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--prop", choices=["lantern", "backpack"])
    parser.add_argument("--character", choices=["blockout", "mpfb"])
    parser.add_argument("--out", default="output")
    args = parser.parse_args(argv)

    if args.demo:
        build_demo(args.out)
        return
    clean_scene()
    roots = []
    if args.prop == "lantern":
        roots.append(make_lantern())
    elif args.prop == "backpack":
        roots.append(make_sensor_backpack())
    elif args.character == "mpfb":
        human = try_mpfb_human() or make_blockout_human()
        roots.append(human)
    else:
        roots.append(make_blockout_human())
    out = os.path.join(args.out, "urbex_asset.glb")
    finalize_and_export(out, roots)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(args.out, "urbex_asset.blend")))
    print("URBEX_DONE " + out)


if __name__ == "__main__":
    main()
