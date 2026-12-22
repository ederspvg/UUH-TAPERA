#!/usr/bin/env python3
"""
tools/gen_architecture.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_architecture.py -- --kit all --out assets/models/kits --tex assets/textures
"""
import argparse
import math
import os
import sys
import bpy
import bmesh


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=str, default="all", choices=["all", "cidade_osasco", "casarao_morro", "ferrovia", "galeria_catacumba", "usina_atlantica", "rodoviaria_tapera"])
    parser.add_argument("--out", type=str, default="assets/models/kits")
    parser.add_argument("--tex", type=str, default="assets/textures")
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat_factory(
    name: str,
    color: tuple[float, float, float, float],
    roughness: float,
    metallic: float,
    tex_dir: str = "",
    tex_prefix: str = "",
    emission: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
):
    def _create() -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        if not mat.use_nodes:
            mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength

        if tex_prefix and tex_dir:
            for suffix, slot, non_col in (
                ("_albedo.png", "Base Color", False),
                ("_roughness.png", "Roughness", True),
                ("_normal.png", "Normal", True),
            ):
                p = os.path.abspath(os.path.join(tex_dir, tex_prefix + suffix))
                if not os.path.exists(p):
                    continue
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(p)
                if non_col:
                    tex.image.colorspace_settings.name = "Non-Color"
                if slot == "Normal":
                    nn = nt.nodes.new("ShaderNodeNormalMap")
                    nn.inputs["Strength"].default_value = 0.9
                    nt.links.new(tex.outputs["Color"], nn.inputs["Color"])
                    nt.links.new(nn.outputs["Normal"], bsdf.inputs["Normal"])
                else:
                    nt.links.new(tex.outputs["Color"], bsdf.inputs[slot])
        return mat
    return _create


def add_box(bm: bmesh.types.BMesh, center: tuple[float, float, float], size: tuple[float, float, float], mat_idx: int = 0) -> None:
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x = v.co.x * size[0] + center[0]
        v.co.y = v.co.y * size[1] + center[1]
        v.co.z = v.co.z * size[2] + center[2]
    for f in set(f for v in verts for f in v.link_faces):
        f.material_index = mat_idx


def add_gable_roof(bm: bmesh.types.BMesh, width: float, depth: float, z_base: float, height: float, mat_idx: int = 1, end_mat_idx: int | None = None) -> None:
    # UPD-091 (correcao do Mestre): os triangulos frontais/traseiros sao VERTICAIS
    # (empena de alvenaria/madeira) — so as duas aguas levam a textura de cobertura.
    # end_mat_idx omitido = comportamento antigo (todos de cobertura).
    hw, hd = width * 0.5, depth * 0.5
    v1, v2 = bm.verts.new((-hw, -hd, z_base)), bm.verts.new((hw, -hd, z_base))
    v3, v4 = bm.verts.new((hw, hd, z_base)), bm.verts.new((-hw, hd, z_base))
    r1, r2 = bm.verts.new((0.0, -hd, z_base + height)), bm.verts.new((0.0, hd, z_base + height))
    end_idx = mat_idx if end_mat_idx is None else end_mat_idx
    for verts, mi in (((v1, v2, r1), end_idx), ((v3, v4, r2), end_idx),
                      ((v1, r1, r2, v4), mat_idx), ((v2, v3, r2, r1), mat_idx),
                      ((v1, v4, v3, v2), mat_idx)):
        f = bm.faces.new(verts)
        f.material_index = mi


def apply_box_uv(mesh: bpy.types.Mesh, scale: float = 0.4) -> None:
    """UV projetado por eixo dominante da face, com escala em metros (sem esticar)."""
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        n = poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            if axis == 0:
                u, v = co.y, co.z
            elif axis == 1:
                u, v = co.x, co.z
            else:
                u, v = co.x, co.y
            uv_layer.data[li].uv = (u * scale, v * scale)


def add_wall_openings(bm, y, width, height, thickness, openings, mat_idx, damage=None):
    """Parede (eixo X, frente -Y) com aberturas retangulares (centro_x, base_z, largura, altura).

    Grade pelas bordas das aberturas: celulas dentro de abertura (ou do retangulo de
    dano) sao omitidas — sem sobreposicao de vergas/peitoris.
    """
    xs = {-width / 2.0, width / 2.0}
    zs = {0.0, float(height)}
    rects = list(openings) + ([damage] if damage else [])
    for ox, oz, ow, oh in rects:
        xs.add(ox - ow / 2.0)
        xs.add(ox + ow / 2.0)
        zs.add(float(oz))
        zs.add(float(oz + oh))
    xs = sorted(xs)
    zs = sorted(zs)

    def inside(cx, cz, rects_):
        return any(abs(cx - ox) < ow / 2.0 and oz - 0.001 <= cz < oz + oh for ox, oz, ow, oh in rects_)

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx = (xs[i] + xs[i + 1]) / 2.0
            cz = (zs[j] + zs[j + 1]) / 2.0
            if inside(cx, cz, rects):
                continue
            add_box(bm, (cx, y, cz), (xs[i + 1] - xs[i], thickness, zs[j + 1] - zs[j]), mat_idx)


def add_cone(bm, loc, radius1, radius2, depth, mat_idx, segments=10):
    ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius1, radius2=radius2, depth=depth)
    for v in ret["verts"]:
        v.co.x += loc[0]
        v.co.y += loc[1]
        v.co.z += loc[2]
    for f in set(f for v in ret["verts"] for f in v.link_faces):
        f.material_index = mat_idx


def build_and_export(name: str, mat_factories: list, builder_fn, filepath: str, uv_mode: str = "smart") -> None:
    reset_scene()
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for mf in mat_factories:
        obj.data.materials.append(mf())
    bm = bmesh.new()
    builder_fn(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    if uv_mode == "box":
        apply_box_uv(mesh)
        obj.select_set(True)  # exportador usa use_selection=True
    else:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")

    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(filepath), export_format="GLB", use_selection=True, export_apply=True)
    print(f"[ARCH GLB OK] {filepath}")


