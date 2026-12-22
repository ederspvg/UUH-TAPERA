#!/usr/bin/env python3
"""
tools/goblin_constructor.py — GoblinConstructor (UPD-092, F1).

Construtor deterministico planta-baixa.json -> GLB Godot 4.8, via Blender headless:
  blender -b --python-exit-code 1 -P tools/goblin_constructor.py -- \\
      --input data/buildings/casa_br_terrea.planta.json --out assets/models/kits/goblin

Reaproveita gen_architecture (make_mat_factory/add_box/add_gable_roof/box UV).
Coordenadas da planta: metros, x=leste, z=sul (frente=+z), origem no terreo.
Blender recebe (x, -z, y-up). Saidas: <building_id>.glb + <building_id>_manifest.json.
Zero .blend.
"""
import argparse
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import gen_architecture as ga  # noqa: E402
from goblin_schema import validate_and_normalize  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True, help="planta-baixa.json")
    p.add_argument("--out", default="assets/models/kits/goblin")
    p.add_argument("--tex", default="assets/textures")
    p.add_argument("--manifest", default="", help="caminho do manifest (default: <out>/<id>_manifest.json)")
    p.add_argument("--texture-overrides", default="", help="JSON {chave_material: prefixo_textura} (ex.: brick/plaster/roof_barro)")
    return p.parse_args(argv)


# ---------------------------------------------------------------- materiais
def make_alpha_mat_factory(name, tex_dir, prefix):
    """Material alpha-scissor (blend CLIP) p/ cards recortados (guilhotina etc.)."""
    def _create():
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Roughness"].default_value = 0.8
        p = os.path.abspath(os.path.join(tex_dir, prefix + "_albedo.png"))
        if os.path.exists(p):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(p)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        try:
            mat.blend_method = "CLIP"
            mat.alpha_threshold = 0.5
        except Exception:
            pass
        try:
            mat.shadow_method = "CLIP"
        except Exception:
            pass
        return mat
    return _create


def build_materials(tex_dir, overrides=None, alpha_prefixes=()):
    overrides = overrides or {}
    defs = [
        # UPD-092 sonda interior: concreto generico em reboco liso (concrete_mold
        # tinge piso/parede de verde-mofo em escala grande)
        ("concrete", ("M_Concrete", (0.46, 0.47, 0.48, 1.0), 0.9, 0.0, tex_dir, "osasco_neon_wall"), {}),
        ("brick", ("M_BrickRed", (0.40, 0.22, 0.17, 1.0), 0.9, 0.0, tex_dir, "brick_red_wall"), {}),
        ("wood", ("M_WoodOld", (0.30, 0.24, 0.20, 1.0), 0.85, 0.0, tex_dir, "wood_old_planks"), {}),
        # UPD-092 sonda: paredes/portoes metalicos em zinco corrugado (textura de
        # ferrugem lia como manchas gigantes em escala de parede)
        ("metal", ("M_Zinco", (0.38, 0.38, 0.38, 1.0), 0.55, 0.7, tex_dir, "roof_zinc_rust"), {}),
        # UPD-102: tint do reboco escurecido (textura EXT-1 quase branca estourava a faixa clara do noir)
        ("plaster", ("M_PlasGothic", (0.36, 0.34, 0.31, 1.0), 0.88, 0.0, tex_dir, "gothic_plaster"), {}),
        ("tile", ("M_TileSlab", (0.50, 0.52, 0.55, 1.0), 0.7, 0.0, tex_dir, "sidewalk_slab"), {}),
        ("wet_asphalt", ("M_WetAsphalt", (0.16, 0.17, 0.19, 1.0), 0.55, 0.1, tex_dir, "asphalt_cracked"), {}),
        ("gravel", ("M_Gravel", (0.35, 0.34, 0.30, 1.0), 0.95, 0.0, tex_dir, "sidewalk_slab"), {}),
        ("roof_barro", ("M_RoofTerracotta", (0.42, 0.24, 0.18, 1.0), 0.85, 0.0, tex_dir, "roof_terracotta"), {}),
        ("roof_fibro", ("M_RoofFibro", (0.45, 0.45, 0.44, 1.0), 0.85, 0.0, tex_dir, "roof_fibrocement"), {}),
        ("roof_zinco", ("M_RoofZinc", (0.30, 0.28, 0.27, 1.0), 0.6, 0.6, tex_dir, "roof_zinc_rust"), {}),
        ("glass_dark", ("M_GlassDark", (0.04, 0.07, 0.11, 1.0), 0.12, 0.85, "", ""), {"emission": (0.02, 0.05, 0.08, 1.0), "emission_strength": 0.35}),
        ("glass_lit", ("M_GlassLit", (0.26, 0.16, 0.06, 1.0), 0.35, 0.1, "", ""), {"emission": (1.0, 0.62, 0.25, 1.0), "emission_strength": 0.45}),
        ("iron", ("M_IronDark", (0.10, 0.10, 0.12, 1.0), 0.5, 0.85, tex_dir, "rusted_iron"), {}),
        ("screen_cyan", ("M_ScreenCyan", (0.02, 0.20, 0.22, 1.0), 0.2, 0.2, "", ""), {"emission": (0.05, 0.8, 0.85, 1.0), "emission_strength": 1.2}),
        ("neon_mag", ("M_NeonMag", (0.96, 0.12, 0.58, 1.0), 0.15, 0.0, "", ""), {"emission": (0.96, 0.12, 0.58, 1.0), "emission_strength": 1.15}),
        ("neon_cyan", ("M_NeonCyan", (0.05, 0.95, 0.92, 1.0), 0.15, 0.0, "", ""), {"emission": (0.05, 0.95, 0.92, 1.0), "emission_strength": 1.4}),
        ("plastic_blue", ("M_PlasticoAzul", (0.05, 0.20, 0.45, 1.0), 0.55, 0.0, "", ""), {}),
        ("mattress", ("M_Colchao", (0.62, 0.60, 0.55, 1.0), 0.95, 0.0, "", ""), {}),
        ("fabric", ("M_Tecido", (0.20, 0.16, 0.22, 1.0), 0.95, 0.0, "", ""), {}),
        ("white_paint", ("M_Branco", (0.72, 0.72, 0.70, 1.0), 0.6, 0.0, "", ""), {}),
        ("black", ("M_Preto", (0.05, 0.05, 0.06, 1.0), 0.6, 0.3, "", ""), {}),
        ("deck", ("M_Deck", (0.42, 0.28, 0.16, 1.0), 0.75, 0.0, tex_dir, "wood_old_planks"), {}),
        ("court", ("M_Quadra", (0.20, 0.35, 0.30, 1.0), 0.9, 0.0, tex_dir, "sidewalk_slab"), {}),
        ("pool_water", ("M_PoolWater", (0.05, 0.30, 0.38, 1.0), 0.25, 0.1, tex_dir, "asphalt_cracked"), {}),
        ("garage", ("M_GarageConcrete", (0.40, 0.40, 0.40, 1.0), 0.9, 0.0, tex_dir, "concrete_mold"), {}),
        ("sao_tome", ("M_SaoTome", (0.62, 0.58, 0.50, 1.0), 0.9, 0.0, tex_dir, "sidewalk_slab"), {}),
        ("basalt", ("M_Basalto", (0.16, 0.17, 0.18, 1.0), 0.8, 0.05, tex_dir, "concrete_mold"), {}),
        ("roof_solar", ("M_RoofSolar", (0.04, 0.06, 0.14, 1.0), 0.35, 0.6, tex_dir, "painel_solar_default"), {}),
        ("bark", ("M_Bark", (0.30, 0.24, 0.19, 1.0), 0.95, 0.0, tex_dir, "bark_moss"), {}),
        ("palm_frond", ("M_PalmFrond", (0.30, 0.45, 0.25, 1.0), 0.9, 0.0, tex_dir, "palm_frond"), {}),
        ("teal_paint", ("M_TealPaint", (0.03, 0.23, 0.25, 1.0), 0.55, 0.1, "", ""), {}),
        ("black_aluminum", ("M_BlackAlum", (0.02, 0.02, 0.03, 1.0), 0.35, 0.85, "", ""), {}),
    ]
    factories, index = [], {}
    for key, args, kw in defs:
        if key in overrides:
            # args: (name, color, rough, metallic, tex_dir, tex_prefix)
            args = args[:5] + (overrides[key],)
        index[key] = len(factories)
        factories.append(ga.make_mat_factory(*args, **kw))
    index["guilhotina"] = len(factories)
    factories.append(make_alpha_mat_factory("M_Guilhotina", tex_dir, overrides.get("guilhotina", "mansao_guilhotina")))
    for prefix in dict.fromkeys(alpha_prefixes):
        key = f"alpha:{prefix}"
        if key not in index:
            index[key] = len(factories)
            factories.append(make_alpha_mat_factory(f"M_Alpha_{prefix}", tex_dir, prefix))
    return factories, index


