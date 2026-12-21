#!/usr/bin/env python3
"""
tools/convert_glb_to_fbx.py — converte GLB do Studio p/ FBX do projeto (rig+clipes preservados).

Uso (Blender headless, da raiz do repo):
  blender -b --python-exit-code 1 -P tools/convert_glb_to_fbx.py -- --glb <path> --fbx <path>

Amostra todas as acoes importadas quadro a quadro e re-grava como actions legadas
(as importadas com slots do Blender 5.x colapsam no bake NLA — ver apply_idle_bvh.py),
depois exporta com gen_characters.export_fbx (mesmas settings dos personagens).
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_characters as gen  # noqa: E402
import apply_idle_bvh as app  # noqa: E402


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:]
    glb_path = argv[argv.index("--glb") + 1]
    fbx_path = argv[argv.index("--fbx") + 1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb_path))
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm is None:
        raise RuntimeError("Armature nao encontrada no GLB")
    # UPD-077: os GLBs do Studio trazem uma Icosphere-helper (~2 m) que vira cupula
    # no cha embutida no FBX exportado (medido por AABB global no Godot) — remover.
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and "icosphere" in o.name.lower():
            print(f"[GLB2FBX] removendo helper: {o.name}")
            bpy.data.objects.remove(o, do_unlink=True)
    print(f"[GLB2FBX] armature={arm.name} bones={len(arm.pose.bones)} actions={len(bpy.data.actions)}")
    hips = gen.resolve_bone(arm, ("pelvis", "Hips", "root"))
    print(f"[GLB2FBX] hips={hips}")

    sampled = {}
    for a in list(bpy.data.actions):
        if a.name in sampled:
            continue
        sampled[a.name] = app.sample_action(arm, a, hips)
        print(f"[GLB2FBX] sample {a.name}: {len(sampled[a.name])} frames")

    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    for name, frames in sampled.items():
        app.write_action(arm, name, frames, hips)
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data.action = None
    for a in list(bpy.data.actions):
        track = arm.animation_data.nla_tracks.new()
        track.name = a.name
        strip = track.strips.new(a.name, 1, a)
        strip.name = a.name
    print(f"[GLB2FBX] actions finais: {sorted(a.name for a in bpy.data.actions)}")
    gen.export_fbx(os.path.abspath(fbx_path))
    print("[GLB2FBX DONE]")


if __name__ == "__main__":
    main()