def build_cidade_osasco(out_dir: str, tex_dir: str) -> None:
    m_wall = make_mat_factory("M_Osasco", (0.18, 0.19, 0.24, 1.0), 0.72, 0.0, tex_dir, "osasco_neon_wall")
    # UPD-090: tijolo do Mestre ([UPD-089] brick_red_wall) no corpo das casas
    m_brick = make_mat_factory("M_Brick", (0.38, 0.18, 0.16, 1.0), 0.85, 0.0, tex_dir, "brick_red_wall")
    m_roof_terra = make_mat_factory("M_RoofTerra", (0.42, 0.24, 0.18, 1.0), 0.85, 0.0, tex_dir, "roof_terracotta")
    m_wood_old = make_mat_factory("M_WoodOld", (0.30, 0.24, 0.20, 1.0), 0.85, 0.0, tex_dir, "wood_old_planks")
    m_iron = make_mat_factory("M_Iron", (0.14, 0.14, 0.16, 1.0), 0.50, 0.8, tex_dir, "rusted_iron")
    # UPD-084: emissivos 3.0/2.8 clipavam p/ branco no Compatibility — 1.4/1.15 preserva a cor do neon
    m_cyan = make_mat_factory("M_NeonCyan", (0.05, 0.95, 0.92, 1.0), 0.15, 0.0, emission=(0.05, 0.95, 0.92, 1.0), emission_strength=1.4)
    m_mag = make_mat_factory("M_NeonMag", (0.96, 0.12, 0.58, 1.0), 0.15, 0.0, emission=(0.96, 0.12, 0.58, 1.0), emission_strength=1.15)
    m_amber = make_mat_factory("M_Amber", (1.0, 0.70, 0.25, 1.0), 0.20, 0.0, emission=(1.0, 0.70, 0.25, 1.0), emission_strength=2.0)
    # UPD-082 (critica do Mestre): vidro de verdade nas janelas — escuro reflexivo,
    # quente aceso suave e ciano de vitrine (nada de painel emissivo estourado branco).
    m_glass_dark = make_mat_factory("M_GlassDark", (0.04, 0.07, 0.11, 1.0), 0.12, 0.85, emission=(0.02, 0.05, 0.08, 1.0), emission_strength=0.35)
    m_glass_lit = make_mat_factory("M_GlassLit", (0.26, 0.16, 0.06, 1.0), 0.35, 0.10, emission=(1.0, 0.62, 0.25, 1.0), emission_strength=0.45)
    m_glass_cyan = make_mat_factory("M_GlassCyan", (0.04, 0.16, 0.18, 1.0), 0.15, 0.60, emission=(0.05, 0.70, 0.75, 1.0), emission_strength=0.50)

    def hotel(bm: bmesh.types.BMesh) -> None:
        # UPD-084: piso contemporaneo no nivel da calcada (soleira 0,1 m; era plataforma de 0,5 m)
        add_box(bm, (0, 0, 0.05), (11.2, 8.8, 0.1), 2)
        add_box(bm, (0, 0.2, 3.0), (10.6, 7.8, 5.8), 0)
        add_box(bm, (0, 0.2, 6.05), (11.0, 8.2, 0.35), 2)
        add_box(bm, (0, -3.9, 2.45), (4.2, 1.2, 0.22), 2)
        add_box(bm, (0, -4.52, 2.45), (4.0, 0.08, 0.16), 3)
        add_box(bm, (0, -3.72, 1.2), (1.5, 0.15, 2.4), 2)
        # UPD-082: letreiro vertical no eixo central (antes em x=-3.1, SOBRE a janela wx=-3.2)
        add_box(bm, (0.0, -3.75, 4.0), (0.55, 0.18, 2.2), 4)
        for zi, z_l in enumerate((1.5, 4.0)):
            for wi, wx in enumerate((-3.2, -1.6, 1.6, 3.2)):
                add_box(bm, (wx, -3.72, z_l), (1.05, 0.14, 1.15), 2)
                # Vidro: mistura deterministica aceso-escuro (nada de emissivo unico)
                panel_mat = 6 if (wi * 7 + zi * 3) % 3 == 0 else 5
                add_box(bm, (wx, -3.76, z_l), (0.85, 0.06, 0.95), panel_mat)
                # UPD-086: esquadrias (montante + travessa) p/ leitura de vidro no print
                add_box(bm, (wx, -3.80, z_l), (0.07, 0.08, 0.95), 2)
                add_box(bm, (wx, -3.80, z_l), (0.85, 0.08, 0.07), 2)
    build_and_export("osasco_hotel_neon", [m_wall, m_brick, m_iron, m_cyan, m_mag, m_glass_dark, m_glass_lit], hotel, os.path.join(out_dir, "cidade_osasco", "osasco_hotel_neon.glb"))

    def shop(bm: bmesh.types.BMesh) -> None:
        # UPD-084: piso no nivel da calcada (soleira 0,1 m; era plataforma de 0,4 m)
        add_box(bm, (0, 0, 0.05), (8.2, 6.8, 0.1), 2)
        add_box(bm, (0, 0.2, 1.9), (7.8, 6.0, 3.6), 0)
        add_box(bm, (0, 0.2, 3.84), (8.2, 6.4, 0.28), 2)
        add_box(bm, (0, -2.85, 1.15), (4.4, 0.12, 1.9), 5)  # UPD-082: vitrine em vidro ciano (era neon puro estourado)
        add_box(bm, (0, -2.92, 3.05), (3.8, 0.16, 0.45), 4)
    build_and_export("osasco_shop_neon", [m_wall, m_brick, m_iron, m_cyan, m_mag, m_glass_cyan], shop, os.path.join(out_dir, "cidade_osasco", "osasco_shop_neon.glb"))

    def house(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.25), (7.4, 7.6, 0.5), 2)
        add_box(bm, (0, 0.4, 2.1), (6.6, 5.4, 3.2), 1)
        # UPD-090: telhado de barro do Mestre (era ferro) + alpendre/deck de madeira velha
        # UPD-091: empenas triangulares em tijolo (mat 1), so as aguas com telha (mat 7)
        add_gable_roof(bm, 7.6, 6.4, 3.7, 1.7, 7, end_mat_idx=1)
        add_box(bm, (0, -2.85, 0.45), (6.8, 1.6, 0.18), 8)
        # UPD-084: escada de acesso ao piso elevado (casa antiga estilo Paranapiacaba) — sem pulo da calcada
        # UPD-091 (correcao do Mestre): escada frontal lancava 5,0 m e invadia calcada/asfalto
        # (alcance > recuo do lote) — escada LATERAL colada na frente, descendo ao longo
        # da fachada; saida a <=0,35 m da borda da plataforma (recuo do lote assume o resto).
        for sx, stop in ((1.26, 0.42), (0.84, 0.30), (0.42, 0.18), (0.0, 0.06)):
            add_box(bm, (sx, -3.97, stop * 0.5), (0.42, 0.35, stop), 8)
        add_box(bm, (0, -2.32, 1.6), (1.1, 0.12, 2.2), 8)
        for wx in (-2.0, 2.0):
            # UPD-082: janela esquerda vidro escuro, direita acesa quente (era emissivo branco)
            add_box(bm, (wx, -2.34, 2.0), (0.95, 0.10, 0.95), 5 if wx < 0 else 6)
            # UPD-086: esquadrias cruzadas sobre o vidro
            add_box(bm, (wx, -2.42, 2.0), (0.07, 0.06, 0.95), 2)
            add_box(bm, (wx, -2.42, 2.0), (0.95, 0.06, 0.07), 2)
    # UPD-090 (sonda): uv box (escala de mundo) — no smart, tijolo/telha saiam gigantes
    build_and_export("house_paranapiacaba", [m_wall, m_brick, m_iron, m_cyan, m_mag, m_glass_dark, m_glass_lit, m_roof_terra, m_wood_old], house, os.path.join(out_dir, "cidade_osasco", "house_paranapiacaba.glb"), uv_mode="box")

    def lamp(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.2), (0.4, 0.4, 0.4), 0)
        add_box(bm, (0, 0, 2.4), (0.14, 0.14, 4.4), 0)
        add_box(bm, (0, 0.5, 4.5), (0.10, 1.0, 0.10), 0)
        add_box(bm, (0, 0.9, 4.35), (0.30, 0.45, 0.16), 1)
    build_and_export("streetlamp_neon", [m_iron, m_cyan], lamp, os.path.join(out_dir, "cidade_osasco", "streetlamp_neon.glb"))

    def fence(bm: bmesh.types.BMesh) -> None:
        for x in (-1.8, -0.6, 0.6, 1.8):
            add_box(bm, (x, 0, 0.8), (0.12, 0.12, 1.6), 0)
        add_box(bm, (0, 0, 0.5), (4.0, 0.08, 0.12), 0)
        add_box(bm, (0, 0, 1.25), (4.0, 0.08, 0.12), 0)
    build_and_export("fence_4m", [m_iron], fence, os.path.join(out_dir, "cidade_osasco", "fence_4m.glb"))