def roof_mat_key(material):
    return {"barro": "roof_barro", "fibrocimento": "roof_fibro", "zinco": "roof_zinco",
            "concreto": "concrete", "metalico": "metal", "painel_solar": "roof_solar"}.get(material, "concrete")


def floor_mat_key(fm):
    return {"concrete": "concrete", "wet_asphalt": "wet_asphalt", "wood": "wood",
            "brick": "brick", "tile": "tile", "gravel": "gravel", "deck": "deck",
            "court": "court", "pool_water": "pool_water", "garage": "garage",
            "sao_tome": "sao_tome", "basalt": "basalt"}.get(fm, "concrete")


# ---------------------------------------------------------------- primitivas
def B(x, z, y):
    return Vector((x, -z, y))


def _apply_mat(ret, mat_idx):
    faces = set()
    for v in ret["verts"]:
        for fc in v.link_faces:
            faces.add(fc)
    for fc in faces:
        fc.material_index = mat_idx


def add_box_rot(bm, center, size, mat_idx, yaw=0.0, pitch=0.0, pitch_y=0.0):
    """Caixa em coords Blender: center Vector, size (sx, sy, sz), yaw em Z, pitch em X local, pitch_y em Y local."""
    ret = bmesh.ops.create_cube(bm, size=1.0)
    m = (Matrix.Translation(center) @ Matrix.Rotation(yaw, 4, "Z")
         @ Matrix.Rotation(pitch_y, 4, "Y") @ Matrix.Rotation(pitch, 4, "X")
         @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1.0))))
    for v in ret["verts"]:
        v.co = m @ v.co
    _apply_mat(ret, mat_idx)


def add_box_plan(bm, cx, cz, cy, sx, sz, sy, mat_idx, yaw_b=0.0):
    add_box_rot(bm, B(cx, cz, cy), (sx, sz, sy), mat_idx, yaw=yaw_b)


def add_cyl(bm, cx, cz, cy, radius, height, mat_idx, segments=12, axis="up", yaw_b=0.0):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=height)
    rot = Matrix.Identity(4)
    if axis == "x":  # eixo ao longo de X local (rodas)
        rot = Matrix.Rotation(math.radians(90.0), 4, "Y")
    elif axis == "plan_z":  # eixo ao longo do Z da planta (= -Y Blender: ventoinha do AC, eixo das rodas)
        rot = Matrix.Rotation(math.radians(90.0), 4, "X")
    m = Matrix.Translation(B(cx, cz, cy)) @ Matrix.Rotation(yaw_b, 4, "Z") @ rot
    for v in ret["verts"]:
        v.co = m @ v.co
    _apply_mat(ret, mat_idx)


def add_cone_up(bm, cx, cz, cy, r1, r2, height, mat_idx, segments=12):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r1, radius2=r2, depth=height)
    m = Matrix.Translation(B(cx, cz, cy))
    for v in ret["verts"]:
        v.co = m @ v.co
    _apply_mat(ret, mat_idx)


def build_door(bm, cx, cz, elev, w, h, yaw_b, ux, uz, nx, nz, style, mats):
    """Porta modular (doc portas.MD): batente + folha + almofadas/vidro/muntins + ferragens.
    Estilos: painel (A agua almofadada), colonial (B meia-vidraca 2x2), grade (C ferro forjado)."""
    leaf_mat = mats["iron"] if style == "metal" else mats["wood"]
    frame_mat = mats["iron"] if style in ("grade", "metal") else mats["wood"]

    def bx(along, yrel, size_along, size_h, off, mi, thick=0.05):
        add_box_plan(bm, cx + ux * along + nx * off, cz + uz * along + nz * off,
                     elev + yrel, size_along, thick, size_h, mi, yaw_b=yaw_b)

    # 1) batente/guarnicao (montantes + travessa, salientes na face externa)
    for sgn in (-1, 1):
        bx(sgn * (w / 2 + 0.035), h / 2, 0.07, h + 0.06, 0.0, frame_mat, thick=0.3)
    bx(0, h + 0.035, w + 0.14, 0.07, 0.0, frame_mat, thick=0.3)
    if style == "colonial" or style == "grade":
        # 2) folha com vidro superior: base cheia + montantes + travessas + vidro + divisores
        bx(0, h * 0.21, w - 0.06, h * 0.42, 0.0, leaf_mat)
        for sgn in (-1, 1):
            bx(sgn * (w / 2 - 0.06), h * 0.71, 0.12, h * 0.58, 0.0, leaf_mat)
        bx(0, h - 0.05, w - 0.06, 0.1, 0.0, leaf_mat)
        bx(0, h * 0.42 + 0.035, w - 0.06, 0.07, 0.0, leaf_mat)
        bx(0, h * 0.71, w - 0.24, h * 0.46, 0.0, mats["glass_dark"], thick=0.03)
        if style == "colonial":
            bx(0, h * 0.71, 0.05, h * 0.46, 0.03, mats["wood"])
            bx(0, h * 0.71, w - 0.24, 0.05, 0.03, mats["wood"])
        else:
            for k in (-0.36, -0.18, 0.0, 0.18, 0.36):
                bx(k * w, h * 0.71, 0.035, h * 0.46, 0.04, mats["iron"])
            for fy in (0.55, 0.71, 0.87):
                bx(0, h * fy, w - 0.24, 0.035, 0.04, mats["iron"])
        for px in (-w / 4, w / 4):
            bx(px, h * 0.21, w * 0.3, h * 0.3, 0.045, leaf_mat)
    elif style == "metal":
        bx(0, h / 2, w - 0.06, h, 0.0, leaf_mat)
        bx(0, h * 0.5, w - 0.2, 0.06, 0.04, mats["iron"])
    else:  # painel (padrao): folha + 4 almofadas em relevo com moldura
        bx(0, h / 2, w - 0.06, h, 0.0, leaf_mat)
        for px in (-w / 4, w / 4):
            for py in (h * 0.27, h * 0.73):
                bx(px, py, w * 0.32, h * 0.38, 0.04, leaf_mat)
                bx(px, py, w * 0.22, h * 0.28, 0.065, leaf_mat)
    # 5) ferragens: espelho + macaneta (lado oposto as dobradicas) e dobradicas
    bx(-(w / 2 - 0.14), 1.02, 0.06, 0.2, 0.06, mats["iron"], thick=0.03)
    bx(-(w / 2 - 0.14), 1.02, 0.17, 0.045, 0.1, mats["iron"], thick=0.04)
    for hy in (0.3, 0.75):
        bx(w / 2 + 0.01, h * hy, 0.05, 0.14, 0.0, mats["iron"], thick=0.09)


def add_seg(bm, p1, p2, r1, r2, mat_idx, segments=6):
    """Frustum entre dois pontos (metodo antigo do gen_architecture p/ frondes/galhos)."""
    a, b = Vector(p1), Vector(p2)
    d = b - a
    if d.length < 1e-5:
        return
    mid = (a + b) * 0.5
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r1, radius2=r2, depth=d.length)
    for v in ret["verts"]:
        p = rot @ v.co
        v.co = (p.x + mid.x, p.y + mid.y, p.z + mid.z)
    _apply_mat(ret, mat_idx)


