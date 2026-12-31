#!/usr/bin/env python3
"""Etapa 9 do CityGenMapPlan — Ruas Emergentes.

Le a planta congelada da etapa 8 (lotes + fontes_ruas) e DERIVA as ruas:
classifica a frente de cada lote pela fonte do outro lado (avenida
comum/especial, rua interna, faixa entre fileiras, perimetro urbano),
agrupa em ruas/grafo (nos + arestas) e da disposicao a todo lote sem
testada: sorteio com seed entre virar abandonado (porte pelo tamanho)
e ser absorvido pelo menor vizinho com testada. Emergente estrito:
nada de conectar ruas entre bolsos nem inventar rua — o que nao emergiu
dos lotes aparece como residual medido, nunca como rua desenhada.
Saidas: streets.json (ruas + grafo + disposicao por lote),
lotes_pos_ruas.json (geometria pos-tratamentos), stats.json, previews
completo + zoom (lotes visiveis, ruas por cima por classe).
"""
import argparse
import json
import math
import os
import random
import time

import numpy as np
from shapely.geometry import LineString, MultiPolygon, Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0
CELL = 10.0


def log(msg):
    print(f"[RUAS] {msg}", flush=True)


def poly_vertices(poly):
    if isinstance(poly, MultiPolygon):
        poly = max(poly.geoms, key=lambda g: g.area)
    return [tuple(c) for c in poly.exterior.coords[:-1]]


def edges_of(vls):
    return [(vls[i], vls[(i + 1) % len(vls)]) for i in range(len(vls))]


def rings_of(geom):
    out = []
    geoms = [geom] if isinstance(geom, Polygon) else (
        list(geom.geoms) if hasattr(geom, "geoms") else [])
    for pg in geoms:
        if pg.is_empty:
            continue
        out.append([[[round(float(x), 2), round(float(y), 2)]
                     for x, y in ring.coords]
                    for ring in [pg.exterior] + list(pg.interiors)])
    return out


def polys_from_fontes(lst):
    polys = []
    for rings in lst:
        if not rings:
            continue
        polys.append(Polygon(rings[0], rings[1:]))
    return polys


def components(polys):
    """Componentes conexos (tocam ou se sobrepoem) por uniao-local."""
    n = len(polys)
    pai = list(range(n))

    def find(a):
        while pai[a] != a:
            pai[a] = pai[pai[a]]
            a = pai[a]
        return a

    if n:
        tree = STRtree(polys)
        for i, p in enumerate(polys):
            for j in tree.query(p, predicate="intersects"):
                j = int(j)
                if j > i and p.intersects(polys[j]):
                    pai[find(j)] = find(i)
    grupos = {}
    for i in range(n):
        grupos.setdefault(find(i), []).append(i)
    return list(grupos.values())


def nodes_cluster(pontos):
    """Agrupa pontos a <=2 m (grade 2 m); devolve (centros, ids por ponto)."""
    grade, nos, ids = {}, [], []
    for (x, y) in pontos:
        gx, gy = int(x // 2.0), int(y // 2.0)
        achou = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for kk in grade.get((gx + dx, gy + dy), ()):
                    if math.hypot(x - nos[kk][0], y - nos[kk][1]) <= 2.0:
                        achou = kk
                        break
                if achou is not None:
                    break
            if achou is not None:
                break
        if achou is None:
            achou = len(nos)
            nos.append([x, y])
            grade.setdefault((gx, gy), []).append(achou)
        ids.append(achou)
    return nos, ids


def _thinning(mask):
    """Zhang-Suen vetorizado (numpy): esqueleto 1px dentro da mascara."""
    img = (mask > 0).astype(np.uint8)

    def viz(im):
        p = np.pad(im, 1)
        return (p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:],
                p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2])

    changed = True
    while changed:
        changed = False
        for passo in (0, 1):
            p2, p3, p4, p5, p6, p7, p8, p9 = viz(img)
            b = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            a = np.zeros_like(b)
            for i in range(8):
                a = a + ((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8)
            if passo == 0:
                c1 = (p2 * p4 * p6 == 0)
                c2 = (p4 * p6 * p8 == 0)
            else:
                c1 = (p2 * p4 * p8 == 0)
                c2 = (p2 * p6 * p8 == 0)
            deleta = (img == 1) & (b >= 2) & (b <= 6) & (a == 1) & c1 & c2
            if deleta.any():
                img[deleta] = 0
                changed = True
    return img


def skeleton_branches(poly, res=1.0):
    """Ramos do esqueleto do poligono em metros (linhas dentro dele).

    Rasteriza a 1 m, afina (Zhang-Suen) e traca os ramos pixel-a-pixel
    entre pontas/juncoes; cada ramo vira polilinha simplificada (<=1 m).
    Polygon de grade vira varios ramos conectados, nunca uma reta so.
    """
    import cv2
    x0 = math.floor(poly.bounds[0] / res) * res - 2 * res
    y0 = math.floor(poly.bounds[1] / res) * res - 2 * res
    x1 = math.ceil(poly.bounds[2] / res) * res + 2 * res
    y1 = math.ceil(poly.bounds[3] / res) * res + 2 * res
    w = int(round((x1 - x0) / res)) + 1
    h = int(round((y1 - y0) / res)) + 1

    def to_px(pts):
        return np.array([[round((float(x) - x0) / res),
                          round((float(y) - y0) / res)] for x, y in pts],
                        dtype=np.int32)

    mask = np.zeros((h, w), np.uint8)
    ext = to_px([(float(x), float(y)) for x, y in poly.exterior.coords])
    if len(ext) >= 3:
        cv2.fillPoly(mask, [ext], 1)
    for ring in poly.interiors:
        hp = to_px([(float(x), float(y)) for x, y in ring.coords])
        if len(hp) >= 3:
            cv2.fillPoly(mask, [hp], 0)
    skel = _thinning(mask)
    pix = set(map(tuple, np.argwhere(skel > 0)))  # (r, c)
    if not pix:
        c = poly.centroid
        return [[(c.x, c.y), (c.x, c.y)]]
    viz8 = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)
            if (dr, dc) != (0, 0)]

    def vizinhos(p):
        # diagonal so conta sem pixel ortogonal intermediario: evita
        # grau falso em escada (pixel de quina tocando os dois vizinhos)
        out = []
        for dr, dc in viz8:
            q = (p[0] + dr, p[1] + dc)
            if q not in pix:
                continue
            if dr != 0 and dc != 0 and ((p[0] + dr, p[1]) in pix
                                       or (p[0], p[1] + dc) in pix):
                continue
            out.append(q)
        return out

    grau = {p: len(vizinhos(p)) for p in pix}
    especiais = {p for p in pix if grau[p] != 2}
    ramos = []
    vistos = set()

    def anda(inicio, proximo):
        caminho = [inicio, proximo]
        vistos.add(frozenset((inicio, proximo)))
        prev, cur = inicio, proximo
        while grau.get(cur, 0) == 2:
            nxt = [q for q in vizinhos(cur) if q != prev]
            if not nxt:
                break
            q = nxt[0]
            vistos.add(frozenset((cur, q)))
            caminho.append(q)
            prev, cur = cur, q
            if cur == caminho[0]:
                break
        return caminho

    for s in especiais:
        for nb in vizinhos(s):
            if frozenset((s, nb)) not in vistos:
                ramos.append(anda(s, nb))
    for p in list(pix):  # ciclos puros (anel sem ponta/juncao)
        for nb in vizinhos(p):
            if frozenset((p, nb)) not in vistos:
                ramos.append(anda(p, nb))
    out = []
    for caminho in ramos:
        pts_m = [(x0 + c * res, y0 + r * res) for r, c in caminho]
        candidatas = [pts_m]
        if len(pts_m) >= 3:
            simp = LineString(pts_m).simplify(1.0, preserve_topology=False)
            if not simp.is_empty and simp.length > 0:
                # recorta ao poligono: quina simplificada nunca sai da fonte
                inter = simp.intersection(poly)
                partes = []
                if type(inter).__name__ == "MultiLineString":
                    partes = [g for g in inter.geoms if g.length > 0]
                elif type(inter).__name__ == "LineString" and inter.length > 0:
                    partes = [inter]
                candidatas = [[(float(x), float(y)) for x, y in g.coords]
                              for g in partes] or [pts_m]
        for pts_c in candidatas:
            comp = sum(math.hypot(pts_c[i + 1][0] - pts_c[i][0],
                                   pts_c[i + 1][1] - pts_c[i][1])
                       for i in range(len(pts_c) - 1))
            if comp < 3.0 and len(ramos) > 1:
                continue  # esporao/blob de juncao: nos a <=2 m fundem no cluster
            out.append(pts_c)
    return out or [[(poly.centroid.x, poly.centroid.y)] * 2]


