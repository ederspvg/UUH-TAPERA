#!/usr/bin/env python3
"""
tools/make_godot_material.py — gera .tres StandardMaterial3D p/ Godot 4 (UPD-088).

Uso como CLI:
  python tools/make_godot_material.py --albedo res://assets/textures/foo_albedo.png \
      --normal res://assets/textures/foo_normal.png --roughness res://assets/textures/foo_roughness.png \
      --out res://assets/materials/foo.tres --roughness-scalar 0.85 --metallic 0.0
Uso como biblioteca:
  from make_godot_material import write_material
  write_material("foo", "res://assets/textures/foo_albedo.png", out_path="res://assets/materials/foo.tres")

Caminhos aceitos com res:// ou caminho de disco relativo a raiz do projeto (converte p/ res://).
Nunca le/escreve segredos — so texto de recurso .tres.
"""
import argparse
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def to_res(path: str) -> str:
    p = path.replace("\\", "/")
    if p.startswith("res://"):
        return p
    if os.path.isabs(path):
        p = os.path.relpath(path, ROOT).replace("\\", "/")
    return "res://" + p.lstrip("./")


def write_material(name: str, albedo: str, normal: str | None = None, roughness: str | None = None,
                   out_path: str | None = None, roughness_scalar: float = 0.85,
                   metallic: float = 0.0, uv1_scale: float = 1.0) -> str:
    if out_path is None:
        out_path = f"assets/materials/{name}.tres"
    res_out = to_res(out_path)
    disk_out = out_path if os.path.isabs(out_path) else os.path.join(ROOT, out_path.replace("res://", ""))
    lines = ['[gd_resource type="StandardMaterial3D" format=3]', ""]
    next_id = 1
    ids: dict[str, str] = {}
    for label, tex in (("albedo", albedo), ("normal", normal), ("roughness", roughness)):
        if tex:
            rid = f"{next_id}_{label}"
            next_id += 1
            ids[label] = rid
            lines.append(f'[ext_resource type="Texture2D" path="{to_res(tex)}" id="{rid}"]')
    lines.append("")
    lines.append("[resource]")
    lines.append("resource_name = \"%s\"" % name)
    if "albedo" in ids:
        lines.append(f'albedo_texture = ExtResource("{ids["albedo"]}")')
    if "normal" in ids:
        lines.append(f'normal_enabled = true')
        lines.append(f'normal_texture = ExtResource("{ids["normal"]}")')
    if "roughness" in ids:
        lines.append(f'roughness_texture = ExtResource("{ids["roughness"]}")')
    if roughness_scalar != 0.85:
        lines.append(f"roughness = {roughness_scalar}")
    if metallic != 0.0:
        lines.append(f"metallic = {metallic}")
    if uv1_scale != 1.0:
        lines.append(f"uv1_scale = Vector3({uv1_scale}, {uv1_scale}, {uv1_scale})")
    os.makedirs(os.path.dirname(disk_out) or ".", exist_ok=True)
    with open(disk_out, "w", encoding="utf-8", newline="\n") as fp:
        fp.write("\n".join(lines) + "\n")
    return res_out


def main() -> None:
    ap = argparse.ArgumentParser(description="Gerar .tres StandardMaterial3D")
    ap.add_argument("--name", type=str, required=True)
    ap.add_argument("--albedo", type=str, required=True)
    ap.add_argument("--normal", type=str, default=None)
    ap.add_argument("--roughness", type=str, default=None)
    ap.add_argument("--out", type=str, default=None)
    ap.add_argument("--roughness-scalar", type=float, default=0.85)
    ap.add_argument("--metallic", type=float, default=0.0)
    ap.add_argument("--uv1-scale", type=float, default=1.0)
    args = ap.parse_args()
    written = write_material(args.name, args.albedo, normal=args.normal, roughness=args.roughness,
                             out_path=args.out, roughness_scalar=args.roughness_scalar,
                             metallic=args.metallic, uv1_scale=args.uv1_scale)
    print(f"[GODOT MAT OK] {written}")


if __name__ == "__main__":
    main()