def build_window(bm, cx, cz, elev, w, h, sill, yaw_b, ux, uz, nx, nz, style, mats, grades=False):
    """Janela modular (UPD-101, mesma logica do doc de portas): caixilho + vidro +
    muntins/grade + peitoril, tudo em retangulos. Estilos: guilhotina (colonial
    verde-petroleo, muntins 2x2 + trilho central), grade (grade de ferro forjado),
    contemporanea (aluminio preto fino, vidro inteiro, 1 montante deslocado)."""
    frame_mat = mats["black_aluminum"] if style == "contemporanea" else mats["teal_paint"] if style == "guilhotina" else mats["wood"]
    fw = 0.05 if style == "contemporanea" else 0.07

    def bx(along, yrel, size_along, size_h, off, mi, thick=0.05):
        add_box_plan(bm, cx + ux * along + nx * off, cz + uz * along + nz * off,
                     elev + yrel, size_along, thick, size_h, mi, yaw_b=yaw_b)

    cy = sill + h / 2
    # caixilho externo (montantes + travessas)
    for sgn in (-1, 1):
        bx(sgn * (w / 2 + fw / 2), cy, fw, h + fw * 2, 0.0, frame_mat, thick=0.3)
    bx(0, sill - fw / 2, w + fw * 2, fw, 0.0, frame_mat, thick=0.3)
    bx(0, sill + h + fw / 2, w + fw * 2, fw, 0.0, frame_mat, thick=0.3)
    # vidro
    bx(0, cy, w, h, 0.0, mats["glass_dark"], thick=0.03)
    if style == "contemporanea":
        bx(w / 6, cy, 0.05, h, 0.03, mats["black_aluminum"])
        bx(-(w / 2 - 0.12), sill + 0.55, 0.18, 0.04, 0.08, mats["iron"])  # puxador
    elif style == "grade":
        for k in (-0.36, -0.18, 0.0, 0.18, 0.36):
            bx(k * w, cy, 0.035, h, 0.09, mats["iron"])
        for fy in (0.3, 0.55, 0.8):
            bx(0, sill + h * fy, w, 0.035, 0.09, mats["iron"])
    else:  # guilhotina: trilho central + muntins 2x2 sobre o vidro
        bx(0, cy, w, 0.09, 0.04, frame_mat)
        bx(0, cy, 0.045, h, 0.04, frame_mat)
        bx(0, sill + 0.04, w, 0.05, 0.04, frame_mat)
        bx(0, sill + h - 0.04, w, 0.05, 0.04, frame_mat)
        # peitoril de pedra saliente
        bx(0, sill - 0.045, w + 0.24, 0.07, 0.1, mats["concrete"], thick=0.34)
    if grades and style != "grade":
        for k in (-0.3, 0.0, 0.3):
            bx(k * w, cy, 0.04, h, 0.2, mats["iron"])


# ---------------------------------------------------------------- lajes
def slab_cells(rooms, holes):
    xs = sorted({round(r["rect"]["x"], 3) for r in rooms} | {round(r["rect"]["x"] + r["rect"]["w"], 3) for r in rooms}
                | {round(h[0], 3) for h in holes} | {round(h[0] + h[2], 3) for h in holes})
    zs = sorted({round(r["rect"]["z"], 3) for r in rooms} | {round(r["rect"]["z"] + r["rect"]["d"], 3) for r in rooms}
                | {round(h[1], 3) for h in holes} | {round(h[1] + h[3], 3) for h in holes})
    cells = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] - 0.01 <= cx <= h[0] + h[2] + 0.01 and h[1] - 0.01 <= cz <= h[1] + h[3] + 0.01 for h in holes):
                continue
            room = next((r for r in rooms if r["rect"]["x"] - 0.01 <= cx <= r["rect"]["x"] + r["rect"]["w"] + 0.01
                         and r["rect"]["z"] - 0.01 <= cz <= r["rect"]["z"] + r["rect"]["d"] + 0.01), None)
            if room:
                cells.append((cx, cz, xs[i + 1] - xs[i], zs[j + 1] - zs[j], room))
    return cells


def stair_hole_rect(st):
    dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[st["dir"]]
    if dz != 0:
        return (st["x"] - st["width"] / 2, st["z"] - st["length"] / 2, st["width"], st["length"])
    return (st["x"] - st["length"] / 2, st["z"] - st["width"] / 2, st["length"], st["width"])


# ---------------------------------------------------------------- paredes
def build_wall(bm, wall, elev, mats, grades=False, centroid=(0.0, 0.0)):
    x1, z1, x2, z2 = wall["x1"], wall["z1"], wall["x2"], wall["z2"]
    dx, dz = x2 - x1, z2 - z1
    length = math.hypot(dx, dz)
    if length < 0.05:
        return
    ux, uz = dx / length, dz / length
    yaw_b = math.atan2(-dz, dx)
    mat = mats[wall["material"]]
    thick = wall["thickness"]
    wall_h = wall["height"]

    def seg(a, b, y0, h, mi):
        if b - a < 0.05 or h < 0.05:
            return
        cx = x1 + ux * (a + b) / 2
        cz = z1 + uz * (a + b) / 2
        add_box_plan(bm, cx, cz, elev + y0 + h / 2, b - a, thick, h, mi, yaw_b=yaw_b)

    cursor = 0.0
    for op in wall.get("openings") or []:
        a = op["offset_m"] - op["width"] / 2
        b = op["offset_m"] + op["width"] / 2
        seg(cursor, a, 0.0, wall_h, mat)
        cx = x1 + ux * op["offset_m"]
        cz = z1 + uz * op["offset_m"]
        hgt = op["sill"] + op["height"]
        if op["type"] == "window":
            seg(a, b, 0.0, op["sill"], mat)
            seg(a, b, hgt, wall_h - hgt, mat)
            if op.get("style") in ("guilhotina", "grade", "contemporanea"):
                # UPD-101: janela modular geometrica (caixilho/vidro/muntins/peitoril)
                nx2, nz2 = -uz, ux
                if (cx + nx2 - centroid[0]) * nx2 + (cz + nz2 - centroid[1]) * nz2 < 0:
                    nx2, nz2 = -nx2, -nz2
                build_window(bm, cx, cz, elev, op["width"], op["height"], op["sill"], yaw_b, ux, uz, nx2, nz2,
                             op["style"], mats, grades=grades)
                cursor = b
                continue
            glass = "glass_lit" if op.get("style") == "glass_lit" else "glass_dark"
            add_box_plan(bm, cx, cz, elev + op["sill"] + op["height"] / 2, op["width"], 0.05, op["height"], mats[glass], yaw_b=yaw_b)
            # esquadria: travessas + montante
            add_box_plan(bm, cx, cz, elev + hgt - 0.04, op["width"] + 0.06, thick + 0.04, 0.08, mats["iron"], yaw_b=yaw_b)
            add_box_plan(bm, cx, cz, elev + op["sill"] + 0.04, op["width"] + 0.06, thick + 0.04, 0.08, mats["iron"], yaw_b=yaw_b)
            add_box_plan(bm, cx, cz, elev + op["sill"] + op["height"] / 2, 0.06, thick + 0.04, op["height"], mats["iron"], yaw_b=yaw_b)
            if op["width"] > 1.6:
                add_box_plan(bm, cx, cz, elev + op["sill"] + op["height"] / 2, op["width"], thick + 0.04, 0.06, mats["iron"], yaw_b=yaw_b)
            if grades:
                nx, nz = -uz, ux
                if (cx + nx - centroid[0]) * nx + (cz + nz - centroid[1]) * nz < 0:
                    nx, nz = -nx, -nz
                for k in (-0.3, 0.0, 0.3):
                    gx = cx + nx * 0.22 + ux * op["width"] * k
                    gz = cz + nz * 0.22 + uz * op["width"] * k
                    add_box_plan(bm, gx, gz, elev + op["sill"] + op["height"] / 2, 0.04, 0.04, op["height"], mats["iron"], yaw_b=yaw_b)
        else:
            seg(a, b, hgt, wall_h - hgt, mat)
            if op.get("style") == "glass_dark":
                add_box_plan(bm, cx, cz, elev + op["height"] / 2, op["width"] - 0.06, 0.05, op["height"], mats["glass_dark"], yaw_b=yaw_b)
            else:
                nx2, nz2 = -uz, ux
                if (cx + nx2 - centroid[0]) * nx2 + (cz + nz2 - centroid[1]) * nz2 < 0:
                    nx2, nz2 = -nx2, -nz2
                build_door(bm, cx, cz, elev, op["width"], op["height"], yaw_b, ux, uz, nx2, nz2,
                           op.get("style", "wood"), mats)
        cursor = b
    seg(cursor, length, 0.0, wall_h, mat)
    scr = wall.get("screen")
    if scr:
        # tela vazada (cobogo/brise) em plano alpha destacado da face externa
        cx = x1 + ux * scr["offset_m"]
        cz = z1 + uz * scr["offset_m"]
        nx, nz = -uz, ux
        if (cx + nx - centroid[0]) * nx + (cz + nz - centroid[1]) * nz < 0:
            nx, nz = -nx, -nz
        add_box_plan(bm, cx + nx * 0.2, cz + nz * 0.2, elev + scr["y_center"],
                     scr["width"], 0.05, scr["height_m"], mats[f"alpha:{scr['texture']}"], yaw_b=yaw_b)


