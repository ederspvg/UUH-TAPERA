#!/usr/bin/env python3
"""GF5: superficie de ruas/calcadas de UMA celula recortada pelos lotes (UPD-250).

Problema (print circulado do Mestre): as faixas retangulares do bake anterior
invadiam cantos de lote nos encontros diagonais. Aqui a superficie nasce de
buffers com pontas/juntas REDONDAS das linhas de centro do canonico, menos a
uniao dos poligonos dos lotes — invadir lote fica impossivel por construcao.

Uso: python tools/gen_gf5_ruas.py <cx> <cy>
Saida: data/gf5/cell_<cx>_<cy>/ruas.json
  {"asfalto": [[[x,y],[x,y],[x,y]], ...], "calcada": [...], "tracejado": [...],
   "guia": [...], "guia_amarela": [...]}
  triangulos em coords. da CIDADE (metros); tracejado = faixas 2x0,15 a cada
  6 m so em avenidas, filtradas pelo asfalto final. Guia (UPD-270, pedido do
  Mestre c/ referencias de meio-fio real): fita elevada por trecho ao longo
  das bordas do asfalto — triangulos [x,y,dy,nx,nup,nz] (dy = altura sobre o
  terreno amostrada no bake; faces outer/topo/inner com normal propria);
  amarela em avenidas, cinza nas demais; filtrada pelos lotes.
Larguras de desenho: Avenida 14 m / Estrada 10 m / Rua 9 m (+ calcada 2 m/lado);
onde a reserva real e menor, o recorte pelo lote vence (rua estreita, nunca invade).
"""
import json
import math
import os
import sys

from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import triangulate, unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")


def clip_rect(cx, cy, m=6.0):
    return box(cx * 50 - m, cy * 50 - m, (cx + 1) * 50 + m, (cy + 1) * 50 + m)


def tris_of(poly, cell_rect):
    """Triangula o poligono: Delaunay dos pontos da borda + grade interna de
    2 m (a uniao absorveria os pontos internos — por isso o conjunto vai
    direto ao triangulate, filtrado pelo centróide dentro do poligono)."""
    if poly.is_empty:
        return []
    if poly.geom_type == "MultiPolygon":
        out_m = []
        for g in poly.geoms:
            out_m += tris_of(g, cell_rect)
        return out_m
    if poly.geom_type != "Polygon":
        return []
    from shapely.geometry import Point

    pts = []
    for ring in [poly.exterior] + list(poly.interiors):
        dense = ring.segmentize(1.0)  # UPD-250: borda densa fecha os vaos da triangulacao
        pts += [(float(x), float(y)) for x, y in dense.coords]
    minx, miny, maxx, maxy = poly.bounds
    gx = minx + 0.75
    while gx < maxx:
        gy = miny + 0.75
        while gy < maxy:
            if poly.covers(Point(gx, gy)):
                pts.append((gx, gy))
            gy += 1.5
        gx += 1.5
    out = []
    for t in triangulate(MultiPoint(pts)):
        if poly.covers(t.centroid):
            xs, ys = t.exterior.xy
            coords = [(round(float(xs[i]), 3), round(float(ys[i]), 3)) for i in range(3)]
            out.append(coords)
    return out


def _chains(trechos):
    """Monta cadeias ordenadas dos trechos (pares que compartilham extremos).
    Retorna None se houver ramificacao (grau > 2) — o chamador cai p/ trecho a trecho."""
    edges = []
    adj = {}
    for tr in trechos:
        if len(tr) < 2:
            continue
        a = (float(tr[0][0]), float(tr[0][1]))
        b = (float(tr[1][0]), float(tr[1][1]))
        if a == b:
            continue
        i = len(edges)
        edges.append((a, b))
        adj.setdefault(a, []).append(i)
        adj.setdefault(b, []).append(i)
    if any(len(v) > 2 for v in adj.values()):
        return None
    used = [False] * len(edges)
    chains = []
    starts = [p for p, v in adj.items() if len(v) == 1]
    order = starts + [p for p in adj if p not in starts]
    for s in order:
        for ei in adj[s]:
            if used[ei]:
                continue
            a, b = edges[ei]
            used[ei] = True
            chain = [a, b] if s == a else [b, a]
            # estende p/ frente
            while True:
                nxt = None
                for ej in adj.get(chain[-1], []):
                    if not used[ej]:
                        nxt = ej
                        break
                if nxt is None:
                    break
                used[nxt] = True
                x, y = edges[nxt]
                chain.append(y if chain[-1] == x else x)
            chains.append(chain)
    return chains


