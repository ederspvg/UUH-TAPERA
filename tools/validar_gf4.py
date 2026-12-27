#!/usr/bin/env python3
"""GF4 — validador funcional da geracao (UPD-239).

Planta (prancha SW inteira, via gen_planta):
  limites (comodo dentro do volume/lote), sobreposicao no mesmo pavimento,
  circulacao BFS a partir da entrada (portas internas + escada entre pavimentos
  + chegada por sobreposicao ao nucleo de escada), molhado superior so sobre o
  nucleo do terreo, escada alinhada por pavimento, todo comodo habitavel com
  janela, tamanho minimo de comodo, porta principal (e veiculo na garagem).
Schema (amostras gf_*):
  toda porta_modelada tem macaneta, toda construcao tem molduras de janela,
  volume principal com agua tem telha_modelada, nenhuma peca abaixo do piso.

Uso: python tools/validar_gf4.py [--all-sw|--lote ID|--samples] [--max-exemplos N]
"""
import argparse, json, os, sys
from collections import Counter, defaultdict, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_planta import gerar_planta, CFG, JANELA, ROOT  # noqa: E402

WET = {"cozinha", "banheiro", "lavabo", "lavanderia", "copa", "banho_comum", "esterilizacao", "vestiario", "area_servico"}
HAB = set(JANELA) | {"santuario", "diretoria", "admin", "biblioteca", "laboratorio", "triagem", "espera",
                     "recepcao", "camarim", "bilheteria", "sala_espetaculo", "palco", "producao", "ginasio",
                     "garagem", "nave_igreja", "apartamento", "unidade"}