# ---------------------------------------------------------------- telhados
def add_gable(bm, x0, x1, z0, z1, y_base, height, slope_mat, end_mat):
    """Duas águas com cumeeira ao longo de z; empenas (frente/fundo) em end_mat."""
    cx = (x0 + x1) / 2
    v = {
        "sw": B(x0, z0, y_base), "se": B(x1, z0, y_base),
        "nw": B(x0, z1, y_base), "ne": B(x1, z1, y_base),
        "r0": B(cx, z0, y_base + height), "r1": B(cx, z1, y_base + height),
    }
    verts = {k: bm.verts.new(tuple(p)) for k, p in v.items()}
    # UPD-102: B() espelha Y (plano->Blender) e INVERTE o winding — ordem corrigida
    # p/ normais para fora (sem isto as aguas renderizam pretas por culling)
    for keys, mi in ((("se", "sw", "r0"), end_mat), (("nw", "ne", "r1"), end_mat),
                     (("sw", "nw", "r1", "r0"), slope_mat), (("se", "r0", "r1", "ne"), slope_mat),
                     (("sw", "se", "ne", "nw"), slope_mat)):
        f = bm.faces.new([verts[k] for k in keys])
        f.material_index = mi


def build_roof(bm, data, top_floor, mats):
    roof = data["roof"]
    rooms = top_floor["rooms"]
    x0 = min(r["rect"]["x"] for r in rooms)
    x1 = max(r["rect"]["x"] + r["rect"]["w"] for r in rooms)
    z0 = min(r["rect"]["z"] for r in rooms)
    z1 = max(r["rect"]["z"] + r["rect"]["d"] for r in rooms)
    y_base = top_floor["elevation_y"] + top_floor["ceiling_height"]
    rmat = mats[roof_mat_key(roof["material"])]
    emat = mats[roof.get("end_wall_material", "brick")] if roof.get("end_wall_material") in mats else mats["brick"]
    ov = 0.35
    top_y = y_base
    if roof["type"] == "laje":
        # UPD-092 sonda: laje do telhado em reboco liso uniforme (antes: material de
        # piso por sala = patchwork; concrete_mold = verde de mofo no topo)
        for (cx, cz, w, d, room) in slab_cells(rooms, []):
            add_box_plan(bm, cx, cz, y_base - 0.09, w, d, 0.18, mats["plaster"])
        ph = roof.get("parapet_height", 0.5)
        if ph > 0.05:
            t = 0.25
            add_box_plan(bm, (x0 + x1) / 2, z0 + t / 2, y_base + ph / 2, x1 - x0, t, ph, emat)
            add_box_plan(bm, (x0 + x1) / 2, z1 - t / 2, y_base + ph / 2, x1 - x0, t, ph, emat)
            add_box_plan(bm, x0 + t / 2, (z0 + z1) / 2, y_base + ph / 2, t, z1 - z0, ph, emat)
            add_box_plan(bm, x1 - t / 2, (z0 + z1) / 2, y_base + ph / 2, t, z1 - z0, ph, emat)
        top_y = y_base + (roof.get("parapet_height", 0.5) if roof.get("parapet_height", 0.5) > 0.05 else 0.0)
    elif roof["type"] == "piramide":
        apex = B((x0 + x1) / 2, (z0 + z1) / 2, y_base + roof["height"])
        corners = [B(x0 - ov, z0 - ov, y_base), B(x1 + ov, z0 - ov, y_base), B(x1 + ov, z1 + ov, y_base), B(x0 - ov, z1 + ov, y_base)]
        cv = [bm.verts.new(tuple(p)) for p in corners]
        av = bm.verts.new(tuple(apex))
        for i in range(4):
            f = bm.faces.new([cv[i], cv[(i + 1) % 4], av])
            f.material_index = rmat
        f = bm.faces.new([cv[3], cv[2], cv[1], cv[0]])
        f.material_index = rmat
        top_y = y_base + roof["height"]
    elif roof["type"] == "hibrido":
        # UPD-093: asa colonial frontal (z maior) em duas aguas + asa contemporanea
        # traseira em laje com paineis solares (mansao_colcontemp do Mestre)
        zmid = z0 + (z1 - z0) * 0.38
        add_gable(bm, x0 - ov, x1 + ov, zmid, z1 + ov, y_base, roof["height"], rmat, emat)
        for (cx, cz, w, d, room) in slab_cells(rooms, []):
            if cz <= zmid + 0.01:
                add_box_plan(bm, cx, cz, y_base - 0.09, w, d, 0.18, mats["roof_solar"])
        ph = max(0.35, roof.get("parapet_height", 0.45))
        t = 0.25
        add_box_plan(bm, (x0 + x1) / 2, z0 + t / 2, y_base + ph / 2, x1 - x0, t, ph, emat)
        add_box_plan(bm, x0 + t / 2, (z0 + zmid) / 2, y_base + ph / 2, t, zmid - z0, ph, emat)
        add_box_plan(bm, x1 - t / 2, (z0 + zmid) / 2, y_base + ph / 2, t, zmid - z0, ph, emat)
        top_y = y_base + roof["height"]
    elif roof["type"] == "misto":
        zmid = z0 + (z1 - z0) * 0.35
        add_gable(bm, x0 - ov, x1 + ov, z0 - ov, zmid, y_base, roof["height"], rmat, emat)
        for (cx, cz, w, d, room) in slab_cells(rooms, []):
            if cz >= zmid - 0.01:
                add_box_plan(bm, cx, cz, y_base - 0.09, w, d, 0.18, mats["concrete"])
        ph = max(0.4, roof.get("parapet_height", 0.5))
        t = 0.25
        add_box_plan(bm, (x0 + x1) / 2, z1 - t / 2, y_base + ph / 2, x1 - x0, t, ph, emat)
        add_box_plan(bm, x0 + t / 2, (z0 + z1) / 2, y_base + ph / 2, t, z1 - z0, ph, emat)
        add_box_plan(bm, x1 - t / 2, (z0 + z1) / 2, y_base + ph / 2, t, z1 - z0, ph, emat)
        top_y = y_base + roof["height"]
    else:  # duas_aguas / sotao
        add_gable(bm, x0 - ov, x1 + ov, z0 - ov, z1 + ov, y_base, roof["height"], rmat, emat)
        if roof["type"] == "sotao":
            for cz in (z0 + 0.06, z1 - 0.06):
                add_box_plan(bm, (x0 + x1) / 2, cz, y_base + roof["height"] * 0.5, 0.7, 0.08, 0.7, mats["glass_dark"])
        top_y = y_base + roof["height"]
    return x0, x1, z0, z1, y_base, top_y


