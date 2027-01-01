#!/usr/bin/env python3
"""Etapa 9.5 do CityGenMapPlan — Nomeacao (agnostica) + adaptador de POIs.

Agnostico (qualquer projeto): nomeia bairros (celulas de 500 m da zona
urbana), ruas (cadeias da etapa 9, pools genericos de nomes) e numera
lotes ao longo de cada rua (impar/par por lado). Adaptador opcional e
separavel: liga POIs canonicos de um jogo externo (JSON com id/nome/
coordenada) aos lotes por tipo/distancia, exclusivo, sem travar lugar —
sem o arquivo, a etapa roda so com a nomeacao generica.
Saidas em data/mapa_city/nomeacao/: nomeacao.json, lotes_nomeados.json,
stats.json + previews completo/zoom.
"""
import argparse
import json
import math
import os
import random
import time
import unicodedata

import numpy as np
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0
CELL = 10.0

NOMES_BAIRRO = [
    "Centro", "Jardim Aurora", "Vila Esperanca", "Alto da Serra",
    "Jardim das Palmeiras", "Vila Nova", "Bela Vista", "Jardim Brasil",
    "Vila Progresso", "Alto do Mirante", "Jardim Primavera", "Vila Operaria",
    "Jardim Santa Rita", "Vila dos Pinheiros", "Jardim Europa",
    "Vila Industrial", "Jardim Atlantico", "Vila Esperanca II",
    "Alto Alegre", "Jardim Central", "Vila Sao Jose", "Jardim Horizonte",
    "Vila União", "Jardim das Flores",
]
# Decisao do Mestre (UPD-398/399): Casarao do Morro Velho em lote ALTO e
# de tamanho adequado — por REGRA (nao por id de lote, que muda a cada
# layout): o bairro Morro Velho e a celula de maior mediana de elevacao
# dos lotes, e o casarao cai no melhor lote dela (vizinhas se preciso)
# com area na faixa de 3-6 lotes comuns (mediana residencial da geracao),
# schema compativel e o maior elevacao; faixa alarga por passos se vazia.
CASARAO_FAIXA_MULT = (3.0, 6.0)
CASARAO_ALARGAMENTOS = (1.0, 1.5, 2.5, 4.0)
CORES_NOME = [
    "Palmeiras", "Jabuticaba", "Ipês", "Cedro", "Araucaria", "Mangueira",
    "Jacaranda", "Sibipiruna", "Figueira", "Paineira", "Abacateiro",
    "Limoeiro", "Pitangueira", "Cajueiro", "Goiabeira", "Laranjeira",
    "Macieira", "Pereira", "Nogueira", "Castanheira", "Oliveira",
    "Salgueiro", "Bambuzal", "Samambaia", "Orquideas", "Primaveras",
    "Hortensias", "Azaleias", "Begonias", "Geranios", "Jasmim",
    "Magnolia", "Quaresmeira", "Tipuana", "Flamboyant", "Seringueira",
]
SOBRENOMES = [
    "Almeida", "Barbosa", "Cardoso", "Dourado", "Esteves", "Ferreira",
    "Gomes", "Henriques", "Ibrahim", "Justino", "Kessler", "Lombardi",
    "Macedo", "Nogueira", "Oliveira", "Peçanha", "Queiroz", "Ribeiro",
    "Santos", "Teixeira", "Uchôa", "Vasconcelos", "Wanderley", "Xavier",
    "Yamamoto", "Zambrano", "Amaral", "Barros", "Campos", "Duarte",
    "Escobar", "Fonseca", "Grimaldi", "Haddad", "Iravo", "Junqueira",
    "Kowalski", "Lacerda",
]
# Adaptador canonico (generico): palavra-chave no id/nome -> schemas
# aceitos + tamanho minimo de lote esperado para o TIPO de lugar
# (auditoria UPD-388: POI grande ligado a lote de 125 m2 nao vale;
# sem lote do tamanho compativel, fica sem lote com motivo, nunca
# forcado). maxsoft: acima disso o lote e grande demais p/ o tipo
# (penalidade de score, nao corte duro).
REGRAS_POI = [
    (("CEMITERIO",), {"publico_grandes", "equipamento"}, 6000.0, None),
    (("ESTADIO",), {"equipamento", "publico_grandes"}, 10000.0, None),
    (("RODOVIARIA", "TERMINAL RODOVIARIO"),
     {"publico_grandes", "equipamento"}, 4000.0, None),
    (("SHOPPING",), {"publico_grandes", "equipamento", "comercial"},
     4000.0, None),
    (("USINA",), {"publico_grandes", "equipamento"}, 6000.0, None),
    (("PARQUE",), {"publico_grandes", "equipamento", "unico"}, 5000.0, None),
    (("HOSPITAL",), {"publico_grandes", "equipamento"}, 3000.0, None),
    (("CASARAO",), {"publico_grandes", "residencial"}, 2000.0, None),
    (("IGREJA", "CAPELA", "TEMPLO"),
     {"publico_grandes", "unico", "residencial"}, 1800.0, None),
    (("ESCOLA",), {"publico_grandes"}, 2000.0, None),
    (("PREFEITURA", "QUARTEL", "DELEGACIA", "MUSEU", "TEATRO", "BIBLIOTECA"),
     {"publico_grandes"}, 2000.0, None),
    (("FABRICA", "GALPAO", "OFICINA", "ESTACAO"),
     {"publico_grandes", "equipamento", "comercial"}, 1500.0, None),
    (("HOTEL", "ALBERGUE", "POUSADA", "MOTEL"),
     {"comercial", "publico_grandes"}, 1000.0, 5000.0),
    (("MERCADO", "EMPORIO"), {"comercial", "publico_grandes"}, 1000.0, 4000.0),
    (("COMERCIO", "LOJA", "FARMACIA", "FERRAGENS", "BAR", "RESTAURANTE",
      "LANCHONETE", "CAFE", "MERCEARIA", "PADARIA", "LOTERICA", "FLIPERAMA"),
     {"comercial"}, 150.0, 3500.0),
]
# POI de superficie (o lugar) x acesso/feature subterranea: so o lugar
# tem tamanho minimo duro; acesso usa o lote-endereco mais proximo.
SUB_PREFIXOS = ("AC_", "SUB_", "CAM_", "EST_", "ESCADARIA_", "USI_")
FEATURE_WORDS = ("ZELADOR", "CORETO", "BUEIRO", "ESCADARIA", "RELOGIO",
                 "QUADRA", "LAGO", "MIRANTE", "VESTIARIO", "PORTARIA",
                 "ACESSO", "BOCA DE LOBO", "TUNEL", "PORAO", "BUNKER",
                 "CRIPTA", "CASA DO", "TORRE")
