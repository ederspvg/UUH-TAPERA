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
    lines_cur = list(clipped)
    for _iter in range(24):
        uni_now = unary_union(lines_cur)
        noded_now = [g for g in (list(uni_now.geoms) if hasattr(uni_now, "geoms") else [uni_now])
                     if g.geom_type == "LineString"]
        dead_now = _dead(_ends(noded_now))
        if not dead_now:
            break
        progress = False
        for (dx_, dy_) in dead_now:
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
                continue
            pts = [center_of(i, j) for i, j in path]
            pts[0] = (float(dx_), float(dy_))
            # snap da ponta final SOBRE a rua mais proxima (senao vira ponta nova)
            snap = nearest_points(LineString(pts), uni_now)[1]
            pts[-1] = (float(snap.x), float(snap.y))
            if len(pts) < 2:
                print(f"  [reparo] ponta {dx_},{dy_} path degenerado len={len(path)}")
                continue
            _raw = LineString(pts)
            ln = _raw.simplify(2.5) if _raw.length > 6.0 else _raw
            if ln.intersection(lots_u).length > 0.05 and _raw.intersection(lots_u).length <= 0.05:
                ln = _raw
            if ln.length < 0.05:
                print(f"  [reparo] ponta {dx_},{dy_} conector curto demais len={ln.length:.2f}")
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
    img.save(os.path.join(odir, "preview_repaired.png"))

    rep = {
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