# ---------------------------------------------------------------- escadas
def build_stairs(bm, data, by_level, mats):
    for st in data.get("stairs") or []:
        f_lvl = by_level[int(st["from_level"])]
        t_lvl = by_level[int(st["to_level"])]
        y_from, y_to = f_lvl["elevation_y"], t_lvl["elevation_y"]
        rise = abs(y_to - y_from)
        if rise < 0.1:
            continue
        dx, dz = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}[st["dir"]]
        ascending = y_to > y_from
        ax, az = (dx, dz) if ascending else (-dx, -dz)
        n = max(3, int(round(rise / 0.175)))
        tread = st["length"] / n
        cx0 = st["x"] - ax * st["length"] / 2
        cz0 = st["z"] - az * st["length"] / 2
        low_y = min(y_from, y_to)
        yaw_b = math.atan2(-az, ax)
        for i in range(n):
            h = rise * (i + 1) / n
            cx = cx0 + ax * tread * (i + 0.5)
            cz = cz0 + az * tread * (i + 0.5)
            sx = tread + 0.03 if dz != 0 else tread + 0.03
            if dz != 0:
                add_box_plan(bm, cx, cz, low_y + h / 2, st["width"], tread + 0.03, h, mats["concrete"])
            else:
                add_box_plan(bm, cx, cz, low_y + h / 2, tread + 0.03, st["width"], h, mats["concrete"])
        # UPD-098: guarda-corpo dos dois lados (corrimao inclinado + montantes) —
        # sem ele o lance lia como rampa/corredor no print do hall
        yaw_b = math.atan2(-az, ax)
        slope = math.atan2(rise, st["length"])
        slope_len = math.hypot(rise, st["length"])
        px, pz = -az, ax  # perpendicular no plano
        for side in (-1, 1):
            ox = px * side * (st["width"] / 2 + 0.06)
            oz = pz * side * (st["width"] / 2 + 0.06)
            midx = (cx0 + ax * st["length"] / 2) + ox
            midz = (cz0 + az * st["length"] / 2) + oz
            add_box_rot(bm, B(midx, midz, low_y + rise / 2 + 0.95), (slope_len, 0.07, 0.09),
                        mats["iron"], yaw=yaw_b, pitch_y=-slope)
            for frac in (0.08, 0.5, 0.92):
                bx = cx0 + ax * st["length"] * frac + ox
                bz = cz0 + az * st["length"] * frac + oz
                by = low_y + rise * frac
                add_box_plan(bm, bx, bz, by + 0.475, 0.07, 0.07, 0.95, mats["iron"])


# ---------------------------------------------------------------- assets
# UPD-103: veiculos de pacote opensource adotado (reodesuxz) — o gerador NAO modela
# veiculo procedural ("moto Minecraft"); registra a instancia externa no manifest
EXTERNAL_ASSETS = {
    "motorcycle": "res://assets/models/kits/reodesuxz_vehicles/motorbike.glb",
    "car": "res://assets/models/kits/reodesuxz_vehicles/car_sedan.glb",
    "bus": "res://assets/models/kits/reodesuxz_vehicles/city_bus.glb",
    "pickup": "res://assets/models/kits/reodesuxz_vehicles/pickup_truck.glb",
    "scooter": "res://assets/models/kits/reodesuxz_vehicles/scooter.glb",
}


def build_asset(bm, asset, base_y, mats, rng):
    typ = asset["type"]
    if typ in EXTERNAL_ASSETS:
        return  # instancia externa via manifest (spawner coloca o GLB do pacote)
    x, z = asset["x"], asset["z"]
    yaw_b = -float(asset.get("rot_y", 0.0))
    s = float(asset.get("scale", 1.0))

    def box(dx, dz, yc, sx, sz, sy, mi):
        # deslocamento local (dx ao longo do asset, dz lateral) girado pelo yaw do asset
        ca, sa = math.cos(-yaw_b), math.sin(-yaw_b)
        lx = x + (dx * ca - dz * sa) * s
        lz = z + (dx * sa + dz * ca) * s
        add_box_plan(bm, lx, lz, base_y + yc * s, sx * s, sz * s, sy * s, mi, yaw_b=yaw_b)

    if typ == "counter":
        box(0, 0, 0.5, 2.4, 0.65, 1.0, mats["wood"])
        box(0, 0, 1.05, 2.55, 0.8, 0.1, mats["concrete"])
    elif typ == "table":
        box(0, 0, 0.74, 1.2, 0.8, 0.08, mats["wood"])
        for dx in (-0.5, 0.5):
            for dz in (-0.3, 0.3):
                box(dx, dz, 0.35, 0.07, 0.07, 0.7, mats["iron"])
    elif typ == "chair":
        box(0, 0, 0.45, 0.45, 0.45, 0.06, mats["wood"])
        box(0, 0.2, 0.7, 0.45, 0.05, 0.55, mats["wood"])
    elif typ == "bed":
        box(0, 0, 0.2, 1.6, 2.1, 0.35, mats["wood"])
        box(0, 0, 0.48, 1.5, 2.0, 0.22, mats["mattress"])
        box(0, -0.75, 0.66, 1.1, 0.45, 0.14, mats["white_paint"])
    elif typ == "sofa":
        box(0, 0, 0.35, 2.0, 0.9, 0.5, mats["fabric"])
        box(0, 0.38, 0.7, 2.0, 0.18, 0.8, mats["fabric"])
        box(-0.92, 0, 0.55, 0.16, 0.9, 0.75, mats["fabric"])
        box(0.92, 0, 0.55, 0.16, 0.9, 0.75, mats["fabric"])
    elif typ == "bookshelf":
        box(0, 0, 0.9, 1.4, 0.35, 1.8, mats["wood"])
        palette = ["fabric", "metal", "brick", "plastic_blue"]
        for lvl in range(3):
            for k in range(4):
                box(-0.5 + k * 0.33 + rng.uniform(-0.03, 0.03), -0.19, 0.45 + lvl * 0.5, 0.22, 0.04, 0.34, mats[rng.choice(palette)])
    elif typ == "desk_terminal":
        box(0, 0, 0.72, 1.3, 0.65, 0.08, mats["wood"])
        box(-0.55, 0, 0.34, 0.08, 0.55, 0.72, mats["iron"])
        box(0.55, 0, 0.34, 0.08, 0.55, 0.72, mats["iron"])
        box(0, -0.08, 1.05, 0.58, 0.5, 0.5, mats["white_paint"])
        box(0, -0.34, 1.08, 0.42, 0.03, 0.34, mats["screen_cyan"])
        box(0, 0.22, 0.78, 0.55, 0.2, 0.03, mats["black"])
    elif typ == "crate":
        box(0, 0, 0.3, 0.62, 0.62, 0.6, mats["wood"])
        box(0, 0, 0.65, 0.5, 0.5, 0.1, mats["wood"])
    elif typ == "barrel":
        add_cyl(bm, x, z, base_y + 0.45 * s, 0.3 * s, 0.9 * s, mats["metal"], yaw_b=yaw_b)
    elif typ == "bench":
        box(0, 0, 0.45, 1.8, 0.5, 0.08, mats["wood"])
        box(0, 0.22, 0.75, 1.8, 0.06, 0.5, mats["wood"])
        box(-0.75, 0, 0.22, 0.08, 0.45, 0.45, mats["iron"])
        box(0.75, 0, 0.22, 0.08, 0.45, 0.45, mats["iron"])
    elif typ == "neon_sign":
        # UPD-103: painel ciano com moldura magenta nas DUAS faces (sem chapao rosa atras)
        box(0, 0, 2.6, 2.4, 0.14, 0.55, mats["neon_cyan"])
        for sdz in (-0.1, 0.1):
            box(0, sdz, 2.6 + 0.24, 2.44, 0.04, 0.07, mats["neon_mag"])
            box(0, sdz, 2.6 - 0.24, 2.44, 0.04, 0.07, mats["neon_mag"])
            box(-1.18, sdz, 2.6, 0.07, 0.04, 0.55, mats["neon_mag"])
            box(1.18, sdz, 2.6, 0.07, 0.04, 0.55, mats["neon_mag"])
    elif typ == "motorcycle":
        for dx in (-0.75, 0.75):
            wx = x + dx * math.cos(-yaw_b) * s
            wz = z + dx * math.sin(-yaw_b) * s
            add_cyl(bm, wx, wz, base_y + 0.34 * s, 0.34 * s, 0.12 * s, mats["black"], axis="plan_z", yaw_b=yaw_b)
        box(0, 0, 0.72, 1.5, 0.32, 0.45, mats["metal"])
        box(-0.15, 0, 0.95, 0.7, 0.28, 0.18, mats["black"])
        box(0.78, 0, 0.95, 0.08, 0.55, 0.1, mats["iron"])
    elif typ == "water_tank":
        add_cyl(bm, x, z, base_y + 0.45 * s, 0.6 * s, 0.9 * s, mats["plastic_blue"])
        add_cone_up(bm, x, z, base_y + 1.0 * s, 0.62 * s, 0.3 * s, 0.25 * s, mats["plastic_blue"])
    elif typ == "lamp_post":
        add_cyl(bm, x, z, base_y + 1.6 * s, 0.06 * s, 3.2 * s, mats["iron"])
        box(0.45, 0, 3.15, 0.9, 0.1, 0.1, mats["iron"])
        box(0.85, 0, 3.05, 0.35, 0.22, 0.12, mats["neon_cyan"])
    elif typ == "tv":
        box(0, 0, 0.3, 0.9, 0.35, 0.5, mats["iron"])
        box(0, -0.05, 0.95, 1.2, 0.08, 0.7, mats["black"])
        box(0, -0.1, 0.95, 1.1, 0.02, 0.6, mats["screen_cyan"])
    elif typ == "wardrobe":
        box(0, 0, 1.05, 1.7, 0.6, 2.1, mats["wood"])
        box(-0.42, -0.31, 1.05, 0.03, 0.02, 1.9, mats["black"])
        box(0.42, -0.31, 1.05, 0.03, 0.02, 1.9, mats["black"])
    elif typ == "stove":
        box(0, 0, 0.45, 0.95, 0.65, 0.9, mats["metal"])
        add_cyl(bm, x - 0.22 * s, z, base_y + 0.93 * s, 0.12 * s, 0.04 * s, mats["black"])
        add_cyl(bm, x + 0.22 * s, z, base_y + 0.93 * s, 0.12 * s, 0.04 * s, mats["black"])
    elif typ == "sink":
        box(0, 0, 0.42, 0.9, 0.55, 0.85, mats["white_paint"])
        box(0, 0, 0.88, 0.7, 0.4, 0.06, mats["metal"])
    elif typ == "column":
        # UPD-094: altura total ate a laje (asset "h" em metros, padrao 3,42 =
        # pe-direito 3,6 - laje 0,18); antes fechava em 2,82 m e flutuava sob o teto
        clear_h = float(asset.get("h", 3.42))
        box(0, 0, 0.14, 0.52, 0.52, 0.28, mats["plaster"])
        shaft_h = max(0.4, clear_h - 0.28 - 0.3)
        add_cyl(bm, x, z, base_y + (0.28 + shaft_h / 2) * s, 0.17 * s, shaft_h * s, mats["plaster"], yaw_b=yaw_b)
        box(0, 0, (0.28 + shaft_h + 0.15), 0.56, 0.56, 0.3, mats["plaster"])
    elif typ == "framed_art":
        # UPD-105: quadro emoldurado + slots neon (teste de emissao com motivo diegetico:
        # arte emoldurada com retro-iluminacao); frente = -dz local; arte = caveira
        box(0, 0, 1.7, 2.3, 0.08, 1.6, mats["wood"])
        box(0, -0.055, 1.7, 2.0, 0.03, 1.3, mats["alpha:mansao_decal_caveira"])
        for sdx in (-1.02, 1.02):
            box(sdx, -0.07, 1.7, 0.22, 0.05, 1.62, mats["wood"])
        for dy in (0.98, 2.42):
            box(0, -0.07, dy, 2.26, 0.05, 0.22, mats["wood"])
        box(0, -0.1, 2.56, 2.5, 0.06, 0.07, mats["neon_mag"])
        box(0, -0.1, 0.84, 2.5, 0.06, 0.07, mats["neon_cyan"])
        for sdx in (-1.24, 1.24):
            box(sdx, -0.1, 1.7, 0.07, 0.06, 1.75, mats["neon_mag"] if sdx < 0 else mats["neon_cyan"])
    elif typ == "steps":
        # UPD-096: degraus de acesso (limiar/piscina) descendo para +dz local
        for i, hh in enumerate((0.45, 0.3, 0.15)):
            box(0, -0.32 + i * 0.32, hh / 2, 1.7, 0.34, hh, mats["basalt"] if (asset.get("material") == "basalt") else mats["concrete"])
    elif typ == "palm_tree":
        # UPD-100: metodo ANTIGO do projeto (gen_architecture.palm): tronco curvo em
        # segmentos afunilados + frondes em 2 segmentos (sobe, depois cai) com a
        # textura de palmeira do Mestre — geometria, nao cards alpha
        rot0 = float(asset.get("rot_y", 0.0))
        base = B(x, z, base_y)
        dir_b = Vector((math.sin(rot0), -math.cos(rot0), 0.0))
        perp_b = Vector((-dir_b.y, dir_b.x, 0.0))
        trunk_h = 3.8 * s
        pts = []
        for i in range(5):
            t = i / 4
            off = dir_b * (0.38 * t * t * s) + perp_b * (0.10 * t * t * s)
            pts.append(base + off + Vector((0, 0, trunk_h * t)))
        for i in range(4):
            t0, t1 = i / 4, (i + 1) / 4
            r1 = (0.17 + (0.09 - 0.17) * t0) * s
            r2 = (0.17 + (0.09 - 0.17) * t1) * s
            add_seg(bm, pts[i], pts[i + 1], r1, r2, mats["bark"], segments=7)
        top = pts[-1] + Vector((0, 0, 0.05 * s))
        add_cone_up(bm, top.x, -top.y, top.z, 0.24 * s, 0.2 * s, 0.2 * s, mats["bark"], segments=8)
        for k in range(8):
            ang = rot0 + k * (2 * math.pi / 8) + 0.35
            d_b = Vector((math.sin(ang), -math.cos(ang), 0.0))
            # UPD-100b: fitas afuniladas em 3 segmentos seguindo o arco (forma antiga,
            # leitura de folha de perto — cone fino virava arame no close-up)
            p_prev = top
            for (reach, rise, wid) in ((0.55, 0.42, 0.34), (0.55, 0.28, 0.26), (0.55, -0.38, 0.14)):
                p_next = p_prev + d_b * (reach * s) + Vector((0, 0, rise * s))
                horiz = (p_next - p_prev).length
                midp = (p_prev + p_next) * 0.5
                yaw = math.atan2(d_b.y, d_b.x)
                pitch = -math.atan2(p_next.z - p_prev.z, reach * s)
                add_box_rot(bm, midp, (horiz + 0.04 * s, wid * s, 0.035 * s),
                            mats["palm_frond"], yaw=yaw, pitch_y=pitch)
                p_prev = p_next