def porte_por_tamanho(area):
    if area >= 20000:
        return "equipamento"
    if area >= 2500:
        return "publico_grandes"
    if area >= 750:
        return "comercial"
    if area >= 250:
        return "residencial"
    return "residencial_denso"


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 9: ruas emergentes")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--lots", default=os.path.join(
        ROOT, "data", "rerun2", "lichen_lots", "lots.json"))
    ap.add_argument("--fontes", default=os.path.join(
        ROOT, "data", "rerun2", "lichen_lots", "fontes_ruas.json"))
    ap.add_argument("--stats-etapa8", default=os.path.join(
        ROOT, "data", "rerun2", "lichen_lots", "stats.json"))
    ap.add_argument("--avenues-comuns", default=os.path.join(
        ROOT, "data", "rerun2", "swarm_comum", "avenues.json"))
    ap.add_argument("--special-avenues", default=os.path.join(
        ROOT, "data", "rerun2", "swarm_especial", "special_avenues.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "rerun2", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "rerun2", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "rerun2", "ruas_emergentes"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "rerun2", "ruas_emergentes"))
    ap.add_argument("--frente-minima-m", type=float, default=5.0)
    ap.add_argument("--perimetro-largura-m", type=float, default=12.0)
    ap.add_argument("--perimetro", action=argparse.BooleanOptionalAction,
                    default=True,
                    help="experimento: rua de perimetro na borda urbana")
    ap.add_argument("--preview-largura-escala", type=float, default=0.5,
                    help="escala visual da largura das ruas no preview (so desenho)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    rng = random.Random(args.seed)

    lots_raw = json.load(open(args.lots, encoding="utf-8"))
    fontes = json.load(open(args.fontes, encoding="utf-8"))
    params8 = {}
    try:
        params8 = json.load(open(args.stats_etapa8, encoding="utf-8")).get(
            "parametros", {})
    except Exception:
        pass
    larg_avenida = float(params8.get("largura_via_formiga_comum_m", 20.0)
                         + 2.0 * params8.get("recuo_frente_via_m", 1.0))
    larg_rua_interna = float(params8.get("largura_rua_interna_m", 12.0))

    urban = np.load(args.mapa_urbano) > 0
    rows = np.where(urban.any(axis=1))[0]
    cols = np.where(urban.any(axis=0))[0]
    ux0, ux1 = float(cols.min() * CELL), float((cols.max() + 1) * CELL)
    uy1, uy0 = MAP_M - float(rows.min() * CELL), MAP_M - float((rows.max() + 1) * CELL)
    urban_poly = Polygon([(ux0, uy0), (ux1, uy0), (ux1, uy1), (ux0, uy1)])
    borda = urban_poly.boundary

    classes_fontes = [
        ("avenida_especial", polys_from_fontes(fontes.get("avenidas_especiais", []))),
        ("avenida_comum", polys_from_fontes(fontes.get("avenidas_comuns", []))),
        ("rua_interna", polys_from_fontes(fontes.get("ruas_internas", []))),
        ("faixa_fileira", polys_from_fontes(fontes.get("faixas_fileira", []))),
    ]
    # Ruas NUNCA cruzam lotes nem agua por construcao (UPD-397, ordem do
    # Mestre: elemento nao cruza elemento): toda fonte e clipada ao
    # complemento da uniao dos lotes E da agua (a rua so existe no vao
    # entre lotes, em terra). Travessia de rio vira encontro nas margens;
    # o deck de ponte, quando existir, e construcao sobre a agua, nao
    # geometria de rua. Agua = poligonos da mascara 10 m com folga de 7 m.
    pols = [Polygon(l["pts"]) for l in lots_raw]
    _union_lotes = unary_union(pols)
    if not _union_lotes.is_valid:
        _union_lotes = _union_lotes.buffer(0)
    _union_agua = Polygon()
    _union_agua_raw = Polygon()
    try:
        import cv2 as _cv2_9
        _agua9 = (np.load(args.agua) > 0).astype(np.uint8)
        _cts, _ = _cv2_9.findContours(_agua9, _cv2_9.RETR_EXTERNAL,
                                       _cv2_9.CHAIN_APPROX_SIMPLE)
        _wpolys = []
        for _c in _cts:
            _pts = [(float(p[0][0]) * CELL, MAP_M - float(p[0][1]) * CELL)
                    for p in _c]
            if len(_pts) >= 4:
                _gp = Polygon(_pts)
                if not _gp.is_valid:
                    _gp = _gp.buffer(0)
                if not _gp.is_empty:
                    _wpolys.append(_gp)
        if _wpolys:
            _union_agua_raw = unary_union(_wpolys)
            _union_agua = _union_agua_raw.buffer(10.0)
    except Exception as _ex9:
        print(f"[RUAS9] AVISO agua nao carregada ({_ex9}); clip so de lotes")
    def _clip_fora_lotes(polys):
        # UPD-403 (ordem do Mestre, revoga o clip da UPD-397): fonte de rua
        # cruza a agua SEM clip — so o lote recorta a fonte. Onde a rua
        # cruzar a agua, o pixel pinta ponte (etapa 10) e o HTML desenha o
        # deck (fontes ∩ agua); nunca se amputa a rua na margem.
        out = []
        for p in polys:
            if not p.is_valid:
                p = p.buffer(0)
            try:
                g = p.difference(_union_lotes)
            except Exception:
                g = p.buffer(0).difference(_union_lotes.buffer(0))
            if g.is_empty:
                continue
            out.extend([g] if isinstance(g, Polygon) else list(g.geoms))
        return out
    classes_fontes = [(c, _clip_fora_lotes(ps)) for c, ps in classes_fontes]
    trees = {}
    comp_of = {}
    ruas = []
    for classe, polys in classes_fontes:
        trees[classe] = STRtree(polys) if polys else None
        for ci, grupo in enumerate(components(polys)):
            comp_polys = [polys[i] for i in grupo]
            for i in grupo:
                comp_of[(classe, i)] = ci
            ruas.append({
                "id": f"{classe}:{ci}", "classe": classe,
                "largura_m": larg_avenida if classe.startswith("avenida")
                else larg_rua_interna,
                "polys": comp_polys, "lotes": [],
            })
    rua_idx = {(r["classe"], int(r["id"].split(":")[1])): k
               for k, r in enumerate(ruas)}

    perimetro_poly = None
    if args.perimetro and args.perimetro_largura_m > 0:
        perimetro_poly = urban_poly.difference(
            urban_poly.buffer(-args.perimetro_largura_m))
        # UPD-403: o anel-fonte tambem so e clipado pelos lotes (a agua nao
        # corta o anel; o trecho sobre ela vira ponte no pixel/HTML)
        perimetro_poly = perimetro_poly.difference(_union_lotes)
        ruas.append({"id": "perimetro:0", "classe": "perimetro",
                     "largura_m": args.perimetro_largura_m,
                     "polys": [perimetro_poly], "lotes": []})

    tree_lots = STRtree(pols)

    def amostra_fora(lot, poly):
        (x1, y1), (x2, y2) = lot["frente_pts"]
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = dy / ln, -dx / ln
        cen = poly.centroid
        if nx * (mx - cen.x) + ny * (my - cen.y) < 0:
            nx, ny = -nx, -ny
        return Point(mx + nx, my + ny), (mx, my), (nx, ny)

    def cadeia_na_borda(poly):
        """Maior cadeia colinear de arestas sobre a linha da borda urbana."""
        lados = [(ux0, ux0), (ux1, ux1)]
        best = None
        eds = edges_of(poly_vertices(poly))
        for eixo, val in (("x", ux0), ("x", ux1), ("y", uy0), ("y", uy1)):
            segs = []
            for a, b in eds:
                if eixo == "x":
                    if abs(a[0] - val) < 0.6 and abs(b[0] - val) < 0.6:
                        segs.append((a, b))
                elif abs(a[1] - val) < 0.6 and abs(b[1] - val) < 0.6:
                    segs.append((a, b))
            if not segs:
                continue
            segs.sort(key=lambda s: min(s[0][1] if eixo == "x" else s[0][0],
                                        s[1][1] if eixo == "x" else s[1][0]))
            ini, fim, total = segs[0][0], segs[0][1], 0.0
            cadeias = []
            for a, b in segs:
                ln = math.hypot(b[0] - a[0], b[1] - a[1])
                cadeias.append((ln, a, b))
            ln, a, b = max(cadeias)
            if best is None or ln > best[0]:
                best = (ln, a, b)
        return best

    disp = []
    for lot, poly in zip(lots_raw, pols):
        am, _mid, _n = amostra_fora(lot, poly)
        classe = None
        rua_id = None
        for classe_c, polys in classes_fontes:
            if not polys:
                continue
            for i in trees[classe_c].query(am, predicate="intersects"):
                if polys[int(i)].covers(am):
                    classe = classe_c
                    rua_id = ruas[rua_idx[(classe_c,
                                           comp_of[(classe_c, int(i))])]]["id"]
                    break
            if classe:
                break
        frente = [[float(lot["frente_pts"][0][0]), float(lot["frente_pts"][0][1])],
                  [float(lot["frente_pts"][1][0]), float(lot["frente_pts"][1][1])]]
        if classe is None and perimetro_poly is not None:
            cad = cadeia_na_borda(poly)
            if cad is not None and cad[0] >= args.frente_minima_m:
                classe = "perimetro"
                rua_id = "perimetro:0"
                frente = [[float(cad[1][0]), float(cad[1][1])],
                          [float(cad[2][0]), float(cad[2][1])]]
        disp.append({
            "id": lot["id"], "poly": poly, "schema": lot["schema"],
            "area0": float(lot["area_m2"]), "frente": frente,
            "classe": classe, "rua": rua_id,
            "disposicao": "com_rua" if classe else "sem_testada",
            "porte": None, "absorvido_por": None,
        })
    for d in disp:
        if d["rua"]:
            ruas[rua_idx[(d["classe"], int(d["rua"].split(":")[1]))]
                if d["classe"] != "perimetro" else len(ruas) - 1]["lotes"].append(d["id"])

    # --- tratamentos dos sem-testada (sorteio com seed) ---
    por_id = {d["id"]: d for d in disp}
    cont = {"com_rua": 0, "abandonado": 0, "absorvido": 0, "perimetro": 0}
    for d in disp:
        if d["disposicao"] == "com_rua":
            cont["perimetro" if d["classe"] == "perimetro" else "com_rua"] += 1
    finais = {d["id"]: [d["poly"], d] for d in disp if d["disposicao"] == "com_rua"}
    for d in disp:
        if d["disposicao"] != "sem_testada":
            continue
        destino = "absorver" if rng.random() < 0.5 else "abandonar"
        alvo = None
        if destino == "absorver":
            cand = []
            for j in tree_lots.query(d["poly"], predicate="intersects"):
                o = disp[int(j)]
                if o is d or o["disposicao"] != "com_rua":
                    continue
                comp = d["poly"].boundary.intersection(
                    o["poly"].boundary).length
                if comp > 0.5:
                    cand.append((o["area0"], o))
            if cand:
                cand.sort(key=lambda t: t[0])
                alvo = cand[0][1]
        if alvo is not None:
            _u = unary_union([finais[alvo["id"]][0], d["poly"]])
            if isinstance(_u, MultiPolygon):
                _u = max(_u.geoms, key=lambda g: g.area)
            finais[alvo["id"]][0] = _u
            d["disposicao"] = "absorvido"
            d["absorvido_por"] = alvo["id"]
            cont["absorvido"] += 1
        else:
            d["disposicao"] = "abandonado"
            d["porte"] = porte_por_tamanho(d["area0"])
            finais[d["id"]] = [d["poly"], d]
            cont["abandonado"] += 1

    # --- grafo: arestas de avenida (eixos congelados) + internas/faixas ---
    linhas_av = []
    for e in json.load(open(args.avenues_comuns, encoding="utf-8")):
        linhas_av.append(("avenida_comum", LineString(
            [(float(x), float(y)) for x, y in e["pts"]])))
    for e in json.load(open(args.special_avenues, encoding="utf-8")):
        if e["tipo"] in ("especial", "conector"):
            linhas_av.append(("avenida_especial", LineString(
                [(float(x), float(y)) for x, y in e["pts"]])))
    tree_av = STRtree([ls for _c, ls in linhas_av])
    arestas = []
    pts_nos = []
    for classe, ls in linhas_av:
        cs = list(ls.coords)
        pts_nos.append(cs[0])
        pts_nos.append(cs[-1])
        arestas.append({"classe": classe, "de_pt": cs[0], "no_pt": cs[-1],
                        "pts": [tuple(map(float, p)) for p in cs],
                        "compr": ls.length, "largura": larg_avenida,
                        "lotes": []})
    for d in disp:
        if d["classe"] in ("avenida_comum", "avenida_especial"):
            (x1, y1), (x2, y2) = d["frente"]
            mid = Point((x1 + x2) / 2.0, (y1 + y2) / 2.0)
            j = int(np.atleast_1d(tree_av.nearest(mid))[0])
            # aresta correspondente (mesma ordem das linhas carregadas)
            arestas[j]["lotes"].append(d["id"])
    for classe, polys in classes_fontes:
        if classe.startswith("avenida"):
            continue
        for p in polys:
            # esqueleto fiel dentro do poligono: grade/L/anel viram ramos
            # entre juncoes/pontas (a reta do retangulo rotacionado antigo
            # cortava lotes quando o poligono nao era uma faixa unica)
            for pts_ramo in skeleton_branches(p):
                p1, p2 = pts_ramo[0], pts_ramo[-1]
                pts_nos.append(p1)
                pts_nos.append(p2)
                arestas.append({"classe": classe, "de_pt": p1, "no_pt": p2,
                                "pts": pts_ramo,
                                "compr": LineString(pts_ramo).length,
                                "largura": larg_rua_interna, "lotes": []})
    if perimetro_poly is not None:
        cantos = [(ux0, uy0), (ux1, uy0), (ux1, uy1), (ux0, uy1)]
        w2 = args.perimetro_largura_m / 2.0
        centros = [(ux0 + 0, uy0 + w2), (ux1, uy0 + w2),
                   (ux1, uy1 - w2), (ux0, uy1 - w2)]
        for i in range(4):
            pts_nos.append(centros[i])
            pts_nos.append(centros[(i + 1) % 4])
            arestas.append({"classe": "perimetro", "de_pt": centros[i],
                            "no_pt": centros[(i + 1) % 4],
                            "pts": [centros[i], centros[(i + 1) % 4]],
                            "compr": math.hypot(
                                centros[i][0] - centros[(i + 1) % 4][0],
                                centros[i][1] - centros[(i + 1) % 4][1]),
                            "largura": args.perimetro_largura_m, "lotes": []})
    # UPD-401: descarta arestas degeneradas (<1 m, ex. segmento de extracao
    # colapsado num ponto dentro do lago) — sem frente, sem geometria,
    # so poluindo o grafo e os rotulos
    arestas = [e for e in arestas if float(e.get("compr", 0.0)) >= 1.0]
    pts_nos = []
    for _e in arestas:
        pts_nos.append(_e["de_pt"])
        pts_nos.append(_e["no_pt"])
    nos_xy, ids_pts = nodes_cluster(pts_nos)
    arestas_out = []
    grau = [0] * len(nos_xy)
    for k, e in enumerate(arestas):
        de = ids_pts[2 * k]
        no = ids_pts[2 * k + 1]
        grau[de] += 1
        grau[no] += 1
        arestas_out.append({
            "id": k, "classe": e["classe"], "de": de, "para": no,
            "pts": [[round(float(x), 1), round(float(y), 1)]
                    for x, y in e.get("pts", [e["de_pt"], e["no_pt"]])],
            "comprimento_m": round(float(e["compr"]), 1),
            "largura_m": round(float(e["largura"]), 1),
            "lotes_frente": e["lotes"],
        })
    nos_out = [{"id": i, "x": round(float(x), 1), "y": round(float(y), 1),
                "grau": grau[i]} for i, (x, y) in enumerate(nos_xy)]

    # --- ruas como cadeias do grafo (continuidade mais reta em cada no) ---
    adj = {i: [] for i in range(len(nos_xy))}
    for ei, e in enumerate(arestas_out):
        adj[e["de"]].append(ei)
        adj[e["para"]].append(ei)
    def _dir_no(ei, node):
        # direcao de saida do no ao longo da polilinha guardada (pts)
        e = arestas_out[ei]
        outro = e["para"] if e["de"] == node else e["de"]
        pts_e = e["pts"]
        if e["de"] == node and len(pts_e) >= 2:
            (ax, ay), (bx, by) = pts_e[0], pts_e[1]
            if (ax, ay) == (bx, by) and len(pts_e) >= 3:
                bx, by = pts_e[2]
        elif len(pts_e) >= 2:
            (bx, by), (ax, ay) = pts_e[-2], pts_e[-1]
        else:
            ax, ay = nos_xy[node]
            bx, by = nos_xy[outro]
        ln = math.hypot(bx - ax, by - ay) or 1.0
        return ((bx - ax) / ln, (by - ay) / ln), outro
    edge_of_lot = {}
    for ei, e in enumerate(arestas_out):
        for lid in e["lotes_frente"]:
            edge_of_lot[lid] = ei
    seg_arestas = [LineString(e["pts"]) if e.get("pts") else
                   LineString([nos_xy[e["de"]], nos_xy[e["para"]]])
                   for e in arestas_out]
    for d in disp:
        if d["disposicao"] != "com_rua":
            continue
        d["trecho_fonte"] = d["rua"]
        if d["id"] in edge_of_lot:
            d["aresta"] = edge_of_lot[d["id"]]
            continue
        (x1, y1), (x2, y2) = d["frente"]
        mid = Point((x1 + x2) / 2.0, (y1 + y2) / 2.0)
        cand = [(seg_arestas[ei].distance(mid), ei)
                for ei, e in enumerate(arestas_out) if e["classe"] == d["classe"]]
        d["aresta"] = min(cand)[1] if cand else None
    visit = set()
    cadeias = []
    for ei0 in range(len(arestas_out)):
        if ei0 in visit:
            continue
        chain = [ei0]
        visit.add(ei0)
        for saida, volta in (("para", "de"), ("de", "para")):
            node = arestas_out[ei0][saida]
            # direcao de travessia da aresta inicial rumo ao no de saida
            prev = _dir_no(ei0, arestas_out[ei0][volta])[0]
            while True:
                cands = [j for j in adj[node] if j not in visit]
                if not cands:
                    break
                melhor, melhor_dot, melhor_no = None, -2.0, None
                for j in cands:
                    dv, on = _dir_no(j, node)
                    dot = dv[0] * prev[0] + dv[1] * prev[1]
                    if dot > melhor_dot:
                        melhor, melhor_dot, melhor_no = j, dot, on
                if len(adj[node]) > 2 and melhor_dot < 0.5:
                    break
                chain.append(melhor)
                visit.add(melhor)
                prev = _dir_no(melhor, node)[0]
                node = melhor_no
        cadeias.append(chain)
    aresta_rua = {}
    ruas_chains = []
    for ci, chain in enumerate(cadeias):
        for ei in chain:
            aresta_rua[ei] = ci
        classes_c = [arestas_out[ei]["classe"] for ei in chain]
        classe_c = max(set(classes_c), key=classes_c.count)
        lots_c = sorted({lid for ei in chain
                         for lid in arestas_out[ei]["lotes_frente"]})
        ruas_chains.append({
            "id": f"rua:{ci}", "classe": classe_c, "arestas": chain,
            "comprimento_m": round(sum(
                arestas_out[ei]["comprimento_m"] for ei in chain), 1),
            "largura_m": round(float(max(
                arestas_out[ei]["largura_m"] for ei in chain)), 1),
            "lotes_frente": lots_c,
        })
    for d in disp:
        if d["disposicao"] == "com_rua" and d.get("aresta") is not None:
            d["rua"] = ruas_chains[aresta_rua[d["aresta"]]]["id"]

    # --- pontes (UPD-401): deck ao longo do eixo onde ele cruza a agua
    # com margem dos dois lados (travessia transversal <=200 m). A rua
    # NAO e cortada: o trecho sobre a agua vira ponte (classe propria
    # no pixel/HTML), com a largura da via, recortado aos lotes.
    pontes_out = []
    _pontes_geoms = []
    if not _union_agua_raw.is_empty:
        def _pecas_linha(g):
            if isinstance(g, LineString):
                return [g]
            if hasattr(g, "geoms"):
                _out = []
                for _sub in g.geoms:
                    _out.extend(_pecas_linha(_sub))
                return _out
            return []
        # UPD-401 (correcao pos-print): deck por TRAVESSIA, nao por pedaco
        # de aresta — os pedacos de todas as arestas da mesma classe sao
        # fundidos (uniao das linhas) antes do buffer; sem isso cada
        # segmento dentro do rio virava um quadrado solto com ponta reta
        # no meio da agua. O recorte usa a agua COM folga (a mesma do clip
        # das fontes), entao o deck encosta exatamente onde a rua em
        # terra termina; travessia transversal <= ~200 m de agua crua.
        # UPD-405: a agua do deck e a MESMA suavizada do pixel (approx +
        # Chaikin da etapa 10) — sem isso o deck nascia deslocado do
        # contorno azul e so as bordas dele apareciam sobre a agua.
        def _chaikin_fech(pts, iters=2):
            pts = list(pts)
            for _ in range(iters):
                _out = []
                for _a, _b in zip(pts, pts[1:] + pts[:1]):
                    _out.append((0.75 * _a[0] + 0.25 * _b[0],
                                 0.75 * _a[1] + 0.25 * _b[1]))
                    _out.append((0.25 * _a[0] + 0.75 * _b[0],
                                 0.25 * _a[1] + 0.75 * _b[1]))
                pts = _out
            return pts
        _smooth_polys = []
        try:
            import cv2 as _cv2_p
            for _gp in _wpolys:
                _coords = [(float(x), float(y))
                           for x, y in list(_gp.exterior.coords)[:-1]]
                if len(_coords) < 6:
                    continue
                _arr = np.array(_coords, dtype=np.float32).reshape(-1, 1, 2)
                _ap = _cv2_p.approxPolyDP(_arr, 15.0, True)
                _flat = [(float(p[0][0]), float(p[0][1])) for p in _ap]
                if len(_flat) >= 3:
                    _sp = Polygon(_chaikin_fech(_flat, 2))
                    if not _sp.is_valid:
                        _sp = _sp.buffer(0)
                    if not _sp.is_empty:
                        _smooth_polys.append(_sp)
        except Exception:
            _smooth_polys = []
        _union_agua_smooth = (unary_union(_smooth_polys)
                              if _smooth_polys else _union_agua_raw)
        _larg_por_classe = {}
        for _e in arestas_out:
            _larg_por_classe[_e["classe"]] = float(_e["largura_m"])
        for _cls_p, _larg_p in sorted(_larg_por_classe.items()):
            _linhas_p = []
            for _e in arestas_out:
                if _e["classe"] != _cls_p:
                    continue
                _pts_e = _e.get("pts") or []
                if len(_pts_e) < 2:
                    continue
                _line = LineString([(float(x), float(y)) for x, y in _pts_e])
                if _line.length < 10.0:
                    continue
                for _pc in _pecas_linha(_line.intersection(_union_agua)):
                    if _pc.length < 5.0 or _pc.length > 240.0:
                        continue
                    _d0 = _line.project(_pc.interpolate(0.0))
                    _d1 = _line.project(_pc.interpolate(_pc.length))
                    _antes = _line.interpolate(max(0.0, _d0 - 2.0))
                    _depois = _line.interpolate(min(_line.length, _d1 + 2.0))
                    if (_union_agua.contains(_antes)
                            or _union_agua.contains(_depois)):
                        continue  # corrida ao longo da margem, nao travessia
                    # estende 35 m alem das margens: o deck encosta nas
                    # fontes em terra (que param na borda da agua+folga)
                    from shapely.ops import substring as _substring
                    _linhas_p.append(_substring(
                        _line, max(0.0, _d0 - 35.0),
                        min(_line.length, _d1 + 35.0)))
            if not _linhas_p:
                continue
            # UPD-403: o deck e a PROPRIA fonte sobre a agua (fontes ∩
            # agua crua), selecionada pelos pedacos transversais do eixo.
            # Sem extensao alem da margem e sem buffer sobre terra: ponte
            # so existe onde a rua esta sobre a agua, na largura da rua.
            _fontes_cls = [p for (_cc, _ps) in classes_fontes
                           if _cc == _cls_p for p in _ps]
            if _cls_p == "perimetro" and perimetro_poly is not None:
                _fontes_cls = [perimetro_poly]
            if not _fontes_cls:
                continue
            _fonte_agua = unary_union(_fontes_cls).intersection(
                _union_agua_smooth)
            if _fonte_agua.is_empty:
                continue
            _deck = _fonte_agua.intersection(
                unary_union(_linhas_p).buffer(_larg_p / 2.0 + 5.0,
                                              cap_style=2))
            if _deck.is_empty:
                continue
            def _so_polys(_g):
                if isinstance(_g, Polygon):
                    return [_g] if not _g.is_empty else []
                if hasattr(_g, "geoms"):
                    _acc = []
                    for _sub in _g.geoms:
                        _acc.extend(_so_polys(_sub))
                    return _acc
                return []
            _partes_deck = _so_polys(_deck)
            # UPD-406: falso positivo de margem — rua ao longo da costa
            # entra/sai da agua com folga nas curvas e o teste do eixo
            # aprova a lasca longitudinal. Travessia de verdade tem
            # contato com a fonte em terra nas DUAS extremidades do
            # trecho sobre a agua (e dos dois lados da largura dele);
            # lasca de margem so encosta em terra ao longo de um lado.
            _land_fonte_cls = unary_union(_fontes_cls).difference(
                _union_agua_smooth)
            def _coords_de(_g):
                _acc = []
                if hasattr(_g, "geoms"):
                    for _s in _g.geoms:
                        _acc.extend(_coords_de(_s))
                elif hasattr(_g, "exterior"):
                    _acc.extend(list(_g.exterior.coords))
                    for _r in _g.interiors:
                        _acc.extend(list(_r.coords))
                elif hasattr(_g, "coords"):
                    _acc.extend(list(_g.coords))
                return _acc
            def _transversal_real(_pd):
                _contact = _pd.buffer(2.0).intersection(_land_fonte_cls)
                _cpts = np.array(_coords_de(_contact), dtype=float)
                if len(_cpts) < 2:
                    return False
                _ecoords = np.array(list(_pd.exterior.coords), dtype=float)
                _cen = _ecoords.mean(axis=0)
                _cov = np.cov((_ecoords - _cen).T)
                _vals, _vecs = np.linalg.eigh(_cov)
                _major = _vecs[:, int(np.argmax(_vals))]
                _minor = np.array([-_major[1], _major[0]])
                _p_part = (_ecoords - _cen)
                _maj_span = float(np.ptp(_p_part @ _major)) or 1.0
                _min_span = float(np.ptp(_p_part @ _minor)) or 1.0
                _p_cont = (_cpts - _cen)
                _cont_min = _p_cont @ _minor
                _cont_maj = _p_cont @ _major
                return bool(float(_cont_min.min()) < -0.20 * _min_span
                           and float(_cont_min.max()) > 0.20 * _min_span
                           and float(np.ptp(_cont_maj)) > 0.35 * _maj_span)
            for _pd in _partes_deck:
                if _pd.area < 20.0:
                    continue
                if not _transversal_real(_pd):
                    continue
                _pontes_geoms.append(_pd)
                pontes_out.append({
                    "aresta": None, "classe": _cls_p,
                    "comprimento_m": round(float(_pd.length), 1),
                    "largura_m": round(float(_larg_p), 1),
                    "area_m2": round(float(_pd.area), 1),
                    "poligono": rings_of(_pd),
                })

    # --- saidas ---
    ruas_out = []
    _fontes_todas = []
    for r in ruas:
        u = unary_union(r["polys"]) if r["polys"] else None
        if u is not None and not u.is_empty:
            _fontes_todas.append(u)
        ruas_out.append({
            "id": r["id"], "classe": r["classe"],
            "largura_m": round(float(r["largura_m"]), 1),
            "area_m2": round(float(u.area), 1) if u is not None else 0.0,
            "lotes_frente": r["lotes"],
            "poligono": rings_of(u) if u is not None else [],
        })
    streets = {
        "etapa": "ruas emergentes (CityGenMapPlan etapa 9)",
        "seed": args.seed,
        "parametros": {
            "perimetro": bool(args.perimetro),
            "perimetro_largura_m": args.perimetro_largura_m,
            "frente_minima_m": args.frente_minima_m,
            "largura_avenida_m": larg_avenida,
            "largura_rua_interna_m": larg_rua_interna,
            "preview_largura_escala": args.preview_largura_escala,
        },
        "resumo": {
            "lotes_total": len(disp),
            "com_rua": cont["com_rua"], "perimetro_atribuidos": cont["perimetro"],
            "abandonados": cont["abandonado"], "absorvidos": cont["absorvido"],
            "residuais_impossiveis": 0,
            "ruas": len(ruas_chains), "trechos_fonte": len(ruas_out),
            "nos": len(nos_out),
            "arestas": len(arestas_out),
            "componentes_grafo": None,
            # UPD-403: fontes cruzam a agua por desenho (a ponte nasce
            # ai); a auditoria mede a area fonte ∩ agua crua, que deve
            # coincidir com os decks das travessias transversais.
            "fontes_sobre_lotes_m2": round(float(
                unary_union(_fontes_todas).intersection(
                    _union_lotes).area), 2) if _fontes_todas else 0.0,
            "fontes_sobre_agua_m2": round(float(
                unary_union(_fontes_todas).intersection(
                    _union_agua_raw).area), 2) if (
                _fontes_todas and not _union_agua_raw.is_empty) else 0.0,
            "fontes_sobre_agua10m_m2": round(float(
                unary_union(_fontes_todas).intersection(
                    _union_agua).area), 2) if (
                _fontes_todas and not _union_agua.is_empty) else 0.0,
            "pontes": len(pontes_out),
            "pontes_sobre_lotes_m2": round(float(
                unary_union(_pontes_geoms).intersection(
                    _union_lotes).area), 2) if _pontes_geoms else 0.0,
        },
        "ruas": ruas_chains,
        "trechos_fonte": ruas_out,
        "pontes": pontes_out,
        "grafo": {"nos": nos_out, "arestas": arestas_out},
        "lotes": [{
            "id": d["id"], "disposicao": d["disposicao"],
            "classe_rua": d["classe"], "rua": d["rua"],
            "trecho_fonte": d.get("trecho_fonte"),
            "porte": d["porte"], "absorvido_por": d["absorvido_por"],
            "frente_pts": d["frente"] if d["disposicao"] in (
                "com_rua", "abandonado") else None,
        } for d in disp],
    }
    # componentes do grafo (por nos)
    pai = list(range(len(nos_xy)))
    def find(a):
        while pai[a] != a:
            pai[a] = pai[pai[a]]
            a = pai[a]
        return a
    for e in arestas_out:
        pai[find(e["para"])] = find(e["de"])
    streets["resumo"]["componentes_grafo"] = len({find(i) for i in range(len(nos_xy))})

    lotes_pos = []
    for lid, (poly, d) in finais.items():
        r = {
            "id": lid, "schema": d["schema"],
            "area_m2": round(float(poly.area), 1),
            "pts": [[round(float(x), 2), round(float(y), 2)]
                    for x, y in poly_vertices(poly)],
            "frente_pts": d["frente"], "classe_rua": d["classe"],
            "disposicao": d["disposicao"], "porte": d["porte"],
        }
        lotes_pos.append(r)

    # validacao: sobreposicao rua x lote final (perimetro separado)
    overlap_rua = 0.0
    overlap_peri = 0.0
    _finais_list = list(finais.values())
    _tree_finais = STRtree([lp for lp, _d in _finais_list])
    _todas_ruas = unary_union([p for r in ruas if r["classe"] != "perimetro"
                               for p in r["polys"]])
    _geoms_ruas = ([_todas_ruas] if isinstance(_todas_ruas, Polygon)
                   else list(_todas_ruas.geoms))
    for p in _geoms_ruas:
        for j in _tree_finais.query(p, predicate="intersects"):
            overlap_rua += p.intersection(_finais_list[int(j)][0]).area
    if perimetro_poly is not None:
        for j in _tree_finais.query(perimetro_poly, predicate="intersects"):
            overlap_peri += perimetro_poly.intersection(
                _finais_list[int(j)][0]).area

    stats = {
        "etapa": "ruas emergentes (CityGenMapPlan etapa 9)",
        "seed": args.seed,
        "parametros": streets["parametros"],
        "resumo": streets["resumo"],
        "por_classe_frentes": {c: sum(1 for d in disp if d["classe"] == c)
                               for c in ("avenida_comum", "avenida_especial",
                                         "rua_interna", "faixa_fileira",
                                         "perimetro", None)},
        "validacao": {
            "disposicoes_coincidem_total": (
                cont["com_rua"] + cont["perimetro"] + cont["abandonado"]
                + cont["absorvido"] == len(disp)),
            "lotes_sem_disposicao": 0,
            "area_sobreposicao_ruas_x_lotes_m2": round(overlap_rua, 1),
            "area_sobreposicao_perimetro_x_lotes_m2": round(overlap_peri, 1),
            "nos_grau0": sum(1 for g in grau if g == 0),
        },
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "streets.json"), "w", encoding="utf-8") as f:
        json.dump(streets, f, ensure_ascii=False)
    with open(os.path.join(args.out, "lotes_pos_ruas.json"), "w",
              encoding="utf-8") as f:
        json.dump(lotes_pos, f, ensure_ascii=False)
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"ruas={len(ruas_out)} nos={len(nos_out)} arestas={len(arestas_out)} "
        f"com_rua={cont['com_rua']} perimetro={cont['perimetro']} "
        f"abandonados={cont['abandonado']} absorvidos={cont['absorvido']}")

    # --- previews (TUDO visivel: lotes por baixo, ruas por cima) ---
    from PIL import Image, ImageDraw
    agua = np.load(args.agua) > 0
    contornos, _h = __import__("cv2").findContours(
        agua.astype(np.uint8), __import__("cv2").RETR_EXTERNAL,
        __import__("cv2").CHAIN_APPROX_SIMPLE)
    agua_polys_img = []
    for c in contornos:
        pts = [((float(p[0][0]) * CELL + CELL / 2.0),
                (MAP_M - float(p[0][1]) * CELL - CELL / 2.0)) for p in c]
        if len(pts) >= 3:
            agua_polys_img.append(pts)
    cores_schema = [(240, 220, 150), (240, 180, 90), (230, 130, 70),
                    (210, 90, 60), (190, 60, 120)]
    def cor_area(a):
        return cores_schema[0] if a < 250 else cores_schema[1] if a < 500 \
            else cores_schema[2] if a < 1000 else cores_schema[3] if a < 2500 \
            else cores_schema[4]
    cores_rua = {"avenida_comum": (150, 150, 150),
                 "avenida_especial": (230, 180, 60),
                 "rua_interna": (0, 235, 90),
                 "faixa_fileira": (0, 200, 70),
                 "perimetro": (255, 130, 0)}

    # largura visual das ruas no preview: erode cada poligono dos dois
    # lados (so representacao; a geometria dos dados nao muda)
    ruas_preview = []
    for r in ruas:
        _delta = r["largura_m"] * (1.0 - args.preview_largura_escala) / 2.0
        _polys = []
        for p in r["polys"]:
            g = p.buffer(-_delta) if _delta > 0 else p
            if g.is_empty:
                continue
            _polys.extend([g] if isinstance(g, Polygon) else list(g.geoms))
        ruas_preview.append((r["classe"], _polys))

    def desenha(w_px, ox, oy, scale):
        import cv2 as _cv2
        img = Image.new("RGB", (w_px, w_px), (18, 28, 20))
        d = ImageDraw.Draw(img)
        def T(x, y):
            return ((x - ox) * scale, (MAP_M - y - oy) * scale)
        for pts in agua_polys_img:
            d.polygon([T(x, y) for x, y in pts], fill=(70, 130, 200))
        # ruas PRIMEIRO (solidas, so nos vaos: fontes ja clipadas ao
        # nao-lote); lotes opacos por cima — rua nunca aparece sobre lote
        arr = np.asarray(img).astype(np.float32)
        for classe_r, polys_r in ruas_preview:
            cor = np.array(cores_rua[classe_r], dtype=np.float32)
            for p in polys_r:
                m = np.zeros((w_px, w_px), np.uint8)
                ext = np.array([T(x, y) for x, y in p.exterior.coords],
                               dtype=np.int32)
                _cv2.fillPoly(m, [ext], 1)
                for hole in p.interiors:
                    _cv2.fillPoly(m, [np.array(
                        [T(x, y) for x, y in hole.coords], dtype=np.int32)], 0)
                sel = m > 0
                if sel.any():
                    arr[sel] = cor
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for lid, (poly, dd) in finais.items():
            _c = cor_area(poly.area)
            d.polygon([T(x, y) for x, y in poly_vertices(poly)],
                      fill=tuple(int(v * 0.65 + 85) for v in _c),
                      outline=(30, 30, 30))
        d.rectangle([T(ux0, uy1), T(ux1, uy0)], outline=(255, 230, 0), width=3)
        for lid, (poly, dd) in finais.items():
            if dd["disposicao"] == "abandonado":
                pts = [T(x, y) for x, y in poly_vertices(poly)]
                pts.append(pts[0])
                d.line(pts, fill=(255, 0, 200), width=3)
            if dd["frente"]:
                (x1, y1), (x2, y2) = dd["frente"]
                d.line([T(x1, y1), T(x2, y2)], fill=(255, 255, 0), width=2)
        for dd in disp:
            if dd["disposicao"] == "absorvido":
                pts = [T(x, y) for x, y in poly_vertices(dd["poly"])]
                pts.append(pts[0])
                for i in range(0, len(pts) - 1, 2):
                    d.line([pts[i], pts[i + 1]], fill=(255, 60, 60), width=2)
        for x, y in nos_xy:
            px, py = T(x, y)
            if 0 <= px < w_px and 0 <= py < w_px:
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
                d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(0, 0, 0))
        return img

    img = desenha(1500, 0.0, 0.0, 0.3)
    img.save(os.path.join(args.preview_dir, "preview_ruas.png"))
    crop = desenha(1080, 235.0, 3065.0, 1.2)
    crop.save(os.path.join(args.preview_dir, "preview_ruas_zoom.png"))
    borda_img = desenha(1080, 400.0, 400.0, 1.08)
    borda_img.save(os.path.join(args.preview_dir, "preview_ruas_borda.png"))
    leste_img = desenha(1080, 1350.0, 2950.0, 1080.0 / 700.0)
    leste_img.save(os.path.join(args.preview_dir, "preview_ruas_leste.png"))
    log(f"previews em {args.preview_dir} tempo={time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