def build_casarao_morro(out_dir: str, tex_dir: str) -> None:
    m_plaster = make_mat_factory("M_Plaster", (0.34, 0.28, 0.26, 1.0), 0.88, 0.0, tex_dir, "gothic_plaster")
    # UPD-090: madeira velha do Mestre no casarão (era wood_rotten procedural)
    m_wood = make_mat_factory("M_Wood", (0.24, 0.16, 0.11, 1.0), 0.85, 0.0, tex_dir, "wood_old_planks")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.14, 0.12, 1.0), 0.55, 0.75, tex_dir, "rusted_iron")
    m_roof_zinc = make_mat_factory("M_RoofZinc", (0.30, 0.28, 0.27, 1.0), 0.60, 0.6, tex_dir, "roof_zinc_rust")
    m_bone = make_mat_factory("M_Bone", (0.72, 0.68, 0.58, 1.0), 0.75, 0.0)
    m_spark = make_mat_factory("M_Spark", (1.0, 0.45, 0.10, 1.0), 0.2, 0.0, emission=(1.0, 0.45, 0.10, 1.0), emission_strength=3.0)

    def mansion(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.15), (12.4, 12.4, 0.3), 1)
        add_box(bm, (-6.0, 0, 2.2), (0.35, 12.0, 4.4), 0)
        add_box(bm, (6.0, 0, 2.2), (0.35, 12.0, 4.4), 0)
        add_box(bm, (0, 6.0, 2.2), (12.4, 0.35, 4.4), 0)
        add_box(bm, (-3.6, -6.0, 2.2), (5.0, 0.35, 4.4), 0)
        add_box(bm, (3.6, -6.0, 2.2), (5.0, 0.35, 4.4), 0)
        add_box(bm, (0.0, -6.0, 3.65), (2.4, 0.35, 1.5), 0)
        add_box(bm, (-1.8, 1.5, 2.2), (0.25, 8.5, 4.4), 1)
        add_box(bm, (2.2, 2.2, 2.2), (7.6, 0.25, 4.4), 1)
        # UPD-090: cobertura de zinco enferrujado do Mestre (era ferro generico)
        # UPD-091: empenas em reboco (mat 0), so as aguas em zinco (mat 3)
        add_gable_roof(bm, 13.0, 13.0, 4.4, 3.2, 3, end_mat_idx=0)
        for cx in (-4.8, -1.8, 1.8, 4.8):
            add_box(bm, (cx, -7.4, 2.0), (0.24, 0.24, 4.0), 1)
        add_box(bm, (0, -6.8, 4.15), (12.4, 2.0, 0.25), 2)
    build_and_export("mansion_morro_velho", [m_plaster, m_wood, m_iron, m_roof_zinc], mansion, os.path.join(out_dir, "casarao_morro", "mansion_morro_velho.glb"), uv_mode="box")

    def painting(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0), (1.3, 0.08, 1.6), 1)
        add_box(bm, (0, -0.05, 0), (1.05, 0.03, 1.35), 0)
    build_and_export("mansion_hidden_painting", [m_plaster, m_wood], painting, os.path.join(out_dir, "casarao_morro", "mansion_hidden_painting.glb"))

    def knife(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.08), (0.04, 0.14, 0.04), 1)
        add_box(bm, (0, 0.16, 0.08), (0.02, 0.22, 0.05), 2)
    build_and_export("mansion_crime_knife", [m_plaster, m_wood, m_iron], knife, os.path.join(out_dir, "casarao_morro", "mansion_crime_knife.glb"))

    def skeleton(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.12), (0.35, 0.55, 0.18), 0)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.14)
        add_box(bm, (-0.12, -0.55, 0.06), (0.08, 0.65, 0.08), 0)
        add_box(bm, (0.12, -0.55, 0.06), (0.08, 0.65, 0.08), 0)
    build_and_export("mansion_skeleton_prop", [m_bone], skeleton, os.path.join(out_dir, "casarao_morro", "mansion_skeleton_prop.glb"))

    def fuse_fire(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 1.3), (0.65, 0.18, 0.85), 0)
        add_box(bm, (0, -0.10, 1.15), (0.35, 0.06, 0.35), 1)
    build_and_export("mansion_fuse_spark", [m_iron, m_spark], fuse_fire, os.path.join(out_dir, "casarao_morro", "mansion_fuse_spark.glb"))


