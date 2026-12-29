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
    ap.add_argument("--avenues", default=os.path.join(ROOT, "data", "rerun2", "swarm_comum", "avenues.json"))
    ap.add_argument("--pois-comuns", default=os.path.join(ROOT, "data", "rerun2", "poi_network", "pois_comuns.json"))
    ap.add_argument("--pois-especiais", default=os.path.join(ROOT, "data", "rerun2", "poi_network", "pois_especiais.json"))
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "rerun2", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "rerun2", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "rerun2", "swarm_especial"))
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "rerun2", "swarm_especial"))
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="etapa Formigas Especiais do FLUXO_RERUN2; --no-ativo pula sem escrever nada")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--agents", type=int, default=60)
    ap.add_argument("--cycles", "--ciclos", dest="cycles", type=int, default=10,
                    help="ciclos PROPRIO das Formigas Especiais (dobro das comuns: 5 -> 10), ajustavel separado")
    ap.add_argument("--destinos", type=int, default=60,
                    help="POIs especiais por rota (distantes do nascimento e o mais espalhados possivel entre si: farthest-point)")
    ap.add_argument("--passos-total", type=int, default=48000,
                    help="teto de passos (celulas de 10 m) por formiga; padrao = 2x o teto das comuns (1200/perna x 20 destinos)")
    ap.add_argument("--salto-max-m", type=float, default=150.0,
                    help="salto reto maximo entre POIs especiais (calibracao CityGenMapPlan: 450 -> 150 m); sem especial neste raio, a formiga busca a rede de avenidas pelo ponto mais proximo")
    ap.add_argument("--conexao-avenida-max-m", type=float, default=450.0,
                    help="distancia maxima POI especial/nascimento -> no da avenida comum")
    ap.add_argument("--destino-dist-min-m", type=float, default=1000.0)
    ap.add_argument("--tolerancia-angulo-graus", type=float, default=10.0)
    ap.add_argument("--celula-m", type=float, default=10.0)
    args = ap.parse_args()
    if not args.ativo:
        print("[ESP] etapa DESATIVADA (--no-ativo): nada gerado", flush=True)
        return
    t0 = time.time()
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)

    comuns = json.load(open(args.pois_comuns, encoding="utf-8"))
    especiais = json.load(open(args.pois_especiais, encoding="utf-8"))
    avenidas = json.load(open(args.avenues, encoding="utf-8"))
    esp_xy = [(float(p["coordenada"][0]), float(p["coordenada"][1])) for p in especiais]
    com_xy = [(float(p["coordenada"][0]), float(p["coordenada"][1])) for p in comuns]
    S = len(esp_xy)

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
        best, bd = None, 1e18
        for k in road_keys:
            px, py = road_pts[k]
            d = math.hypot(px - x, py - y)
            if d < bd:
                bd, best = d, k
        return (best, bd) if bd <= args.conexao_avenida_max_m else (None, bd)
    esp_road = [nearest_road(x, y) for x, y in esp_xy]
    com_road = [nearest_road(x, y) for x, y in com_xy]
    n_sem_conexao = sum(1 for k, _ in esp_road if k is None)
    print(f"[ESP] especiais sem conexao a avenida (>{args.conexao_avenida_max_m:.0f}m): {n_sem_conexao}", flush=True)

    # --- pares de especiais dentro do salto (angulo precomputado) ---
    pares = []
    for i in range(S):
        xi, yi = esp_xy[i]
        for j in range(i + 1, S):
            xj, yj = esp_xy[j]
            d = math.hypot(xj - xi, yj - yi)
            if d <= args.salto_max_m:
                ang = math.degrees(math.atan2(yj - yi, xj - xi)) % 180.0
                pares.append((i, j, d, ang))
    print(f"[ESP] pares especiais <= {args.salto_max_m:.0f}m: {len(pares)}", flush=True)

    def adj_eixo(axis_deg):
        adj = [[] for _ in range(S)]
        for i, j, d, ang in pares:
            if _ang_diff(ang, axis_deg) <= args.tolerancia_angulo_graus:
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
    adj_cache = {0.0: adj_eixo(0.0), 90.0: adj_eixo(90.0)}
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
              "destinos_por_rota": args.destinos, "passos_total": args.passos_total,
              "salto_max_m": args.salto_max_m, "conexao_avenida_max_m": args.conexao_avenida_max_m,
              "tolerancia_angulo_graus": args.tolerancia_angulo_graus,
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
            mov = rng.choice(["vertical", "horizontal", "diagonal"])
            if mov == "vertical":
                axis = 90.0
            elif mov == "horizontal":
                axis = 0.0
            else:
                axis = rng.uniform(0.0, 180.0)
            adj_esp = adj_cache.get(axis)
            if adj_esp is None:
                adj_esp = adj_eixo(axis); adj_cache[axis] = adj_esp
            # destinos: especiais distantes do nascimento
            pool = []
            for dmin in (args.destino_dist_min_m, 750.0, 450.0, 0.0):
                pool = [i for i, (x, y) in enumerate(esp_xy) if math.hypot(x - bx, y - by) >= dmin]
                if len(pool) >= args.destinos:
                    break
            # destinos o mais espalhados possivel: farthest-point sampling no pool
            destinos = []
            if pool:
                _p0 = rng.randrange(len(pool))
                _sel = [pool[_p0]]
                _min_d2 = [float("inf")] * len(pool)
                _sx, _sy = esp_xy[pool[_p0]]
                for _k, _idx in enumerate(pool):
                    _x, _y = esp_xy[_idx]
                    _min_d2[_k] = (_x - _sx) ** 2 + (_y - _sy) ** 2
                _min_d2[_p0] = -1.0
                _menor_par = float("inf")
                while len(_sel) < min(args.destinos, len(pool)):
                    _k = max(range(len(pool)), key=lambda kk: _min_d2[kk])
                    if _min_d2[_k] < 0:
                        break
                    _menor_par = min(_menor_par, math.sqrt(_min_d2[_k]))
                    _sel.append(pool[_k])
                    _sx, _sy = esp_xy[pool[_k]]
                    for _kk, _idx in enumerate(pool):
                        if _min_d2[_kk] >= 0:
                            _x, _y = esp_xy[_idx]
                            _d2 = (_x - _sx) ** 2 + (_y - _sy) ** 2
                            if _d2 < _min_d2[_kk]:
                                _min_d2[_kk] = _d2
                    _min_d2[_k] = -1.0
                if _menor_par < float("inf"):
                    spread_mins.append(_menor_par)
                destinos = _sel
            atrib += len(destinos); nao_atrib += max(0, args.destinos - len(destinos))
            # posicao atual: comeca no nascimento (transforma em especial/conexao na 1a perna)
            atual_esp = None
            passos_ant = 0
            for dst in destinos:
                segs = []
                if atual_esp is None:
                    # nascimento -> destino: via especial mais proximo ou via avenida
                    cand = []
                    # via especial mais proximo do nascimento (dentro do salto)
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
