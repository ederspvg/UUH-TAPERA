#!/usr/bin/env python3
"""
GOBLIN-SCENE-3D — builder deterministico schema -> GLB (roda DENTRO do Blender).

Uso:
    blender -b --python tools/goblin_scene_3d/build_glb.py -- <schema.json> <saida.glb> [--render <png>]

Convencao: schema em metros, Y-cima (Godot) -> Blender Z-cima via (x, -z, y);
rotacao Godot [rx, ry, rz] -> Blender Euler (rx, -rz, ry) (yaw preserva sinal).
Primitivas v1: box (com bevel), cylinder, cone, sphere, torus, plane, prism(=cilindro 3 lados);
arch/lathe/extrude caem em torus/cilindro/box com AVISO impresso (nunca silencioso).
Nos do GLB = um objeto por peca, nomeado pelo id da peca (sem hierarquia na v1).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector


TEXTURE_MAP = {  # material_id -> (albedo, normal, roughness) nomes de arquivo
    "pintura_creme": ("pintura_creme_albedo.png", "pintura_creme_normal.png", "pintura_creme_roughness.png"),
    "faixa_azul": ("faixa_azul_albedo.png", None, None),
    "vidro": ("vidro_fume_albedo.png", None, None),
    "borracha": ("borracha_pneu_albedo.png", "borracha_pneu_normal.png", None),
    "metal_claro": ("metal_claro_albedo.png", None, None),
    "cromado": ("cromado_albedo.png", None, None),
    "metal_escuro": ("metal_escuro_albedo.png", None, None),
    "plastico_preto": ("plastico_preto_albedo.png", None, None),
    "farol": ("farol_lente_albedo.png", None, None),
    "lanterna_vermelha": ("lanterna_lente_albedo.png", None, None),
    "seta_ambar": ("seta_lente_albedo.png", None, None),
    "letreiro_ambar": ("letreiro_led_albedo.png", None, None),
}
DECAL_FILES = {  # decal id -> arquivo (em --decals)
    "placa_traseira": "placa_traseira.png", "logo_esq": "logo_expresso_tapera.png",
    "logo_dir": "logo_expresso_tapera.png", "numero_frota": "numero_frota_214.png",
    "emblema_grade": "emblema_grade.png", "destino_lateral": "destino_lateral.png",
    "embarque_porta": "embarque_porta.png", "faixa_publicitaria": "faixa_publicitaria.png",
    "advertencia_degrau": "advertencia_degrau.png",
    "sujeira_lateral_esq": "pintura_creme_marcas.png", "sujeira_lateral_dir": "pintura_creme_marcas.png",
}


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    opts = {}
    for k in ("--render", "--textures", "--decals"):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    return argv[0], argv[1], opts.get("--render"), opts.get("--textures"), opts.get("--decals")


def _resized(src, outdir, maxdim=1024):
    """Usa a copia ja redimensionada pelo CLI hospedeiro (o Python do Blender nao tem PIL)."""
    for ext in (".jpg", ".png"):
        alt = os.path.splitext(src)[0] + ext
        if os.path.exists(alt):
            return alt
    if os.path.exists(src):
        return src
    for ext in (".jpg", ".png"):
        alt = os.path.splitext(src)[0] + ext
        if os.path.exists(alt):
            return alt
    raise FileNotFoundError(src)


def _find_tex(texdir, mid, suffixes):
    import glob as _g
    for suf in suffixes:
        hits = [h for h in _g.glob(os.path.join(texdir, mid + suf)) ]
        if hits:
            return hits[0]
        hits = [h for h in _g.glob(os.path.join(texdir, "*"))
                if os.path.splitext(os.path.basename(h))[0].lower() == (mid + suf).lower()]
        if hits:
            return hits[0]
    return None


def _img_node(nt, bsdf, path, kind):
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    if kind == "normal":
        try:
            tex.image.colorspace_settings.name = "Non-Color"
        except Exception:
            pass
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    elif kind == "roughness":
        try:
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            _in = sep.inputs["Color"] if "Color" in sep.inputs else sep.inputs["Image"]
            nt.links.new(tex.outputs["Color"], _in)
            _out = sep.outputs["Green"] if "Green" in sep.outputs else sep.outputs["G"]
            nt.links.new(_out, bsdf.inputs["Roughness"])
        except RuntimeError:  # Blender antigo: SeparateRGB
            sep = nt.nodes.new("ShaderNodeSeparateRGB")
            nt.links.new(tex.outputs["Color"], sep.inputs["Image"])
            nt.links.new(sep.outputs["G"], bsdf.inputs["Roughness"])
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if getattr(tex.image, "alpha_mode", "NONE") != "NONE":
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return tex


def _mat(cache, m, texdir=None, tmpdir=None):
    if m["id"] in cache:
        return cache[m["id"]]
    mat = bpy.data.materials.new(m["id"])
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    hexv = (m.get("cor_base_hex") or "#888888").lstrip("#")
    rgb = tuple((int(hexv[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)
    bsdf.inputs["Base Color"].default_value = rgb
    bsdf.inputs["Roughness"].default_value = float(m.get("roughness", 0.85))
    bsdf.inputs["Metallic"].default_value = float(m.get("metalness", 0.0))
    nt = mat.node_tree
    if m["id"] == "vidro":  # UPD-182: alpha LIGADO via Value (exportador so emite BLEND com alpha conectado)
        bsdf.inputs["Metallic"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.08
        _val = nt.nodes.new("ShaderNodeValue")
        _val.outputs[0].default_value = 0.22
        nt.links.new(_val.outputs[0], bsdf.inputs["Alpha"])
    if texdir and m["id"] in TEXTURE_MAP:
        alb, nor, rgh = TEXTURE_MAP[m["id"]]
        if alb:
            _img_node(nt, bsdf, _resized(os.path.join(texdir, alb), tmpdir), "albedo")
        if nor:
            _img_node(nt, bsdf, _resized(os.path.join(texdir, nor), tmpdir), "normal")
        if rgh:
            _img_node(nt, bsdf, _resized(os.path.join(texdir, rgh), tmpdir), "roughness")
    elif texdir:  # mapa generico: <material_id>[_albedo|_normal|_roughness].png/.jpg
        _alb = _find_tex(texdir, m["id"], ("_albedo.png", "_albedo.jpg", ".png", ".jpg"))
        _nor = _find_tex(texdir, m["id"], ("_normal.png", "_normal.jpg"))
        _rgh = _find_tex(texdir, m["id"], ("_roughness.png", "_roughness.jpg"))
        if _alb:
            _img_node(nt, bsdf, _alb, "albedo")
        if _nor:
            _img_node(nt, bsdf, _nor, "normal")
        if _rgh:
            _img_node(nt, bsdf, _rgh, "roughness")
    es = float(m.get("emissive_strength", 0.0) or 0.0)
    if es > 0:
        eh = (m.get("emissive_hex") or "#000000").lstrip("#")
        ergb = tuple((int(eh[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)
        bsdf.inputs["Emission Color"].default_value = ergb
        bsdf.inputs["Emission Strength"].default_value = es
    cache[m["id"]] = mat
    return mat


def _place(obj, peca):
    pos = peca["posicao_m"]
    rot = peca.get("rotacao_deg") or [0, 0, 0]
    obj.location = (float(pos[0]), -float(pos[2]), float(pos[1]))
    obj.rotation_euler = (math.radians(float(rot[0])), math.radians(-float(rot[2])),
                          math.radians(float(rot[1])))


def build(schema_path, out_glb, render_png, texdir=None, decaldir=None):
    data = json.load(open(schema_path, encoding="utf-8"))
    mats = {m["id"]: m for m in data.get("materiais", [])}
    cache = {}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new(data["modelo_id"], None)
    bpy.context.collection.objects.link(root)
    for peca in data.get("pecas", []):
        dim = [float(v) for v in peca["dimensoes_m"]]
        tipo = peca["tipo_primitiva"]
        name = peca["id"]
        if tipo == "box":
            bpy.ops.mesh.primitive_cube_add(size=2.0)
            ob = bpy.context.active_object
            ob.scale = (dim[0] / 2, dim[2] / 2, dim[1] / 2)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            bev = ob.modifiers.new("bev", "BEVEL")
            bev.width = max(0.002, min(0.02, min(dim) * 0.18))
            bev.segments = 2
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.modifier_apply(modifier=bev.name)
        elif tipo == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=dim[0] / 2, depth=dim[1])
            ob = bpy.context.active_object
        elif tipo == "cone":
            bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=dim[0] / 2, radius2=0.0, depth=dim[1])
            ob = bpy.context.active_object
        elif tipo == "sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.5)
            ob = bpy.context.active_object
            ob.scale = (dim[0], dim[2], dim[1])
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        elif tipo in ("torus", "arch"):
            if tipo == "arch":
                print(f"[build] AVISO {name}: 'arch' v1 vira torus completo (meio-arco na v2)")
            tube = max(0.01, dim[1])
            bpy.ops.mesh.primitive_torus_add(major_radius=max(0.01, (dim[0] - tube) / 2),
                                             minor_radius=tube / 2, major_segments=28, minor_segments=12)
            ob = bpy.context.active_object
        elif tipo == "plane":
            bpy.ops.mesh.primitive_plane_add(size=2.0)
            ob = bpy.context.active_object
            ob.scale = (dim[0] / 2, dim[2] / 2, 1.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            sol = ob.modifiers.new("sol", "SOLIDIFY")
            sol.thickness = 0.01
            bpy.ops.object.modifier_apply(modifier=sol.name)
        elif tipo == "prism":
            bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=dim[0] / 1.7, depth=dim[1])
            ob = bpy.context.active_object
            ob.scale = (1.0, dim[2] / max(dim[0], 1e-6), 1.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        elif tipo == "lathe":
            print(f"[build] AVISO {name}: 'lathe' v1 vira cilindro (perfil na v2)")
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=dim[0] / 2, depth=dim[1])
            ob = bpy.context.active_object
        else:  # extrude e afins
            print(f"[build] AVISO {name}: primitiva '{tipo}' v1 vira box")
            bpy.ops.mesh.primitive_cube_add(size=2.0)
            ob = bpy.context.active_object
            ob.scale = (dim[0] / 2, dim[2] / 2, dim[1] / 2)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        # UPD-183: pivo_local (convencao Godot) -> desloca a malha; posicao_m vira o pivô
        _pivo = peca.get("pivo_local") or [0, 0, 0]
        if any(abs(float(v)) > 1e-9 for v in _pivo):
            from mathutils import Matrix as _Mx
            _pb = (float(_pivo[0]), -float(_pivo[2]), float(_pivo[1]))
            ob.data.transform(_Mx.Translation((-_pb[0], -_pb[1], -_pb[2])))
        ob.name = name
        _place(ob, peca)
        m = mats.get(peca.get("material_id"))
        if m:
            ob.data.materials.append(_mat(cache, m, texdir, os.path.join(os.path.dirname(os.path.abspath(out_glb)), ".tex_tmp")))
        ob.parent = root
    # decals: caixas finas com material alpha (textura transparente); escala = [largura_m, altura_m, _]
    if decaldir:
        for dec in data.get("decals", []):
            fn = DECAL_FILES.get(dec["id"])
            if not fn:
                print(f"[build] AVISO decal {dec['id']}: sem arquivo mapeado, ignorado")
                continue
            esc = dec.get("escala") or [1, 1, 1]
            # UPD-181: decal como PLANO com base ortonormal exata (UV inteiro na face certa;
            # a caixa fina anterior esticava a textura na face errada -> borroes).
            _r = dec.get("rotacao_deg") or [0, 0, 0]
            _Rx = Matrix.Rotation(math.radians(float(_r[0])), 4, "X")
            _Ry = Matrix.Rotation(math.radians(float(_r[1])), 4, "Y")
            _Rz = Matrix.Rotation(math.radians(float(_r[2])), 4, "Z")
            _Rg = _Ry @ _Rx @ _Rz  # Euler YXZ do Godot
            def _mv(v):  # Godot (x,y,z) -> Blender (x,-z,y)
                return Vector((v.x, -v.z, v.y))
            _wb = _mv(_Rg @ Vector((1, 0, 0)))
            _hb = _mv(_Rg @ Vector((0, 1, 0)))
            _nb = _mv(_Rg @ Vector((0, 0, 1)))
            bpy.ops.mesh.primitive_plane_add(size=2.0)
            ob = bpy.context.active_object
            _pos = dec["posicao_local"]
            _loc = Vector((float(_pos[0]), -float(_pos[2]), float(_pos[1])))
            _basis = Matrix((_wb, _hb, _nb)).transposed().to_4x4()
            _scale = Matrix.Diagonal((float(esc[0]) / 2, float(esc[1]) / 2, 1.0, 1.0))
            ob.matrix_world = Matrix.Translation(_loc) @ _basis @ _scale
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            ob.name = "decal_" + dec["id"]
            mat = bpy.data.materials.new("decal_" + dec["id"])
            mat.use_nodes = True
            nt = mat.node_tree
            bsdf = nt.nodes["Principled BSDF"]
            bsdf.inputs["Roughness"].default_value = 0.55
            _dpath = os.path.join(decaldir, fn)
            if not os.path.exists(_dpath) and texdir:
                _dpath = os.path.join(texdir, fn)  # ex.: marcas ficam em TEXTURAS
            _img_node(nt, bsdf, _resized(_dpath,
                                        os.path.join(os.path.dirname(os.path.abspath(out_glb)), ".tex_tmp"), 1024), "albedo")
            tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][-1]
            nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
            ob.data.materials.append(mat)
            ob.parent = root
            print(f"[build] decal {dec['id']} <- {fn}")
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(out_glb), export_format="GLB", export_apply=True)
    tris = 0
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ob.data.calc_loop_triangles()
            tris += len(ob.data.loop_triangles)
    mins = Vector((1e18,) * 3); maxs = Vector((-1e18,) * 3)
    for c in root.children:
        for corner in c.bound_box:
            w = c.matrix_world @ Vector(corner)
            for i in range(3):
                mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    size = (maxs.x - mins.x, maxs.y - mins.y, maxs.z - mins.z)
    print(f"[build] GLB={out_glb} pecas={len(data.get('pecas', []))} tris={tris} "
          f"bounds_m=({size[0]:.2f} x {size[1]:.2f} prof x {size[2]:.2f} altura) base_z={mins.z:.2f}")
    if render_png:
        sc = bpy.context.scene
        try:
            sc.render.engine = "BLENDER_EEVEE_NEXT"  # Blender <= 5.2
        except TypeError:
            sc.render.engine = "BLENDER_EEVEE"        # Blender 5.3+
        sc.render.resolution_x, sc.render.resolution_y = 900, 650
        sc.render.filepath = os.path.abspath(render_png)
        cam_data = bpy.data.cameras.new("cam")
        cam = bpy.data.objects.new("cam", cam_data)
        sc.collection.objects.link(cam)
        cx, cy = (mins.x + maxs.x) / 2, (mins.y + maxs.y) / 2
        diag = max(size[0], size[1], size[2], 0.5)
        cam.location = (cx + diag * 1.4, cy - diag * 1.9, maxs.z + diag * 1.1)
        from mathutils import Vector as V
        cam.rotation_euler = (V((cx, cy, maxs.z * 0.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sun_data = bpy.data.lights.new("sol", "SUN")
        sun_data.energy = 3.0
        sun = bpy.data.objects.new("sol", sun_data)
        sun.rotation_euler = (0.9, 0.2, 0.6)
        sc.collection.objects.link(sun)
        bpy.ops.render.render(write_still=True)
        print(f"[build] render={render_png}")


if __name__ == "__main__":
    _s, _o, _r, _t, _d = _args()
    build(_s, _o, _r, _t, _d)