def build_ferrovia(out_dir: str, tex_dir: str) -> None:
    m_brick = make_mat_factory("M_Brick", (0.4, 0.2, 0.16, 1.0), 0.85, 0.0, tex_dir, "brick_railway")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.15, 0.13, 1.0), 0.52, 0.8, tex_dir, "rusted_iron")
    m_wood = make_mat_factory("M_Wood", (0.25, 0.18, 0.12, 1.0), 0.85, 0.0, tex_dir, "wood_rotten")
    # UPD-090: telhado de fibrocimento do Mestre no galpão (era ferro)
    m_roof_fibro = make_mat_factory("M_RoofFibro", (0.45, 0.45, 0.44, 1.0), 0.85, 0.0, tex_dir, "roof_fibrocement")
    m_headlight = make_mat_factory("M_Headlight", (1.0, 0.82, 0.45, 1.0), 0.15, 0.0, emission=(1.0, 0.82, 0.45, 1.0), emission_strength=1.5)

    def station(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.4), (8.0, 5.2, 0.8), 0)
        for px in (-3.5, 0.0, 3.5):
            add_box(bm, (px, -2.1, 2.4), (0.22, 0.22, 3.2), 1)
            add_box(bm, (px, 2.1, 2.4), (0.22, 0.22, 3.2), 1)
            add_box(bm, (px, 0.0, 3.9), (0.16, 4.4, 0.18), 1)
        # UPD-091: empenas da cobertura da estacao em tijolo (mat 0)
        add_gable_roof(bm, 8.4, 5.8, 4.0, 1.4, 2, end_mat_idx=0)
    build_and_export("station_canopy_8m", [m_brick, m_iron, m_wood], station, os.path.join(out_dir, "ferrovia", "station_canopy_8m.glb"))

    def overpass(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-4.6, 0, 2.3), (0.4, 2.2, 4.6), 0)
        add_box(bm, (4.6, 0, 2.3), (0.4, 2.2, 4.6), 0)
        add_box(bm, (0, 0, 4.5), (9.6, 2.2, 0.25), 0)
        add_box(bm, (0, -1.05, 5.15), (9.6, 0.08, 1.1), 0)
        add_box(bm, (0, 1.05, 5.15), (9.6, 0.08, 1.1), 0)
    build_and_export("overpass_bridge", [m_iron], overpass, os.path.join(out_dir, "ferrovia", "overpass_bridge.glb"))

    def rail(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-0.72, 0, 0.1), (0.10, 4.0, 0.16), 0)
        add_box(bm, (0.72, 0, 0.1), (0.10, 4.0, 0.16), 0)
        for y in (-1.5, -0.75, 0.0, 0.75, 1.5):
            add_box(bm, (0, y, 0.04), (2.2, 0.24, 0.08), 1)
    build_and_export("rail_track_4m", [m_iron, m_wood], rail, os.path.join(out_dir, "ferrovia", "rail_track_4m.glb"))

    def wagon(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.55), (2.9, 8.0, 0.22), 0)
        add_box(bm, (0, 0, 1.95), (2.75, 7.6, 2.6), 1)
        add_gable_roof(bm, 2.95, 7.8, 3.25, 0.45, 0)
        add_box(bm, (-1.42, 0, 1.9), (0.10, 2.1, 2.3), 0)
        add_box(bm, (1.42, 0, 1.9), (0.10, 2.1, 2.3), 0)
        for wy in (-3.0, -1.8, 1.8, 3.0):
            add_box(bm, (-0.85, wy, 0.25), (0.18, 0.7, 0.5), 0)
            add_box(bm, (0.85, wy, 0.25), (0.18, 0.7, 0.5), 0)
    build_and_export("cargo_wagon_sealed", [m_iron, m_wood], wagon, os.path.join(out_dir, "ferrovia", "cargo_wagon_sealed.glb"))

    def locomotive(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.65), (2.8, 9.2, 0.35), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.05, radius2=1.05, depth=5.2)
        for v in ret["verts"]:
            v.co.y, v.co.z = v.co.z + 1.2, v.co.y + 2.0
        add_box(bm, (0, -2.8, 2.3), (2.7, 2.8, 2.9), 0)
        add_box(bm, (0, -2.8, 3.85), (2.95, 3.1, 0.22), 1)
        add_box(bm, (0, 3.1, 3.25), (0.45, 0.45, 1.2), 0)
        add_box(bm, (0, 4.7, 0.45), (2.2, 0.65, 0.55), 0)
        add_box(bm, (0, 3.9, 2.65), (0.38, 0.16, 0.38), 2)
        for wy in (-3.2, -1.0, 1.2, 3.1):
            add_box(bm, (-0.95, wy, 0.35), (0.20, 0.85, 0.7), 0)
            add_box(bm, (0.95, wy, 0.35), (0.20, 0.85, 0.7), 0)
    build_and_export("locomotive_abandoned", [m_iron, m_wood, m_headlight], locomotive, os.path.join(out_dir, "ferrovia", "locomotive_abandoned.glb"))

    def boiler(bm: bmesh.types.BMesh) -> None:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=1.1, radius2=1.1, depth=3.2)
        for v in ret["verts"]:
            v.co.y, v.co.z = v.co.z, v.co.y + 1.4
        add_box(bm, (0, 0, 0.3), (2.4, 3.4, 0.6), 0)
        add_box(bm, (0, 1.1, 3.2), (0.45, 0.45, 2.4), 0)
    build_and_export("engine_boiler_prop", [m_iron], boiler, os.path.join(out_dir, "ferrovia", "engine_boiler_prop.glb"))

    def warehouse(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.1), (8.0, 8.0, 0.2), 0)
        add_box(bm, (-3.85, 0, 2.2), (0.3, 8.0, 4.4), 0)
        add_box(bm, (3.85, 0, 2.2), (0.3, 8.0, 4.4), 0)
        add_box(bm, (0, 3.85, 2.2), (8.0, 0.3, 4.4), 0)
        # UPD-091: empenas do galpao em tijolo (mat 0), aguas em fibrocimento (mat 2)
        add_gable_roof(bm, 8.4, 8.4, 4.4, 1.5, 2, end_mat_idx=0)
    # UPD-090: galpão fica em smart — em box o brick_railway saturava laranja no piso
    build_and_export("warehouse_8x8", [m_brick, m_iron, m_roof_fibro], warehouse, os.path.join(out_dir, "ferrovia", "warehouse_8x8.glb"))


def build_galeria_catacumba(out_dir: str, tex_dir: str) -> None:
    m_conc = make_mat_factory("M_Concrete", (0.30, 0.32, 0.31, 1.0), 0.88, 0.0, tex_dir, "concrete_mold")
    m_iron = make_mat_factory("M_Iron", (0.22, 0.15, 0.12, 1.0), 0.55, 0.78, tex_dir, "rusted_iron")
    m_gothic = make_mat_factory("M_Gothic", (0.28, 0.23, 0.22, 1.0), 0.90, 0.0, tex_dir, "gothic_plaster")

    def tunnel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.15), (4.0, 4.0, 0.3), 0)
        add_box(bm, (-1.85, 0, 1.75), (0.3, 4.0, 3.5), 0)
        add_box(bm, (1.85, 0, 1.75), (0.3, 4.0, 3.5), 0)
        add_box(bm, (0, 0, 3.55), (4.0, 4.0, 0.3), 0)
        for ry in (-1.4, 0.0, 1.4):
            add_box(bm, (-1.65, ry, 1.75), (0.14, 0.22, 3.2), 0)
            add_box(bm, (1.65, ry, 1.75), (0.14, 0.22, 3.2), 0)
            add_box(bm, (0, ry, 3.35), (3.4, 0.22, 0.18), 0)
        add_box(bm, (-1.58, 0, 2.65), (0.14, 4.0, 0.14), 1)
    build_and_export("tunnel_straight_4x4", [m_conc, m_iron], tunnel, os.path.join(out_dir, "galeria_catacumba", "tunnel_straight_4x4.glb"))

    def channel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.55), (4.0, 4.0, 0.2), 0)
        add_box(bm, (-1.45, 0, 0.15), (1.1, 4.0, 0.8), 0)
        add_box(bm, (1.45, 0, 0.15), (1.1, 4.0, 0.8), 0)
        add_box(bm, (-1.45, 0, 0.58), (1.05, 4.0, 0.06), 1)
        add_box(bm, (1.45, 0, 0.58), (1.05, 4.0, 0.06), 1)
    build_and_export("fluvial_channel_4x4", [m_conc, m_iron], channel, os.path.join(out_dir, "galeria_catacumba", "fluvial_channel_4x4.glb"))

    def valve(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.6), (0.24, 0.24, 1.2), 0)
        add_box(bm, (0, 0, 1.22), (0.65, 0.08, 0.08), 0)
        add_box(bm, (0, 0, 1.22), (0.08, 0.65, 0.08), 0)
    build_and_export("valve_pillar", [m_iron], valve, os.path.join(out_dir, "galeria_catacumba", "valve_pillar.glb"))

    def catacomb(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 1.88, 1.75), (4.0, 0.24, 3.5), 0)
        for x in (-1.3, 0.0, 1.3):
            add_box(bm, (x - 0.58, 1.55, 1.75), (0.16, 0.45, 3.4), 0)
            for z in (0.65, 1.60, 2.55):
                add_box(bm, (x, 1.55, z), (1.05, 0.45, 0.14), 0)
                add_box(bm, (x, 1.62, z + 0.28), (0.85, 0.08, 0.22), 1)
    build_and_export("catacomb_niche_wall_4x4", [m_gothic, m_iron], catacomb, os.path.join(out_dir, "galeria_catacumba", "catacomb_niche_wall_4x4.glb"))

    def sarcophagus(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.18), (1.7, 2.8, 0.36), 0)
        add_box(bm, (0, 0, 0.62), (1.2, 2.3, 0.56), 0)
        add_box(bm, (0.18, 0.08, 0.96), (1.28, 2.38, 0.18), 1)
    build_and_export("vampire_sarcophagus", [m_gothic, m_iron], sarcophagus, os.path.join(out_dir, "galeria_catacumba", "vampire_sarcophagus.glb"))