# ---------------------------------------------------------------- features
def build_features(bm, data, top_floor, roof_bounds, mats, rng):
    feats = data.get("features") or []
    x0, x1, z0, z1, y_base, top_y = roof_bounds
    if "caixa_dagua" in feats and data["roof"]["type"] in ("laje", "misto", "hibrido"):
        build_asset(bm, {"type": "water_tank", "x": x0 + 1.2, "z": z0 + 1.2, "rot_y": 0, "scale": 1.0}, y_base, mats, rng)
    if "antena" in feats:
        ax, az = x1 - 0.8, z0 + 0.8
        ay = top_y if data["roof"]["type"] == "laje" else y_base
        add_cyl(bm, ax, az, ay + 1.1, 0.035, 2.2, mats["iron"])
        for k, dy in enumerate((1.5, 1.85, 2.15)):
            add_box_plan(bm, ax, az, ay + dy, 1.1 - k * 0.25, 0.04, 0.04, mats["iron"])
    if "ac_externo" in feats:
        for f in data["floors"]:
            if int(f["level"]) < 0:
                continue
            fx0 = min(r["rect"]["x"] for r in f["rooms"])
            fx1 = max(r["rect"]["x"] + r["rect"]["w"] for r in f["rooms"])
            fz1 = max(r["rect"]["z"] + r["rect"]["d"] for r in f["rooms"])
            ax = (fx0 + fx1) / 2 + rng.uniform(-1.5, 1.5)
            ay = f["elevation_y"] + 2.0
            add_box_plan(bm, ax, fz1 + 0.16, ay, 0.85, 0.3, 0.62, mats["white_paint"])
            add_cyl(bm, ax, fz1 + 0.32, ay, 0.21, 0.04, mats["black"], axis="plan_z")
    if "toldo_porta" in feats:
        # sobre a porta principal da fachada sul/z-max do terreo
        f0 = next(f for f in data["floors"] if int(f["level"]) == 0)
        main = None
        for wseg in f0.get("walls") or []:
            for op in wseg.get("openings") or []:
                if op.get("main"):
                    main = (wseg, op)
        if main:
            wseg, op = main
            dx, dz = wseg["x2"] - wseg["x1"], wseg["z2"] - wseg["z1"]
            L = math.hypot(dx, dz) or 1.0
            ux, uz = dx / L, dz / L
            cx = wseg["x1"] + ux * op["offset_m"]
            cz = wseg["z1"] + uz * op["offset_m"]
            nx, nz = -uz, ux
            bx = (min(r["rect"]["x"] for r in f0["rooms"]) + max(r["rect"]["x"] + r["rect"]["w"] for r in f0["rooms"])) / 2
            bz = (min(r["rect"]["z"] for r in f0["rooms"]) + max(r["rect"]["z"] + r["rect"]["d"] for r in f0["rooms"])) / 2
            if (cx + nx - bx) * nx + (cz + nz - bz) * nz < 0:
                nx, nz = -nx, -nz
            yaw_b = math.atan2(-dz, dx)
            out = math.atan2(-nz, nx)
            cy = f0["elevation_y"] + op["height"] + 0.28
            add_box_rot(bm, B(cx + nx * 0.55, cz + nz * 0.55, cy),
                        (op["width"] + 0.8, 1.15, 0.07), mats["metal"],
                        yaw=yaw_b, pitch=math.radians(24.0))