def _chaikin(pts, iters=2, sharp_deg=45.0):
    """Chaikin PONDERADO (UPD-251 fix): cortes de 0,25 normais, mas 0,12 junto
    a vertice brusco (deflexao > sharp_deg) — raio apertado na curva brusca,
    SEM reinserir o vertice (reinsercao espetava as juncoes, print circulado)."""
    import math as _m

    def _is_sharp(p, a, b):
        v1 = (p[0] - a[0], p[1] - a[1])
        v2 = (b[0] - p[0], b[1] - p[1])
        n1 = _m.hypot(*v1)
        n2 = _m.hypot(*v2)
        if n1 < 1e-9 or n2 < 1e-9:
            return False
        cosang = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
        return _m.degrees(_m.acos(cosang)) > sharp_deg

    cur = list(pts)
    for _ in range(iters):
        sharp = [False] * len(cur)
        for i in range(1, len(cur) - 1):
            sharp[i] = _is_sharp(cur[i], cur[i - 1], cur[i + 1])
        out = [cur[0]]
        for i in range(len(cur) - 1):
            p, q = cur[i], cur[i + 1]
            f1 = 0.12 if sharp[i] else 0.25        # corte junto a Pi
            f2 = 0.88 if sharp[i + 1] else 0.75    # corte junto a Pi+1
            out.append((p[0] + f1 * (q[0] - p[0]), p[1] + f1 * (q[1] - p[1])))
            out.append((p[0] + f2 * (q[0] - p[0]), p[1] + f2 * (q[1] - p[1])))
        out.append(cur[-1])
        cur = out
    return cur


def _smooth_split(chain, junction_keys):
    """Suaviza sub-cadeias ENTRE juncoes (UPD-255): ancora os vertices de
    juncao e nunca corta caminho atraves deles (a calca no cruzamento)."""
    parts = []
    cur = [chain[0]]
    for i in range(1, len(chain)):
        cur.append(chain[i])
        if 0 < i < len(chain) - 1 and (round(chain[i][0]), round(chain[i][1])) in junction_keys:
            parts.append(cur)
            cur = [chain[i]]
    parts.append(cur)
    out = []
    for part in parts:
        sm = _chaikin(part) if len(part) >= 3 else part
        out += sm[1:] if out else sm
    return out


