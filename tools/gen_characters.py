#!/usr/bin/env python3
"""
tools/gen_characters.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_characters.py -- --preset all --out assets/models/characters
"""
import argparse
import importlib
import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Vector, Quaternion


HUMAN_PRESETS = {
    "clara_lopez":       {"gender": 0.0, "height": 0.44, "age": 0.40, "muscle": 0.48, "weight": 0.30, "skin": (0.76, 0.58, 0.48, 1.0), "skin_mhmat": "young_caucasian_female.mhmat", "eye_colors": ["violet", "violet"], "hair_asset": "elvs_short_side_do.mhclo", "hair_tint": [0.95, 0.22, 0.32], "outfit": [("toigo_bodice-style_top.mhclo", "clothes", "Clothes"), ("elvs_pleated_plaid_mini_skirt.mhclo", "clothes", "Clothes"), ("punkduck_female_tight_jeans.mhclo", "clothes", "Clothes"), ("scailman_gogo_platform_boots.mhclo", "clothes", "Clothes"), ("v0rt3x_armsleeves_black_fishnet_medium.mhclo", "clothes", "Clothes"), ("punkduck_spike_collar.mhclo", "clothes", "Clothes"), ("elvs_goth_statement_necklace1.mhclo", "clothes", "Clothes"), ("elvs_short_side_do.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows")], "cloth": (0.10, 0.09, 0.14, 1.0), "cloth_tint": {"toigo_bodice-style_top": [0.55, 0.55, 0.60], "elvs_pleated_plaid_mini_skirt": [0.16, 0.16, 0.20], "punkduck_female_tight_jeans": [1.25, 0.45, 0.85], "scailman_gogo_platform_boots": [0.22, 0.22, 0.25], "v0rt3x_armsleeves_black_fishnet_medium": [0.50, 0.50, 0.55], "punkduck_spike_collar": [0.70, 0.70, 0.75], "elvs_goth_statement_necklace1": [0.45, 0.45, 0.50]}, "inflate": {"elvs_pleated_plaid_mini_skirt": 0.012}, "hair": (0.28, 0.07, 0.10, 1.0), "hair_flat": [0.32, 0.03, 0.045], "brow_flat": [0.16, 0.07, 0.07], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.09, "decimate_cloth": 0.045, "decimate_hair": 0.028},
    "dimitri_guerra":    {"gender": 1.0, "height": 0.667, "age": 0.50, "muscle": 0.84, "weight": 0.275, "proportions": 0.522, "targets": [["measure-shoulder-dist-incr", 0.762], ["torso-scale-horiz-incr", 0.756], ["torso-scale-depth-incr", 0.756], ["measure-waist-circ-decr", 0.343], ["hip-scale-horiz-decr", 0.286], ["buttocks-volume-incr", 0.289], ["measure-upperarm-length-incr", 0.16], ["measure-lowerarm-length-incr", 0.16], ["l-upperarm-scale-depth-incr", 0.756], ["r-upperarm-scale-depth-incr", 0.756], ["l-lowerarm-scale-depth-incr", 0.756], ["r-lowerarm-scale-depth-incr", 0.756], ["l-upperleg-scale-depth-incr", 0.711], ["r-upperleg-scale-depth-incr", 0.711], ["l-lowerleg-scale-depth-incr", 0.711], ["r-lowerleg-scale-depth-incr", 0.711], ["l-hand-scale-incr", 0.073], ["r-hand-scale-incr", 0.073], ["l-foot-scale-incr", 0.04], ["r-foot-scale-incr", 0.04], ["neck-scale-vert-incr", 0.057], ["neck-scale-horiz-incr", 0.3], ["neck-scale-depth-incr", 0.3], ["head-scale-decr", 0.045], ["head-scale-horiz-incr", 0.057], ["head-rectangular", 0.68], ["l-cheek-bones-incr", 0.72], ["r-cheek-bones-incr", 0.72], ["l-cheek-inner-decr", 0.65], ["r-cheek-inner-decr", 0.65], ["forehead-trans-forward", 0.72], ["l-eye-scale-decr", 0.171], ["r-eye-scale-decr", 0.171], ["nose-scale-vert-incr", 0.437], ["nose-scale-horiz-incr", 0.104], ["mouth-scale-horiz-incr", 0.4], ["mouth-upperlip-volume-decr", 0.133], ["mouth-lowerlip-volume-decr", 0.133], ["l-ear-scale-incr", 0.164], ["r-ear-scale-incr", 0.164], ["l-ear-shape-pointed", 0.4], ["r-ear-shape-pointed", 0.4]], "skin": (0.847, 0.663, 0.533, 1.0), "skin_mhmat": "young_caucasian_male.mhmat", "eye_colors": ["brown", "amber"], "hair_asset": "curly2.mhclo", "hair_tint": [5.1, 5.2, 5.3], "hair_bulge": 0.60, "outfit": [("mens_trench_coat_elv1.mhclo", "clothes", "Clothes"), ("elvs_crude_t-shirt_male.mhclo", "clothes", "Clothes"), ("mens_trouser_f_elv_chr.mhclo", "clothes", "Clothes"), ("boots_ankle_male.mhclo", "clothes", "Clothes"), ("faun_beard.mhclo", "clothes", "Clothes"), ("curly2.mhclo", "hair", "Hair"), ("eyebrow009.mhclo", "eyebrows", "Eyebrows")], "cloth": (0.10, 0.09, 0.08, 1.0), "cloth_tint": {"elvs_crude_t-shirt_male": [1.40, 1.40, 1.40], "mens_trouser_f_elv_chr": [0.82, 0.885, 0.972], "boots_ankle_male": [0.901, 0.691, 0.58], "mens_trench_coat_elv1": [0.147, 0.25, 0.459], "faun_beard": [1.0, 1.0, 1.0]}, "inflate": {}, "hair": (0.08, 0.06, 0.05, 1.0), "beard_flat": [0.20, 0.20, 0.21], "brow_tint": [0.15, 0.12, 0.10], "brow_flat": [0.07, 0.05, 0.04], "necklace": False, "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.35, "decimate_hair": 0.5},
    "mamba_black":       {"gender": 1.0, "height": 0.58, "age": 0.35, "muscle": 0.62, "weight": 0.38, "skin": (0.24, 0.15, 0.10, 1.0), "skin_mhmat": "young_african_male.mhmat", "race_dict": {"african": 1.0, "asian": 0.0, "caucasian": 0.0}, "hair_asset": "afro01.mhclo", "hair_tint": [0.35, 0.30, 0.28], "hair_bulge": 0.82, "outfit": [("elvs_crude_t-shirt_male.mhclo", "clothes", "Clothes"), ("cortu_cargo_pants.mhclo", "clothes", "Clothes"), ("mindfront_shoes_biker_boots_male.mhclo", "clothes", "Clothes"), ("afro01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.10, 0.11, 0.14, 1.0), "cloth_tint": [0.20, 0.20, 0.23], "inflate": {"cortu_cargo_pants": 0.005}, "hair": (0.04, 0.04, 0.05, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.25},
    "luiz_nero":         {"gender": 1.0, "height": 0.56, "age": 0.50, "muscle": 0.52, "weight": 0.42, "skin": (0.74, 0.58, 0.48, 1.0), "skin_mhmat": "young_caucasian_male.mhmat", "hair_asset": "short01.mhclo", "hair_tint": [0.65, 0.50, 0.38], "outfit": [("male_elegantsuit01.mhclo", "clothes", "Clothes"), ("mindfront_shoes_biker_boots_male.mhclo", "clothes", "Clothes"), ("short01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.08, 0.09, 0.11, 1.0), "cloth_tint": [0.18, 0.18, 0.20], "hair": (0.16, 0.11, 0.08, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.18},
    "lucrecia_vasquez":  {"gender": 0.0, "height": 0.48, "age": 0.50, "muscle": 0.40, "weight": 0.34, "skin": (0.70, 0.52, 0.44, 1.0), "skin_mhmat": "young_caucasian_female.mhmat", "hair_asset": "long01.mhclo", "hair_tint": [0.50, 0.32, 0.80], "outfit": [("male_elegantsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), ("long01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.08, 0.09, 0.12, 1.0), "cloth_tint": [0.18, 0.18, 0.20], "hair": (0.20, 0.12, 0.30, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False, "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.28},
    "raimundo_silva":    {"gender": 1.0, "height": 0.24, "muscle": 0.28, "weight": 0.30, "skin": (0.58, 0.40, 0.30, 1.0), "cloth": (0.22, 0.26, 0.32, 1.0), "hair": (0.07, 0.06, 0.06, 1.0), "coat": False, "backpack": True,  "oni_mask": False},
    "sylvie_lenoir":     {"gender": 0.0, "height": 0.52, "muscle": 0.42, "weight": 0.36, "skin": (0.80, 0.64, 0.56, 1.0), "cloth": (0.10, 0.32, 0.42, 1.0), "hair": (0.34, 0.22, 0.12, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
    "samir_vasconcelos": {"gender": 1.0, "height": 0.68, "muscle": 0.70, "weight": 0.52, "skin": (0.52, 0.36, 0.26, 1.0), "cloth": (0.28, 0.24, 0.16, 1.0), "hair": (0.06, 0.05, 0.05, 1.0), "coat": False, "backpack": True,  "oni_mask": False},
    "kitsune_999":       {"gender": 0.0, "height": 0.48, "muscle": 0.48, "weight": 0.32, "skin": (0.74, 0.58, 0.50, 1.0), "cloth": (0.08, 0.08, 0.11, 1.0), "hair": (0.05, 0.05, 0.07, 1.0), "coat": False, "backpack": True,  "oni_mask": True},
    "npc_vigia":         {"gender": 1.0, "height": 0.62, "muscle": 0.65, "weight": 0.58, "skin": (0.68, 0.52, 0.42, 1.0), "cloth": (0.10, 0.16, 0.30, 1.0), "hair": (0.12, 0.10, 0.09, 1.0), "coat": False, "backpack": False, "oni_mask": False},
    "npc_guarda":        {"gender": 1.0, "height": 0.66, "muscle": 0.68, "weight": 0.54, "skin": (0.64, 0.48, 0.38, 1.0), "cloth": (0.14, 0.26, 0.16, 1.0), "hair": (0.10, 0.09, 0.08, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
    "npc_ermitao":       {"gender": 1.0, "height": 0.50, "muscle": 0.38, "weight": 0.38, "skin": (0.60, 0.44, 0.36, 1.0), "cloth": (0.28, 0.22, 0.17, 1.0), "hair": (0.58, 0.56, 0.54, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
}

CREATURE_PRESETS = {
    "ent_vampiro_colonial": {"color": (0.22, 0.06, 0.10, 1.0), "scale": 1.12, "quadruped": False},
    "ent_lobisomem":        {"color": (0.14, 0.11, 0.10, 1.0), "scale": 1.32, "quadruped": False},
    "ent_chupacabra":       {"color": (0.20, 0.26, 0.16, 1.0), "scale": 0.86, "quadruped": False},
    "ent_fantasma":         {"color": (0.45, 0.72, 0.78, 1.0), "scale": 1.05, "quadruped": False},
    "ent_homem_anfibio":    {"color": (0.10, 0.32, 0.26, 1.0), "scale": 1.15, "quadruped": False},
    "fauna_jacare_mutante": {"color": (0.14, 0.24, 0.12, 1.0), "scale": 1.25, "quadruped": True},
    "fauna_onca":           {"color": (0.62, 0.44, 0.16, 1.0), "scale": 0.85, "quadruped": True},
    "fauna_cao":            {"color": (0.24, 0.18, 0.14, 1.0), "scale": 0.65, "quadruped": True},
}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", type=str, default="all")
    parser.add_argument("--out", type=str, default="assets/models/characters")
    return parser.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def dynamic_import_mpfb(module_tail: str, class_name: str):
    # UPD-077: addon_utils.enable falhava silencioso nesta maquina; bpy.ops funciona (provado).
    try:
        for ext in ("bl_ext.blender_org.mpfb", "bl_ext.user_default.mpfb", "mpfb"):
            try:
                bpy.ops.preferences.addon_enable(module=ext)
                break
            except Exception:
                pass
    except Exception:
        pass
    for mod_name in list(sys.modules.keys()):
        if mod_name.endswith(module_tail) or module_tail in mod_name:
            mod = sys.modules[mod_name]
            if hasattr(mod, class_name):
                return getattr(mod, class_name)
    for prefix in ("bl_ext.blender_org.mpfb.", "bl_ext.user_default.mpfb.", "mpfb."):
        try:
            mod = importlib.import_module(prefix + module_tail)
            if hasattr(mod, class_name):
                return getattr(mod, class_name)
        except Exception:
            continue
    return None


def make_mat(name: str, color: tuple[float, float, float, float], roughness: float = 0.72) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    return mat


def attach_accessories(arm_obj: bpy.types.Object, cfg: dict, is_mpfb: bool) -> None:
    spine_bone = next((b.name for b in arm_obj.data.bones if "spine" in b.name.lower()), None)
    head_bone = next((b.name for b in arm_obj.data.bones if "head" in b.name.lower()), None)

    if spine_bone and cfg.get("backpack"):
        mesh = bpy.data.meshes.new("BackpackMesh")
        pack = bpy.data.objects.new("BackpackProp", mesh)
        bpy.context.collection.objects.link(pack)
        pack.data.materials.append(make_mat("M_PackDark", (0.09, 0.07, 0.06, 1.0), 0.8))
        bm = bmesh.new()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x *= 0.22
            v.co.y *= 0.13
            v.co.z *= 0.26
            v.co += Vector((0.0, 0.16 if is_mpfb else -0.16, 1.12))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.03, segments=2, affect="EDGES")
        bm.to_mesh(mesh)
        bm.free()
        vg = pack.vertex_groups.new(name=spine_bone)
        vg.add(list(range(len(pack.data.vertices))), 1.0, "REPLACE")
        pack.parent = arm_obj
        pack.modifiers.new("Armature", "ARMATURE").object = arm_obj

    if spine_bone and cfg.get("necklace"):
        # Colar de dentes + pingente-bala (ficha do Dimitri): arco no peito + cápsula central
        _top_z = 0.0
        for _o in bpy.data.objects:
            if _o.type == "MESH":
                for _c in _o.bound_box:
                    _top_z = max(_top_z, (_o.matrix_world @ Vector(_c)).z)
        _s = _top_z / 1.99  # escala relativa (Dimitri ~1.99m); personagens menores encolhem o colar junto
        _neck_z = 1.50 * _s
        _nmesh = bpy.data.meshes.new("NecklaceMesh")
        _neck_ob = bpy.data.objects.new("Necklace", _nmesh)
        bpy.context.collection.objects.link(_neck_ob)
        _nmesh.materials.append(make_mat("M_BoneTeeth", (0.82, 0.76, 0.62, 1.0), 0.5))
        _nmesh.materials.append(make_mat("M_BulletMetal", (0.45, 0.46, 0.48, 1.0), 0.35))
        _nmesh.materials.append(make_mat("M_BulletTip", (0.55, 0.32, 0.16, 1.0), 0.4))
        _bm = bmesh.new()
        for _i in range(7):
            _t = -1.0 + _i * (2.0 / 6.0)
            _cone = bmesh.ops.create_cone(_bm, cap_ends=True, segments=6, radius1=0.0015, radius2=0.015 * _s, depth=0.06 * _s)
            _cx = _t * 0.10 * _s
            _cy = -(0.20 - abs(_t) * 0.11) * _s
            _cz = _neck_z - (1.0 - abs(_t)) * 0.10 * _s
            for _v in _cone["verts"]:
                _v.co += Vector((_cx, _cy, _cz))
            for _f in set(f for _v in _cone["verts"] for f in _v.link_faces):
                _f.material_index = 0
        _body = bmesh.ops.create_cone(_bm, cap_ends=True, segments=8, radius1=0.019 * _s, radius2=0.019 * _s, depth=0.065 * _s)
        for _v in _body["verts"]:
            _v.co += Vector((0.0, -0.205 * _s, _neck_z - 0.185 * _s))
        for _f in set(f for _v in _body["verts"] for f in _v.link_faces):
            _f.material_index = 1
        _tip = bmesh.ops.create_cone(_bm, cap_ends=True, segments=8, radius1=0.0015, radius2=0.018 * _s, depth=0.032 * _s)
        for _v in _tip["verts"]:
            _v.co += Vector((0.0, -0.205 * _s, _neck_z - 0.235 * _s))
        for _f in set(f for _v in _tip["verts"] for f in _v.link_faces):
            _f.material_index = 2
        _bm.to_mesh(_nmesh)
        _bm.free()
        _vg = _neck_ob.vertex_groups.new(name=spine_bone)
        _vg.add(list(range(len(_neck_ob.data.vertices))), 1.0, "REPLACE")
        _neck_ob.parent = arm_obj
        _neck_ob.modifiers.new("Armature", "ARMATURE").object = arm_obj

    if head_bone and cfg.get("oni_mask"):
        mesh_m = bpy.data.meshes.new("OniMaskMesh")
        mask = bpy.data.objects.new("OniHanyaMask", mesh_m)
        bpy.context.collection.objects.link(mask)
        mask.data.materials.append(make_mat("M_OniWhite", (0.86, 0.82, 0.78, 1.0), 0.45))
        mask.data.materials.append(make_mat("M_OniCrimson", (0.76, 0.08, 0.14, 1.0), 0.45))
        bm = bmesh.new()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x *= 0.19
            v.co.y *= 0.06
            v.co.z *= 0.22
            v.co += Vector((0.0, -0.11 if is_mpfb else 0.11, 1.59))
        for f in bm.faces:
            f.material_index = 0
        for sx in (-0.06, 0.06):
            horn = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.022, radius2=0.004, depth=0.11)
            for v in horn["verts"]:
                v.co += Vector((sx, -0.10 if is_mpfb else 0.10, 1.72))
            for f in set(f for v in horn["verts"] for f in v.link_faces):
                f.material_index = 1
        bm.to_mesh(mesh_m)
        bm.free()
        vg = mask.vertex_groups.new(name=head_bone)
        vg.add(list(range(len(mask.data.vertices))), 1.0, "REPLACE")
        mask.parent = arm_obj
        mask.modifiers.new("Armature", "ARMATURE").object = arm_obj


def try_build_mpfb2_human(name: str, cfg: dict) -> bpy.types.Object | None:
    HumanService = dynamic_import_mpfb("mpfb.services.humanservice", "HumanService")
    if HumanService is None:
        return None
    try:
        # MPFB atual exige o sub-dicionario "race" (Spike 01.0/S0.2): partir do default oficial.
        TargetService = dynamic_import_mpfb("mpfb.services.targetservice", "TargetService")
        macro = TargetService.get_default_macro_info_dict() if TargetService is not None else {
            "gender": 0.5, "age": 0.45, "muscle": 0.5, "weight": 0.5, "height": 0.5,
            "proportions": 0.50, "race": {"african": 0.0, "asian": 0.0, "caucasian": 1.0},
        }
        macro.update({
            "gender": cfg["gender"],
            "age": cfg.get("age", 0.45),
            "muscle": cfg["muscle"],
            "weight": cfg["weight"],
            "height": cfg["height"],
            "proportions": cfg.get("proportions", 0.50),
        })
        macro["race"] = cfg.get("race_dict", {"african": 0.0, "asian": 0.0, "caucasian": 1.0})
        # detailed_helpers/extra_vertex_groups=True SAO OBRIGATORIOS: False exclui os grupos joint-*
        # e o rig cai nas posicoes-padrao pequenas do JSON (pivos a ~0.35x -> toda rotacao estica; Spike 01.0).
        basemesh = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, scale=0.1, macro_detail_dict=macro)
        # Targets extras da ficha (Studio): carrega shape keys e aplica valores; loga o que entrou.
        _targets = cfg.get("targets") or []
        if _targets and TargetService is not None:
            try:
                TargetService.bulk_load_targets(basemesh, [{"target": _t[0], "value": float(_t[1])} for _t in _targets])
                _loaded = {kb.name for kb in basemesh.data.shape_keys.key_blocks} if basemesh.data.shape_keys else set()
                _applied = [str(_t[0]) for _t in _targets if any(str(_t[0]).split("/")[-1].lower() in _k.lower() for _k in _loaded)]
                print(f"[TARGETS] aplicados {len(_applied)}/{len(_targets)}: {_applied}")
                _missing = [str(_t[0]) for _t in _targets if str(_t[0]) not in _applied]
                if _missing:
                    print(f"[TARGETS] NAO resolvidos: {_missing}")
            except Exception as _exc_t:
                print(f"[AVISO TARGETS] {_exc_t}")
        arm_obj = HumanService.add_builtin_rig(basemesh, "game_engine", import_weights=True)

        # Roupas/cabelo dos asset packs (CC0/CC-BY) — Spike 01.0/S0.2 provou a API:
        # HumanService.add_mhclo_asset(find_asset_absolute_path("<nome>.mhclo", subdir), basemesh, asset_type=...)
        AssetService = dynamic_import_mpfb("mpfb.services.assetservice", "AssetService")
        # Pele do pack (GAMEENGINE exporta limpo) antes das roupas, se o preset declarar skin_mhmat.
        _skin_mhmat = cfg.get("skin_mhmat")
        if _skin_mhmat and AssetService is not None:
            try:
                _skin_pth = AssetService.find_asset_absolute_path(_skin_mhmat, asset_subdir="skins")
                if _skin_pth:
                    HumanService.set_character_skin(_skin_pth, basemesh, skin_type="GAMEENGINE")
            except Exception as _exc:
                print(f"[AVISO SKIN] {_skin_mhmat}: {_exc}")
        _outfit = cfg.get("outfit") or (
            [("female_casualsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), (cfg.get("hair_asset", "long01.mhclo"), "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")]
            if cfg["gender"] == 0.0 else
            [("male_casualsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), (cfg.get("hair_asset", "short01.mhclo"), "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")]
        )
        if AssetService is not None:
            for _frag, _subdir, _atype in _outfit:
                try:
                    _pth = AssetService.find_asset_absolute_path(_frag, asset_subdir=_subdir)
                    if _pth:
                        HumanService.add_mhclo_asset(_pth, basemesh, asset_type=_atype, subdiv_levels=1, material_type="MAKESKIN")
                except Exception as _exc:
                    print(f"[AVISO ROUPA] {_frag}: {_exc}")

        # Globos separados do pack de olhos (malha propria, UV de textura de olho):
        # criados aqui (ponto do fluxo em que o refit aceita) e vestidos apos a
        # repintura do atlas, removendo os globos fundidos do corpo.
        _eye_ob = None
        try:
            _eye_mesh_p = AssetService.find_asset_absolute_path("low-poly.mhclo", asset_subdir="eyes/low-poly") if AssetService is not None else None
            if _eye_mesh_p:
                _eye_ob = HumanService.add_mhclo_asset(_eye_mesh_p, basemesh, asset_type="Eyes", subdiv_levels=1, material_type="MAKESKIN")
                print(f"[EYE-OBJ] globos separados: {_eye_ob.name if _eye_ob else None}")
        except Exception as _exc_eyeob:
            print(f"[AVISO EYE-OBJ] {_exc_eyeob}")
            _eye_ob = None

        # Tingimento do cabelo sobre a textura do asset (preserva luzes; Spike 01.0/S0.3)
        _tint = cfg.get("hair_tint")
        _hair_frag = (cfg.get("hair_asset") or "").replace(".mhclo", "")
        if _tint and _hair_frag:
            _hair_ob = next((o for o in bpy.data.objects if _hair_frag in o.name), None)
            if _hair_ob is not None:
                try:
                    import numpy as _np

                    for _mat in _hair_ob.data.materials:
                        if _mat is None or not _mat.node_tree:
                            continue
                        _tex_nodes = [n for n in _mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image is not None]
                        _tex_nodes.sort(key=lambda n: 0 if n.image.colorspace_settings.name == "sRGB" else 1)
                        for _node in _tex_nodes:
                            if True:
                                _src = _node.image
                                _w, _h = _src.size
                                _arr = _np.empty(len(_src.pixels), dtype=_np.float32)
                                _src.pixels.foreach_get(_arr)
                                _arr = _arr.reshape(_h, _w, 4)
                                _flat = cfg.get("hair_flat")
                                if _flat:
                                    _lum = _arr[:, :, 0] * 0.2126 + _arr[:, :, 1] * 0.7152 + _arr[:, :, 2] * 0.0722
                                    _mask = _arr[:, :, 3] > 0.05
                                    _p99 = float(_np.percentile(_lum[_mask], 99)) if _np.any(_mask) else 1.0
                                    _g = _np.clip(_lum / max(_p99, 1e-4), 0.0, 1.0)
                                    _arr[:, :, :3] = _np.array(_flat, dtype=_np.float32)[None, None, :] * (0.30 + 0.70 * _g[:, :, None]) * 1.6
                                else:
                                    _arr[:, :, :3] = _np.clip(_arr[:, :, :3] * _np.array(_tint, dtype=_np.float32), 0.0, 1.0)
                                _new = bpy.data.images.new("HairTint", _w, _h, alpha=True)
                                _new.pixels.foreach_set(_arr.ravel())
                                _new.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src.filepath)), _hair_frag + "_tint.png")
                                _new.file_format = "PNG"
                                _new.save()
                                _node.image = _new
                                break
                except Exception as _exc:
                    print(f"[AVISO HAIR TINT] {_exc}")

        # Tint da roupa do pack (multiplicativo sobre o diffuse sRGB; ficha do Dimitri = vinho/preto)
        _cloth_tint = cfg.get("cloth_tint")
        if _cloth_tint:
            try:
                import numpy as _np2

                _cloth_frags = [f[0].replace(".mhclo", "").lower() for f in (cfg.get("outfit") or [("male_casualsuit01.mhclo", "clothes", "Clothes")]) if len(f) > 1 and f[1] == "clothes"]
                for _ob in bpy.data.objects:
                    _mats = _ob.data.materials if _ob.type == "MESH" else []
                    _hay = (_ob.name + " " + " ".join(m.name if m else "" for m in _mats)).lower()
                    _frag_match = next((_fr for _fr in _cloth_frags if _fr in _hay), None)
                    if not _frag_match:
                        continue
                    _tint_r = _cloth_tint.get(_frag_match, [1.0, 1.0, 1.0]) if isinstance(_cloth_tint, dict) else _cloth_tint
                    for _mat in _mats:
                        if _mat is None or not _mat.node_tree:
                            continue
                        for _node in _mat.node_tree.nodes:
                            if _node.type == "TEX_IMAGE" and _node.image is not None and _node.image.colorspace_settings.name == "sRGB":
                                _src2 = _node.image
                                _w2, _h2 = _src2.size
                                _arr2 = _np2.empty(len(_src2.pixels), dtype=_np2.float32)
                                _src2.pixels.foreach_get(_arr2)
                                _arr2 = _arr2.reshape(_h2, _w2, 4)
                                _arr2[:, :, :3] = _np2.clip(_arr2[:, :, :3] * _np2.array(_tint_r, dtype=_np2.float32), 0.0, 1.0)
                                # Fundo branco nao usado do atlas -> cor media da peca:
                                # faces grandes decimadas interpolam texels do fundo e
                                # vazam bege/branco na Godot (rasgo no abdomen da Clara).
                                _lum2 = _arr2[:, :, 0] * 0.2126 + _arr2[:, :, 1] * 0.7152 + _arr2[:, :, 2] * 0.0722
                                _sat2 = _arr2[:, :, :3].max(axis=2) - _arr2[:, :, :3].min(axis=2)
                                _bg2 = (_lum2 > 0.85) & (_sat2 < 0.15)
                                if float(_bg2.mean()) > 0.25:
                                    _fill2 = _arr2[~_bg2][:, :3].mean(axis=0)
                                    _arr2[_bg2] = (*_fill2, 1.0)
                                _new2 = bpy.data.images.new("ClothTint", _w2, _h2, alpha=True)
                                _new2.pixels.foreach_set(_arr2.ravel())
                                _base2 = os.path.splitext(os.path.basename(_src2.filepath))[0] if _src2.filepath else "cloth"
                                _new2.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src2.filepath)), _base2 + "_dtint.png")
                                _new2.file_format = "PNG"
                                _new2.save()
                                _node.image = _new2
                                break
            except Exception as _exc2:
                print(f"[AVISO CLOTH TINT] {_exc2}")

        # Olhos COM IRIS: os globos sao ilhas UV no atlas do corpo (sem mesh/material
        # separado — provado por sondagem 2026-12-18); repintar as ilhas dos globos
        # no difuso da pele (esclera + iris/pupila por olho). Ilhas medidas no atlas
        # 2048 dos skins caucasianos (layout UV unico da base): A u.008-.080 = olho
        # DIREITO do personagem (x<0), B u.082-.153 = ESQUERDO (x>0); v .544-.637;
        # centros da iris (faces frontais): A(.0502,.5892) B(.1105,.5901).
        # cfg["eye_colors"] = [direito, esquerdo], nomes em _iris_rgb (default brown/brown).
        try:
            import numpy as _npe

            _iris_rgb = {"brown": (0.32, 0.16, 0.07), "amber": (0.95, 0.55, 0.06), "violet": (0.42, 0.18, 0.72), "pink": (0.85, 0.35, 0.55), "blue": (0.16, 0.32, 0.58), "deepblue": (0.10, 0.20, 0.45), "green": (0.16, 0.42, 0.24), "grey": (0.36, 0.38, 0.39), "lightblue": (0.48, 0.68, 0.88), "ice": (0.62, 0.78, 0.95)}
            _eye_cols = cfg.get("eye_colors") or ["brown", "brown"]
            _islands = [
                (0.008, 0.080, 0.544, 0.637, (0.0493, 0.5936)),
                (0.082, 0.153, 0.544, 0.637, (0.1135, 0.5939)),
            ]
            _body_ob = basemesh
            for _mat in _body_ob.data.materials:
                if _mat is None or not _mat.node_tree:
                    continue
                _src_nodes = [n for n in _mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image is not None and n.image.colorspace_settings.name == "sRGB"]
                if not _src_nodes:
                    continue
                _node = _src_nodes[0]
                _src = _node.image
                _w, _h = _src.size
                _arr = _npe.empty(len(_src.pixels), dtype=_npe.float32)
                _src.pixels.foreach_get(_arr)
                _arr = _arr.reshape(_h, _w, 4)
                for _idx, (_u0, _u1, _v0, _v1, (_cu, _cv)) in enumerate(_islands):
                    _x0, _x1 = int(_u0 * _w), int(_u1 * _w)
                    _y0, _y1 = int(_v0 * _h), int(_v1 * _h)
                    _sub = _arr[_y0:_y1, _x0:_x1]
                    _yy, _xx = _npe.mgrid[_y0:_y1, _x0:_x1]
                    _eu = (_xx - (_u0 + _u1) * 0.5 * _w) / (0.034 * _w)
                    _ev = (_yy - (_v0 + _v1) * 0.5 * _h) / (0.043 * _h)
                    _sub[(_eu * _eu + _ev * _ev) <= 1.0] = (0.92, 0.89, 0.82, 1.0)
                    _arr[_y0:_y1, _x0:_x1] = _sub
                    # Textura REAL do olho projetada por direcao radial interpolada:
                    # amostra o disco da textura do pack (brown_eye.png; amber =
                    # recolor da marrom) por texel via posicao interpolada da face.
                    # Disco A medido na imagem 1024: centro PIL (291,730), raio iris ~150px.
                    try:
                        _uvl = _body_ob.data.uv_layers.active
                        _mw = _body_ob.matrix_world
                        _faces = []
                        for _poly in _body_ob.data.polygons:
                            _uvs0 = [_uvl.data[_li].uv for _li in _poly.loop_indices]
                            _uc0 = sum(_u.x for _u in _uvs0) / len(_uvs0)
                            _vc0 = sum(_u.y for _u in _uvs0) / len(_uvs0)
                            if _u0 <= _uc0 <= _u1 and _v0 <= _vc0 <= _v1:
                                _faces.append(_poly)
                        _cor = str(_eye_cols[_idx])
                        _eye_tex_map = {
                            "brown": ("wojackowl_brown_eyes_toon/brown_eye_toon.png", (299.0, 723.0), 129.0),
                            "amber": ("wojackowl_brown_eyes_toon/brown_eye_toon.png", (299.0, 723.0), 129.0),
                        }
                        _entry = _eye_tex_map.get(_cor)
                        _tex_rel, (_disc_cx, _disc_cy), _disc_r = _entry if _entry else (f"{_cor}_eye.png", (291.0, 730.0), 150.0)
                        _tex_path = AssetService.find_asset_absolute_path(_tex_rel, asset_subdir="eyes/materials") if AssetService is not None else None
                        if _tex_path is None and _entry:
                            _tex_path = AssetService.find_asset_absolute_path("brown_eye.png", asset_subdir="eyes/materials") if AssetService is not None else None
                            _disc_cx, _disc_cy, _disc_r = 291.0, 730.0, 150.0
                        if _faces and _tex_path:
                            _timg = bpy.data.images.load(str(_tex_path))
                            _tw, _th = _timg.size
                            _tarr = _npe.empty(len(_timg.pixels), dtype=_npe.float32)
                            _timg.pixels.foreach_get(_tarr)
                            _tarr = _tarr.reshape(_th, _tw, 4).copy()
                            _dcx, _dcy = _disc_cx, float(_th - 1 - _disc_cy)
                            if _cor == "amber":
                                _ty, _tx = _npe.mgrid[0:_th, 0:_tw]
                                _td2 = (_tx - _dcx) ** 2 + (_ty - _dcy) ** 2
                                _lum = _tarr[:, :, 0] * 0.2126 + _tarr[:, :, 1] * 0.7152 + _tarr[:, :, 2] * 0.0722
                                _imask = (_td2 <= _disc_r ** 2) & (_lum > 0.04)
                                _tarr[_imask, 0] = 0.80
                                _tarr[_imask, 1] = 0.35
                                _tarr[_imask, 2] = 0.02
                            _centers = [_mw @ _p.center for _p in _faces]
                            _center = Vector((
                                (min(c.x for c in _centers) + max(c.x for c in _centers)) * 0.5,
                                (min(c.y for c in _centers) + max(c.y for c in _centers)) * 0.5,
                                (min(c.z for c in _centers) + max(c.z for c in _centers)) * 0.5,
                            ))
                            _front6 = sorted(_faces, key=lambda _p: (_mw @ _p.center).y)[:6]
                            _fwd = sum((_mw @ _p.center for _p in _front6), Vector((0.0, 0.0, 0.0))) / len(_front6) - _center
                            _fwd.normalize()
                            _uax = Vector((0.0, 0.0, 1.0)).cross(_fwd)
                            if _uax.length < 1e-4:
                                _uax = Vector((1.0, 0.0, 0.0))
                            _uax.normalize()
                            _vax = _fwd.cross(_uax)
                            _f_np = _npe.array([_fwd.x, _fwd.y, _fwd.z], dtype=_npe.float32)
                            _ua_np = _npe.array([_uax.x, _uax.y, _uax.z], dtype=_npe.float32)
                            _va_np = _npe.array([_vax.x, _vax.y, _vax.z], dtype=_npe.float32)
                            _vpos = {v.index: (_mw @ v.co) for v in _body_ob.data.vertices}
                            import math as _math_eye

                            _tan27 = _math_eye.tan(_math_eye.radians(27.0))
                            for _poly in _faces:
                                _pts = [(_uvl.data[_li].uv.x * _w, _uvl.data[_li].uv.y * _h) for _li in _poly.loop_indices]
                                _wpos = [_vpos[_vi] for _vi in _poly.vertices]
                                for _ti in range(1, len(_pts) - 1):
                                    (_ax, _ay), (_bx, _by), (_cx2, _cy2) = _pts[0], _pts[_ti], _pts[_ti + 1]
                                    _pa, _pb, _pc = _wpos[0], _wpos[_ti], _wpos[_ti + 1]
                                    _minx = max(0, int(min(_ax, _bx, _cx2)))
                                    _maxx = min(_w - 1, int(max(_ax, _bx, _cx2)))
                                    _miny = max(0, int(min(_ay, _by, _cy2)))
                                    _maxy = min(_h - 1, int(max(_ay, _by, _cy2)))
                                    if _maxx < _minx or _maxy < _miny:
                                        continue
                                    _gy, _gx = _npe.mgrid[_miny:_maxy + 1, _minx:_maxx + 1]
                                    _e0 = (_bx - _ax) * (_gy - _ay) - (_by - _ay) * (_gx - _ax)
                                    _e1 = (_cx2 - _bx) * (_gy - _by) - (_cy2 - _by) * (_gx - _bx)
                                    _e2 = (_ax - _cx2) * (_gy - _cy2) - (_ay - _cy2) * (_gx - _cx2)
                                    _inside = ((_e0 >= 0) & (_e1 >= 0) & (_e2 >= 0)) | ((_e0 <= 0) & (_e1 <= 0) & (_e2 <= 0))
                                    _denom = (_e0 + _e1 + _e2)
                                    _denom[_denom == 0] = 1.0
                                    _wa = (_e1 / _denom)
                                    _wb = (_e2 / _denom)
                                    _wc = (_e0 / _denom)
                                    _px = _wa * _pa.x + _wb * _pb.x + _wc * _pc.x - _center.x
                                    _py = _wa * _pa.y + _wb * _pb.y + _wc * _pc.y - _center.y
                                    _pz = _wa * _pa.z + _wb * _pb.z + _wc * _pc.z - _center.z
                                    _len = _npe.sqrt(_px * _px + _py * _py + _pz * _pz)
                                    _len[_len < 1e-9] = 1.0
                                    _cosang = _npe.clip((_px * _f_np[0] + _py * _f_np[1] + _pz * _f_np[2]) / _len, -1.0, 1.0)
                                    _theta = _npe.arccos(_cosang)
                                    _sinth = _npe.sin(_theta)
                                    _sinth[_sinth < 1e-4] = 1e-4
                                    _rad = _npe.tan(_theta) / _tan27 * _disc_r * 1.26
                                    _rad = _npe.minimum(_rad, 235.0)
                                    _du = (_px * _ua_np[0] + _py * _ua_np[1] + _pz * _ua_np[2]) / _len / _sinth * _rad
                                    _dv = (_px * _va_np[0] + _py * _va_np[1] + _pz * _va_np[2]) / _len / _sinth * _rad
                                    _sx = _npe.round(_dcx + _du).astype(int)
                                    _sy = _npe.round(_dcy + _dv).astype(int)
                                    _sx = _npe.clip(_sx, 0, _tw - 1)
                                    _sy = _npe.clip(_sy, 0, _th - 1)
                                    _sampled = _tarr[_sy, _sx]
                                    _reg = _arr[_miny:_maxy + 1, _minx:_maxx + 1]
                                    _reg[_inside] = _npe.concatenate([_sampled[_inside][:, :3], _npe.ones((_inside.sum(), 1), dtype=_npe.float32)], axis=1)
                                    _arr[_miny:_maxy + 1, _minx:_maxx + 1] = _reg
                            print(f"[IRIS-TEX] ilha {_idx} {_cor}: {len(_faces)} faces, textura projetada")
                    except Exception as _exc_geo:
                        print(f"[AVISO EYE-GEO] {_exc_geo}")
                _new = bpy.data.images.new("BodyIris", _w, _h, alpha=True)
                _new.pixels.foreach_set(_arr.ravel())
                _new.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src.filepath)), f"{name}_body_iris.png")
                _new.file_format = "PNG"
                _new.save()
                _node.image = _new
                print(f"[IRIS] {_eye_cols} aplicado no difuso de {name}")
                break
        except Exception as _exc_eye:
            print(f"[AVISO EYE] {_exc_eye}")
        # Vestir os globos separados: remover os globos fundidos (faces das ilhas
        # no corpo) e aplicar a textura heterocromica composta do pack
        # (disco esquerdo da textura = olho direito do personagem; direito = esquerdo).
        if _eye_ob is not None:
            try:
                import math as _math_eye
                import numpy as _npg

                _bm3 = bmesh.new()
                _bm3.from_mesh(basemesh.data)
                _uvl3 = _bm3.loops.layers.uv.active
                _del3 = []
                for _f3 in _bm3.faces:
                    _uvs3 = [l[_uvl3].uv for l in _f3.loops]
                    _uc3 = sum(_u.x for _u in _uvs3) / len(_uvs3)
                    _vc3 = sum(_u.y for _u in _uvs3) / len(_uvs3)
                    if (0.008 <= _uc3 <= 0.080 and 0.544 <= _vc3 <= 0.637) or (0.082 <= _uc3 <= 0.153 and 0.544 <= _vc3 <= 0.637):
                        _del3.append(_f3)
                bmesh.ops.delete(_bm3, geom=_del3, context="FACES_ONLY")
                _bm3.to_mesh(basemesh.data)
                _bm3.free()
                _repo_eye_tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "eyes", "hetero_brown_amber.png")
                _repo_violet_tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "eyes", "violet_eyes_small.png")
                _skip_recolor3 = os.path.isfile(_repo_eye_tex) and str(_eye_cols[1]) == "amber"
                _use_violet3 = os.path.isfile(_repo_violet_tex) and str(_eye_cols[0]) == "violet" and str(_eye_cols[1]) == "violet"
                if _use_violet3:
                    _texp3 = _repo_violet_tex
                    _skip_recolor3 = True
                elif _skip_recolor3:
                    _texp3 = _repo_eye_tex
                else:
                    _texp3 = AssetService.find_asset_absolute_path("wojackowl_brown_eyes_toon/brown_eye_toon.png", asset_subdir="eyes/materials") if AssetService is not None else None
                if _texp3:
                    _timg3 = bpy.data.images.load(str(_texp3), check_existing=False)
                    _timg3.update()
                    _tw3, _th3 = _timg3.size
                    _tarr3 = _npg.empty(len(_timg3.pixels), dtype=_npg.float32)
                    _timg3.pixels.foreach_get(_tarr3)
                    _tarr3 = _tarr3.reshape(_th3, _tw3, 4).copy()
                    _flat3 = {"violet": (0.42, 0.18, 0.72), "pink": (0.85, 0.35, 0.55), "amber": (0.80, 0.35, 0.02)}
                    _discs3 = [((299.0, float(_th3 - 1 - 723)), str(_eye_cols[0])), ((718.0, float(_th3 - 1 - 304)), str(_eye_cols[1]))]
                    for (_dcx3, _dcy3), _cor3 in _discs3:
                        if _cor3 not in _flat3 or _skip_recolor3:
                            continue
                        _ty3, _tx3 = _npg.mgrid[0:_th3, 0:_tw3]
                        _td23 = (_tx3 - _dcx3) ** 2 + (_ty3 - _dcy3) ** 2
                        _lum3 = _tarr3[:, :, 0] * 0.2126 + _tarr3[:, :, 1] * 0.7152 + _tarr3[:, :, 2] * 0.0722
                        _imask3 = (_td23 <= 150.0 ** 2) & (_lum3 > 0.04)
                        _frgb3 = _flat3[_cor3]
                        _tarr3[_imask3, 0] = _frgb3[0]
                        _tarr3[_imask3, 1] = _frgb3[1]
                        _tarr3[_imask3, 2] = _frgb3[2]
                    _new3 = bpy.data.images.new("EyeHetero", _tw3, _th3, alpha=True)
                    _new3.pixels.foreach_set(_tarr3.ravel())
                    _new3.filepath_raw = os.path.join(os.path.dirname(str(_texp3)), f"{name}_eyes_hetero.png")
                    _new3.file_format = "PNG"
                    _new3.save()
                    _emat3 = bpy.data.materials.new(name=f"M_{name}_EyesHetero")
                    _emat3.use_nodes = True
                    _bsdf3 = next(n for n in _emat3.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    _bsdf3.inputs["Roughness"].default_value = 0.25
                    _tex3 = _emat3.node_tree.nodes.new("ShaderNodeTexImage")
                    _tex3.image = _new3
                    _emat3.node_tree.links.new(_tex3.outputs["Color"], _bsdf3.inputs["Base Color"])
                    _eye_ob.data.materials.clear()
                    _eye_ob.data.materials.append(_emat3)
                    # Pitch do olhar: o polo da malha de olho aponta para cima/frente;
                    # rotacionar cada globo em torno do proprio centro p/ olhar reto.
                    import math as _math_eye

                    _pitch = 0.35
                    _cos_p, _sin_p = _math_eye.cos(_pitch), _math_eye.sin(_pitch)
                    for _side in (-1.0, 1.0):
                        _vs = [v for v in _eye_ob.data.vertices if v.co.x * _side > 0]
                        if not _vs:
                            continue
                        _px0 = sum(v.co.x for v in _vs) / len(_vs)
                        _py0 = sum(v.co.y for v in _vs) / len(_vs)
                        _pz0 = sum(v.co.z for v in _vs) / len(_vs)
                        for _v in _vs:
                            _dy, _dz = _v.co.y - _py0, _v.co.z - _pz0
                            _v.co.y = _py0 + _dy * _cos_p - _dz * _sin_p
                            _v.co.z = _pz0 + _dy * _sin_p + _dz * _cos_p
                    print("[EYE-PITCH] globos rotacionados +0,35 rad no X por centro")
                    print(f"[EYE-HETERO] globos vestidos, {_eye_cols} faces removidas={len(_del3)}")
            except Exception as _exc_eh:
                print(f"[AVISO EYE-HETERO] {_exc_eh}")
        _brow_tint = cfg.get("brow_tint")
        if _brow_tint:
            try:
                import numpy as _np3

                for _ob in bpy.data.objects:
                    if "eyebrow" not in _ob.name.lower():
                        continue
                    for _mat in _ob.data.materials:
                        if _mat is None or not _mat.node_tree:
                            continue
                        for _node in _mat.node_tree.nodes:
                            if _node.type == "TEX_IMAGE" and _node.image is not None:
                                _src3 = _node.image
                                _w3, _h3 = _src3.size
                                _arr3 = _np3.empty(len(_src3.pixels), dtype=_np3.float32)
                                _src3.pixels.foreach_get(_arr3)
                                _arr3 = _arr3.reshape(_h3, _w3, 4)
                                _arr3[:, :, :3] = _np3.clip(_arr3[:, :, :3] * _np3.array(_brow_tint, dtype=_np3.float32), 0.0, 1.0)
                                _new3 = bpy.data.images.new("BrowTint", _w3, _h3, alpha=True)
                                _new3.pixels.foreach_set(_arr3.ravel())
                                _new3.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src3.filepath)), "eyebrow_tint.png")
                                _new3.file_format = "PNG"
                                _new3.save()
                                _node.image = _new3
                                break
            except Exception as _exc3:
                print(f"[AVISO BROW TINT] {_exc3}")

        # Volume do cabelo ao redor do crânio (fecha a coroa rala do fit; cards de mecha ficam maiores)
        _bulge = cfg.get("hair_bulge")
        if _bulge:
            _top = 0.0
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and "long01" in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _top = max(_top, (_ob.matrix_world @ _v.co).z)
            _c = Vector((0.0, 0.0, _top * 0.88))
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and "long01" in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co.x = _c.x + (_v.co.x - _c.x) * _bulge
                        _v.co.y = _c.y + (_v.co.y - _c.y) * 1.03
                        _v.co.z = _c.z + (_v.co.z - _c.z) * _bulge
        # Deslocar o cabelo (cfg["hair_shift"]=[dx,dy,dz] em metros): libera o rosto
        # quando a franja/mecha frontal cobre os olhos (provado no wavy_bob do Dimitri).
        _hair_shift = cfg.get("hair_shift")
        if _hair_shift:
            _hfrag = str(cfg.get("hair_asset", "")).replace(".mhclo", "").lower()
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _hfrag and _hfrag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co.x += float(_hair_shift[0])
                        _v.co.y += float(_hair_shift[1])
                        _v.co.z += float(_hair_shift[2])
                    print(f"[HAIR_SHIFT] {_ob.name}: {_hair_shift}")

        # Sobrancelha com cor flat (desconecta o diffuse claro; mantém o alpha dos fios)
        if cfg.get("brow_flat") is not None:
            for _ob in bpy.data.objects:
                if "eyebrow" not in _ob.name.lower():
                    continue
                for _mat in _ob.data.materials:
                    if _mat is None or not _mat.node_tree:
                        continue
                    for _node in _mat.node_tree.nodes:
                        if _node.type == "BSDF_PRINCIPLED":
                            _inp = _node.inputs.get("Base Color")
                            if _inp is not None:
                                for _link in list(_mat.node_tree.links):
                                    if _link.to_socket == _inp:
                                        _mat.node_tree.links.remove(_link)
                                _inp.default_value = (*cfg["brow_flat"], 1.0)

        # Regata procedural: remove as mangas das peças listadas em cfg["sleeveless"] (faces altas e laterais).
        # ATENÇÃO (provado no Mamba): em peça justa o critério x/z apaga o tronco junto — só usar com render de conferência.
        _sleeveless = cfg.get("sleeveless") or []
        if _sleeveless:
            try:
                for _ob in bpy.data.objects:
                    if _ob.type != "MESH" or not any(fr in _ob.name.lower() for fr in _sleeveless):
                        continue
                    _top_z = max((_ob.matrix_world @ Vector(c)).z for c in _ob.bound_box)
                    _bm2 = bmesh.new()
                    _bm2.from_mesh(_ob.data)
                    _faces = []
                    for _f in _bm2.faces:
                        _cen = _f.calc_center_median()
                        if abs(_cen.x) > 0.165 and _cen.z > _top_z - 0.32:
                            _faces.append(_f)
                    bmesh.ops.delete(_bm2, geom=_faces, context="FACES_ONLY")
                    _bm2.to_mesh(_ob.data)
                    _bm2.free()
                    print(f"[SLEEVELESS] {_ob.name}: {len(_faces)} faces removidas (top_z={_top_z:.2f})")
            except Exception as _exc4:
                print(f"[AVISO SLEEVELESS] {_exc4}")

        # Assar as morphs (shape keys do macro) na base ANTES de decimar: limpar as chaves
        # revertia a malha ao basis generico e dessincronizava ossos/pivos (Spike 01.0: fator ~0.88).
        for _ob in list(bpy.data.objects):
            if _ob.type == "MESH" and _ob.data.shape_keys and len(_ob.data.shape_keys.key_blocks) > 1:
                _dg = bpy.context.evaluated_depsgraph_get()
                _ob.data = bpy.data.meshes.new_from_object(_ob.evaluated_get(_dg), depsgraph=_dg)
        # Orcamento Iris Xe: o corpo MPFB sai com ~37k polys -> ratio 0.20 mira <=8k (0.28 deu 10.352 tris no spike).
        _hair_frag = str(cfg.get("hair_asset", "")).replace(".mhclo", "").lower()
        for _ob in [o for o in bpy.data.objects if o.type == "MESH"]:
            _lower = _ob.name.lower()
            if "eyebrow" in _lower or "eyelashes" in _lower or "low-poly" in _lower:
                continue  # Spike S0.3: decimar malhas finas afunda sobrancelha na cabeca; globos (86 faces) viram piramide e distorcem a iris
            _is_hair = ("hair" in _lower) or (_hair_frag and _hair_frag in _lower)
            if not _is_hair and len(_ob.data.polygons) > 4000 and float(cfg.get("decimate_cloth", 0.35)) > 0.5:
                continue  # pecas densas hm08 (ex.: trench): decimacao agressiva colapsa a malha fina; moderada (<=0.5) e segura
            if _is_hair and not cfg.get("decimate_hair"):
                continue  # Spike S0.3: idem cabelo, salvo preset com decimate_hair explicito
            try:
                _dec = _ob.modifiers.new("Decimate_IrisXe", "DECIMATE")
                if _ob == basemesh:
                    _dec.ratio = cfg.get("decimate_body", 0.20)
                elif _is_hair:
                    _dec.ratio = float(cfg["decimate_hair"])
                else:
                    _dec.ratio = cfg.get("decimate_cloth", 0.35)
                bpy.context.view_layer.objects.active = _ob
                _ob.select_set(True)
                bpy.ops.object.modifier_apply(modifier=_dec.name)
                _ob.select_set(False)
            except Exception as _exc:
                print(f"[AVISO DECIMATE] {_ob.name}: {_exc}")

        # Corrigir faces invertidas do torso (decimate pode virar faces -> buraco
        # por cull_back na Godot): virar face cuja normal horizontal opoe a radial
        # do eixo do corpo (so na faixa do tronco; mangas/pernas fora do criterio).
        try:
            _Htot = max((basemesh.matrix_world @ Vector(_cv)).z for _cv in basemesh.bound_box)
            _axis_y = sum((basemesh.matrix_world @ Vector(_cv)).y for _cv in basemesh.bound_box) / 8.0
            for _ob in bpy.data.objects:
                if _ob.type != "MESH" or _ob == basemesh:
                    continue
                _bm4 = bmesh.new()
                _bm4.from_mesh(_ob.data)
                _flipped = 0
                for _f4 in _bm4.faces:
                    _cw = _ob.matrix_world @ _f4.calc_center_median()
                    if not (0.55 * _Htot < _cw.z < 0.88 * _Htot and abs(_cw.x) < 0.20):
                        continue
                    _n4 = _ob.matrix_world.to_3x3() @ _f4.normal
                    _radx, _rady = _cw.x, _cw.y - _axis_y
                    if _n4.x * _radx + _n4.y * _rady < 0:
                        _f4.normal_flip()
                        _flipped += 1
                _bm4.to_mesh(_ob.data)
                _bm4.free()
                if _flipped:
                    print(f"[NORMALS] {_ob.name}: {_flipped} faces viradas")
        except Exception as _exc_n:
            print(f"[AVISO NORMALS] {_exc_n}")

        # Encurtar peças selecionadas abaixo do pivô Z (ex.: cardigan longo -> casaco na coxa)
        _shorten = cfg.get("shorten") or {}
        for _frag, _spec in _shorten.items():
            _pivot, _factor = float(_spec[0]), float(_spec[1])
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _frag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        if _v.co.z < _pivot:
                            _v.co.z = _pivot + (_v.co.z - _pivot) * _factor
                    print(f"[SHORTEN] {_ob.name}: hem abaixo de {_pivot} x{_factor}")

        # Inflar peças de roupa selecionadas ao longo das normais (fit: tira a malha de dentro da pele apos o Decimate)
        _inflate = cfg.get("inflate") or {}
        for _frag, _off in _inflate.items():
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _frag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co += _v.normal * float(_off)
                    print(f"[INFLATE] {_ob.name}: {float(_off)}m ao longo das normais")

        # Pele chapada do preset so quando NAO ha skin_mhmat (GAMEENGINE ja aplicou a textura do pack).
        if not cfg.get("skin_mhmat"):
            _skin_mat = make_mat(f"M_{name}_Skin", cfg["skin"])
            if len(basemesh.data.materials) == 0:
                basemesh.data.materials.append(_skin_mat)
            else:
                basemesh.data.materials[0] = _skin_mat
        # Canonizar materiais p/ FBX: nos materiais de pack (MAKESKIN) o exporter nao linka
        # o diffuse no Principled (so a pele GAMEENGINE linka) -> roupas/cabelo importavam
        # sem textura na Godot. Reconstruir Principled simples com o diffuse sRGB do slot.
        for _ob in bpy.data.objects:
            if _ob.type != "MESH":
                continue
            for _idx, _mat in enumerate(list(_ob.data.materials)):
                if _mat is None or not _mat.node_tree:
                    continue
                _diffuse = None
                for _n in _mat.node_tree.nodes:
                    if _n.type == "TEX_IMAGE" and _n.image is not None and _n.image.colorspace_settings.name == "sRGB":
                        _diffuse = _n.image
                        break
                if _diffuse is None:
                    continue
                _new_mat = bpy.data.materials.new(name=_mat.name + "_FBX")
                if not _new_mat.use_nodes:
                    _new_mat.use_nodes = True
                _bsdf = next(n for n in _new_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                _tex = _new_mat.node_tree.nodes.new("ShaderNodeTexImage")
                _tex.image = _diffuse
                _new_mat.node_tree.links.new(_tex.outputs["Color"], _bsdf.inputs["Base Color"])
                if _diffuse.channels == 4:
                    _new_mat.node_tree.links.new(_tex.outputs["Alpha"], _bsdf.inputs["Alpha"])
                    try:
                        _new_mat.blend_method = "CLIP"
                    except Exception:
                        pass
                _bsdf.inputs["Roughness"].default_value = 0.85
                _ob.data.materials[_idx] = _new_mat

        # Barba com cor flat no mesmo tom do cabelo (apos canonizar: o diffuse quase preto satura o tint)
        _beard_flat = cfg.get("beard_flat")
        if _beard_flat is not None:
            for _ob in bpy.data.objects:
                if "beard" not in _ob.name.lower():
                    continue
                for _mat in _ob.data.materials:
                    if _mat is None or not _mat.node_tree:
                        continue
                    for _node in _mat.node_tree.nodes:
                        if _node.type == "BSDF_PRINCIPLED":
                            _inp = _node.inputs.get("Base Color")
                            if _inp is not None:
                                for _link in list(_mat.node_tree.links):
                                    if _link.to_socket == _inp:
                                        _mat.node_tree.links.remove(_link)
                                _inp.default_value = (*_beard_flat, 1.0)

        attach_accessories(arm_obj, cfg, is_mpfb=True)
        print(f"[MPFB2 NOIR OK] {name} ({len(basemesh.data.polygons)} polys)")
        return arm_obj
    except Exception as exc:
        print(f"[AVISO MPFB2] Fallback orgânico para {name} ({exc})")
        clear_scene()
        return None


def build_organic_sculpt_human(name: str, cfg: dict) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("HumanoidRig")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    s = 0.90 + cfg["height"] * 0.16
    bones_def = {
        "Hips":       (None, (0, 0, 0.90), (0, 0, 1.05)),
        "Spine":      ("Hips", (0, 0, 1.05), (0, 0, 1.46)),
        "Head":       ("Spine", (0, 0, 1.48), (0, 0, 1.74)),
        "UpperArm_L": ("Spine", (-0.21, 0, 1.42), (-0.24, 0, 1.13)),
        "LowerArm_L": ("UpperArm_L", (-0.24, 0, 1.13), (-0.24, 0, 0.85)),
        "UpperArm_R": ("Spine", (0.21, 0, 1.42), (0.24, 0, 1.13)),
        "LowerArm_R": ("UpperArm_R", (0.24, 0, 1.13), (0.24, 0, 0.85)),
        "Thigh_L":    ("Hips", (-0.10, 0, 0.90), (-0.10, 0, 0.48)),
        "Shin_L":     ("Thigh_L", (-0.10, 0, 0.48), (-0.10, 0, 0.04)),
        "Thigh_R":    ("Hips", (0.10, 0, 0.90), (0.10, 0, 0.48)),
        "Shin_R":     ("Thigh_R", (0.10, 0, 0.48), (0.10, 0, 0.04)),
    }
    created = {}
    for bn, (par, h, t) in bones_def.items():
        b = eb.new(bn)
        b.head, b.tail = Vector(h) * s, Vector(t) * s
        if par:
            b.parent = created[par]
        created[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(f"{name}_Body", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(make_mat(f"M_{name}_Cloth", cfg["cloth"]))
    obj.data.materials.append(make_mat(f"M_{name}_Skin", cfg["skin"]))
    obj.data.materials.append(make_mat(f"M_{name}_Hair", cfg["hair"]))

    bm = bmesh.new()
    vert_to_bone: list[tuple[int, str]] = []
    parts = [
        ("Hips",       (0, 0, 0.94),      (0.15, 0.11, 0.11), 0, False),
        ("Spine",      (0, 0, 1.26),      (0.18, 0.12, 0.22), 0, False),
        ("Head",       (0, 0, 1.60),      (0.105, 0.115, 0.13), 1, True),
        ("Head",       (0, 0.02, 1.66),   (0.115, 0.125, 0.09), 2, True),
        ("UpperArm_L", (-0.22, 0, 1.27),  (0.055, 0.055, 0.15), 0, False),
        ("LowerArm_L", (-0.24, 0, 0.99),  (0.045, 0.045, 0.14), 1, False),
        ("UpperArm_R", (0.22, 0, 1.27),   (0.055, 0.055, 0.15), 0, False),
        ("LowerArm_R", (0.24, 0, 0.99),   (0.045, 0.045, 0.14), 1, False),
        ("Thigh_L",    (-0.10, 0, 0.69),  (0.072, 0.075, 0.21), 0, False),
        ("Shin_L",     (-0.10, 0, 0.26),  (0.055, 0.060, 0.22), 0, False),
        ("Thigh_R",    (0.10, 0, 0.69),   (0.072, 0.075, 0.21), 0, False),
        ("Shin_R",     (0.10, 0, 0.26),   (0.055, 0.060, 0.22), 0, False),
    ]
    if cfg.get("coat"):
        parts.append(("Hips", (0, 0, 0.78), (0.19, 0.14, 0.18), 0, False))

    for bn, c, rad, mat_idx, is_sph in parts:
        before = len(bm.verts)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0) if is_sph else bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.85, radius2=1.0, depth=2.0)
        for v in ret["verts"]:
            v.co.x = (v.co.x * rad[0] + c[0]) * s
            v.co.y = (v.co.y * rad[1] + c[1]) * s
            v.co.z = (v.co.z * rad[2] + c[2]) * s
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = mat_idx
            f.smooth = True
        bm.verts.ensure_lookup_table()
        for idx in range(before, len(bm.verts)):
            vert_to_bone.append((idx, bn))

    bm.to_mesh(mesh)
    bm.free()
    for b in arm_obj.data.bones:
        obj.vertex_groups.new(name=b.name)
    for v_idx, bn in vert_to_bone:
        obj.vertex_groups[bn].add([v_idx], 1.0, "REPLACE")
    obj.parent = arm_obj
    obj.modifiers.new("Armature", "ARMATURE").object = arm_obj
    attach_accessories(arm_obj, cfg, is_mpfb=False)
    print(f"[FALLBACK ORGÂNICO] {name} gerado")
    return arm_obj


def build_creature_metaball(name: str, cfg: dict) -> bpy.types.Object:
    s = cfg["scale"]
    mball = bpy.data.metaballs.new(f"{name}_MB")
    mball.resolution = 0.08 * s
    mb_obj = bpy.data.objects.new(f"{name}_MBObj", mball)
    bpy.context.collection.objects.link(mb_obj)

    if cfg["quadruped"]:
        pts = [
            ((0, -0.35, 0.55), 0.24), ((0, 0.0, 0.58), 0.26), ((0, 0.45, 0.65), 0.22),
            ((0, 0.72, 0.72), 0.17), ((-0.18, 0.35, 0.28), 0.11), ((0.18, 0.35, 0.28), 0.11),
            ((-0.18, -0.35, 0.28), 0.11), ((0.18, -0.35, 0.28), 0.11),
        ]
    else:
        pts = [
            ((0, 0, 0.95), 0.20), ((0, -0.05, 1.32), 0.26), ((0, -0.14, 1.68), 0.16),
            ((-0.26, -0.08, 1.35), 0.10), ((0.26, -0.08, 1.35), 0.10),
            ((-0.14, 0.02, 0.55), 0.11), ((0.14, 0.02, 0.55), 0.11),
        ]
    for co, r in pts:
        el = mball.elements.new()
        el.co, el.radius = Vector(co) * s, r * s

    bpy.context.view_layer.objects.active = mb_obj
    mb_obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    mesh_obj = bpy.context.active_object
    mesh_obj.name = f"{name}_Mesh"
    mesh_obj.data.materials.append(make_mat(f"M_{name}", cfg["color"], 0.62))

    arm_data = bpy.data.armatures.new("CreatureRig")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm_data.edit_bones.new("Hips")
    root.head, root.tail = (0, 0, 0.6 * s), (0, 0, 1.0 * s)
    spine = arm_data.edit_bones.new("Spine")
    spine.head, spine.tail = (0, 0, 1.0 * s), (0, 0, 1.5 * s)
    spine.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")

    vg = mesh_obj.vertex_groups.new(name="Hips")
    vg.add(list(range(len(mesh_obj.data.vertices))), 1.0, "REPLACE")
    mesh_obj.parent = arm_obj
    mesh_obj.modifiers.new("Armature", "ARMATURE").object = arm_obj
    print(f"[METABALL CREATURE OK] {name}")
    return arm_obj


def resolve_bone(arm_obj: bpy.types.Object, candidates: tuple[str, ...]) -> str | None:
    names = {b.name.lower(): b.name for b in arm_obj.pose.bones}
    for c in candidates:
        if c.lower() in names:
            return names[c.lower()]
    return None


def _bvh_name_for(dst_name: str):
    """Nome do osso no BVH (idle1.bvh CC0) para um osso do rig MPFB."""
    low = dst_name.lower()
    special = {
        "pelvis": "root", "hips": "root",
        "spine_01": "spine05", "spine_02": "spine03", "spine_03": "spine01",
        "neck_01": "neck02", "head": "head",
        "ball_l": "toe1-1.L", "ball_r": "toe1-1.R",
        "thumb_01_l": "finger1-1.L", "thumb_02_l": "finger1-2.L", "thumb_03_l": "finger1-3.L",
        "thumb_01_r": "finger1-1.R", "thumb_02_r": "finger1-2.R", "thumb_03_r": "finger1-3.R",
    }
    if low in special:
        return special[low]
    if low.endswith("_l"):
        side, stem = ".L", low[:-2]
    elif low.endswith("_r"):
        side, stem = ".R", low[:-2]
    else:
        return None
    table = {"clavicle": "clavicle", "upperarm": "upperarm01", "lowerarm": "lowerarm01",
             "hand": "wrist", "thigh": "upperleg01", "calf": "lowerleg01", "foot": "foot"}
    if stem in table:
        return table[stem] + side
    fingers = {"index": 2, "middle": 3, "ring": 4, "pinky": 5}
    for fname, num in fingers.items():
        if stem.startswith(fname + "_"):
            seg = stem.split("_")[-1]
            return f"finger{num}-{seg}{side}"
    return None


def _idle_bvh_frames(arm_obj, hips_name):
    """Retarget do idle1.bvh (CC0, assets/animations/mh_system_poses) p/ o rig MPFB.

    Mundo do destino = mundo_BVH(f) * (rest_BVH^-1 * rest_destino); local via pai ja
    computado na cadeia. Retorna [(rot_map_graus, hz), ...] ou None (fallback procedural).
    """
    bvh_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "assets", "animations", "mh_system_poses", "idle1.bvh")
    if not os.path.exists(bvh_path):
        print(f"[IDLE BVH] ausente ({bvh_path}); fallback procedural")
        return None
    bpy.context.scene.render.fps = 24
    bpy.ops.import_anim.bvh(filepath=bvh_path, axis_forward='Y', axis_up='Z', rotate_mode='XYZ')
    src = bpy.context.object
    if src is None or src.type != 'ARMATURE':
        print("[IDLE BVH] importacao falhou; fallback procedural")
        return None
    try:
        # Rotacoes em ESPACO DE CENA (inclui a rotacao do objeto): o armature do BVH
        # pode nascer com transform proprio do import, e misturar referenciais torce o rig.
        def obj_rot(obj):
            return obj.matrix_world.to_3x3().normalized().to_quaternion()

        src_obj_rot = obj_rot(src)
        dst_obj_rot = obj_rot(arm_obj)
        src_by_name = {pb.name: pb for pb in src.pose.bones}
        dst_rest = {pb.name: dst_obj_rot @ pb.bone.matrix_local.to_3x3().normalized().to_quaternion() for pb in arm_obj.pose.bones}
        src_rest = {pb.name: src_obj_rot @ pb.bone.matrix_local.to_3x3().normalized().to_quaternion() for pb in src.pose.bones}
        mapping = {}
        for pb in arm_obj.pose.bones:
            sname = _bvh_name_for(pb.name)
            if sname and sname in src_by_name:
                mapping[pb.name] = sname
        print(f"[IDLE BVH] mapeados {len(mapping)}/{len(arm_obj.pose.bones)} ossos")
        if len(mapping) < 15:
            print("[IDLE BVH] mapeamento insuficiente; fallback procedural")
            return None

        def depth(pb):
            d, p = 0, pb.parent
            while p is not None:
                d += 1
                p = p.parent
            return d

        ordered = sorted(arm_obj.pose.bones, key=depth)
        comp = {d: src_rest[s].inverted() @ dst_rest[d] for d, s in mapping.items()}
        rest_local = {}
        for pb in arm_obj.pose.bones:
            if pb.parent is not None:
                rest_local[pb.name] = dst_rest[pb.parent.name].inverted() @ dst_rest[pb.name]
            else:
                rest_local[pb.name] = dst_rest[pb.name]
        pelvis_pb = arm_obj.pose.bones.get(hips_name) if hips_name else None
        src_root = src_by_name.get("root")
        scale = 1.0
        if pelvis_pb is not None and src_root is not None:
            rz_dst = (arm_obj.matrix_world @ pelvis_pb.bone.matrix_local.translation).z
            rz_src = (src.matrix_world @ src_root.bone.matrix_local.translation).z
            if abs(rz_src) > 1e-6:
                scale = rz_dst / rz_src
        action = src.animation_data.action if src.animation_data else None
        n_frames = int(action.frame_range[1]) if action else 60
        frames_q = []
        hz_list = []
        base_z = None
        for f in range(1, n_frames + 1):
            bpy.context.scene.frame_set(f)
            bpy.context.view_layer.update()
            worlds = {}
            locals_q = {}
            for pb in ordered:
                parent = pb.parent
                if parent is not None and parent.name in worlds:
                    parent_w = worlds[parent.name]
                elif parent is not None:
                    parent_w = dst_rest[parent.name]
                else:
                    parent_w = Quaternion()
                if pb.name in mapping:
                    sw = src_obj_rot @ src_by_name[mapping[pb.name]].matrix.to_3x3().normalized().to_quaternion()
                    w = sw @ comp[pb.name]
                    worlds[pb.name] = w
                    # Pose do Blender e' RELATIVA ao rest: descontar o local de repouso.
                    locals_q[pb.name] = rest_local[pb.name].inverted() @ (parent_w.inverted() @ w)
                else:
                    worlds[pb.name] = dst_rest[pb.name] if parent is None else parent_w @ rest_local[pb.name]
            frames_q.append(locals_q)
            if src_root is not None:
                z = (src.matrix_world @ src_root.matrix.translation).z
                if base_z is None:
                    base_z = z
                hz_list.append(max(-0.03, min(0.03, (z - base_z) * scale)))
            else:
                hz_list.append(0.0)
        if frames_q:
            first = frames_q[0]
            n = len(frames_q)
            start = max(0, n - 8)
            for i in range(start, n):
                w = (i - start + 1) / 9.0
                for bn, q in list(frames_q[i].items()):
                    if bn in first:
                        frames_q[i][bn] = q.slerp(first[bn], w)
        out = []
        for i, lq in enumerate(frames_q):
            m = {}
            for bn, q in lq.items():
                e = q.to_euler('XYZ')
                m[bn] = (math.degrees(e.x), math.degrees(e.y), math.degrees(e.z))
            out.append((m, hz_list[i] if i < len(hz_list) else 0.0))
        if out and "spine_01" in out[0][0]:
            e = out[0][0]["spine_01"]
            if max(abs(e[0]), abs(e[1]), abs(e[2])) > 60.0:
                print(f"[IDLE BVH] guarda anti-torcao: spine_01 frame1={e} — fallback procedural")
                return None
        print(f"[IDLE BVH] {len(out)} frames retargetizados")
        return out
    finally:
        bpy.data.objects.remove(src, do_unlink=True)
        bpy.context.view_layer.objects.active = arm_obj  # nao deixar contexto sem ativo


def bake_animations(arm_obj: bpy.types.Object) -> None:
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    b_hips = resolve_bone(arm_obj, ("Hips", "pelvis", "root"))
    b_spine = resolve_bone(arm_obj, ("Spine", "spine_01", "spine_02"))
    b_arm_l = resolve_bone(arm_obj, ("UpperArm_L", "upperarm_l"))
    b_arm_r = resolve_bone(arm_obj, ("UpperArm_R", "upperarm_r"))
    b_larm_r = resolve_bone(arm_obj, ("LowerArm_R", "lowerarm_r"))
    b_thigh_l = resolve_bone(arm_obj, ("Thigh_L", "thigh_l"))
    b_thigh_r = resolve_bone(arm_obj, ("Thigh_R", "thigh_r"))
    b_shin_l = resolve_bone(arm_obj, ("Shin_L", "calf_l"))
    b_shin_r = resolve_bone(arm_obj, ("Shin_R", "calf_r"))
    idle_bvh = _idle_bvh_frames(arm_obj, b_hips)  # UPD-073: idle real (BVH CC0) ou None

    def make_action(act_name: str, fn, length: int) -> None:
        act = bpy.data.actions.new(act_name)
        arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        for f in range(1, length + 2):
            t = (f - 1) / float(length)
            rot_map, hz = fn(t)
            for pb in arm_obj.pose.bones:
                pb.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
                if pb.name == b_hips:
                    pb.location = (0.0, 0.0, hz)
                    pb.keyframe_insert(data_path="location", frame=f)
                if pb.name in rot_map:
                    rx, ry, rz = rot_map[pb.name]
                    pb.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ")
                pb.keyframe_insert(data_path="rotation_euler", frame=f)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = act_name
        track.strips.new(act_name, 1, act)
        arm_obj.animation_data.action = None

    def put(m: dict, bn: str | None, rot: tuple[float, float, float]) -> None:
        if bn:
            m[bn] = rot

    def idle_fn(t: float):
        if idle_bvh:
            idx = min(int(round(t * (len(idle_bvh) - 1))), len(idle_bvh) - 1)
            return idle_bvh[idx]
        m = {}
        put(m, b_spine, (math.sin(t * 2 * math.pi) * 2.5, 0, 0))
        return m, 0.0

    def walk_fn(t: float):
        m, s, c = {}, math.sin(t * 2 * math.pi), math.cos(t * 2 * math.pi)
        put(m, b_thigh_l, (s * 30.0, 0, 0)); put(m, b_thigh_r, (-s * 30.0, 0, 0))
        put(m, b_shin_l, (max(0.0, -c) * 26.0, 0, 0)); put(m, b_shin_r, (max(0.0, c) * 26.0, 0, 0))
        # UPD-073: base Z baixa os bracos do bind (~40 graus) p/ hang natural durante o swing
        put(m, b_arm_l, (-s * 20.0, 0, -28.0)); put(m, b_arm_r, (s * 20.0, 0, 28.0))
        return m, abs(s) * 0.03

    def run_fn(t: float):
        m, s, c = {}, math.sin(t * 2 * math.pi), math.cos(t * 2 * math.pi)
        put(m, b_spine, (15.0, 0, 0))
        put(m, b_thigh_l, (s * 48.0, 0, 0)); put(m, b_thigh_r, (-s * 48.0, 0, 0))
        put(m, b_shin_l, (max(0.0, -c) * 45.0, 0, 0)); put(m, b_shin_r, (max(0.0, c) * 45.0, 0, 0))
        put(m, b_arm_l, (-s * 38.0, 0, -28.0)); put(m, b_arm_r, (s * 38.0, 0, 28.0))
        return m, abs(s) * 0.06

    def crouch_fn(t: float):
        m = {}
        put(m, b_spine, (22.0, 0, 0))
        put(m, b_thigh_l, (-52.0, 0, 0)); put(m, b_shin_l, (62.0, 0, 0))
        put(m, b_thigh_r, (-52.0, 0, 0)); put(m, b_shin_r, (62.0, 0, 0))
        return m, -0.26

    def aim_fn(t: float):
        m = {}
        put(m, b_arm_r, (-78.0, 0, 0)); put(m, b_larm_r, (-16.0, 0, 0))
        return m, 0.0

    def limp_fn(t: float):
        m, s = {}, math.sin(t * 2 * math.pi)
        put(m, b_spine, (9.0, 0, s * 7.5))
        put(m, b_thigh_l, (s * 14.0, 0, 0)); put(m, b_thigh_r, (-s * 26.0, 0, 0))
        return m, -0.05 + s * 0.04

    def attack_fn(t: float):
        m, s = {}, math.sin(t * math.pi)
        put(m, b_spine, (-15.0 + s * 35.0, 0, 0))
        put(m, b_arm_l, (-s * 95.0, 0, 0)); put(m, b_arm_r, (-s * 95.0, 0, 0))
        return m, s * 0.05

    for act_name, fn, frames in (
        ("Idle", idle_fn, len(idle_bvh) if idle_bvh else 24), ("Walk", walk_fn, 24), ("Run", run_fn, 16),
        ("Crouch", crouch_fn, 12), ("Aim_Flashlight", aim_fn, 12),
        ("Inspect", aim_fn, 12), ("Injured_Limp", limp_fn, 24), ("Attack", attack_fn, 12),
    ):
        make_action(act_name, fn, frames)
    bpy.ops.object.mode_set(mode="OBJECT")


def export_fbx(out_path: str) -> None:
    """Personagens/criaturas exportam em FBX: o GLB deste rig sai com binding deformado
    no reimport (provado no Spike 01.0 — ver PATCH-UPDATE [SPIKE-01.0]/FBX); o FBX nao.
    Cenarios/kits estaticos continuam GLB pelos seus proprios exportadores."""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.abspath(out_path), use_selection=False, apply_unit_scale=True,
        bake_space_transform=False, object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=True, add_leaf_bones=False, armature_nodetype="NULL",
        mesh_smooth_type="FACE", use_tspace=True, primary_bone_axis="Y", secondary_bone_axis="X",
        bake_anim=True, bake_anim_use_nla_strips=True, bake_anim_use_all_bones=True,
        bake_anim_step=1, path_mode="COPY", axis_forward="-Z", axis_up="Y", embed_textures=True,
    )
    print(f"[CHAR FBX OK] {out_path}")


export_glb = export_fbx  # compat: scripts antigos do Sprint-01 chamavam export_glb


def main() -> None:
    args = parse_args()
    all_keys = list(HUMAN_PRESETS.keys()) + list(CREATURE_PRESETS.keys())
    targets = all_keys if args.preset == "all" else [args.preset]
    for key in targets:
        clear_scene()
        if key in HUMAN_PRESETS:
            arm_obj = try_build_mpfb2_human(key, HUMAN_PRESETS[key])
            if arm_obj is None:
                arm_obj = build_organic_sculpt_human(key, HUMAN_PRESETS[key])
        elif key in CREATURE_PRESETS:
            arm_obj = build_creature_metaball(key, CREATURE_PRESETS[key])
        else:
            raise ValueError(f"Preset desconhecido: {key}")
        if key in HUMAN_PRESETS and len(arm_obj.pose.bones) < 20:
            raise RuntimeError(f"Rig degenerado ({len(arm_obj.pose.bones)} ossos) p/ humano {key}: exportacao abortada (MPFB nao carregou? ver log)")
        bake_animations(arm_obj)
        export_fbx(os.path.join(args.out, f"{key}.fbx"))


if __name__ == "__main__":
    main()
