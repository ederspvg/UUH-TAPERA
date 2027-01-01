#!/usr/bin/env python3
"""Etapa 11 do CityGenMapPlan — Subsolo Emergente.

Gera os niveis subterraneos SOMENTE dos estratos canonicos de Tapera
(camada canonica `camadas_subterraneas_e_rede_labirintica`): esgoto/
galerias -1/-2, servico do Ramal -2, criptas do Cemiterio -2, porao -1
e bunker -2 do Casarao, porao da CM7 -1, Catacumbas -3/-8/-12 e Usina
Atlantica -3/-20/-38 — um nivel representativo por estrato, com a
faixa z canonica guardada no dado. Coordenadas canonicas sao ancoras
aproximadas (a cidade foi gerada de novo): cada sistema e realocado
pela logica do mapa atual (Usina na margem oeste do grande lago do
leste/Serra do Mar; Catacumbas a partir do Cemiterio para leste;
esgoto sob a zona urbana; servico do Ramal sob o corredor da 9.6) e o
desvio e registrado no stats. Cada nivel tem area propria (nao se
limita a malha urbana), estilo de caminhada das formigas (ortogonal/
reto/natural), tuneis, camaras por tipo, entradas de superficie e
conexoes verticais entre niveis proximos.
Saidas em data/mapa_city/subsolo/: subsolo.json, stats.json + previews.
"""
import argparse
import json
import math
import os
import random
import time
import unicodedata

import numpy as np
from shapely.geometry import LineString, MultiPolygon, Polygon, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0
PASSO = 5.0

# dims de camara por tipo: ((min_l, min_p), (max_l, max_p), cap)
CAMARAS = {
    "esgoto": ((4.0, 4.0), (10.0, 6.0), 60),
    "galeria_ramal": ((5.0, 3.0), (12.0, 5.0), 25),
    "catacumbas": ((6.0, 4.0), (15.0, 8.0), 35),
    "criptas": ((5.0, 3.0), (12.0, 6.0), 20),
    "bunker": ((8.0, 6.0), (20.0, 12.0), 12),
    "porao": ((8.0, 6.0), (18.0, 10.0), 6),
    "laboratorio": ((10.0, 8.0), (30.0, 20.0), 30),
    "usina": ((10.0, 8.0), (30.0, 20.0), 30),
}


def log(msg):
    print(f"[SUBSOLO] {msg}", flush=True)


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s))
                   if not unicodedata.combining(c)).upper()


def clip_area(poly, area):
    caixa = Polygon([(area[0], area[1]), (area[2], area[1]),
                     (area[2], area[3]), (area[0], area[3])])
    g = poly.intersection(caixa)
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda p: p.area) if g.geoms else g
    return g


def ancora_poi(ligados, lotes_by_id, chaves):
    """Centroide do lote ligado ao POI canonico (primeiro que casar)."""
    for li in ligados:
        txt = sem_acento(li.get("poi_id", "") + " " + li.get("poi_nome", ""))
        if any(sem_acento(c) in txt for c in chaves):
            lot = lotes_by_id.get(li["lote_id"])
            if lot:
                xs = [p[0] for p in lot["pts"]]
                ys = [p[1] for p in lot["pts"]]
                return (sum(xs) / len(xs), sum(ys) / len(ys)), li
    return None, None


def lago_leste(classes_png):
    """Margem oeste do maior sistema de agua a leste (x>3000): a Usina."""
    import cv2
    from PIL import Image
    cls = np.array(Image.open(classes_png))
    agua = (cls == 1).astype(np.uint8)
    n, lab, stats, cen = cv2.connectedComponentsWithStats(agua, 8)
    melhor = None
    for i in range(1, n):
        cx, cy = cen[i]
        if cx > 3000 and (melhor is None or stats[i, 4] > stats[melhor, 4]):
            melhor = i
    cy = int(round(cen[melhor][1]))
    linha = np.where(lab[cy] == melhor)[0]
    margem_x = float(linha.min()) if len(linha) else float(cen[melhor][0])
    return (margem_x, MAP_M - cy * 1.0), {
        "componente_px": int(stats[melhor, 4]),
        "centroide_m": [round(float(cen[melhor][0]), 1),
                         round(MAP_M - float(cen[melhor][1]), 1)]}


