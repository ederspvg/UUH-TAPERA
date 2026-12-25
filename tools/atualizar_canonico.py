#!/usr/bin/env python3
"""
tools/atualizar_canonico.py — atualiza a planta-baixa canonica do jogo a partir
do mapa gerado pelo CityGen (UPD-169).

Fase 1: a malha nova (mapa-city.json) vira a canonica (chave
  malha_urbana_citygen; a v6 fica como historico). Todos os POIs antigos sao
  REALOCADOS em lotes da malha nova (endereco_vinculado + coordenada), com
  preferencia por tipo compativel (rodoviaria->lote rodoviaria, casarao->
  lote mais alto do Morro Velho, etc).
Fase 2: lotes fora da malha urbana — corredor do Ramal, lote da Usina,
  micro-lotes de mata (bunkers, cabanas de caca, acampamentos, casas na
  arvore, labs) e trilhas (cacadores, clandestina do ramal, bushcraft,
  Tigres) por A* de custo no terreno.
Fase 3: subsolo endereçado — nos do grafo v8 canonico materializados como
  lotes (nivel = |z|, endereco de superficie acima) + redes geradas (esgoto
  sob as ruas maiores, pluvial do ramal, criptas sob o cemiterio, estratos
  da usina, galerias entre bunkers).
Fase 4: enderecos das 5 faccoes (lares do GDD expandidos na malha nova;
  Ouroboros tambem com frentes legitimas + camara oculta em -1).

Uso: python tools/atualizar_canonico.py [--mapa data/citygen_spike/mapa-city.json]
Backup do canonico vai para %TEMP% antes de escrever.
"""
import argparse
import collections
import hashlib
import heapq
import json
import math
import os
import random
import shutil
import tempfile

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
MAPA_CITY = os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json")
TERRAIN = os.path.join(ROOT, "data", "terrain_tapera_altura.npy")
NAMES = os.path.join(ROOT, "tools", "names_data.json")
CELL = 50.0


def endereco_de_lote(lote):
    return {"lote_id": lote["id"], "rua": lote["rua"], "numero": lote["numero"],
            "bairro": lote["bairro"], "area_m2": lote["area_m2"], "tipo_lote": lote["tipo_lote"]}