def _kit_tris(lines, rect, lots_er):
    """Kit de pecas da rua por trecho (UPD-271, pedido do Mestre): NAO e pintura
    no terreno — cada trecho vira pecas com perfil proprio sobre o perfil
    nivelado da via: laje de asfalto (topo + saias laterais de aterro), sarjeta
    (canaleta junto a guia), guia elevada — tudo com normais por face.
    Vertice topo do asfalto: [x,y,dy]; pecas laterais: [x,y,dy,nx,nup,nz]."""
    from shapely.geometry import Point

    def _godot(p3):
        return (p3[0], p3[2], p3[1])

    def _cross(a, b, c):
        bx, by, bz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        cx, cy, cz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        return (by * cz - bz * cy, bz * cx - bx * cz, bx * cy - by * cx)

    asf_o, sar_o, guia_o, guia_av_o = [], [], [], []
    rect_b = rect.buffer(0.6)

    _cur = [-1]  # linha corrente (p/ cull de cruzamento UPD-273)
    _inters = [[] for _ in lines]
    for _i in range(len(lines)):
        for _j in range(_i + 1, len(lines)):
            _x = lines[_i][0].intersection(lines[_j][0])
            if _x.is_empty:
                continue
            _pts = []
            if _x.geom_type == "Point":
                _pts = [_x]
            elif hasattr(_x, "geoms"):
                _pts = [g for g in _x.geoms if g.geom_type == "Point"]
            for _pt in _pts:
                _inters[_i].append((float(_pt.x), float(_pt.y), lines[_j][1] / 2.0))
                _inters[_j].append((float(_pt.x), float(_pt.y), lines[_i][1] / 2.0))

    def emit(outl, tri, desired, fmt6, cull_back, cull_cross=False):
        cen = ((tri[0][0] + tri[1][0] + tri[2][0]) / 3.0,
               (tri[0][1] + tri[1][1] + tri[2][1]) / 3.0)
        if not lots_er.is_empty and lots_er.covers(Point(cen)):
            return
        # UPD-273/274: guia/sarjeta NAO atravessa outra via — a peca sai perto
        # de um PONTO DE INTERSECCAO real com outra linha (dentro da caixa do
        # cruzamento ao longo desta via). Intersecao por distancia a linha
        # apagava guias de ruas paralelas proximas (medido: 31,85/31,86 zeradas).
        if cull_cross:
            _p = Point(cen)
            for (_ix, _iy, _oh) in _inters[_cur[0]]:
                if (_p.x - _ix) ** 2 + (_p.y - _iy) ** 2 < (_oh + 0.45) ** 2:
                    return
        ga, gb, gc = _godot(tri[0]), _godot(tri[1]), _godot(tri[2])
        nv = _cross(ga, gb, gc)
        ln_n = math.sqrt(nv[0] ** 2 + nv[1] ** 2 + nv[2] ** 2) or 1.0
        nv = (nv[0] / ln_n, nv[1] / ln_n, nv[2] / ln_n)
        # desired em coords Godot (x, up, z)
        dot = nv[0] * desired[0] + nv[1] * desired[1] + nv[2] * desired[2]
        n_out = nv if dot > 0 else (-nv[0], -nv[1], -nv[2])
        # Godot: frente visivel = lado oposto ao produto vetorial (CW)
        if cull_back and (nv[0] * n_out[0] + nv[1] * n_out[1] + nv[2] * n_out[2]) > 0:
            tri = (tri[0], tri[2], tri[1])
        if fmt6:
            outl.append([[round(v[0], 3), round(v[1], 3), round(v[2], 3),
                          round(n_out[0], 4), round(n_out[1], 4), round(n_out[2], 4)]
                         for v in tri])
        else:
            outl.append([[round(v[0], 3), round(v[1], 3), round(v[2], 3)] for v in tri])

    def quad(outl, p00, p10, p11, p01, desired, fmt6, cull_back, cull_cross=False):
        emit(outl, (p00, p10, p11), desired, fmt6, cull_back, cull_cross)
        emit(outl, (p00, p11, p01), desired, fmt6, cull_back, cull_cross)

    for li, (ln0, larg) in enumerate(lines):
        _cur[0] = li
        half = larg / 2.0
        jit = (li % 5) * 0.004
        part_all = ln0.intersection(rect_b)
        if part_all.is_empty:
            continue
        segs = list(part_all.geoms) if hasattr(part_all, "geoms") else [part_all]
        for g in segs:
            if g.geom_type != "LineString" or g.length < 1.0:
                continue
            dense = g.segmentize(2.0)
            pts = [(float(x), float(y)) for x, y in dense.coords]
            if len(pts) < 2:
                continue
            stations = []
            for i, p in enumerate(pts):
                pa = pts[max(i - 1, 0)]
                pb = pts[min(i + 1, len(pts) - 1)]
                dx, dy = pb[0] - pa[0], pb[1] - pa[1]
                n = math.hypot(dx, dy) or 1.0
                dx, dy = dx / n, dy / n
                stations.append((p, (-dy, dx)))

            def P(i, dist, dyv):
                (p, nor) = stations[i]
                return (p[0] + nor[0] * dist, p[1] + nor[1] * dist, dyv + jit)

            for i in range(len(stations) - 1):
                nor = stations[i][1]
                # --- laje de asfalto: topo (half-0,45) + saias de aterro dos dois lados
                w = half - 0.45
                quad(asf_o, P(i, -w, 0.05), P(i, w, 0.05), P(i + 1, w, 0.05), P(i + 1, -w, 0.05),
                     (0.0, 1.0, 0.0), False, True)
                quad(asf_o, P(i, -w, 0.05), P(i + 1, -w, 0.05), P(i + 1, -w, -1.0), P(i, -w, -1.0),
                     (-nor[0], 0.0, -nor[1]), True, True)   # saia do lado -nor
                quad(asf_o, P(i, w, 0.05), P(i, w, -1.0), P(i + 1, w, -1.0), P(i + 1, w, 0.05),
                     (nor[0], 0.0, nor[1]), True, True)    # saia do lado +nor
                # --- sarjeta + guia por lado
                for s in (1.0, -1.0):
                    prof = [(half - 0.48, 0.055), (half - 0.02, 0.075),
                            (half - 0.02, 0.20), (half + 0.28, 0.20), (half + 0.28, 0.10)]
                    des = [( -nor[0] * s * 0.35, 1.0, -nor[1] * s * 0.35),
                           (-nor[0] * s, 0.0, -nor[1] * s),
                           (0.0, 1.0, 0.0),
                           (nor[0] * s, 0.0, nor[1] * s)]
                    dests = [sar_o, guia_o if larg < 14.0 else guia_av_o,
                             guia_o if larg < 14.0 else guia_av_o,
                             guia_o if larg < 14.0 else guia_av_o]
                    for f in range(4):
                        q = [P(i, s * prof[f][0], prof[f][1]), P(i + 1, s * prof[f][0], prof[f][1]),
                             P(i + 1, s * prof[f + 1][0], prof[f + 1][1]), P(i, s * prof[f + 1][0], prof[f + 1][1])]
                        d = des[f]
                        ln_d = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
                        quad(dests[f], q[0], q[1], q[2], q[3],
                             (d[0] / ln_d, d[1] / ln_d, d[2] / ln_d), True, False, True)
    return asf_o, sar_o, guia_o, guia_av_o