def build_usina_atlantica(out_dir: str, tex_dir: str) -> None:
    m_lab = make_mat_factory("M_Lab", (0.52, 0.60, 0.60, 1.0), 0.38, 0.0, tex_dir, "lab_tile")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.16, 0.14, 1.0), 0.48, 0.82, tex_dir, "rusted_iron")
    m_conc = make_mat_factory("M_Conc", (0.28, 0.30, 0.29, 1.0), 0.9, 0.0, tex_dir, "concrete_mold")
    m_cyan = make_mat_factory("M_SciFiGlow", (0.08, 0.92, 0.72, 1.0), 0.15, 0.0, emission=(0.08, 0.92, 0.72, 1.0), emission_strength=2.2)
    m_crt = make_mat_factory("M_CRTScreen", (0.15, 0.95, 0.32, 1.0), 0.15, 0.0, emission=(0.15, 0.95, 0.32, 1.0), emission_strength=2.4)

    def lab_corr(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.1), (4.0, 4.0, 0.2), 0)
        add_box(bm, (-1.9, 0, 1.75), (0.2, 4.0, 3.5), 0)
        add_box(bm, (1.9, 0, 1.75), (0.2, 4.0, 3.5), 0)
        add_box(bm, (0, 0, 3.5), (4.0, 4.0, 0.2), 0)
        add_box(bm, (0, 0, 3.25), (0.8, 4.0, 0.3), 1)
        add_box(bm, (0, 0, 3.08), (0.6, 1.4, 0.06), 2)
    build_and_export("lab_corridor_4x4", [m_lab, m_iron, m_cyan], lab_corr, os.path.join(out_dir, "usina_atlantica", "lab_corridor_4x4.glb"))

    def cage(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.05), (2.4, 2.4, 0.1), 0)
        add_box(bm, (0, 0, 2.35), (2.4, 2.4, 0.1), 0)
        for x in (-1.05, -0.52, 0.0, 0.52, 1.05):
            add_box(bm, (x, 1.05, 1.2), (0.06, 0.06, 2.2), 0)
        for y in (-0.52, 0.0, 0.52):
            add_box(bm, (-1.05, y, 1.2), (0.06, 0.06, 2.2), 0)
            add_box(bm, (1.05, y, 1.2), (0.06, 0.06, 2.2), 0)
    build_and_export("bio_cage_broken", [m_iron], cage, os.path.join(out_dir, "usina_atlantica", "bio_cage_broken.glb"))

    def tank(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.2), (1.3, 1.3, 0.4), 0)
        add_box(bm, (0, 0, 2.5), (1.3, 1.3, 0.35), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.52, radius2=0.52, depth=1.95)
        for v in ret["verts"]:
            v.co.z += 1.38
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 1
    build_and_export("containment_tank", [m_iron, m_cyan], tank, os.path.join(out_dir, "usina_atlantica", "containment_tank.glb"))

    def turbine(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.25), (3.4, 3.4, 0.5), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.35, radius2=1.35, depth=2.6)
        for v in ret["verts"]:
            v.co.z += 1.7
    build_and_export("hydro_turbine_prop", [m_iron], turbine, os.path.join(out_dir, "usina_atlantica", "hydro_turbine_prop.glb"))

    def retro_pc(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.4), (1.4, 0.8, 0.8), 1)
        add_box(bm, (-0.15, 0.05, 1.05), (0.55, 0.52, 0.50), 0)
        add_box(bm, (-0.15, -0.22, 1.07), (0.42, 0.03, 0.34), 2)
        add_box(bm, (0.42, 0.05, 0.98), (0.24, 0.48, 0.38), 1)
    build_and_export("retro_computer_terminal", [m_conc, m_iron, m_crt], retro_pc, os.path.join(out_dir, "usina_atlantica", "retro_computer_terminal.glb"))

    def vault(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 1.15), (1.8, 1.5, 2.3), 0)
        add_box(bm, (0, -0.78, 1.15), (1.35, 0.14, 1.9), 0)
        add_box(bm, (0, -0.88, 1.15), (0.48, 0.08, 0.08), 1)
        add_box(bm, (0, -0.88, 1.15), (0.08, 0.08, 0.48), 1)
    build_and_export("armored_vault_safe", [m_iron, m_cyan], vault, os.path.join(out_dir, "usina_atlantica", "armored_vault_safe.glb"))

    def prison_door(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-1.1, 0, 1.2), (0.14, 0.14, 2.4), 0)
        add_box(bm, (1.1, 0, 1.2), (0.14, 0.14, 2.4), 0)
        add_box(bm, (0, 0, 2.35), (2.3, 0.14, 0.14), 0)
        for bx in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75):
            add_box(bm, (bx, 0, 1.2), (0.05, 0.05, 2.2), 0)
    build_and_export("prison_cell_door", [m_iron], prison_door, os.path.join(out_dir, "usina_atlantica", "prison_cell_door.glb"))