RAIZES_CLUSTER = ("CEMITERIO", "CASARAO", "USINA")


def log(msg):
    print(f"[NOMES] {msg}", flush=True)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s))
                   if not unicodedata.combining(c)).upper()


def poi_point(poi):
    """Coordenada do POI em metros (aceita celulas de 50 m ou metros)."""
    c = poi.get("coordenada")
    if isinstance(c, list) and len(c) >= 2 and all(
            isinstance(v, (int, float)) for v in c[:2]):
        if max(abs(c[0]), abs(c[1])) <= 200:
            return float(c[0]) * 50 + 25, float(c[1]) * 50 + 25
        return float(c[0]), float(c[1])
    xr, yr = poi.get("x_range"), poi.get("y_range")
    if (isinstance(xr, list) and isinstance(yr, list)
            and len(xr) == 2 and len(yr) == 2):
        return ((xr[0] + xr[1]) / 2) * 50 + 25, ((yr[0] + yr[1]) / 2) * 50 + 25
    return None


def walk_pois(obj, out):
    if isinstance(obj, dict):
        if "id" in obj and "nome" in obj and poi_point(obj) is not None:
            out.append(obj)
        for v in obj.values():
            walk_pois(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_pois(v, out)


def _txt_poi(poi):
    return sem_acento(str(poi.get("id", "")) + " " + str(poi.get("nome", "")))


def schemas_aceitos(poi):
    txt = _txt_poi(poi)
    for chaves, schemas, _mn, _mx in REGRAS_POI:
        if any(sem_acento(ch) in txt for ch in chaves):
            return schemas
    return None


def eh_superficie(poi):
    pid = str(poi.get("id", "")).upper()
    return not pid.startswith(SUB_PREFIXOS)


def regra_tamanho(poi):
    """(categoria, schemas, area_min, area_max_soft) p/ o POI."""
    txt = _txt_poi(poi)
    if not eh_superficie(poi) or any(f in txt for f in FEATURE_WORDS):
        return ("acesso_feature", None, 120.0, None)
    for chaves, schemas, mn, mx in REGRAS_POI:
        if any(sem_acento(ch) in txt for ch in chaves):
            return ("/".join(chaves)[:28], schemas, mn, mx)
    return ("geral", None, 150.0, None)


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 9.5: nomeacao")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "streets.json"))
    ap.add_argument("--lots-pos", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--pois-canonicos", default=os.path.join(
        ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json"),
                    help="JSON canonico externo (adaptador); vazio desliga")
    ap.add_argument("--poi-raio-m", type=float, default=600.0)
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"),
                    help="DEM 10 m (preferencia de aclive p/ POI MORRO)")
    ap.add_argument("--subsolo", default=os.path.join(
        ROOT, "data", "mapa_city", "subsolo", "subsolo.json"),
                    help="ancora da Usina (margem do lago, etapa 11)")
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "mapa_city", "nomeacao"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "mapa_city", "nomeacao"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    rng = random.Random(args.seed)

    streets = json.load(open(args.streets, encoding="utf-8"))
    lots = json.load(open(args.lots_pos, encoding="utf-8"))
    _agua_rot = (np.load(args.agua) > 0) if os.path.exists(args.agua) else None
    urban = np.load(args.mapa_urbano) > 0
    rows = np.where(urban.any(axis=1))[0]
    cols = np.where(urban.any(axis=0))[0]
    ux0, ux1 = float(cols.min() * CELL), float((cols.max() + 1) * CELL)
    uy1, uy0 = MAP_M - float(rows.min() * CELL), MAP_M - float((rows.max() + 1) * CELL)

    from shapely.geometry import Polygon
    pols = {l["id"]: Polygon(l["pts"]) for l in lots}
    cen = {l["id"]: pols[l["id"]].centroid for l in lots}

    # ---------- bairros (celulas de 500 m) ----------
    nomes_bairro = NOMES_BAIRRO[:]
    rng.shuffle(nomes_bairro)
    bairros = []
    celula_do_lote = {}
    nb = 0
    gx = ux0
    while gx < ux1 - 1:
        gy = uy0
        while gy < uy1 - 1:
            ids = [l["id"] for l in lots
                   if gx <= cen[l["id"]].x < min(gx + 500.0, ux1)
                   and gy <= cen[l["id"]].y < min(gy + 500.0, uy1)]
            if ids:
                nome = nomes_bairro[nb % len(nomes_bairro)]
                if nb >= len(nomes_bairro):
                    nome = f"{nome} {nb // len(nomes_bairro) + 1}"
                bid = f"bairro:{nb}"
                bairros.append({
                    "id": bid, "nome": nome,
                    "celula_m": [gx, gy, min(gx + 500.0, ux1), min(gy + 500.0, uy1)],
                    "centro": [round(gx + 250.0, 1), round(gy + 250.0, 1)],
                    "lotes": ids,
                })
                for lid in ids:
                    celula_do_lote[lid] = bid
                nb += 1
            gy += 500.0
        gx += 500.0
    bairro_por_id = {b["id"]: b for b in bairros}
    # UPD-399/401: Morro Velho = celula POPULADA (>=100 lotes) de maior
    # mediana de elevacao dos lotes (centroide no DEM); desempate pela
    # ordem da celula. (sem o piso de lotes, uma celula de serra quase
    # vazia vencia — bairro de verdade tem gente)
    bid_morro_velho = None
    _dem_mv = None
    if os.path.exists(args.altura):
        _dem_mv = np.load(args.altura)
    def _elev_mv(x, y):
        if _dem_mv is None:
            return 0.0
        return float(_dem_mv[min(499, max(0, int((MAP_M - y) // 10.0))),
                              min(499, max(0, int(x // 10.0)))])
    if _dem_mv is not None:
        _melhor_med = None
        for _b_mv in bairros:
            if len(_b_mv["lotes"]) < 100:
                continue
            _med_mv = float(np.median(
                [_elev_mv(cen[_lid_mv].x, cen[_lid_mv].y)
                 for _lid_mv in _b_mv["lotes"]]))
            if _melhor_med is None or _med_mv > _melhor_med:
                _melhor_med = _med_mv
                bid_morro_velho = _b_mv["id"]
        if bid_morro_velho:
            bairro_por_id[bid_morro_velho]["nome"] = "Morro Velho"

    # ---------- nomes das ruas (cadeias) ----------
    combos = [f"{c} {s}" for c in CORES_NOME for s in SOBRENOMES]
    rng.shuffle(combos)
    prefixo = {"avenida_comum": "Avenida", "avenida_especial": "Via",
               "rua_interna": "Rua", "faixa_fileira": "Travessa",
               "perimetro": "Anel Perimetral"}
    ruas_nomeadas = []
    nome_por_rua = {}
    nos = {n["id"]: (float(n["x"]), float(n["y"]))
           for n in streets["grafo"]["nos"]}

    def pts_aresta(e):
        # polilinha fiel da aresta (avenida inteira / ramo de esqueleto);
        # o par de-para sozinho era corda reta que cortava lotes (UPD-384)
        if e.get("pts"):
            return [(float(x), float(y)) for x, y in e["pts"]]
        return [nos[e["de"]], nos[e["para"]]]
    for i, r in enumerate(streets["ruas"]):
        if r["classe"] == "perimetro":
            nome = "Anel Perimetral"
        else:
            nome = f"{prefixo.get(r['classe'], 'Rua')} {combos[i % len(combos)]}"
            if i >= len(combos):
                nome = f"{nome} {i // len(combos) + 1}"
        nome_por_rua[r["id"]] = nome
        pts = []
        for ei in r["arestas"]:
            e = streets["grafo"]["arestas"][ei]
            pts.extend(pts_aresta(e))
        mid = (sum(p[0] for p in pts) / len(pts),
               sum(p[1] for p in pts) / len(pts)) if pts else (0.0, 0.0)
        # UPD-401: rotulo nunca no meio do rio — se o ponto medio cair na
        # agua, usa o ponto das pts mais proximo dele que esteja em terra
        if pts and _agua_rot is not None:
            def _em_agua_rot(x, y):
                return bool(_agua_rot[min(499, max(0, int((MAP_M - y) // 10.0))),
                                       min(499, max(0, int(x // 10.0)))])
            if _em_agua_rot(mid[0], mid[1]):
                _terra = [p for p in pts if not _em_agua_rot(p[0], p[1])]
                if _terra:
                    mid = min(_terra, key=lambda p: (p[0] - mid[0]) ** 2
                              + (p[1] - mid[1]) ** 2)
                elif r["lotes_frente"]:
                    _cl = cen[r["lotes_frente"][0]]
                    mid = (_cl.x, _cl.y)
        ruas_nomeadas.append({
            "id": r["id"], "classe": r["classe"], "nome": nome,
            "comprimento_m": r["comprimento_m"], "largura_m": r["largura_m"],
            "arestas": r["arestas"], "ponto_medio": [round(mid[0], 1), round(mid[1], 1)],
            "bairro_id": celula_do_lote.get(min(
                r["lotes_frente"], key=lambda lid: cen[lid].distance(Point(mid)))
                if r["lotes_frente"] else None),
        })

    # ---------- numeracao dos lotes ----------
    aresta_rua = {}
    for r in streets["ruas"]:
        for ei in r["arestas"]:
            aresta_rua[ei] = r["id"]
    segs = []
    for e in streets["grafo"]["arestas"]:
        segs.append(LineString(pts_aresta(e)))
    tree_seg = STRtree(segs)
    disp_rua = {}
    for d in streets["lotes"]:
        if d.get("rua"):
            disp_rua[d["id"]] = d["rua"]
    for l in lots:
        if l["id"] in disp_rua:
            continue
        if l.get("frente_pts"):
            (x1, y1), (x2, y2) = l["frente_pts"]
            mid = Point((x1 + x2) / 2.0, (y1 + y2) / 2.0)
            j = int(tree_seg.nearest(mid))
            if segs[j].distance(mid) <= 30.0:
                disp_rua[l["id"]] = aresta_rua.get(j)
    lotes_por_rua = {}
    for lid, rid in disp_rua.items():
        if rid:
            lotes_por_rua.setdefault(rid, []).append(lid)
    numero = {}
    for rid, lids in lotes_por_rua.items():
        chain = next(r for r in ruas_nomeadas if r["id"] == rid)
        pts = []
        for ei in chain["arestas"]:
            e = streets["grafo"]["arestas"][ei]
            pts.extend(pts_aresta(e))
        arr = np.array(pts, dtype=float)
        ctr = arr.mean(axis=0)
        cov = np.cov((arr - ctr).T)
        _w, vecs = np.linalg.eigh(cov)
        eixo = vecs[:, -1]
        lados = {0: [], 1: []}
        for lid in lids:
            l = next(x for x in lots if x["id"] == lid)
            if l.get("frente_pts"):
                (x1, y1), (x2, y2) = l["frente_pts"]
                mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            else:
                mx, my = cen[lid].x, cen[lid].y
            proj = float((mx - ctr[0]) * eixo[0] + (my - ctr[1]) * eixo[1])
            lado = 0 if float(-(mx - ctr[0]) * eixo[1]
                              + (my - ctr[1]) * eixo[0]) >= 0 else 1
            lados[lado].append((proj, lid))
        for lado, lst in lados.items():
            lst.sort()
            for k, (_p, lid) in enumerate(lst):
                numero[lid] = 2 * k + 1 + lado
    lotes_out = []
    for l in lots:
        rid = disp_rua.get(l["id"])
        bid = celula_do_lote.get(l["id"])
        num = numero.get(l["id"])
        endereco = None
        if rid:
            endereco = (f"{nome_por_rua[rid]}, {num}" if num is not None
                        else f"{nome_por_rua[rid]} (sem numero)")
            if bid:
                endereco += f" — {bairro_por_id[bid]['nome']}"
        lotes_out.append({
            "id": l["id"], "schema": l["schema"],
            "area_m2": l["area_m2"], "pts": l["pts"],
            "frente_pts": l["frente_pts"], "classe_rua": l.get("classe_rua"),
            "disposicao": l["disposicao"], "porte": l.get("porte"),
            "rua_id": rid, "rua_nome": nome_por_rua.get(rid),
            "numero": num, "bairro_id": bid,
            "bairro_nome": bairro_por_id[bid]["nome"] if bid else None,
            "endereco": endereco, "poi_canonico": None,
        })

    # ---------- adaptador: POIs canonicos (opcional, externo) ----------
    # Passe 1 (superficie): tamanho minimo DURO por tipo de lugar,
    # estagios de raio 600/2000/4000 com penalidade de distancia alem
    # do primeiro estagio, schema compativel forte (+1200 se incomp.),
    # penalidade p/ lote grande demais p/ o tipo e bonus de elevacao
    # p/ POI de MORRO (aclive). Passe 2 (acessos/sub): clusters por raiz
    # (CEMITERIO/CASARAO ancoram no lote principal do lugar; USINA
    # ancora na margem do lago da etapa 11 — fora da malha, sem lote).
    ligados, sem_lote = [], []
    if args.pois_canonicos and os.path.exists(args.pois_canonicos):
        mapa = json.load(open(args.pois_canonicos, encoding="utf-8"))
        pois = []
        walk_pois(mapa, pois)
        dem = np.load(args.altura) if os.path.exists(args.altura) else None

        def elev_em(x, y):
            if dem is None:
                return 0.0
            r = min(499, max(0, int((MAP_M - y) // 10.0)))
            c = min(499, max(0, int(x // 10.0)))
            return float(dem[r, c])

        margem_usina = None
        if os.path.exists(args.subsolo):
            try:
                _sub = json.load(open(args.subsolo, encoding="utf-8"))
                _m = _sub.get("ancoras", {}).get("usina_margem_lago")
                if _m:
                    margem_usina = (float(_m[0]), float(_m[1]))
            except Exception:
                margem_usina = None
        pts_lot = [cen[l["id"]] for l in lotes_out]
        tree_c = STRtree(pts_lot)
        por_lote = {l["id"]: l for l in lotes_out}
        poi_usado, lote_usado = set(), set()
        motivo = {}

        def registra(pi, lid, dist, comp, centro_ref):
            poi = pois[pi]
            lot = por_lote[lid]
            poi_usado.add(pi)
            lote_usado.add(lid)
            lot["poi_canonico"] = poi.get("nome")
            cat, _sch, mn, _mx = regra_tamanho(poi)
            end = lot["endereco"]
            ligados.append({
                "poi_id": poi.get("id"), "poi_nome": poi.get("nome"),
                "lote_id": lid, "distancia_m": dist, "compativel": bool(comp),
                "endereco": end,
                "endereco_completo":
                    (f"{end} ({poi.get('nome')})" if end else poi.get("nome")),
                "lote_area_m2": round(float(lot["area_m2"]), 1),
                "categoria_tamanho": cat,
                "tamanho_min_esperado_m2": mn,
                "compativel_tamanho": bool(lot["area_m2"] >= mn),
                "elevacao_lote_m": round(elev_em(cen[lid].x, cen[lid].y), 1),
                "centro_referencia": [round(float(centro_ref[0]), 1),
                                      round(float(centro_ref[1]), 1)],
            })

        def candidatos(pi, centro, raio, area_min):
            p = Point(centro[0], centro[1])
            _cat, aceitos, _mn, mx = regra_tamanho(pois[pi])
            txt = _txt_poi(pois[pi])
            out = []
            for j in tree_c.query(p.buffer(raio)):
                lot = lotes_out[int(j)]
                if lot["id"] in lote_usado or lot["area_m2"] < area_min:
                    continue
                cc = cen[lot["id"]]
                dist = p.distance(cc)
                comp = aceitos is None or lot["schema"] in aceitos \
                    or lot["disposicao"] == "abandonado"
                score = dist + max(0.0, dist - args.poi_raio_m) * 1.0 \
                    + (0.0 if comp else 1200.0)
                if mx is not None and lot["area_m2"] > mx:
                    score += (lot["area_m2"] - mx) * 0.05
                if "MORRO" in txt:
                    score -= elev_em(cc.x, cc.y) * 3.0
                out.append((score, lot["id"], round(dist, 1), comp))
            out.sort()
            return out

        # pre-passe UPD-399: Casarao do Morro Velho POR REGRA (lote alto,
        # 3-6 lotes comuns) na celula Morro Velho (maior mediana de
        # elevacao) — antes de qualquer ligacao generica; faixa alarga
        # por passos e o escopo abre p/ vizinhas/todas se preciso.
        _pi_cas = next((i for i, p in enumerate(pois)
                        if p.get("id") == "LOC_NW_CASARAO"
                        and eh_superficie(p)), None)
        if _pi_cas is not None and bid_morro_velho:
            _poi_cas = pois[_pi_cas]
            _cat_c, _ace_c, _mn_c, _mx_c = regra_tamanho(_poi_cas)
            _areas_res = [float(l["area_m2"]) for l in lotes_out
                          if l["schema"] == "residencial"]
            _med_res = float(np.median(_areas_res)) if _areas_res else \
                float(np.median([float(l["area_m2"]) for l in lotes_out]))
            _rect_mv = bairro_por_id[bid_morro_velho]["celula_m"]
            _viz_mv = set()
            for _b_v in bairros:
                if _b_v["id"] == bid_morro_velho:
                    continue
                _r = _b_v["celula_m"]
                _dx = max(0.0, max(_rect_mv[0] - _r[2], _r[0] - _rect_mv[2]))
                _dy = max(0.0, max(_rect_mv[1] - _r[3], _r[1] - _rect_mv[3]))
                if (_dx * _dx + _dy * _dy) ** 0.5 <= 500.0:
                    _viz_mv.add(_b_v["id"])
            _escopos_cas = [
                ("celula_morro_velho",
                 [l for l in lotes_out if l["bairro_id"] == bid_morro_velho]),
                ("celula_e_vizinhas",
                 [l for l in lotes_out if l["bairro_id"] == bid_morro_velho
                  or l["bairro_id"] in _viz_mv]),
                ("todas", list(lotes_out)),
            ]
            _px_c, _py_c = poi_point(_poi_cas)
            _feito_cas = False
            # bairro primeiro, faixa depois (UPD-399): na celula Morro
            # Velho alarga a faixa antes de sair dela; vizinhas so com a
            # faixa certa ou alargada; o mapa todo e o ultimo recurso.
            _ordem_cas = [
                (_escopos_cas[0], 1.0), (_escopos_cas[0], 1.5),
                (_escopos_cas[0], 2.5), (_escopos_cas[0], 4.0),
                (_escopos_cas[1], 1.0), (_escopos_cas[1], 1.5),
                (_escopos_cas[1], 2.5), (_escopos_cas[1], 4.0),
                (_escopos_cas[2], 1.0), (_escopos_cas[2], 1.5),
                (_escopos_cas[2], 2.5), (_escopos_cas[2], 4.0),
            ]
            for (_nome_esc, _lots_esc), _mult_c in _ordem_cas:
                if _feito_cas:
                    break
                if True:
                    _lo_c = CASARAO_FAIXA_MULT[0] * _med_res / _mult_c
                    _hi_c = CASARAO_FAIXA_MULT[1] * _med_res * _mult_c
                    _cands_c = [
                        l for l in _lots_esc
                        if l["id"] not in lote_usado
                        and float(l["area_m2"]) >= _mn_c
                        and _lo_c <= float(l["area_m2"]) <= _hi_c
                        and (_ace_c is None or l["schema"] in _ace_c)]
                    if not _cands_c:
                        continue
                    if _mult_c == 1.0:
                        _esc_lot = max(
                            _cands_c,
                            key=lambda l: (elev_em(cen[l["id"]].x,
                                                   cen[l["id"]].y),
                                           float(l["area_m2"])))
                    else:
                        _centro_c = float(np.sqrt(
                            CASARAO_FAIXA_MULT[0] * CASARAO_FAIXA_MULT[1])
                            * _med_res)
                        _esc_lot = min(
                            _cands_c,
                            key=lambda l: (
                                abs(float(np.log(
                                    float(l["area_m2"]) / _centro_c))),
                                -elev_em(cen[l["id"]].x, cen[l["id"]].y)))
                    registra(_pi_cas, _esc_lot["id"],
                             round(float(Point(_px_c, _py_c).distance(
                                 cen[_esc_lot["id"]])), 1),
                             True, (_px_c, _py_c))
                    ligados[-1]["fixado_por_decisao"] = True
                    ligados[-1]["regra_casarao"] = {
                        "mediana_residencial_m2": round(_med_res, 1),
                        "faixa_m2": [round(_lo_c, 1), round(_hi_c, 1)],
                        "escopo": _nome_esc,
                        "bairro_alvo": bid_morro_velho,
                    }
                    _feito_cas = True
                    break
        # passe 1: lugares de superficie (tamanho duro, estagios)
        for pi, poi in enumerate(pois):
            if pi in poi_usado or not eh_superficie(poi):
                continue
            _cat, _sch, mn, _mx = regra_tamanho(poi)
            if "USINA" in _txt_poi(poi):
                motivo[pi] = "ancora_lago_fora_da_malha_urbana"
                continue
            px, py = poi_point(poi)
            achou = False
            for raio in (args.poi_raio_m, 2000.0, 4000.0):
                cands = candidatos(pi, (px, py), raio, mn)
                # exclusivo global: so aceita se o lote ainda nao saiu
                # p/ outro POI de superficie de score menor — a ordem de
                # varredura e por estagio; conflitos raros caem no passe 2
                livres = [c for c in cands if c[1] not in lote_usado]
                if livres:
                    _s, lid, dist, comp = livres[0]
                    registra(pi, lid, dist, comp, (px, py))
                    achou = True
                    break
            if not achou:
                motivo[pi] = ("sem_lote_de_tamanho_compativel" if mn > 150.0
                              else "sem_lote_no_raio")
        # ancora principal por raiz (lote do lugar ja ligado)
        centro_raiz = {}
        lig_por_id = {l["poi_id"]: l for l in ligados}
        for raiz in RAIZES_CLUSTER:
            for poi in pois:
                if eh_superficie(poi) and raiz in _txt_poi(poi) \
                        and poi.get("id") in lig_por_id:
                    lid = lig_por_id[poi.get("id")]["lote_id"]
                    centro_raiz[raiz] = (cen[lid].x, cen[lid].y)
                    break
        # passe 2: acessos/features subterraneas ancorados no cluster
        for pi, poi in enumerate(pois):
            if eh_superficie(poi):
                continue
            txt = _txt_poi(poi)
            centro = None
            fora_malha = False
            for raiz in RAIZES_CLUSTER:
                if raiz in txt:
                    if raiz == "USINA" and margem_usina is not None:
                        centro = margem_usina
                        fora_malha = True
                    elif raiz in centro_raiz:
                        centro = centro_raiz[raiz]
                    break
            if centro is None:
                centro = poi_point(poi)
            achou = False
            for raio in (600.0, 1500.0):
                cands = candidatos(pi, centro, raio, 120.0)
                livres = [c for c in cands if c[1] not in lote_usado]
                if livres:
                    _s, lid, dist, comp = livres[0]
                    if fora_malha and dist > 1000.0:
                        break  # nao forca lote urbano longe da barragem
                    registra(pi, lid, dist, comp, centro)
                    achou = True
                    break
            if not achou:
                motivo[pi] = ("ancora_lago_fora_da_malha_urbana" if fora_malha
                              else "sem_lote_no_raio")
        for pi, poi in enumerate(pois):
            if pi not in poi_usado:
                sem_lote.append({"poi_id": poi.get("id"),
                                 "poi_nome": poi.get("nome"),
                                 "motivo": motivo.get(pi, "sem_lote_no_raio")})
        log(f"POIs canonicos: {len(pois)} lidos, {len(ligados)} ligados, "
            f"{len(sem_lote)} sem lote (motivos: "
            f"{ {m: sum(1 for s in sem_lote if s['motivo'] == m) for m in set(s['motivo'] for s in sem_lote)} })")
    else:
        log("POIs canonicos: nenhum arquivo (modo agnostico puro)")

    nomeacao = {
        "etapa": "nomeacao (CityGenMapPlan etapa 9.5)",
        "seed": args.seed,
        "agnostico": True,
        "bairros": bairros,
        "ruas": ruas_nomeadas,
        "lotes": [{
            "id": l["id"], "rua_id": l["rua_id"], "rua_nome": l["rua_nome"],
            "numero": l["numero"], "bairro_id": l["bairro_id"],
            "bairro_nome": l["bairro_nome"], "endereco": l["endereco"],
            "poi_canonico": l["poi_canonico"],
        } for l in lotes_out],
        "pois_canonicos_ligados": ligados,
        "pois_sem_lote": sem_lote,
    }
    with open(os.path.join(args.out, "nomeacao.json"), "w", encoding="utf-8") as f:
        json.dump(nomeacao, f, ensure_ascii=False)
    with open(os.path.join(args.out, "lotes_nomeados.json"), "w",
              encoding="utf-8") as f:
        json.dump(lotes_out, f, ensure_ascii=False)
    stats = {
        "etapa": "nomeacao (CityGenMapPlan etapa 9.5)",
        "seed": args.seed,
        "resumo": {
            "bairros": len(bairros), "ruas": len(ruas_nomeadas),
            "lotes": len(lotes_out),
            "lotes_numerados": sum(1 for l in lotes_out if l["numero"] is not None),
            "lotes_sem_numero": sum(1 for l in lotes_out if l["numero"] is None),
            "pois_canonicos_ligados": len(ligados),
            "pois_sem_lote": len(sem_lote),
            "pois_sem_lote_por_motivo": {
                m: sum(1 for s in sem_lote if s["motivo"] == m)
                for m in sorted(set(s.get("motivo", "?") for s in sem_lote))},
            "pois_superficie_abaixo_do_minimo": sum(
                1 for l in ligados if not l["compativel_tamanho"]),
        },
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"bairros={len(bairros)} ruas={len(ruas_nomeadas)} "
        f"numerados={stats['resumo']['lotes_numerados']}/"
        f"{len(lotes_out)} pois_ligados={len(ligados)}")

    # ---------- previews ----------
    from PIL import Image, ImageDraw
    cores_schema = [(240, 220, 150), (240, 180, 90), (230, 130, 70),
                    (210, 90, 60), (190, 60, 120)]
    def cor_area(a):
        return cores_schema[0] if a < 250 else cores_schema[1] if a < 500 \
            else cores_schema[2] if a < 1000 else cores_schema[3] if a < 2500 \
            else cores_schema[4]
    cores_cadeia = {"avenida_comum": (150, 150, 150),
                    "avenida_especial": (225, 50, 170),
                    "rua_interna": (0, 235, 90),
                    "faixa_fileira": (0, 200, 70),
                    "perimetro": (255, 120, 0)}
    por_id_lote = {l["id"]: l for l in lotes_out}
    # preview desenha os POLIGONOS das fontes (trechos_fonte), nao a linha
    # do grafo: linha de 12 m sobre esqueleto pintava sobre lotes onde o
    # poligono e mais largo que a faixa (UPD-384); poligono+rastro de lote
    # por cima = rua so aparece no vao, como na etapa 9
    trechos_poly = []
    for t in streets["trechos_fonte"]:
        for rings in t["poligono"]:
            if not rings:
                continue
            try:
                pg = Polygon(rings[0], holes=rings[1:] or None)
            except Exception:
                continue
            if pg.is_valid and not pg.is_empty:
                trechos_poly.append((t["classe"], pg))
    def desenha(w_px, ox, oy, scale, rotulos=True):
        import cv2 as _cv2
        img = Image.new("RGB", (w_px, w_px), (18, 28, 20))
        def T(x, y):
            return ((x - ox) * scale, (MAP_M - y - oy) * scale)
        x_lo, x_hi = ox, ox + w_px / scale
        y_hi, y_lo = MAP_M - oy, MAP_M - oy - w_px / scale
        arr = np.asarray(img).astype(np.float32)
        for classe_t, pg in trechos_poly:
            b = pg.bounds
            if b[2] < x_lo or b[0] > x_hi or b[3] < y_lo or b[1] > y_hi:
                continue
            cor = np.array(cores_cadeia[classe_t], dtype=np.float32)
            subs = [pg] if isinstance(pg, Polygon) else list(pg.geoms)
            for sub in subs:
                m = np.zeros((w_px, w_px), np.uint8)
                ext = np.array([T(x, y) for x, y in sub.exterior.coords],
                               dtype=np.int32)
                _cv2.fillPoly(m, [ext], 1)
                for hole in sub.interiors:
                    hp = np.array([T(x, y) for x, y in hole.coords],
                                  dtype=np.int32)
                    _cv2.fillPoly(m, [hp], 0)
                arr[m > 0] = cor
        img = Image.fromarray(arr.astype(np.uint8))
        d = ImageDraw.Draw(img)
        for l in lotes_out:
            d.polygon([T(float(x), float(y)) for x, y in l["pts"]],
                      fill=cor_area(l["area_m2"]), outline=(30, 30, 30))
        for l in lotes_out:
            if l.get("frente_pts"):
                (x1, y1), (x2, y2) = l["frente_pts"]
                d.line([T(float(x1), float(y1)), T(float(x2), float(y2))],
                       fill=(255, 255, 0), width=max(1, int(round(scale))))
        if rotulos:
            for b in bairros:
                cx, cy = b["centro"]
                px, py = T(cx, cy)
                if 0 <= px < w_px and 0 <= py < w_px:
                    d.text((px - 30, py - 5), b["nome"], fill=(255, 255, 255))
            for r in ruas_nomeadas:
                mx, my = r["ponto_medio"]
                px, py = T(mx, my)
                if 0 <= px < w_px and 0 <= py < w_px:
                    d.text((px + 3, py - 4), r["nome"], fill=(255, 255, 255))
            for l in lotes_out:
                if l["numero"] is not None:
                    c = cen[l["id"]]
                    px, py = T(c.x, c.y)
                    if 0 <= px < w_px and 0 <= py < w_px:
                        d.text((px - 4, py - 4), str(l["numero"]),
                               fill=(0, 0, 0))
            for li in ligados:
                c = cen[li["lote_id"]]
                px, py = T(c.x, c.y)
                if 0 <= px < w_px and 0 <= py < w_px:
                    d.ellipse([px - 4, py - 4, px + 4, py + 4],
                              fill=(255, 0, 200))
                    d.text((px + 6, py - 4), str(li["poi_nome"])[:28],
                           fill=(255, 0, 200))
        d.rectangle([T(ux0, uy1), T(ux1, uy0)], outline=(255, 230, 0), width=3)
        return img
    desenha(1500, 0.0, 0.0, 0.3, rotulos=False).save(
        os.path.join(args.preview_dir, "preview_nomeacao.png"))
    desenha(1080, 235.0, 3065.0, 1.2).save(
        os.path.join(args.preview_dir, "preview_nomeacao_zoom.png"))
    # alta resolucao (3 px/m) da regiao circulada pelo Mestre (UPD-384):
    # mesma janela do preview_pixel_zoom_alta.png da etapa 10
    desenha(1320, 680.0, 3480.0, 3.0).save(
        os.path.join(args.preview_dir, "preview_nomeacao_zoom_alta.png"))
    log(f"previews em {args.preview_dir} tempo={time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
