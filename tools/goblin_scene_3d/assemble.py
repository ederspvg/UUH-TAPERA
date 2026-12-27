#!/usr/bin/env python3
"""
GOBLIN-SCENE-3D — montador de kits (UPD-184).

Le os schemas de KIT (kits/<kit>.json) + a montagem (kits/montagem_*.json com
posicoes: translacao + yaw, ou grade repetir x/z) e funde tudo num schema so
(pecas com prefixo por instancia, pais/encaixes/decals remapeados, materiais
deduplicados). Deterministico, zero tokens. O schema fundido e o que o
build_glb.py consome — kits sao reutilizaveis em outros modelos.

Uso:
    python tools/goblin_scene_3d/assemble.py kits/onibus_t2/montagem_onibus_t2.json <saida.json>
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def _yaw(v, deg):
    t = math.radians(deg)
    return [v[0] * math.cos(t) + v[2] * math.sin(t), v[1], -v[0] * math.sin(t) + v[2] * math.cos(t)]


def _transform(p, prefixo, trans, yaw):
    q = copy.deepcopy(p)
    orig = p["id"]
    q["id"] = prefixo + orig
    if p.get("parent_id"):
        q["parent_id"] = prefixo + p["parent_id"]
    if p.get("encaixe") and p["encaixe"].get("alvo_id"):
        q["encaixe"]["alvo_id"] = prefixo + p["encaixe"]["alvo_id"]
    rp = _yaw(p["posicao_m"], yaw)
    q["posicao_m"] = [round(trans[i] + rp[i], 3) for i in range(3)]
    rot = list(p.get("rotacao_deg") or [0, 0, 0])
    rot[1] = rot[1] + yaw
    q["rotacao_deg"] = rot
    if q.get("pivo_local") and any(abs(float(v)) > 1e-9 for v in q["pivo_local"]):
        pv = _yaw(q["pivo_local"], yaw)
        q["pivo_local"] = [round(v, 3) for v in pv]
    return q


def assemble(montagem_path, saida):
    base = os.path.dirname(os.path.abspath(montagem_path))
    mont = json.load(open(montagem_path, encoding="utf-8"))
    kits = {}
    for nome, arq in mont["kits"].items():
        kits[nome] = json.load(open(os.path.join(base, arq), encoding="utf-8"))
    pecas, materiais, decals = [], {}, []
    for pos in mont["posicoes"]:
        kit = kits[pos["kit"]]
        instancias = []
        if "repetir" in pos:
            rr = pos["repetir"]
            n = 0
            for z in rr["valores_z"]:
                for x in rr["valores_x"]:
                    n += 1
                    instancias.append((f"{pos['prefixo']}{n:02d}_", [x, rr["y"], z], 0))
        else:
            instancias.append((pos.get("prefixo", ""), pos["translacao"], pos.get("yaw_deg", 0)))
        for m in kit.get("materiais", []):
            if m["id"] in materiais and materiais[m["id"]] != m:
                print(f"[assemble] AVISO material '{m['id']}' com definicao divergente entre kits (usando a primeira)")
            materiais.setdefault(m["id"], m)
        for prefixo, trans, yaw in instancias:
            for p in kit.get("pecas", []):
                pecas.append(_transform(p, prefixo, trans, yaw))
            for dec in kit.get("decals", []):
                dd = copy.deepcopy(dec)
                dd["id"] = prefixo + dec["id"] if prefixo else dec["id"]
                dd["alvo_peca_id"] = prefixo + dec["alvo_peca_id"]
                rp = _yaw(dec["posicao_local"], yaw)
                dd["posicao_local"] = [round(trans[i] + rp[i], 3) for i in range(3)]
                rot = list(dec.get("rotacao_deg") or [0, 0, 0])
                rot[1] = rot[1] + yaw
                dd["rotacao_deg"] = rot
                decals.append(dd)
    mn = [min(p["posicao_m"][i] - p["dimensoes_m"][i] / 2 for p in pecas) for i in range(3)]
    mx = [max(p["posicao_m"][i] + p["dimensoes_m"][i] / 2 for p in pecas) for i in range(3)]
    data = {
        "$nota": "MONTADO por tools/goblin_scene_3d/assemble.py a partir dos kits em kits/onibus_t2/ (nao editar a mao: editar os kits e remontar).",
        "modelo_id": "onibus_rodoviario_t2_v1",
        "titulo": "Onibus rodoviario tipo-1 V2 montado por kits (carroceria+rodas+bancos+volante+portas)",
        "categoria": "veiculo",
        "estilo_referencia": "onibus convencional brasileiro de linha/rodoviaria, pintura creme+faixa azul gasta, suburbio",
        "dimensoes_totais_m": {"largura_x": round(mx[0] - mn[0], 2), "altura_y": round(mx[1] - mn[1], 2), "profundidade_z": round(mx[2] - mn[2], 2)},
        "escala_referencia": "1 unidade = 1 metro; montagem sobre a origem da carroceria (piso no centro)",
        "materiais": list(materiais.values()),
        "decals": decals,
        "pecas": pecas,
        "fluxo_e_level_design": {"entradas_saidas": ["porta dianteira direita (z=4,55)", "porta central direita (z=0,15)"],
                                 "alinhamento_vertical": "piso (y=0) sob o centro; rodas apoiam no piso",
                                 "colisao_sugerida": "convex"},
        "instrucoes_agentes": {"blender_python": "builder generico tools/goblin_scene_3d/build_glb.py",
                               "godot_4": "importar GLB; rodas/portas/volante nomeados por kit+instancia; farois emissivos no material + spots no builder da cena",
                               "ia_pura_prompt": "onibus montado de kits: carroceria por bandas/pilares, rodas completas, bancos detalhados, portas duplas de vidro"},
    }
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[assemble] {saida}: {len(pecas)} pecas, {len(materiais)} materiais, {len(decals)} decals")
    return data


if __name__ == "__main__":
    assemble(sys.argv[1], sys.argv[2])
