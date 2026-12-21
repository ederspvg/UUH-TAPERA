#!/usr/bin/env python3
"""
tools/apply_idle_bvh.py — aplica o Idle real (BVH CC0) na Clara FBX existente.

Uso (Blender headless, a partir da raiz do repo):
  blender -b --python-exit-code 1 -P tools/apply_idle_bvh.py

O que faz:
  1. Importa assets/models/characters/clara_lopez.fbx (malha+rig+acoes atuais).
  2. Amostra TODAS as acoes importadas quadro a quadro e as re-grava em acoes
     legadas novas (as acoes importadas do FBX usam slots do Blender 5.x e o
     bake via NLA as colapsaria em pose constante — provado por sonda).
  3. Retargetiza assets/animations/mh_system_poses/idle1.bvh (CC0) p/ o rig
     via gen_characters._idle_bvh_frames e grava como a nova acao Idle.
  4. Re-exporta o FBX com as mesmas configuracoes do gen_characters.export_fbx.
Backup do FBX original: git (arquivo versionado) — restaure com git checkout se preciso.
"""
import math
import os
import sys

import bpy
from mathutils import Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_characters as gen  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBX_PATH = os.path.join(ROOT, "assets", "models", "characters", "clara_lopez.fbx")
CANON = ["Walk", "Run", "Crouch", "Aim_Flashlight", "Inspect", "Injured_Limp", "Attack"]


def sample_action(arm, act, hips_name):
    ad = arm.animation_data
    ad.action = act
    try:
        if hasattr(ad, "action_slot") and act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    frames = []
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        rot = {}
        for pb in arm.pose.bones:
            if pb.rotation_mode == 'QUATERNION':
                rot[pb.name] = pb.rotation_quaternion.copy()
            else:
                rot[pb.name] = pb.rotation_euler.to_quaternion()
        loc = arm.pose.bones[hips_name].location.copy() if hips_name in arm.pose.bones else None
        frames.append((rot, loc))
    return frames


def write_action(arm, name, frames, hips_name):
    act = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = act
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    for i, (rot, loc) in enumerate(frames):
        f = i + 1
        for pb in arm.pose.bones:
            pb.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
            if pb.name in rot:
                pb.rotation_euler = rot[pb.name].to_euler('XYZ')
            pb.keyframe_insert(data_path="rotation_euler", frame=f)
            if pb.name == hips_name and loc is not None:
                pb.location = loc
                pb.keyframe_insert(data_path="location", frame=f)
    arm.animation_data.action = None
    return act


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=FBX_PATH, axis_forward='-Z', axis_up='Y')
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm is None:
        raise RuntimeError("Armature nao encontrada no FBX importado")
    print(f"[APPLY-IDLE] armature={arm.name} bones={len(arm.pose.bones)}")
    hips = gen.resolve_bone(arm, ("pelvis", "Hips", "root"))

    # 1) amostra as acoes canonicas importadas antes de apagar qualquer coisa
    src_by_canon = {}
    for a in list(bpy.data.actions):
        canon = a.name.split("|")[-1]
        if canon in CANON and canon not in src_by_canon:
            src_by_canon[canon] = a
    print(f"[APPLY-IDLE] canonicas encontradas: {sorted(src_by_canon)}")
    sampled = {}
    for canon, act in src_by_canon.items():
        sampled[canon] = sample_action(arm, act, hips)
        # sanidade: rotacao maxima vs frame inicial ao longo de TODOS os frames
        # (loop: primeiro==ultimo por design; o meio do ciclo e quem se move)
        f0 = sampled[canon][0][0]
        maxd = 0.0
        for rot_f, _loc in sampled[canon]:
            for bn, q in rot_f.items():
                if bn in f0:
                    d = min(1.0, abs(q.dot(f0[bn])))
                    maxd = max(maxd, math.degrees(2.0 * math.acos(d)))
        print(f"[APPLY-IDLE] sample {canon}: {len(sampled[canon])} frames, rotMax={maxd:.1f} graus")

    # 2) idle BVH retargetizado (rig importado)
    idle_frames = gen._idle_bvh_frames(arm, hips)
    if not idle_frames:
        raise RuntimeError("Retarget do BVH falhou (sem frames) — FBX nao alterado")

    # 3) apaga todas as acoes e re-grava legadas (Idle novo + amostras)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    idle_rot_frames = []
    for rot_map_deg, hz in idle_frames:
        rot_q = {}
        for bn, (rx, ry, rz) in rot_map_deg.items():
            e = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ')
            rot_q[bn] = e.to_quaternion()
        idle_rot_frames.append((rot_q, hz))
    # hips location: hz e offset Z; write_action aplica como location do hips
    def hz_loc(hz):
        from mathutils import Vector
        return Vector((0.0, 0.0, hz))
    idle_as_samples = [(rot, hz_loc(hz)) for rot, hz in idle_rot_frames]
    write_action(arm, "Idle", idle_as_samples, hips)
    for canon in CANON:
        if canon in sampled:
            write_action(arm, canon, sampled[canon], hips)
    bpy.ops.object.mode_set(mode='OBJECT')

    # 4) NLA strips nomeados (nomes de clipe no Godot = nomes das strips)
    arm.animation_data.action = None
    for a in list(bpy.data.actions):
        track = arm.animation_data.nla_tracks.new()
        track.name = a.name
        strip = track.strips.new(a.name, 1, a)
        strip.name = a.name
    print(f"[APPLY-IDLE] actions finais: {sorted(a.name for a in bpy.data.actions)}")

    gen.export_fbx(FBX_PATH)
    print("[APPLY-IDLE DONE]")


if __name__ == "__main__":
    main()