def box_around(cx, cy, half):
    return [[round(cx - half, 1), round(cy - half, 1)], [round(cx + half, 1), round(cy - half, 1)],
            [round(cx + half, 1), round(cy + half, 1)], [round(cx - half, 1), round(cy + half, 1)]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mapa", default=MAPA_CITY)
    ap.add_argument("--canonico", default=CANON)
    ap.add_argument("--terreno", default=TERRAIN)
    ap.add_argument("--seed", type=int, default=20261229)
    args = ap.parse_args()
    rng = random.Random(args.seed + 777)

    canon = json.load(open(args.canonico, encoding="utf-8"))
    mapa = json.load(open(args.mapa, encoding="utf-8"))
    lots = mapa["lotes"]
    lot_polys = [Polygon(l["poligono"]) for l in lots]
    lot_cents = [p.centroid for p in lot_polys]
    tree = STRtree(lot_polys)
    lot_by_id = {l["id"]: l for l in lots}
    nomes_dados = json.load(open(NAMES, encoding="utf-8")) if os.path.exists(NAMES) else {}

    def lote_no_ponto(x, y):
        pt = Point(x, y)
        for idx in tree.query(pt, predicate="contains"):
            return lots[idx]
        return None

    def lote_mais_perto(x, y, filtro=None):
        pt = Point(x, y)
        melhor, md = None, 1e18
        for idx, pol in enumerate(lot_polys):
            if filtro and not filtro(lots[idx]):
                continue
            d = pt.distance(pol)
            if d < md:
                md, melhor = d, lots[idx]
        return melhor

    def coord_celulas(x, y, z=0):
        return [int(min(99, max(0, x // CELL))), int(min(99, max(0, y // CELL))), int(z)]

    # ---------- FASE 1: malha nova canonica + realocacao dos POIs ----------
    mapa = dict(mapa)
    mapa.setdefault("meta", {})["nota_canonica"] = "Malha vigente do canonico (substitui malha_urbana_v6)."
    canon["malha_urbana_citygen"] = mapa
    if isinstance(canon.get("malha_urbana_v6"), dict):
        canon["malha_urbana_v6"]["substituida_por"] = "malha_urbana_citygen"
        d0 = str(canon["malha_urbana_v6"].get("descricao", ""))
        if not d0.startswith("[SUPERADA"):
            canon["malha_urbana_v6"]["descricao"] = "[SUPERADA pela malha_urbana_citygen] " + d0

    TIPOS_POI = [
        ("rodoviaria", "rodoviaria"), ("biblioteca", "biblioteca"), ("cemiterio", "cemiterio"),
        ("cemitério", "cemiterio"), ("prefeitura", "prefeitura_atual"), ("escola", "escola"),
        ("hospital", "hospital"), ("cinema", "cinema"), ("estadio", "estadio"), ("estádio", "estadio"),
        ("cine", "cinema"), ("igreja", "igreja"), ("museu", "museu"), ("teatro", "teatro_ativo"),
        ("shopping", "shopping_ativo"), ("galpao", "galpao_abandonado"), ("galpão", "galpao_abandonado"),
        ("bares", "comercio_pequeno"), ("botecos", "comercio_pequeno"), ("lanhouse", "comercio_pequeno"),
        ("lan house", "comercio_pequeno"), ("parque", "zona_de_mata"), ("praça", "zona_de_mata"), ("praca", "zona_de_mata"),
    ]
    pois_reloc = []

    def alocar_poi(poi):
        pid = str(poi.get("id", "")); nome = str(poi.get("nome", ""))
        chave = (pid + " " + nome).lower()
        if poi.get("coordenada"):
            cx, cy = poi["coordenada"][0] * CELL + 25, poi["coordenada"][1] * CELL + 25
            z0 = poi["coordenada"][2] if len(poi["coordenada"]) > 2 else 0
        elif poi.get("x_range") and poi.get("y_range"):
            cx = (poi["x_range"][0] + poi["x_range"][1]) / 2 * CELL + 25
            cy = (poi["y_range"][0] + poi["y_range"][1]) / 2 * CELL + 25
            z0 = poi.get("z", 0)
        else:
            _setor = (pid + " " + nome).upper()  # UPD-172: POI sem coordenada cai no centro do seu setor
            _cmap = {"_SW": (1250, 3750), "_NW": (1250, 1250), "_SE": (3750, 3750), "_NE": (3750, 1250)}
            cx, cy = next((v for k, v in _cmap.items() if k in _setor), (1250, 2500))
            z0 = 0
        if poi.get("_saneado") and isinstance(poi.get("endereco_vinculado"), dict):
            # UPD-175: POI saneado/varredura mantem o lugar saneado (idempotente entre reruns).
            # UPD-176: resolve pelo CENTROIDE preciso guardado (_centroide_saneado; ontem
            # a celula de 50 m jogava em lote vizinho e "ramal" no nome sequestrava o POI).
            _pt0 = poi.get("_centroide_saneado") or [cx, cy]
            _lot0 = lote_no_ponto(float(_pt0[0]), float(_pt0[1])) or lote_mais_perto(float(_pt0[0]), float(_pt0[1]))
            if poi.get("_categoria") in ("bar", "boteco", "restaurante", "cafe", "mercearia", "lanhouse") \
                    and (_lot0 is None or _lot0["tipo_lote"] != "comercio_pequeno"):
                # UPD-176: a regeneracao pode mudar o tipo do lote fisico (casa/predio);
                # comercio saneado/varrido prefere o comercio_pequeno mais proximo do ponto
                _lot0 = lote_mais_perto(float(_pt0[0]), float(_pt0[1]),
                                        filtro=lambda l: l["tipo_lote"] == "comercio_pequeno") or _lot0
            if _lot0 is not None:
                poi["_centroide_saneado"] = [round(float(_lot0["centroide"][0]), 1),
                                             round(float(_lot0["centroide"][1]), 1)]
                poi["endereco_vinculado"] = endereco_de_lote(_lot0)
                poi["coordenada"] = coord_celulas(_lot0["centroide"][0], _lot0["centroide"][1], z0)
                pois_reloc.append(poi.get("id"))
                return _lot0
        if "ramal" in pid.lower() or "ramal ferrovi" in nome.lower():  # UPD-172: POI do Ramal aponta p/ o lote-corredor de infraestrutura
            poi["endereco_vinculado"] = {"lote_id": "INFRA_RAMAL_ATLANTICO", "rua": "Corredor do Ramal Ferroviario Atlantica",
                                         "numero": 0, "bairro": "Serra do Mar", "area_m2": 250000.0,
                                         "tipo_lote": "corredor_ferroviario"}
            poi["coordenada"] = coord_celulas(cx, cy, z0)
            pois_reloc.append(poi.get("id"))
            return None
        lote = None
        if "casarao" in chave or "casarão" in chave:
            cand = [l for l in lots if l["bairro"] == "Morro Velho"]
            lote = max(cand, key=lambda l: l["altitude_m"]) if cand else None
        if lote is None:
            for kw, tipo in TIPOS_POI:
                if kw in chave:
                    lote = lote_mais_perto(cx, cy, filtro=lambda l, t=tipo: l["tipo_lote"] == t)
                    break
        if lote is None:
            # UPD-172: equipamento grande prefere lote grande proximo (cemiterio/shopping/escola nao cabem num lote comum)
            _grande = any(k in chave for k in ("cemiterio", "cemitério", "shopping", "rodoviaria", "escola",
                                               "hospital", "prefeitura", "estadio", "estádio", "parque",
                                               "drivein", "drive-in", "galpao", "galpão", "usina", "casarao", "casarão"))
            if _grande:
                _cand = sorted(lots, key=lambda l: (l["centroide"][0] - cx) ** 2 + (l["centroide"][1] - cy) ** 2)[:300]
                if "cemiterio" in chave or "cemitério" in chave:
                    # UPD-176: cemiterio nao vai para lote industrial/ferro-velho so por area
                    _cand_pref = [l for l in _cand if l["tipo_lote"] not in
                                  ("ferro_velho", "industria_ativa", "industria_abandonada",
                                   "galpao_ativo", "galpao_abandonado")]
                    if _cand_pref:
                        _cand = _cand_pref
                lote = min(_cand, key=lambda l: math.hypot(l["centroide"][0] - cx, l["centroide"][1] - cy)
                           - min(l["area_m2"], 20000) * 0.08)
            else:
                lote = lote_no_ponto(cx, cy) or lote_mais_perto(cx, cy)
        poi["endereco_vinculado"] = endereco_de_lote(lote)
        poi["coordenada"] = coord_celulas(lote["centroide"][0], lote["centroide"][1], z0)
        pois_reloc.append(poi.get("id"))
        return lote

    eco = canon.get("economia_urbana_camada_0", {})
    for lista_key in ("comercios_e_servicos", "hospedagens_e_alugueis"):
        for poi in eco.get(lista_key, []) or []:
            if isinstance(poi, dict):
                alocar_poi(poi)
    loc = canon.get("locais_camada_0", {})
    for lista_key in ("espacos_publicos_e_interesse_urbano", "exploraveis_cidade_e_periferia"):
        for poi in loc.get(lista_key, []) or []:
            if isinstance(poi, dict):
                alocar_poi(poi)
    print(f"[canonico] POIs realocados: {len(pois_reloc)}")

    # ---------- FASE 2: lotes especiais de mata/serra + trilhas ----------
    H = np.load(args.terreno)  # 500x500, celula 10 m
    gy, gx = np.gradient(H, 10.0)
    declive = np.hypot(gx, gy)
    # grade de custo p/ trilhas (20 m): 250x250
    Hd = H.reshape(250, 2, 250, 2).mean(axis=(1, 3))
    gd_y, gd_x = np.gradient(Hd, 20.0)
    custo_trilha = np.minimum(1.0 + 60.0 * (gd_x ** 2 + gd_y ** 2), 30.0)

    def astar_trilha(p0, p1):
        def cel(p):
            return (max(0, min(249, int(p[1] // 20))), max(0, min(249, int(p[0] // 20))))
        s, g = cel(p0), cel(p1)
        ab = {s: 0.0}; veio = {}; pq = [(0.0, s)]; fechado = set(); exp = 0
        while pq and exp < 120000:
            _f, c = heapq.heappop(pq); exp += 1
            if c in fechado:
                continue
            fechado.add(c)
            if c == g:
                caminho = [c]
                while c in veio:
                    c = veio[c]; caminho.append(c)
                pts = [(round((x + 0.5) * 20, 1), round((y + 0.5) * 20, 1)) for y, x in reversed(caminho)]
                return list(LineString(pts).simplify(18.0).coords)
            for dy, dx, dc in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
                               (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)):
                ny, nx = c[0] + dy, c[1] + dx
                if not (0 <= ny < 250 and 0 <= nx < 250):
                    continue
                ng = ab[c] + dc * float(custo_trilha[ny, nx])
                if ng < ab.get((ny, nx), 1e18):
                    ab[(ny, nx)] = ng; veio[(ny, nx)] = c
                    heapq.heappush(pq, (ng + math.hypot(g[0] - ny, g[1] - nx), (ny, nx)))
        return [(p0[0], p0[1]), (p1[0], p1[1])]

    usina_rect = None
    try:
        us = loc.get("zona_serra_do_mar_camada_0", {}).get("usina_atlantica_superficie", {})
        usina_rect = (us["x_range"][0] * CELL, us["y_range"][0] * CELL,
                      (us["x_range"][1] + 1) * CELL, (us["y_range"][1] + 1) * CELL)
    except Exception:
        usina_rect = (3250.0, 3250.0, 4500.0, 4250.0)

    ramal_x = 2250.0  # corredor canonico LOC_LESTE_RAMAL: celulas x 40-49
    pontos_cand = []
    for yi in range(5, 495, 10):
        for xi in range(5, 495, 10):
            x, y = xi * 10.0, yi * 10.0
            if declive[yi, xi] > 0.45:
                continue
            if usina_rect[0] - 80 < x < usina_rect[2] + 80 and usina_rect[1] - 80 < y < usina_rect[3] + 80:
                continue
            if abs(x - ramal_x) < 60:
                continue
            _viz = tree.query(Point(x, y), predicate="dwithin", distance=900)
            d_urb = min((Point(x, y).distance(lot_polys[int(i)]) for i in _viz), default=9999.0)
            if d_urb < 300 or (x < 2500 and d_urb < 800):
                continue
            pontos_cand.append((x, y, d_urb))
    rng.shuffle(pontos_cand)

    QUOTAS = [("laboratorio_clandestino", 4, 26.0, lambda x, y: x > 3000 and y > 3000),
              ("bunker", 8, 22.0, lambda x, y: True),
              ("cabana_cacador", 14, 24.0, lambda x, y: True),
              ("acampamento", 18, 40.0, lambda x, y: True),
              ("casa_na_arvore", 10, 16.0, lambda x, y: True)]
    NOMES_TIPO = {
        "laboratorio_clandestino": ["Laboratório da Encosta", "Lab Clandestino do Tigres"],
        "bunker": ["Bunker da Encosta", "Bunker Secreto", "Bunker do Morro"],
        "cabana_cacador": ["Cabana de Caça"],
        "acampamento": ["Acampamento"],
        "casa_na_arvore": ["Casa na Árvore"],
    }
    flora_pool = list(nomes_dados.get("arvores", [])) or ["Jatobá"]
    natureza_pool = list(nomes_dados.get("natureza", [])) or ["Serra Azul"]
    sobrenome_pool = list(nomes_dados.get("sobrenomes", [])) or ["Silva"]
    rng.shuffle(flora_pool); rng.shuffle(sobrenome_pool)

    micro_lots = []; aceitos = []  # (x, y, tipo)
    idx_nome = 0
    for tipo, quota, lado, pref in QUOTAS:
        feitos = 0
        for (x, y, _d) in pontos_cand:
            if feitos >= quota:
                break
            if not pref(x, y):
                continue
            if any(math.hypot(x - ax, y - ay) < (900 if at == tipo else 450) for ax, ay, at in aceitos):
                continue
            aceitos.append((x, y, tipo)); feitos += 1
            if tipo == "bunker":
                nome = NOMES_TIPO[tipo][idx_nome % len(NOMES_TIPO[tipo])]
            elif tipo == "cabana_cacador":
                nome = f"Cabana de Caça {sobrenome_pool[idx_nome % len(sobrenome_pool)]}"
            elif tipo == "acampamento":
                nome = f"Acampamento {natureza_pool[idx_nome % len(natureza_pool)]}"
            elif tipo == "casa_na_arvore":
                nome = f"Casa na Árvore {flora_pool[idx_nome % len(flora_pool)]}"
            else:
                nome = NOMES_TIPO[tipo][idx_nome % len(NOMES_TIPO[tipo])]
            idx_nome += 1
            micro_lots.append({
                "id": f"MATA_{tipo.upper()}_{feitos:02d}", "nome": nome, "tipo": tipo,
                "poligono": box_around(x, y, lado / 2.0), "area_m2": round(lado * lado, 1),
                "centroide": [round(x, 1), round(y, 1)],
                "coordenada": coord_celulas(x, y, 0), "nivel": 0,
                "altitude_m": round(float(H[min(499, int(y // 10)), min(499, int(x // 10))]), 1)})
    print(f"[canonico] micro-lotes de mata: {len(micro_lots)}")

    def cadeia_mais_perto(itens, inicio):
        restantes = list(itens); ordem = []; cur = inicio
        while restantes:
            nxt = min(restantes, key=lambda p: (p[0] - cur[0]) ** 2 + (p[1] - cur[1]) ** 2)
            ordem.append(nxt); restantes.remove(nxt); cur = nxt
        return ordem

    def boca_urbana(x, y):
        l = lote_mais_perto(x, y)
        return (l["centroide"][0], l["centroide"][1])

    trilhas = []
    def montar_trilha(nome_trilha, tipo_trilha, pontos_fim):
        if not pontos_fim:
            return
        entrada = boca_urbana(pontos_fim[0][0], pontos_fim[0][1])
        cadeia = [entrada] + cadeia_mais_perto(pontos_fim, entrada)
        caminho = []
        for a, b in zip(cadeia, cadeia[1:]):
            seg = astar_trilha(a, b)
            caminho.extend(seg[1:] if caminho else seg)
        trilhas.append({"id": "TRILHA_" + nome_trilha.upper().replace(" ", "_"), "nome": nome_trilha,
                        "tipo": tipo_trilha, "trajeto": [[round(float(x), 1), round(float(y), 1)] for x, y in caminho],
                        "comprimento_m": round(float(LineString(caminho).length), 1)})

    por_tipo = collections.defaultdict(list)
    for ml in micro_lots:
        por_tipo[ml["tipo"]].append(tuple(ml["centroide"]))
    montar_trilha("Trilha dos Caçadores", "cacadores", por_tipo.get("cabana_cacador", []))
    montar_trilha("Trilha Bushcraft", "bushcraft", por_tipo.get("acampamento", []) + por_tipo.get("casa_na_arvore", []))
    montar_trilha("Trilha Clandestina do Ramal", "clandestina",
                  por_tipo.get("laboratorio_clandestino", []) + por_tipo.get("bunker", []))
    centro_usina = ((usina_rect[0] + usina_rect[2]) / 2, (usina_rect[1] + usina_rect[3]) / 2)
    montar_trilha("Trilha dos Tigres", "clandestina",
                  [p for p in (por_tipo.get("bunker", []) + por_tipo.get("laboratorio_clandestino", []))
                   if p[0] > 3000 and p[1] > 3000] or [centro_usina])
    print(f"[canonico] trilhas: {len(trilhas)}")

    ramal_lot = {
        "id": "INFRA_RAMAL_ATLANTICO", "nome": "Ramal Ferroviário Atlântica (corredor)",
        "tipo": "corredor_ferroviario",
        "poligono": [[round(ramal_x - 25, 1), 0.0], [round(ramal_x + 25, 1), 0.0],
                     [round(ramal_x + 25, 1), 5000.0], [round(ramal_x - 25, 1), 5000.0]],
        "area_m2": 250000.0, "centroide": [ramal_x, 2500.0],
        "coordenada": coord_celulas(ramal_x, 2500, 0), "nivel": 0}
    usina_lot = {
        "id": "INFRA_USINA_ATLANTICA", "nome": "Usina Atlântica (superfície)",
        "tipo": "usina_hidreletrica",
        "poligono": [[round(usina_rect[0], 1), round(usina_rect[1], 1)], [round(usina_rect[2], 1), round(usina_rect[1], 1)],
                     [round(usina_rect[2], 1), round(usina_rect[3], 1)], [round(usina_rect[0], 1), round(usina_rect[3], 1)]],
        "area_m2": round((usina_rect[2] - usina_rect[0]) * (usina_rect[3] - usina_rect[1]), 1),
        "centroide": [round(centro_usina[0], 1), round(centro_usina[1], 1)],
        "coordenada": coord_celulas(centro_usina[0], centro_usina[1], 0), "nivel": 0}
    canon["infraestrutura_camada_0"] = {
        "descricao": "Corredor do Ramal e complexo da Usina (lotes de infraestrutura; sobrepoem a malha urbana onde ela cruza).",
        "ramal": ramal_lot, "usina": usina_lot}
    canon["lotes_mata_camada_0"] = {
        "descricao": "Micro-lotes exploraveis na mata/serra (bunkers, cabanas, acampamentos, casas na arvore, labs).",
        "lotes": micro_lots}
    canon["trilhas_mata_camada_0"] = {
        "descricao": "Trilhas de cacadores, clandestinas (criminosos) e bushcraft na mata atlantica.",
        "trilhas": trilhas}

    # ---------- FASE 3: subsolo endereçado ----------
    def endereco_acima(x, y):
        l = lote_no_ponto(x, y) or lote_mais_perto(x, y)
        return {"rua": l["rua"], "numero": l["numero"], "bairro": l["bairro"], "lote_id": l["id"]}

    subsolo_lotes = []; tuneis = []
    def add_sub(nome, tipo, x, y, z, extra=None):
        lot = {"id": f"SUB_{len(subsolo_lotes) + 1:03d}", "nome": nome, "tipo": tipo,
               "nivel": f"Subsolo {abs(z)}", "z": int(z),
               "poligono": box_around(x, y, 25.0), "area_m2": 2500.0,
               "centroide": [round(x, 1), round(y, 1)],
               "coordenada": coord_celulas(x, y, z),
               "endereco_acima": endereco_acima(x, y)}
        if extra:
            lot.update(extra)
        subsolo_lotes.append(lot)
        return lot

    grafo = canon.get("camadas_subterraneas_e_rede_labirintica", {}).get("rede_subterranea_grafo_v8", {})
    no_por_id = {}
    for no in grafo.get("nos", []) or []:
        cx, cy, cz = no.get("coordenada", [0, 0, 0])
        lot = add_sub(no.get("nome", no.get("id", "Camara")), no.get("tipo", "camara"),
                      cx * CELL + 25, cy * CELL + 25, cz if cz else -1,
                      {"id_canonico": no.get("id")})
        no_por_id[no.get("id")] = lot
    for ar in grafo.get("arestas", []) or []:
        a, b = no_por_id.get(ar.get("de")), no_por_id.get(ar.get("para"))
        if a and b:
            tuneis.append({"de": a["id"], "para": b["id"], "tipo": ar.get("tipo", "tunel"),
                           "z": ar.get("z"), "trajeto": [a["centroide"], b["centroide"]]})

    # rede de esgotos/pluvial sob as ruas mais longas da malha nova
    ruas_ord = sorted(mapa.get("ruas", []), key=lambda r: -r.get("comprimento_m", 0))[:10]
    for rua in ruas_ord:
        pts = []
        for seg in rua.get("trechos", []):
            pts.append(seg[0]); pts.append(seg[1])
        if len(pts) < 2:
            continue
        tuneis.append({"de": f"rua:{rua['nome']}", "para": None, "tipo": "esgoto/pluvial sob rua",
                       "z": -1, "trajeto": [[round(float(x), 1), round(float(y), 1)] for x, y in pts]})
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            acc += math.hypot(b[0] - a[0], b[1] - a[1])
            if acc >= 600:
                acc = 0.0
                add_sub(f"Bueiro {rua['nome']}", "acesso_bueiro", b[0], b[1], -1)

    # pluvial do ramal (paralela ao corredor, z=-1)
    pluv_pts = [[round(ramal_x + 60, 1), float(y)] for y in range(0, 5001, 250)]
    tuneis.append({"de": "pluvial_ramal", "para": None, "tipo": "drenagem pluvial do ramal",
                   "z": -1, "trajeto": pluv_pts})
    for pt in pluv_pts[::2]:
        add_sub("Boca de Lobo do Ramal", "acesso_bueiro", pt[0], pt[1], -1)

    # criptas sob o lote do cemiterio alocado
    cem = next((l for l in lots if "cemit" in str(l["tipo_lote"]).lower()), None)
    if cem is None:
        # UPD-175: malha exportada nao tem tipo cemiterio; usa o lote do POI Cemiterio recem-alocado
        _cem_poi = next((p for p in (loc.get("espacos_publicos_e_interesse_urbano", []) or [])
                         if isinstance(p, dict) and "cemiterio" in (str(p.get("id", "")) + str(p.get("nome", ""))).lower()
                         and isinstance(p.get("endereco_vinculado"), dict)), None)
        if _cem_poi:
            cem = lot_by_id.get(_cem_poi["endereco_vinculado"].get("lote_id"))
    cripta_ids = []
    if cem:
        cx0, cy0 = cem["centroide"]
        for i, (dx, dy, z) in enumerate([(0, 0, -3), (60, 0, -5), (120, 40, -8),
                                          (60, 110, -10), (130, 130, -12), (190, 90, -13)]):
            lot = add_sub(f"Cripta {chr(73 + i)}", "cripta", cx0 + dx, cy0 + dy, z,
                          {"lote_pai": cem["id"]})
            cripta_ids.append(lot["id"])
        for a, b in zip(cripta_ids, cripta_ids[1:]):
            la = next(s for s in subsolo_lotes if s["id"] == a); lb = next(s for s in subsolo_lotes if s["id"] == b)
            tuneis.append({"de": a, "para": b, "tipo": "galeria cripta", "z": lb["z"],
                           "trajeto": [la["centroide"], lb["centroide"]]})

    # estratos da usina (pocos verticais)
    usina_sub_ids = []
    for z in (-1, -4, -8, -12, -20, -30, -42):
        lot = add_sub(f"Usina Atlantica — Estrato {z}", "camara_usina", centro_usina[0], centro_usina[1], z,
                      {"lote_pai": usina_lot["id"]})
        usina_sub_ids.append(lot["id"])
    for a, b in zip(usina_sub_ids, usina_sub_ids[1:]):
        la = next(s for s in subsolo_lotes if s["id"] == a); lb = next(s for s in subsolo_lotes if s["id"] == b)
        tuneis.append({"de": a, "para": b, "tipo": "poco vertical", "z": [la["z"], lb["z"]],
                       "trajeto": [la["centroide"], lb["centroide"]]})

    # galerias entre bunkers proximos (rotas de fuga)
    bunkers = [ml for ml in micro_lots if ml["tipo"] == "bunker"]
    for ml in bunkers:
        viz = lote_mais_perto(ml["centroide"][0], ml["centroide"][1])  # topo de referencia (nao usado no trajeto)
        cand = [o for o in bunkers if o is not ml]
        if not cand:
            break
        nb = min(cand, key=lambda o: (o["centroide"][0] - ml["centroide"][0]) ** 2 + (o["centroide"][1] - ml["centroide"][1]) ** 2)
        d = math.hypot(nb["centroide"][0] - ml["centroide"][0], nb["centroide"][1] - ml["centroide"][1])
        if d <= 1500:
            sl = add_sub(f"Tunel do Bunker {ml['nome']}", "tunel_bunker",
                         (ml["centroide"][0] + nb["centroide"][0]) / 2, (ml["centroide"][1] + nb["centroide"][1]) / 2, -2)
            tuneis.append({"de": ml["id"], "para": nb["id"], "tipo": "galeria de fuga (bunkers)",
                           "z": -2, "trajeto": [ml["centroide"], sl["centroide"], nb["centroide"]]})

    canon["subsolo_enderecos_camada_0"] = {
        "descricao": "Lotes subterraneos endereçados: nivel = Subsolo |z|; endereco_acima referencia o lote de superficie (rua/numero/bairro).",
        "lotes": subsolo_lotes, "tuneis": tuneis}
    print(f"[canonico] subsolo: {len(subsolo_lotes)} lotes, {len(tuneis)} tuneis")

    # ---------- FASE 4: enderecos das 5 faccoes ----------
    def por_tipo(tipo):
        return [l for l in lots if l["tipo_lote"] == tipo]

    def perto_ramal(l):
        return abs(l["centroide"][0] - ramal_x)

    def end_simples(lote, nivel="Superficie"):
        return {**endereco_de_lote(lote), "nivel": nivel}

    def sub_por_z(z, prefixo=None):
        for s in subsolo_lotes:
            if s["z"] == z and (prefixo is None or prefixo in s["nome"]):
                return s
        return None

    faccoes = []
    sind_escon = min(por_tipo("galpao_abandonado"), key=perto_ramal) if por_tipo("galpao_abandonado") else None
    sind_frente = min(por_tipo("galpao_ativo"), key=perto_ramal) if por_tipo("galpao_ativo") else None
    faccoes.append({"faccao": "Sindicato Ferro & Aco", "lar_canonico": "Ramal",
                    "esconderijo": end_simples(sind_escon) if sind_escon else None,
                    "frentes_legitimas": [end_simples(sind_frente)] if sind_frente else [],
                    "criterio": "galpao abandonado mais proximo do corredor do ramal; frente = galpao ativo vizinho do ramal"})
    labs = [ml for ml in micro_lots if ml["tipo"] == "laboratorio_clandestino"]
    bunk_se = [ml for ml in micro_lots if ml["tipo"] == "bunker" and ml["centroide"][0] > 2800 and ml["centroide"][1] > 2800]
    tig_escon = (bunk_se or [ml for ml in micro_lots if ml["tipo"] == "bunker"] or [None])[0]
    faccoes.append({"faccao": "Tigres da Serra", "lar_canonico": "mata/labs (SE)",
                    "esconderijo": ({**tig_escon, "endereco": {"rua": tig_escon["nome"], "bairro": "Mata Atlantica (SERRA)", "lote_id": tig_escon["id"]}} if tig_escon else None),
                    "frentes_legitimas": [],
                    "laboratorio": (labs[0] if labs else None),
                    "criterio": "bunker de mata no quadrante SE + laboratorio clandestino na mata"})
    usina_tecnico = sub_por_z(-4, "Usina")
    faccoes.append({"faccao": "Coletes Cinzas", "lar_canonico": "Usina/cidade",
                    "esconderijo": ({"lote_id": usina_tecnico["id"], "nivel": usina_tecnico["nivel"],
                                     "endereco_acima": usina_tecnico["endereco_acima"]} if usina_tecnico else None),
                    "frentes_legitimas": [],
                    "criterio": "estrato tecnico da Usina (subsolo avancado) + Casa Confiscada realocada (TR-13)"})
    cripta_fundo = subsolo_lotes[[s["id"] for s in subsolo_lotes].index(cripta_ids[-1])] if cripta_ids else None
    if cripta_fundo is None:  # reserva: camara de cripta mais profunda do grafo canonico
        _cands_cripta = [s for s in subsolo_lotes if "ripta" in s["nome"]]
        cripta_fundo = max(_cands_cripta, key=lambda s: abs(s["z"])) if _cands_cripta else None
    faccoes.append({"faccao": "Filhos do Velho Mundo", "lar_canonico": "Catacumbas/rituais",
                    "esconderijo": ({"lote_id": cripta_fundo["id"], "nivel": cripta_fundo["nivel"],
                                     "endereco_acima": cripta_fundo["endereco_acima"]} if cripta_fundo else None),
                    "frentes_legitimas": [],
                    "criterio": "camara mais profunda das criptas sob o cemiterio (Subsolo 13)"})
    usina_tec2 = sub_por_z(-8, "Usina")
    centro_urb = min(lots, key=lambda l: (l["centroide"][0] - 1500) ** 2 + (l["centroide"][1] - 2500) ** 2)
    frentes_ouro = []
    for tipo_f in ("comercio_pequeno", "predio_residencial"):
        cands = por_tipo(tipo_f)
        if cands:
            frentes_ouro.append(min(cands, key=lambda l: (l["centroide"][0] - centro_urb["centroide"][0]) ** 2
                                    + (l["centroide"][1] - centro_urb["centroide"][1]) ** 2))
    camara_oculta = None
    if frentes_ouro:
        f0 = frentes_ouro[0]
        camara_oculta = add_sub("Sala Oculta (frente legitima)", "camara_oculta",
                                f0["centroide"][0], f0["centroide"][1], -1, {"lote_pai": f0["id"]})
    faccoes.append({"faccao": "Ouroboros", "lar_canonico": "Usina (estratos tecnicos)",
                    "esconderijo": ({"lote_id": usina_tec2["id"], "nivel": usina_tec2["nivel"],
                                     "endereco_acima": usina_tec2["endereco_acima"]} if usina_tec2 else None),
                    "frentes_legitimas": [end_simples(f) for f in frentes_ouro],
                    "camara_oculta": ({"lote_id": camara_oculta["id"], "nivel": camara_oculta["nivel"],
                                        "endereco_acima": camara_oculta["endereco_acima"]} if camara_oculta else None),
                    "criterio": "estrato tecnico da Usina + frentes legitimas comerciais no centro (influencia empresarial/politica) com camara oculta em Subsolo 1"})
    canon["faccoes_enderecos"] = {
        "descricao": "Esconderijos e frentes das 5 faccoes, endereçados na malha nova (lares canonicos do GDD/TRILHAS).",
        "faccoes": faccoes}
    print(f"[canonico] faccoes endereçadas: {len(faccoes)}")

    # ---------- FASE 5: saneamento de POIs genericos/repetidos + varredura (UPD-175) ----------
    # Genericos sao NOMES DE CATEGORIA ("Bares & Botecos Tradicionais" 2x no mesmo lote etc):
    # cada um vira UM estabelecimento com nome proprio; repetido no mesmo lote ganha lote
    # comercial livre vizinho. Depois, varredura cria mais bares/botecos/restaurantes/cafes/
    # mercearias nomeados em lotes comercio_pequeno livres, com espacamento minimo.
    _rng5 = random.Random(args.seed + 4242)
    _prenomes = list(nomes_dados.get("prenomes", [])) or ["Maria", "Jose"]
    _sobrenomes = list(nomes_dados.get("sobrenomes", [])) or ["Silva", "Oliveira"]
    _rng5.shuffle(_prenomes); _rng5.shuffle(_sobrenomes)
    _TEMPLATES = {
        "bar": ["Bar do {S}", "Bar da {P}", "Bar do Seu {S}", "Bar da Dona {P}"],
        "boteco": ["Boteco do {S}", "Boteco da {P}", "Boteco do Seu {S}"],
        "restaurante": ["Restaurante {S}", "Cantina da {P}", "Restaurante Varanda {S}"],
        "cafe": ["Cafe {S}", "Lanchonete da {P}", "Cafe da {P}"],
        "mercearia": ["Mercearia {S}", "Mercearia da {P}"],
        "lanhouse": ["Lan House do {S}", "Lan House da {P}"],
    }
    _SERVICOS = {
        "bar": [{"servico": "Consumo / Rodada", "preco_min_brl": 15, "preco_max_brl": 50,
                 "efeito": "Fofocas locais, informacoes de moradores e espionagem de conversas."}],
        "boteco": [{"servico": "Consumo / Copo virado", "preco_min_brl": 10, "preco_max_brl": 40,
                    "efeito": "Fofocas locais e informantes de bairro."}],
        "restaurante": [{"servico": "Refeicao completa", "preco_min_brl": 30, "preco_max_brl": 90,
                         "efeito": "Ponto de encontro; negociacoes discretas em mesas reservadas."}],
        "cafe": [{"servico": "Cafe / Lanche rapido", "preco_min_brl": 8, "preco_max_brl": 30,
                  "efeito": "Encontros rapidos e boatos da manha."}],
        "mercearia": [{"servico": "Compras do dia a dia", "preco_min_brl": 10, "preco_max_brl": 80,
                       "efeito": "Crediario do bairro; fiado anotado em caderno."}],
        "lanhouse": [{"servico": "Acesso a terminais / forum publico", "preco_min_brl": 10, "preco_max_brl": 40,
                      "efeito": "Terminais publicos pagos por hora."}],
    }
    _listas_pois = [eco.get("comercios_e_servicos", []) or [], eco.get("hospedagens_e_alugueis", []) or [],
                    loc.get("espacos_publicos_e_interesse_urbano", []) or [],
                    loc.get("exploraveis_cidade_e_periferia", []) or []]
    _todos_pois = [p for _lst in _listas_pois for p in _lst if isinstance(p, dict)]
    _nomes_usados = {str(p.get("nome", "")).strip().lower() for p in _todos_pois}

    def _nome_unico(cat):
        tpl = _TEMPLATES[cat]
        for _ in range(600):
            nm = tpl[_rng5.randrange(len(tpl))].format(P=_rng5.choice(_prenomes), S=_rng5.choice(_sobrenomes))
            if nm.lower() not in _nomes_usados:
                _nomes_usados.add(nm.lower())
                return nm
        return None

    def _norm_txt(s):
        return " ".join(str(s).lower().split())

    _ocupados = {str((p.get("endereco_vinculado") or {}).get("lote_id")) for p in _todos_pois
                 if isinstance(p.get("endereco_vinculado"), dict)}
    for _f in canon.get("faccoes_enderecos", {}).get("faccoes", []) or []:
        for _alvo in [_f.get("esconderijo")] + list(_f.get("frentes_legitimas", []) or []):
            if isinstance(_alvo, dict) and _alvo.get("lote_id") is not None:
                _ocupados.add(str(_alvo["lote_id"]))
        if isinstance(_f.get("camara_oculta"), dict):
            _cp = (_f["camara_oculta"].get("endereco_acima") or {}).get("lote_id")
            if _cp is not None:
                _ocupados.add(str(_cp))

    _GENERICOS = {"bares & botecos tradicionais", "lan houses & pontos de acesso publico",
                  "lan houses & pontos de acesso público"}
    _por_nome = collections.Counter(_norm_txt(p.get("nome", "")) for p in _todos_pois)

    def _eh_generico(p):
        _n = _norm_txt(p.get("nome", ""))
        return _n in _GENERICOS or _por_nome[_n] > 1

    def _categoria_generico(p, i):
        _chave = (str(p.get("id", "")) + " " + str(p.get("nome", ""))).lower()
        if "lanhouse" in _chave or "lan house" in _chave or "lan houses" in _chave:
            return "lanhouse"
        return "boteco" if i >= 1 else "bar"

    _grupos = {}
    for p in _todos_pois:
        if _eh_generico(p) and not p.get("_saneado"):
            _k = (_norm_txt(p.get("nome", "")), str((p.get("endereco_vinculado") or {}).get("lote_id")))
            _grupos.setdefault(_k, []).append(p)
    _saneados = 0; _movidos = 0
    for (_n, _lid), _grupo in _grupos.items():
        for _i, p in enumerate(_grupo):
            _cat = _categoria_generico(p, _i)
            _novo = _nome_unico(_cat)
            if not _novo:
                continue
            p["_nome_anterior_generico"] = p.get("nome")
            p["nome"] = _novo
            p["_saneado"] = True
            p["_categoria"] = _cat
            _lot_san = lot_by_id.get((p.get("endereco_vinculado") or {}).get("lote_id"))
            if _lot_san:
                p["_centroide_saneado"] = [round(float(_lot_san["centroide"][0]), 1),
                                           round(float(_lot_san["centroide"][1]), 1)]
            _saneados += 1
            if _i > 0:  # repetido no mesmo lote: vai para lote comercial livre mais proximo
                _atual = lot_by_id.get((p.get("endereco_vinculado") or {}).get("lote_id"))
                if _atual:
                    _cand = [l for l in lots if l["tipo_lote"] == "comercio_pequeno" and str(l["id"]) not in _ocupados]
                    if _cand:
                        _nl = min(_cand, key=lambda l: (l["centroide"][0] - _atual["centroide"][0]) ** 2
                                  + (l["centroide"][1] - _atual["centroide"][1]) ** 2)
                        p["endereco_vinculado"] = endereco_de_lote(_nl)
                        p["coordenada"] = coord_celulas(_nl["centroide"][0], _nl["centroide"][1], 0)
                        p["_centroide_saneado"] = [round(float(_nl["centroide"][0]), 1),
                                                   round(float(_nl["centroide"][1]), 1)]
                        _ocupados.add(str(_nl["id"]))
                        _movidos += 1

    _pontos_exist = []
    for p in _todos_pois:
        _l = lot_by_id.get((p.get("endereco_vinculado") or {}).get("lote_id"))
        if _l:
            _pontos_exist.append(tuple(_l["centroide"]))
    _COTAS = [("bar", 40), ("boteco", 20), ("restaurante", 35), ("cafe", 25), ("mercearia", 20)]
    _ja_varridos = [p for p in (eco.get("comercios_e_servicos", []) or []) if p.get("_origem") == "varredura_citygen"]
    _conta_cat = collections.Counter(p.get("_categoria") for p in _ja_varridos)
    _pontos_novos = []
    _pontos_cat = collections.defaultdict(list)
    for p in _ja_varridos:
        _l = lot_by_id.get((p.get("endereco_vinculado") or {}).get("lote_id"))
        if _l:
            _pontos_novos.append(tuple(_l["centroide"]))
            _pontos_cat[p.get("_categoria")].append(tuple(_l["centroide"]))
            _ocupados.add(str(_l["id"]))
    _cand_var = [l for l in lots if l["tipo_lote"] == "comercio_pequeno" and str(l["id"]) not in _ocupados]
    _rng5.shuffle(_cand_var)
    _seq_var = len(_ja_varridos)
    _novos_var = []
    for _cat, _quota in _COTAS:
        _feitos = _conta_cat.get(_cat, 0)
        for _l in _cand_var:
            if _feitos >= _quota:
                break
            if str(_l["id"]) in _ocupados:
                continue
            _cx, _cy = _l["centroide"]
            # UPD-175 fix: espacamento so forte entre a MESMA categoria (250 m); pisos globais menores
            if any(math.hypot(_cx - _x, _cy - _y) < 250 for _x, _y in _pontos_cat[_cat]):
                continue
            if any(math.hypot(_cx - _x, _cy - _y) < 120 for _x, _y in _pontos_novos):
                continue
            if any(math.hypot(_cx - _x, _cy - _y) < 150 for _x, _y in _pontos_exist):
                continue
            _nome = _nome_unico(_cat)
            if not _nome:
                continue
            _seq_var += 1
            _setor = "SETOR_" + ("N" if _cy < 2500 else "S") + ("W" if _cx < 2500 else "E")
            _novos_var.append({
                "id": f"VAR_{_cat.upper()}_{_seq_var:03d}", "nome": _nome,
                "coordenadas": [[int(_cx // CELL), int(_cy // CELL), 0]], "setor": _setor,
                "servicos": _SERVICOS[_cat],
                "tags_v8": ["comercio", "superficie", "varredura_canonica"],
                "acesso_v8": "seguro",
                "endereco_vinculado": endereco_de_lote(_l),
                "coordenada": coord_celulas(_cx, _cy, 0),
                "_saneado": True, "_origem": "varredura_citygen", "_categoria": _cat,
                "_centroide_saneado": [round(float(_cx), 1), round(float(_cy), 1)]})
            _ocupados.add(str(_l["id"]))
            _pontos_novos.append((_cx, _cy))
            _pontos_cat[_cat].append((_cx, _cy))
            _feitos += 1
    eco.setdefault("comercios_e_servicos", []).extend(_novos_var)
    print(f"[canonico] saneamento: {_saneados} genericos renomeados ({_movidos} mudaram de lote); "
          f"varredura: {len(_novos_var)} novos (total varridos {len(_ja_varridos) + len(_novos_var)}, "
          f"por categoria {dict(collections.Counter(p.get('_categoria') for p in _ja_varridos + _novos_var))})")

    # rede viaria: pontes novas substituem as canonicas (geometria real da malha)
    rv = canon.setdefault("rede_viaria_camada_0", {})
    rv["pontes"] = canon["malha_urbana_citygen"]["pontes"]
    rv["malha_vigente"] = "malha_urbana_citygen"

    backup = os.path.join(tempfile.gettempdir(), "mapa_canonico_pre_citygen_backup.json")
    shutil.copy(args.canonico, backup)
    with open(args.canonico, "w", encoding="utf-8") as f:
        json.dump(canon, f, ensure_ascii=False, indent=2)
    print(f"[canonico] OK — backup em {backup}")
    print(f"[canonico] POIs realocados={len(pois_reloc)} mata_lotes={len(micro_lots)} trilhas={len(trilhas)} "
          f"subsolo_lotes={len(subsolo_lotes)} tuneis={len(tuneis)} faccoes={len(faccoes)}")


if __name__ == "__main__":
    main()
