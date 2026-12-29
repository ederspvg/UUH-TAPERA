#!/usr/bin/env python3
"""Gerador deterministico de avenidas por enxame (reutilizavel em qualquer
projeto de jogo — entradas explicitas: --altura/--agua .npy @10 m, --out,
--seed e todos os parametros por CLI; defaults atuais sao os deste projeto).
Origem: rerun passo 2 ([UPD-335]) sobre o DEM 40x40
(data/terrain_tapera_altura.npy + _agua.npy).

Mecanica herdada do enxame final do citygen (UPD-133..161), sem as zonas do
macro-mapa antigo:
  - POIs por aceitacao pelo DECLIVE do DEM novo (dominio urbano = onde da p/
    urbanizar; rim montanhoso quase nao recebe POI);
  - agente nasce na borda, alvos no extremo oposto (>=1500 m, separados
    >=500 m), circuito de volta ao nascimento;
  - navegacao pela rede de POIs (Dijkstra, saltos <=450 m) + cone de custos
    local olhando 5 passos: custo = declive + AGUA POR LARGURA (regra
    UPD-333/334: <10 m canalizavel +4 | 10-30 m rio +25 | >=30 m/lago +80 —
    agua e custo ponderado, nunca parede) - atracao de feromonio;
  - deposito so com progresso rumo ao waypoint e fora da tabu de 60 celulas
    do agente; evaporacao entre ciclos (decay, padrao 0,775);
  - checkpoint de feromonio por ciclo em disco.
  - OBSTACULOS TEMPORARIOS (regra [UPD-129]/[UPD-343]): os poligonos
    geometricos so fazem efeito NESTA etapa (enxame + exclusao da extracao);
    sao removidos ao fim e NUNCA viram zoneamento/lote na cidade — a area
    volta como void preenchivel na divisao em quarteiroes/lotes.
Extracao (como o citygen): blur 0,8 + limiar absoluto (varredura registrada
no stats) + ilhas <40 celulas fora + esqueleto podado -> grafo de avenidas.
Mascara exclui agua larga (>=10 m): avenida nao e desenhada DENTRO de rio
largo (ponte e passo posterior); corrego canalizavel pode carregar avenida.

Convencao de eixos (IMPORTANTE): os .npy do terreno novo tem linha 0 = NORTE
(primeira linha do CSV do Mestre). O campo de feromonio salvo esta na MESMA
orientacao dos .npy de entrada (indice [linha, coluna]). O avenues.json sai
em metros canonicos (x leste, y norte a partir do sul) — conversao na escrita.

Saida: data/swarm_rerun/{pheromone_cycleN.npy, pheromone.npy, avenues.json,
stats.json} + evidencias/swarm_rerun/preview_swarm_rerun.png.
Uso: python tools/gen_swarm_rerun.py [--cycles 5 --agents 60 --pois 720
     --targets 15 --seed 20261228 --thr-abs 0.7]
"""
import argparse, collections, heapq, json, math, os, random, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from shapely import contains_xy
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Extracao de esqueleto/grafo: funcoes canonicas de gen_tapera_world
# (thin_zhang_suen/prune_spurs/build_street_graph). A cadeia de imports
# foi restaurada em gen_terrain.py ([UPD-335]: fbm_2d/box_blur).
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_tapera_world as gw  # noqa: E402


CELL = 10.0
OFFSETS_DEG = (-70, -52, -35, -17, 0, 17, 35, 52, 70)


