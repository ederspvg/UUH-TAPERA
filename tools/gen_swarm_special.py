#!/usr/bin/env python3
"""tools/gen_swarm_special.py — Formigas Especiais (FLUXO_RERUN2, etapa 7).

Cada formiga nasce num POI comum sorteado e recebe um tipo de movimento
(Vertical, Horizontal ou Diagonal com angulo sorteado). Fora das avenidas
comuns, so anda entre POIs especiais alinhados ao seu eixo (qualquer sentido);
nas avenidas comuns, anda em qualquer direcao — entra/sai pelo POI especial
mais proximo da rede comum. Rota por Dijkstra hibrido (grafo especial do eixo
+ grafo de avenidas), destinos distantes do nascimento.

Saidas: special_avenues.json (segmentos agregados por tipo, com usos),
stats.json (gravado a cada ciclo) + preview (comuns em vermelho, especiais em
dourado).
"""
import argparse
import collections
import heapq
import json
import math
import os
import random
import time

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ang_diff(a, b):
    d = abs((a - b) % 180.0)
    return min(d, 180.0 - d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--avenues", default=os.path.join(ROOT, "data", "mapa_city", "swarm_comum", "avenues.json"))
    ap.add_argument("--pois-comuns", default=os.path.join(ROOT, "data", "mapa_city", "poi_network", "pois_comuns.json"))
    ap.add_argument("--pois-especiais", default=os.path.join(ROOT, "data", "mapa_city", "poi_network", "pois_especiais.json"))
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "swarm_especial"))
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "mapa_city", "swarm_especial"))
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="etapa Formigas Especiais do FLUXO_RERUN2; --no-ativo pula sem escrever nada")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--agents", type=int, default=30,
                    help="rodada atual (malha aberta p/ loteamento): 30 agentes [UPD-364]")
    ap.add_argument("--cycles", "--ciclos", dest="cycles", type=int, default=6,
                    help="ciclos PROPRIO das Formigas Especiais (rodada malha aberta: 6), ajustavel separado")
    ap.add_argument("--areas-por-rota", type=int, default=3,
                    help="quantidade de AREAS de destino por rota (CityGenMapPlan: 3 areas)")
    ap.add_argument("--destinos-por-area", type=int, default=10,
                    help="POIs especiais por area (proximos entre si, vizinho-mais-proximo na visita)")
    ap.add_argument("--area-raio-max-m", type=float, default=600.0,
                    help="raio maximo do centro da area ate seus POIs membros")
    ap.add_argument("--areas-separacao-min-m", type=float, default=1500.0,
                    help="distancia minima entre centros de areas da mesma rota")
    ap.add_argument("--destinos", type=int, default=None,
                    help="(compat) total de destinos; se dado, deve ser areas-por-rota x destinos-por-area")
    ap.add_argument("--passos-total", type=int, default=48000,
                    help="teto de passos (celulas de 10 m) por formiga; padrao = 2x o teto das comuns (1200/perna x 20 destinos)")
    ap.add_argument("--salto-max-m", type=float, default=195.0,
                    help="salto reto maximo entre POIs especiais (CityGenMapPlan: 450 -> 150 -> 195 m, +30%); sem especial neste raio, a formiga busca a rede de avenidas pelo ponto mais proximo")
    ap.add_argument("--estilo-caminhada", choices=["C", "D", "R"], default="C",
                    help="C=cruz reta (vertical+horizontal), D=diagonal em qualquer sentido, R=rotativo (sorteia C/D a cada perna); rodada atual: C (sem triangulos diagonais)")
    ap.add_argument("--conexao-avenida-max-m", type=float, default=450.0,
                    help="distancia maxima POI especial/nascimento -> no da avenida comum")
    ap.add_argument("--destino-dist-min-m", type=float, default=1000.0)
    ap.add_argument("--tolerancia-angulo-graus", type=float, default=10.0)
    ap.add_argument("--celula-m", type=float, default=10.0)
    args = ap.parse_args()
    if not args.ativo:
        print("[ESP] etapa DESATIVADA (--no-ativo): nada gerado", flush=True)
        return
    TOTAL_DESTINOS = args.areas_por_rota * args.destinos_por_area
    if args.destinos is not None and args.destinos != TOTAL_DESTINOS:
        raise SystemExit(f"[ESP] --destinos {args.destinos} != areas-por-rota x destinos-por-area ({TOTAL_DESTINOS})")
    t0 = time.time()
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)

    comuns = json.load(open(args.pois_comuns, encoding="utf-8"))
    especiais = json.load(open(args.pois_especiais, encoding="utf-8"))
    avenidas = json.load(open(args.avenues, encoding="utf-8"))
    esp_xy = [(float(p["coordenada"][0]), float(p["coordenada"][1])) for p in especiais]
    com_xy = [(float(p["coordenada"][0]), float(p["coordenada"][1])) for p in comuns]
    S = len(esp_xy)

    # --- regras CidadeGenMapPlan p/ especiais: nunca cruzar avenida comum nem
    # agua em salto especial/conector (agua so transitando pela avenida comum) ---
    _size_m = 5000.0
    _g = int(round(_size_m / args.celula_m))
    try:
        _water = np.load(args.agua) > 0
        if _water.shape != (_g, _g):
            _water = np.zeros((_g, _g), dtype=bool)
    except Exception:
        _water = np.zeros((_g, _g), dtype=bool)
    _avenida_img = Image.new("L", (_g, _g), 0)
    _dr_av = ImageDraw.Draw(_avenida_img)
    for _e in avenidas:
        _pts = [(float(x) / args.celula_m, (float(_size_m) - float(y)) / args.celula_m)
                for x, y in _e["pts"]]
        if len(_pts) >= 2:
            _dr_av.line(_pts, fill=255, width=1)
    from scipy import ndimage as _ndi  # grade de cruzamento com tolerancia de 1 celula
    _avenida_mask = _ndi.binary_dilation(np.asarray(_avenida_img) > 0, iterations=1)

    def _cruza(mask, p, q):
        """True se o interior do segmento p->q toca a mascara (amostragem 10 m)."""
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L <= 0:
            return False
        n = max(2, int(L / args.celula_m))
        for i in range(1, n):
            t = i / n
            if t < 0.15 or t > 0.85:
                continue
            x = p[0] + (q[0] - p[0]) * t
            y = p[1] + (q[1] - p[1]) * t
            ix = min(_g - 1, max(0, int(x // args.celula_m)))
            iy = min(_g - 1, max(0, int((_size_m - y) // args.celula_m)))
            if mask[iy, ix]:
                return True
        return False

    # --- grafo de avenidas comuns (nos = pontos das polilinhas) ---
    road_adj = collections.defaultdict(list)
    road_pts = {}
    def rkey(x, y):
        return (round(float(x), 1), round(float(y), 1))
    for e in avenidas:
        pts = [(float(x), float(y)) for x, y in e["pts"]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            ka, kb = rkey(ax, ay), rkey(bx, by)
            road_pts[ka] = (ax, ay); road_pts[kb] = (bx, by)
            L = math.hypot(bx - ax, by - ay)
            road_adj[ka].append((kb, L)); road_adj[kb].append((ka, L))
    road_keys = list(road_pts.keys())
    print(f"[ESP] especiais={S} comuns={len(com_xy)} nos_avenida={len(road_keys)}", flush=True)

    def nearest_road(x, y):
        # no de avenida mais proximo cujo conector NAO cruza agua
        cand = sorted((math.hypot(road_pts[k][0] - x, road_pts[k][1] - y), k) for k in road_keys)
        for d, k in cand:
            if d > args.conexao_avenida_max_m:
                break
            if not _cruza(_water, (x, y), road_pts[k]):
                return (k, d)
        return (None, cand[0][0] if cand else 1e18)
    esp_road = [nearest_road(x, y) for x, y in esp_xy]
    com_road = [nearest_road(x, y) for x, y in com_xy]
    n_sem_conexao = sum(1 for k, _ in esp_road if k is None)
    print(f"[ESP] especiais sem conexao a avenida (>{args.conexao_avenida_max_m:.0f}m): {n_sem_conexao}", flush=True)

    # --- pares de especiais dentro do salto (angulo precomputado) ---
    pares = []
    _rej_avenida = _rej_agua = 0
    for i in range(S):
        xi, yi = esp_xy[i]
        for j in range(i + 1, S):
            xj, yj = esp_xy[j]
            d = math.hypot(xj - xi, yj - yi)
            if d <= args.salto_max_m:
                if _cruza(_avenida_mask, (xi, yi), (xj, yj)):
                    _rej_avenida += 1
                    continue  # salto especial NUNCA cruza avenida comum: desvia pela rede
                if _cruza(_water, (xi, yi), (xj, yj)):
                    _rej_agua += 1
                    continue  # salto especial NUNCA cruza agua (so transitando pela avenida)
                ang = math.degrees(math.atan2(yj - yi, xj - xi)) % 180.0
                pares.append((i, j, d, ang))
    print(f"[ESP] pares especiais <= {args.salto_max_m:.0f}m validos: {len(pares)} "
          f"(rejeitados cruzando avenida={_rej_avenida}, agua={_rej_agua})", flush=True)
    esp_dist = [[math.hypot(esp_xy[j][0] - esp_xy[i][0], esp_xy[j][1] - esp_xy[i][1])
                 for j in range(S)] for i in range(S)]
    neigh_sorted = [sorted(range(S), key=lambda j, i=i: esp_dist[i][j]) for i in range(S)]

    def adj_estilo(estilo):
        # C: cruz reta (horizontal OU vertical); D: diagonal em qualquer sentido
        adj = [[] for _ in range(S)]
        for i, j, d, ang in pares:
            if estilo == "C":
                ok = _ang_diff(ang, 0.0) <= args.tolerancia_angulo_graus or \
                     _ang_diff(ang, 90.0) <= args.tolerancia_angulo_graus
            else:
                ok = _ang_diff(ang, 0.0) > args.tolerancia_angulo_graus and \
                     _ang_diff(ang, 90.0) > args.tolerancia_angulo_graus
            if ok:
                adj[i].append((j, d)); adj[j].append((i, d))
        return adj

    # --- Dijkstra em grafo generico (nos 0..S-1 especiais ou chaves de rua) ---
    def dijkstra(adj, src, dst):
        dist = {src: 0.0}; prev = {}
        pq = [(0.0, src)]; seen = set()
        while pq:
            du, u = heapq.heappop(pq)
            if u in seen:
                continue
            seen.add(u)
            if u == dst:
                break
            vizinhos = adj.get(u, []) if isinstance(adj, dict) else adj[u]
            for v, w in vizinhos:
                nd = du + w
                if nd < dist.get(v, 1e18):
                    dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
        if dst not in dist:
            return None, None
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    road_cache = {}
    def road_path(ka, kb):
        if ka not in road_cache:
            # Dijkstra completo a partir de ka (cache por origem)
            dist = {ka: 0.0}; prev = {}; pq = [(0.0, ka)]; seen = set()
            while pq:
                du, u = heapq.heappop(pq)
                if u in seen:
                    continue
                seen.add(u)
                for v, w in road_adj.get(u, []):
                    nd = du + w
                    if nd < dist.get(v, 1e18):
                        dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
            road_cache[ka] = (dist, prev)
        dist, prev = road_cache[ka]
        if kb not in dist:
            return None, None
        path = [kb]
        while path[-1] != ka:
            path.append(prev[path[-1]])
        return dist[kb], path[::-1]

    def path_entre(a, b, adj_esp):
        """Menor caminho especial a -> especial b: so-eixo OU via avenidas."""
        opcoes = []
        d_e, p_e = dijkstra(adj_esp, a, b)
        if p_e is not None:
            opcoes.append((d_e, "especial", p_e))
        ka, da = esp_road[a]; kb, db = esp_road[b]
        if ka is not None and kb is not None:
            d_r, p_r = road_path(ka, kb)
            if p_r is not None:
                opcoes.append((da + d_r + db, "avenida", p_r))
        if not opcoes:
            return None, None, None
        opcoes.sort(key=lambda t: t[0])
        return opcoes[0]

    def registrarSegmentos(segs, acc):
        for tipo, pts in segs:
            if len(pts) < 2:
                continue
            ka = (round(pts[0][0], 1), round(pts[0][1], 1))
            kb = (round(pts[-1][0], 1), round(pts[-1][1], 1))
            chave = (tipo, ka, kb) if ka <= kb else (tipo, kb, ka)
            item = acc.get(chave)
            L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
                    for i in range(len(pts) - 1))
            if item is None:
                item = acc[chave] = {"tipo": tipo, "pts": pts, "usos": 0, "km_rodado": 0.0}
            item["usos"] += 1; item["km_rodado"] += L / 1000.0

    agregados = {}
    totais = {"alcancados": 0, "atribuidos": 0, "nao_atribuidos": 0, "teto_passos": 0,
              "sem_caminho": 0, "passos": 0}
    ciclos_stats = []
    adj_cache = {"C": adj_estilo("C"), "D": adj_estilo("D")}
    pernas_estilo = {"C": 0, "D": 0}
    spread_mins = []  # menor distancia par-a-par entre destinos, por formiga

    def gravar_stats(ciclo_atual=-1):
        por_tipo = {}
        for it in agregados.values():
            t = por_tipo.setdefault(it["tipo"], {"segmentos": 0, "km_unicos": 0.0, "km_rodado": 0.0})
            t["segmentos"] += 1
            t["km_unicos"] += sum(math.hypot(it["pts"][i + 1][0] - it["pts"][i][0],
                                             it["pts"][i + 1][1] - it["pts"][i][1])
                                  for i in range(len(it["pts"]) - 1)) / 1000.0
            t["km_rodado"] += it["km_rodado"]
        st = {"etapa": "formigas especiais (FLUXO_RERUN2 etapa 7)", "seed": args.seed,
              "ativo": True, "agentes": args.agents, "ciclos": args.cycles,
              "destinos_por_rota": TOTAL_DESTINOS, "areas_por_rota": args.areas_por_rota,
              "destinos_por_area": args.destinos_por_area, "area_raio_max_m": args.area_raio_max_m,
              "areas_separacao_min_m": args.areas_separacao_min_m, "passos_total": args.passos_total,
              "estilo_caminhada": args.estilo_caminhada, "pernas_por_estilo": dict(pernas_estilo),
              "salto_max_m": args.salto_max_m, "conexao_avenida_max_m": args.conexao_avenida_max_m,
              "tolerancia_angulo_graus": args.tolerancia_angulo_graus,
              "regras": {"salto_especial_sem_cruzar_avenida_comum": True,
                         "salto_conector_sem_cruzar_agua": True,
                         "agua_so_transitando_pela_avenida_comum": True,
                         "pares_rejeitados_cruzando_avenida": _rej_avenida,
                         "pares_rejeitados_cruzando_agua": _rej_agua},
              "especiais": S, "especiais_sem_conexao_avenida": n_sem_conexao,
              "totais": dict(totais), "por_tipo": {k: {"segmentos": v["segmentos"],
                  "km_unicos": round(v["km_unicos"], 2), "km_rodado": round(v["km_rodado"], 2)}
                  for k, v in por_tipo.items()},
              "destinos_espalhamento": {"amostras": len(spread_mins),
                  "menor_par_min_m": round(min(spread_mins), 1) if spread_mins else None,
                  "menor_par_media_m": round(sum(spread_mins) / len(spread_mins), 1) if spread_mins else None},
              "ciclos_detalhe": ciclos_stats, "ciclo_atual": ciclo_atual,
              "tempo_s": round(time.time() - t0, 1)}
        with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
            json.dump(st, fp, ensure_ascii=False, indent=1)
        return st

    for ciclo in range(args.cycles):
        tc = time.time()
        alc = atrib = nao_atrib = teto = semc = 0
        passos_ciclo = 0
        for ag in range(args.agents):
            nasc_idx = rng.randrange(len(com_xy))
            bx, by = com_xy[nasc_idx]
            estilo_ant = args.estilo_caminhada if args.estilo_caminhada in ("C", "D") else None
            adj_esp = adj_cache[estilo_ant] if estilo_ant else adj_cache["C"]
            # destinos em AREAS: centros distantes do nascimento e entre si;
            # membros = POIs mais proximos do centro (dentro do raio), disjuntos.
            # Visita: areas em vizinho-mais-proximo; dentro da area, vizinho-mais-proximo.
            areas_escolhidas = []
            _usados = set()
            for _ai in range(args.areas_por_rota):
                _achou = None
                for _bmin in (args.destino_dist_min_m, 750.0, 450.0, 0.0):
                    for _smin in (args.areas_separacao_min_m, 1000.0, 750.0, 0.0):
                        _cands = list(range(S)); rng.shuffle(_cands)
                        for _c in _cands:
                            if _c in _usados:
                                continue
                            if math.hypot(esp_xy[_c][0] - bx, esp_xy[_c][1] - by) < _bmin:
                                continue
                            if any(esp_dist[_c][_cc] < _smin for _cc, _ in areas_escolhidas):
                                continue
                            _mem = [_j for _j in neigh_sorted[_c]
                                    if _j not in _usados and esp_dist[_c][_j] <= args.area_raio_max_m]
                            if len(_mem) >= args.destinos_por_area:
                                _achou = (_c, _mem[:args.destinos_por_area]); break
                        if _achou:
                            break
                    if _achou:
                        break
                if _achou:
                    areas_escolhidas.append(_achou); _usados.update(_achou[1])
            totais["areas_escolhidas"] = totais.get("areas_escolhidas", 0) + len(areas_escolhidas)
            destinos = []
            _areas_rest = list(areas_escolhidas)
            _px, _py = bx, by
            _menor_par = float("inf")
            while _areas_rest:
                _ai = min(range(len(_areas_rest)),
                          key=lambda k: math.hypot(esp_xy[_areas_rest[k][0]][0] - _px,
                                                   esp_xy[_areas_rest[k][0]][1] - _py))
                _centro, _mem = _areas_rest.pop(_ai)
                for _x in _mem:
                    for _y in _mem:
                        if _y > _x:
                            _menor_par = min(_menor_par, esp_dist[_x][_y])
                _rest = set(_mem)
                while _rest:
                    _nx = min(_rest, key=lambda j: math.hypot(esp_xy[j][0] - _px, esp_xy[j][1] - _py))
                    destinos.append(_nx); _rest.remove(_nx); _px, _py = esp_xy[_nx]
            if _menor_par < float("inf"):
                spread_mins.append(_menor_par)
            atrib += len(destinos); nao_atrib += max(0, TOTAL_DESTINOS - len(destinos))
            # posicao atual: comeca no nascimento (transforma em especial/conexao na 1a perna)
            atual_esp = None
            passos_ant = 0
            for dst in destinos:
                if args.estilo_caminhada == "R":
                    estilo_leg = rng.choice(["C", "D"])  # rotativo: sorteia a cada perna
                    adj_esp = adj_cache[estilo_leg]
                else:
                    estilo_leg = args.estilo_caminhada
                pernas_estilo[estilo_leg] += 1
                segs = []
                if atual_esp is None:
                    # nascimento -> destino: via especial mais proximo ou via avenida
                    cand = []
                    # via especial mais proximo do nascimento (dentro do salto)
                    perto = min((i for i in range(S) if not _cruza(_water, (bx, by), esp_xy[i])),
                                key=lambda i: math.hypot(esp_xy[i][0] - bx, esp_xy[i][1] - by),
                                default=None)
                    if perto is None:
                        perto = min(range(S), key=lambda i: math.hypot(esp_xy[i][0] - bx, esp_xy[i][1] - by))
                    d0 = math.hypot(esp_xy[perto][0] - bx, esp_xy[perto][1] - by)
                    if d0 <= args.salto_max_m:
                        r = path_entre(perto, dst, adj_esp)
                        if r[1] is not None:
                            cand.append((d0 + r[0], [("conector", [(bx, by), esp_xy[perto]])], r))
                    kr, dr = com_road[nasc_idx]
                    kd, dd = esp_road[dst]
                    if kr is not None and kd is not None:
                        d_r, p_r = road_path(kr, kd)
                        if p_r is not None:
                            cand.append((dr + d_r + dd, [("conector", [(bx, by), road_pts[kr]])], (dr + d_r + dd, "avenida", p_r)))
                    if not cand:
                        semc += 1; atual_esp = dst; continue
                    cand.sort(key=lambda t: t[0])
                    Ltotal, pre, r = cand[0]
                    segs.extend(pre)
                    if r[1] == "especial":
                        pth = r[2]
                        for a2, b2 in zip(pth, pth[1:]):
                            segs.append(("especial", [esp_xy[a2], esp_xy[b2]]))
                    else:
                        p_r = r[2]
                        # conector inicial quando a rota saiu de um especial (perto),
                        # nao do no de avenida do nascimento
                        if pre:
                            _ult = pre[0][1][-1]
                            if math.hypot(_ult[0] - road_pts[p_r[0]][0], _ult[1] - road_pts[p_r[0]][1]) > 0.01:
                                segs.append(("conector", [_ult, road_pts[p_r[0]]]))
                        for a2, b2 in zip(p_r, p_r[1:]):
                            segs.append(("avenida_comum", [road_pts[a2], road_pts[b2]]))
                        segs.append(("conector", [road_pts[p_r[-1]], esp_xy[dst]]))
                    L = sum(math.hypot(s[1][i + 1][0] - s[1][i][0], s[1][i + 1][1] - s[1][i][1])
                            for s in segs for i in range(len(s[1]) - 1))
                else:
                    r = path_entre(atual_esp, dst, adj_esp)
                    if r[1] is None:
                        semc += 1; atual_esp = dst; continue
                    Ltotal, modo, pth = r
                    if modo == "especial":
                        for a2, b2 in zip(pth, pth[1:]):
                            segs.append(("especial", [esp_xy[a2], esp_xy[b2]]))
                    else:
                        segs.append(("conector", [esp_xy[atual_esp], road_pts[pth[0]]]))
                        for a2, b2 in zip(pth, pth[1:]):
                            segs.append(("avenida_comum", [road_pts[a2], road_pts[b2]]))
                        segs.append(("conector", [road_pts[pth[-1]], esp_xy[dst]]))
                    L = Ltotal
                passos_leg = int(math.ceil(L / args.celula_m))
                if passos_ant + passos_leg > args.passos_total:
                    teto += 1; atual_esp = dst; continue
                passos_ant += passos_leg; passos_ciclo += passos_leg
                registrarSegmentos(segs, agregados)
                alc += 1; atual_esp = dst
            totais["passos"] += passos_ant
        totais["alcancados"] += alc; totais["atribuidos"] += atrib
        totais["nao_atribuidos"] += nao_atrib; totais["teto_passos"] += teto
        totais["sem_caminho"] += semc
        ciclos_stats.append({"ciclo": ciclo, "alcancados": alc, "atribuidos": atrib,
                             "nao_atribuidos": nao_atrib, "sem_caminho": semc,
                             "teto_passos": teto, "passos": passos_ciclo})
        gravar_stats(ciclo)
        print(f"[ESP] ciclo {ciclo}: destinos {alc}/{atrib} sem_caminho={semc} teto={teto} "
              f"passos={passos_ciclo} ({time.time() - tc:.0f}s)", flush=True)

    saida = []
    for it in agregados.values():
        saida.append({"tipo": it["tipo"],
                      "pts": [[round(float(x), 1), round(float(y), 1)] for x, y in it["pts"]],
                      "usos": it["usos"], "km_rodado": round(it["km_rodado"], 3)})
    saida.sort(key=lambda s: (s["tipo"], s["pts"]))
    with open(os.path.join(args.out, "special_avenues.json"), "w", encoding="utf-8") as fp:
        json.dump(saida, fp, ensure_ascii=False)
    stats = gravar_stats(args.cycles - 1)

    # ---------- preview: comuns em vermelho atras, especiais em DOURADO ----------
    Spx = 1500
    img = Image.new("RGB", (Spx, Spx), (24, 28, 22))
    dr = ImageDraw.Draw(img, "RGBA")
    try:
        H = np.load(args.altura).astype(np.float64)
        water = np.load(args.agua) > 0
        hn = ((H - H.min()) / max(1e-6, H.max() - H.min()) * 255).astype(np.uint8)
        cell_px = Spx / H.shape[1]
        for iy in range(H.shape[0]):
            for ix in range(H.shape[1]):
                v = int(hn[iy, ix])
                dr.rectangle([ix * cell_px, iy * cell_px, ix * cell_px + cell_px + 1,
                              iy * cell_px + cell_px + 1], fill=(30 + v // 3, 38 + v // 3, 30 + v // 4))
        for iy in range(H.shape[0]):
            for ix in range(H.shape[1]):
                if water[iy, ix]:
                    dr.rectangle([ix * cell_px, iy * cell_px, ix * cell_px + cell_px + 1,
                                  iy * cell_px + cell_px + 1], fill=(60, 120, 190, 160))
    except Exception as ex:
        print(f"[ESP] preview sem base DEM ({ex})", flush=True)
    size_m = 5000.0
    sc = Spx / size_m
    for e in avenidas:  # comuns em vermelho, finas, por baixo
        pts = [(x * sc, (size_m - y) * sc) for x, y in e["pts"]]
        dr.line(pts, fill=(230, 70, 60, 255), width=1)
    CORES = {"especial": (255, 205, 0, 255), "conector": (255, 140, 0, 255),
             "avenida_comum": (255, 205, 0, 255)}
    for s in saida:  # especiais em dourado por cima (1 px: a zona densa senao vira bloco)
        pts = [(x * sc, (size_m - y) * sc) for x, y in s["pts"]]
        dr.line(pts, fill=CORES[s["tipo"]], width=1)
    for p in comuns:
        x, y = p["coordenada"]
        px, py = float(x) * sc, (size_m - float(y)) * sc
        dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255, 255))
    for x, y in esp_xy:
        px, py = x * sc, (size_m - y) * sc
        dr.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 0, 255, 255))
    dr.rectangle([0, 0, Spx, 36], fill=(10, 12, 14))
    dr.text((12, 10), "FORMIGAS ESPECIAIS (dourado) sobre avenidas comuns (vermelho) | POIs comuns brancos | especiais magenta",
            fill=(235, 225, 200))
    pdir = args.preview_dir if os.path.isabs(args.preview_dir) else os.path.join(ROOT, args.preview_dir)
    os.makedirs(pdir, exist_ok=True)
    out_png = os.path.join(pdir, "preview_swarm_especial.png")
    img.save(out_png)
    # recorte ampliado da faixa densa (oeste) para ler o tracado das linhas
    _cx0, _cy0 = int(700 * sc), int((size_m - 3800) * sc)
    _cx1, _cy1 = int(2700 * sc), int((size_m - 1200) * sc)
    crop = img.crop((_cx0, _cy0, _cx1, _cy1)).resize((1200, 1560), Image.NEAREST)
    dr2 = ImageDraw.Draw(crop, "RGBA")
    dr2.rectangle([0, 0, 1200, 36], fill=(10, 12, 14))
    dr2.text((12, 10), "RECORTE AMPLIADO — especiais em dourado (1px) sobre comuns em vermelho", fill=(235, 225, 200))
    crop.save(os.path.join(pdir, "preview_swarm_especial_crop.png"))
    print(f"[ESP] fim alcancados={stats['totais']['alcancados']}/{stats['totais']['atribuidos']} "
          f"por_tipo={stats['por_tipo']} preview={out_png} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
