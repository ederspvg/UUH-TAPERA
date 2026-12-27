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
    # UPD-197: paineira (UUH_Paineira) — capsula/paina compartilham a textura combinada
    "tex_paineira_bark_adult": ("tex_paineira_bark_adult.png", None, None),
    "tex_paineira_thorn": ("tex_paineira_thorn.png", None, None),
    "tex_paineira_flower_cluster": ("tex_paineira_flower_cluster.png", None, None),
    "tex_paineira_leaf_cluster": ("tex_paineira_leaf_cluster.png", None, None),
    "tex_paineira_pod_wood": ("tex_paineira_pod_and_floss.png", None, None),
    "tex_paineira_floss": ("tex_paineira_pod_and_floss.png", None, None),
}
DECAL_FILES = {  # decal id -> arquivo (em --decals)
    "placa_traseira": "placa_traseira.png", "logo_esq": "logo_expresso_tapera.png",
    "logo_dir": "logo_expresso_tapera.png", "numero_frota": "numero_frota_214.png",
    "emblema_grade": "emblema_grade.png", "destino_lateral": "destino_lateral.png",
    "embarque_porta": "embarque_porta.png", "faixa_publicitaria": "faixa_publicitaria.png",
    "letreiro_texto": "letreiro_led_albedo.png",
    "advertencia_degrau": "advertencia_degrau.png",
    "sujeira_lateral_esq": "pintura_creme_marcas.png", "sujeira_lateral_dir": "pintura_creme_marcas.png",
    "ground_petals": "decal_paineira_petals_ground.png", "ground_leaves": "decal_paineira_leaves_ground.png",
    "placas_setores": "decal_rodoviaria_setores.png",
    "faixa_seguranca_borda": "decal_faixa_seguranca.png", "numeracao_baias": "decal_baias.png",
    "numero_modulo_borda": "decal_plataforma_placa.png",
    "caixa_01_placa": "decal_caixa01.png", "caixa_02_placa": "decal_caixa02.png",
    "faixa_minimart_topo": "decal_minimart.png", "sinal_bebidas": "decal_bebidas.png",
    "oferta_ilha": "decal_ofertas.png",
}


LOD = False  # UPD-245: modo LOD seletivo (bake GF5) — ver _prim_telha/box abaixo


def _args():
    argv = sys.argv[sys.argv.index("--") + 1:]
    lod = "--lod" in argv
    if lod:
        argv.remove("--lod")
    opts = {}
    for k in ("--render", "--textures", "--decals"):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            argv = argv[:i] + argv[i + 2:]
    return argv[0], argv[1], opts.get("--render"), opts.get("--textures"), opts.get("--decals"), lod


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


_FALLBACK_TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "assets", "textures", "bus_t1")
_FALLBACK_TEX2 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "assets", "textures", "urban")  # UPD-203: vidro de predio (do vidro do onibus)


