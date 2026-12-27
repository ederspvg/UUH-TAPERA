#!/usr/bin/env python3
"""GF5 piloto: prepara UMA celula de 50 m do Sudoeste (UPD-242).

Seleciona os lotes CENARIO da prancha na celula (cx, cy) da grade de 50 m do
CityStreamer, gera os schemas (mesmo pipeline gen_planta->gen_construcao_v3
das amostras, deterministico por seed do lote), calcula a base de frente do
lote (mesma selecao de aresta do frame_do_lote) e grava manifesto.json com
posicao no mundo Godot (cidade - 2500) + yaw derivado da frente.

Uso:
  python tools/gen_gf5_celula.py 11 50 [--bake]
Saida: data/gf5/cell_<cx>_<cy>/ {schemas/*.json, glb/*.glb (com --bake), manifesto.json}
Lotes heroi/especial_revisar/vazio da celula sao listados no manifesto como
'fora_do_piloto' (heroi = GF3b; especial = casca provisoria existente).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from gen_casa_cenario import _canon_poly  # noqa: E402
from gen_construcao_v3 import gerar as gerar_schema  # noqa: E402


def frente_basis(rec):
    """(u, v) do retangulo minimo do lote original; v = normal da frente (p/ rua).

    Replica a selecao de aresta de frame_do_lote (gen_casa_cenario), expondo a
    base que o gerador descarta — necessaria p/ assentar o GLB no mundo.
    """
    from shapely.geometry import Polygon

    peg = _canon_poly(rec["lote_id"]) or rec["pegada_m"]
    cx, cy = rec["centroide"]
    fx, fy = rec["frente_rua_ponto"]
    rect = Polygon(peg).minimum_rotated_rectangle
    pts = list(rect.exterior.coords)
    melhor = None
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1e-6:
            continue
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        vx, vy = -uy, ux
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if (mx - cx) * vx + (my - cy) * vy < 0:
            vx, vy = -vx, -vy
        score = -math.hypot(mx - fx, my - fy)
        if melhor is None or score > melhor[0]:
            melhor = (score, ux, uy, vx, vy)
    _s, ux, uy, vx, vy = melhor
    return [round(ux, 6), round(uy, 6)], [round(vx, 6), round(vy, 6)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cx", type=int)
    ap.add_argument("cy", type=int)
    ap.add_argument("--bake", action="store_true")
    ap.add_argument("--lod", action="store_true", help="bake LOD seletivo do builder (UPD-245)")
    ap.add_argument("--out-root", default=os.path.join(ROOT, "data", "gf5"))
    a = ap.parse_args()

    t0 = time.time()
    prancha = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))
    cel = [r for r in prancha["lotes"]
           if int(r["centroide"][0] // 50) == a.cx and int(r["centroide"][1] // 50) == a.cy]
    # UPD-274: predio_residencial especial_revisar entra como cenario (mesma
    # seed) — sem isso o trecho de teste nao tem NENHUM predio (reclamacao do
    # Mestre); os demais especial/heroi seguem fora do piloto GF5.
    def _dentro(r):
        return r["modo"] == "cenario" or (r["tipo_lote"] == "predio_residencial" and r["modo"] == "especial_revisar")

    dentro = [r for r in cel if _dentro(r)]
    fora = [{"lote_id": r["lote_id"], "tipo_lote": r["tipo_lote"], "modo": r["modo"]}
            for r in cel if not _dentro(r)]
    if not dentro:
        raise SystemExit(f"celula ({a.cx},{a.cy}) sem lotes cenario")

    out = os.path.join(a.out_root, f"cell_{a.cx:02d}_{a.cy:02d}")
    os.makedirs(os.path.join(out, "schemas"), exist_ok=True)
    if a.bake:
        os.makedirs(os.path.join(out, "glb"), exist_ok=True)

    lotes = []
    for rec in dentro:
        schema = gerar_schema(rec)
        rel_schema = f"schemas/{schema['modelo_id']}.json"
        with open(os.path.join(out, rel_schema), "w", encoding="utf-8") as f:
            json.dump(schema, f, ensure_ascii=False, indent=2)
        u, v = frente_basis(rec)
        yaw = math.degrees(math.atan2(v[0], v[1]))
        item = {
            "lote_id": rec["lote_id"], "tipo_lote": rec["tipo_lote"],
            "perfil_estilo": rec["perfil_estilo"], "condicao": rec["condicao"],
            "centroide_m": rec["centroide"],
            "mundo_godot": [rec["centroide"][0] - 2500.0, 0.0, rec["centroide"][1] - 2500.0],
            "frente_basis": {"u": u, "v": v}, "yaw_deg_formula": round(yaw, 3),
            "schema": rel_schema, "glb": f"glb/{schema['modelo_id']}.glb",
            "pecas": len(schema["pecas"]), "tris": None, "lod": bool(a.lod),
        }
        lotes.append(item)
        print(f"schema lote {rec['lote_id']} ({rec['tipo_lote']}/{rec['perfil_estilo']}) pecas={item['pecas']} yaw={yaw:.1f}", flush=True)

    if a.bake:
        for item, rec in zip(lotes, dentro):
            s = os.path.join(out, item["schema"]); g = os.path.join(out, item["glb"])
            cmd = [sys.executable, os.path.join(ROOT, "tools/goblin_scene_3d/cli.py"),
                   "build", s, g, "--textures", "assets/textures"]
            if a.lod:
                cmd += ["--lod"]
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
            ok = [l for l in (r.stdout + r.stderr).splitlines() if "GLB=" in l]
            if ok:
                for tok in ok[0].split():
                    if tok.startswith("tris="):
                        item["tris"] = int(tok.split("=")[1])
                print("bake", item["lote_id"], "tris=", item["tris"], flush=True)
            else:
                print("FALHA bake lote", item["lote_id"], (r.stdout + r.stderr)[-500:], flush=True)

    man = {
        "celula": [a.cx, a.cy], "celula_m": 50,
        "lotes": lotes, "fora_do_piloto": fora,
        "tempo_s": round(time.time() - t0, 1),
        "nota": "Piloto GF5 (UPD-242). yaw_deg_formula=atan2(vx,vy): SENTIDO a conferir no render top (frentes p/ rua).",
    }
    with open(os.path.join(out, "manifesto.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=2)
    print(f"MANIFESTO {out} lotes={len(lotes)} fora={len(fora)} tempo={man['tempo_s']}s")


if __name__ == "__main__":
    main()