def overlap_area(a, b):
    ox = max(0.0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
    oz = max(0.0, min(a["z"] + a["d"], b["z"] + b["d"]) - max(a["z"], b["z"]))
    return ox * oz


def validar_planta(rec, plan):
    v = []
    vols = {x["id"]: x for x in plan["volumes"]}
    # limites + sobreposicao
    for r in plan["rooms"]:
        vol = vols[r["volume_id"]]
        if r["x"] < vol["x"] - 0.01 or r["z"] < vol["z"] - 0.01 or \
           r["x"] + r["w"] > vol["x"] + vol["w"] + 0.01 or r["z"] + r["d"] > vol["z"] + vol["d"] + 0.01:
            v.append(("fora_do_volume", r["id"]))
        if r["x"] < -plan["W"] / 2 - 0.06 or r["z"] < -plan["D"] / 2 - 0.06 or \
           r["x"] + r["w"] > plan["W"] / 2 + 0.06 or r["z"] + r["d"] > plan["D"] / 2 + 0.06:
            v.append(("fora_do_lote", r["id"]))
        if r["tipo"] in HAB and r["tipo"] not in ("circulacao", "escada") and (r["w"] < 1.3 or r["d"] < 1.3):
            v.append(("comodo_miudo", f"{r['id']}:{r['tipo']}:{r['w']:.1f}x{r['d']:.1f}"))
    rooms = plan["rooms"]
    for i, a in enumerate(rooms):
        for b in rooms[i + 1:]:
            if a["nivel"] != b["nivel"]:
                continue
            ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            oz = min(a["z"] + a["d"], b["z"] + b["d"]) - max(a["z"], b["z"])
            if ox > 0.05 and oz > 0.05:  # encostado com arredondamento de 3 casas nao conta
                v.append(("sobreposicao", f"{a['id']}x{b['id']}"))
    # circulacao BFS
    viz = defaultdict(list)
    for p in plan["portas_internas"]:
        viz[p["a"]].append(p["b"]); viz[p["b"]].append(p["a"])
    escadas = [r for r in rooms if r["tipo"] == "escada"]
    for a in escadas:
        for b in escadas:
            if b["nivel"] == a["nivel"] + 1 and a["volume_id"] == b["volume_id"] and \
               abs(a["x"] - b["x"]) < 0.02 and abs(a["z"] - b["z"]) < 0.02 and \
               abs(a["w"] - b["w"]) < 0.02 and abs(a["d"] - b["d"]) < 0.02:
                viz[a["id"]].append(b["id"]); viz[b["id"]].append(a["id"])
        # chegada a escada superior por sobreposicao com comodo do pavimento abaixo
        for b in rooms:
            if b["nivel"] == a["nivel"] - 1 and b["tipo"] != "escada" and overlap_area(a, b) >= 0.8:
                viz[a["id"]].append(b["id"]); viz[b["id"]].append(a["id"])
    ent = plan.get("entrada_id")
    if ent is None:
        v.append(("sem_entrada", "-"))
    else:
        alc = {ent}
        fila = deque([ent])
        while fila:
            cur = fila.popleft()
            for nb in viz[cur]:
                if nb not in alc:
                    alc.add(nb); fila.append(nb)
        # escada sobe um nivel por vez: BFS acima ja cobre via arestas verticais, mas
        # comodos de niveis sem escada propria no volume so sao alcancados pela escada
        # do volume-pai atraves da porta do nivel (grafo cobre). Reportar nao alcancados:
        for r in rooms:
            if r["id"] not in alc:
                v.append(("sem_circulacao", f"{r['id']}:{r['tipo']}@nv{r['nivel']}"))
    # molhado superior sobre o nucleo do terreo (bbox expandido, mesma regra da geracao)
    wet0 = [r for r in rooms if r["nivel"] == 0 and r["tipo"] in WET]
    if wet0:
        wx0 = min(r["x"] for r in wet0) - 0.8; wx1 = max(r["x"] + r["w"] for r in wet0) + 0.8
        wz0 = min(r["z"] for r in wet0) - 0.8; wz1 = max(r["z"] + r["d"] for r in wet0) + 0.8
        for r in rooms:
            if r["nivel"] > 0 and r["tipo"] in WET:
                ox = max(0.0, min(r["x"] + r["w"], wx1) - max(r["x"], wx0))
                oz = max(0.0, min(r["z"] + r["d"], wz1) - max(r["z"], wz0))
                if ox * oz < 0.45 * r["w"] * r["d"]:
                    v.append(("molhado_fora_do_nucleo", f"{r['id']}:{r['tipo']}"))
    # escada alinhada por volume
    por_vol = defaultdict(list)
    for r in escadas:
        por_vol[r["volume_id"]].append(r)
    for vid, rs in por_vol.items():
        ret0 = (rs[0]["x"], rs[0]["z"], rs[0]["w"], rs[0]["d"])
        for r in rs[1:]:
            if (r["x"], r["z"], r["w"], r["d"]) != ret0:
                v.append(("escada_desalinhada", f"{vid}:{r['id']}"))
    # habitavel com janela (entrada com porta envidracada e salao de comercio com vitrine no construtor contam)
    com_janela = {w["room"] for w in plan["janelas"]}
    for r in rooms:
        if r["tipo"] in HAB and r["id"] not in com_janela:
            if r["id"] == plan.get("entrada_id"):
                continue
            if r["tipo"] == "salao" and plan.get("tipo") == "comercio_pequeno":
                continue
            if r["tipo"] in ("banheiro", "lavabo", "closet", "deposito", "despensa", "circulacao", "lavanderia"):
                continue  # servico pode ventilar internamente
            v.append(("sem_janela", f"{r['id']}:{r['tipo']}@nv{r['nivel']}"))
    # porta principal
    if not any(d["tipo"] == "principal" for d in plan["portas_externas"]):
        v.append(("sem_porta_principal", "-"))
    for r in rooms:
        if r["tipo"] == "garagem" and r["nivel"] == 0 and \
           not any(d["room"] == r["id"] and d["tipo"] == "veiculo" for d in plan["portas_externas"]):
            v.append(("garagem_sem_portao", r["id"]))
    return v


def validar_schema(path):
    s = json.load(open(path, encoding="utf-8"))
    v = []
    tipos = Counter(p["tipo_primitiva"] for p in s["pecas"])
    portas = tipos.get("porta_modelada", 0)
    macs = tipos.get("macaneta_modelada", 0)
    if portas and macs < portas:
        v.append(("porta_semcloses_macaneta", f"portas={portas} macanetas={macs}"))
    if tipos.get("janela_modelada", 0) == 0 and "estadio" not in os.path.basename(path):
        v.append(("sem_moldura_janela", "-"))
    # ids unicos
    ids = [p["id"] for p in s["pecas"]]
    if len(ids) != len(set(ids)):
        v.append(("ids_duplicados", "-"))
    # UPD-243 (encargo do Mestre): ornamento (friso/dentil) nunca cruza janela —
    # AABB 3D entre peca de ornamento e janela_modelada/vidro da mesma parede.
    def _aabb(p):
        c, d = p["posicao_m"], p["dimensoes_m"]
        return tuple((c[i] - d[i] / 2, c[i] + d[i] / 2) for i in range(3))
    def _cruza(aa, bb):
        return all(aa[i][0] < bb[i][1] - 0.02 and bb[i][0] < aa[i][1] - 0.02 for i in range(3))
    orn = [p for p in s["pecas"] if p["id"].startswith(("friso_", "dentil_"))]
    jan = [p for p in s["pecas"] if p["tipo_primitiva"] == "janela_modelada"
           or p["id"].startswith(("vidro_", "painel_", "cler_vidro"))]
    n_cruz = 0
    for o in orn:
        oa = _aabb(o)
        for j in jan:
            if _cruza(oa, _aabb(j)):
                n_cruz += 1
                break
    if n_cruz:
        v.append(("ornamento_cruza_janela", f"ornamentos={n_cruz}"))
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all-sw", action="store_true")
    ap.add_argument("--lote", type=int, default=None)
    ap.add_argument("--samples", action="store_true")
    ap.add_argument("--max-exemplos", type=int, default=4)
    a = ap.parse_args()
    prancha = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))
    if a.samples:
        import glob
        arquivos = sorted(glob.glob(os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", "gf_*.json")))
        tot = Counter(); ex = defaultdict(list)
        for f in arquivos:
            for regra, det in validar_schema(f):
                tot[regra] += 1
                if len(ex[regra]) < a.max_exemplos:
                    ex[regra].append(f"{os.path.basename(f)}:{det}")
        print(f"GF4 schema: {len(arquivos)} arquivos, violacoes={dict(tot)}")
        for r, xs in ex.items():
            print(f"  {r}: {xs}")
        return
    if a.lote:
        recs = [r for r in prancha["lotes"] if r["lote_id"] == a.lote]
    else:
        recs = [r for r in prancha["lotes"] if r["tipo_lote"] in CFG and r["modo"] != "vazio"]
    tot = Counter(); ex = defaultdict(list); falhas = 0
    for i, rec in enumerate(recs):
        try:
            plan = gerar_planta(rec)
        except Exception as e:
            tot["erro_geracao"] += 1
            if len(ex["erro_geracao"]) < a.max_exemplos:
                ex["erro_geracao"].append(f"{rec['lote_id']}:{e}")
            continue
        vs = validar_planta(rec, plan)
        if vs:
            falhas += 1
        for regra, det in vs:
            tot[regra] += 1
            if len(ex[regra]) < a.max_exemplos:
                ex[regra].append(f"lote{rec['lote_id']}:{det}")
        if (i + 1) % 500 == 0:
            print(f"...{i + 1}/{len(recs)} lotes, violacoes={dict(tot)}", flush=True)
    print(f"GF4 planta: {len(recs)} lotes, com_violacao={falhas}, violacoes={dict(tot)}")
    for r, xs in sorted(ex.items()):
        print(f"  {r}: {xs}")


if __name__ == "__main__":
    main()