def camara_poly(cxx, cyy, ang, comp, prof, forma, rng):
    if forma == "irregular":
        pts = []
        nv = 10
        fatores = [rng.uniform(0.68, 1.32) for _ in range(nv)]
        fatores = [(fatores[i - 1] + 2 * fatores[i] + fatores[(i + 1) % nv]) / 4.0
                   for i in range(nv)]
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(nv):
            t = 2 * math.pi * i / nv
            lx = math.cos(t) * comp / 2.0 * fatores[i]
            ly = math.sin(t) * prof / 2.0 * fatores[i]
            pts.append((cxx + lx * ca - ly * sa, cyy + lx * sa + ly * ca))
        return Polygon(pts)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for a, b in ((-comp / 2, -prof / 2), (comp / 2, -prof / 2),
                 (comp / 2, prof / 2), (-comp / 2, prof / 2)):
        pts.append((cxx + a * ca - b * sa, cyy + a * sa + b * ca))
    return Polygon(pts)


def gerar_nivel(cfg, rng, sementes, area):
    """Formigas do nivel: tuneis (polilinhas) + camaras, dentro da area."""
    x0, y0, x1, y1 = area
    nx = max(2, int((x1 - x0) / PASSO))
    ny = max(2, int((y1 - y0) / PASSO))
    visitado = np.zeros((ny, nx), bool)
    estilo = cfg["estilo"]
    tipo = cfg["tipo"]
    (dl0, dp0), (dl1, dp1), cap_cam = CAMARAS[tipo]
    max_ag = cfg["agentes"]
    fila = []
    for (sx, sy) in sementes:
        ang = rng.randrange(4) * math.pi / 2 if estilo == "ortogonal" \
            else rng.uniform(0, 2 * math.pi)
        fila.append([sx, sy, ang, [(sx, sy)], rng.randrange(10, 30),
                     (rng.uniform(x0 + 30, x1 - 30), rng.uniform(y0 + 30, y1 - 30)),
                     rng.randrange(25, 55)])
    camaras = []
    tuneis_pts = []
    total_ag = len(fila)
    dens = {"esgoto": 7500, "galeria_ramal": 3200, "catacumbas": 10800,
            "criptas": 9400, "bunker": 8900, "porao": 6900,
            "laboratorio": 12000, "usina": 7600}[tipo]
    orcamento = [dens * (x1 - x0) * (y1 - y0) / 1e6]  # metros de tunel no nivel
    idx = 0
    while idx < len(fila):
        ag = fila[idx]
        idx += 1
        x, y, ang, caminho, seg_rest, dest, prox_cam = ag
        for _passo in range(cfg["passos"]):
            if orcamento[0] <= 0:
                break
            orcamento[0] -= PASSO
            if estilo == "natural":
                ang += rng.gauss(0, 0.30)
            # candidatos de direcao
            if estilo == "ortogonal":
                candidatas = [ang, ang + math.pi / 2, ang - math.pi / 2]
            elif estilo == "reto":
                candidatas = [ang, ang + 0.35, ang - 0.35,
                              ang + math.pi / 2, ang - math.pi / 2]
            else:
                candidatas = [ang + d for d in
                              (0.0, 0.4, -0.4, 0.9, -0.9, 1.8, -1.8)]
            melhor = None
            d_ant = math.hypot(dest[0] - x, dest[1] - y)
            for ca in candidatas:
                px = x + math.cos(ca) * PASSO
                py = y + math.sin(ca) * PASSO
                if not (x0 + 8 <= px <= x1 - 8 and y0 + 8 <= py <= y1 - 8):
                    continue
                cel = (min(ny - 1, max(0, int((py - y0) / PASSO))),
                       min(nx - 1, max(0, int((px - x0) / PASSO))))
                novidade = 0.0 if visitado[cel] else 3.0
                alinh = 1.8 * math.cos((ca - ang + math.pi) % (2 * math.pi) - math.pi)
                prog = (d_ant - math.hypot(dest[0] - px, dest[1] - py)) * 0.16
                score = novidade + alinh + prog + rng.uniform(0, 0.6)
                if melhor is None or score > melhor[0]:
                    melhor = (score, ca, px, py, cel)
            if melhor is None:
                break
            _s, ang, x, y, cel = melhor
            visitado[cel] = True
            caminho.append((x, y))
            seg_rest -= 1
            prox_cam -= 1
            if math.hypot(dest[0] - x, dest[1] - y) < 20.0:
                dest = (rng.uniform(x0 + 30, x1 - 30),
                        rng.uniform(y0 + 30, y1 - 30))
                ag[5] = dest
            # camara ao longo do caminho
            if prox_cam <= 0 and len(camaras) < cap_cam:
                prox_cam = rng.randrange(30, 70) if tipo in ("usina", "laboratorio") \
                    else rng.randrange(22, 48)
                comp = rng.uniform(dl0, dl1)
                prof = rng.uniform(dp0, dp1)
                if estilo == "ortogonal":
                    c_ang = round(ang / (math.pi / 2)) * (math.pi / 2)
                    forma = "retangular"
                elif estilo == "natural":
                    c_ang = ang
                    forma = "irregular" if rng.random() < 0.7 else "retangular"
                else:
                    c_ang = ang
                    forma = "retangular"
                poly = camara_poly(x, y, c_ang, comp, prof, forma, rng)
                g = clip_area(poly, area)
                if not g.is_empty and isinstance(g, Polygon) and g.area >= 25.0:
                    camaras.append({
                        "centro": [round(x, 1), round(y, 1)],
                        "forma": forma, "area_m2": round(float(g.area), 1),
                        "pts": [[round(float(px), 1), round(float(py), 1)]
                                for px, py in g.exterior.coords[:-1]],
                    })
            # fim de segmento: virar / ramificar
            if seg_rest <= 0:
                seg_rest = rng.randrange(6, 25)
                if estilo == "ortogonal":
                    r = rng.random()
                    if r < 0.25:
                        ang += math.pi / 2
                    elif r < 0.5:
                        ang -= math.pi / 2
                elif estilo == "reto":
                    r = rng.random()
                    if r < 0.12:
                        ang += rng.choice([math.pi / 2, -math.pi / 2])
                    elif r < 0.32:
                        ang += rng.uniform(-0.45, 0.45)
                else:
                    if rng.random() < 0.45:
                        ang += rng.uniform(-2.4, 2.4)
                if total_ag < int(max_ag * 2.2) and rng.random() < 0.30:
                    total_ag += 1
                    bang = ang + rng.choice([math.pi / 2, -math.pi / 2]) \
                        if estilo != "natural" else \
                        ang + rng.uniform(0.9, 2.2) * rng.choice([1, -1])
                    fila.append([x, y, bang, [(x, y)], rng.randrange(8, 22),
                                 (rng.uniform(x0 + 30, x1 - 30),
                                  rng.uniform(y0 + 30, y1 - 30)),
                                 rng.randrange(30, 70)])
        if len(caminho) >= 4:
            tuneis_pts.append(caminho)
    tuneis = []
    tol = {"ortogonal": 1.2, "reto": 2.0, "natural": 2.5}[estilo]
    for cam in tuneis_pts:
        ls = LineString(cam)
        if ls.length < 20.0:
            continue
        simp = ls.simplify(tol, preserve_topology=False)
        if simp.is_empty or simp.length < 15.0:
            continue
        pts = [[round(float(px), 1), round(float(py), 1)]
               for px, py in simp.coords]
        tuneis.append({"pts": pts, "comprimento_m": round(float(simp.length), 1)})
    return tuneis, camaras


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 11: subsolo")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction,
                    default=True)
    ap.add_argument("--nomeacao", default=os.path.join(
        ROOT, "data", "mapa_city", "nomeacao", "nomeacao.json"))
    ap.add_argument("--lotes-nomeados", default=os.path.join(
        ROOT, "data", "mapa_city", "nomeacao", "lotes_nomeados.json"))
    ap.add_argument("--lots-pos", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "streets.json"))
    ap.add_argument("--ramal", default=os.path.join(
        ROOT, "data", "mapa_city", "ramal", "ramal.json"))
    ap.add_argument("--classes-png", default=os.path.join(
        ROOT, "data", "mapa_city", "pixel_map_1m", "mapa_classes_1m.png"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "mapa_city", "subsolo"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "mapa_city", "subsolo"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    if not args.ativo:
        json.dump({"ativo": False, "niveis": [], "conexoes_verticais": []},
                  open(os.path.join(args.out, "subsolo.json"), "w",
                       encoding="utf-8"), ensure_ascii=False)
        json.dump({"etapa": "subsolo emergente (CityGenMapPlan etapa 11)",
                   "ativo": False, "seed": args.seed, "resumo": {"niveis": 0}},
                  open(os.path.join(args.out, "stats.json"), "w",
                       encoding="utf-8"), ensure_ascii=False, indent=1)
        log("desativado (--no-ativo)")
        return

    nomeacao = json.load(open(args.nomeacao, encoding="utf-8"))
    lots_named = json.load(open(args.lotes_nomeados, encoding="utf-8"))
    by_id = {l["id"]: l for l in lots_named}
    ligados = nomeacao["pois_canonicos_ligados"]
    streets = json.load(open(args.streets, encoding="utf-8"))
    ramal = json.load(open(args.ramal, encoding="utf-8")) \
        if os.path.exists(args.ramal) else {"estruturas": [], "eixo": []}
    lots_pos = json.load(open(args.lots_pos, encoding="utf-8"))

    cem, _ = ancora_poi(ligados, by_id, ["CEMITERIO"])
    cem = cem or (1173.0, 3641.0)
    cas, _ = ancora_poi(ligados, by_id, ["CASARAO", "CASARA"])
    cas = cas or (1022.0, 1021.0)
    cm7 = next(((e["centro"][0], e["centro"][1]) for e in ramal["estruturas"]
                if e["id"] == "RAMAL_CM7"), (2240.0, 2700.0))
    margem, lago_info = lago_leste(args.classes_png)
    area_usina = [min(4999.0, max(0.0, margem[0] - 250.0)),
                  min(4999.0, max(0.0, margem[1] - 700.0)),
                  min(4999.0, margem[0] + 1250.0),
                  min(4999.0, margem[1] + 700.0)]
    area_cat = [max(0.0, cem[0] - 250.0), max(0.0, cem[1] - 250.0),
                min(4999.0, cem[0] + 1500.0), min(4999.0, cem[1] + 700.0)]

    def caixa(cx, cy, dx, dy):
        return [max(0.0, cx - dx), max(0.0, cy - dy),
                min(4999.0, cx + dx), min(4999.0, cy + dy)]

    NIVEIS = [
        {"sistema": "esgoto", "nome": "Galerias Pluviais (superficie)",
         "nivel": -1, "z_faixa": [-2, -1], "tipo": "esgoto",
         "estilo": "ortogonal", "area": [500.0, 500.0, 2000.0, 4500.0],
         "agentes": 46, "passos": 420, "chaves_poi": ["RODOVIARIA", "SHOPPING", "PREFEITURA", "ESTACAO", "PARQUE"]},
        {"sistema": "esgoto", "nome": "Coletores de Esgoto",
         "nivel": -2, "z_faixa": [-2, -1], "tipo": "esgoto",
         "estilo": "ortogonal", "area": [500.0, 500.0, 2000.0, 4500.0],
         "agentes": 40, "passos": 420, "chaves_poi": ["RODOVIARIA", "SHOPPING", "PREFEITURA", "ESTACAO"]},
        {"sistema": "ramal", "nome": "Galerias de Servico do Ramal",
         "nivel": -2, "z_faixa": [-2, -1], "tipo": "galeria_ramal",
         "estilo": "reto", "area": [2030.0, 450.0, 2700.0, 4600.0],
         "agentes": 30, "passos": 380, "chaves_poi": ["ESTACAO"], "ramal": True},
        {"sistema": "criptas", "nome": "Criptas Profundas do Cemiterio",
         "nivel": -2, "z_faixa": [-2, -1], "tipo": "criptas",
         "estilo": "ortogonal", "area": caixa(cem[0], cem[1], 400, 400),
         "agentes": 18, "passos": 300, "chaves_poi": ["CEMITERIO"]},
        {"sistema": "casarao", "nome": "Porao do Casarao",
         "nivel": -1, "z_faixa": [-1, -1], "tipo": "porao",
         "estilo": "reto", "area": caixa(cas[0], cas[1], 300, 300),
         "agentes": 10, "passos": 220, "chaves_poi": ["CASARAO", "CASARA"]},
        {"sistema": "casarao", "nome": "Bunker Secreto do Casarao",
         "nivel": -2, "z_faixa": [-2, -2], "tipo": "bunker",
         "estilo": "ortogonal", "area": caixa(cas[0], cas[1], 375, 375),
         "agentes": 16, "passos": 300, "chaves_poi": ["CASARAO", "CASARA"]},
        {"sistema": "cm7", "nome": "Porao da Casa de Maquina n7 & Cofre",
         "nivel": -1, "z_faixa": [-1, -1], "tipo": "laboratorio",
         "estilo": "ortogonal", "area": caixa(cm7[0], cm7[1], 300, 300),
         "agentes": 14, "passos": 300, "chaves_poi": [], "ponto": cm7},
        {"sistema": "catacumbas", "nome": "Catacumbas — Niveis Superiores",
         "nivel": -3, "z_faixa": [-5, -1], "tipo": "catacumbas",
         "estilo": "ortogonal", "area": area_cat,
         "agentes": 30, "passos": 380, "chaves_poi": ["CEMITERIO"]},
        {"sistema": "catacumbas", "nome": "Catacumbas — Niveis Medios",
         "nivel": -8, "z_faixa": [-10, -6], "tipo": "catacumbas",
         "estilo": "ortogonal", "area": area_cat,
         "agentes": 26, "passos": 380, "chaves_poi": ["CEMITERIO"]},
        {"sistema": "catacumbas", "nome": "Catacumbas — Niveis Profundos",
         "nivel": -12, "z_faixa": [-13, -11], "tipo": "catacumbas",
         "estilo": "natural", "area": area_cat,
         "agentes": 20, "passos": 380, "chaves_poi": ["CEMITERIO"]},
        {"sistema": "usina", "nome": "Usina Atlantica — Subniveis Tecnicos",
         "nivel": -3, "z_faixa": [-12, -1], "tipo": "usina",
         "estilo": "ortogonal", "area": area_usina,
         "agentes": 28, "passos": 430, "chaves_poi": [], "ponto": margem},
        {"sistema": "usina", "nome": "Usina Atlantica — Instalacoes da Ditadura",
         "nivel": -20, "z_faixa": [-28, -13], "tipo": "usina",
         "estilo": "ortogonal", "area": area_usina,
         "agentes": 22, "passos": 430, "chaves_poi": [], "ponto": margem},
        {"sistema": "usina", "nome": "Usina Atlantica — Setores Profundos Selados",
         "nivel": -38, "z_faixa": [-42, -29], "tipo": "usina",
         "estilo": "reto", "area": area_usina,
         "agentes": 16, "passos": 430, "chaves_poi": [], "ponto": margem},
    ]

    # nos de avenida como bocas de lobo (esgoto)
    nos_g = [(float(n["x"]), float(n["y"])) for n in streets["grafo"]["nos"]
             if n.get("grau", 0) >= 3]

    niveis_out = []
    pontos_por_nivel = {}
    for idx, cfg in enumerate(NIVEIS):
        rng = random.Random(args.seed + idx * 7919 + abs(cfg["nivel"]) * 131)
        area = cfg["area"]
        # sementes: ancoras de superficie do sistema + pontos de bueiro
        sementes = []
        cand_origens = []
        for li in ligados:
            txt = sem_acento(li.get("poi_id", "") + " " + li.get("poi_nome", ""))
            if cfg["chaves_poi"] and any(sem_acento(c) in txt for c in cfg["chaves_poi"]):
                lot = by_id.get(li["lote_id"])
                if lot:
                    xs = [p[0] for p in lot["pts"]]; ys = [p[1] for p in lot["pts"]]
                    p = (sum(xs) / len(xs), sum(ys) / len(ys))
                    if area[0] <= p[0] <= area[2] and area[1] <= p[1] <= area[3]:
                        sementes.append(p)
                        cand_origens.append({"tipo": "poi", "ref": li.get("poi_id"),
                                             "nome": li.get("poi_nome"), "ponto": p})
        if cfg.get("ponto"):
            sementes.append(cfg["ponto"])
            cand_origens.append({"tipo": "ancora", "ref": cfg["sistema"],
                                 "nome": cfg["nome"], "ponto": cfg["ponto"]})
        if cfg.get("ramal"):
            for e in ramal.get("estruturas", []):
                p = (e["centro"][0], e["centro"][1])
                sementes.append(p)
                cand_origens.append({"tipo": "ramal", "ref": e["id"],
                                     "nome": e["nome"], "ponto": p})
            for e in ramal.get("eixo", [])[::16]:
                sementes.append((float(e["x"]), float(e["y"])))
        if cfg["sistema"] == "esgoto":
            escolhidos = []
            for (nx_, ny_) in sorted(nos_g, key=lambda q: -q[0]):
                if not (area[0] + 10 <= nx_ <= area[2] - 10
                        and area[1] + 10 <= ny_ <= area[3] - 10):
                    continue
                if all(math.hypot(nx_ - q[0], ny_ - q[1]) >= 180.0
                       for q in escolhidos):
                    escolhidos.append((nx_, ny_))
                    cand_origens.append({"tipo": "bueiro", "ref": "no_grafo",
                                         "nome": "Boca de lobo", "ponto": (nx_, ny_)})
                if len(escolhidos) >= 14:
                    break
            sementes.extend(escolhidos)
        if not sementes:  # ancora de seguranca: centro da area
            sementes = [((area[0] + area[2]) / 2, (area[1] + area[3]) / 2)]
            cand_origens.append({"tipo": "ancora", "ref": cfg["sistema"],
                                 "nome": cfg["nome"], "ponto": sementes[0]})
        tuneis, camaras = gerar_nivel(cfg, rng, sementes, area)
        # salao de turbinas (usina -3): camara-fora perto da margem
        if cfg["sistema"] == "usina" and cfg["nivel"] == -3:
            poly = camara_poly(margem[0] + 120.0, margem[1], 0.0, 40.0, 25.0,
                               "retangular", rng)
            g = clip_area(poly, area)
            if isinstance(g, Polygon) and not g.is_empty:
                camaras.insert(0, {
                    "centro": [round(margem[0] + 120.0, 1), round(margem[1], 1)],
                    "forma": "salao_turbinas", "area_m2": round(float(g.area), 1),
                    "pts": [[round(float(px), 1), round(float(py), 1)]
                            for px, py in g.exterior.coords[:-1]]})
        pts_tuneis = []
        for t in tuneis:
            pts_tuneis.extend(t["pts"])
        pontos_por_nivel[idx] = pts_tuneis
        # entradas: ancora de superficie -> ponto do tunel mais proximo
        entradas = []
        if pts_tuneis:
            arr_t = np.array(pts_tuneis, dtype=float)
            for co in cand_origens:
                px, py = co["ponto"]
                d = np.hypot(arr_t[:, 0] - px, arr_t[:, 1] - py)
                j = int(d.argmin())
                # UPD-401: boca de lobo fica NO NO do grafo (sobre a rua);
                # puxar p/ o tunel mais proximo jogava a entrada p/ dentro
                # de lote (o tunel passa sob os lotes). POI/ramal seguem
                # snapados ao tunel (acesso dentro do lote do lugar).
                if co["tipo"] == "bueiro":
                    if d[j] > 150.0:
                        continue
                    ex, ey = float(px), float(py)
                elif d[j] <= 75.0:
                    ex, ey = float(arr_t[j, 0]), float(arr_t[j, 1])
                else:
                    continue
                if any(math.hypot(ex - e2["x"], ey - e2["y"]) < 30.0
                       for e2 in entradas):
                    continue
                entradas.append({
                    "x": round(ex, 1), "y": round(ey, 1),
                    "origem_tipo": co["tipo"], "origem_ref": co["ref"],
                    "origem_nome": co["nome"],
                    "distancia_ancora_m": round(float(d[j]), 1)})
        compr = round(sum(t["comprimento_m"] for t in tuneis), 1)
        niveis_out.append({
            "sistema": cfg["sistema"], "nome": cfg["nome"],
            "nivel": cfg["nivel"], "z_faixa": cfg["z_faixa"],
            "tipo": cfg["tipo"], "estilo": cfg["estilo"],
            "area": [round(float(v), 1) for v in area],
            "tuneis": tuneis, "camaras": camaras, "entradas": entradas,
            "estatisticas": {
                "tuneis_segmentos": len(tuneis),
                "comprimento_tuneis_m": compr,
                "camaras": len(camaras),
                "area_camaras_m2": round(sum(c["area_m2"] for c in camaras), 1),
                "entradas_superficie": len(entradas),
            },
        })
        log(f"{cfg['nome']} z={cfg['nivel']}: tuneis={len(tuneis)} "
            f"compr={compr}m camaras={len(camaras)} entradas={len(entradas)}")

    # ---------- conexoes verticais ----------
    pares = []
    ultimo = {}
    for i, nv in enumerate(niveis_out):
        if nv["sistema"] in ultimo:
            pares.append((ultimo[nv["sistema"]], i, 30.0))
        ultimo[nv["sistema"]] = i
    def idx_de(sistema, nivel):
        return next(i for i, nv in enumerate(niveis_out)
                    if nv["sistema"] == sistema and nv["nivel"] == nivel)
    pares += [
        (idx_de("esgoto", -2), idx_de("casarao", -2), 60.0),
        (idx_de("esgoto", -2), idx_de("ramal", -2), 80.0),
        (idx_de("esgoto", -2), idx_de("criptas", -2), 60.0),
        (idx_de("ramal", -2), idx_de("cm7", -1), 60.0),
    ]
    conexoes = []
    for (ia, ib, lim) in pares:
        pa = np.array(pontos_por_nivel[ia][::3], dtype=float) \
            if pontos_por_nivel[ia] else np.zeros((0, 2))
        pb = np.array(pontos_por_nivel[ib][::3], dtype=float) \
            if pontos_por_nivel[ib] else np.zeros((0, 2))
        if len(pa) == 0 or len(pb) == 0:
            continue
        tree_b = STRtree([Point(float(x), float(y)) for x, y in pb])
        cands = []
        for (x, y) in pa[::2]:
            for j in tree_b.query(Point(float(x), float(y)).buffer(lim)):
                q = pb[int(j)]
                cands.append((math.hypot(q[0] - x, q[1] - y), x, y))
        cands.sort()
        escolhidas = []
        for dist, x, y in cands:
            if any(math.hypot(x - c["x"], y - c["y"]) < 200.0 for c in escolhidas):
                continue
            escolhidas.append({
                "de_nivel": niveis_out[ia]["nivel"],
                "de_sistema": niveis_out[ia]["sistema"],
                "para_nivel": niveis_out[ib]["nivel"],
                "para_sistema": niveis_out[ib]["sistema"],
                "x": round(float(x), 1), "y": round(float(y), 1),
                "distancia_horizontal_m": round(float(dist), 1),
                "tipo": "poco_vertical",
            })
            if len(escolhidas) >= 6:
                break
        conexoes.extend(escolhidas)

    subsolo = {"etapa": "subsolo emergente (CityGenMapPlan etapa 11)",
               "seed": args.seed, "ativo": True,
               "ancoras": {"cemiterio": [round(cem[0], 1), round(cem[1], 1)],
                           "casarao": [round(cas[0], 1), round(cas[1], 1)],
                           "cm7": [round(cm7[0], 1), round(cm7[1], 1)],
                           "usina_margem_lago": [round(margem[0], 1),
                                                  round(margem[1], 1)],
                           "lago_leste": lago_info},
               "niveis": niveis_out, "conexoes_verticais": conexoes}
    with open(os.path.join(args.out, "subsolo.json"), "w", encoding="utf-8") as f:
        json.dump(subsolo, f, ensure_ascii=False)
    fora = sum(1 for nv in niveis_out for t in nv["tuneis"]
               for (x, y) in t["pts"]
               if not (nv["area"][0] - 1 <= x <= nv["area"][2] + 1
                       and nv["area"][1] - 1 <= y <= nv["area"][3] + 1))
    stats = {
        "etapa": "subsolo emergente (CityGenMapPlan etapa 11)",
        "seed": args.seed, "ativo": True,
        "resumo": {
            "niveis": len(niveis_out),
            "tuneis_total_m": round(sum(nv["estatisticas"]["comprimento_tuneis_m"]
                                        for nv in niveis_out), 1),
            "camaras_total": sum(nv["estatisticas"]["camaras"] for nv in niveis_out),
            "entradas_total": sum(nv["estatisticas"]["entradas_superficie"]
                                  for nv in niveis_out),
            "conexoes_verticais": len(conexoes),
        },
        "por_nivel": [{"nome": nv["nome"], "nivel": nv["nivel"],
                       "tipo": nv["tipo"], "area": nv["area"],
                       **nv["estatisticas"]} for nv in niveis_out],
        "validacao": {"pontos_tunel_fora_da_area": int(fora)},
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"total tuneis={stats['resumo']['tuneis_total_m']}m "
        f"camaras={stats['resumo']['camaras_total']} "
        f"entradas={stats['resumo']['entradas_total']} "
        f"conexoes={len(conexoes)} pontos_fora={fora}")

    # ---------- previews ----------
    from PIL import Image, ImageDraw
    agua = np.load(args.agua)
    cores_nivel = {}
    paleta = [(255, 90, 60), (255, 150, 40), (255, 200, 60), (120, 220, 120),
              (0, 220, 220), (80, 160, 255), (160, 110, 255), (220, 90, 200),
              (255, 90, 160), (200, 200, 200), (255, 120, 120),
              (255, 180, 90), (170, 170, 170)]
    for i, nv in enumerate(niveis_out):
        cores_nivel[i] = paleta[i % len(paleta)]

    def desenha(x0, y0, x1, y1, scale, nome, sel):
        w_px = int((x1 - x0) * scale)
        h_px = int((y1 - y0) * scale)
        img = Image.new("RGB", (w_px, h_px), (14, 20, 16))
        d = ImageDraw.Draw(img)
        def T(x, y):
            return ((x - x0) * scale, (y1 - y) * scale)
        for r in range(int((MAP_M - y1) // 10), int((MAP_M - y0) // 10), 2):
            for c in range(int(x0 // 10), int(x1 // 10), 2):
                if agua[r, c] > 0:
                    px = (c * 10 - x0) * scale
                    py = (y1 - (MAP_M - r * 10)) * scale
                    d.rectangle([px, py, px + 20 * scale, py + 20 * scale],
                                fill=(45, 90, 150))
        for l in lots_pos:
            pts = [T(float(x), float(y)) for x, y in l["pts"]]
            if any(0 <= px < w_px and 0 <= py < h_px for px, py in pts):
                d.polygon(pts, fill=(74, 70, 60), outline=(40, 40, 36))
        for i in sel:
            nv = niveis_out[i]
            cor = cores_nivel[i]
            d.rectangle([T(nv["area"][0], nv["area"][3]),
                         T(nv["area"][2], nv["area"][1])],
                        outline=cor, width=max(1, int(round(scale))))
            for cm_ in nv["camaras"]:
                d.polygon([T(float(x), float(y)) for x, y in cm_["pts"]],
                          fill=cor)
            for t in nv["tuneis"]:
                d.line([T(float(x), float(y)) for x, y in t["pts"]],
                       fill=cor, width=max(1, int(round(2.2 * scale))),
                       joint="curve")
            for e in nv["entradas"]:
                px, py = T(e["x"], e["y"])
                d.ellipse([px - 4, py - 4, px + 4, py + 4],
                          fill=(255, 255, 0), outline=(0, 0, 0))
            cx, cy = T((nv["area"][0] + nv["area"][2]) / 2,
                       nv["area"][3] - 30)
            if 0 <= cx < w_px and 0 <= cy < h_px:
                d.text((cx - 60, cy), f"{nv['nome']} (z={nv['nivel']})",
                       fill=cor)
        for cn in conexoes:
            px, py = T(cn["x"], cn["y"])
            if 0 <= px < w_px and 0 <= py < h_px:
                d.ellipse([px - 6, py - 6, px + 6, py + 6],
                          outline=(255, 255, 255), width=2)
        img.save(os.path.join(args.preview_dir, nome))
        log(f"preview {nome} {w_px}x{h_px}")
    desenha(0.0, 0.0, MAP_M, MAP_M, 0.25, "preview_subsolo_completo.png",
            list(range(len(niveis_out))))
    idx_cid = [i for i, nv in enumerate(niveis_out)
               if nv["sistema"] in ("esgoto", "ramal", "criptas", "casarao", "cm7")]
    desenha(400.0, 400.0, 2800.0, 4700.0, 0.45, "preview_subsolo_cidade.png",
            idx_cid)
    idx_cat = [i for i, nv in enumerate(niveis_out)
               if nv["sistema"] == "catacumbas"]
    desenha(max(0.0, area_cat[0] - 150), max(0.0, area_cat[1] - 150),
            min(4999.0, area_cat[2] + 150), min(4999.0, area_cat[3] + 150),
            0.8, "preview_subsolo_catacumbas.png", idx_cat)
    idx_usi = [i for i, nv in enumerate(niveis_out) if nv["sistema"] == "usina"]
    desenha(max(0.0, area_usina[0] - 150), max(0.0, area_usina[1] - 150),
            min(4999.0, area_usina[2] + 150), min(4999.0, area_usina[3] + 150),
            0.8, "preview_subsolo_usina.png", idx_usi)
    log(f"previews em {args.preview_dir} tempo={time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
