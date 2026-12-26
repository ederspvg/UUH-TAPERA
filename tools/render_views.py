#!/usr/bin/env python3
"""Render de 6 vistas de um GLB (frente, direita, esquerda, fundos, cima, perspectiva) — UPD-230/231.

Padrao de entrega de toda construcao GF (regra do Mestre): prints ortograficos
frente/direita/esquerda/fundos/cima + 1 perspectiva 3D. Sol reposicionado por
vista (nunca preto por contra-luz). Convencao: frente = +Z do Godot (-Y no Blender).
Uso: blender -b --python tools/render_views.py -- <modelo.glb> <dir_saida>
"""
import math, os, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
glb, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for ob in bpy.data.objects:
    if ob.type == "MESH":
        for v in ob.data.vertices:
            w = ob.matrix_world @ v.co
            mins.x = min(mins.x, w.x); mins.y = min(mins.y, w.y); mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x); maxs.y = max(maxs.y, w.y); maxs.z = max(maxs.z, w.z)
center = (mins + maxs) / 2
size = maxs - mins
print(f"BBOX center={tuple(center)} size={tuple(size)}")
world = bpy.data.worlds.new("w"); bpy.context.scene.world = world
world.use_nodes = True
_bg = world.node_tree.nodes["Background"]
_bg.inputs[0].default_value = (0.45, 0.45, 0.45, 1.0)
_bg.inputs[1].default_value = 1.2
sun_data = bpy.data.lights.new("sun", "SUN"); sun_data.energy = 3.0
sun = bpy.data.objects.new("sun", sun_data); bpy.context.collection.objects.link(sun)
cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam)
bpy.context.scene.camera = cam
bpy.context.scene.render.engine = "BLENDER_EEVEE"
bpy.context.scene.render.resolution_x = 1000
bpy.context.scene.render.resolution_y = 750
D = max(size) * 2.5 + 5
views = {  # nome -> direcao da camera a partir do centro (coords Blender)
    "frente": Vector((0, -1, 0.25)),
    "direita": Vector((1, 0, 0.25)),
    "esquerda": Vector((-1, 0, 0.25)),
    "fundos": Vector((0, 1, 0.25)),
    "cima": Vector((0, 0, 1)),
    "perspectiva": Vector((0.95, -1.0, 0.6)),
}
for nome, dirv in views.items():
    dirv = dirv.normalized()
    cam.location = center + dirv * D
    quat = (center - cam.location).to_track_quat("-Z", "Y")
    cam.rotation_euler = quat.to_euler()
    # sol acompanhando a camera: nenhuma face fica preta por contra-luz (UPD-231)
    sun.location = center + dirv * 40
    sun.rotation_euler = quat.to_euler()
    if nome == "perspectiva":
        cam_data.type = "PERSP"; cam_data.lens = 35
    else:
        cam_data.type = "ORTHO"
        # orto considera altura + profundidade projetada pela inclinacao (nada corta no frame)
        if nome == "cima":
            cam_data.ortho_scale = max(size.x, size.y) * 1.3
        elif nome in ("direita", "esquerda"):
            cam_data.ortho_scale = max(size.y, (size.z + size.x * 0.35) * 1.35) * 1.3
        else:
            cam_data.ortho_scale = max(size.x, (size.z + size.y * 0.35) * 1.35) * 1.3
    bpy.context.scene.render.filepath = os.path.join(outdir, f"view_{nome}.png")
    bpy.ops.render.render(write_still=True)
    print("view ok:", nome)
print("VIEWS DONE")