def build_rodoviaria_tapera(out_dir: str, tex_dir: str) -> None:
    """Kit reutilizavel da Rodoviaria de Tapera (POI ROD) + ruina urbana generica.

    Convencao: origem no centro do piso, frente voltada para -Y (padrao dos kits).
    Nomes com sufixo -col onde a malha deve gerar colisao na Godot.
    """
    import random as _random

    from mathutils import Matrix, Vector

    rng = _random.Random(1986)
    m_conc = make_mat_factory("M_Conc", (0.42, 0.43, 0.42, 1.0), 0.9, 0.0, tex_dir, "concrete_mold")
    m_plaster = make_mat_factory("M_Plas", (0.68, 0.65, 0.58, 1.0), 0.9, 0.0, tex_dir, "concrete_mold")
    m_iron = make_mat_factory("M_Iron", (0.16, 0.16, 0.17, 1.0), 0.5, 0.8, tex_dir, "rusted_iron")
    # UPD-090: madeira velha do Mestre na cerca quebrada (era wood_rotten)
    m_wood = make_mat_factory("M_Wood", (0.30, 0.21, 0.13, 1.0), 0.85, 0.0, tex_dir, "wood_old_planks")
    m_brick = make_mat_factory("M_Brick", (0.40, 0.22, 0.17, 1.0), 0.9, 0.0, tex_dir, "brick_railway")
    m_brick_red = make_mat_factory("M_BrickRed", (0.40, 0.22, 0.17, 1.0), 0.9, 0.0, tex_dir, "brick_red_wall")
    m_graf_wall = make_mat_factory("M_GrafWall", (0.55, 0.54, 0.52, 1.0), 0.9, 0.0, tex_dir, "wall_graffiti_hero")
    m_roof_zinc = make_mat_factory("M_RoofZinc", (0.30, 0.28, 0.27, 1.0), 0.60, 0.6, tex_dir, "roof_zinc_rust")
    m_cyan = make_mat_factory("M_NeonCyan", (0.05, 0.95, 0.92, 1.0), 0.15, 0.0, emission=(0.05, 0.95, 0.92, 1.0), emission_strength=2.6)
    m_mag = make_mat_factory("M_NeonMag", (0.96, 0.12, 0.58, 1.0), 0.15, 0.0, emission=(0.96, 0.12, 0.58, 1.0), emission_strength=2.4)
    m_amber = make_mat_factory("M_AmberGlow", (1.0, 0.72, 0.30, 1.0), 0.4, 0.0, emission=(1.0, 0.66, 0.25, 1.0), emission_strength=1.1)
    m_benchwood = make_mat_factory("M_BenchWood", (0.23, 0.15, 0.09, 1.0), 0.85, 0.0)
    m_leaf = make_mat_factory("M_LeafDark", (0.85, 0.95, 0.85, 1.0), 1.0, 0.0, tex_dir, "canopy_leaves")
    m_palm = make_mat_factory("M_PalmFrond", (0.85, 0.95, 0.85, 1.0), 1.0, 0.0, tex_dir, "palm_frond")
    m_ivy = make_mat_factory("M_IvyLeaf", (0.85, 0.95, 0.85, 1.0), 1.0, 0.0, tex_dir, "ivy_leaf")
    m_grass = make_mat_factory("M_GrassBlade", (0.85, 0.95, 0.85, 1.0), 1.0, 0.0, tex_dir, "grass_blade")
    m_banana = make_mat_factory("M_BananaLeaf", (0.85, 0.95, 0.85, 1.0), 1.0, 0.0, tex_dir, "banana_leaf")
    m_puddle = make_mat_factory("M_Puddle", (0.02, 0.05, 0.08, 1.0), 0.06, 0.35)
    m_orange = make_mat_factory("M_ConeOrange", (0.85, 0.38, 0.06, 1.0), 0.6, 0.0)
    m_white = make_mat_factory("M_WhitePaint", (0.75, 0.75, 0.72, 1.0), 0.7, 0.0)
    m_graf_mag = make_mat_factory("M_GrafMag", (0.75, 0.10, 0.45, 1.0), 0.6, 0.0, emission=(0.75, 0.10, 0.45, 1.0), emission_strength=0.35)
    m_graf_cyan = make_mat_factory("M_GrafCyan", (0.05, 0.65, 0.75, 1.0), 0.6, 0.0, emission=(0.05, 0.65, 0.75, 1.0), emission_strength=0.35)
    m_graf_yel = make_mat_factory("M_GrafYel", (0.85, 0.65, 0.08, 1.0), 0.6, 0.0)
    out_base = os.path.join(out_dir, "rodoviaria_tapera")

    def hall(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.075), (20.0, 10.0, 0.15), 0)
        add_box(bm, (0, 4.85, 2.1), (20.0, 0.3, 4.2), 1)
        add_box(bm, (-9.85, 0, 2.1), (0.3, 10.0, 4.2), 1)
        add_box(bm, (9.85, 0, 2.1), (0.3, 10.0, 4.2), 1)
        # front (-Y): parede com 3 vao de entrada limpos + faixa de letreiro neon + rodapé escuro
        add_wall_openings(
            bm, -4.85, 20.0, 4.2, 0.3,
            [(-5.75, 0.0, 3.4, 3.0), (0.0, 0.0, 3.4, 3.0), (5.75, 0.0, 3.4, 3.0)],
            1,
        )
        add_box(bm, (0, -5.04, 3.55), (16.0, 0.08, 0.65), 3)
        add_box(bm, (0, -4.98, 0.28), (20.0, 0.36, 0.55), 2)
        # cobertura + platibanda
        add_box(bm, (0, 0, 4.32), (20.6, 10.6, 0.25), 0)
        add_box(bm, (0, -5.2, 4.65), (20.6, 0.25, 0.45), 1)
        add_box(bm, (0, 5.2, 4.65), (20.6, 0.25, 0.45), 1)
        # parede interna parcial (bilheteria) com passagem
        add_box(bm, (-5.5, 2.0, 1.35), (9.0, 0.25, 2.7), 1)
    build_and_export("rodoviaria_hall-col", [m_conc, m_plaster, m_iron, m_cyan], hall, os.path.join(out_base, "rodoviaria_hall.glb"), uv_mode="box")

    def canopy(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.09), (24.0, 5.0, 0.18), 0)
        for px in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5):
            add_box(bm, (px, -2.2, 1.79), (0.25, 0.25, 3.4), 1)
        # UPD-090: cobertura da plataforma em zinco enferrujado do Mestre
        add_box(bm, (0, 0, 3.58), (24.6, 5.6, 0.18), 3)
        add_box(bm, (0, -2.78, 3.42), (24.6, 0.08, 0.3), 2)
    build_and_export("platform_canopy-col", [m_conc, m_iron, m_cyan, m_roof_zinc], canopy, os.path.join(out_base, "platform_canopy.glb"), uv_mode="box")

    def counter(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.55), (3.0, 0.8, 1.1), 1)
        add_box(bm, (0, 0, 1.14), (3.2, 0.95, 0.08), 0)
        add_box(bm, (0, -0.30, 0.92), (2.7, 0.06, 0.4), 2)
    build_and_export("ticket_counter", [m_benchwood, m_iron, m_cyan], counter, os.path.join(out_base, "ticket_counter.glb"), uv_mode="box")

    def bench(bm: bmesh.types.BMesh) -> None:
        for sx in (-1.05, 0.0, 1.05):
            add_box(bm, (sx, 0, 0.45), (0.95, 0.5, 0.08), 0)
            add_box(bm, (sx, 0.26, 0.82), (0.95, 0.08, 0.55), 0)
        for lx in (-1.45, 1.45):
            add_box(bm, (lx, 0, 0.22), (0.12, 0.5, 0.45), 1)
    build_and_export("waiting_bench", [m_benchwood, m_iron], bench, os.path.join(out_base, "waiting_bench.glb"), uv_mode="box")

    def pylon(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.3), (1.1, 1.1, 0.6), 1)
        add_box(bm, (0, 0, 2.1), (0.45, 0.45, 3.0), 1)
        add_box(bm, (0, 0, 4.05), (2.6, 0.35, 0.9), 0)
        add_box(bm, (0, -0.20, 4.05), (2.3, 0.06, 0.55), 2)
    build_and_export("sign_pylon", [m_mag, m_iron], pylon, os.path.join(out_base, "sign_pylon.glb"), uv_mode="box")

    def facade_segment(bm: bmesh.types.BMesh, mat_idx: int, damaged: bool) -> None:
        # painel 10 m x 6,5 m (2 pavimentos): porta + janelas por grade de aberturas
        openings = [
            (-3.2, 0.0, 1.3, 2.5),
            (-0.5, 1.1, 1.4, 1.4),
            (2.2, 1.1, 1.4, 1.4),
            (4.4, 1.1, 1.0, 1.4),
            (-3.2, 4.0, 1.4, 1.5),
            (-0.5, 4.0, 1.4, 1.5),
            (2.2, 4.0, 1.4, 1.5),
            (4.4, 4.0, 1.0, 1.5),
        ]
        damage = (3.9, 5.4, 2.2, 1.1) if damaged else None
        add_wall_openings(bm, 0.0, 10.0, 6.5, 0.35, openings, mat_idx, damage=damage)
        if damaged:
            # laje caida encostada na base (uma peca so, sem blocos flutuantes)
            add_box(bm, (3.4, -1.1, 0.32), (2.2, 1.1, 0.64), mat_idx)
    build_and_export("ruin_facade_clean-col", [m_plaster], lambda bm: facade_segment(bm, 0, False), os.path.join(out_base, "ruin_facade_clean.glb"), uv_mode="box")
    # UPD-090: fachada danificada no tijolo novo do Mestre (era brick_railway)
    build_and_export("ruin_facade_damaged-col", [m_brick_red], lambda bm: facade_segment(bm, 0, True), os.path.join(out_base, "ruin_facade_damaged.glb"), uv_mode="box")

    def stair(bm: bmesh.types.BMesh) -> None:
        for i in range(9):
            add_box(bm, (0, -1.35 + i * 0.34, 0.16 + i * 0.34), (1.4, 0.36, 0.32), 0)
        add_box(bm, (0, 1.85, 3.05), (1.4, 0.4, 0.3), 0)
    build_and_export("ruin_stair", [m_conc], stair, os.path.join(out_base, "ruin_stair.glb"), uv_mode="box")

    def rubble(bm: bmesh.types.BMesh) -> None:
        for _i in range(16):
            sx = rng.uniform(0.3, 1.1)
            sy = rng.uniform(0.3, 0.9)
            sz = rng.uniform(0.2, 0.6)
            add_box(
                bm,
                (rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2), sz * 0.5),
                (sx, sy, sz),
                rng.choice([0, 0, 1]),
            )
    build_and_export("rubble_pile", [m_conc, m_brick], rubble, os.path.join(out_base, "rubble_pile.glb"), uv_mode="box")

    def fence(bm: bmesh.types.BMesh) -> None:
        for px in (-1.9, -0.65, 0.65, 1.9):
            add_box(bm, (px, 0, 0.75), (0.09, 0.09, 1.5), 1)
        add_box(bm, (-1.27, 0, 1.25), (1.25, 0.05, 0.18), 1)
        add_box(bm, (-1.27, 0, 0.55), (1.25, 0.05, 0.18), 1)
        add_box(bm, (1.27, 0, 1.25), (1.25, 0.05, 0.18), 1)
        add_box(bm, (0.65, -0.8, 0.08), (1.2, 0.16, 0.1), 0)
    build_and_export("fence_broken_4m", [m_wood, m_iron], fence, os.path.join(out_base, "fence_broken_4m.glb"), uv_mode="box")

    # ---- kits de narrativa visual (baratos, reutilizaveis) ----
    def poster(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.68), (0.95, 0.05, 1.36), 0)
        add_box(bm, (0, -0.04, 0.62), (0.78, 0.03, 1.05), 1)
        add_box(bm, (0, -0.045, 1.18), (0.78, 0.03, 0.16), 2)
    build_and_export("poster_panel", [m_iron, m_amber, m_cyan], poster, os.path.join(out_base, "poster_panel.glb"), uv_mode="box")

    def graffiti(bm: bmesh.types.BMesh) -> None:
        # UPD-090: painel unico com a textura de grafite do Mestre (sem seamless;
        # UV smart = textura inteira por face; caiem os retangulos coloridos falsos)
        add_box(bm, (0, 0, 1.2), (4.0, 0.15, 2.4), 0)
    build_and_export("graffiti_panel", [m_graf_wall], graffiti, os.path.join(out_base, "graffiti_panel.glb"))

    def trash_bin(bm: bmesh.types.BMesh) -> None:
        add_cone(bm, (0, 0, 0.48), 0.27, 0.33, 0.95, 0, segments=12)
        add_cone(bm, (0, 0, 1.0), 0.35, 0.35, 0.08, 0, segments=12)
    build_and_export("trash_bin", [m_iron], trash_bin, os.path.join(out_base, "trash_bin.glb"), uv_mode="box")

    def traffic_cone(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.03), (0.38, 0.38, 0.06), 0)
        add_cone(bm, (0, 0, 0.34), 0.17, 0.115, 0.56, 0, segments=12)
        add_cone(bm, (0, 0, 0.36), 0.145, 0.125, 0.14, 1, segments=12)
    build_and_export("traffic_cone", [m_orange, m_white], traffic_cone, os.path.join(out_base, "traffic_cone.glb"), uv_mode="box")

    def puddle(bm: bmesh.types.BMesh) -> None:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=11, radius1=0.85, radius2=0.85, depth=0.024)
        for v in ret["verts"]:
            ang = math.atan2(v.co.y, v.co.x)
            k = 1.0 + 0.22 * math.sin(3.0 * ang + 1.3) + 0.12 * math.sin(7.0 * ang)
            v.co.x *= k * 1.35
            v.co.y *= k * 0.78
            v.co.z += 0.012
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 0
    build_and_export("puddle", [m_puddle], puddle, os.path.join(out_base, "puddle.glb"), uv_mode="box")

    def backdrop_tree(bm: bmesh.types.BMesh) -> None:
        add_cone(bm, (0, 0, 1.1), 0.11, 0.17, 2.2, 0, segments=7)
        add_cone(bm, (0, 0, 2.9), 1.55, 0.15, 2.4, 1, segments=8)
        add_cone(bm, (0, 0, 4.5), 1.15, 0.12, 2.0, 1, segments=8)
        add_cone(bm, (0, 0, 5.9), 0.75, 0.05, 1.6, 1, segments=8)
    build_and_export("backdrop_tree_lowpoly", [m_wood, m_leaf], backdrop_tree, os.path.join(out_base, "backdrop_tree_lowpoly.glb"), uv_mode="box")

    # ---- vegetacao broadleaf (Mata Atlantica) + plantio urbano correto ----
    def add_blob(bm, loc, scl, mat_idx, rot_euler=(0.0, 0.0, 0.0)):
        rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in ret["verts"]:
            p = Vector((v.co.x * scl[0], v.co.y * scl[1], v.co.z * scl[2]))
            p = rot @ p
            v.co = (p.x + loc[0], p.y + loc[1], p.z + loc[2])
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = mat_idx
            f.smooth = True

    def add_cone_tilt(bm, loc, radius1, radius2, depth, mat_idx, rot_euler, segments=8):
        rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius1, radius2=radius2, depth=depth)
        for v in ret["verts"]:
            p = rot @ v.co
            v.co = (p.x + loc[0], p.y + loc[1], p.z + loc[2])
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = mat_idx

    def add_segment(bm, p1, p2, r1, r2, mat_idx, segments=7):
        """Frustum entre dois pontos (base p/ troncos/galhos curvados em segmentos)."""
        a = Vector(p1)
        b = Vector(p2)
        d = b - a
        length = d.length
        if length < 1e-5:
            return
        mid = (a + b) * 0.5
        rot = Vector((0.0, 0.0, 1.0)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r1, radius2=r2, depth=length)
        for v in ret["verts"]:
            p = rot @ v.co
            v.co = (p.x + mid.x, p.y + mid.y, p.z + mid.z)
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = mat_idx

    def add_curved_trunk(bm, height, r_bottom, r_top, bend_x, bend_y, mat_idx=0, segs=3):
        pts = []
        for i in range(segs + 1):
            t = i / segs
            pts.append(Vector((bend_x * t * t, bend_y * t * t, height * t)))
        for i in range(segs):
            t0 = i / segs
            t1 = (i + 1) / segs
            r1 = r_bottom + (r_top - r_bottom) * t0
            r2 = r_bottom + (r_top - r_bottom) * t1
            add_segment(bm, pts[i], pts[i + 1], r1, r2, mat_idx)
        return pts

    def broadleaf(bm: bmesh.types.BMesh, variant: int) -> None:
        r = _random.Random(1986 + variant * 77)
        trunk_h = 2.2 + variant * 0.25
        bend_x = (variant - 2) * 0.20
        bend_y = 0.14 if variant == 2 else -0.10
        add_curved_trunk(bm, trunk_h, 0.20, 0.09, bend_x, bend_y, mat_idx=0, segs=3)
        branch_ends = []
        for k in range(3):
            ang = k * 2.1 + variant * 0.7
            t0 = r.uniform(0.62, 0.8)
            start = Vector((bend_x * t0 * t0, bend_y * t0 * t0, trunk_h * t0))
            direction = Vector((math.cos(ang), math.sin(ang), 0.0))
            mid = start + direction * r.uniform(0.55, 0.8) + Vector((0, 0, 0.38))
            end = mid + direction * r.uniform(0.45, 0.7) + Vector((0, 0, 0.28))
            add_segment(bm, start, mid, 0.07, 0.045, 0, segments=6)
            add_segment(bm, mid, end, 0.045, 0.022, 0, segments=6)
            branch_ends.append(end)
        # copas ANCORADAS nas pontas dos galhos + 2 no topo do tronco (sem flutuar)
        for end in branch_ends:
            add_blob(
                bm,
                (end.x, end.y, end.z + 0.30),
                (r.uniform(1.05, 1.45), r.uniform(0.95, 1.3), r.uniform(0.60, 0.85)),
                1,
                (0.0, 0.0, r.uniform(0.0, 6.28)),
            )
        top_pt = Vector((bend_x, bend_y, trunk_h))
        for i in range(2):
            add_blob(
                bm,
                (top_pt.x + r.uniform(-0.4, 0.4), top_pt.y + r.uniform(-0.35, 0.35), trunk_h + 0.75 + i * 0.55),
                (r.uniform(1.2, 1.6), r.uniform(1.05, 1.4), r.uniform(0.65, 0.9)),
                1,
                (0.0, 0.0, r.uniform(0.0, 6.28)),
            )

    for vi in (1, 2, 3):
        build_and_export(f"broadleaf_tree_v{vi}", [m_wood, m_leaf], lambda bm, v=vi: broadleaf(bm, v), os.path.join(out_base, f"broadleaf_tree_v{vi}.glb"), uv_mode="box")

    def palm(bm: bmesh.types.BMesh) -> None:
        pts = add_curved_trunk(bm, 3.8, 0.17, 0.09, 0.38, 0.10, mat_idx=0, segs=4)
        top = pts[-1]
        add_blob(bm, (top.x, top.y, top.z + 0.05), (0.24, 0.24, 0.20), 0)
        for k in range(8):
            ang = k * (6.283 / 8.0) + 0.35
            direction = Vector((math.cos(ang), math.sin(ang), 0.0))
            mid = top + direction * 0.85 + Vector((0, 0, 0.48))
            tip = mid + direction * 1.0 - Vector((0, 0, 0.62))
            add_segment(bm, top, mid, 0.045, 0.03, 1, segments=6)
            add_segment(bm, mid, tip, 0.03, 0.012, 1, segments=6)

    build_and_export("palm_tree", [m_wood, m_palm], palm, os.path.join(out_base, "palm_tree.glb"), uv_mode="box")

    def banana(bm: bmesh.types.BMesh) -> None:
        add_curved_trunk(bm, 1.6, 0.16, 0.10, 0.12, 0.06, mat_idx=0, segs=2)
        for k in range(6):
            ang = k * (6.283 / 6.0) + 0.3
            add_blob(bm, (1.05 * math.cos(ang) * 0.7, 1.05 * math.sin(ang) * 0.7, 1.95), (0.95, 0.16, 0.05), 1, (math.radians(-38), 0.0, ang))

    build_and_export("banana_plant", [m_wood, m_banana], banana, os.path.join(out_base, "banana_plant.glb"), uv_mode="box")

    def ivy_panel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 1.1), (3.0, 0.05, 2.2), 0)
        r = _random.Random(4242)
        for _i in range(14):
            add_blob(bm, (r.uniform(-1.35, 1.35), -0.07, r.uniform(0.25, 1.95)), (r.uniform(0.22, 0.42), 0.05, r.uniform(0.18, 0.34)), r.choice([1, 1, 2]), (0.0, 0.0, r.uniform(0.0, 3.0)))

    build_and_export("ivy_panel", [m_puddle, m_ivy, m_graf_cyan], ivy_panel, os.path.join(out_base, "ivy_panel.glb"), uv_mode="box")

    def crack_tuft(bm: bmesh.types.BMesh) -> None:
        add_cone(bm, (0, 0, 0.02), 0.30, 0.34, 0.04, 0, segments=10)
        r = _random.Random(777)
        for k in range(6):
            ang = k * 1.05 + 0.4
            add_cone_tilt(bm, (0.10 * math.cos(ang), 0.10 * math.sin(ang), 0.16), 0.008, 0.022, 0.34, 1, (r.uniform(-0.45, -0.2), r.uniform(-0.2, 0.2), ang), segments=5)

    build_and_export("crack_tuft", [m_wood, m_grass], crack_tuft, os.path.join(out_base, "crack_tuft.glb"), uv_mode="box")

    def flower_shrub(bm: bmesh.types.BMesh) -> None:
        add_blob(bm, (0, 0, 0.55), (0.75, 0.65, 0.5), 0)
        add_blob(bm, (0.45, 0.2, 0.75), (0.5, 0.45, 0.38), 0)
        r = _random.Random(99)
        for _i in range(8):
            add_blob(bm, (r.uniform(-0.62, 0.62), r.uniform(-0.5, 0.35), r.uniform(0.55, 0.95)), (0.09, 0.09, 0.07), 1)

    build_and_export("flower_shrub", [m_leaf, m_graf_mag], flower_shrub, os.path.join(out_base, "flower_shrub.glb"), uv_mode="box")

    def skyline(bm: bmesh.types.BMesh) -> None:
        r = _random.Random(31337)
        x = -26.0
        while x < 26.0:
            w = r.uniform(3.0, 6.0)
            h = r.uniform(5.0, 15.0)
            d = r.uniform(3.0, 5.0)
            add_box(bm, (x + w * 0.5, r.uniform(-1.5, 1.5), h * 0.5), (w, d, h), 0)
            for _w2 in range(int(h * w * 0.14)):
                add_box(bm, (x + r.uniform(0.4, w - 0.4), -d * 0.5 - 0.03, r.uniform(0.8, h - 0.6)), (0.28, 0.05, 0.22), 1)
            x += w + r.uniform(0.3, 1.6)

    build_and_export("skyline_backdrop", [m_puddle, m_amber], skyline, os.path.join(out_base, "skyline_backdrop.glb"), uv_mode="box")


def main() -> None:
    args = parse_args()
    builders = {
        "cidade_osasco": lambda: build_cidade_osasco(args.out, args.tex),
        "casarao_morro": lambda: build_casarao_morro(args.out, args.tex),
        "ferrovia": lambda: build_ferrovia(args.out, args.tex),
        "galeria_catacumba": lambda: build_galeria_catacumba(args.out, args.tex),
        "usina_atlantica": lambda: build_usina_atlantica(args.out, args.tex),
        "rodoviaria_tapera": lambda: build_rodoviaria_tapera(args.out, args.tex),
    }
    targets = builders.keys() if args.kit == "all" else [args.kit]
    for k in targets:
        builders[k]()


if __name__ == "__main__":
    main()
