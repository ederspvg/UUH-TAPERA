#!/usr/bin/env python3
"""Etapa 9.5 do CityGenMapPlan — Nomeacao (agnostica) + adaptador de POIs.

Agnostico (qualquer projeto): nomeia bairros (celulas de 500 m da zona
urbana), ruas (cadeias da etapa 9, pools genericos de nomes) e numera
lotes ao longo de cada rua (impar/par por lado). Adaptador opcional e
separavel: liga POIs canonicos de um jogo externo (JSON com id/nome/
coordenada) aos lotes por tipo/distancia, exclusivo, sem travar lugar —
sem o arquivo, a etapa roda so com a nomeacao generica.
Saidas em data/rerun2/nomeacao/: nomeacao.json, lotes_nomeados.json,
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
# Adaptador canonico (generico): palavra-chave no id/nome -> schemas aceitos.
REGRAS_POI = [
    (("RODOVIARIA", "TERMINAL RODOVIARIO"), {"equipamento", "publico_grandes"}),
    (("BIBLIOTECA", "ESCOLA", "PREFEITURA", "HOSPITAL", "MUSEU", "TEATRO",
      "CEMITERIO", "IGREJA", "ESTADIO", "QUARTEL", "Delegacia".upper()),
     {"publico_grandes", "equipamento"}),
    (("MERCADO", "EMPORIO", "LOJA", "COMERCIO", "FARMACIA", "FERRAGENS"),
     {"comercial"}),
    (("BAR", "RESTAURANTE", "LANCHONETE", "CAFE"), {"comercial"}),
    (("HOTEL", "ALBERGUE", "POUSADA"), {"comercial", "publico_grandes"}),
]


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


def schemas_aceitos(poi):
    txt = sem_acento(str(poi.get("id", "")) + " " + str(poi.get("nome", "")))
    for chaves, schemas in REGRAS_POI:
        if any(sem_acento(ch) in txt for ch in chaves):
            return schemas
    return None


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 9.5: nomeacao")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "rerun2", "ruas_emergentes", "streets.json"))
    ap.add_argument("--lots-pos", default=os.path.join(
        ROOT, "data", "rerun2", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "rerun2", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--pois-canonicos", default=os.path.join(
        ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json"),
                    help="JSON canonico externo (adaptador); vazio desliga")
    ap.add_argument("--poi-raio-m", type=float, default=600.0)
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "rerun2", "nomeacao"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "rerun2", "nomeacao"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    rng = random.Random(args.seed)

    streets = json.load(open(args.streets, encoding="utf-8"))
    lots = json.load(open(args.lots_pos, encoding="utf-8"))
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
        if rid and num is not None:
            endereco = f"{nome_por_rua[rid]}, {num}"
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
    ligados, sem_lote = [], []
    if args.pois_canonicos and os.path.exists(args.pois_canonicos):
        mapa = json.load(open(args.pois_canonicos, encoding="utf-8"))
        pois = []
        walk_pois(mapa, pois)
        pts_lot = [cen[l["id"]] for l in lotes_out]
        tree_c = STRtree(pts_lot)
        cand_all = []
        for pi, poi in enumerate(pois):
            px, py = poi_point(poi)
            p = Point(px, py)
            aceitos = schemas_aceitos(poi)
            for j in tree_c.query(p.buffer(args.poi_raio_m)):
                lot = lotes_out[int(j)]
                dist = p.distance(cen[lot["id"]])
                comp = aceitos is None or lot["schema"] in aceitos \
                    or lot["disposicao"] == "abandonado"
                score = dist + (0.0 if comp else 300.0)
                cand_all.append((score, pi, lot["id"], round(dist, 1), comp))
        cand_all.sort()
        poi_usado, lote_usado = set(), set()
        por_lote = {l["id"]: l for l in lotes_out}
        for score, pi, lid, dist, comp in cand_all:
            if pi in poi_usado or lid in lote_usado:
                continue
            poi_usado.add(pi)
            lote_usado.add(lid)
            poi = pois[pi]
            por_lote[lid]["poi_canonico"] = poi.get("nome")
            ligados.append({
                "poi_id": poi.get("id"), "poi_nome": poi.get("nome"),
                "lote_id": lid, "distancia_m": dist, "compativel": bool(comp),
                "endereco": por_lote[lid]["endereco"],
            })
        for pi, poi in enumerate(pois):
            if pi not in poi_usado:
                sem_lote.append({"poi_id": poi.get("id"),
                                 "poi_nome": poi.get("nome")})
        log(f"POIs canonicos: {len(pois)} lidos, {len(ligados)} ligados, "
            f"{len(sem_lote)} sem lote no raio")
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