def gen_obstacles(rng, count, domain_cells, wide_mask, x_max, size_m, escala=1.122):
    """Obstaculos virtuais sorteados SOBRE o dominio (port fiel do
    gen_obstacles do citygen, UPD-160: tamanhos x0,85, area min 8700),
    em coords internas (u=leste, v=linha do array a partir do norte).
    Rejeita: fora do dominio, tocando agua larga, sobreposicao >25%."""
    obs = []
    if count <= 0 or not domain_cells:
        return obs
    tries = 0
    while len(obs) < count and tries < count * 60:
        tries += 1
        cx_i, cy_i = domain_cells[rng.randrange(len(domain_cells))]
        cx, cy = cx_i * CELL + 5, cy_i * CELL + 5
        kind = rng.choice(["quad", "tri", "disk"])
        ang0 = rng.uniform(0, math.pi)
        pts = []
        if kind == "disk":
            r0 = rng.uniform(72, 119) * escala
            for k in range(14):
                th = 2 * math.pi * k / 14
                r = r0 * rng.uniform(0.75, 1.25)
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        elif kind == "quad":
            hw, hh = rng.uniform(68, 110) * escala, rng.uniform(68, 110) * escala
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)):
                jx, jy = dx * rng.uniform(0.8, 1.2), dy * rng.uniform(0.8, 1.2)
                pts.append((cx + jx * math.cos(ang0) - jy * math.sin(ang0),
                            cy + jx * math.sin(ang0) + jy * math.cos(ang0)))
        else:
            for k in range(3):
                th = ang0 + 2 * math.pi * k / 3 + rng.uniform(-0.3, 0.3)
                r = rng.uniform(93, 140) * escala
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
        poly = Polygon(pts)
        if not poly.is_valid or poly.area < 8700 * escala * escala:
            continue
        minx, miny, maxx, maxy = poly.bounds
        if minx < 0 or maxx > x_max or miny < 0 or maxy > size_m:
            continue
        # agua larga: amostra a grade de 20 m do bbox contra a mascara
        xs_w = np.arange(minx, maxx, 20.0); ys_w = np.arange(miny, maxy, 20.0)
        if len(xs_w) and len(ys_w):
            XW, YW = np.meshgrid(xs_w, ys_w)
            dentro = contains_xy(poly, XW, YW)
            if dentro.any():
                cix = np.clip((XW[dentro] // CELL).astype(int), 0, wide_mask.shape[1] - 1)
                ciy = np.clip((YW[dentro] // CELL).astype(int), 0, wide_mask.shape[0] - 1)
                if wide_mask[ciy, cix].any():
                    continue
        if any(poly.intersection(q).area > 0.25 * poly.area for q in obs):
            continue
        obs.append(poly)
    return obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "swarm_rerun"))
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="etapa Formigas Comuns do FLUXO_RERUN2; --no-ativo pula sem escrever nada")
    ap.add_argument("--obstaculos-ativo", action=argparse.BooleanOptionalAction, default=False,
                    help="zonas proibidas temporarias do enxame; rodada atual do Mestre: DESLIGADO")
    ap.add_argument("--cycles", "--ciclos", dest="cycles", type=int, default=5,
                    help="ciclos PROPRIO das Formigas Comuns (ajustavel separado das Especiais)")
    ap.add_argument("--agents", type=int, default=30,
                    help="rodada atual (malha aberta p/ loteamento): 30 agentes [UPD-364]")
    ap.add_argument("--pois", type=int, default=720,
                    help="(legado) POIs internos por ciclo, usados so sem --pois-comuns")
    ap.add_argument("--pois-comuns", default="",
                    help="pois_comuns.json do FLUXO_RERUN2: se dado, as formigas consomem esta rede (sem gerar POI interno)")
    ap.add_argument("--targets", type=int, default=15, help="(legado) destinos fixos por formiga sem --pois-comuns")
    ap.add_argument("--min-destinos", type=int, default=5)
    ap.add_argument("--max-destinos", type=int, default=10)
    ap.add_argument("--destino-dist-min-m", type=float, default=1500.0,
                    help="distancia minima nascimento->destino na rede externa (com fallback registrado)")
    ap.add_argument("--salto-poi-max-m", type=float, default=450.0)
    ap.add_argument("--agua-largura-max-m", type=float, default=50.0,
                    help="travessia de agua so ate esta largura (margem a margem); profundidade ignorada")
    ap.add_argument("--deposito-declive-k", type=float, default=45.0,
                    help="deposito normal = 1/(1+k*g^2): maior k, menos feromonio no desnivel")
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "swarm_rerun"))
    ap.add_argument("--decay", type=float, default=0.775)
    ap.add_argument("--thr-abs", type=float, default=0.7)
    ap.add_argument("--x-max", type=float, default=2500.0,
                    help="dominio urbano: so quadrantes NW+SW (x<=x-max); leste zerado por construcao [UPD-336]")
    ap.add_argument("--obstacles", type=int, default=38,
                    help="obstaculos temporarios semeados sobre o dominio (0 desliga); 96->38 (-60%) [UPD-348]")
    ap.add_argument("--leg-max-passos", type=int, default=1200,
                    help="teto de passos por perna de agente (era 2400; -50% por ordem do Mestre) [UPD-341]")
    ap.add_argument("--obstacle-escala", type=float, default=3.366,
                    help="multiplicador de tamanho das formas temporarias (era 1,122; x3 por ordem do Mestre) [UPD-348]")
    args = ap.parse_args()
    if not args.ativo:
        print("[SWARM2] etapa DESATIVADA (--no-ativo): nada gerado", flush=True)
        return
    t_inicio = time.time()
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)

    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    Hh, W = H.shape
    size_m = W * CELL
    assert water.shape == H.shape, f"agua {water.shape} != altura {H.shape}"
    print(f"[SWARM2] DEM {W}x{Hh} celula {CELL}m faixa {H.min():.1f}..{H.max():.1f} m "
          f"agua {water.mean()*100:.2f}% das celulas", flush=True)

    external_pois = []
    if args.pois_comuns:
        with open(args.pois_comuns, encoding="utf-8") as fp:
            _data_pois = json.load(fp)
        for _p in _data_pois:
            _x, _y = [float(v) for v in _p["coordenada"]]
            external_pois.append((_x, size_m - _y))  # canonico -> coords de array (v=linha do norte)
        print(f"[SWARM2] rede externa de POIs: {len(external_pois)} pontos de {args.pois_comuns}", flush=True)

    gy, gx = np.gradient(H, CELL)
    grade = np.hypot(gx, gy)
    # largura da agua por celula: EDT em celulas ate a borda; largura cheia
    # aprox. = (2*edtd-1)*CELL (1 celula de raster de 10 m = corrego de ate
    # 10 m = canalizavel pela regra UPD-334). Medido na 1a rodada: a formula
    # anterior (2*dist_m-CELL) nao produzia NENHUMA celula <10 m (off-by-one).
    edtd = ndimage.distance_transform_edt(water)
    width_m = np.where(water, np.maximum(0.0, (2.0 * edtd - 1.0) * CELL), 0.0)
    water_cost = np.zeros_like(H)
    water_cost[water & (width_m <= CELL)] = 4.0                        # canalizavel (galeria/parque linear)
    water_cost[water & (width_m > CELL) & (width_m <= args.agua_largura_max_m)] = 25.0  # travessia permitida
    water_cost[water & (width_m > args.agua_largura_max_m)] = 80.0     # (bloqueado duro abaixo; custo so p/ leitura)
    wide_water = water & (width_m > CELL)
    # FLUXO_RERUN2: agua pela LARGURA (profundidade ignorada); travessia so ate
    # --agua-largura-max-m margem a margem; acima disso BLOQUEIO DURO.
    water_block = water & (width_m > args.agua_largura_max_m)
    # custo de declive recalibrado p/ o DEM novo (rugoso: medio 0,223/p90 0,52
    # vs DEM antigo suavizado) — a escala antiga 1+60g^2/teto30 fazia o cone
    # fugir de qualquer travessia e so 10% dos destinos eram alcancados
    # (medido na 1a rodada). Deposito continua ponderado pela planicidade.
    cost = np.minimum(1.0 + 25.0 * grade ** 2, 12.0) + water_cost
    print(f"[SWARM2] declive medio={grade.mean():.3f} p90={np.percentile(grade,90):.3f} | "
          f"agua canalizavel(<=10m): {(water & (width_m<=CELL)).sum()} cel | rio(10-40m): {(water & (width_m>CELL) & (width_m<=40)).sum()} cel | "
          f"larga(>40m): {(water & (width_m>40)).sum()} cel", flush=True)

    costL = cost.tolist(); gradeL = grade.tolist(); widthL = width_m.tolist()
    wideL = wide_water.tolist()
    waterBlockL = water_block.tolist()
    pher = [[0.0] * W for _ in range(Hh)]

    # obstaculos virtuais semeados sobre o dominio oeste (port do citygen:
    # penalidade gradiente 30 ate 40 m da borda; exclusao na extracao)
    _dom_mask = (np.arange(W)[None, :] * CELL < args.x_max) & (grade <= 0.28) & ~wide_water
    _ys_dom, _xs_dom = np.nonzero(_dom_mask)
    _domain_cells = list(zip(_xs_dom.tolist(), _ys_dom.tolist()))
    obstacles = gen_obstacles(rng, args.obstacles, _domain_cells, wide_water,
                              args.x_max, size_m, escala=args.obstacle_escala) \
        if args.obstaculos_ativo else []
    _img_obs = Image.new("L", (W, Hh), 0)
    _dr_obs = ImageDraw.Draw(_img_obs)
    for _ob in obstacles:
        _dr_obs.polygon([(x / CELL, y / CELL) for x, y in _ob.exterior.coords], fill=1)
    obs_mask = np.asarray(_img_obs) > 0
    _dist_obs = ndimage.distance_transform_edt(~obs_mask) * CELL
    obs_pen = np.where(obs_mask, 30.0,
                       np.where(_dist_obs < 40.0, 30.0 * (1.0 - _dist_obs / 40.0), 0.0))
    obsPenL = obs_pen.tolist()
    obsMaskL = obs_mask.tolist()
    dist_obs_cells = ndimage.distance_transform_edt(~obs_mask)  # p/ rejeicao de POI com margem
    print(f"[SWARM2] obstaculos={len(obstacles)} area={sum(p.area for p in obstacles)/10000:.1f} ha "
          f"(dominio={len(_domain_cells)} cel)", flush=True)

    def dominio_p(g):
        return 1.0 if g <= 0.10 else 0.7 if g <= 0.18 else 0.3 if g <= 0.28 else 0.05

    def gen_pois(rng_p, count):
        pts = []  # (u,v) metros em coords de array: u=leste, v=linha (0=norte)
        tries = 0
        while len(pts) < count and tries < count * 300:
            tries += 1
            u = rng_p.uniform(30, args.x_max - 30); v = rng_p.uniform(30, size_m - 30)
            ix, iy = int(u // CELL), int(v // CELL)
            if not (0 <= ix < W and 0 <= iy < Hh):
                continue
            if rng_p.random() > dominio_p(float(grade[iy, ix])):
                continue
            # destino/spawn so em terreno suave (ponto urbano plausivel);
            # travessia de encosta e custo do caminho, nao do endpoint
            # UPD-340: POI nunca em agua nem em area de proibicao (com margem de 1,5 celula)
            if water[iy, ix] or dist_obs_cells[iy, ix] <= 1.5 or grade[iy, ix] > 0.25:
                continue
            if any(math.hypot(u - pu, v - pv) < 120 for pu, pv in pts):
                continue
            pts.append((u, v))
        return pts

    total_alc = total_atrib = total_teto = 0
    last_pois = []
    ciclos_stats = []
    for cycle in range(args.cycles):
        pois = list(external_pois) if external_pois else gen_pois(rng, args.pois)
        last_pois = pois
        if len(pois) < 30:
            print(f"[SWARM2] ciclo {cycle}: POIs insuficientes ({len(pois)})", flush=True)
            break
        # rede de POIs: saltos <= --salto-poi-max-m
        poi_adj = [[] for _ in pois]
        for i in range(len(pois)):
            for j in range(i + 1, len(pois)):
                dd = math.hypot(pois[i][0] - pois[j][0], pois[i][1] - pois[j][1])
                if dd <= args.salto_poi_max_m:
                    poi_adj[i].append((j, dd)); poi_adj[j].append((i, dd))
        if cycle > 0:
            pher = (np.asarray(pher) * args.decay).tolist()
        cycle_steps = 0; alc = teto = atrib = nao_atrib = 0
        t_ciclo = time.time()
        for _ag in range(args.agents):
            if external_pois:
                # FLUXO_RERUN2: nascimento num POI comum da rede; destinos
                # sorteados distantes do nascimento (min/max por formiga)
                spawn = pois[rng.randrange(len(pois))]
                n_dest = rng.randint(args.min_destinos, args.max_destinos)
                pool_t = []
                for _dmin in (args.destino_dist_min_m, 1000.0, 750.0, 450.0):
                    pool_t = [p for p in pois if math.hypot(p[0] - spawn[0], p[1] - spawn[1]) >= _dmin]
                    if len(pool_t) >= n_dest:
                        break
            else:
                edge_pois = [p for p in pois if p[0] <= 200 or p[0] >= args.x_max - 200
                             or p[1] <= 200 or p[1] >= size_m - 200]
                spawn = (edge_pois[rng.randrange(len(edge_pois))] if edge_pois
                         else pois[rng.randrange(len(pois))])
                n_dest = args.targets
                _cx_dom = args.x_max / 2.0; _cy_dom = size_m / 2.0
                dom_x = abs(spawn[0] - _cx_dom) >= abs(spawn[1] - _cy_dom)

                def opp(p, _sx=spawn[0], _sy=spawn[1], _dx=dom_x, _cx=_cx_dom, _cy=_cy_dom):
                    if _dx:
                        return p[0] >= _cx if _sx < _cx else p[0] < _cx
                    return p[1] >= _cy if _sy < _cy else p[1] < _cy

                pool_t = [p for p in pois if opp(p) and math.hypot(p[0] - spawn[0], p[1] - spawn[1]) >= 1500.0]
                if len(pool_t) < n_dest:
                    pool_t = [p for p in pois if opp(p) and math.hypot(p[0] - spawn[0], p[1] - spawn[1]) >= 1250.0]
            rng.shuffle(pool_t)
            targets = []; melhor = []
            for sep in (500.0, 400.0, 300.0):
                sel = []
                for p in pool_t:
                    if all(math.hypot(p[0] - q[0], p[1] - q[1]) >= sep for q in sel):
                        sel.append(p)
                    if len(sel) >= n_dest:
                        break
                if len(sel) > len(melhor):
                    melhor = sel
                if len(sel) >= n_dest:
                    targets = sel; break
            if len(targets) < n_dest:
                targets = melhor
            nao_atrib += max(0, n_dest - len(targets))
            ordered = list(targets) if external_pois else ((list(targets) + [spawn]) if targets else [])
            atrib += len(ordered)
            px, py = spawn
            tabu = collections.deque(maxlen=60)
            heading = rng.uniform(0, math.pi * 2)
            n_poi = len(pois)
            for (tx, ty) in ordered:
                # Dijkstra pela rede de POIs ate o destino da perna
                TGT = n_poi
                dist_r = [1e18] * (n_poi + 1); prev_r = [-1] * (n_poi + 1)
                pq = []
                for i_r, p_r in enumerate(pois):
                    d_r = math.hypot(p_r[0] - px, p_r[1] - py)
                    if d_r <= args.salto_poi_max_m:
                        dist_r[i_r] = d_r; heapq.heappush(pq, (d_r, i_r))
                dist_r[TGT] = math.hypot(tx - px, ty - py); prev_r[TGT] = -2
                heapq.heappush(pq, (dist_r[TGT], TGT))
                fechado = set()
                while pq:
                    du, uu = heapq.heappop(pq)
                    if uu in fechado:
                        continue
                    fechado.add(uu)
                    if uu == TGT:
                        break
                    for (vv, ww) in poi_adj[uu]:
                        nd = du + ww
                        if nd < dist_r[vv] - 1e-9:
                            dist_r[vv] = nd; prev_r[vv] = uu; heapq.heappush(pq, (nd, vv))
                    d_t = math.hypot(tx - pois[uu][0], ty - pois[uu][1])
                    if d_t <= args.salto_poi_max_m and du + d_t < dist_r[TGT] - 1e-9:
                        dist_r[TGT] = du + d_t; prev_r[TGT] = uu
                        heapq.heappush(pq, (dist_r[TGT], TGT))
                rota = collections.deque()
                cur = TGT; rev = []
                while prev_r[cur] >= 0:
                    cur = prev_r[cur]; rev.append(pois[cur])
                rota.extend(reversed(rev))
                wp = rota.popleft() if rota else (tx, ty)
                best_d = math.hypot(wp[0] - px, wp[1] - py); stagn = 0; leg = 0
                while math.hypot(tx - px, ty - py) > 40 and leg < args.leg_max_passos:
                    if math.hypot(wp[0] - px, wp[1] - py) <= 40:
                        wp = rota.popleft() if rota else (tx, ty)
                        best_d = math.hypot(wp[0] - px, wp[1] - py); stagn = 0
                    leg += 1; cycle_steps += 1
                    d_now = math.hypot(wp[0] - px, wp[1] - py)
                    if d_now < best_d - 5:
                        best_d = d_now; stagn = 0
                    else:
                        stagn += 1
                        if stagn > 120:
                            # waypoint em encosta circundado pelo cone: avanca
                            # a rota em vez de orbitar ate o teto da perna
                            if rota:
                                wp = rota.popleft()
                            else:
                                heading += rng.choice([-1.9, -1.2, 1.2, 1.9])
                            stagn = 0; best_d = math.hypot(wp[0] - px, wp[1] - py)
                    best_c, best_h = None, heading
                    for off_deg in OFFSETS_DEG:
                        hh = heading + math.radians(off_deg)
                        ch, sh = math.cos(hh), math.sin(hh)
                        c = abs(off_deg) * 0.02
                        for k in range(1, 6):
                            xx = px + ch * CELL * k; yy = py + sh * CELL * k
                            ix = int(xx // CELL); iy = int(yy // CELL)
                            if not (0 <= ix < W and 0 <= iy < Hh) or xx >= args.x_max:
                                c += 1000.0; break
                            if obsMaskL[iy][ix]:
                                c += 1000.0; break  # UPD-339: obstaculo NAO cruzavel (bloqueio duro)
                            if waterBlockL[iy][ix]:
                                c += 1000.0; break  # UPD-340: agua >25m margem-a-margem NAO cruzavel
                            c += costL[iy][ix] + obsPenL[iy][ix]
                            pv = pher[iy][ix]
                            c -= 4.0 * (pv / (pv + 4.0)) if pv > 0 else 0.0
                        c += 0.35 * math.hypot(wp[0] - (px + ch * CELL * 5), wp[1] - (py + sh * CELL * 5))
                        if best_c is None or c < best_c:
                            best_c, best_h = c, hh
                    heading = best_h
                    _nx = px + math.cos(heading) * CELL; _ny = py + math.sin(heading) * CELL
                    _nix = int(_nx // CELL); _niy = int(_ny // CELL)
                    if 0 <= _nix < W and 0 <= _niy < Hh and not obsMaskL[_niy][_nix] and not waterBlockL[_niy][_nix]:
                        px, py = _nx, _ny  # bloqueio duro: nunca pisa em obstaculo nem em agua >25m
                    ix = int(px // CELL); iy = int(py // CELL)
                    if 0 <= ix < W and 0 <= iy < Hh:
                        # deposito so com progresso rumo ao waypoint, sem tabu
                        if math.hypot(wp[0] - px, wp[1] - py) < d_now - 0.01 and (ix, iy) not in tabu and not obsMaskL[iy][ix] and not waterBlockL[iy][ix]:
                            if water[iy, ix]:
                                # feromonio de travessia: forte no estreito, fraco no largo
                                pher[iy][ix] += min(5.0, max(0.5, args.agua_largura_max_m / max(widthL[iy][ix], 10.0)))
                            else:
                                g = gradeL[iy][ix]
                                pher[iy][ix] += 1.0 / (1.0 + args.deposito_declive_k * g * g)
                        tabu.append((ix, iy))
                if math.hypot(tx - px, ty - py) <= 40:
                    alc += 1
                else:
                    teto += 1
        total_alc += alc; total_atrib += atrib; total_teto += teto
        _arr_cp = np.asarray(pher, dtype=np.float32)
        _arr_cp[:, int(args.x_max // CELL):] = 0.0  # leste zerado por construcao (UPD-336)
        pher = _arr_cp.tolist()
        np.save(os.path.join(args.out, f"pheromone_cycle{cycle}.npy"), _arr_cp)
        pct = 100.0 * alc / atrib if atrib else 0.0
        print(f"[SWARM2] ciclo {cycle}: POIs={len(pois)} passos={cycle_steps} "
              f"destinos {alc}/{atrib} ({pct:.1f}%) teto={teto} nao_atrib={nao_atrib} "
              f"feromonio_max={max(max(r) for r in pher):.1f} ({time.time()-t_ciclo:.0f}s)", flush=True)
        ciclos_stats.append({"ciclo": cycle, "pois": len(pois), "passos": cycle_steps,
                             "alcancados": alc, "atribuidos": atrib, "teto": teto,
                             "nao_atribuidos": nao_atrib})

    pher_np = np.asarray(pher, dtype=np.float32)
    pher_np[:, int(args.x_max // CELL):] = 0.0
    np.save(os.path.join(args.out, "pheromone.npy"), pher_np)

    # ---- extracao de avenidas (blur + limiar absoluto + varredura de limiares)
    field = ndimage.gaussian_filter(pher_np, 0.8)
    dist_grid_full = None

    def extrair(thr):
        mask = (field >= thr) & ~wide_water & ~obs_mask
        mask[:, int(args.x_max // CELL):] = False
        lab, nn = ndimage.label(mask, structure=np.ones((3, 3), dtype=int))
        if nn:
            sizes = np.bincount(lab.ravel()); sizes[0] = 0
            mask = sizes[lab] >= 40
        skel = gw.prune_spurs(gw.thin_zhang_suen(mask), max_cells=12)
        dgrid = ndimage.distance_transform_edt(mask)
        edges = gw.build_street_graph(skel, CELL, dgrid, np.zeros_like(mask))
        # UPD-335 determinismo: canonicaliza orientacao de cada segmento e a
        # ordem da lista (a iteracao de conjuntos no grafo pode variar a ordem;
        # a geometria nao) — saida byte-identica entre rodadas/maquinas.
        _canon = []
        for _e in edges:
            _pts = list(_e[0])
            if len(_pts) >= 2 and (round(float(_pts[0][0]), 1), round(float(_pts[0][1]), 1)) > \
                    (round(float(_pts[-1][0]), 1), round(float(_pts[-1][1]), 1)):
                _pts = _pts[::-1]
            _canon.append((_pts, _e[1], _e[2] if len(_e) > 2 else 0.0))
        edges = sorted(_canon, key=lambda e: [(round(float(x), 1), round(float(y), 1)) for x, y in e[0]])
        # edges: (pts em metros de array, largura, ...) — pts (u,v) com v=linha
        km = 0.0; parent = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x

        comp_km = {}
        for e in edges:
            pts_e = e[0]
            L = sum(math.hypot(pts_e[i + 1][0] - pts_e[i][0], pts_e[i + 1][1] - pts_e[i][1])
                    for i in range(len(pts_e) - 1))
            km += L
            for a, b in zip(pts_e, pts_e[1:]):
                ka = (round(float(a[0]), 1), round(float(a[1]), 1))
                kb = (round(float(b[0]), 1), round(float(b[1]), 1))
                ra, rb = find(ka), find(kb)
                if ra != rb:
                    parent[ra] = rb
            # km por componente (raiz final resolvida depois)
            for a in pts_e:
                find((round(float(a[0]), 1), round(float(a[1]), 1)))
        roots = {}
        for x0 in list(parent):
            r0 = find(x0); roots[r0] = roots.get(r0, 0) + 1
        km_por_comp = {}
        for e in edges:
            pts_e = e[0]
            L = sum(math.hypot(pts_e[i + 1][0] - pts_e[i][0], pts_e[i + 1][1] - pts_e[i][1])
                    for i in range(len(pts_e) - 1))
            r0 = find((round(float(pts_e[0][0]), 1), round(float(pts_e[0][1]), 1)))
            km_por_comp[r0] = km_por_comp.get(r0, 0.0) + L
        maior_km = max(km_por_comp.values()) if km_por_comp else 0.0
        return {"km": km / 1000.0, "segmentos": len(edges), "componentes": len(roots),
                "maior_componente_km": maior_km / 1000.0,
                "share_maior_pct": (100.0 * maior_km / km if km else 0.0),
                "edges": edges, "mask": mask}

    varredura = {}
    for thr_t in (0.4, 0.7, 1.0, 1.5, 2.0):
        r_t = extrair(thr_t)
        varredura[str(thr_t)] = {k: (round(v, 2) if isinstance(v, float) else v)
                                 for k, v in r_t.items() if k not in ("edges", "mask")}
        print(f"[SWARM2] varredura thr={thr_t}: {varredura[str(thr_t)]}", flush=True)
    res = extrair(args.thr_abs)
    edges = res["edges"]

    # avenues.json em metros canonicos (x leste, y norte do sul): y = size_m - v
    avenues_out = []
    for e in edges:
        pts_e, w_e = e[0], (e[1] if len(e) > 1 else 0.0)
        avenues_out.append({
            "pts": [[round(float(u), 1), round(float(size_m - v), 1)] for u, v in pts_e],
            "largura_m": round(float(w_e), 1) if w_e else 0.0})
    with open(os.path.join(args.out, "avenues.json"), "w", encoding="utf-8") as fp:
        json.dump(avenues_out, fp, ensure_ascii=False)
    with open(os.path.join(args.out, "last_pois.json"), "w", encoding="utf-8") as fp:
        json.dump([[round(float(u), 1), round(float(size_m - v), 1)] for (u, v) in last_pois],
                  fp, ensure_ascii=False)

    _pois_obs = sum(1 for (pu, pv) in last_pois
                    if obs_mask[min(Hh - 1, int(pv // CELL)), min(W - 1, int(pu // CELL))])
    _pois_agua = sum(1 for (pu, pv) in last_pois
                     if water[min(Hh - 1, int(pv // CELL)), min(W - 1, int(pu // CELL))])
    stats = {
        "passo": "enxame de avenidas (deterministico, reutilizavel entre projetos)",
        "seed": args.seed, "ciclos": args.cycles, "agentes": args.agents,
        "pois_alvo": args.pois, "alvos_por_agente": args.targets, "decay": args.decay,
        "rede_pois_externa": {"arquivo": args.pois_comuns or None, "n": len(external_pois)},
        "destinos_por_formiga": [args.min_destinos, args.max_destinos] if external_pois else args.targets,
        "destino_dist_min_m": args.destino_dist_min_m, "salto_poi_max_m": args.salto_poi_max_m,
        "agua_largura_max_m": args.agua_largura_max_m, "deposito_declive_k": args.deposito_declive_k,
        "grade": [W, Hh], "celula_m": CELL,
        "dominio": {"x_max_m": args.x_max, "quadrantes": ["NW", "SW"],
                    "leste": "zerado por construcao (mascara pre-checkpoint + cone + extracao)"},
        "obstaculos": {"ativo": bool(args.obstaculos_ativo), "n": len(obstacles),
                       "area_ha": round(sum(p.area for p in obstacles) / 10000.0, 1),
                       "penalidade": "30 dentro, gradiente ate 40 m da borda; excluidos da extracao",
                       "natureza": "TEMPORARIOS: so enxame+extracao; removidos ao fim, nunca zoneamento da cidade [UPD-129/343]"},
        "agua_bloqueada": {"celulas_gt25m": int(water_block.sum()), "regra": "cruzamento so com margem-a-margem <=25 m (bloqueio duro; feromonio de ponte so no cruzavel estreito)"},
        "pois_violacoes_ultimo_ciclo": {"dentro_obstaculo": int(_pois_obs), "em_agua": int(_pois_agua)},
        "leg_max_passos": args.leg_max_passos, "obstaculo_escala": args.obstacle_escala,
        "convencao_arrays": "linha 0 = NORTE (como os .npy de entrada); avenues.json em metros canonicos (x leste, y norte do sul)",
        "agua_por_largura": {
            "canalizavel_le10m_celulas": int((water & (width_m <= CELL)).sum()), "custo": 4.0,
            "rio_10_40m_celulas": int((water & (width_m > CELL) & (width_m <= 40)).sum()), "custo_rio": 25.0,
            "larga_gt40m_celulas": int((water & (width_m > 40)).sum()), "custo_largo": 80.0,
            "nota": "largura=(2*EDT-1)*10m; 1 celula de raster = canalizavel (regra UPD-334 a 1m e passo 3)"},
    "destinos": {"alcancados": total_alc, "atribuidos": total_atrib, "teto": total_teto,
                 "pct_alcancados": round(100.0 * total_alc / total_atrib, 1) if total_atrib else 0.0},
        "ciclos_detalhe": ciclos_stats,
        "feromonio_max": round(float(pher_np.max()), 2),
        "limiar_primario": args.thr_abs,
        "extracao_primaria": {k: (round(v, 2) if isinstance(v, float) else v)
                             for k, v in res.items() if k not in ("edges", "mask")},
        "varredura_limiares": varredura,
        "tempo_total_s": round(time.time() - t_inicio, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)
    print(f"[SWARM2] extracao thr={args.thr_abs}: km={res['km']:.1f} segmentos={res['segmentos']} "
          f"componentes={res['componentes']} maior={res['share_maior_pct']:.1f}%", flush=True)

    # ---- preview (arrays: linha 0 no topo = norte, como os previews do terreno)
    S = 1500
    sc = S / size_m
    img = Image.new("RGB", (S, S), (22, 26, 22))
    dr = ImageDraw.Draw(img, "RGBA")
    hn = ((H - H.min()) / max(1e-6, (H.max() - H.min())) * 255).astype(np.uint8)
    cell_px = CELL * sc
    for iy in range(Hh):
        for ix in range(W):
            v = int(hn[iy, ix])
            x0, y0 = ix * cell_px, iy * cell_px
            dr.rectangle([x0, y0, x0 + cell_px + 1, y0 + cell_px + 1],
                         fill=(30 + v // 3, 38 + v // 3, 30 + v // 4))
    for iy in range(Hh):
        for ix in range(W):
            if water[iy, ix]:
                x0, y0 = ix * cell_px, iy * cell_px
                dr.rectangle([x0, y0, x0 + cell_px + 1, y0 + cell_px + 1],
                             fill=(70, 130, 200, 150) if width_m[iy, ix] >= 10 else (110, 190, 255, 120))
    thr = args.thr_abs
    # UPD-341: preview SEM o calor do feromonio (ordem do Mestre) — so rotas,
    # formas de proibicao, agua e terreno de contexto.
    dr.line([(args.x_max * sc, 0), (args.x_max * sc, S)], fill=(255, 255, 255, 255), width=3)
    for _ob in obstacles:
        dr.polygon([(x * sc, y * sc) for x, y in _ob.exterior.coords],
                   outline=(255, 0, 255, 255), width=2)
    for e in edges:
        pts_e = e[0]
        dr.line([(u * sc, v * sc) for u, v in pts_e], fill=(255, 45, 45, 255), width=2)
    for (pu, pv) in last_pois:
        dr.ellipse([pu * sc - 3, pv * sc - 3, pu * sc + 3, pv * sc + 3], fill=(255, 255, 255, 255))
    dr.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    dr.text((12, 9), f"SWARM DETERMINISTICO — avenidas {res['km']:.1f} km (vermelho) | obstaculos temporarios do enxame (magenta, removidos depois) | agua azul | linha branca = limite x={args.x_max:.0f}m | POIs brancos",
            fill=(235, 225, 200))
    odir_ev = args.preview_dir if os.path.isabs(args.preview_dir) else os.path.join(ROOT, args.preview_dir)
    os.makedirs(odir_ev, exist_ok=True)
    out_png = os.path.join(odir_ev, "preview_swarm_rerun.png")
    img.save(out_png)
    print(f"[SWARM2] preview={out_png} stats={json.dumps(stats['extracao_primaria'])} "
          f"tempo_total={stats['tempo_total_s']}s", flush=True)


if __name__ == "__main__":
    main()