def main():
    cx, cy = int(sys.argv[1]), int(sys.argv[2])
    d = json.load(open(CANON, encoding="utf-8"))
    malha = d["malha_urbana_citygen"]
    rect = clip_rect(cx, cy)
    lots = []
    for l in malha["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(rect):
            lots.append(p)
    lots_u = unary_union(lots) if lots else Polygon()
    # UPD-254 (poda GF5, decisao do Mestre): grau global dos extremos dos trechos
    # (chave arredondada 1 m) — ponta solta = rua que termina sem conectar.
    from collections import Counter as _Counter
    _grau = _Counter()
    for _r in malha.get("ruas", []):
        for _tr in _r.get("trechos", []):
            if len(_tr) < 2:
                continue
            for _p in (_tr[0], _tr[1]):
                _grau[(round(float(_p[0])), round(float(_p[1])))] += 1

    # UPD-255: vertices de juncao = extremos usados por >=2 ruas (ancoras da suavizacao)
    _uso = {}
    for _ri, _r in enumerate(malha.get("ruas", [])):
        for _tr in _r.get("trechos", []):
            if len(_tr) < 2:
                continue
            for _p in (_tr[0], _tr[1]):
                _uso.setdefault((round(float(_p[0])), round(float(_p[1]))), set()).add(_ri)
    _junction_keys = {k for k, v in _uso.items() if len(v) >= 2}

    def _poda(chain, limiar):
        """Corta pontas terminais (grau global 1) cujo segmento terminal esta
        a mais do limiar por classe (Rua 12/Estrada 15/Avenida 30 m — recuo
        legitimo medido no canonico, UPD-256) de qualquer lote: rua
        que nao chega em lote nao serve a ninguem (ponta morta). O limiar e
        sobre o SEGMENTO, nao a ponta — rua de frente pode ter a ponta a
        30 m do lote e o meio colado nele (UPD-256)."""
        ch = list(chain)
        cortou = 0
        for _ in range(2):  # [0]=tras, [1]=frente, uma passada cada, em loop interno
            while len(ch) >= 2:
                end = ch[0] if _ == 0 else ch[-1]
                if _grau.get((round(end[0]), round(end[1])), 0) != 1:
                    break
                viz = ch[1] if _ == 0 else ch[-2]
                seg = LineString([end, viz])
                if lots and min(seg.distance(p) for p in lots) <= limiar:
                    break
                ch = ch[1:] if _ == 0 else ch[:-1]
                cortou += 1
        return ch, cortou

    asf_bufs, wide_bufs, avenidas = [], [], []
    curb_lines = []  # UPD-270: (linha suavizada, largura) p/ gerar as guias
    n_podas = [0]
    ctx = clip_rect(cx, cy, 30.0)  # contexto p/ suavizar antes de recortar na celula
    for rua in malha.get("ruas", []):
        nome = rua.get("nome", "")
        larg = 14.0 if nome.startswith(("Avenida", "Av.")) else (10.0 if nome.startswith("Estrada") else 9.0)
        chains = _chains(rua.get("trechos", []))
        lines = []
        if chains:
            for ch0 in chains:
                _thr_poda = 30.0 if larg >= 14.0 else (15.0 if larg >= 10.0 else 12.0)
                ch, cortou = _poda(ch0, _thr_poda)
                if len(ch) < 2:
                    continue
                if cortou and LineString(ch).intersects(ctx):
                    n_podas[0] += cortou
                ln = LineString(ch).intersection(ctx)
                if ln.is_empty:
                    continue
                parts = list(ln.geoms) if hasattr(ln, "geoms") else [ln]
                for part in parts:
                    if part.geom_type == "LineString" and len(part.coords) >= 2:
                        lines.append(LineString(_smooth_split(list(part.coords), _junction_keys)))
        else:  # ramificação: trecho a trecho (comportamento anterior)
            for tr in rua.get("trechos", []):
                if len(tr) >= 2:
                    lines.append(LineString(tr))
        for ln in lines:
            if not ln.intersects(rect):
                continue
            asf_bufs.append(ln.buffer(larg / 2.0, cap_style=1, join_style=1))
            wide_bufs.append(ln.buffer(larg / 2.0 + 2.0, cap_style=1, join_style=1))
            curb_lines.append((ln, larg))
            if larg >= 14.0:
                avenidas.append(ln)
    asf = unary_union(asf_bufs).intersection(rect).difference(lots_u) if asf_bufs else Polygon()
    wide = unary_union(wide_bufs).intersection(rect).difference(lots_u) if wide_bufs else Polygon()
    # calcada = anel entre o buffer total e o buffer do asfalto (desenho), sem lotes
    asf_design = unary_union(asf_bufs).intersection(rect) if asf_bufs else Polygon()
    calc = wide.difference(asf_design)

    out = {"asfalto": [], "calcada": [], "tracejado": [], "sarjeta": [], "lote_chao": []}
    # UPD-271: asfalto/sarjeta/guia nascem do KIT DE PECAS por trecho (nao mais
    # o poligono bufferizado "pintado"); calcada segue o anel buffer-lotes.
    lots_er = lots_u.buffer(-0.4) if not lots_u.is_empty else lots_u
    out["asfalto"], out["sarjeta"], out["guia"], out["guia_amarela"] = _kit_tris(curb_lines, rect, lots_er)
    for poly in (calc.geoms if hasattr(calc, "geoms") else [calc]):
        out["calcada"] += tris_of(poly, rect)
    # lote_chao: placa do piso do terreo no formato de cada lote (UPD-271)
    for lp in lots:
        clipped = lp.intersection(rect)
        if clipped.is_empty:
            continue
        for tri in tris_of(clipped, rect):
            out["lote_chao"].append([[p[0], p[1], 0.015, 0.0, 1.0, 0.0] for p in tri])
    # tracejado: dashes filtrados pelo asfalto final
    for seg in avenidas:
        s = seg.intersection(rect)
        if s.is_empty or s.length < 4:
            continue
        segs = list(s.geoms) if hasattr(s, "geoms") else [s]
        for g in segs:
            if g.geom_type != "LineString":
                continue
            L = g.length
            t = 1.0
            while t + 2.0 <= L:
                p0 = g.interpolate(t)
                p1 = g.interpolate(t + 2.0)
                from shapely.geometry import Point  # noqa
                mid = g.interpolate(t + 1.0)
                if asf.covers(mid):
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    n = math.hypot(dx, dy) or 1.0
                    px, py = -dy / n * 0.075, dx / n * 0.075
                    q = [(p0.x + px, p0.y + py), (p0.x - px, p0.y - py), (p1.x - px, p1.y - py), (p1.x + px, p1.y + py)]
                    out["tracejado"] += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
                t += 6.0
    out_j = {k: [[list(p) for p in tri] for tri in v] for k, v in out.items()}
    odir = os.path.join(ROOT, "data", "gf5", f"cell_{cx:02d}_{cy:02d}")
    os.makedirs(odir, exist_ok=True)
    with open(os.path.join(odir, "ruas.json"), "w", encoding="utf-8") as f:
        json.dump(out_j, f)
    print(f"RUAS {cx},{cy} asfalto={len(out['asfalto'])} calcada={len(out['calcada'])} tracejado={len(out['tracejado'])} sarjeta={len(out['sarjeta'])} lote_chao={len(out['lote_chao'])} guia={len(out['guia'])} guia_av={len(out['guia_amarela'])} tris podas={n_podas[0]}")


if __name__ == "__main__":
    main()
