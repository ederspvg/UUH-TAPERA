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
    Piso = lote_padrao * potencial_piso_mult (rodada atual: 3x = 375 m2);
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


def make_seed(point, rng, args, via_tree, via_lines):
    forma = rng.choice(args.formas)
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
    # orienta a frente para a via mais proxima
    ang = 0.0
    if via_lines:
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
            "filho": False, "frentes_redefinidas": 0}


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


def closest_req(cand, neigh, front_cand, front_neigh, args):
    pc, pn = nearest_points(cand, neigh)
    def edge_at(poly, pt, front):
        for a, b in edges_of(poly_vertices(poly)):
            if LineString([a, b]).distance(pt) < 1e-6:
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
        pending = {}
        for si, l in enumerate(seeds):
            if l["bloqueado"] or l["poly"].area >= l["potencial"] * 0.999:
                continue
            pts = poly_vertices(l["poly"])
            deltas = []
            for a, b in edges_of(pts):
                mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
                ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
                nx, ny = (b[1] - a[1]) / ln, -(b[0] - a[0]) / ln
                s = slope_at(slope, mx + nx * (args.passo_crescimento_m / 2 + 1),
                             my + ny * (args.passo_crescimento_m / 2 + 1))
                fator = math.exp(-args.k_declive * max(0.0, s - args.declive_livre))
                deltas.append(args.passo_crescimento_m * fator)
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
                prox = tree.query(cand.buffer(args.dist_frente_m + args.passo_crescimento_m + 2),
                                  predicate="intersects")
                for ni in prox:
                    ni = int(ni)
                    if ni == si:
                        continue
                    neigh = all_start[ni]
                    req = closest_req(cand, neigh, l["front"], all_fronts[ni], args)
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
                req = closest_req(cand, apoly, seeds[si]["front"], seeds[asi]["front"], args)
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
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "rerun2", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "rerun2", "terrain_tapera_agua.npy"))
    ap.add_argument("--avenues-comuns", default=os.path.join(ROOT, "data", "rerun2", "swarm_comum", "avenues.json"))
    ap.add_argument("--special-avenues", default=os.path.join(ROOT, "data", "rerun2", "swarm_especial", "special_avenues.json"))
    ap.add_argument("--pois-especiais", default=os.path.join(ROOT, "data", "rerun2", "poi_network", "pois_especiais.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(ROOT, "data", "rerun2", "mapa_urbano", "mapa_urbano.npy"),
                    help="matriz da zona urbana (etapa 2): liquenes so semeiam/crescem dentro dela")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "rerun2", "lichen_lots"))
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "rerun2", "lichen_lots"))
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
    ap.add_argument("--potencial-piso-mult", type=float, default=3.0,
                    help="piso do potencial = lote_padrao * mult (rodada atual: 3x = 375 m2)")
    ap.add_argument("--lote-min-m2", type=float, default=375.0,
                    help="morte abaixo disto; rodada atual: 375 m2 = 3 lotes padrao")
    ap.add_argument("--lote-padrao-m2", type=float, default=125.0)
    ap.add_argument("--frente-minima-m", type=float, default=5.0)
    ap.add_argument("--dist-frente-m", type=float, default=12.0)
    ap.add_argument("--dist-lateral-m", type=float, default=1.0)
    ap.add_argument("--semeadura-passo-m", type=float, default=15.0,
                    help="estilo horta: distancia constante entre sementes da mesma fileira linear")
    ap.add_argument("--zona-especial-raio-m", type=float, default=250.0,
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
    ap.add_argument("--formas", nargs="+", default=["quadrado"],
                    help="rodada atual: so quadradas (ordem do Mestre); demais formas seguem no codigo p/ religar por parametro")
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
    via_tree = STRtree(via_lines)
    static_pieces = list(via_pieces)
    static_pieces += mask_to_polys(dist_water <= args.agua_dist_m)
    static_pieces += mask_to_polys((dist_lake <= args.lago_dist_m) & (~water) | lake_core)
    static_tree = STRtree(static_pieces)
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
    log(f"corredores: comuns={n_comum_pieces} especiais={len(via_pieces) - n_comum_pieces} "
        f"pecas_estaticas={len(static_pieces)} zona_urbana={int(urban.sum()) * 100} m2")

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
    seeds = []
    stats["slots_rejeitados"] = 0
    for poi in pois:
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
    sobreviventes_all = []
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
        lots.append({
            "id": f"LIQ{i:05d}", "forma": l["forma"], "pts": out_pts,
            "area_m2": round(poly.area, 1), "potencial_m2": round(l["potencial"], 1),
            "escala_sorteio": l.get("escala_sorteio"),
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
            "declive_livre", "k_declive", "k_semeadura", "formas"]},
        "sementes_iniciais": len(seeds),
        "slots_rejeitados": stats.get("slots_rejeitados", 0),
        "rejeitadas_declive": stats["rejeitadas_declive"],
        "rejeitadas_via": stats.get("rejeitadas_via", 0),
        "rejeitadas_zona_urbana": stats.get("rejeitadas_zona_urbana", 0),
        "mortos": stats["mortos"],
        "por_geracao": stats["por_geracao"],
        "lotes": len(lots),
        "area_total_m2": round(total_area, 1),
        "histograma_areas": hist,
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
        d.line(pts, fill=(170, 170, 170), width=6)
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
            dc.line([to_crop(x, y) for x, y in ls.coords], fill=(170, 170, 170), width=max(2, int(20 * sc)))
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
