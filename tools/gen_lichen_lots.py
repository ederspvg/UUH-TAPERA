"""Lotes-liquen do CityGenMapPlan (etapa 8).

Geometria bio-inspirada: cada lote nasce como forma geometrica convexa semeada
em torno de um POI Especial e cresce por arestas (cada aresta avanca para fora,
bloqueada por vizinhos/elementos), o que conforma o poligono ao entorno sem
desenho previo de quarteirao. As ruas locais emergem do afastamento entre
frentes. Corredores de via das formigas (larguras em parametro) e buffers de
agua sao restricoes duras, medidas a partir da borda do corredor.

Uso padrao (1 comando, deterministico):
  python tools/gen_lichen_lots.py
"""
import argparse
import json
import math
import os
import random
import time

import cv2
import numpy as np
from scipy import ndimage
from shapely.geometry import LineString, MultiPolygon, Polygon, Point
from shapely.ops import nearest_points, orient
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 10.0
MAP_M = 5000.0


def log(msg):
    print(f"[LIQUEN] {msg}", flush=True)


def slope_at(slope, x, y):
    col = min(slope.shape[1] - 1, max(0, int(x // CELL)))
    row = min(slope.shape[0] - 1, max(0, int((MAP_M - y) // CELL)))
    return float(slope[row, col])


def mask_to_polys(mask, simplify=6.0):
    """Mascara raster (celula 10 m) -> poligonos canonicos aproximados."""
    m = (mask.astype(np.uint8)) * 255
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in contours:
        pts = [(float(p[0][0]) * CELL, MAP_M - float(p[0][1]) * CELL) for p in c]
        if len(pts) < 3:
            continue
        try:
            poly = Polygon(pts).buffer(5.0)
        except Exception:
            continue
        if poly.is_empty:
            continue
        poly = poly.simplify(simplify)
        if isinstance(poly, MultiPolygon):
            out.extend(list(poly.geoms))
        elif not poly.is_empty:
            out.append(poly)
    return out


def largest_piece(geom):
    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, Polygon):
        return geom
    polys = []
    if isinstance(geom, MultiPolygon):
        polys = list(geom.geoms)
    elif hasattr(geom, "geoms"):
        polys = [g for g in geom.geoms if isinstance(g, Polygon)]
    if not polys:
        return None
    return max(polys, key=lambda p: p.area)


def safe_difference(a, b):
    try:
        return a.difference(b)
    except Exception:
        try:
            return a.buffer(0).difference(b.buffer(0))
        except Exception:
            from shapely import make_valid
            return largest_piece(make_valid(a).difference(make_valid(b)))


def safe_intersection(a, b):
    try:
        return a.intersection(b)
    except Exception:
        try:
            return a.buffer(0).intersection(b.buffer(0))
        except Exception:
            from shapely import make_valid
            return largest_piece(make_valid(a).intersection(make_valid(b)))


def poly_vertices(poly):
    coords = list(orient(poly, sign=1.0).exterior.coords)[:-1]
    return [(float(x), float(y)) for x, y in coords]


def edges_of(pts):
    return [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]


def line_intersect(p1, d1, p2, d2):
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0])
    if abs(det) < 1e-12:
        return None
    t = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def offset_polygon(poly, deltas):
    """Desloca cada aresta para fora (poligono CCW); intersecao de linhas vizinhas."""
    pts = poly_vertices(poly)
    n = len(pts)
    lines = []
    for i in range(n):
        a = pts[i]
        b = pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln, -dx / ln  # normal externa (poligono CCW)
        lines.append(((a[0] + nx * deltas[i], a[1] + ny * deltas[i]), (dx / ln, dy / ln)))
    new_pts = []
    for i in range(n):
        p_prev, d_prev = lines[i - 1]
        p_cur, d_cur = lines[i]
        inter = line_intersect(p_prev, d_prev, p_cur, d_cur)
        if inter is None:
            inter = ((p_prev[0] + p_cur[0]) / 2.0, (p_prev[1] + p_cur[1]) / 2.0)
        new_pts.append(inter)
    try:
        cand = Polygon(new_pts)
    except Exception:
        return None
    if not cand.is_valid or cand.area <= poly.area:
        return None
    return cand


def edge_is_front(a, b, front_line):
    if front_line is None:
        return False
    px, py, ux, uy = front_line
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    if ln < 1e-9:
        return False
    if abs((dx / ln) * ux + (dy / ln) * uy) < 0.999:
        return False
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
    dist = abs((mx - px) * (-uy) + (my - py) * ux)
    return dist < 1.5


def find_front(poly, prev_front):
    """Melhor segmento frontal no poligono; devolve (front_line, comprimento)."""
    best, best_len = None, 0.0
    for a, b in edges_of(poly_vertices(poly)):
        if edge_is_front(a, b, prev_front):
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if ln > best_len:
                ln_safe = ln or 1.0
                best = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0,
                        (b[0] - a[0]) / ln_safe, (b[1] - a[1]) / ln_safe)
                best_len = ln
    return best, best_len


class SeedIndex:
    """Indice espacial simples por bbox (celulas de 50 m) p/ validar sementes."""

    def __init__(self, cell=50.0):
        self.cell = cell
        self.grid = {}
        self.polys = []

    def _keys(self, minx, miny, maxx, maxy):
        for ix in range(int(minx // self.cell), int(maxx // self.cell) + 1):
            for iy in range(int(miny // self.cell), int(maxy // self.cell) + 1):
                yield (ix, iy)

    def add(self, poly):
        idx = len(self.polys)
        self.polys.append(poly)
        for k in self._keys(*poly.bounds):
            self.grid.setdefault(k, []).append(idx)
        return idx

    def too_close(self, poly, dist):
        minx, miny, maxx, maxy = poly.bounds
        seen = set()
        for k in self._keys(minx - dist, miny - dist, maxx + dist, maxy + dist):
            for idx in self.grid.get(k, []):
                if idx in seen:
                    continue
                seen.add(idx)
                if poly.distance(self.polys[idx]) < dist:
                    return True
        return False


def shape_points(forma, rng):
    if forma == "quadrado":
        s = rng.uniform(8, 15)
        return [(0, 0), (s, 0), (s, s), (0, s)]
    if forma == "retangulo":
        w = rng.uniform(6, 12)
        d = w * rng.uniform(1.6, 4.0)
        return [(0, 0), (w, 0), (w, d), (0, d)]
    if forma == "trapezio":
        w = rng.uniform(8, 16)
        d = w * rng.uniform(1.2, 2.5)
        t = w * rng.uniform(0.55, 0.8)
        x0 = (w - t) / 2.0
        return [(0, 0), (w, 0), (x0 + t, d), (x0, d)]
    # triangulo
    w = rng.uniform(10, 20)
    d = w * rng.uniform(0.9, 1.8)
    return [(0, 0), (w, 0), (w / 2.0, d)]


def sortear_potencial(rng, args):
    """Escala aleatoria 1-100 (ordem do Mestre): vies p/ lotes pequenos.
    Piso = lote_padrao * potencial_piso_mult (rodada atual: 1.5x = 187.5 m2);
    tetos ancorados no lote padrao residencial (leitura B): 1-75:
    U[piso, lote_padrao*tier1_mult]; 76-90: U[piso, lote_padrao*tier2_mult ou
    tier2_mult_alt sorteado]; 91-100: U[piso, potencial_max_m2]."""
    padrao = args.lote_padrao_m2
    base = padrao * args.potencial_piso_mult
    roll = rng.randint(1, 100)
    if roll <= 75:
        teto = padrao * args.escala_tier1_mult
    elif roll <= 90:
        teto = padrao * (args.escala_tier2_mult if rng.random() < 0.5 else args.escala_tier2_mult_alt)
    else:
        teto = args.potencial_max_m2
    return rng.uniform(base, max(teto, base)), roll


def make_seed(point, rng, args, via_tree, via_lines, front_angle=None):
    if "retangulo" in args.formas and rng.random() < args.prob_retangulo:
        forma = "retangulo"
    else:
        resto = [f for f in args.formas if f != "retangulo"] or args.formas
        forma = rng.choice(resto)
    potencial, roll = sortear_potencial(rng, args)
    pts = shape_points(forma, rng)
    poly0 = Polygon(pts)
    if poly0.area > potencial * 0.8:
        f = math.sqrt(potencial * 0.8 / poly0.area)
        cx, cy = poly0.centroid.x, poly0.centroid.y
        pts = [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in pts]
        poly0 = Polygon(pts)
    cx, cy = poly0.centroid.x, poly0.centroid.y
    pts = [(x - cx, y - cy) for x, y in pts]
    # frente = aresta mais curta do formato raiz
    es = edges_of(pts)
    front_i = min(range(len(es)), key=lambda i: math.hypot(es[i][1][0] - es[i][0][0], es[i][1][1] - es[i][0][1]))
    fa, fb = es[front_i]
    fdx, fdy = fb[0] - fa[0], fb[1] - fa[1]
    fln = math.hypot(fdx, fdy) or 1.0
    fnx, fny = fdy / fln, -fdx / fln  # normal externa da frente
    # orienta a frente: angulo imposto (jardineiro, por fileira) ou via mais proxima
    ang = 0.0
    if front_angle is not None:
        ang = front_angle - math.atan2(fny, fnx)
    elif via_lines:
        idxs = via_tree.query(Point(point), predicate="nearest") if False else None
        # STRtree.nearest devolve indice(s)
        near = via_tree.nearest(Point(point))
        seg = via_lines[int(np.atleast_1d(near)[0])]
        _, alvo = nearest_points(Point(point), seg)
        vx, vy = alvo.x - point[0], alvo.y - point[1]
        if math.hypot(vx, vy) > 1e-6:
            ang = math.atan2(vy, vx) - math.atan2(fny, fnx)
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(point[0] + x * ca - y * sa, point[1] + x * sa + y * ca) for x, y in pts]
    poly = orient(Polygon(pts), sign=1.0)
    if not poly.is_valid or poly.area < 1.0:
        return None
    # linha da frente apos rotacao/translacao
    es2 = edges_of(poly_vertices(poly))
    # a frente rotacionada manteve o indice (rotacao preserva ordem)
    a, b = es2[front_i % len(es2)]
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    front = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    return {"poly": poly, "front": front, "potencial": potencial, "forma": forma,
            "escala_sorteio": roll,
            "semente": (float(point[0]), float(point[1])), "travado": 0, "bloqueado": False,
            "filho": False, "frentes_redefinidas": 0, "congeladas": set(), "bloqueio_final": 0.0}


def clip_static(poly, tree, pieces):
    if poly is None or poly.is_empty:
        return None
    for i in tree.query(poly, predicate="intersects"):
        piece = pieces[int(i)]
        if poly.intersects(piece):
            poly = largest_piece(safe_difference(poly, piece))
            if poly is None:
                return None
    return poly


def closest_req(cand, neigh, front_cand, front_neigh, args, cache=None):
    pc, pn = nearest_points(cand, neigh)
    def edge_at(poly, pt, front):
        key = id(poly)
        if cache is not None and key in cache and cache[key][0] is poly:
            segs = cache[key][1]
        else:
            segs = [(a, b, LineString([a, b])) for a, b in edges_of(poly_vertices(poly))]
            if cache is not None:
                cache[key] = (poly, segs)
        for a, b, ls in segs:
            if ls.distance(pt) < 1e-6:
                return edge_is_front(a, b, front)
        return False
    if edge_at(cand, pc, front_cand) or edge_at(neigh, pn, front_neigh):
        return args.dist_frente_m
    return args.dist_lateral_m


def grow_generation(seeds, fixed, args, slope, static_tree, static_pieces, via_tree, via_lines, stats, urban_poly=None):
    """Cresce `seeds` em sincronia; `fixed` = sobreviventes de geracoes anteriores."""
    fixed_polys = [f["poly"] for f in fixed]
    for ciclo in range(args.ciclos_por_geracao):
        ativos = [l for l in seeds if not l["bloqueado"] and l["poly"].area < l["potencial"] * 0.999]
        if not ativos:
            break
        all_start = [l["poly"] for l in seeds] + fixed_polys
        all_fronts = [l["front"] for l in seeds] + [f["front"] for f in fixed]
        tree = STRtree(all_start)
        edge_cache = {}
        pending = {}
        for si, l in enumerate(seeds):
            if l["bloqueado"] or l["poly"].area >= l["potencial"] * 0.999:
                continue
            pts = poly_vertices(l["poly"])
            # --- Opcao 3: bloqueio do perimetro -> taxa reduzida; >= limiar congela arestas bloqueadas
            raw, bins, blocked_flags, edge_lens = [], [], [], []
            perim = 0.0
            for a, b in edges_of(pts):
                mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
                ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
                nx, ny = (b[1] - a[1]) / ln, -(b[0] - a[0]) / ln
                s = slope_at(slope, mx + nx * (args.passo_crescimento_m / 2 + 1),
                             my + ny * (args.passo_crescimento_m / 2 + 1))
                fator = math.exp(-args.k_declive * max(0.0, s - args.declive_livre))
                d = args.passo_crescimento_m * fator
                raw.append(d)
                edge_lens.append(ln)
                perim += ln
                bins.append(int(round(math.degrees(math.atan2(ny, nx)) / 10.0)) % 36)
                bl = False
                if d > 1e-9:
                    seg = LineString([(a[0] + nx * d, a[1] + ny * d),
                                      (b[0] + nx * d, b[1] + ny * d)])
                    if len(static_tree.query(seg, predicate="intersects")):
                        bl = True
                    elif urban_poly is not None and not urban_poly.covers(
                            Point(mx + nx * d, my + ny * d)):
                        bl = True
                    else:
                        req_e = (args.dist_frente_m if edge_is_front(a, b, l["front"])
                                 else args.dist_lateral_m)
                        for ni in tree.query(seg, predicate="dwithin",
                                             distance=args.dist_frente_m):
                            ni = int(ni)
                            if ni != si and seg.distance(all_start[ni]) < req_e:
                                bl = True
                                break
                blocked_flags.append(bl)
            fracao_bloq = (sum(edge_lens[i] for i in range(len(edge_lens)) if blocked_flags[i])
                           / perim) if perim > 0 else 0.0
            l["bloqueio_final"] = fracao_bloq
            rate = max(0.0, min(1.0, 1.0 - fracao_bloq))
            if fracao_bloq >= args.bloqueio_limiar_congela:
                stats.setdefault("arestas_congeladas", 0)
                for i in range(len(edge_lens)):
                    if blocked_flags[i] and bins[i] not in l["congeladas"]:
                        l["congeladas"].add(bins[i])
                        stats["arestas_congeladas"] += 1
            deltas = [0.0 if bins[i] in l["congeladas"] else raw[i] * rate
                      for i in range(len(raw))]
            cand = offset_polygon(l["poly"], deltas)
            if cand is not None and cand.area > l["potencial"]:
                cen = cand.centroid
                f = math.sqrt(l["potencial"] / cand.area)
                cand = orient(Polygon([(cen.x + (x - cen.x) * f, cen.y + (y - cen.y) * f)
                                       for x, y in poly_vertices(cand)]), sign=1.0)
            if cand is not None:
                cand = clip_static(cand, static_tree, static_pieces)
            if cand is not None and urban_poly is not None and not cand.within(urban_poly):
                cand = largest_piece(safe_intersection(cand, urban_poly))
            if cand is not None and not cand.is_valid:
                cand = largest_piece(cand.buffer(0))
            if cand is not None:
                prox = tree.query(cand, predicate="dwithin",
                                  distance=args.dist_frente_m + args.passo_crescimento_m + 2)
                for ni in prox:
                    ni = int(ni)
                    if ni == si:
                        continue
                    neigh = all_start[ni]
                    req = closest_req(cand, neigh, l["front"], all_fronts[ni], args, edge_cache)
                    if cand.distance(neigh) < req:
                        cand = largest_piece(safe_difference(cand, neigh.buffer(req, join_style=2)))
                        if cand is None:
                            break
            if cand is None or cand.area < l["poly"].area * 0.98:
                l["travado"] += 1
            else:
                pending[si] = cand
                l["travado"] = rast = 0 if cand.area > l["poly"].area + 0.5 else l["travado"] + 1
            if l["travado"] >= 3:
                l["bloqueado"] = True
        aceitos = []  # (si, poly) ja aplicados neste ciclo: resolve colisao sincronica
        for si, cand in pending.items():
            cb = cand.bounds
            for asi, apoly in aceitos:
                ab = apoly.bounds
                if (cb[2] < ab[0] - args.dist_frente_m or ab[2] < cb[0] - args.dist_frente_m
                        or cb[3] < ab[1] - args.dist_frente_m or ab[3] < cb[1] - args.dist_frente_m):
                    continue
                req = closest_req(cand, apoly, seeds[si]["front"], seeds[asi]["front"], args, edge_cache)
                if cand.distance(apoly) < req:
                    cand = largest_piece(safe_difference(cand, apoly.buffer(req, join_style=2)))
                    if cand is None:
                        break
            if cand is None:
                continue
            aceitos.append((si, cand))
            l = seeds[si]
            l["poly"] = cand
            front, flen = find_front(cand, l["front"])
            if front is not None and flen >= 1.0:
                l["front"] = front
            else:
                # redesigna: aresta mais proxima de um eixo de via
                best, best_d = None, float("inf")
                for a, b in edges_of(poly_vertices(cand)):
                    ln = math.hypot(b[0] - a[0], b[1] - a[1])
                    if ln < 3.0:
                        continue
                    mid = Point((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
                    d = mid.distance(via_lines[int(np.atleast_1d(via_tree.nearest(mid))[0])])
                    if d < best_d:
                        best_d, best = d, (mid.x, mid.y, (b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
                l["front"] = best
                if best is not None:
                    l["frentes_redefinidas"] += 1
        if (ciclo + 1) % 20 == 0:
            log(f"  geracao ciclo {ciclo + 1}/{args.ciclos_por_geracao} "
                f"ativos={len(ativos)} area_media={np.mean([l['poly'].area for l in seeds]):.0f} m2")
    sobreviventes, mortos = [], {"abaixo_min": 0, "sem_frente": 0}
    for l in seeds:
        if not l["poly"].is_valid:
            cleaned = largest_piece(l["poly"].buffer(0))
            if cleaned is not None:
                l["poly"] = cleaned
        _, flen = (find_front(l["poly"], l["front"]) if l["front"] else (None, 0.0))
        if l["poly"].area < args.lote_min_m2:
            mortos["abaixo_min"] += 1
        elif l["front"] is None or flen < 1.0:
            mortos["sem_frente"] += 1
        else:
            sobreviventes.append(l)
    stats["mortos"] = {k: stats["mortos"].get(k, 0) + v for k, v in mortos.items()}
    return sobreviventes


def main():
    ap = argparse.ArgumentParser(description="Lotes-liquen do CityGenMapPlan (etapa 8)")
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--avenues-comuns", default=os.path.join(ROOT, "data", "mapa_city", "swarm_comum", "avenues.json"))
    ap.add_argument("--special-avenues", default=os.path.join(ROOT, "data", "mapa_city", "swarm_especial", "special_avenues.json"))
    ap.add_argument("--pois-especiais", default=os.path.join(ROOT, "data", "mapa_city", "poi_network", "pois_especiais.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"),
                    help="matriz da zona urbana (etapa 2): liquenes so semeiam/crescem dentro dela")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "lichen_lots"))
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "mapa_city", "lichen_lots"))
    ap.add_argument("--largura-via-formiga-comum-m", type=float, default=20.0)
    ap.add_argument("--largura-via-formiga-especial-m", type=float, default=20.0)
    ap.add_argument("--recuo-frente-via-m", type=float, default=0.0,
                    help="recuo extra de qualquer face ao corredor de via (10+recuo de cada lado do eixo); v1: vale p/ todas as faces")
    ap.add_argument("--agua-dist-m", type=float, default=30.0)
    ap.add_argument("--lago-dist-m", type=float, default=300.0)
    ap.add_argument("--potencial-max-m2", type=float, default=50000.0,
                    help="teto absoluto do potencial (escala de shopping grande); faixa 91-100 da escala")
    ap.add_argument("--escala-tier1-mult", type=float, default=5.0,
                    help="sorteio 1-75: potencial U[lote_padrao, lote_padrao*mult]")
    ap.add_argument("--escala-tier2-mult", type=float, default=10.0,
                    help="sorteio 76-90 (metade): potencial U[lote_padrao, lote_padrao*mult]")
    ap.add_argument("--escala-tier2-mult-alt", type=float, default=20.0,
                    help="sorteio 76-90 (outra metade): potencial U[lote_padrao, lote_padrao*mult]")
    ap.add_argument("--potencial-piso-mult", type=float, default=1.5,
                    help="piso do potencial = lote_padrao * mult (rodada atual: 1.5x = 187.5 m2)")
    ap.add_argument("--lote-min-m2", type=float, default=187.5,
                    help="morte abaixo disto; rodada atual: 187.5 m2 = 1.5 lotes padrao")
    ap.add_argument("--bloqueio-limiar-congela", type=float, default=0.5,
                    help="Opcao 3: fracao bloqueada do perimetro a partir da qual arestas parcialmente bloqueadas congelam definitivamente")
    ap.add_argument("--prob-retangulo", type=float, default=0.75,
                    help="probabilidade de a forma raiz ser retangulo (se 'retangulo' estiver em --formas)")
    ap.add_argument("--lote-padrao-m2", type=float, default=125.0)
    ap.add_argument("--frente-minima-m", type=float, default=5.0)
    ap.add_argument("--dist-frente-m", type=float, default=12.0)
    ap.add_argument("--dist-lateral-m", type=float, default=1.0)
    ap.add_argument("--semeadura-passo-m", type=float, default=10.0,
                    help="estilo horta: distancia constante entre sementes da mesma fileira linear")
    ap.add_argument("--zona-especial-raio-m", type=float, default=350.0,
                    help="POI Especial so referencia inicio/fim da zona propicia (disco deste raio em torno dele)")
    ap.add_argument("--semeadura-recuo-via-m", type=float, default=1.5,
                    help="folga da frente da semente ancorada ate a borda do corredor de via")
    ap.add_argument("--semeadura-dist-via-max-m", type=float, default=60.0,
                    help="teto de distancia semente->borda do corredor na validacao da semente ancorada")
    ap.add_argument("--semente-dist-min-m", type=float, default=15.0)
    ap.add_argument("--passo-crescimento-m", type=float, default=2.5)
    ap.add_argument("--ciclos-por-geracao", type=int, default=120)
    ap.add_argument("--max-geracoes", type=int, default=10)
    ap.add_argument("--raio-reproducao-m", type=float, default=100.0,
                    help="filho nasce ate esta distancia do pai (rodada atual: 100 m, aglomerado)")
    ap.add_argument("--reproducao-dist-via-max-m", type=float, default=250.0,
                    help="filho so nasce a ate esta distancia da borda do corredor da via mais proxima (impede migracao em cadeia p/ fora da malha)")
    ap.add_argument("--tentativas-reproducao", type=int, default=40)
    ap.add_argument("--declive-livre", type=float, default=0.28)
    ap.add_argument("--k-declive", type=float, default=6.0)
    ap.add_argument("--k-semeadura", type=float, default=4.0)
    ap.add_argument("--formas", nargs="+", default=["quadrado", "retangulo"],
                    help="formas raiz disponiveis; retangulo com peso --prob-retangulo (rodada atual: predominante)")
    ap.add_argument("--modo-lichen", choices=["individual", "jardineiro", "ambos", "recorte"], default="recorte",
                    help="individual=semeadura linear+reproducao; jardineiro=plantio por bolsos com schemas (8b); recorte=ruas internas+quarteiroes subdivididos (8c); ambos=jardineiro primeiro, individual por cima")
    ap.add_argument("--profundidade-quarteirao-m", type=float, default=70.0)
    ap.add_argument("--comprimento-quarteirao-m", type=float, default=140.0)
    ap.add_argument("--largura-rua-interna-m", type=float, default=12.0)
    ap.add_argument("--lote-profundidade-frente-ratio", type=float, default=2.5,
                    help="profundidade do lote / frente do lote no recorte")
    ap.add_argument("--declive-max-lote", type=float, default=0.6,
                    help="lote do recorte com declive medio do centroide acima disto e descartado")
    ap.add_argument("--equipamento-chance", type=float, default=0.01,
                    help="chance por bolso de virar lote unico gigante (equipamento)")
    ap.add_argument("--equipamento-min-m2", type=float, default=20000.0,
                    help="area minima do bolso p/ valer o sorteio de equipamento")
    ap.add_argument("--equipamento-max-m2", type=float, default=50000.0,
                    help="area maxima do bolso p/ valer o sorteio de equipamento (UPD-400: sem teto, bolso fundido virou lote unico de 278 mil m2)")
    ap.add_argument("--miter-limite", type=float, default=2.5,
                    help="razao maxima (distancia do vertice / meia-largura) do encontro miter nas quinas")
    ap.add_argument("--miter-angulo-min-graus", type=float, default=10.0,
                    help="angulo minimo do setor p/ gerar patch miter numa dobra/juncao")
    ap.add_argument("--ciclos-validacao-min", type=int, default=8)
    ap.add_argument("--ciclos-validacao-max", type=int, default=40)
    ap.add_argument("--ciclos-mutacao", type=int, default=30,
                    help="ciclos de crescimento das bordas apos o schema validar")
    ap.add_argument("--tentativas-schema-max", type=int, default=6,
                    help="maximo de tentativas por bolso descendo a densidade ate o liquen unico")
    args = ap.parse_args()
    if not args.ativo:
        log("etapa DESATIVADA (--no-ativo): nada gerado")
        return
    t0 = time.time()
    rng = random.Random(args.seed)
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    stats = {"mortos": {}, "rejeitadas_declive": 0, "rejeitadas_via": 0, "rejeitadas_zona_urbana": 0}

    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    urban = np.load(args.mapa_urbano) > 0
    assert urban.shape == water.shape, f"mapa urbano {urban.shape} != agua {water.shape}"

    def urban_at(x, y):
        col = min(urban.shape[1] - 1, max(0, int(x // CELL)))
        row = min(urban.shape[0] - 1, max(0, int((MAP_M - y) // CELL)))
        return bool(urban[row, col])
    smooth = ndimage.uniform_filter(H, size=5, mode="nearest")
    gy, gx = np.gradient(smooth, CELL)
    slope = np.hypot(gx, gy)
    edt_in = ndimage.distance_transform_edt(water)
    dist_water = ndimage.distance_transform_edt(~water) * CELL
    lake_core = edt_in >= 8
    dist_lake = ndimage.distance_transform_edt(~lake_core) * CELL

    comuns = json.load(open(args.avenues_comuns, encoding="utf-8"))
    especiais = json.load(open(args.special_avenues, encoding="utf-8"))
    pois = json.load(open(args.pois_especiais, encoding="utf-8"))

    half_c = args.largura_via_formiga_comum_m / 2.0 + args.recuo_frente_via_m
    half_e = args.largura_via_formiga_especial_m / 2.0 + args.recuo_frente_via_m
    via_pieces, via_lines, via_half = [], [], []
    for e in comuns:
        ls = LineString([(float(x), float(y)) for x, y in e["pts"]])
        via_lines.append(ls)
        via_half.append(half_c)
        via_pieces.append(ls.buffer(half_c))
    n_comum_pieces = len(via_pieces)
    for e in especiais:
        if e["tipo"] not in ("especial", "conector"):
            continue
        ls = LineString([(float(x), float(y)) for x, y in e["pts"]])
        via_lines.append(ls)
        via_half.append(half_e)
        via_pieces.append(ls.buffer(half_e))
    # Patches miter: nas dobras/juncoes, estica a borda externa ate o encontro
    # das duas bordas (limite --miter-limite x meia-largura), fechando a brecha
    # entre corredores retos. O patch entra nos corredores ANTES do recorte:
    # a cunha vira rua, a lasca some e a frente vizinha vira face reta p/ a via.
    miter_patches = []
    if args.miter_limite > 0:
        def _unit(ax, ay):
            n = math.hypot(ax, ay)
            return (ax / n, ay / n) if n > 1e-9 else None
        nos, grade = {}, {}
        def _no(x, y):
            gx, gy = int(x // 2.0), int(y // 2.0)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for kk in grade.get((gx + dx, gy + dy), ()):
                        if math.hypot(x - nos[kk][0], y - nos[kk][1]) <= 1.5:
                            return kk
            kk = len(nos)
            nos[kk] = [x, y, []]
            grade.setdefault((gx, gy), []).append(kk)
            return kk
        for li, ls in enumerate(via_lines):
            r = via_half[li]
            cs = list(ls.coords)
            for vi, (x, y) in enumerate(cs):
                kk = _no(x, y)
                if vi > 0:
                    u = _unit(cs[vi - 1][0] - x, cs[vi - 1][1] - y)
                    if u:
                        nos[kk][2].append((u[0], u[1], r))
                if vi < len(cs) - 1:
                    u = _unit(cs[vi + 1][0] - x, cs[vi + 1][1] - y)
                    if u:
                        nos[kk][2].append((u[0], u[1], r))
        _vt = STRtree(via_lines)
        for li, ls in enumerate(via_lines):
            for (x, y) in (ls.coords[0], ls.coords[-1]):
                p = Point(x, y)
                for j in _vt.query(p.buffer(1.5)):
                    j = int(j)
                    if j == li:
                        continue
                    outra = via_lines[j]
                    if p.distance(outra) > 1.0:
                        continue
                    if min(math.hypot(x - ox, y - oy) for ox, oy in outra.coords) <= 1.5:
                        continue
                    proj = outra.project(p)
                    ip = outra.interpolate(proj)
                    kk = _no(ip.x, ip.y)
                    cs, acc = list(outra.coords), 0.0
                    for a, b in zip(cs, cs[1:]):
                        ln = math.hypot(b[0] - a[0], b[1] - a[1])
                        if acc <= proj <= acc + ln:
                            for vx, vy in (a, b):
                                u = _unit(vx - ip.x, vy - ip.y)
                                if u:
                                    nos[kk][2].append((u[0], u[1], via_half[j]))
                            break
                        acc += ln
                    u = _unit(x - ip.x, y - ip.y)
                    if u:
                        nos[kk][2].append((u[0], u[1], via_half[li]))
                    break
        for x, y, dirs in nos.values():
            if len(dirs) < 2:
                continue
            unicos = {}
            for ux, uy, r in dirs:
                chave = (round(ux, 3), round(uy, 3))
                if chave not in unicos or r > unicos[chave][2]:
                    unicos[chave] = (ux, uy, r)
            ds = sorted(unicos.values(), key=lambda d: math.atan2(d[1], d[0]))
            if len(ds) < 2:
                continue
            for ii in range(len(ds)):
                u1 = ds[ii]
                u2 = ds[(ii + 1) % len(ds)]
                delta = (math.atan2(u2[1], u2[0]) - math.atan2(u1[1], u1[0])) % (2 * math.pi)
                if delta < math.radians(args.miter_angulo_min_graus) or delta >= math.pi - 1e-9:
                    continue
                n1 = (-u1[1], u1[0])
                n2 = (u2[1], -u2[0])
                r1, r2 = u1[2], u2[2]
                rhs = (n2[0] * r2 - n1[0] * r1, n2[1] * r2 - n1[1] * r1)
                det = u1[0] * (-u2[1]) - u1[1] * (-u2[0])
                if abs(det) < 1e-9:
                    continue
                t = (rhs[0] * (-u2[1]) - rhs[1] * (-u2[0])) / det
                q1 = (x + n1[0] * r1, y + n1[1] * r1)
                q2 = (x + n2[0] * r2, y + n2[1] * r2)
                mx, my = q1[0] + u1[0] * t, q1[1] + u1[1] * t
                dist = math.hypot(mx - x, my - y)
                teto = max(r1, r2) * args.miter_limite
                if dist > teto:
                    mx, my = x + (mx - x) * teto / dist, y + (my - y) * teto / dist
                    dist = teto
                if dist <= max(r1, r2) * 0.99:
                    continue
                patch = Polygon([(x, y), q1, (mx, my), q2])
                if patch.is_valid and patch.area > 0.5:
                    miter_patches.append(patch)
    via_pieces = via_pieces + miter_patches
    via_tree = STRtree(via_lines)
    static_pieces = list(via_pieces)
    static_pieces += mask_to_polys(dist_water <= args.agua_dist_m)
    static_pieces += mask_to_polys((dist_lake <= args.lago_dist_m) & (~water) | lake_core)
    static_tree = STRtree(static_pieces)
    via_piece_tree = STRtree(via_pieces)
    # Zona urbana como poligono proprio (NAO usar mask_to_polys(~urban): contornos
    # externos perdem o buraco e viram peca do mapa inteiro). Retangulo exato da
    # matriz quando ela e um retangulo cheio; senao, uniao dos contornos dela.
    _rows = np.where(urban.any(axis=1))[0]
    _cols = np.where(urban.any(axis=0))[0]
    _ux0, _ux1 = float(_cols.min() * CELL), float((_cols.max() + 1) * CELL)
    _uy1, _uy0 = MAP_M - float(_rows.min() * CELL), MAP_M - float((_rows.max() + 1) * CELL)
    if int(urban.sum()) == (_cols.max() - _cols.min() + 1) * (_rows.max() - _rows.min() + 1):
        urban_poly = Polygon([(_ux0, _uy0), (_ux1, _uy0), (_ux1, _uy1), (_ux0, _uy1)])
    else:
        from shapely.ops import unary_union
        urban_poly = unary_union(mask_to_polys(urban))
    log(f"corredores: comuns={n_comum_pieces} especiais={len(via_pieces) - n_comum_pieces - len(miter_patches)} "
        f"miter={len(miter_patches)} pecas_estaticas={len(static_pieces)} zona_urbana={int(urban.sum()) * 100} m2")

    # distancia ao eixo de via (grade 10 m) p/ frentes elegiveis (aprox. estatistica)
    via_raster = np.zeros(water.shape, dtype=np.uint8)
    for ls in via_lines:
        pts = [(int(x // CELL), int((MAP_M - y) // CELL)) for x, y in ls.coords]
        cv2.polylines(via_raster, [np.array(pts)], False, 1, 1)
    dist_via_axis = ndimage.distance_transform_edt(via_raster == 0) * CELL

    def seed_valid(point, lic, index, via_max=None):
        if not (20 <= point[0] <= MAP_M - 20 and 20 <= point[1] <= MAP_M - 20):
            return False
        if not urban_at(point[0], point[1]):
            stats["rejeitadas_zona_urbana"] += 1
            return False
        s = slope_at(slope, point[0], point[1])
        if rng.random() > math.exp(-args.k_semeadura * max(0.0, s - args.declive_livre)):
            stats["rejeitadas_declive"] += 1
            return False
        dist_borda_via = slope_at(dist_via_axis, point[0], point[1]) - (
            args.largura_via_formiga_comum_m / 2.0 + args.recuo_frente_via_m)
        if dist_borda_via > (args.semeadura_dist_via_max_m if via_max is None else via_max):
            stats["rejeitadas_via"] += 1
            return False
        for i in static_tree.query(lic["poly"], predicate="intersects"):
            if lic["poly"].intersection(static_pieces[int(i)]).area > 0.01:
                return False
        if lic["poly"].difference(urban_poly).area > 0.01:
            stats["rejeitadas_zona_urbana"] += 1
            return False
        return not index.too_close(lic["poly"], args.semente_dist_min_m)

    def try_seed(point, index, anchor=False, via_max=None, anchor_target=None):
        lic = make_seed(point, rng, args, via_tree, via_lines)
        if lic is None:
            return None
        if anchor_target is not None:
            # semeadura linear: encosta o ponto medio da frente em ponto exato
            # da fileira (slot), sem folga sorteada — a fileira fica alinhada.
            from shapely.affinity import translate as shp_translate
            fx, fy = lic["front"][0], lic["front"][1]
            dx, dy = anchor_target[0] - fx, anchor_target[1] - fy
            lic["poly"] = orient(shp_translate(lic["poly"], xoff=dx, yoff=dy), sign=1.0)
            lic["front"] = (fx + dx, fy + dy, lic["front"][2], lic["front"][3])
            cen = lic["poly"].centroid
            lic["semente"] = (cen.x, cen.y)
            point = (cen.x, cen.y)
        elif anchor:
            # encosta o ponto medio da frente na borda do corredor da via mais
            # proxima (+ folga sorteada): o lote nasce de frente para a rua e
            # cresce para dentro do bolso, com a frente barrada pelo corredor.
            from shapely.affinity import translate as shp_translate
            vi = int(np.atleast_1d(via_tree.nearest(Point(point)))[0])
            _, alvo = nearest_points(Point(point), via_lines[vi])
            vx, vy = point[0] - alvo.x, point[1] - alvo.y
            vn = math.hypot(vx, vy)
            if vn < 1e-6:
                return None
            ux, uy = vx / vn, vy / vn
            gap = rng.uniform(0.5, 3.0)
            fx, fy = lic["front"][0], lic["front"][1]
            dest_x = alvo.x + ux * (via_half[vi] + gap)
            dest_y = alvo.y + uy * (via_half[vi] + gap)
            dx, dy = dest_x - fx, dest_y - fy
            lic["poly"] = orient(shp_translate(lic["poly"], xoff=dx, yoff=dy), sign=1.0)
            lic["front"] = (fx + dx, fy + dy, lic["front"][2], lic["front"][3])
            cen = lic["poly"].centroid
            lic["semente"] = (cen.x, cen.y)
            point = (cen.x, cen.y)
        if not seed_valid(point, lic, index, via_max):
            return None
        index.add(lic["poly"])
        return lic

    # --- JARDINEIRO (etapa 8b): plantio por bolsos delimitados com schemas ---
    SCHEMAS_JARDINEIRO = [
        {"nome": "residencial_denso", "min": 100.0, "alvo": 200.0, "max": 600.0, "peso": 3},
        {"nome": "residencial", "min": 187.5, "alvo": 450.0, "max": 1500.0, "peso": 3},
        {"nome": "comercial", "min": 400.0, "alvo": 900.0, "max": 4000.0, "peso": 2},
        {"nome": "publico_grandes", "min": 1000.0, "alvo": 2500.0, "max": 50000.0, "peso": 1},
    ]

    def run_gardener():
        import copy as _copy
        from shapely.ops import unary_union
        from shapely.affinity import rotate as shp_rotate
        bolsos_uni = urban_poly.difference(unary_union(static_pieces))
        geoms = []
        pilha = [bolsos_uni]
        while pilha:
            g = pilha.pop()
            if g is None or g.is_empty:
                continue
            if isinstance(g, Polygon):
                geoms.append(g)
            elif hasattr(g, "geoms"):
                pilha.extend(list(g.geoms))
        bolsos = [p for p in geoms if p.area >= args.lote_padrao_m2]
        bolsos.sort(key=lambda p: (-p.area, p.centroid.x, p.centroid.y))
        log(f"jardineiro: {len(bolsos)} bolsos >= {args.lote_padrao_m2:.0f} m2")
        sobreviventes = []
        jstats = {"bolsos": len(bolsos), "sementes_iniciais": 0, "tentativas": 0,
                  "esquemas_eliminados": 0, "fallback_unico": 0, "vazios": 0,
                  "sucesso_por_schema": {}}

        def prazo_ciclos(area_min):
            s_min = math.sqrt(area_min)
            base = (s_min - 10.0) / (2.0 * args.passo_crescimento_m * 0.7) if s_min > 10.0 else 0.0
            return int(min(args.ciclos_validacao_max,
                           max(args.ciclos_validacao_min, math.ceil(base * 2.0))))

        def crescer(seeds_list, ciclos, lote_min):
            a2 = _copy.copy(args)
            a2.ciclos_por_geracao = ciclos
            a2.lote_min_m2 = lote_min
            return grow_generation(seeds_list, list(sobreviventes), a2, slope, static_tree,
                                   static_pieces, via_tree, via_lines, stats,
                                   urban_poly=urban_poly)

        def plantar(pocket, count, schema):
            pts_front = []
            s = math.sqrt(pocket.area / count) if count > 1 else math.sqrt(pocket.area)
            if count == 1:
                pts_front = [(pocket.representative_point(), None)]
            else:
                rect = pocket.minimum_rotated_rectangle
                coords = list(rect.exterior.coords)[:-1]
                ux, uy, best_ln = 1.0, 0.0, -1.0
                for a, b in zip(coords, coords[1:] + coords[:1]):
                    ln = math.hypot(b[0] - a[0], b[1] - a[1])
                    if ln > best_ln:
                        best_ln, ux, uy = ln, (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
                ang_u = math.degrees(math.atan2(uy, ux))
                ca, sa = math.cos(math.radians(ang_u)), math.sin(math.radians(ang_u))
                rot = shp_rotate(pocket, -ang_u, origin=(0, 0))
                eroded = rot.buffer(-3.0)
                if eroded.is_empty:
                    eroded = rot
                cand = []
                for _ in range(25):
                    minx, miny, maxx, maxy = eroded.bounds
                    cand = []
                    yy, row = miny + s / 2.0, 0
                    while yy < maxy:
                        xx = minx + s / 2.0
                        while xx < maxx:
                            if eroded.covers(Point(xx, yy)):
                                cand.append((xx, yy, row))
                            xx += s
                        yy += s
                        row += 1
                    if len(cand) <= count:
                        break
                    s *= math.sqrt(len(cand) / count) * 1.05
                vx, vy = -sa, ca
                for xx, yy, row in cand:
                    px = xx * ca - yy * sa
                    py = xx * sa + yy * ca
                    fang = math.atan2(vy, vx) if row % 2 == 0 else math.atan2(-vy, -vx)
                    pts_front.append((Point(px, py), fang))
                if len(pts_front) > count:
                    stride = len(pts_front) / count
                    pts_front = [pts_front[int(i * stride)] for i in range(count)]
            seeds_p = []
            for pt, fang in pts_front:
                edge = count == 1 or pt.distance(pocket.exterior) < s * 0.75
                if count == 1:
                    pot = args.potencial_max_m2
                elif edge:
                    pot = schema["max"] * rng.uniform(0.7, 1.0)
                else:
                    pot = min(schema["max"], max(schema["min"],
                                                 rng.uniform(schema["alvo"] * 0.85,
                                                             schema["alvo"] * 1.3)))
                lic = make_seed((pt.x, pt.y), rng, args, via_tree, via_lines, front_angle=fang)
                if lic is None:
                    continue
                lic["potencial"] = pot
                lic["schema"] = schema["nome"]
                if count > 1:
                    poly = lic["poly"]
                    minx, miny, maxx, maxy = poly.bounds
                    dmax = math.hypot(maxx - minx, maxy - miny)
                    limite = s * 0.85
                    if dmax > limite and dmax > 0:
                        f = limite / dmax
                        cen = poly.centroid
                        poly = orient(Polygon([(cen.x + (x - cen.x) * f,
                                                 cen.y + (y - cen.y) * f)
                                                for x, y in poly_vertices(poly)]), sign=1.0)
                        lic["poly"] = poly
                        fr, _fl = find_front(poly, lic["front"])
                        if fr is not None:
                            lic["front"] = fr
                cen = lic["poly"].centroid
                if not urban_at(cen.x, cen.y):
                    stats["rejeitadas_zona_urbana"] += 1
                    continue
                sl = slope_at(slope, cen.x, cen.y)
                if rng.random() > math.exp(-args.k_semeadura * max(0.0, sl - args.declive_livre)):
                    stats["rejeitadas_declive"] += 1
                    continue
                bad = False
                for i in static_tree.query(lic["poly"], predicate="intersects"):
                    if lic["poly"].intersection(static_pieces[int(i)]).area > 0.01:
                        bad = True
                        break
                if bad or lic["poly"].difference(urban_poly).area > 0.01:
                    continue
                distmin = min(args.semente_dist_min_m, s * 0.6) if count > 1 else args.semente_dist_min_m
                if any(lic["poly"].distance(o["poly"]) < distmin
                       for o in seeds_p + sobreviventes):
                    continue
                seeds_p.append(lic)
            return seeds_p

        for bi, pocket in enumerate(bolsos):
            schema = rng.choices(SCHEMAS_JARDINEIRO,
                                 weights=[s["peso"] for s in SCHEMAS_JARDINEIRO])[0]
            count0 = max(1, round(pocket.area / schema["alvo"] * rng.uniform(0.85, 1.15)))
            counts = []
            c = count0
            while len(counts) < args.tentativas_schema_max:
                counts.append(c)
                if c == 1:
                    break
                c = max(1, c // 2)
            sucesso = False
            for ai, count in enumerate(counts):
                if count == 1:
                    schema_eff = {"nome": "unico", "min": args.lote_padrao_m2,
                                  "alvo": pocket.area, "max": args.potencial_max_m2}
                else:
                    schema_eff = schema
                seeds_p = plantar(pocket, count, schema_eff)
                if ai == 0:
                    jstats["sementes_iniciais"] += len(seeds_p)
                jstats["tentativas"] += 1
                if not seeds_p:
                    continue
                surv = crescer(seeds_p, prazo_ciclos(schema_eff["min"]), schema_eff["min"])
                if len(surv) < len(seeds_p):
                    jstats["esquemas_eliminados"] += 1
                    continue
                surv2 = crescer(surv, args.ciclos_mutacao, schema_eff["min"])
                sobreviventes.extend(surv2)
                jstats["sucesso_por_schema"][schema_eff["nome"]] = \
                    jstats["sucesso_por_schema"].get(schema_eff["nome"], 0) + 1
                if count == 1:
                    jstats["fallback_unico"] += 1
                sucesso = True
                break
            if not sucesso:
                jstats["vazios"] += 1
            if (bi + 1) % 50 == 0:
                log(f"  jardineiro bolso {bi + 1}/{len(bolsos)} lotes={len(sobreviventes)}")
        stats["jardineiro"] = jstats
        log(f"jardineiro fim: bolsos={len(bolsos)} lotes={len(sobreviventes)} "
            f"tentativas={jstats['tentativas']} eliminados={jstats['esquemas_eliminados']} "
            f"unico={jstats['fallback_unico']} vazios={jstats['vazios']}")
        return sobreviventes

    def run_recorte():
        """Etapa 8c: ruas internas recortam cada bolso em quarteiroes; cada
        quarteirao e subdividido em lotes por testada (schema por quarteirao)."""
        from shapely.ops import unary_union
        from shapely.affinity import rotate as shp_rotate
        bolsos_uni = urban_poly.difference(unary_union(static_pieces))
        geoms, pilha = [], [bolsos_uni]
        while pilha:
            g = pilha.pop()
            if g is None or g.is_empty:
                continue
            if isinstance(g, Polygon):
                geoms.append(g)
            elif hasattr(g, "geoms"):
                pilha.extend(list(g.geoms))
        bolsos = [p for p in geoms if p.area >= args.lote_padrao_m2]
        bolsos.sort(key=lambda p: (-p.area, p.centroid.x, p.centroid.y))
        log(f"recorte: {len(bolsos)} bolsos >= {args.lote_padrao_m2:.0f} m2")
        sobreviventes = []
        fontes_internas, fontes_faixas = [], []
        stats["fontes_ruas_internas"] = fontes_internas
        stats["fontes_faixas"] = fontes_faixas
        rstats = {"bolsos": len(bolsos), "quarteiroes": 0, "ruas_internas": 0,
                  "descartados_declive": 0, "descartados_pequenos": 0,
                  "lotes_por_schema": {}}
        W = args.largura_rua_interna_m

        def faixa_ruas(minv, maxv, passo_bloco):
            faixas = []
            v = minv + passo_bloco
            while v < maxv - 1.0:
                faixas.append((v, min(v + W, maxv)))
                v += passo_bloco + W
            return faixas

        for pocket in bolsos:
            rect = pocket.minimum_rotated_rectangle
            coords = list(rect.exterior.coords)[:-1]
            ux, uy, best_ln = 1.0, 0.0, -1.0
            for a, b in zip(coords, coords[1:] + coords[:1]):
                ln = math.hypot(b[0] - a[0], b[1] - a[1])
                if ln > best_ln:
                    best_ln, ux, uy = ln, (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
            ang_u = math.degrees(math.atan2(uy, ux))
            pocket_rot = shp_rotate(pocket, -ang_u, origin=(0, 0))
            minx, miny, maxx, maxy = pocket_rot.bounds
            ruas_rot = []
            for y0, y1 in faixa_ruas(miny, maxy, args.profundidade_quarteirao_m):
                ruas_rot.append(Polygon([(minx - 10, y0), (maxx + 10, y0),
                                         (maxx + 10, y1), (minx - 10, y1)]))
            for x0, x1 in faixa_ruas(minx, maxx, args.comprimento_quarteirao_m):
                ruas_rot.append(Polygon([(x0, miny - 10), (x1, miny - 10),
                                         (x1, maxy + 10), (x0, maxy + 10)]))
            rstats["ruas_internas"] += len(ruas_rot)
            blocos_rot = pocket_rot.difference(unary_union(ruas_rot)) if ruas_rot else pocket_rot
            blocos = []
            pilha = [blocos_rot]
            while pilha:
                g = pilha.pop()
                if g is None or g.is_empty:
                    continue
                if isinstance(g, Polygon):
                    if g.area >= args.lote_padrao_m2:
                        blocos.append(g)
                elif hasattr(g, "geoms"):
                    pilha.extend(list(g.geoms))
            rstats["quarteiroes"] += len(blocos)
            ruas_orig = [shp_rotate(r, ang_u, origin=(0, 0)) for r in ruas_rot]
            candidatos_pocket = []
            faixas_fileira_rot = []
            # equipamento: 1% por bolso vira lote unico gigante se qualificar
            # (UPD-400: elegivel so na faixa min..max — bolso acima do teto
            # volta ao recorte normal em quarteiroes)
            if (args.equipamento_min_m2 <= pocket.area <= args.equipamento_max_m2
                    and not list(pocket.interiors)):
                rstats["equipamento_elegiveis"] = rstats.get("equipamento_elegiveis", 0) + 1
            if (args.equipamento_min_m2 <= pocket.area <= args.equipamento_max_m2
                    and not list(pocket.interiors)
                    and rng.random() < args.equipamento_chance):
                cen_eq = pocket.centroid
                if slope_at(slope, cen_eq.x, cen_eq.y) <= args.declive_max_lote:
                    candidatos_pocket.append((orient(pocket, sign=1.0), "equipamento", cen_eq, None))
                    rstats["equipamento_bolsos"] = rstats.get("equipamento_bolsos", 0) + 1
                    blocos = []
            if blocos:
                # fontes da etapa 9 so nos bolsos subdivididos: bolso
                # equipamento vira lote unico e nao tem ruas internas
                fontes_internas.extend(
                    g for g in (r.intersection(pocket) for r in ruas_orig)
                    if not g.is_empty)
            CAP_MULT = {"residencial_denso": 1.0, "residencial": 1.5,
                        "comercial": 2.0, "publico_grandes": 3.0}
            for bloco_rot in blocos:
                schema0 = rng.choices(SCHEMAS_JARDINEIRO,
                                      weights=[s["peso"] for s in SCHEMAS_JARDINEIRO])[0]
                rstats["selecao_schema"] = rstats.get("selecao_schema", {})
                rstats["selecao_schema"][schema0["nome"]] = \
                    rstats["selecao_schema"].get(schema0["nome"], 0) + 1
                mult = CAP_MULT.get(schema0["nome"], 1.0)
                schema = dict(schema0)
                schema["alvo"] = schema0["alvo"] * mult
                schema["max"] = schema0["max"] * mult
                if bloco_rot.area < schema["min"]:
                    schema = {"nome": "unico", "min": args.lote_padrao_m2,
                              "alvo": bloco_rot.area, "max": args.potencial_max_m2}
                ratio = args.lote_profundidade_frente_ratio
                front_alvo = math.sqrt(schema["alvo"] / ratio)
                depth_alvo = front_alvo * ratio
                bminx, bminy, bmaxx, bmaxy = bloco_rot.bounds
                Wb, Hb = bmaxx - bminx, bmaxy - bminy
                n_pares = max(1, int(round((Hb + W) / (2.0 * depth_alvo + W))))
                row_depth = (Hb - (n_pares - 1) * W) / (2.0 * n_pares)
                if row_depth < 4.0:
                    n_pares = 1
                    row_depth = Hb / 2.0
                n_cols = max(1, int(round(Wb / front_alvo))) if Wb > 0 else 1
                pesos = [rng.uniform(0.8, 1.2) for _ in range(n_cols)]
                soma_p = sum(pesos) or 1.0
                col_ws = [Wb * p / soma_p for p in pesos]
                # celulas [fileira][coluna] -> poligono clipado no bloco
                celulas = {}
                frentes_guess = {}
                y = bminy
                linhas = []
                for par in range(n_pares):
                    linhas.append((y, y + row_depth))                    # inferior: frente -v
                    linhas.append((y + row_depth, y + 2.0 * row_depth))  # superior: frente +v
                    if par < n_pares - 1:
                        gy0 = y + 2.0 * row_depth
                        faixas_fileira_rot.append(Polygon([
                            (bminx - 10, gy0), (bmaxx + 10, gy0),
                            (bmaxx + 10, gy0 + W), (bminx - 10, gy0 + W)]))
                    y += 2.0 * row_depth + W
                for ri, (ry0, ry1) in enumerate(linhas):
                    x = bminx
                    for ci, cw in enumerate(col_ws):
                        rect_cell = Polygon([(x, ry0), (x + cw, ry0), (x + cw, ry1), (x, ry1)])
                        inter = rect_cell.intersection(bloco_rot)
                        lot = largest_piece(inter)
                        if lot is not None and not lot.is_empty:
                            celulas[(ri, ci)] = lot
                            fy = ry0 if ri % 2 == 0 else ry1
                            frentes_guess[(ri, ci)] = (x + cw / 2.0, fy)
                        x += cw
                # celulas abaixo do minimo do schema OU lascas clipadas (<50% do alvo):
                # absorvidas pelo vizinho maior
                limiar_abs = max(schema["min"], 0.5 * schema["alvo"]) \
                    if schema["nome"] != "unico" else schema["min"]
                mudou = True
                while mudou:
                    mudou = False
                    pequenos = sorted([k for k, p in celulas.items() if p.area < limiar_abs],
                                      key=lambda k: celulas[k].area)
                    for k in pequenos:
                        if k not in celulas:
                            continue
                        if celulas[k].area >= limiar_abs:
                            continue
                        ri, ci = k
                        viz = [(ri + dr, ci + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                        viz = [v for v in viz if v in celulas]
                        if not viz:
                            if celulas[k].area >= schema["min"]:
                                continue
                            del celulas[k]
                            frentes_guess.pop(k, None)
                            rstats["descartados_pequenos"] += 1
                            mudou = True
                            continue
                        alvo_k = max(viz, key=lambda v: celulas[v].area)
                        celulas[alvo_k] = celulas[alvo_k].union(celulas[k])
                        if not celulas[alvo_k].is_valid:
                            celulas[alvo_k] = largest_piece(celulas[alvo_k].buffer(0)) or celulas[alvo_k]
                        del celulas[k]
                        frentes_guess.pop(k, None)
                        mudou = True
                # volta ao sistema original e coleta candidatos do bolso
                for (ri, ci), lot_rot in celulas.items():
                    if lot_rot.area < schema["min"] * 0.5:
                        rstats["descartados_pequenos"] += 1
                        continue
                    lot = shp_rotate(lot_rot, ang_u, origin=(0, 0))
                    if isinstance(lot, MultiPolygon):
                        lot = largest_piece(lot) or lot
                    lot = orient(lot, sign=1.0)
                    cen = lot.centroid
                    if slope_at(slope, cen.x, cen.y) > args.declive_max_lote:
                        rstats["descartados_declive"] += 1
                        continue
                    ca_u = math.cos(math.radians(ang_u))
                    sa_u = math.sin(math.radians(ang_u))
                    if schema["nome"] == "unico":
                        dir_front = None
                    elif ri % 2 == 0:
                        dir_front = (sa_u, -ca_u)
                    else:
                        dir_front = (-sa_u, ca_u)
                    candidatos_pocket.append((lot, schema["nome"], cen, dir_front))
            # frente SO para rua/avenida de verdade: rua interna do bolso, faixa de
            # rua entre fileiras ou corredor de avenida. Vao de divisa (1 m, fundo
            # com fundo, parede com parede) e vazio generico NAO qualificam.
            ruas_todas = ruas_orig + [shp_rotate(r, ang_u, origin=(0, 0))
                                      for r in faixas_fileira_rot]
            fontes_faixas.extend(
                g for g in (shp_rotate(r, ang_u, origin=(0, 0)).intersection(pocket)
                            for r in faixas_fileira_rot) if not g.is_empty)
            if candidatos_pocket:
                tree_pocket = STRtree([c[0] for c in candidatos_pocket])
                pocket_results = []
                borda_urbana = urban_poly.boundary
                for lot, nome_schema, cen, dir_front in candidatos_pocket:
                    vls = poly_vertices(lot)
                    eds = edges_of(vls)
                    n_ed = len(eds)

                    def cadeia(i0):
                        a0, b0 = eds[i0]
                        ux0 = (b0[0] - a0[0]) / (math.hypot(b0[0] - a0[0], b0[1] - a0[1]) or 1.0)
                        uy0 = (b0[1] - a0[1]) / (math.hypot(b0[0] - a0[0], b0[1] - a0[1]) or 1.0)
                        def colinear(a, b):
                            dx, dy = b[0] - a[0], b[1] - a[1]
                            ln = math.hypot(dx, dy)
                            if ln < 1e-9 or abs((dx / ln) * ux0 + (dy / ln) * uy0) < 0.999:
                                return False
                            mx = (a[0] + b[0]) / 2.0
                            my = (a[1] + b[1]) / 2.0
                            return abs((mx - a0[0]) * -uy0 + (my - a0[1]) * ux0) < 0.1
                        ini = i0
                        while colinear(*eds[(ini - 1) % n_ed]) and (ini - 1) % n_ed not in (
                                (ini + k) % n_ed for k in range(1, n_ed)):
                            ini = (ini - 1) % n_ed
                            if ini == i0:
                                break
                        fim = i0
                        while colinear(*eds[(fim + 1) % n_ed]):
                            fim = (fim + 1) % n_ed
                            if fim == i0:
                                break
                        p_ini = eds[ini][0]
                        p_fim = eds[fim][1]
                        tot = math.hypot(p_fim[0] - p_ini[0], p_fim[1] - p_ini[1])
                        return p_ini, p_fim, tot

                    best_e, best_ln, best_score = None, -1.0, -2.0
                    fallback_e, fallback_ln, fallback_dist = None, -1.0, float("inf")
                    for idx_e, (a, b) in enumerate(eds):
                        p_ini, p_fim, ln = cadeia(idx_e)
                        if ln <= 0:
                            continue
                        ux_c = (p_fim[0] - p_ini[0]) / ln
                        uy_c = (p_fim[1] - p_ini[1]) / ln
                        mx, my = (p_ini[0] + p_fim[0]) / 2.0, (p_ini[1] + p_fim[1]) / 2.0
                        if ln >= args.frente_minima_m:
                            _fnx, _fny = uy_c, -ux_c
                            if _fnx * (mx - cen.x) + _fny * (my - cen.y) < 0:
                                _fnx, _fny = -_fnx, -_fny
                            # fallback nunca olha para fora da zona urbana
                            # (borda sem rua externa: frente so para dentro)
                            if urban_poly.covers(Point(mx + _fnx, my + _fny)):
                                _mid = Point(mx, my)
                                _d_rua = min([r.distance(_mid) for r in ruas_todas],
                                             default=float("inf"))
                                _vi = int(np.atleast_1d(via_tree.nearest(_mid))[0])
                                _d_rua = min(_d_rua, max(0.0, _mid.distance(via_lines[_vi]) - via_half[_vi]))
                                if (_d_rua < fallback_dist - 1e-9
                                        or (abs(_d_rua - fallback_dist) < 1e-9 and ln < fallback_ln)):
                                    fallback_dist = _d_rua
                                    fallback_ln = ln
                                    fallback_e = (mx, my, ux_c, uy_c)
                        if ln < args.frente_minima_m:
                            continue
                        nx, ny = uy_c, -ux_c
                        if nx * (mx - cen.x) + ny * (my - cen.y) < 0:
                            nx, ny = -nx, -ny
                        amostra = Point(mx + nx * 1.0, my + ny * 1.0)
                        seg = LineString([p_ini, p_fim])
                        dentro_lote = any(candidatos_pocket[int(i)][0].covers(amostra)
                                          for i in tree_pocket.query(amostra, predicate="intersects"))
                        if dentro_lote:
                            continue
                        eh_rua = (any(r.covers(amostra) for r in ruas_todas)
                                  or len(via_piece_tree.query(amostra, predicate="intersects")) > 0)
                        if not eh_rua:
                            continue
                        # prioridade 1: alinhamento com a direcao da fileira;
                        # prioridade 2: MENOR testada voltada para rua
                        score = nx * dir_front[0] + ny * dir_front[1] if dir_front is not None else 0.0
                        if (best_e is None or score > best_score + 1e-9
                                or (abs(score - best_score) < 1e-9 and ln < best_ln)):
                            best_score = score
                            best_ln = ln
                            best_e = (mx, my, ux_c, uy_c)
                    sem_rua = best_e is None
                    if sem_rua:
                        best_e = fallback_e
                        best_ln = fallback_ln
                        rstats["frentes_sem_rua"] = rstats.get("frentes_sem_rua", 0) + 1
                    pocket_results.append({
                        "poly": lot, "front": best_e, "best_ln": best_ln,
                        "schema": nome_schema, "cen": cen, "sem_rua": sem_rua,
                        "toca_borda": lot.intersection(borda_urbana).length > 0.5})
                # Lote de borda da zona urbana SEM rua interna nao fica:
                # sem rua externa para olhar, ele e absorvido pelo vizinho
                # do mesmo bolso (maior divisa comum); isolado, e descartado.
                vivos = list(pocket_results)
                mudou = True
                while mudou:
                    mudou = False
                    for res in list(vivos):
                        if not (res["toca_borda"] and res["sem_rua"]):
                            continue
                        viz, maior = None, 1.0
                        for outro in vivos:
                            if outro is res:
                                continue
                            comp = res["poly"].boundary.intersection(
                                outro["poly"].boundary).length
                            if comp > maior:
                                viz, maior = outro, comp
                        vivos.remove(res)
                        mudou = True
                        if viz is None:
                            rstats["borda_sem_rua_descartados"] = \
                                rstats.get("borda_sem_rua_descartados", 0) + 1
                            continue
                        _u = unary_union([viz["poly"], res["poly"]])
                        if isinstance(_u, MultiPolygon):
                            _u = largest_piece(_u) or _u
                        viz["poly"] = orient(_u, sign=1.0)
                        rstats["borda_sem_rua_absorvidos"] = \
                            rstats.get("borda_sem_rua_absorvidos", 0) + 1
                        if not viz["sem_rua"] and viz["front"] is not None:
                            _mx, _my, _ux, _uy = viz["front"]
                            _ln = viz["best_ln"]
                            _seg = LineString([
                                (_mx - _ux * _ln / 2.0, _my - _uy * _ln / 2.0),
                                (_mx + _ux * _ln / 2.0, _my + _uy * _ln / 2.0)])
                            _nx, _ny = _uy, -_ux
                            _cen2 = viz["poly"].centroid
                            if _nx * (_mx - _cen2.x) + _ny * (_my - _cen2.y) < 0:
                                _nx, _ny = -_nx, -_ny
                            if (_seg.distance(viz["poly"].boundary) > 1.0
                                    or viz["poly"].covers(Point(_mx + _nx, _my + _ny))):
                                viz["sem_rua"] = True
                        viz["toca_borda"] = \
                            viz["poly"].intersection(borda_urbana).length > 0.5
                for res in vivos:
                    sobreviventes.append({
                        "poly": res["poly"], "front": res["front"],
                        "potencial": res["poly"].area,
                        "forma": "retangulo" if res["best_ln"] > 0 else "quadrado",
                        "escala_sorteio": None, "schema": res["schema"],
                        "semente": (res["cen"].x, res["cen"].y), "travado": 0,
                        "bloqueado": True, "filho": False, "frentes_redefinidas": 0,
                        "congeladas": set(), "bloqueio_final": 0.0})
                    rstats["lotes_por_schema"][res["schema"]] = \
                        rstats["lotes_por_schema"].get(res["schema"], 0) + 1
        stats["recorte"] = rstats
        log(f"recorte fim: quarteiroes={rstats['quarteiroes']} lotes={len(sobreviventes)} "
            f"desc_declive={rstats['descartados_declive']} desc_peq={rstats['descartados_pequenos']}")
        return sobreviventes

    gardener_surv = []
    if args.modo_lichen == "recorte":
        gardener_surv = run_recorte()
    elif args.modo_lichen in ("jardineiro", "ambos"):
        gardener_surv = run_gardener()

    # --- semeadura inicial LINEAR (estilo horta) ---
    # Por POI Especial: a fileira corre ao longo da via mais proxima (segmento
    # mais perto), com as frentes encostadas na borda do corredor. O Especial
    # so demarca a zona propicia (disco de zona_especial_raio_m): dentro dela,
    # slots equidistantes de semeadura_passo_m a partir da entrada da corda;
    # slot proibido e pulado (a proxima semente sai a 2xpasso da anterior e a
    # fileira volta ao passo padrao a partir dela).
    def nearest_subsegment(point):
        vi = int(np.atleast_1d(via_tree.nearest(Point(point)))[0])
        coords = list(via_lines[vi].coords)
        best = None
        for a, b in zip(coords[:-1], coords[1:]):
            seg = LineString([a, b])
            _, proj = nearest_points(Point(point), seg)
            d = Point(point).distance(seg)
            if best is None or d < best[0]:
                ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
                best = (d, ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln), (proj.x, proj.y), via_half[vi])
        return best

    index = SeedIndex()
    for _l in gardener_surv:
        index.add(_l["poly"])
    seeds = []
    stats["slots_rejeitados"] = 0
    for poi in (pois if args.modo_lichen not in ("jardineiro", "recorte") else []):
        px, py = [float(v) for v in poi["coordenada"]]
        sub = nearest_subsegment((px, py))
        if sub is None:
            continue
        _, (dx, dy), (projx, projy), half = sub
        cross = dx * (py - projy) - dy * (px - projx)
        nx, ny = -dy, dx  # normal esquerda
        if cross < 0:
            nx, ny = -nx, -ny
        f0x = projx + nx * (half + args.semeadura_recuo_via_m)
        f0y = projy + ny * (half + args.semeadura_recuo_via_m)
        tc = (px - f0x) * dx + (py - f0y) * dy
        perp = math.hypot((px - f0x) - dx * tc, (py - f0y) - dy * tc)
        if perp > args.zona_especial_raio_m:
            continue
        half_chord = math.sqrt(args.zona_especial_raio_m ** 2 - perp ** 2)
        t = tc - half_chord
        while t <= tc + half_chord + 1e-6:
            fmx, fmy = f0x + dx * t, f0y + dy * t
            if not urban_at(fmx, fmy):
                stats["slots_rejeitados"] += 1
                stats["rejeitadas_zona_urbana"] += 1
                t += args.semeadura_passo_m
                continue
            lic = try_seed((fmx + nx * 15.0, fmy + ny * 15.0), index,
                           anchor_target=(fmx, fmy))
            if lic:
                seeds.append(lic)
            else:
                stats["slots_rejeitados"] += 1
            t += args.semeadura_passo_m
    log(f"semeadura linear: {len(seeds)} sementes de {len(pois)} POIs Especiais "
        f"({stats['slots_rejeitados']} slots pulados)")

    # --- geracoes de crescimento + reproducao ---
    sobreviventes_all = list(gardener_surv)
    stats["por_geracao"] = []
    current = seeds
    for gen in range(args.max_geracoes):
        if not current:
            break
        t_gen = time.time()
        surv = grow_generation(current, sobreviventes_all, args, slope, static_tree,
                               static_pieces, via_tree, via_lines, stats, urban_poly=urban_poly)
        sobreviventes_all.extend(surv)
        log(f"geracao {gen}: {len(current)} sementes -> {len(surv)} lotes "
            f"({time.time() - t_gen:.0f}s, total {len(sobreviventes_all)})")
        stats["por_geracao"].append({"geracao": gen, "sementes": len(current), "lotes": len(surv)})
        if gen == args.max_geracoes - 1:
            break
        # reproducao: a cada geracao, todo sobrevivente tenta 1 filho em ponto
        # sorteado ate raio_reproducao do seu centroide; o ponto so vale se for
        # vazio pelas regras de semente (entorno livre p/ nascer o filho).
        children_index = SeedIndex()
        for l in sobreviventes_all:
            children_index.add(l["poly"])
        children = []
        for l in sobreviventes_all:
            cx, cy = l["poly"].centroid.x, l["poly"].centroid.y
            for _ in range(args.tentativas_reproducao):
                ang = rng.uniform(0, 2 * math.pi)
                r = 20 + (args.raio_reproducao_m - 20) * math.sqrt(rng.random())
                # filho nao ancorado: nasce no interior do bolso, de frente para
                # a via mais proxima; o afastamento frente x fundo do lote da
                # fileira anterior desenha a rua emergente entre as fileiras.
                lic = try_seed((cx + r * math.cos(ang), cy + r * math.sin(ang)),
                               children_index, anchor=False,
                               via_max=args.reproducao_dist_via_max_m)
                if lic:
                    lic["filho"] = True
                    children.append(lic)
                    break
        log(f"  reproducao: {len(children)} novas sementes")
        stats["por_geracao"][-1]["filhos"] = len(children)
        current = children

    # --- saidas: lotes, enderecos potenciais, validacao ---
    lots = []
    for i, l in enumerate(sobreviventes_all, 1):
        poly = l["poly"]
        if not poly.is_valid:
            poly = largest_piece(poly.buffer(0)) or poly
            l["poly"] = poly
        front, flen = find_front(poly, l["front"])
        frentes_via = 0
        for a, b in edges_of(poly_vertices(poly)):
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if ln < args.frente_minima_m:
                continue
            mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
            if slope_at(dist_via_axis, mx, my) <= (
                    args.largura_via_formiga_comum_m / 2.0 + args.recuo_frente_via_m + 2.0):
                frentes_via += 1
        elegiveis = max(1, frentes_via)
        if poly.area >= args.lote_padrao_m2:
            enderecos = max(1, min(elegiveis, int(poly.area // args.lote_padrao_m2)))
        else:
            enderecos = 1
        fpts = None
        if front is not None:
            px, py, ux, uy = front
            fpts = [[px - ux * flen / 2.0, py - uy * flen / 2.0],
                    [px + ux * flen / 2.0, py + uy * flen / 2.0]]
        out_pts = [[round(x, 2), round(y, 2)] for x, y in poly_vertices(poly)]
        geom_out = Polygon(out_pts)
        for _ in range(3):
            if geom_out.is_valid:
                break
            geom_out = largest_piece(geom_out.buffer(0)) or geom_out
            out_pts = [[round(float(x), 2), round(float(y), 2)] for x, y in geom_out.exterior.coords[:-1]]
            geom_out = Polygon(out_pts)
        # metricas de forma/alinhamento (Rodada A)
        try:
            retang = poly.area / poly.minimum_rotated_rectangle.area
        except Exception:
            retang = 0.0
        try:
            convex = poly.area / poly.convex_hull.area
        except Exception:
            convex = 0.0
        alinh_deg = None
        if front is not None:
            px, py, ux, uy = front
            cen = poly.centroid
            cand_normals = [(-uy, ux), (uy, -ux)]
            onx, ony = max(cand_normals, key=lambda v: v[0] * (px - cen.x) + v[1] * (py - cen.y))
            via_i = int(np.atleast_1d(via_tree.nearest(Point(px, py)))[0])
            _, alvo_via = nearest_points(Point(px, py), via_lines[via_i])
            vx, vy = alvo_via.x - px, alvo_via.y - py
            if math.hypot(vx, vy) > 1e-6:
                vn = math.hypot(vx, vy)
                cosang = max(-1.0, min(1.0, (onx * vx + ony * vy) / vn))
                alinh_deg = round(math.degrees(math.acos(cosang)), 1)
        lots.append({
            "id": f"LIQ{i:05d}", "forma": l["forma"], "pts": out_pts,
            "area_m2": round(poly.area, 1), "potencial_m2": round(l["potencial"], 1),
            "escala_sorteio": l.get("escala_sorteio"), "schema": l.get("schema", "individual"),
            "retangularidade": round(retang, 3), "convexidade": round(convex, 3),
            "vertices": len(poly_vertices(poly)),
            "alinhamento_graus": alinh_deg,
            "bloqueio_final": round(l.get("bloqueio_final", 0.0), 3),
            "arestas_congeladas": len(l.get("congeladas", set())),
            "frente_pts": [[round(v, 1) for v in p] for p in fpts] if fpts else None,
            "frente_comprimento_m": round(flen, 1), "frentes_via": frentes_via,
            "enderecos_potenciais": enderecos,
            "semente": [round(l["semente"][0], 1), round(l["semente"][1], 1)],
        })

    polys = [l["poly"] for l in sobreviventes_all]
    tree = STRtree(polys)
    overlaps = 0
    overlap_area = 0.0
    min_dist = float("inf")
    for i, p in enumerate(polys):
        for j in tree.query(p.buffer(args.dist_frente_m), predicate="intersects"):
            j = int(j)
            if j <= i:
                continue
            inter = p.intersection(polys[j]).area
            if inter > 0.05:
                overlaps += 1
                overlap_area += inter
            d = p.distance(polys[j])
            if d < min_dist:
                min_dist = d
    forbidden_area = 0.0
    lots_bad_static = 0
    lots_fora_urbano = 0
    for p in polys:
        bad = 0.0
        for i in static_tree.query(p, predicate="intersects"):
            bad += p.intersection(static_pieces[int(i)]).area
        forbidden_area += bad
        if bad > 0.05:
            lots_bad_static += 1
        if p.difference(urban_poly).area > 0.05 or not urban_at(p.centroid.x, p.centroid.y):
            lots_fora_urbano += 1
    hist = {"<125": 0, "125-250": 0, "250-500": 0, "500-1000": 0, "1000-2500": 0, ">=2500": 0}
    for lt in lots:
        a = lt["area_m2"]
        if a < 125: hist["<125"] += 1
        elif a < 250: hist["125-250"] += 1
        elif a < 500: hist["250-500"] += 1
        elif a < 1000: hist["500-1000"] += 1
        elif a < 2500: hist["1000-2500"] += 1
        else: hist[">=2500"] += 1
    total_area = sum(lt["area_m2"] for lt in lots)
    try:
        from shapely.ops import unary_union
        via_union_area = unary_union(via_pieces).area
    except Exception:
        via_union_area = 0.0
    stats_out = {
        "etapa": "lotes-liquen (CityGenMapPlan etapa 8)",
        "seed": args.seed,
        "parametros": {k: getattr(args, k) for k in [
            "largura_via_formiga_comum_m", "largura_via_formiga_especial_m", "recuo_frente_via_m",
            "agua_dist_m", "lago_dist_m", "potencial_piso_mult", "potencial_max_m2", "escala_tier1_mult", "escala_tier2_mult", "escala_tier2_mult_alt", "lote_min_m2",
            "lote_padrao_m2", "frente_minima_m", "dist_frente_m", "dist_lateral_m",
            "semeadura_passo_m", "zona_especial_raio_m", "semeadura_recuo_via_m", "semeadura_dist_via_max_m", "semente_dist_min_m",
            "passo_crescimento_m", "ciclos_por_geracao", "max_geracoes", "raio_reproducao_m", "reproducao_dist_via_max_m",
            "declive_livre", "k_declive", "k_semeadura", "formas", "prob_retangulo", "bloqueio_limiar_congela", "tentativas_reproducao",
            "modo_lichen", "ciclos_validacao_min", "ciclos_validacao_max", "ciclos_mutacao", "tentativas_schema_max",
            "profundidade_quarteirao_m", "comprimento_quarteirao_m", "largura_rua_interna_m", "lote_profundidade_frente_ratio", "declive_max_lote",
            "equipamento_chance", "equipamento_min_m2", "equipamento_max_m2",
            "miter_limite", "miter_angulo_min_graus"]},
        "sementes_iniciais": len(seeds) if seeds else stats.get("jardineiro", {}).get("sementes_iniciais", 0),
        "jardineiro": stats.get("jardineiro"),
        "recorte": stats.get("recorte"),
        "miter_patches": len(miter_patches),
        "slots_rejeitados": stats.get("slots_rejeitados", 0),
        "rejeitadas_declive": stats["rejeitadas_declive"],
        "rejeitadas_via": stats.get("rejeitadas_via", 0),
        "rejeitadas_zona_urbana": stats.get("rejeitadas_zona_urbana", 0),
        "mortos": stats["mortos"],
        "por_geracao": stats["por_geracao"],
        "lotes": len(lots),
        "area_total_m2": round(total_area, 1),
        "histograma_areas": hist,
        "metricas_forma": {
            "retangularidade_mediana": round(float(np.median([lt["retangularidade"] for lt in lots])), 3) if lots else None,
            "convexidade_mediana": round(float(np.median([lt["convexidade"] for lt in lots])), 3) if lots else None,
            "vertices_mediano": float(np.median([lt["vertices"] for lt in lots])) if lots else None,
            "pct_alinhado_ate_15graus": round(100.0 * sum(1 for lt in lots if lt["alinhamento_graus"] is not None and lt["alinhamento_graus"] <= 15) / max(1, sum(1 for lt in lots if lt["alinhamento_graus"] is not None)), 1),
            "alinhamento_mediano_graus": round(float(np.median([lt["alinhamento_graus"] for lt in lots if lt["alinhamento_graus"] is not None])), 1) if any(lt["alinhamento_graus"] is not None for lt in lots) else None,
            "arestas_congeladas_total_eventos": stats.get("arestas_congeladas", 0),
            "lotes_com_aresta_congelada": sum(1 for lt in lots if lt["arestas_congeladas"] > 0),
        },
        "validacao": {
            "sobreposicoes": overlaps, "area_sobreposicao_m2": round(overlap_area, 1),
            "distancia_minima_entre_lotes_m": round(min_dist, 2) if min_dist != float("inf") else None,
            "lotes_com_intrusao_em_corredor_ou_buffer": lots_bad_static,
            "area_em_corredor_ou_buffer_m2": round(forbidden_area, 1),
            "lotes_fora_zona_urbana": lots_fora_urbano,
            "lotes_sem_frente": sum(1 for lt in lots if not lt["frente_pts"]),
            "area_corredores_via_aprox_m2": round(via_union_area, 0),
        },
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "lots.json"), "w", encoding="utf-8") as f:
        json.dump(lots, f, ensure_ascii=False)
    # Fontes de ruas p/ a etapa 9 (Ruas Emergentes): unioes por classe,
    # ja com miter. Arquivo auxiliar — nao altera a geometria dos lotes.
    try:
        from shapely.ops import unary_union as _uu_fontes
        def _rings_fontes(g):
            # UPD-399: so componentes poligonais viram aneis (uniao pode
            # trazer componente linear degenerado, ex. sem avenidas
            # especiais a fonte especial = so patches miter)
            out = []
            geoms = []
            _pilha = [g]
            while _pilha:
                _g = _pilha.pop()
                if isinstance(_g, Polygon):
                    geoms.append(_g)
                elif hasattr(_g, "geoms"):
                    _pilha.extend(_g.geoms)
            def _so_polys(_g):
                if isinstance(_g, Polygon):
                    return [_g] if not _g.is_empty else []
                return [q for q in getattr(_g, "geoms", [])
                        if isinstance(q, Polygon) and not q.is_empty]
            def _aneis_round(_p):
                return [[[round(float(x), 2), round(float(y), 2)]
                         for x, y in _r.coords]
                        for _r in [_p.exterior] + list(_p.interiors)]
            for pg in geoms:
                if pg.is_empty:
                    continue
                # UPD-403: valida DEPOIS do arredondamento a 2 casas — o
                # round pode fechar uma lasca sub-centimetrica sobre si
                # mesma (anel auto-tocado, invalido p/ GEOS na etapa 9).
                # Se o anel arredondado for invalido, saneia com buffer(0)
                # sobre o ARREDONDADO e re-exporta; persistindo, descarta.
                _cands = _so_polys(pg) if pg.is_valid else _so_polys(pg.buffer(0))
                for _pf in _cands:
                    _rings = _aneis_round(_pf)
                    _chk = Polygon(_rings[0],
                                   [r for r in _rings[1:] if len(r) >= 4])
                    if _chk.is_valid:
                        out.append(_rings)
                        continue
                    for _qf in _so_polys(_chk.buffer(0)):
                        _rings2 = _aneis_round(_qf)
                        _chk2 = Polygon(_rings2[0],
                                        [r for r in _rings2[1:] if len(r) >= 4])
                        if _chk2.is_valid:
                            out.append(_rings2)
            return out
        _n_esp_fontes = len(via_pieces) - len(miter_patches) - n_comum_pieces
        fontes_ruas = {
            "avenidas_comuns": _rings_fontes(
                _uu_fontes(via_pieces[:n_comum_pieces] + miter_patches)),
            # UPD-399: sem corredores especiais a fonte especial e vazia
            # (os patches miter sao das avenidas comuns; inclui-los aqui
            # recriaria corredores especiais fantasmas na etapa 9)
            "avenidas_especiais": _rings_fontes(_uu_fontes(
                via_pieces[n_comum_pieces:n_comum_pieces + _n_esp_fontes]
                + miter_patches)) if _n_esp_fontes > 0 else [],
            "miter": _rings_fontes(_uu_fontes(miter_patches)) if miter_patches else [],
            "ruas_internas": _rings_fontes(_uu_fontes(
                stats.get("fontes_ruas_internas", [])))
            if stats.get("fontes_ruas_internas") else [],
            "faixas_fileira": _rings_fontes(_uu_fontes(
                stats.get("fontes_faixas", [])))
            if stats.get("fontes_faixas") else [],
        }
        with open(os.path.join(args.out, "fontes_ruas.json"), "w",
                  encoding="utf-8") as f:
            json.dump(fontes_ruas, f, ensure_ascii=False)
        log(f"fontes_ruas: avenidas_comuns={len(fontes_ruas['avenidas_comuns'])} "
            f"especiais={len(fontes_ruas['avenidas_especiais'])} "
            f"internas={len(fontes_ruas['ruas_internas'])} "
            f"faixas={len(fontes_ruas['faixas_fileira'])}")
    except Exception as e:
        log(f"fontes_ruas FALHOU: {e}")
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats_out, f, ensure_ascii=False, indent=1)
    log(f"lotes={len(lots)} area_total={total_area:.0f} m2 hist={hist}")
    log(f"validacao: sobrepos={overlaps} intrusao_corredor={lots_bad_static} "
        f"sem_frente={stats_out['validacao']['lotes_sem_frente']}")

    # --- preview geral + recorte ---
    from PIL import Image, ImageDraw
    hmin, hmax = np.percentile(H, [1, 99])
    base = np.clip((H - hmin) / (hmax - hmin), 0, 1)
    base_img = Image.fromarray((base * 255).astype(np.uint8)).resize((1500, 1500))
    base_img = base_img.convert("RGB")
    # tinge de verde-acinzentado escuro
    arr = np.asarray(base_img).astype(np.float32)
    arr = arr * np.array([0.35, 0.5, 0.38], dtype=np.float32) + np.array([12, 22, 14], dtype=np.float32)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    def to_img(x, y, scale=0.3, ox=0.0, oy=0.0):
        return ((x - ox) * scale, (5000.0 - y - oy) * scale)
    _rows = np.where(urban.any(axis=1))[0]
    _cols = np.where(urban.any(axis=0))[0]
    _ux0, _ux1 = _cols.min() * CELL, (_cols.max() + 1) * CELL
    _uy1, _uy0 = MAP_M - _rows.min() * CELL, MAP_M - (_rows.max() + 1) * CELL
    d.rectangle([to_img(_ux0, _uy1), to_img(_ux1, _uy0)], outline=(255, 230, 0), width=3)
    for p in mask_to_polys(water, simplify=4.0):
        d.polygon([to_img(x, y) for x, y in p.exterior.coords], fill=(70, 130, 200))
    for ls in via_lines:
        pts = [to_img(x, y) for x, y in ls.coords]
        d.line(pts, fill=(170, 170, 170), width=6, joint="curve")
    cores = [(240, 220, 150), (240, 180, 90), (230, 130, 70), (210, 90, 60), (190, 60, 120)]
    def cor_area(a):
        return cores[0] if a < 250 else cores[1] if a < 500 else cores[2] if a < 1000 else cores[3] if a < 2500 else cores[4]
    for lt in lots:
        d.polygon([to_img(x, y) for x, y in lt["pts"]], fill=cor_area(lt["area_m2"]), outline=(30, 30, 30))
    for lt in lots:
        if lt["frente_pts"]:
            d.line([to_img(x, y) for x, y in lt["frente_pts"]], fill=(255, 255, 0), width=2)
    for poi in pois:
        x, y = poi["coordenada"]
        ix, iy = to_img(float(x), float(y))
        d.ellipse([ix - 3, iy - 3, ix + 3, iy + 3], fill=(255, 0, 255))
    img.save(os.path.join(args.preview_dir, "preview_lichen.png"))
    # recorte: especial com mais vizinhos em 400 m
    best, best_n = None, -1
    for poi in pois:
        px, py = [float(v) for v in poi["coordenada"]]
        n = sum(1 for q in pois if math.hypot(px - q["coordenada"][0], py - q["coordenada"][1]) < 400)
        if n > best_n:
            best_n, best = n, (px, py)
    if best and lots:
        ox = min(max(best[0] - 450, 0.0), 4100.0)
        oy = min(max(best[1] - 450, 0.0), 4100.0)
        crop = Image.new("RGB", (1080, 1080), (18, 28, 20))
        dc = ImageDraw.Draw(crop)
        sc = 1.2
        def to_crop(x, y):
            return ((x - ox) * sc, (900 - (y - oy)) * sc)
        for p in mask_to_polys(water, simplify=2.0):
            if p.intersects(Point(ox + 450, oy + 450).buffer(700)):
                dc.polygon([to_crop(x, y) for x, y in p.exterior.coords], fill=(70, 130, 200))
        for ls in via_lines:
            dc.line([to_crop(x, y) for x, y in ls.coords], fill=(170, 170, 170), width=max(2, int(20 * sc)), joint="curve")
        for lt in lots:
            pts = [to_crop(x, y) for x, y in lt["pts"]]
            dc.polygon(pts, fill=cor_area(lt["area_m2"]), outline=(30, 30, 30))
        for lt in lots:
            if lt["frente_pts"]:
                dc.line([to_crop(x, y) for x, y in lt["frente_pts"]], fill=(255, 255, 0), width=3)
        for poi in pois:
            ix, iy = to_crop(float(poi["coordenada"][0]), float(poi["coordenada"][1]))
            dc.ellipse([ix - 4, iy - 4, ix + 4, iy + 4], fill=(255, 0, 255))
        crop.save(os.path.join(args.preview_dir, "preview_lichen_crop.png"))
        log(f"recorte em torno de especial denso ({best[0]:.0f},{best[1]:.0f})")
    log(f"fim tempo={time.time() - t0:.0f}s preview={args.preview_dir}")


if __name__ == "__main__":
    main()