# ---------------------------------------------------------------- builder
def build(bm, data, mats):
    rng = random.Random(int(data.get("seed", 42)))
    floors = sorted(data["floors"], key=lambda f: int(f["level"]))
    by_level = {int(f["level"]): f for f in floors}
    holes_by_level = {}
    for st in data.get("stairs") or []:
        holes_by_level.setdefault(int(st["to_level"]), []).append(stair_hole_rect(st))
    centroid_all = (0.0, 0.0)
    for f in floors:
        lv = int(f["level"])
        elev = f["elevation_y"]
        holes = holes_by_level.get(lv, [])
        # UPD-096: cotas de laje por tipo — agua rebaixada, deck/pavers elevados,
        # jardim intermediario (sem coplanar com o chao da cena = sem "vazar")
        top_off = {"piscina": 0.02, "deck": 0.12, "varanda": 0.12, "quadra": 0.12,
                   "estacionamento": 0.06, "externo": 0.06}
        for (cx, cz, w, d, room) in slab_cells(f["rooms"], holes):
            off = top_off.get(str(room.get("type", "")), 0.0)
            add_box_plan(bm, cx, cz, elev + off - 0.09, w, d, 0.18, mats[floor_mat_key(room.get("floor_material", "concrete"))])
        # borda estrutural de piscina (recebe a textura de basalto, nao e so o piso)
        for room in f["rooms"]:
            if room.get("type") == "piscina" and room.get("edge_material"):
                r = room["rect"]
                em = mats[floor_mat_key(room["edge_material"])] if room["edge_material"] in ("basalt", "concrete", "tile") else mats["basalt"]
                t, hh = 0.35, 0.2
                add_box_plan(bm, r["x"] + r["w"] / 2, r["z"] + t / 2, elev + 0.1, r["w"] + t * 2, t, hh, em)
                add_box_plan(bm, r["x"] + r["w"] / 2, r["z"] + r["d"] - t / 2, elev + 0.1, r["w"] + t * 2, t, hh, em)
                add_box_plan(bm, r["x"] + t / 2, r["z"] + r["d"] / 2, elev + 0.1, t, r["d"], hh, em)
                add_box_plan(bm, r["x"] + r["w"] - t / 2, r["z"] + r["d"] / 2, elev + 0.1, t, r["d"], hh, em)
        # rodapé perimetral estrutural (faixa saliente na base das paredes externas)
        plinth = data.get("plinth")
        if plinth and f["rooms"] and lv == 0:
            ph = float(plinth["height"])
            pm = mats[floor_mat_key(plinth["material"])]
            bx0 = min(r["rect"]["x"] for r in f["rooms"])
            bx1 = max(r["rect"]["x"] + r["rect"]["w"] for r in f["rooms"])
            bz0 = min(r["rect"]["z"] for r in f["rooms"])
            bz1 = max(r["rect"]["z"] + r["rect"]["d"] for r in f["rooms"])
            for wseg in f.get("walls") or []:
                x1, z1, x2, z2 = wseg["x1"], wseg["z1"], wseg["x2"], wseg["z2"]
                on_perim = (abs(x1 - x2) < 0.01 and (abs(x1 - bx0) < 0.01 or abs(x1 - bx1) < 0.01)) or \
                           (abs(z1 - z2) < 0.01 and (abs(z1 - bz0) < 0.01 or abs(z1 - bz1) < 0.01))
                if not on_perim:
                    continue
                L = math.hypot(x2 - x1, z2 - z1)
                yaw_b = math.atan2(-(z2 - z1), x2 - x1)
                add_box_plan(bm, (x1 + x2) / 2, (z1 + z2) / 2, elev + ph / 2, L, wseg["thickness"] + 0.14, ph, pm, yaw_b=yaw_b)
        grades = "grades_janelas" in (data.get("features") or [])
        if f.get("rooms"):
            centroid_all = ((min(r["rect"]["x"] for r in f["rooms"]) + max(r["rect"]["x"] + r["rect"]["w"] for r in f["rooms"])) / 2,
                            (min(r["rect"]["z"] for r in f["rooms"]) + max(r["rect"]["z"] + r["rect"]["d"] for r in f["rooms"])) / 2)
        for wseg in f.get("walls") or []:
            build_wall(bm, wseg, elev, mats, grades=grades, centroid=centroid_all)
        for a in f.get("assets") or []:
            build_asset(bm, a, elev, mats, rng)
    # Decals de parede inteira (UPD-094): plano alpha destacado da face externa
    for d in data.get("decals") or []:
        f = by_level[int(d["floor_level"])]
        wall = next((w for w in f.get("walls") or [] if w.get("id") == d.get("wall_id")), None)
        if wall is None:
            continue
        dx, dz = wall["x2"] - wall["x1"], wall["z2"] - wall["z1"]
        L = math.hypot(dx, dz) or 1.0
        ux, uz = dx / L, dz / L
        cx = wall["x1"] + ux * d["offset_m"]
        cz = wall["z1"] + uz * d["offset_m"]
        nx, nz = -uz, ux
        fx0 = min(r["rect"]["x"] for r in f["rooms"])
        fx1 = max(r["rect"]["x"] + r["rect"]["w"] for r in f["rooms"])
        fz0 = min(r["rect"]["z"] for r in f["rooms"])
        fz1 = max(r["rect"]["z"] + r["rect"]["d"] for r in f["rooms"])
        cen = ((fx0 + fx1) / 2, (fz0 + fz1) / 2)
        if (cx + nx - cen[0]) * nx + (cz + nz - cen[1]) * nz < 0:
            nx, nz = -nx, -nz
        add_box_plan(bm, cx + nx * 0.22, cz + nz * 0.22, f["elevation_y"] + d["y_center"],
                     d["width"], 0.04, d["height"], mats[f"alpha:{d['texture']}"], yaw_b=math.atan2(-dz, dx))
    build_stairs(bm, data, by_level, mats)
    top_floor = floors[-1]
    roof_bounds = build_roof(bm, data, top_floor, mats)
    build_features(bm, data, top_floor, roof_bounds, mats, rng)
    return roof_bounds


