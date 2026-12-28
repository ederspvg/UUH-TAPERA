#!/usr/bin/env python3
"""Novo Level Designer (UPD-275): extracao do grafo viario de UM tile de
250 m a partir do canonico aprovado. Etapa 1.1 do checklist dedicado.

Uso: python tools/novo_level_tile.py [--origin 1450 4100] [--size 250]
Saida: temp_assets/novo_level/tile_<ox>_<oy>/graph.json + preview.png
  - nos/graus e pontas mortas do grafo (uniao nodeada das ruas);
  - faces (quarteiroes candidatos) por polygonize, so centroid dentro do tile;
  - lotes do canonico no tile, overlaps entre lotes e rua-dentro-de-lote.
Nada disto altera o canonico: e diagnostico + fundacao do gerador novo.
"""
import argparse
import heapq
import json
import math
import os
from collections import Counter

from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")


def _repair(segs, malha, rect, ctx, ox, oy, size, margin, odir):
    """UPD-276 (etapa 1.2): repara o grafo do tile SEM tocar o canonico.
    1) clipa os eixos das ruas pela uniao dos lotes (rua nunca dentro de lote);
    2) cada ponta morta dentro do tile ganha conector roteado (A* em grade
       2 m fora dos lotes dilatados 1 m) ate a rua mais proxima, teto 90 m;
    3) recalcula faces/pontas/rua-em-lote e os portoes estruturais."""
    from PIL import Image, ImageDraw

    lots_ctx = []
    for l in malha["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(ctx):
            lots_ctx.append(p)
    lots_u = unary_union(lots_ctx) if lots_ctx else Polygon()

    clipped = []
    lots_er = lots_u.buffer(-1.2)  # rua colada na divisa fica; rua no miolo do lote sai
    for s, _n in segs:
        diff = s.difference(lots_er)
        if diff.is_empty:
            continue
        for g in (list(diff.geoms) if hasattr(diff, "geoms") else [diff]):
            if g.geom_type == "LineString" and g.length > 1.5:
                clipped.append(g)

    def _classify(lines_):
        """Espacos indefinidos (livre - lotes - corredor de rua de 7 m) com uso
        sugerido por area/nucleo/borda (UPD-277/278)."""
        corr = unary_union([g.buffer(7.0) for g in lines_]) if lines_ else Polygon()
        free = rect.difference(lots_u).difference(corr)
        outl = []
        for _p in (list(free.geoms) if hasattr(free, "geoms") else [free]):
            if _p.geom_type != "Polygon" or _p.area < 250.0:
                continue
            _cx, _cy = _p.centroid.x, _p.centroid.y
            _borda = (_cx < ox + 15 or _cx > ox + size - 15 or _cy < oy + 15 or _cy > oy + size - 15)
            _core = _p.buffer(-4.0)
            _sem_nucleo = _core.is_empty or _core.area < 50.0
            if _borda:
                uso = "borda do tile — classificar junto com o tile vizinho"
            elif _sem_nucleo:
                uso = "artefato/corredor — absorver na rua/lote vizinho"
            elif _p.area >= 3000.0:
                uso = "parque/praca publica (lote especial)"
            elif _p.area >= 600.0:
                uso = "praca de quadra (lote especial)"
            else:
                uso = "artefato — absorver na rua/lote vizinho"
            outl.append({"area_m2": round(_p.area, 1),
                         "centroide": [_cx, _cy], "uso_sugerido": uso, "_poly": _p})
        return outl

    # UPD-278: dedupe de tracados paralelos duplicados (a <1,2 m por >=75% do
    # comprimento) — sao eles que formam os "rabiscos" de faces <1 m2.
    # UPD-278 v3b: clustering de vertices a <=1,5 m (funde nos dos tracados
    # duplicados que formam os rabiscos) + remocao de linhas EXATAMENTE
    # duplicadas apos o snap. (Dedupe por cobertura e poda por praca/teste
    # regrediram as faces — removidos; ver nota abaixo.)
    _pts = []
    for _g in clipped:
        _pts.extend([(float(x), float(y)) for x, y in _g.coords])
    _parent = list(range(len(_pts)))

    def _find(i):
        while _parent[i] != i:
            _parent[i] = _parent[_parent[i]]
            i = _parent[i]
        return i

    _grid = {}
    for _i, (_x, _y) in enumerate(_pts):
        _key = (int(_x // 1.5), int(_y // 1.5))
        for _dj in (-1, 0, 1):
            for _di in (-1, 0, 1):
                for _j in _grid.get((_key[0] + _di, _key[1] + _dj), []):
                    if math.hypot(_pts[_j][0] - _x, _pts[_j][1] - _y) <= 1.5:
                        _ri, _rj = _find(_i), _find(_j)
                        if _ri != _rj:
                            _parent[_rj] = _ri
        _grid.setdefault(_key, []).append(_i)
    _clusters = {}
    for _i, _p in enumerate(_pts):
        _clusters.setdefault(_find(_i), []).append(_p)
    _snap = {}
    for _root, _membros in _clusters.items():
        _c = (sum(p[0] for p in _membros) / len(_membros),
              sum(p[1] for p in _membros) / len(_membros))
        for _p in _membros:
            _snap[_p] = _c
    _seen = set()
    _keep = []
    for _g in clipped:
        _coords = []
        for _x, _y in _g.coords:
            _s = _snap.get((float(_x), float(_y)), (float(_x), float(_y)))
            if not _coords or math.hypot(_s[0] - _coords[-1][0], _s[1] - _coords[-1][1]) > 0.05:
                _coords.append(_s)
        if len(_coords) < 2:
            continue
        _nl = LineString(_coords)
        if _nl.length < 0.5:
            continue
        _key = tuple(sorted([tuple((round(x, 3), round(y, 3)) for x, y in _coords),
                             tuple((round(x, 3), round(y, 3)) for x, y in _coords[::-1])]))
        if _key in _seen:
            continue
        _seen.add(_key)
        _keep.append(_nl)
    clipped = _keep
    # UPD-279 v4 (circulos do Mestre sobre azuis/verdes): cirurgia nos segmentos
    # NODEADOS (nunca na rua inteira — foi o erro das tentativas anteriores):
    # 1) remove segmento cujo miolo esta dentro de praca/parque classificada;
    # 2) poda face miuda (<25 m2) removendo o MENOR segmento nodeado da borda.
    _uni0 = unary_union(clipped) if clipped else Polygon()
    _segs = [g for g in (list(_uni0.geoms) if hasattr(_uni0, "geoms") else [_uni0])
             if g.geom_type == "LineString"]
    _praca_polys = [d["_poly"] for d in _classify(_segs)
                    if d["uso_sugerido"].startswith(("praca", "parque"))]
    if _praca_polys:
        _segs = [g for g in _segs
                 if max(g.intersection(_p.buffer(1.0)).length / max(g.length, 1e-9)
                        for _p in _praca_polys) <= 0.6]
    for _ in range(60):
        _u = unary_union(_segs) if _segs else Polygon()
        if _u.is_empty:
            break
        _tiny = [f for f in polygonize(_u)
                 if f.area < 25.0 and rect.buffer(10.0).covers(f.centroid)]
        if not _tiny:
            break
        _f = min(_tiny, key=lambda f: f.area)
        _cand = [g for g in _segs if g.intersection(_f.boundary).length > 0.3]
        if not _cand:
            break
        _segs.remove(min(_cand, key=lambda g: g.length))
    clipped = _segs

    # UPD-280 v5 (decisao do Mestre: parar de reparar tracados canonicos —
    # a rede antiga nasce duplicada e nenhum reparo a salva): rede DERIVADA
    # dos perimetros dos componentes de lotes. Amostra pontos da borda de
    # cada componente (lotes dissolvidos) + moldura externa; ridges de
    # Voronoi entre componentes DIFERENTES nascem no meio do corredor entre
    # blocos opostos = linha unica de rua, sem paralela duplicada por
    # construcao. O canonico fica so p/ classificar indefinidos (acima).
    from scipy.spatial import Voronoi as _Vor

    def _ends_local(lines_):
        grau_ = Counter()
        for g_ in lines_:
            cs_ = list(g_.coords)
            grau_[(round(cs_[0][0]), round(cs_[0][1]))] += 1
            grau_[(round(cs_[-1][0]), round(cs_[-1][1]))] += 1
        return grau_

    _comps = []
    _lu = lots_u.buffer(0.25)
    for _g in (list(_lu.geoms) if hasattr(_lu, "geoms") else [_lu]):
        if _g.geom_type == "Polygon" and _g.area > 20.0:
            _comps.append(_g)
    _nlotcomps = len(_comps)
    # todo indefinido >=600 m2 (praca/parque E borda) tambem gera contorno
    # (UPD-280): o ridge entre a borda dele e a do lote forma a rua ao redor
    # do espaco aberto; buffer 2 m so p/ a amostra nao colar no corredor.
    _gen_polys = [d["_poly"] for d in _classify(_segs) if d["area_m2"] >= 600.0]
    for _p in _gen_polys:
        _pb = _p.buffer(2.0)
        for _g in (list(_pb.geoms) if hasattr(_pb, "geoms") else [_pb]):
            if _g.geom_type == "Polygon" and _g.area > 50.0:
                _comps.append(_g)
    _praca_buf = unary_union([_p.buffer(1.0) for _p in _praca_polys]) \
        if _praca_polys else Polygon()
    _pts, _tag, _meta = [], [], []
    _ring_uid = 0
    for _ci, _p in enumerate(_comps):
        for _r in [_p.exterior] + list(_p.interiors):
            if _r is None or _r.length < 6.0:
                continue
            _n = max(int(_r.length // 2.0), 3)
            for _k in range(_n):
                _q = _r.interpolate(_k / _n, normalized=True)
                _pts.append((float(_q.x), float(_q.y)))
                _tag.append(_ci)
                _meta.append((_ci, _ring_uid, _k, _n))
            _ring_uid += 1
    _frame = ctx.buffer(35.0).boundary
    _nf = max(int(_frame.length // 8.0), 8)
    for _k in range(_nf):
        _q = _frame.interpolate(_k / _nf, normalized=True)
        _pts.append((float(_q.x), float(_q.y)))
        _tag.append(-1)
        _meta.append((-1, _ring_uid, _k, _nf))
    _ring_uid += 1
    _vor = _Vor(_pts)
    _raw = []
    _massa_u = unary_union(_comps) if _comps else Polygon()
    for (_i1, _i2), _rv in zip(_vor.ridge_points, _vor.ridge_vertices):
        if -1 in _rv or len(_rv) != 2:
            continue
        _c1, _r1, _k1, _n1 = _meta[_i1]
        _c2, _r2, _k2, _n2 = _meta[_i2]
        if _r1 == _r2:
            _dk = min(abs(_k1 - _k2), _n1 - abs(_k1 - _k2))
            if _dk <= 2 or (_c1 == _c2 and _dk < max(_n1 // 4, 3)):
                continue
        _ls = LineString([tuple(_vor.vertices[_v]) for _v in _rv])
        if _ls.length < 0.3:
            continue
        _mid = _ls.interpolate(0.5, normalized=True)
        # rejeita so atalho com maioria dentro da massa (lotes+praca);
        # mordida de quina (<50%) fica — era ela que quebrava cada curva
        if _ls.intersection(_massa_u).length > 0.5 * _ls.length \
                or lots_u.distance(_mid) > 16.0:
            continue
        _raw.append(_ls)

    def _clip_lines(_lns, _barrier=None):
        _o = []
        for _g in _lns:
            _df = _g.difference(lots_u if _barrier is None else _barrier)
            for _h in (list(_df.geoms) if hasattr(_df, "geoms") else [_df]):
                if _h.geom_type == "LineString" and _h.length > 1.0:
                    _o.append(_h)
        _u = unary_union(_o) if _o else Polygon()
        return [g for g in (list(_u.geoms) if hasattr(_u, "geoms") else [_u])
                if g.geom_type == "LineString"]

    _dsegs = _clip_lines(_raw, _barrier=Polygon())  # sem clip: corte vazava os elos
    # poda de esporoes DESLIGADA (UPD-281): qualquer limiar testado (18/6/4 m)
    # comia elos de corredor perdidos por ridge rejeitado — medido em crop.
    # Cadeia terminal longa e rua de verdade que termina em praca/borda —
    # fica e o fecho A* existente a liga. (UPD-280: poda segmento a segmento
    # comeu a rede em arvore inteira na 1a tentativa.)
    for _ in range(300):
        _adj_s = {}
        for _ei, _g in enumerate(_dsegs):
            _cs = list(_g.coords)
            for _e in (_cs[0], _cs[-1]):
                _adj_s.setdefault((round(_e[0]), round(_e[1])), []).append(_ei)
        _removed = False
        for _node, _es in list(_adj_s.items()):
            if len(_es) != 1:
                continue
            _nx, _ny = _node
            if not (ox + 3.0 < _nx < ox + size - 3.0
                    and oy + 3.0 < _ny < oy + size - 3.0):
                continue
            _chain, _cur, _prev_e, _len = [], _node, -1, 0.0
            while True:
                _nxt = [e for e in _adj_s[_cur] if e != _prev_e]
                if not _nxt:
                    break
                _ei = _nxt[0]
                _g = _dsegs[_ei]
                _cs = list(_g.coords)
                _chain.append(_ei)
                _len += _g.length
                _end = _cs[-1] if (round(_cs[0][0]), round(_cs[0][1])) == _cur \
                    else _cs[0]
                _end = (round(float(_end[0])), round(float(_end[1])))
                if len(_adj_s.get(_end, [])) != 2 or _len > 0.0:
                    break
                _prev_e, _cur = _ei, _end
            if _chain and _len <= 0.0:
                for _ei in sorted(_chain, reverse=True):
                    _dsegs.pop(_ei)
                _removed = True
                break
        if not _removed:
            break

    # simplifica cadeias entre juncoes (tol 1,5 m preserva os extremos)
    def _simplify_chains(_lns, tol=1.5):
        from collections import defaultdict as _dd
        _adj, _edges = _dd(list), []
        for _g in _lns:
            _cs = [(round(float(x), 3), round(float(y), 3)) for x, y in _g.coords]
            if len(_cs) < 2:
                continue
            _ei = len(_edges)
            _edges.append(_cs)
            _adj[_cs[0]].append(_ei)
            _adj[_cs[-1]].append(_ei)
        _used = [False] * len(_edges)
        _paths = []

        def _walk(_start, _first):
            _pts2, _cur, _ei = [], _start, _first
            while True:
                _used[_ei] = True
                _cs = _edges[_ei]
                _seq = _cs if _cs[0] == _cur else _cs[::-1]
                _pts2.extend(_seq if not _pts2 else _seq[1:])
                _cur = _seq[-1]
                if _cur == _start or len(_adj[_cur]) != 2:
                    break
                _nxt = [e for e in _adj[_cur] if not _used[e]]
                if not _nxt:
                    break
                _ei = _nxt[0]
            return _pts2

        for _n in [n for n, es in _adj.items() if len(es) != 2]:
            for _ei in list(_adj[_n]):
                if not _used[_ei]:
                    _paths.append(_walk(_n, _ei))
        for _ei in range(len(_edges)):
            if not _used[_ei]:
                _paths.append(_walk(_edges[_ei][0], _ei))
        _res = []
        for _p2 in _paths:
            if len(_p2) < 2:
                continue
            _ls2 = LineString(_p2)
            _sm = _ls2.simplify(tol, preserve_topology=False) \
                if _ls2.length > tol * 2 else _ls2
            if _p2[0] == _p2[-1] and _sm.geom_type == "LineString":
                _cc = list(_sm.coords)
                if math.hypot(_cc[-1][0] - _p2[0][0],
                              _cc[-1][1] - _p2[0][1]) > 0.01:
                    _cc.append(_p2[0])
                    _sm = LineString(_cc)
            if _sm.geom_type == "LineString" and _sm.length > 0.5:
                _res.append(_sm)
        return _res

    # UPD-280b: costuras de buffer onde o Voronoi nao alcanca (corredor largo
    # vira praca: sem bloco oposto a <=18 m nao ha ridge). P/ cada par de
    # componentes a <=20 m, a interseccao dos buffers de 9 m e uma lente cujo
    # eixo (extremos por projecao no diametro) e a costura no meio do corredor.
    # So entra costura onde a rede derivada esta a >3 m do ponto medio dela.
    _seam_comps = []  # v6: costuras removidas (preview v5 reprovado pelo Mestre)
    _net_u = unary_union(_dsegs) if _dsegs else Polygon()
    _seams = []
    for _i in range(len(_seam_comps)):
        for _j in range(_i + 1, len(_seam_comps)):
            _ca, _cb = _seam_comps[_i], _seam_comps[_j]
            if _ca.distance(_cb) > 20.0:
                continue
            _inter = _ca.buffer(9.0).intersection(_cb.buffer(9.0))
            _parts = [g for g in (list(_inter.geoms) if hasattr(_inter, "geoms") else [_inter])
                      if g.geom_type == "Polygon" and g.area > 20.0]
            if not _parts:
                continue
            _lp = max(_parts, key=lambda g: g.area)
            _hull = list(_lp.convex_hull.exterior.coords)[:-1]
            if len(_hull) < 3:
                continue
            _diam, _pa, _pb = -1.0, None, None
            for _a in range(len(_hull)):
                for _b in range(_a + 1, len(_hull)):
                    _dd = math.hypot(_hull[_a][0] - _hull[_b][0], _hull[_a][1] - _hull[_b][1])
                    if _dd > _diam:
                        _diam, _pa, _pb = _dd, _hull[_a], _hull[_b]
            if _diam < 4.0:
                continue
            _ux, _uy = (_pb[0] - _pa[0]) / _diam, (_pb[1] - _pa[1]) / _diam
            _projs = [((p[0] - _pa[0]) * _ux + (p[1] - _pa[1]) * _uy, p) for p in _hull]
            _mn = min(p[0] for p in _projs)
            _mx = max(p[0] for p in _projs)
            _lo = [p[1] for p in _projs if p[0] < _mn + 2.0]
            _hi = [p[1] for p in _projs if p[0] > _mx - 2.0]
            _ea = (sum(p[0] for p in _lo) / len(_lo), sum(p[1] for p in _lo) / len(_lo))
            _eb = (sum(p[0] for p in _hi) / len(_hi), sum(p[1] for p in _hi) / len(_hi))
            _sm_mid = ((_ea[0] + _eb[0]) / 2, (_ea[1] + _eb[1]) / 2)
            from shapely.geometry import Point as _Pt
            if not _net_u.is_empty and _net_u.distance(_Pt(_sm_mid)) <= 3.0:
                continue
            _seam = LineString([_ea, _eb]).difference(lots_er)
            for _h in (list(_seam.geoms) if hasattr(_seam, "geoms") else [_seam]):
                if _h.geom_type == "LineString" and _h.length > 2.0:
                    _seams.append(_h)
    if _seams:
        # hibrido (melhor medido): Voronoi onde alcanca + costura onde falta.
        # Costuras sozinhas reprovaram no preview (lentes curtas demais).
        _dsegs = _clip_lines(_dsegs + _seams)
        print(f"  [v5-costura] costuras_adicionadas={len(_seams)}")

    # snap de vertices <=tol (religa cadeias cortadas pelo clip nos cantos) +
    # simplify suave 0,9 m SEM re-clip (o re-clip pos-simplify abria buracos
    # nas juncoes — medido nos previews v5 anteriores).
    def _snap_lines(_lns, _tol):
        _allp = []
        for _g in _lns:
            _allp.extend([(float(x), float(y)) for x, y in _g.coords])
        # clustering GULOSO PELO CENTRO (UPD-282: o transitivo por union-find
        # encadeava pontos a <tol em sequência e colapsava junções inteiras
        # num ponto só — leque visto no preview v7)
        _centers = []
        _grid2 = {}
        _assign = {}
        for _p in _allp:
            if _p in _assign:
                continue
            _found = None
            _gx, _gy = int(_p[0] // _tol), int(_p[1] // _tol)
            for _dj in (-1, 0, 1):
                for _di in (-1, 0, 1):
                    for _ci in _grid2.get((_gx + _di, _gy + _dj), []):
                        _c = _centers[_ci]
                        if math.hypot(_p[0] - _c[0], _p[1] - _c[1]) <= _tol:
                            _found = _ci
                            break
                    if _found is not None:
                        break
                if _found is not None:
                    break
            if _found is None:
                _found = len(_centers)
                _centers.append([_p[0], _p[1], 1])
                _grid2.setdefault((_gx, _gy), []).append(_found)
            else:
                _c = _centers[_found]
                _c[2] += 1
                _c[0] += (_p[0] - _c[0]) / _c[2]
                _c[1] += (_p[1] - _c[1]) / _c[2]
            _assign[_p] = _found
        _smap = {_p: (_centers[_ci][0], _centers[_ci][1])
                 for _p, _ci in _assign.items()}
        _out = []
        for _g in _lns:
            _coords = []
            for _x, _y in _g.coords:
                _s = _smap.get((float(_x), float(_y)), (float(_x), float(_y)))
                if not _coords or math.hypot(_s[0] - _coords[-1][0],
                                              _s[1] - _coords[-1][1]) > 0.05:
                    _coords.append(_s)
            if len(_coords) >= 2:
                _nl = LineString(_coords)
                if _nl.length > 0.5:
                    _out.append(_nl)
        return _out

    def _extend_ends(_lns, _tol=3.5):
        # ponta solta a <=tol de outra linha encosta nela (juncao em T),
        # sem mover vertices internos nem encadear clusters (UPD-282)
        from shapely.ops import nearest_points as _np2
        from shapely.geometry import Point as _Pt3
        _counts = Counter()
        for _g in _lns:
            _cs = list(_g.coords)
            _counts[(round(_cs[0][0]), round(_cs[0][1]))] += 1
            _counts[(round(_cs[-1][0]), round(_cs[-1][1]))] += 1
        _out = []
        for _idx, _g in enumerate(_lns):
            _others = [_h for _j, _h in enumerate(_lns) if _j != _idx]
            _ou = unary_union(_others) if _others else Polygon()
            _cs = [(float(x), float(y)) for x, y in _g.coords]
            for _side in (0, -1):
                _e = _cs[_side]
                if _counts[(round(_e[0]), round(_e[1]))] > 1 or _ou.is_empty:
                    continue
                _snap = _np2(_Pt3(_e), _ou)[1]
                _d = math.hypot(_snap.x - _e[0], _snap.y - _e[1])
                if 0.05 < _d <= _tol:
                    _cs[_side] = (float(_snap.x), float(_snap.y))
            if len(_cs) >= 2:
                _nl = LineString(_cs)
                if _nl.length > 0.5:
                    _out.append(_nl)
        return _out

    _dsegs = _snap_lines(_dsegs, 1.5)

    def _chaikin_smooth(_lns):
        # Chaikin POR CADEIA (atravessa nos grau-2, extremos fixos nas
        # juncoes): mata o serrilhado do Voronoi inclusive nos dentes.
        from collections import defaultdict as _dd2
        _adj2, _edges2 = _dd2(list), []
        for _g in _lns:
            _cs = [(round(float(x), 3), round(float(y), 3)) for x, y in _g.coords]
            if len(_cs) < 2:
                continue
            _ei = len(_edges2)
            _edges2.append(_cs)
            _adj2[_cs[0]].append(_ei)
            _adj2[_cs[-1]].append(_ei)
        _used2 = [False] * len(_edges2)
        _paths2 = []

        def _walk2(_start, _first):
            _pts3, _cur, _ei = [], _start, _first
            while True:
                _used2[_ei] = True
                _cs = _edges2[_ei]
                _seq = _cs if _cs[0] == _cur else _cs[::-1]
                _pts3.extend(_seq if not _pts3 else _seq[1:])
                _cur = _seq[-1]
                if _cur == _start or len(_adj2[_cur]) != 2:
                    break
                _nxt = [e for e in _adj2[_cur] if not _used2[e]]
                if not _nxt:
                    break
                _ei = _nxt[0]
            return _pts3

        for _n in [n for n, es in _adj2.items() if len(es) != 2]:
            for _ei in list(_adj2[_n]):
                if not _used2[_ei]:
                    _paths2.append(_walk2(_n, _ei))
        for _ei in range(len(_edges2)):
            if not _used2[_ei]:
                _paths2.append(_walk2(_edges2[_ei][0], _ei))
        _out = []
        for _p in _paths2:
            if len(_p) > 3:
                for _ in range(2):
                    _q = [_p[0]]
                    for _a, _b in zip(_p, _p[1:]):
                        _q.append((0.75 * _a[0] + 0.25 * _b[0],
                                   0.75 * _a[1] + 0.25 * _b[1]))
                        _q.append((0.25 * _a[0] + 0.75 * _b[0],
                                   0.25 * _a[1] + 0.75 * _b[1]))
                    _q.append(_p[-1])
                    _p = _q
            if len(_p) >= 2:
                _ls3 = LineString(_p)
                if _ls3.length > 0.5:
                    _out.append(_ls3)
        return _out

    _derived = _chaikin_smooth(_snap_lines(_dsegs, 1.5))

    # UPD-282: fecho dos aneis faltantes (circulos do Mestre no preview v6) —
    # costura de buffer 9 m SOMENTE onde a rede derivada nao tem linha a
    # <=4 m do ponto medio da costura; onde ja existe rua, nada entra.
    _net_u2 = unary_union(_derived) if _derived else Polygon()
    _seam_comps2 = list(_comps) + [ctx.buffer(45.0).difference(ctx.buffer(20.0))]
    _extra = []
    for _i in range(len(_seam_comps2)):
        for _j in range(_i + 1, len(_seam_comps2)):
            _ca, _cb = _seam_comps2[_i], _seam_comps2[_j]
            if _ca.distance(_cb) > 22.0:
                continue
            _inter = _ca.buffer(9.0).intersection(_cb.buffer(9.0))
            _parts = [g for g in (list(_inter.geoms) if hasattr(_inter, "geoms") else [_inter])
                      if g.geom_type == "Polygon" and g.area > 20.0]
            if not _parts:
                continue
            _lp = max(_parts, key=lambda g: g.area)
            _hull = list(_lp.convex_hull.exterior.coords)[:-1]
            if len(_hull) < 3:
                continue
            _diam, _pa, _pb = -1.0, None, None
            for _a in range(len(_hull)):
                for _b in range(_a + 1, len(_hull)):
                    _dd = math.hypot(_hull[_a][0] - _hull[_b][0],
                                     _hull[_a][1] - _hull[_b][1])
                    if _dd > _diam:
                        _diam, _pa, _pb = _dd, _hull[_a], _hull[_b]
            if _diam < 6.0:
                continue
            _ux, _uy = (_pb[0] - _pa[0]) / _diam, (_pb[1] - _pa[1]) / _diam
            _projs = [((p[0] - _pa[0]) * _ux + (p[1] - _pa[1]) * _uy, p) for p in _hull]
            _mn = min(p[0] for p in _projs)
            _mx = max(p[0] for p in _projs)
            _lo = [p[1] for p in _projs if p[0] < _mn + 2.0]
            _hi = [p[1] for p in _projs if p[0] > _mx - 2.0]
            _ea = (sum(p[0] for p in _lo) / len(_lo), sum(p[1] for p in _lo) / len(_lo))
            _eb = (sum(p[0] for p in _hi) / len(_hi), sum(p[1] for p in _hi) / len(_hi))
            from shapely.geometry import Point as _Pt2
            _mid2 = _Pt2((_ea[0] + _eb[0]) / 2, (_ea[1] + _eb[1]) / 2)
            if not _net_u2.is_empty and _net_u2.distance(_mid2) <= 4.0:
                continue
            _seam2 = LineString([_ea, _eb]).difference(lots_u)
            for _h in (list(_seam2.geoms) if hasattr(_seam2, "geoms") else [_seam2]):
                if _h.geom_type == "LineString" and _h.length > 2.0:
                    _extra.append(_h)
    if _extra:
        _derived = _extend_ends(_snap_lines(
            _clip_lines(_derived + _extra, _barrier=Polygon()), 2.0), 3.5)
        print(f"  [v7-costura] fechos_adicionados={len(_extra)}")
    print(f"  [v5] componentes={len(_comps)} pontos={len(_pts)} "
          f"ridges_aproveitados={len(_raw)} segmentos_derivados={len(_derived)}")
    # diagnostico por etapa/preview cru (UPD-280): onde a rede derivada se perde
    for _nm, _lns in (("raw", _raw), ("clip", _clip_lines(_raw)),
                      ("podado", _dsegs), ("derivado", _derived)):
        _cnt = sum(1 for _g in _lns
                   if _g.intersection(box(1600, 4200, 1650, 4320)).length > 1.0)
        print(f"  [v5-etapa] {_nm}: total={len(_lns)} no_corredor_leste={_cnt}")
    try:
        _S = 1000
        _im = Image.new("RGB", (_S, _S), (235, 235, 230))
        _dr = ImageDraw.Draw(_im)

        def _XY(x, y):
            return ((x - ox) / size * _S, _S - (y - oy) / size * _S)

        for _p in lots_ctx:
            if _p.geom_type == "Polygon":
                _dr.polygon([_XY(x, y) for x, y in _p.exterior.coords],
                            fill=(205, 210, 200), outline=(150, 155, 145))
        for _g in _raw:
            _dr.line([_XY(x, y) for x, y in _g.coords], fill=(200, 30, 30), width=1)
        for _g in _derived:
            _dr.line([_XY(x, y) for x, y in _g.coords], fill=(30, 60, 220), width=2)
        _im.save(os.path.join(odir, "preview_v5raw.png"))
    except Exception as _e:
        print("  [v5] preview cru falhou:", _e)
    clipped = _derived

    def _ends(lines):
        grau = Counter()
        for g in lines:
            cs = list(g.coords)
            grau[(round(cs[0][0]), round(cs[0][1]))] += 1
            grau[(round(cs[-1][0]), round(cs[-1][1]))] += 1
        return grau

    def _dead(grau):
        return [(x, y) for (x, y), v in grau.items() if v == 1
                and ox <= x <= ox + size and oy <= y <= oy + size]

    # grade de roteamento (1 m) sobre o contexto
    cell = 1.0
    x0, y0 = ox - margin, oy - margin
    nx = int((size + 2 * margin) / cell) + 1
    ny = nx

    def cell_of(x, y):
        return (min(max(int((x - x0) / cell), 0), nx - 1),
                min(max(int((y - y0) / cell), 0), ny - 1))

    def center_of(i, j):
        return (x0 + (i + 0.5) * cell, y0 + (j + 0.5) * cell)

    blocked_img = Image.new("L", (nx, ny), 0)
    bd = ImageDraw.Draw(blocked_img)
    lots_buf = lots_u.buffer(0.6)
    for p in (list(lots_buf.geoms) if hasattr(lots_buf, "geoms") else [lots_buf]):
        if p.geom_type == "Polygon" and not p.is_empty:
            bd.polygon([cell_of(x, y) for x, y in p.exterior.coords], fill=255)
    for p in _praca_polys:  # UPD-279: praca/parque bloqueia o roteamento (contorna)
        bd.polygon([cell_of(x, y) for x, y in p.exterior.coords], fill=255)
    blocked = blocked_img.load()

    target_img = Image.new("L", (nx, ny), 0)
    td = ImageDraw.Draw(target_img)
    for g in clipped:
        td.line([cell_of(x, y) for x, y in g.coords], fill=255, width=3)
    targets = set()
    tp = target_img.load()
    for j in range(ny):
        for i in range(nx):
            if tp[i, j]:
                targets.add((i, j))

    # UPD-277 (reprovacao do Mestre): custo de corredor — a rota prefere o MEIO
    # do corredor entre lotes e a proximidade das ruas existentes, em vez do
    # caminho mais curto atraves de espacos indefinidos (praca/parque futuros).
    import numpy as _np
    from scipy.ndimage import distance_transform_edt as _edt

    _occ = _np.zeros((ny, nx), dtype=bool)
    for _j in range(ny):
        for _i in range(nx):
            _occ[_j, _i] = bool(blocked[_i, _j])
    _d_lot = _edt(~_occ) * cell
    _st_img = Image.new("L", (nx, ny), 0)
    _sd = ImageDraw.Draw(_st_img)
    for g in clipped:
        _sd.line([cell_of(x, y) for x, y in g.coords], fill=255, width=1)
    _sm = _np.array(_st_img) > 0
    _d_st = _edt(~_sm) * cell
    _cost = 1.0 + 6.0 * _np.exp(-_d_lot / 3.0) + _np.maximum(0.0, _d_st - 6.0) * 0.3

    def _astar(start, forbidden=frozenset()):
        came = {start: None}
        gsc = {start: 0.0}
        pq = [(0.0, start)]
        best = None
        while pq:
            _f, cur = heapq.heappop(pq)
            if cur != start and cur in targets and cur not in forbidden:
                best = cur
                break
            if gsc[cur] > 400.0:
                continue
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                ni, nj = cur[0] + di, cur[1] + dj
                if not (0 <= ni < nx and 0 <= nj < ny):
                    continue
                if blocked[ni, nj] and (ni, nj) not in targets and cur != start:
                    continue
                step = cell * math.hypot(di, dj) * float(_cost[nj, ni])
                ng = gsc[cur] + step
                if ng > 420.0:
                    continue
                if (ni, nj) not in gsc or ng < gsc[(ni, nj)]:
                    gsc[(ni, nj)] = ng
                    came[(ni, nj)] = cur
                    heapq.heappush(pq, (ng, (ni, nj)))
        if best is None:
            return None
        path = [best]
        while came[path[-1]] is not None:
            path.append(came[path[-1]])
        return path[::-1]

    from shapely.ops import nearest_points

    connectors = []
    _failed_dead = set()
    lines_cur = list(clipped)
    for _iter in range(140):
        uni_now = unary_union(lines_cur)
        noded_now = [g for g in (list(uni_now.geoms) if hasattr(uni_now, "geoms") else [uni_now])
                     if g.geom_type == "LineString"]
        dead_now = _dead(_ends(noded_now))
        if not dead_now:
            break
        progress = False
        for (dx_, dy_) in dead_now:
            if (dx_, dy_) in _failed_dead:
                continue
            # celulas do segmento incidente (a propria rua nao e alvo valido)
            forb = set()
            for g in noded_now:
                cs = list(g.coords)
                if (round(cs[0][0]), round(cs[0][1])) == (dx_, dy_) or \
                   (round(cs[-1][0]), round(cs[-1][1])) == (dx_, dy_):
                    for t in range(int(g.length) + 1):
                        _pt = g.interpolate(t)
                        forb.add(cell_of(_pt.x, _pt.y))
            path = _astar(cell_of(dx_, dy_), frozenset(forb))
            if not path or len(path) < 2:
                print(f"  [reparo] sem rota p/ ponta {dx_},{dy_} path={None if not path else len(path)}")
                _failed_dead.add((dx_, dy_))
                continue
            pts = [center_of(i, j) for i, j in path]
            pts[0] = (float(dx_), float(dy_))
            # snap da ponta final SOBRE a rua mais proxima (senao vira ponta nova)
            snap = nearest_points(LineString(pts), uni_now)[1]
            pts[-1] = (float(snap.x), float(snap.y))
            if len(pts) < 2:
                print(f"  [reparo] ponta {dx_},{dy_} path degenerado len={len(path)}")
                _failed_dead.add((dx_, dy_))
                continue
            _raw = LineString(pts)
            ln = _raw.simplify(2.5) if _raw.length > 6.0 else _raw
            if ln.intersection(lots_u).length > 0.05 and _raw.intersection(lots_u).length <= 0.05:
                ln = _raw
            if ln.length < 0.005:
                print(f"  [reparo] ponta {dx_},{dy_} conector curto demais len={ln.length:.2f}")
                _failed_dead.add((dx_, dy_))
                continue
            connectors.append(ln)
            lines_cur.append(ln)
            for (ci, cj) in path:
                targets.add((ci, cj))
            print(f"  [reparo] conector {dx_},{dy_} -> {round(float(snap.x))},{round(float(snap.y))} len={ln.length:.1f}m")
            progress = True
            break
        if not progress:
            break

    final = clipped + connectors
    uni = unary_union(final)
    flines = [g for g in (list(uni.geoms) if hasattr(uni, "geoms") else [uni])
              if g.geom_type == "LineString"]
    grau_f = _ends(flines)
    dead_f = _dead(grau_f)
    faces_f = []
    for f in polygonize(uni):
        if rect.covers(f.centroid) and f.area > 80.0:
            faces_f.append(f)
    _allf = list(polygonize(uni))
    _derf = list(polygonize(unary_union(_derived))) if _derived else []
    print(f"  [faces] final polygonize={len(_allf)} "
          f"areas_top={[round(f.area, 1) for f in sorted(_allf, key=lambda f: -f.area)[:8]]} "
          f"| derivado polygonize={len(_derf)} "
          f"areas_top={[round(f.area, 1) for f in sorted(_derf, key=lambda f: -f.area)[:8]]}")
    rua_lote = 0.0
    rua_miolo = 0.0
    for g in flines:
        inside = g.intersection(lots_u)
        if not inside.is_empty:
            rua_lote += inside.length
        inside_er = g.intersection(lots_er)
        if not inside_er.is_empty:
            rua_miolo += inside_er.length

    # UPD-277/278: indefinidos classificados sobre a rede final (helper unico)
    indef_sorted = sorted(_classify(flines), key=lambda d: -d['area_m2'])
    _tiny_final = sum(1 for f in polygonize(uni)
                      if f.area < 25.0 and rect.buffer(10.0).covers(f.centroid))

    # preview do reparado
    S = 1000
    img = Image.new("RGB", (S, S), (235, 235, 230))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for p in lots_ctx:
        if p.geom_type == "Polygon":
            dr.polygon([XY(x, y) for x, y in p.exterior.coords],
                       fill=(205, 210, 200), outline=(150, 155, 145))
    for f in faces_f:
        dr.polygon([XY(x, y) for x, y in f.exterior.coords], outline=(30, 160, 60), width=3)
    for _d in indef_sorted:
        _p = _d["_poly"]
        # so contorno: o preenchimento taparia os lotes dentro dos furos do poligono
        dr.polygon([XY(x, y) for x, y in _p.exterior.coords],
                   outline=(230, 120, 20), width=4)
        for _hole in _p.interiors:
            dr.polygon([XY(x, y) for x, y in _hole.coords], outline=(230, 120, 20), width=2)
        if _p.covers(_p.representative_point()):
            _px, _py = XY(_p.representative_point().x, _p.representative_point().y)
            dr.ellipse([_px - 6, _py - 6, _px + 6, _py + 6], fill=(230, 120, 20))
    for g in flines:
        dr.line([XY(x, y) for x, y in g.coords], fill=(60, 60, 200), width=2)
    for (x, y) in dead_f:
        px, py = XY(x, y)
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(220, 30, 30))
    # legenda desenhada no print (UPD-282: o Mestre nao tinha como saber o
    # que cada cor significava — falha de apresentacao do CG999)
    dr.rectangle([8, S - 92, 580, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "AZUL = rua derivada (rede)", fill=(60, 60, 200))
    dr.text((16, S - 64), "VERDE = face de quarteirao fechada", fill=(30, 160, 60))
    dr.text((16, S - 44), "LARANJA = espaco indefinido classificado", fill=(230, 120, 20))
    dr.text((16, S - 24), "CINZA = lotes do canonico", fill=(120, 125, 115))
    img.save(os.path.join(odir, "preview_repaired.png"))

    rep = {
        "metodo_v6": "UPD-282: v6 (Voronoi 2m sem clip/poda/simplify) + costuras de buffer 9m so onde falta linha (fecho de aneis circulados pelo Mestre) + snap + Chaikin + fecho A*; preview com legenda",
        "segmentos_derivados_voronoi": len(_derived),
        "segmentos_apos_clip": len(clipped),
        "conectores_roteados": len(connectors),
        "pontas_mortas_apos_reparo": len(dead_f),
        "pontas": dead_f[:20],
        "faces_apos_reparo": len(faces_f),
        "areas_faces_m2": [round(f.area, 1) for f in sorted(faces_f, key=lambda f: -f.area)],
        "rua_dentro_de_lote_m_apos": round(rua_lote, 2),
        "rua_no_miolo_do_lote_m_apos": round(rua_miolo, 2),
        "espacos_indefinidos": [{k: v for k, v in d.items() if not k.startswith("_")}
                                for d in indef_sorted],
        "faces_miudas_menor25m2": _tiny_final,
    }
    gates = {
        "rua_no_miolo_do_lote_<=1m": rua_miolo <= 1.0,
        "pontas_mortas==0": len(dead_f) == 0,
        "faces_quarteirao>=1": len(faces_f) >= 1,
        "indefinidos_classificados": True,  # todos >=250 m2 listados com uso sugerido
        "faces_miudas<25m2==0": _tiny_final == 0,
        "praca_classificacao_informativa": True,  # bloqueio de praca no roteamento = etapa de desenho (1.4+)
        "pendentes_etapas_futuras": ["continuidade_de_altura_bordas (1.3)",
                                     "grade_maxima_rua (1.3/1.4)",
                                     "material_branco_acidental (1.12)",
                                     "travessia_becos_portas (1.13/1.14)"],
    }
    return rep, gates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--margin", type=float, default=40.0)
    ap.add_argument("--repair", action="store_true",
                    help="UPD-276: clip ruas pelos lotes + fecho roteado de pontas mortas + portoes")
    a = ap.parse_args()
    ox, oy = a.origin
    rect = box(ox, oy, ox + a.size, oy + a.size)
    ctx = rect.buffer(a.margin)

    d = json.load(open(CANON, encoding="utf-8"))
    malha = d["malha_urbana_citygen"]

    segs = []  # (LineString clipado no contexto, nome da rua)
    for r in malha.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) < 2:
                continue
            ls = LineString([(float(p[0]), float(p[1])) for p in tr])
            inter = ls.intersection(ctx)
            if inter.is_empty:
                continue
            parts = list(inter.geoms) if hasattr(inter, "geoms") else [inter]
            for p in parts:
                if p.geom_type == "LineString" and p.length > 0.5:
                    segs.append((p, r.get("nome", "")))

    noded = unary_union([s for s, _ in segs])
    lines = list(noded.geoms) if hasattr(noded, "geoms") else [noded]
    lines = [g for g in lines if g.geom_type == "LineString"]

    grau = Counter()
    for g in lines:
        cs = list(g.coords)
        grau[(round(cs[0][0]), round(cs[0][1]))] += 1
        grau[(round(cs[-1][0]), round(cs[-1][1]))] += 1
    nos = len(grau)
    juncoes = sum(1 for v in grau.values() if v >= 3)
    pontas = [(x, y) for (x, y), v in grau.items() if v == 1
              and ox <= x <= ox + a.size and oy <= y <= oy + a.size]

    faces = []
    for f in polygonize(unary_union(lines)):
        c = f.centroid
        if rect.covers(c) and f.area > 80.0:
            faces.append(f)

    lots = []
    for l in malha["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(rect):
            lots.append((l, p))
    tree = STRtree([p for _, p in lots])
    overlaps = 0
    for i, (_l, p) in enumerate(lots):
        for j in tree.query(p):
            if j > i and p.intersection(lots[j][1]).area > 1.0:
                overlaps += 1
    lots_u = unary_union([p for _, p in lots]) if lots else Polygon()
    rua_em_lote = 0.0
    for s, _n in segs:
        inside = s.intersection(lots_u)
        if not inside.is_empty:
            rua_em_lote += inside.length

    out = {
        "tile": {"origem": [ox, oy], "tamanho": a.size},
        "grafo": {
            "segmentos_nodeados": len(lines),
            "nos": nos,
            "juncoes_grau>=3": juncoes,
            "pontas_mortas_no_tile": len(pontas),
            "pontas": pontas[:40],
        },
        "faces_quarteirao": [
            {"area_m2": round(f.area, 1),
             "centroide": [round(f.centroid.x, 1), round(f.centroid.y, 1)]}
            for f in sorted(faces, key=lambda f: -f.area)
        ],
        "lotes_no_tile": len(lots),
        "lotes_sobrepostos_pares": overlaps,
        "rua_dentro_de_lote_m": round(rua_em_lote, 1),
        "tipos_lote": dict(Counter(l.get("tipo_lote", "?") for l, _ in lots)),
    }
    odir = os.path.join(ROOT, "temp_assets", "novo_level", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    if a.repair:
        out["reparo"], out["portoes"] = _repair(segs, malha, rect, ctx, ox, oy, a.size, a.margin, odir)
    with open(os.path.join(odir, "graph.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=2)

    # preview: lotes claros, ruas escuras, faces verdes, pontas vermelhas
    try:
        from PIL import Image, ImageDraw
        S = 1000
        img = Image.new("RGB", (S, S), (235, 235, 230))
        dr = ImageDraw.Draw(img)

        def XY(x, y):
            return ((x - ox) / a.size * S, S - (y - oy) / a.size * S)

        for _l, p in lots:
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=(205, 210, 200), outline=(150, 155, 145))
        for f in faces:
            dr.polygon([XY(x, y) for x, y in f.exterior.coords], outline=(30, 160, 60), width=3)
        for g in lines:
            dr.line([XY(x, y) for x, y in g.coords], fill=(60, 60, 60), width=2)
        for (x, y) in pontas:
            px, py = XY(x, y)
            dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(220, 30, 30))
        img.save(os.path.join(odir, "preview.png"))
    except Exception as e:
        print("preview falhou:", e)

    print(json.dumps(out, ensure_ascii=False, indent=2)[:1800])
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