def _find_tex(texdir, mid, suffixes):
    import glob as _g
    for base in [texdir, os.path.abspath(_FALLBACK_TEX), os.path.abspath(_FALLBACK_TEX2)]:
        if not base or not os.path.isdir(base):
            continue
        for suf in suffixes:
            hits = [h for h in _g.glob(os.path.join(base, mid + suf))]
            if hits:
                return hits[0]
            hits = [h for h in _g.glob(os.path.join(base, "*"))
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
        bsdf.inputs["Metallic"].default_value = 0.25
        bsdf.inputs["Roughness"].default_value = 0.12
        _val = nt.nodes.new("ShaderNodeValue")
        _val.outputs[0].default_value = 0.30
        nt.links.new(_val.outputs[0], bsdf.inputs["Alpha"])
    elif m.get("alpha") is not None:  # UPD-207: vidro REAL sem textura (campo alpha no material do schema)
        _val = nt.nodes.new("ShaderNodeValue")
        _val.outputs[0].default_value = float(m["alpha"])
        nt.links.new(_val.outputs[0], bsdf.inputs["Alpha"])
    _alb_node = None
    if texdir and m["id"] in TEXTURE_MAP:
        alb, nor, rgh = TEXTURE_MAP[m["id"]]
        if alb:
            _alb_node = _img_node(nt, bsdf, _resized(os.path.join(texdir, alb), tmpdir), "albedo")
        if nor:
            _img_node(nt, bsdf, _resized(os.path.join(texdir, nor), tmpdir), "normal")
        if rgh:
            _img_node(nt, bsdf, _resized(os.path.join(texdir, rgh), tmpdir), "roughness")
    elif texdir and m.get("arquivo_textura"):
        # UPD-199: material declara o arquivo no schema (pack de texturas urbanas do Mestre);
        # o CLI converte opaco p/ .jpg na pasta preparada, entao aceitar .png ou .jpg.
        _apath = os.path.join(texdir, m["arquivo_textura"])
        if not os.path.exists(_apath):
            _apath = os.path.splitext(_apath)[0] + ".jpg"
        if not os.path.exists(_apath):  # fallback p/ texturas locais versionadas (UPD-213: piso cerâmico)
            _alt = os.path.join(os.path.abspath(_FALLBACK_TEX2), m["arquivo_textura"])
            if not os.path.exists(_alt):
                _alt = os.path.splitext(_alt)[0] + ".jpg"
            if os.path.exists(_alt):
                _apath = _alt
        if os.path.exists(_apath):
            _alb_node = _img_node(nt, bsdf, _resized(_apath, tmpdir), "albedo")
    elif texdir:  # mapa generico: <material_id>[_albedo|_normal|_roughness].png/.jpg
        _mid = {"banco_tecido": "seat_fabric"}.get(m["id"], m["id"])
        _alb = _find_tex(texdir, _mid, ("_albedo.png", "_albedo.jpg", ".png", ".jpg"))
        _nor = _find_tex(texdir, m["id"], ("_normal.png", "_normal.jpg"))
        _rgh = _find_tex(texdir, m["id"], ("_roughness.png", "_roughness.jpg"))
        if _alb:
            _alb_node = _img_node(nt, bsdf, _alb, "albedo")
        if _nor:
            _img_node(nt, bsdf, _nor, "normal")
        if _rgh:
            _img_node(nt, bsdf, _rgh, "roughness")
    es = float(m.get("emissive_strength", 0.0) or 0.0)
    if es > 0 and _alb_node is not None:
        # UPD-189: emissivo sai da textura (letreiro LED: fundo preto nao emite, texto ambar emite);
        # emissivo chapado lavava o texto do letreiro/farois.
        nt.links.new(_alb_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = es
    elif es > 0:
        eh = (m.get("emissive_hex") or "#000000").lstrip("#")
        ergb = tuple((int(eh[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)
        bsdf.inputs["Emission Color"].default_value = ergb
        bsdf.inputs["Emission Strength"].default_value = es
    cache[m["id"]] = mat
    return mat


def _mesh_obj(name, verts, faces, smooth=False):
    """Malha procedural unica (primitiva deformada UPD-238) com UV simples p/ projecao de caixa."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for i, lp in enumerate(me.loops):
        v = verts[lp.vertex_index]
        uv.data[i].uv = (v[0], v[1])
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def _caixa(verts, faces, cx, cy, cz, sx, sy, sz, rot_y=0.0):
    """Adiciona um paralelepipedo (Blender: x larg, y prof, z alt) a listas de malha."""
    c, s = math.cos(rot_y), math.sin(rot_y)
    base = len(verts)
    for dx in (-sx / 2, sx / 2):
        for dy in (-sy / 2, sy / 2):
            for dz in (-sz / 2, sz / 2):
                x = dx * c + dz * s
                z = -dx * s + dz * c
                verts.append((cx + x, cy + dy, cz + z))
    # ordem dos vertices: x{d-,d+} y{d-,d+} z{d-,d+} -> indices abaixo
    faces += [(base + 0, base + 1, base + 3, base + 2), (base + 4, base + 6, base + 7, base + 5),
              (base + 0, base + 4, base + 5, base + 1), (base + 2, base + 3, base + 7, base + 6),
              (base + 0, base + 2, base + 6, base + 4), (base + 1, base + 5, base + 7, base + 3)]
    return base


def _prim_telha(name, dim, extra):
    """Placa de telhado ondulada: canais no sentido da queda + degraus de sobreposicao (relevo real)."""
    W, L = max(dim[0], 0.1), max(dim[2], 0.1)
    tw = float(extra.get("telha_larg_m", 0.38)); th = float(extra.get("telha_alt_m", 0.34))
    if LOD:  # UPD-245: grade 2x mais grossa (~1/4 dos tris da placa; textura carrega o resto)
        tw *= 2.0; th *= 2.0
    amp = float(extra.get("relevo_m", 0.035)); thick = float(extra.get("espessura_m", 0.045))
    nx = max(4, min(48, int(round(W / max(tw, 0.05))) * 3))
    nz = max(4, min(40, int(round(L / max(th, 0.05))) * 2))
    verts, faces = [], []
    for iz in range(nz + 1):
        y = -L / 2 + L * iz / nz
        frac_y = (y % th) / th if th > 0 else 0.0
        for ix in range(nx + 1):
            x = -W / 2 + W * ix / nx
            canal = (math.sin(math.pi * ((x % tw) / tw)) ** 2) * amp
            degrau = amp * 0.7 * (1.0 - frac_y)
            verts.append((x, y, canal + degrau))
    for iz in range(nz):
        for ix in range(nx):
            a = iz * (nx + 1) + ix; b = a + 1; c = a + nx + 1; d = c + 1
            faces.append((a, b, d, c))
    ob = _mesh_obj(name, verts, faces, smooth=True)
    sol = ob.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = thick
    sol.offset = -1.0
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=sol.name)
    bpy.ops.object.shade_smooth()
    return ob


def _prim_porta(name, dim, extra):
    """Folha modelada: laje + moldura (ombreiras/verga) + paineis em relevo degrau na face externa (-Y local)."""
    w, h, t = dim[0], dim[1], max(dim[2], 0.03)
    verts, faces = [], []
    _caixa(verts, faces, 0, 0.02, 0, w, t, h)  # laje recuada atras da moldura
    fd = 0.09  # profundidade da moldura
    _caixa(verts, faces, -w / 2 - 0.045, -fd / 2 + t / 2, 0, 0.09, fd, h + 0.09)
    _caixa(verts, faces, w / 2 + 0.045, -fd / 2 + t / 2, 0, 0.09, fd, h + 0.09)
    _caixa(verts, faces, 0, -fd / 2 + t / 2, h / 2 + 0.045, w + 0.27, fd, 0.09)
    estilo = str(extra.get("painel_estilo", "2paineis"))
    frente_y = -fd - 0.001
    def painel(cx, cz, pw, ph):
        _caixa(verts, faces, cx, frente_y - 0.006, cz, pw, 0.014, ph)
        _caixa(verts, faces, cx, frente_y - 0.016, cz, pw * 0.72, 0.012, ph * 0.72)
    if estilo == "garagem":
        for i in range(4):
            cz = -h / 2 + h * (i + 0.5) / 4
            _caixa(verts, faces, 0, frente_y - 0.008, cz, w * 0.92, 0.016, h / 4 * 0.82)
    elif estilo == "vidro":
        _caixa(verts, faces, 0, frente_y - 0.01, h * 0.16, w * 0.68, 0.02, h * 0.45)  # miolo recuado p/ vidro sobreposto
        painel(0, -h * 0.32, w * 0.62, h * 0.3)
    elif estilo == "lisa":
        pass
    elif estilo == "4paineis":
        for sx in (-1, 1):
            for sz in (-1, 1):
                painel(sx * w * 0.24, sz * h * 0.24, w * 0.36, h * 0.38)
    else:  # 2paineis
        painel(0, h * 0.24, w * 0.62, h * 0.36)
        painel(0, -h * 0.26, w * 0.62, h * 0.4)
    ob = _mesh_obj(name, verts, faces)
    bev = ob.modifiers.new("bev", "BEVEL")
    bev.width = 0.004; bev.segments = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return ob


def _prim_macaneta(name, dim, extra):
    """Macaneta modelada: roseta (prisma 16 lados) + pescoco + alavanca em tubo afunilado curvo (ou pomo)."""
    verts, faces = [], []
    def add_prisma_y(cy0, cy1, r, cz=0.0, cx=0.0, seg=16):
        base = len(verts)
        for yy in (cy0, cy1):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                verts.append((cx + r * math.cos(a), yy, cz + r * math.sin(a)))
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((base + i, base + j, base + seg + j, base + seg + i))
        faces.append(tuple(base + seg - 1 - i for i in range(seg)))
        faces.append(tuple(base + seg + i for i in range(seg)))
    add_prisma_y(-0.022, 0.004, 0.032)
    sgn = -1.0 if extra.get("espelhar") else 1.0
    pts = [(0.0, -0.018, 0.0), (0.0, -0.05, 0.004), (sgn * 0.035, -0.062, 0.008),
           (sgn * 0.085, -0.066, 0.002), (sgn * 0.135, -0.062, -0.008)]
    rad = [0.017, 0.016, 0.0145, 0.0125, 0.0105]
    if str(extra.get("tipo_macaneta", "alavanca")) == "pomo":
        pts = [(0.0, -0.018, 0.0), (0.0, -0.055, 0.0)]
        rad = [0.017, 0.015]
    seg = 10
    rings = []
    for (px, py, pz), rr in zip(pts, rad):
        idx = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            idx.append(len(verts))
            verts.append((px + rr * math.cos(a) * 0.6, py, pz + rr * math.sin(a)))
        rings.append(idx)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            f_ = (rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i])
            faces.append(f_[::-1] if sgn < 0 else f_)
    c1 = len(verts); verts.append(pts[0]); faces.append(tuple(reversed(rings[0]))); faces.append(rings[-1][::-1][:1] and rings[-1])
    if str(extra.get("tipo_macaneta", "alavanca")) == "pomo":
        cx, cy, cz = 0.0, -0.082, 0.0; rx, ry, rz = 0.036, 0.032, 0.029
        base = len(verts); NS, NT = 10, 8
        for iz in range(NT + 1):
            phi = math.pi * iz / NT; zz = cz + rz * math.cos(phi); rr_ = rx * math.sin(phi)
            for it in range(NS):
                th = 2 * math.pi * it / NS
                verts.append((cx + rr_ * math.cos(th), cy + ry * math.sin(phi) * math.sin(th), zz))
        for iz in range(NT):
            for it in range(NS):
                a = base + iz * NS + it; b = base + iz * NS + (it + 1) % NS
                faces.append((a, b, b + NS, a + NS))
    ob = _mesh_obj(name, verts, faces, smooth=True)
    return ob


def _prim_janela(name, dim, extra):
    """Moldura de janela modelada (malha unica de barras) por padrao de muntins."""
    w, h, dep = dim[0], dim[1], max(dim[2], 0.05)
    verts, faces = [], []
    bw = 0.075  # largura da barra da moldura
    mb = max(0.03, bw * 0.55)  # muntin
    _caixa(verts, faces, -w / 2 - bw / 2 + 0.02, 0, 0, bw, dep, h + bw * 2)
    _caixa(verts, faces, w / 2 + bw / 2 - 0.02, 0, 0, bw, dep, h + bw * 2)
    _caixa(verts, faces, 0, 0, h / 2 + bw / 2, w + bw * 2, dep, bw)
    _caixa(verts, faces, 0, -0.015, -h / 2 - bw / 2, w + bw * 2 + 0.08, dep + 0.05, bw)  # peitoril saliente
    pad = str(extra.get("padrao", "tradicional"))
    def vbar(x, z0, z1):
        _caixa(verts, faces, x, 0, (z0 + z1) / 2, mb, dep * 0.8, abs(z1 - z0))
    def hbar(z, x0, x1):
        _caixa(verts, faces, (x0 + x1) / 2, 0, z, abs(x1 - x0), dep * 0.8, mb)
    def dbar(cx, cz, leng, ang):
        _caixa(verts, faces, cx, 0, cz, leng, dep * 0.8, mb, rot_y=ang)
    if pad == "colonial":
        for fx in (-1 / 6, 1 / 6):
            vbar(w * fx, -h / 2, h / 2)
        for fz in (-1 / 6, 1 / 6):
            hbar(h * fz, -w / 2, w / 2)
    elif pad == "craftsman":
        vbar(0, -h / 2, h / 2); hbar(0, -w / 2, w / 2)
    elif pad == "prairie":
        m = 0.14
        vbar(-w / 2 + m, -h / 2 + m, h / 2 - m); vbar(w / 2 - m, -h / 2 + m, h / 2 - m)
        hbar(-h / 2 + m, -w / 2 + m, w / 2 - m); hbar(h / 2 - m, -w / 2 + m, w / 2 - m)
    elif pad == "heritage":
        vbar(0, 0, h / 2); hbar(0, -w / 2, w / 2)
    elif pad in ("plaza", "elegant"):
        hbar(h / 6, -w / 2, w / 2)
        for fx in (-1 / 6, 1 / 6):
            vbar(w * fx, h / 6, h / 2)
    elif pad == "industrial":
        for fx in (-1 / 6, 1 / 6):
            vbar(w * fx, -h / 2, h / 2)
        for fz in (-1 / 6, 1 / 6):
            hbar(h * fz, -w / 2, w / 2)
    elif pad == "victorian":
        vbar(0, -h / 2, h / 2); hbar(h / 6, -w / 2, w / 2)
        dbar(-w / 4, h / 2 - h / 12, w * 0.55, math.radians(38))
        dbar(w / 4, h / 2 - h / 12, w * 0.55, math.radians(-38))
    elif pad == "diamante":
        for cx, cz in ((0, 0), (-w / 3, h / 4), (w / 3, h / 4), (-w / 3, -h / 4), (w / 3, -h / 4)):
            L = min(w, h) * 0.34
            dbar(cx, cz, L, math.radians(45)); dbar(cx, cz, L, math.radians(-45))
    else:  # tradicional
        vbar(0, -h / 2, h / 2); hbar(h / 6, -w / 2, w / 2)
    ob = _mesh_obj(name, verts, faces)
    bev = ob.modifiers.new("bev", "BEVEL")
    bev.width = 0.003; bev.segments = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return ob


def _prim_cantoneira(name, dim):
    """Cantoneira em L extrudada (cantos de parede): perfil nos eixos x/y do Blender, altura em z."""
    a, b, t = max(dim[0], 0.05), max(dim[2], 0.05), 0.045
    hh = max(dim[1], 0.05)
    prof = [(0.0, 0.0), (a, 0.0), (a, t), (t, t), (t, b), (0.0, b)]
    verts = [(x, y, -hh / 2) for x, y in prof] + [(x, y, hh / 2) for x, y in prof]
    n = len(prof)
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return _mesh_obj(name, verts, faces)


def _revolve_into(verts, faces, profile, cx=0.0, cy=0.0, seg=18, rot_offset=0.0):
    """Adiciona superficie de revolucao (perfil r,z em Blender) a malha."""
    rings = []
    for r, zz in profile:
        idx = []
        for i in range(seg):
            a = rot_offset + 2 * math.pi * i / seg
            idx.append(len(verts))
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), zz))
        rings.append(idx)
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    return rings


def _tubo_into(verts, faces, p1, p2, r1, r2=None, seg=8):
    """Adiciona tubo afunilado entre dois pontos (malha unica)."""
    if r2 is None:
        r2 = r1
    a = Vector(p1); b = Vector(p2)
    tang = (b - a)
    if tang.length < 1e-6:
        return
    tang.normalize()
    up = Vector((0, 0, 1)) if abs(tang.z) < 0.9 else Vector((0, 1, 0))
    side = tang.cross(up).normalized()
    up2 = side.cross(tang).normalized()
    rings = []
    for c, rr in ((a, r1), (b, r2)):
        idx = []
        for i in range(seg):
            ang = 2 * math.pi * i / seg
            v = c + side * (rr * math.cos(ang)) + up2 * (rr * math.sin(ang))
            idx.append(len(verts)); verts.append(tuple(v))
        rings.append(idx)
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))


def _prim_caixa_agua(name, dim, extra):
    """Caixa d'agua de polietileno torneada: corpo canelado + borda + tampa conica nervurada."""
    R = max(dim[0] / 2, 0.05); H = max(dim[1], 0.1)
    prof = [(0.0, -0.5), (0.8, -0.5), (0.94, -0.43), (1.0, -0.32), (0.985, -0.2), (1.0, -0.08),
            (0.985, 0.04), (1.0, 0.16), (1.05, 0.24), (1.05, 0.3), (0.62, 0.42), (0.3, 0.47), (0.0, 0.49)]
    verts, faces = [], []
    _revolve_into(verts, faces, [(r * R, zz * H) for r, zz in prof], seg=22)
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_vaso(name, dim, extra):
    """Vaso torneado + terra + copa com esferas deformadas por ruido determinista."""
    import random as _rnd
    rng = _rnd.Random(int(extra.get("semente", 7)))
    R = max(dim[0] / 2, 0.05); H = max(dim[1], 0.1)
    verts, faces = [], []
    prof = [(0.0, -0.5), (0.62, -0.5), (0.78, -0.44), (0.92, -0.1), (1.0, 0.12), (1.08, 0.2), (1.02, 0.26), (0.85, 0.24), (0.8, 0.1), (0.0, 0.08)]
    _revolve_into(verts, faces, [(r * R, zz * H) for r, zz in prof], seg=16)
    pot_faces = len(faces)
    for (cx, cy, cz, rr) in ((0, 0, 0.42, 0.5), (-0.32, 0.1, 0.3, 0.42), (0.3, -0.12, 0.34, 0.46)):
        cx *= R * 2; cy *= R * 2; cz *= H; base = len(verts)
        NS, NT = 10, 7
        for iz in range(NT + 1):
            phi = math.pi * iz / NT
            for it in range(NS):
                th = 2 * math.pi * it / NS
                disp = 1.0 + rng.uniform(-0.22, 0.22)
                verts.append((cx + rr * R * 2 * math.sin(phi) * math.cos(th) * disp,
                              cy + rr * R * 2 * math.sin(phi) * math.sin(th) * disp,
                              cz + rr * H * math.cos(phi) * disp))
        for iz in range(NT):
            for it in range(NS):
                a = base + iz * NS + it; b = base + iz * NS + (it + 1) % NS
                faces.append((a, b, b + NS, a + NS))
    # vaso e folhagem em materiais distintos (malha unica apos join, UPD-240)
    n_pot = len(prof) * 16
    ob = _mesh_obj(name, verts[:n_pot], faces[:pot_faces], smooth=True)
    ob_fol = _mesh_obj(name + "_fol", verts[n_pot:], [tuple(i - n_pot for i in f) for f in faces[pot_faces:]], smooth=True)
    mat_fol = bpy.data.materials.new("mat_folhagem_vaso")
    mat_fol.use_nodes = True
    _bsdf = mat_fol.node_tree.nodes["Principled BSDF"]
    _bsdf.inputs["Base Color"].default_value = tuple((c / 255.0) ** 2.2 for c in (0x3d, 0x6b, 0x34)) + (1.0,)
    _bsdf.inputs["Roughness"].default_value = 0.9
    ob_fol.data.materials.append(mat_fol)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True); ob_fol.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    return ob


def _prim_arcond(name, dim, extra):
    """Ar-condicionado split externo: corpo biselado + ventoinha/grelha modeladas na face."""
    w, h, dep = dim[0], dim[1], dim[2]
    verts, faces = [], []
    _caixa(verts, faces, 0, 0, 0, w, dep, h)
    _caixa(verts, faces, 0, -dep / 2 - 0.008, 0, w * 0.88, 0.016, h * 0.78)
    if str(extra.get("tipo_ar", "ventoinha")) == "grade":
        for i in range(5):
            _caixa(verts, faces, 0, -dep / 2 - 0.02, -h * 0.3 + i * h * 0.15, w * 0.8, 0.012, h * 0.07)
    else:
        R = min(w, h) * 0.32; cz0 = 0.0
        seg = 20; rings = []
        for yy, rr in ((-dep / 2 - 0.01, R), (-dep / 2 - 0.035, R)):
            idx = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                idx.append(len(verts)); verts.append((rr * math.cos(a), yy, cz0 + rr * math.sin(a)))
            rings.append(idx)
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        _tubo_into(verts, faces, (0, -dep / 2 - 0.01, cz0), (0, -dep / 2 - 0.045, cz0), 0.035, 0.03, seg=10)
        for k in range(5):
            ang = k * math.pi / 2.5
            _caixa(verts, faces, math.cos(ang) * R * 0.48, -dep / 2 - 0.03, cz0 + math.sin(ang) * R * 0.48,
                   R * 0.85, 0.012, 0.045, rot_y=-ang)
    ob = _mesh_obj(name, verts, faces)
    bev = ob.modifiers.new("bev", "BEVEL"); bev.width = 0.008; bev.segments = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return ob


def _prim_poste(name, dim, extra):
    """Posto de luz: base conica + fuste afunilado + braco curvo em tubo + soquete."""
    H = max(dim[1], 0.5); arm = max(dim[0], 0.2)
    verts, faces = [], []
    prof = [(0.0, 0.0), (0.16, 0.0), (0.13, 0.06 * H / 5), (0.07, 0.16 * H / 5), (0.045, 1.0)]
    # perfil em escala real simples: usa H direto nos pontos altos
    prof = [(0.0, 0.0), (0.16, 0.0), (0.13, 0.3), (0.07, 0.8), (0.045, H)]
    _revolve_into(verts, faces, prof, seg=14)
    pts = [(0, 0, H * 0.94), (arm * 0.35, 0, H * 1.0), (arm * 0.72, 0, H * 0.995), (arm, 0, H * 0.95)]
    for a, b in zip(pts, pts[1:]):
        _tubo_into(verts, faces, a, b, 0.032, 0.024, seg=8)
    _tubo_into(verts, faces, (arm, 0, H * 0.95), (arm, 0, H * 0.90), 0.028, 0.035, seg=8)
    verts = [(x, y, z - H / 2) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_antena(name, dim, extra):
    """Antena: mastro + travessas + paineis + mini-disco."""
    H = max(dim[1], 0.5)
    verts, faces = [], []
    _tubo_into(verts, faces, (0, 0, 0), (0, 0, H), 0.035, 0.02, seg=8)
    _tubo_into(verts, faces, (0, 0, H * 0.1), (0, 0, H * 0.16), 0.09, 0.09, seg=12)
    for fz in (0.55, 0.72, 0.89):
        _caixa(verts, faces, 0, 0, H * fz, 0.85, 0.05, 0.05)
    for k, ang in enumerate((0.0, 2.1, 4.2)):
        dx, dy = 0.22 * math.cos(ang), 0.22 * math.sin(ang)
        _caixa(verts, faces, dx, dy, H * 0.82, 0.34, 0.1, H * 0.3, rot_y=0.0)
    _tubo_into(verts, faces, (0.3, 0, H * 0.62), (0.48, 0, H * 0.66), 0.025, 0.02, seg=6)
    verts = [(x, y, z - H / 2) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_torre_celular(name, dim, extra):
    """Torre de celular: 3 pernas afuniladas, diagonais, plataformas e paineis."""
    H = max(dim[1], 1.0)
    verts, faces = [], []
    angs = [math.radians(a) for a in (90, 210, 330)]
    def pt(frac_h, ang, rad):
        return (rad * math.cos(ang), rad * math.sin(ang), H * frac_h)
    base_r, top_r = H * 0.09 + 0.3, H * 0.025 + 0.1
    pts_lvl = []
    for frac, rr in ((0.0, base_r), (0.33, base_r * 0.72), (0.66, base_r * 0.45), (0.85, top_r)):
        pts_lvl.append([pt(frac, a, rr) for a in angs])
    for k in range(3):
        for a, b in zip(pts_lvl[k], pts_lvl[k + 1]):
            _tubo_into(verts, faces, a, b, 0.05, 0.04, seg=6)
        for i in range(3):
            j = (i + 1) % 3
            _tubo_into(verts, faces, pts_lvl[k][i], pts_lvl[k + 1][j], 0.022, 0.022, seg=5)
            _tubo_into(verts, faces, pts_lvl[k][j], pts_lvl[k + 1][i], 0.022, 0.022, seg=5)
    _tubo_into(verts, faces, pt(0.85, angs[0], top_r), (0, 0, H), 0.035, 0.02, seg=6)
    for frac in (0.68, 0.8):
        for a in angs:
            px, py, _ = pt(frac, a, H * 0.03 + 0.18)
            _caixa(verts, faces, px, py, H * frac, 0.3, 0.09, H * 0.11)
    verts = [(x, y, z - H / 2) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_torre_agua(name, dim, extra):
    """Torre d'agua de cobertura: 4 pernas inclinadas c/ diagonais, tanque canelado + cone, passarela e escada."""
    H = max(dim[1], 1.0); R = max(dim[0] / 2, 0.3)
    verts, faces = [], []
    tank_h = H * 0.42; leg_h = H * 0.58
    corn = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    base_pts = [(sx * R * 0.92, sy * R * 0.92, 0) for sx, sy in corn]
    top_pts = [(sx * R * 0.62, sy * R * 0.62, leg_h) for sx, sy in corn]
    mid_pts = [(sx * R * 0.78, sy * R * 0.78, leg_h * 0.5) for sx, sy in corn]
    for b, m, t in zip(base_pts, mid_pts, top_pts):
        _tubo_into(verts, faces, b, m, 0.055, 0.05, seg=6)
        _tubo_into(verts, faces, m, t, 0.05, 0.045, seg=6)
    for lvl in (mid_pts, top_pts):
        for i in range(4):
            j = (i + 1) % 4
            _tubo_into(verts, faces, lvl[i], lvl[j], 0.028, 0.028, seg=5)
            _tubo_into(verts, faces, lvl[i], top_pts[j] if lvl is mid_pts else lvl[j], 0.02, 0.02, seg=5)
    # tanque: revolve canelado + fundo conico + tampa conica
    prof = [(0.0, 0.0), (R * 0.55, 0.02), (R * 0.92, tank_h * 0.12), (R, tank_h * 0.3), (R * 0.985, tank_h * 0.45),
            (R, tank_h * 0.62), (R * 0.985, tank_h * 0.78), (R * 1.03, tank_h * 0.92), (R * 0.55, tank_h * 1.12), (0.0, tank_h * 1.18)]
    _revolve_into(verts, faces, [(r, leg_h + zz) for r, zz in prof], seg=20)
    # passarela: anel de tubos ao redor do tanque
    ring = [( (R + 0.22) * math.cos(2 * math.pi * i / 12), (R + 0.22) * math.sin(2 * math.pi * i / 12), leg_h + tank_h * 0.18) for i in range(12)]
    for i in range(12):
        _tubo_into(verts, faces, ring[i], ring[(i + 1) % 12], 0.022, 0.022, seg=5)
    # escada lateral: 2 trilhos + degraus
    sx_, sy_ = R * 0.92 + 0.12, 0
    _tubo_into(verts, faces, (sx_, -0.22, 0), (sx_ * 0.7, -0.22, leg_h), 0.025, 0.025, seg=5)
    _tubo_into(verts, faces, (sx_, 0.22, 0), (sx_ * 0.7, 0.22, leg_h), 0.025, 0.025, seg=5)
    ndeg = max(4, int(leg_h / 0.32))
    for i in range(ndeg + 1):
        f = i / ndeg
        _caixa(verts, faces, sx_ * (1 - 0.3 * f), 0, leg_h * f, 0.16, 0.5, 0.035)
    # cano central de descida
    _tubo_into(verts, faces, (0, 0, 0.1), (0, 0, leg_h + tank_h * 0.2), 0.07, 0.07, seg=8)
    verts = [(x, y, z - H * 0.54) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_gerador(name, dim, extra):
    """Grupo gerador: corpo biselado + tanque superior + escape curvo + saida de ar."""
    w, h, dep = dim[0], dim[1], dim[2]
    verts, faces = [], []
    _caixa(verts, faces, 0, 0, h * 0.32, w, dep, h * 0.64)
    _caixa(verts, faces, 0, dep / 2 - 0.01, h * 0.32, w * 0.7, 0.02, h * 0.4)
    for i in range(4):
        _caixa(verts, faces, -w * 0.28, -dep / 2 - 0.012, h * (0.16 + i * 0.11), w * 0.34, 0.014, h * 0.055)
    _tubo_into(verts, faces, (-w * 0.3, 0, h * 0.82), (w * 0.3, 0, h * 0.82), dep * 0.17, dep * 0.17, seg=12)
    _tubo_into(verts, faces, (w * 0.38, 0, h * 0.7), (w * 0.44, 0, h * 0.95), 0.035, 0.03, seg=8)
    _tubo_into(verts, faces, (w * 0.44, 0, h * 0.95), (w * 0.3, 0, h * 1.08), 0.03, 0.035, seg=8)
    for sx in (-1, 1):
        _caixa(verts, faces, sx * w * 0.38, 0, 0.05, w * 0.16, dep * 0.8, 0.1)
    ob = _mesh_obj(name, verts, faces)
    bev = ob.modifiers.new("bev", "BEVEL"); bev.width = 0.01; bev.segments = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return ob


def _prim_quadro(name, dim, extra):
    """Quadro eletrico de parede: caixa + porta emoldurada + conduites + botoeiras."""
    w, h, dep = dim[0], dim[1], dim[2]
    verts, faces = [], []
    _caixa(verts, faces, 0, 0, 0, w, dep, h)
    _caixa(verts, faces, 0, -dep / 2 - 0.008, 0, w * 0.84, 0.016, h * 0.84)
    _caixa(verts, faces, w * 0.32, -dep / 2 - 0.03, 0, 0.05, 0.05, h * 0.3)
    for dx in (-w * 0.22, 0.0, w * 0.22):
        _tubo_into(verts, faces, (dx, 0.02, h / 2), (dx, 0.02, h / 2 + 0.3), 0.022, 0.022, seg=6)
    for i in range(3):
        _tubo_into(verts, faces, (-w * 0.2 + i * w * 0.2, -dep / 2 - 0.02, h * 0.18), (-w * 0.2 + i * w * 0.2, -dep / 2 - 0.045, h * 0.18), 0.028, 0.028, seg=8)
    ob = _mesh_obj(name, verts, faces)
    bev = ob.modifiers.new("bev", "BEVEL"); bev.width = 0.006; bev.segments = 1
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=bev.name)
    return ob


def _esfera_into(verts, faces, cx, cy, cz, rx, ry, rz, seg=10, rings=7):
    base = len(verts)
    for iz in range(rings + 1):
        phi = math.pi * iz / rings
        for it in range(seg):
            th = 2 * math.pi * it / seg
            verts.append((cx + rx * math.sin(phi) * math.cos(th), cy + ry * math.sin(phi) * math.sin(th), cz + rz * math.cos(phi)))
    for iz in range(rings):
        for it in range(seg):
            a = base + iz * seg + it; b = base + iz * seg + (it + 1) % seg
            faces.append((a, b, b + seg, a + seg))


def _prim_parabolica(name, dim, extra):
    """Antena parabolica: disco revolvido raso + braco tripé + receptor + pedestal/mastro."""
    R = max(dim[0] / 2, 0.1); H = max(dim[1], 0.3)
    verts, faces = [], []
    # disco: perfil parabolico revolvido em torno de Y (apontando -Y)
    prof = []
    for i in range(6):
        f = i / 5
        prof.append((R * f, -0.18 * R * (1 - f * f)))
    rings = []
    for rr, yy in prof:
        idx = []
        for k in range(18):
            a = 2 * math.pi * k / 18
            idx.append(len(verts)); verts.append((rr * math.cos(a), yy, H * 0.62 + rr * math.sin(a)))
        rings.append(idx)
    for k in range(len(rings) - 1):
        for i in range(18):
            j = (i + 1) % 18
            faces.append((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    zz = H * 0.62
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.5
        _tubo_into(verts, faces, (R * 0.85 * math.cos(a), -0.05 * R, zz + R * 0.85 * math.sin(a)), (0, -R * 0.55, zz), 0.018, 0.014, seg=6)
    _tubo_into(verts, faces, (0, -R * 0.5, zz), (0, -R * 0.72, zz), 0.045, 0.035, seg=8)
    _tubo_into(verts, faces, (0, 0.08 * R, zz), (0, 0.1 * R, H * 0.34), 0.05, 0.04, seg=8)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.3
        _tubo_into(verts, faces, (0, 0, H * 0.3), (R * 1.15 * math.cos(a), R * 1.15 * math.sin(a), 0.02), 0.03, 0.02, seg=6)
    _caixa(verts, faces, 0, 0, 0.06, R * 0.5, R * 0.5, 0.12)
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_tubulacao(name, dim, extra):
    """Tubo industrial: troços retos/curvos por pontos + juntas esfericas + flanges + valvula com volante."""
    pts = [tuple(float(v) for v in p) for p in extra.get("pontos", [[0, 0, 0], [dim[0], 0, 0]])]
    rr = float(extra.get("raio_m", 0.07))
    verts, faces = [], []
    for a, b in zip(pts, pts[1:]):
        _tubo_into(verts, faces, a, b, rr, rr, seg=10)
        _caixa(verts, faces, a[0], a[1], a[2], rr * 0.4, rr * 0.4, rr * 0.4)  # junta discreta no vertice
    for p in pts[1:-1]:
        _esfera_into(verts, faces, p[0], p[1], p[2], rr * 1.12, rr * 1.12, rr * 1.12, seg=10, rings=7)
    # flanges: discos curtos mais largos perto das extremidades
    for a, b in ((pts[0], pts[1]), (pts[-2], pts[-1])):
        d = Vector(b) - Vector(a); d.normalize()
        c = Vector(a) + d * rr * 1.6
        _tubo_into(verts, faces, tuple(c - d * 0.035), tuple(c + d * 0.035), rr * 1.45, rr * 1.45, seg=10)
    vi = extra.get("valvula_em")
    if vi is not None and 0 <= int(vi) < len(pts):
        p = Vector(pts[int(vi)])
        _esfera_into(verts, faces, p.x, p.y, p.z, rr * 1.55, rr * 1.55, rr * 1.55, seg=12, rings=8)
        _tubo_into(verts, faces, tuple(p), tuple(p + Vector((0, 0, rr * 2.6))), rr * 0.45, rr * 0.4, seg=8)
        ring = [(p.x + rr * 1.5 * math.cos(2 * math.pi * i / 12), p.y + rr * 1.5 * math.sin(2 * math.pi * i / 12), p.z + rr * 2.6) for i in range(12)]
        for i in range(12):
            _tubo_into(verts, faces, ring[i], ring[(i + 1) % 12], rr * 0.22, rr * 0.22, seg=5)
        for k in range(3):
            a2 = k * math.pi / 3
            _tubo_into(verts, faces, tuple(p + Vector((0, 0, rr * 2.6))),
                       (p.x + rr * 1.5 * math.cos(a2), p.y + rr * 1.5 * math.sin(a2), p.z + rr * 2.6), rr * 0.16, rr * 0.16, seg=5)
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_tanque_ind(name, dim, extra):
    """Tanque industrial: corpo canelado revolvido + passarela anular + escada + bocal/tubo de topo."""
    R = max(dim[0] / 2, 0.2); H = max(dim[1], 0.4)
    verts, faces = [], []
    prof = [(0.0, 0.02), (R * 0.7, 0.02), (R * 0.97, 0.06), (R, 0.18), (R * 0.985, 0.3), (R, 0.42),
            (R * 0.985, 0.54), (R, 0.66), (R * 1.02, 0.8), (R * 0.98, 0.88), (R * 0.4, 0.97), (0.0, 1.0)]
    _revolve_into(verts, faces, [(r, zz * H) for r, zz in prof], seg=20)
    # passarela anular no topo do corpo + guarda-corpo em tubo
    for yy, rr_ in ((H * 0.8, R + 0.22), (H * 0.8 + 0.32, R + 0.22)):
        ring = [((rr_) * math.cos(2 * math.pi * i / 16), (rr_) * math.sin(2 * math.pi * i / 16), yy) for i in range(16)]
        for i in range(16):
            _tubo_into(verts, faces, ring[i], ring[(i + 1) % 16], 0.022, 0.022, seg=5)
    for i in range(8):
        a = 2 * math.pi * i / 8
        _tubo_into(verts, faces, ((R + 0.22) * math.cos(a), (R + 0.22) * math.sin(a), H * 0.8),
                   ((R + 0.22) * math.cos(a), (R + 0.22) * math.sin(a), H * 0.8 + 0.32), 0.018, 0.018, seg=5)
    # escada lateral simples ate a passarela
    for sx in (-0.2, 0.2):
        _tubo_into(verts, faces, (R + 0.24, sx, 0), (R + 0.24, sx, H * 0.8), 0.022, 0.022, seg=5)
    nd = max(4, int(H * 0.8 / 0.3))
    for i in range(nd + 1):
        _caixa(verts, faces, R + 0.24, 0, H * 0.8 * i / nd, 0.05, 0.44, 0.03)
    # bocal de entrada no topo + tubo de descida lateral
    _tubo_into(verts, faces, (0, 0, H * 0.97), (0, 0, H * 1.06), R * 0.18, R * 0.18, seg=10)
    _tubo_into(verts, faces, (R * 0.9, 0, H * 0.55), (R + 0.35, 0, H * 0.55), 0.06, 0.06, seg=8)
    _tubo_into(verts, faces, (R + 0.35, 0, H * 0.55), (R + 0.35, 0, 0.12), 0.06, 0.06, seg=8)
    verts = [(x, y, z - H / 2) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_escada_gaiola(name, dim, extra):
    """Escada vertical com gaiola de protecao: montantes + degraus + aros + tirantes."""
    H = max(dim[1], 0.5); W = max(dim[0], 0.3)
    verts, faces = [], []
    for sx in (-W / 2, W / 2):
        _tubo_into(verts, faces, (sx, 0, 0), (sx, 0, H), 0.028, 0.028, seg=6)
    nd = max(4, int(H / 0.3))
    for i in range(nd + 1):
        _caixa(verts, faces, 0, 0, H * i / nd, W, 0.05, 0.035)
    # aros da gaiola a partir de 2,2 m: semicirculo em tubo (pontos no plano horizontal)
    yy = 0.42
    z = 2.2
    while z < H:
        pts = []
        for k in range(7):
            a = math.pi * k / 6
            pts.append((-(W / 2 + 0.3) * math.cos(a), yy * math.sin(a), z))
        for a_, b_ in zip(pts, pts[1:]):
            _tubo_into(verts, faces, a_, b_, 0.02, 0.02, seg=5)
        z += 0.85
    for sx in (-1, 1):
        _tubo_into(verts, faces, (sx * (W / 2 + 0.3), 0, 2.2), (sx * (W / 2 + 0.3), 0, H), 0.018, 0.018, seg=5)
    verts = [(x, y, z - H / 2) for x, y, z in verts]
    return _mesh_obj(name, verts, faces, smooth=True)


def _prim_grade(name, dim, extra):
    """Grade/portao modelado: montantes + trilhos + padrao (verticais/losango/oval simplificado)."""
    L = max(dim[0], 0.2); H = max(dim[1], 0.3)
    verts, faces = [], []
    pad = str(extra.get("padrao", "verticais"))
    for fx in (-L / 2, L / 2):
        _caixa(verts, faces, fx, 0, H / 2, 0.07, 0.07, H)
    _caixa(verts, faces, 0, 0, H - 0.045, L, 0.06, 0.09)
    _caixa(verts, faces, 0, 0, 0.14, L, 0.06, 0.09)
    n = max(3, int(L / 0.28))
    if pad == "losango":
        for i in range(n):
            cx = -L / 2 + L * (i + 0.5) / n
            _caixa(verts, faces, cx, 0, H * 0.52, 0.045, 0.05, H * 0.62, rot_y=math.radians(38))
            _caixa(verts, faces, cx, 0, H * 0.52, 0.045, 0.05, H * 0.62, rot_y=math.radians(-38))
    elif pad == "oval":
        for i in range(n):
            cx = -L / 2 + L * (i + 0.5) / n
            for a_, b_ in [((cx - 0.09, 0, H * 0.3), (cx - 0.09, 0, H * 0.72)), ((cx + 0.09, 0, H * 0.3), (cx + 0.09, 0, H * 0.72)),
                           ((cx - 0.09, 0, H * 0.72), (cx, 0, H * 0.82)), ((cx, 0, H * 0.82), (cx + 0.09, 0, H * 0.72)),
                           ((cx + 0.09, 0, H * 0.3), (cx, 0, H * 0.2)), ((cx, 0, H * 0.2), (cx - 0.09, 0, H * 0.3))]:
                _tubo_into(verts, faces, a_, b_, 0.018, 0.018, seg=5)
    else:
        for i in range(n + 1):
            cx = -L / 2 + L * i / n
            _caixa(verts, faces, cx, 0, H / 2, 0.045, 0.05, H)
    return _mesh_obj(name, verts, faces, smooth=True)


def _place(obj, peca):
    pos = peca["posicao_m"]
    rot = peca.get("rotacao_deg") or [0, 0, 0]
    obj.location = (float(pos[0]), -float(pos[2]), float(pos[1]))
    obj.rotation_euler = (math.radians(float(rot[0])), math.radians(-float(rot[2])),
                          math.radians(float(rot[1])))


def build(schema_path, out_glb, render_png, texdir=None, decaldir=None, lod=False):
    global LOD
    LOD = bool(lod)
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
            # UPD-245 LOD: caixa pequena (dentilho/barra de janela) sem bevel —
            # o chanfro e invisivel nessa escala e custava ~96 tris/peca.
            if not (LOD and min(dim) < 0.22):
                bev = ob.modifiers.new("bev", "BEVEL")
                bev.width = max(0.002, min(0.02, min(dim) * 0.18))
                bev.segments = 1 if LOD else 2
                bpy.context.view_layer.objects.active = ob
                bpy.ops.object.modifier_apply(modifier=bev.name)
            # tile_m: UV por projecao de caixa aplicado apos a primitiva (bloco unico abaixo).
        elif tipo == "cylinder":
            bpy.ops.mesh.primitive_cylinder_add(vertices=10 if LOD else 20, radius=dim[0] / 2, depth=dim[1])
            ob = bpy.context.active_object
        elif tipo == "cone":
            bpy.ops.mesh.primitive_cone_add(vertices=10 if LOD else 20, radius1=dim[0] / 2, radius2=0.0, depth=dim[1])
            ob = bpy.context.active_object
        elif tipo == "sphere":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12 if LOD else 20, ring_count=8 if LOD else 12, radius=0.5)
            ob = bpy.context.active_object
            ob.scale = (dim[0], dim[2], dim[1])
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        elif tipo in ("torus", "arch"):
            if tipo == "arch":
                print(f"[build] AVISO {name}: 'arch' v1 vira torus completo (meio-arco na v2)")
            tube = max(0.01, dim[1])
            bpy.ops.mesh.primitive_torus_add(major_radius=max(0.01, (dim[0] - tube) / 2),
                                             minor_radius=tube / 2, major_segments=16 if LOD else 28, minor_segments=8 if LOD else 12)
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
        elif tipo == "telha_modelada":  # UPD-238: placa ondulada com canais + degraus de telha
            ob = _prim_telha(name, dim, peca)
        elif tipo == "porta_modelada":  # UPD-238: folha + moldura + paineis em relevo (malha unica)
            ob = _prim_porta(name, dim, peca)
        elif tipo == "macaneta_modelada":  # UPD-238: roseta + tubo afunilado curvo / pomo trabalhado
            ob = _prim_macaneta(name, dim, peca)
        elif tipo == "janela_modelada":  # UPD-238: moldura + peitoril + muntins por padrao
            ob = _prim_janela(name, dim, peca)
        elif tipo == "cantoneira":  # UPD-238: perfil em L p/ cantos de parede
            ob = _prim_cantoneira(name, dim)
        elif tipo == "caixa_agua_modelada":  # UPD-239: tanque torneado canelado + tampa
            ob = _prim_caixa_agua(name, dim, peca)
        elif tipo == "vaso_planta":  # UPD-239: vaso torneado + copa deformada
            ob = _prim_vaso(name, dim, peca)
        elif tipo == "ar_condicionado":  # UPD-239: corpo + ventoinha/grelha modeladas
            ob = _prim_arcond(name, dim, peca)
        elif tipo == "poste_luz":  # UPD-239: fuste afunilado + braco curvo em tubo
            ob = _prim_poste(name, dim, peca)
        elif tipo == "antena_modelada":  # UPD-239: mastro + travessas + paineis
            ob = _prim_antena(name, dim, peca)
        elif tipo == "torre_celular":  # UPD-239: trelica de 3 pernas c/ diagonais e paineis
            ob = _prim_torre_celular(name, dim, peca)
        elif tipo == "torre_agua":  # UPD-239: torre d'agua metalica completa
            ob = _prim_torre_agua(name, dim, peca)
        elif tipo == "gerador":  # UPD-239: grupo gerador (corpo + tanque + escape)
            ob = _prim_gerador(name, dim, peca)
        elif tipo == "quadro_eletrico":  # UPD-239: quadro de parede c/ conduites e botoeiras
            ob = _prim_quadro(name, dim, peca)
        elif tipo == "antena_parabolica":  # UPD-240: disco revolvido + tripé de alimentacao + pedestal
            ob = _prim_parabolica(name, dim, peca)
        elif tipo == "tubulacao":  # UPD-240: tubos por pontos c/ juntas, flanges e valvula
            ob = _prim_tubulacao(name, dim, peca)
        elif tipo == "tanque_industrial":  # UPD-240: tanque canelado c/ passarela, escada e tubo lateral
            ob = _prim_tanque_ind(name, dim, peca)
        elif tipo == "escada_gaiola":  # UPD-240: escada vertical com gaiola de protecao
            ob = _prim_escada_gaiola(name, dim, peca)
        elif tipo == "grade_modelada":  # UPD-240: grade/portao por padrao (verticais/losango/oval)
            ob = _prim_grade(name, dim, peca)
        else:  # extrude e afins
            print(f"[build] AVISO {name}: primitiva '{tipo}' v1 vira box")
            bpy.ops.mesh.primitive_cube_add(size=2.0)
            ob = bpy.context.active_object
            ob.scale = (dim[0] / 2, dim[2] / 2, dim[1] / 2)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        # UPD-218: UV por PROJECAO DE CAIXA (posicao local em metros / tile_m) pelo eixo dominante
        # da normal — densidade constante em metros em todas as faces (bevels e cilindros inclusive),
        # sem depender do layout UV da primitiva (era a fonte das distorcoes/fiadas em pe).
        # Equivale baked ao world-triplanar da doc Godot 4.8 (uv1_scale = 1/tile) por peca.
        _tm = float((mats.get(peca.get("material_id")) or {}).get("tile_m") or 0)
        if _tm > 0 and ob.data.uv_layers.active:
            _uv = ob.data.uv_layers.active.data
            _verts = ob.data.vertices
            for _poly in ob.data.polygons:
                _ax = max(range(3), key=lambda i: abs(_poly.normal[i]))
                for _li in _poly.loop_indices:
                    _co = _verts[ob.data.loops[_li].vertex_index].co
                    if _ax == 2:    # topo/base: u=X schema, v=Z schema (Blender Y)
                        _uv[_li].uv = (_co.x / _tm, _co.y / _tm)
                    elif _ax == 0:  # laterais schema +-X: u=Z schema (Blender Y), v=altura (Blender Z)
                        _uv[_li].uv = (_co.y / _tm, _co.z / _tm)
                    else:           # frente/tras: u=X schema, v=altura
                        _uv[_li].uv = (_co.x / _tm, _co.z / _tm)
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
            fn = DECAL_FILES.get(dec["id"]) or next(
                (v for kk, v in DECAL_FILES.items() if dec["id"].endswith("_" + kk)), None)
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
            _em = float(dec.get("emissivo") or 0.0)  # UPD-189: decal LED emite a propria textura (texto)
            if _em > 0:
                nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = _em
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
    _s, _o, _r, _t, _d, _lod = _args()
    build(_s, _o, _r, _t, _d, lod=_lod)