def main():
    args = parse_args()
    with open(args.input, encoding="utf-8") as fp:
        raw = json.load(fp)
    data, errors, warnings = validate_and_normalize(raw)
    for w in warnings:
        print(f"[CONSTRUCTOR WARN] {w}")
    if errors:
        for e in errors:
            print(f"[CONSTRUCTOR FAIL] {e}")
        raise SystemExit(2)
    tex_dir = os.path.abspath(args.tex)
    overrides = {}
    if args.texture_overrides:
        with open(args.texture_overrides, encoding="utf-8") as fp:
            overrides = json.load(fp)
    # UPD-104: sem override explicito, o catalogador escolhe a textura do elemento
    # pelas palavras-chave do predio (titulo/features/telhado) — deterministico
    try:
        from goblin_texture_catalog import recommend_texture
        ctx = " ".join([str(data.get("title", "")), " ".join(str(x) for x in data.get("features") or []),
                        str((data.get("roof") or {}).get("type", "")), str((data.get("roof") or {}).get("material", "")),
                        " ".join(str(f.get("name", "")) for f in data.get("floors") or [])])
        _elem = {"concrete": "floor", "brick": "wall_exterior", "wood": "wood", "metal": "wall_exterior",
                 "plaster": "wall_exterior", "tile": "floor", "wet_asphalt": "floor", "gravel": "ground",
                 "roof_barro": "roof", "roof_fibro": "roof", "roof_zinco": "roof", "roof_solar": "roof",
                 "deck": "floor", "court": "floor", "pool_water": "floor", "garage": "floor",
                 "sao_tome": "floor", "basalt": "floor", "bark": "foliage", "palm_frond": "foliage"}
        _keys = ["concrete", "brick", "wood", "metal", "plaster", "tile", "wet_asphalt", "gravel",
                 "roof_barro", "roof_fibro", "roof_zinco", "roof_solar", "deck", "court", "pool_water",
                 "garage", "sao_tome", "basalt"]
        for _k in _keys:
            if _k not in overrides:
                _rec = recommend_texture(_elem.get(_k, "wall"), ctx, tex_dir=tex_dir)
                if _rec:
                    overrides[_k] = _rec
        print(f"[CONSTRUCTOR TEXCAT] contexto={ctx[:80]!r}")
    except Exception as e:
        print(f"[CONSTRUCTOR TEXCAT WARN] catalogo indisponivel: {e}")
    alpha_prefixes = []
    for d in data.get("decals") or []:
        alpha_prefixes.append(d["texture"])
    for f in data.get("floors") or []:
        for wseg in f.get("walls") or []:
            if wseg.get("screen"):
                alpha_prefixes.append(wseg["screen"]["texture"])
        pass  # palmeira UPD-100 e geometria segmentada (sem card alpha)
    for f in data.get("floors") or []:
        if any(a.get("type") == "framed_art" for a in f.get("assets") or []):
            alpha_prefixes.append("mansao_decal_caveira")
    factories, mats = build_materials(tex_dir, overrides, alpha_prefixes)
    bid = data["building_id"]
    out_glb = os.path.join(os.path.abspath(args.out), f"{bid}.glb")

    def builder(bm):
        build(bm, data, mats)

    # UPD-094: exportacao propria — UV box nos materiais opacos (padrao dos kits),
    # mas UV 0..1 por face nos planos alpha (decal/screen/fronda/guilhotina) para
    # a textura nao repetir em grade; alphaMode corrigido pelo goblin_glb_patch.
    from goblin_glb_patch import patch_glb_alpha
    alpha_indices = {idx for key, idx in mats.items() if key.startswith("alpha:") or key == "guilhotina"}
    ga.reset_scene()
    mesh = bpy.data.meshes.new(bid)
    obj = bpy.data.objects.new(bid, mesh)
    bpy.context.collection.objects.link(obj)
    for mf in factories:
        obj.data.materials.append(mf())
    bm = bmesh.new()
    builder(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        axis = max(range(3), key=lambda k: abs(n[k]))
        if poly.material_index in alpha_indices:
            others = [k for k in range(3) if k != axis]
            pts = [mesh.vertices[mesh.loops[li].vertex_index].co for li in poly.loop_indices]
            mins = [min(p[k] for p in pts) for k in others]
            maxs = [max(p[k] for p in pts) for k in others]
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                uv_layer.data[li].uv = tuple(
                    (co[others[j]] - mins[j]) / (maxs[j] - mins[j] if maxs[j] > mins[j] else 1.0) for j in range(2))
        else:
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                if axis == 0:
                    uv_layer.data[li].uv = (co.y * 0.4, co.z * 0.4)
                elif axis == 1:
                    uv_layer.data[li].uv = (co.x * 0.4, co.z * 0.4)
                else:
                    uv_layer.data[li].uv = (co.x * 0.4, co.y * 0.4)
    obj.select_set(True)
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(out_glb), export_format="GLB", use_selection=True, export_apply=True)
    print(f"[ARCH GLB OK] {out_glb}")
    patched = patch_glb_alpha(out_glb, cutoffs={
        "M_Alpha_mansao_frond": 0.25,   # folhas finas: limiar baixo preserva os foliolos (doc Godot: alpha antialiasing nao existe no Compatibility)
        "M_Alpha_mansao_cobogo": 0.5,
        "M_Alpha_mansao_decal_caveira": 0.35,
        "M_Alpha_mansao_decal_pichacao": 0.35,
        "M_Guilhotina": 0.4,
    })
    print(f"[CONSTRUCTOR PATCH] alphaMode=MASK em {len(patched)} materiais")
    # Manifest
    floors = sorted(data["floors"], key=lambda f: int(f["level"]))
    top = floors[-1]
    roof_top = top["elevation_y"] + top["ceiling_height"] + (data["roof"]["height"] if data["roof"]["type"] != "laje" else data["roof"].get("parapet_height", 0.0))
    xs = [r["rect"]["x"] for f in floors for r in f["rooms"]] + [r["rect"]["x"] + r["rect"]["w"] for f in floors for r in f["rooms"]]
    zs = [r["rect"]["z"] for f in floors for r in f["rooms"]] + [r["rect"]["z"] + r["rect"]["d"] for f in floors for r in f["rooms"]]
    sockets = []
    for f in floors:
        for wseg in f.get("walls") or []:
            for op in wseg.get("openings") or []:
                if op.get("main"):
                    x1, z1, x2, z2 = wseg["x1"], wseg["z1"], wseg["x2"], wseg["z2"]
                    L = math.hypot(x2 - x1, z2 - z1) or 1.0
                    sockets.append({"id": "entrance_main", "type": "door_link", "floor_level": int(f["level"]),
                                    "x": round(float(x1 + (x2 - x1) * op["offset_m"] / L), 2),
                                    "z": round(float(z1 + (z2 - z1) * op["offset_m"] / L), 2)})
        for r in f.get("rooms") or []:
            sockets.append({"id": f"room_{int(f['level'])}_{r['id']}", "type": "trigger",
                            "x": round(r["rect"]["x"] + r["rect"]["w"] / 2, 2),
                            "z": round(r["rect"]["z"] + r["rect"]["d"] / 2, 2), "label": r.get("label", r["id"])})
    for st in data.get("stairs") or []:
        sockets.append({"id": f"stair_{st.get('id')}", "type": "underground_link" if int(st.get("to_level", 0)) < int(st.get("from_level", 0)) else "door_link",
                        "from_level": int(st["from_level"]), "to_level": int(st["to_level"]),
                        "x": round(float(st["x"]), 2), "z": round(float(st["z"]), 2)})
    manifest = {
        "building_id": bid,
        "title": data.get("title", ""),
        "source_planta": os.path.abspath(args.input),
        "glb": f"res://assets/models/kits/{os.path.basename(os.path.dirname(out_glb))}/{bid}.glb",
        "seed": data.get("seed", 42),
        "bounds_m": {"x": [round(min(xs), 2), round(max(xs), 2)], "z": [round(min(zs), 2), round(max(zs), 2)],
                     "y": [round(min(f["elevation_y"] for f in floors), 2), round(roof_top, 2)]},
        "floors": [{"level": int(f["level"]), "name": f.get("name", ""), "elevation_y": f["elevation_y"],
                    "ceiling_height": f["ceiling_height"],
                    "rooms": [r["id"] for r in f.get("rooms") or []]} for f in floors],
        "roof": data["roof"],
        "external_instances": [
            {"type": a["type"], "glb": EXTERNAL_ASSETS[a["type"]], "floor_level": int(f["level"]),
             "x": float(a.get("x", 0.0)), "y": float(f["elevation_y"]), "z": float(a.get("z", 0.0)),
             "rot_y": float(a.get("rot_y", 0.0)), "scale": float(a.get("scale", 1.0))}
            for f in floors for a in (f.get("assets") or []) if a.get("type") in EXTERNAL_ASSETS
        ],
        "sockets": sockets,
        "warnings": warnings,
    }
    man_path = os.path.abspath(args.manifest) if args.manifest else os.path.join(os.path.dirname(out_glb), f"{bid}_manifest.json")
    os.makedirs(os.path.dirname(man_path), exist_ok=True)
    with open(man_path, "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, indent=2, ensure_ascii=False)
    print(f"[CONSTRUCTOR OK] {out_glb}")
    print(f"[CONSTRUCTOR OK] manifest={man_path}")


if __name__ == "__main__":
    main()
