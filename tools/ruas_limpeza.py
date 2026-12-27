#!/usr/bin/env python3
"""Limpeza cirurgica da rede de ruas (UPD-256, cirurgia aprovada pelo Mestre).

Quatro correcoes na fonte (stage 8 do citygen) / no canonico atual:
0. DEDUP (UPD-259): trecho repetido (mesmos extremos, qualquer ordem/rua)
   fica so na primeira rua — duplicata empilha grau e esconde ponta morta.
1. CLIP: cada trecho e recortado pela uniao dos poligonos dos lotes — rua
   nunca atravessa lote (os trechos de ligacao do citygen cortavam quarteiroes).
2. PODA: pontas terminais (grau 1 na rede) cujo SEGMENTO inteiro esta longe
   de qualquer lote (limiar por classe: meia-largura + calcada + folga) sao
   removidas em cascata — rua que nao chega em lote nao serve a ninguem.
   (O limiar e sobre o segmento, nao a ponta: rua de frente corre a ~7 m do
   lote no eixo, mas a ponta pode estar a 30 m — UPD-256 pos-auditoria.)
3. FECHO (UPD-258): ponta terminal a <=80 m de outra rua, com o caminho
   livre de lotes e tecido urbano no meio, RECEBE um trecho de ligacao ate
   a rua vizinha — fragmento morto perto de rua vira fecho de quarteirao
   (pedido do Mestre no print do HTML). Lacuna <1 m e so encoste de vertice:
   a ponta e movida p/ o ponto de contato (snap), sem trecho novo. Se o
   fecho reto cruzaria lote, um A* contorna os lotes ate a vizinha
   (fecho_roteados, UPD-259). Ponta em "grampo" (grau 2 voltando na mesma
   direcao — par de trechos sobrepostos) tambem e terminal (UPD-259);
   lacuna de quarteirao ate 160 m so entra roteada.
Lotes NUNCA sao tocados (geometria/enderecos intactos).
"""
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree


def _segs_of(rua):
    out = []
    for tr in rua.get("trechos", []):
        if len(tr) >= 2:
            a, b = tr[0], tr[1]
            if (float(a[0]), float(a[1])) != (float(b[0]), float(b[1])):
                out.append(((float(a[0]), float(a[1])), (float(b[0]), float(b[1]))))
    return out


def limpar_trechos(ruas, lot_polys, clip_tol_m=0.0, poda_dist_m=8.0, fecho_max_m=80.0):
    """ruas: [{nome, trechos, comprimento_m}] (trechos = pares de pontos).
    lot_polys: lista de shapely Polygon. Retorna (ruas_limpas, stats)."""
    lots_u = unary_union(lot_polys) if lot_polys else Polygon()
    tree = STRtree(lot_polys) if lot_polys else None

    def limiar_classe(nome):
        # Distancia eixo->lote medida no canonico (UPD-256): rua de frente
        # corre a ~6,9 m (mediana), avenida a ~28 m (recuo tipico do corredor
        # estrutural). Limiar = alem do padrao legitimo de cada classe: so
        # poda ponta em VOID (sem lote nenhum por perto), nunca recuo normal.
        if nome.startswith(("Avenida", "Av.")):
            return 30.0
        if nome.startswith("Estrada"):
            return 15.0
        return 12.0

    def seg_perto_de_lote(a, b, dist):
        """True se o SEGMENTO (nao so a ponta) passa a <=dist de algum lote."""
        if tree is None:
            return False
        seg = LineString([a, b])
        return any(seg.distance(lot_polys[i]) <= dist for i in tree.query(seg.buffer(dist)))

    stats = {"trechos_antes": 0, "trechos_depois_clip": 0, "podas": 0, "ruas_perdidas": 0,
             "fechos": 0, "snaps": 0, "fechos_roteados": 0, "dedup": 0, "spurs": 0, "contorno": 0, "frente": 0}
    # 1) clip pelo INTERIOR erodido (0,3 m): rua de frente corre colada na
    #    borda do lote — dentro da margem e frente legitima, nao travessia.
    #    (Clip pelo poligono cru brigava com o fecho rente a borda a cada
    #    reexecucao — oscilacao de micro-trechos, UPD-259.)
    lots_clip = lots_u.buffer(-0.3) if lot_polys else Polygon()
    clipped = []
    _vistos_seg = set()
    for rua in ruas:
        segs = _segs_of(rua)
        stats["trechos_antes"] += len(segs)
        # 0) DEDUP: mesmo par de extremos (qualquer ordem) fica na 1a rua
        segs_dedup = []
        for a, b in segs:
            ka = (round(a[0], 1), round(a[1], 1))
            kb = (round(b[0], 1), round(b[1], 1))
            kk = (ka, kb) if ka <= kb else (kb, ka)
            if kk in _vistos_seg:
                stats["dedup"] += 1
                continue
            _vistos_seg.add(kk)
            segs_dedup.append((a, b))
        segs = segs_dedup
        novos = []
        for a, b in segs:
            diff = LineString([a, b]).difference(lots_clip)
            geoms = list(diff.geoms) if hasattr(diff, "geoms") else [diff]
            for g in geoms:
                if g.geom_type != "LineString" or g.length < 0.5:
                    continue
                cs = list(g.coords)
                for i in range(len(cs) - 1):
                    novos.append((cs[i], cs[i + 1]))
        stats["trechos_depois_clip"] += len(novos)
        clipped.append((rua.get("nome", ""), novos))
    # 2) poda de pontas mortas (cascata sobre a rede inteira)
    def key(p):
        return (round(p[0]), round(p[1]))

    alive = [True] * sum(len(s) for _, s in clipped)
    flat = []  # (rua_idx, a, b)
    for ri, (_n, segs) in enumerate(clipped):
        for a, b in segs:
            flat.append((ri, a, b))
    # Ponta encostada em OUTRA rua ja esta ligada (extremo de fecho/logo de
    # reexecucao do canonico limpo): a poda nunca come o que ja toca rua.
    _pod_lines = [LineString([a, b]) for _ri, a, b in flat]
    _seg_tree_poda = STRtree(_pod_lines) if flat else None
    _flats = [(ri, a, b) for ri, a, b in flat]
    _cache_toca = {}

    def _toca_outra(end, ri):
        if _seg_tree_poda is None:
            return False
        kk = (ri, round(end[0]), round(end[1]))
        if kk in _cache_toca:
            return _cache_toca[kk]
        from shapely.geometry import Point as _PtP
        ptp = _PtP(end)
        r = any(_flats[t][0] != ri and ptp.distance(_pod_lines[t]) <= 0.1
                for t in _seg_tree_poda.query(ptp.buffer(0.1)))
        _cache_toca[kk] = r
        return r
    changed = True
    while changed:
        changed = False
        deg = {}
        for i, (_ri, a, b) in enumerate(flat):
            if not alive[i]:
                continue
            deg[key(a)] = deg.get(key(a), 0) + 1
            deg[key(b)] = deg.get(key(b), 0) + 1
        for i, (_ri, a, b) in enumerate(flat):
            if not alive[i]:
                continue
            for end in (a, b):
                nome_rua = clipped[_ri][0]
                if deg.get(key(end), 0) == 1 and not _toca_outra(end, _ri) and not seg_perto_de_lote(a, b, limiar_classe(nome_rua)):
                    alive[i] = False
                    stats["podas"] += 1
                    changed = True
                    break
    # 2b) SPUR de overshoot (UPD-259): web curta (<=25 m) alem de uma juncao,
    #     na direcao de um braco da juncao, e resto de traco duplicado que
    #     passou do cruzamento — poda, nao fecho (fechar aqui so loopa 15 m).
    if True:
        _inc0 = {}
        for _i0, (_r0, _a0, _b0) in enumerate(flat):
            if not alive[_i0]:
                continue
            _inc0.setdefault(key(_a0), []).append((_i0, _a0, _b0))
            _inc0.setdefault(key(_b0), []).append((_i0, _b0, _a0))

        def _dirs(inc):
            out = []
            for _ii, _ee, _oo in inc:
                vx, vy = _oo[0] - _ee[0], _oo[1] - _ee[1]
                nn = (vx * vx + vy * vy) ** 0.5
                if nn > 0:
                    out.append((vx / nn, vy / nn))
            return out

        def _spread_min_dot(dirs):
            if len(dirs) < 2:
                return 1.0
            return min(dirs[i][0] * dirs[j][0] + dirs[i][1] * dirs[j][1]
                       for i in range(len(dirs)) for j in range(i + 1, len(dirs)))

        for _kk, _inc in list(_inc0.items()):
            if _spread_min_dot(_dirs(_inc)) <= 0.819:
                continue  # juncao de verdade (direcoes se espalham)
            _roots = {(_oo[0], _oo[1]) for _ii, _ee, _oo in _inc}
            _root_keys = {key(_r) for _r in _roots}
            if len(_root_keys) != 1:
                continue
            _rk = next(iter(_root_keys))
            _lens = [( (_oo[0] - _ee[0]) ** 2 + (_oo[1] - _ee[1]) ** 2 ) ** 0.5 for _ii, _ee, _oo in _inc]
            if max(_lens) > 25.0:
                continue
            _inc_root = _inc0.get(_rk, [])
            _dirs_root = _dirs([x for x in _inc_root if x[0] not in {y[0] for y in _inc}])
            if len(_dirs_root) < 1 or _spread_min_dot(_dirs(_inc_root)) > 0.819:
                continue  # raiz nao e juncao (direcoes nao se espalham)
            _tip = _inc[0][1]
            _root_pt = _inc[0][2]
            _vd = (_tip[0] - _root_pt[0], _tip[1] - _root_pt[1])
            _nd = (_vd[0] ** 2 + _vd[1] ** 2) ** 0.5
            if _nd == 0:
                continue
            _vd = (_vd[0] / _nd, _vd[1] / _nd)
            _alinhou = any(_vd[0] * d[0] + _vd[1] * d[1] > 0.5 for d in _dirs_root)
            if not _alinhou and _seg_tree_poda is not None:
                # segmento passante pela raiz sem vertice nela (Mata Atl.)
                from shapely.geometry import Point as _PtS
                _pr = _PtS(_root_pt)
                _inc_set = {y[0] for y in _inc}
                for _t in _seg_tree_poda.query(_pr.buffer(1.0)):
                    if _t in _inc_set or not alive[_t]:
                        continue
                    _ln = _pod_lines[_t]
                    if _pr.distance(_ln) > 1.0:
                        continue
                    _c0, _c1 = list(_ln.coords)[0], list(_ln.coords)[-1]
                    _dx, _dy = _c1[0] - _c0[0], _c1[1] - _c0[1]
                    _nn = (_dx * _dx + _dy * _dy) ** 0.5
                    if _nn > 0 and abs(_vd[0] * _dx / _nn + _vd[1] * _dy / _nn) > 0.5:
                        _alinhou = True
                        break
            if not _alinhou:
                continue
            for _ii, _ee, _oo in _inc:
                if alive[_ii]:
                    alive[_ii] = False
                    stats["spurs"] = stats.get("spurs", 0) + 1

    # 3) FECHO de pontas near outra rua (UPD-258): fragmento perto de rua
    #    vizinha liga nela e fecha o quarteirao, em vez de morrer no meio do loteamento.
    if fecho_max_m and fecho_max_m > 0:
        from shapely.geometry import Point as _Pt2
        lots_erod = lots_u.buffer(-0.3) if lot_polys else Polygon()
        seg_lines = [LineString([a, b]) if alive[i] else LineString([(0, 0), (0, 0)])
                     for i, (_ri, a, b) in enumerate(flat)]
        seg_tree = STRtree([ln for i, ln in enumerate(seg_lines) if alive[i]])
        alive_idx = [i for i in range(len(flat)) if alive[i]]
        pos_of = {idx: k for k, idx in enumerate(alive_idx)}

        def _deg():
            dg = {}
            for i in alive_idx:
                _ri, a, b = flat[i]
                dg[key(a)] = dg.get(key(a), 0) + 1
                dg[key(b)] = dg.get(key(b), 0) + 1
            return dg

        deg_f = _deg()
        # Terminal GEOMETRICO (UPD-259): vertice onde todos os trechos
        # incidentes saem na mesma direcao (espalhamento <35°) — ponta de
        # web de tracos duplicados/par sobreposto, invisivel ao grau-1.
        _incid = {}
        for i in alive_idx:
            _ri, a, b = flat[i]
            _incid.setdefault(key(a), []).append((i, a, b))
            _incid.setdefault(key(b), []).append((i, b, a))
        terminais = []  # (seg_idx, ponta, incidentes_no_vertice)
        for kk, _inc in _incid.items():
            if _spread_min_dot(_dirs(_inc)) > 0.819:
                terminais.append((_inc[0][0], _inc[0][1], tuple(x[0] for x in _inc)))
        novos = []
        bloqueados = []
        for i, end, _incidentes in terminais:
            ri, a, b = flat[i]
            pt = _Pt2(end)
            # candidatos: segmento mais proximo de cada rua (ate 4), em ordem —
            # se a vizinha mais perto esta bloqueada, tenta a proxima (UPD-259)
            _cand = []
            _por_rua = {}
            # ruas da propria web (incidentes + anel de 1 salto por vertice
            # compartilhado): fechar em traco paralelo da mesma web so loopa
            _excl_ruas = {flat[ii][0] for ii in _incidentes}
            for ii in _incidentes:
                for _ep in flat[ii][1:]:
                    for _sx, _se, _so in _incid.get(key(_ep), []):
                        _excl_ruas.add(flat[_sx][0])
            for k in seg_tree.query(pt.buffer(max(fecho_max_m, 160.0))):
                j = alive_idx[k]
                if j in _incidentes or flat[j][0] in _excl_ruas:
                    continue
                ln = seg_lines[j]
                dist = pt.distance(ln)
                _rj = flat[j][0]
                if _rj not in _por_rua or dist < _por_rua[_rj][0]:
                    _por_rua[_rj] = (dist, j, ln.interpolate(ln.project(pt)))
            _cand = sorted(_por_rua.values())[:4]
            _feito = False
            for dist, _j, proj_pt in _cand:
                if proj_pt is None or dist <= 0.05:
                    _feito = True  # ja toca a vizinha (geometricamente ligada)
                    break
                proj = (float(proj_pt.x), float(proj_pt.y))
                if dist > fecho_max_m:
                    if dist <= 160.0:
                        bloqueados.append((i, end, proj, dist, _j))
                    continue
                if dist < 1.0:
                    # snap: encosta de vertice — move a(s) ponta(s) p/ o contato
                    _ok_snap = True
                    for ii in _incidentes:
                        _ri2, _a2, _b2 = flat[ii]
                        _ns = LineString([proj, _b2]) if end == _a2 else LineString([_a2, proj])
                        if lot_polys and not lots_erod.is_empty and _ns.intersection(lots_erod).length > 0.5:
                            _ok_snap = False
                            break
                    if not _ok_snap:
                        continue
                    for ii in _incidentes:
                        _ri2, _a2, _b2 = flat[ii]
                        flat[ii] = (_ri2, proj, _b2) if end == _a2 else (_ri2, _a2, proj)
                    stats["snaps"] += 1
                    _feito = True
                    break
                conn = LineString([end, proj])
                bloq = False
                if lot_polys and not lots_erod.is_empty and conn.intersection(lots_erod).length > 0.5:
                    bloq = True
                mid = _Pt2((end[0] + proj[0]) / 2.0, (end[1] + proj[1]) / 2.0)
                if not bloq and tree is not None and not any(mid.distance(lot_polys[t]) <= 25.0
                                                            for t in tree.query(mid.buffer(25.0))):
                    bloq = True
                if bloq:
                    bloqueados.append((i, end, proj, dist, _j))
                    continue
                novos.append((ri, end, proj))
                stats["fechos"] += 1
                _feito = True
                break

        # 3b) FECHO ROTEADO (UPD-259): p/ ponta cujo fecho reto cruzaria lote,
        #     roda A* contornando os lotes ate a rua vizinha mais proxima.
        if bloqueados and lot_polys:
            import heapq
            import math as _math
            import numpy as _np
            from shapely import contains_xy as _contains_xy
            from shapely.geometry import box as _box
            erod_lots = [p.buffer(-0.3) for p in lot_polys]
            erod_tree = STRtree(erod_lots)

            def _seg_limpo(pa, pb, tol=0.4):
                ln = LineString([pa, pb])
                tot = 0.0
                for t in erod_tree.query(ln.buffer(1.0)):
                    inter = ln.intersection(erod_lots[t])
                    if not inter.is_empty:
                        tot += inter.length
                        if tot > tol:
                            return False
                return True

            def _rota_astar(origem, destino, alvo_j):
                _c = list(seg_lines[alvo_j].coords)
                bb = [origem, destino, tuple(_c[0]), tuple(_c[-1])]
                _margem = 120.0 + 0.75 * _math.hypot(destino[0] - origem[0], destino[1] - origem[1])
                minx = min(p[0] for p in bb) - _margem
                miny = min(p[1] for p in bb) - _margem
                maxx = max(p[0] for p in bb) + _margem
                maxy = max(p[1] for p in bb) + _margem
                res = 2.5
                nx = int((maxx - minx) / res) + 1
                ny = int((maxy - miny) / res) + 1
                xs = minx + _np.arange(nx) * res
                ys = miny + _np.arange(ny) * res
                blocked = _np.zeros((ny, nx), dtype=bool)
                for t in erod_tree.query(_box(minx, miny, maxx, maxy)):
                    lb = erod_lots[t].bounds
                    ix0 = max(0, int((lb[0] - minx) / res))
                    ix1 = min(nx - 1, int((lb[2] - minx) / res) + 1)
                    iy0 = max(0, int((lb[1] - miny) / res))
                    iy1 = min(ny - 1, int((lb[3] - miny) / res) + 1)
                    if ix1 < ix0 or iy1 < iy0:
                        continue
                    XX, YY = _np.meshgrid(xs[ix0:ix1 + 1], ys[iy0:iy1 + 1])
                    blocked[iy0:iy1 + 1, ix0:ix1 + 1] |= _contains_xy(erod_lots[t], XX, YY)

                def idx(pt):
                    return (min(max(int(round((pt[0] - minx) / res)), 0), nx - 1),
                            min(max(int(round((pt[1] - miny) / res)), 0), ny - 1))

                sx, sy = idx(origem)
                gx, gy = idx(destino)
                blocked[sy, sx] = False
                blocked[gy, gx] = False
                goal = (gx, gy)
                openh = [(0.0, sx, sy)]
                came = {}
                gscore = {(sx, sy): 0.0}
                seen = set()
                found = False
                while openh:
                    _f, x, y = heapq.heappop(openh)
                    if (x, y) in seen:
                        continue
                    seen.add((x, y))
                    if (x, y) == goal:
                        found = True
                        break
                    g0 = gscore[(x, y)]
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            vx, vy = x + dx, y + dy
                            if vx < 0 or vy < 0 or vx >= nx or vy >= ny or blocked[vy, vx]:
                                continue
                            if dx and dy and (blocked[y, vx] or blocked[vy, x]):
                                continue
                            ng = g0 + res * _math.hypot(dx, dy)
                            if ng < gscore.get((vx, vy), 1e18):
                                gscore[(vx, vy)] = ng
                                came[(vx, vy)] = (x, y)
                                hh = _math.hypot((vx - gx) * res, (vy - gy) * res)
                                heapq.heappush(openh, (ng + hh, vx, vy))
                if not found:
                    return None
                path = []
                cur = goal
                while cur != (sx, sy):
                    path.append((float(xs[cur[0]]), float(ys[cur[1]])))
                    cur = came[cur]
                path.append(origem)
                path.reverse()
                path[-1] = destino
                simp = [path[0]]
                anchor = 0
                k = 1
                while k < len(path):
                    if not _seg_limpo(path[anchor], path[k]):
                        simp.append(path[k - 1])
                        anchor = k - 1
                    k += 1
                if simp[-1] != path[-1]:
                    simp.append(path[-1])
                if all(_seg_limpo(simp[k], simp[k + 1], tol=0.5) for k in range(len(simp) - 1)):
                    return simp
                return path

            def _rota_vis(origem, destino, alvo_j):
                """Fallback p/ bolso onde a grade A* nao enxerga canal estreito:
                grafo sobre cantos/meios de lote deslocados 5 m p/ fora + kNN."""
                _c = list(seg_lines[alvo_j].coords)
                bb = [origem, destino, tuple(_c[0]), tuple(_c[-1])]
                _margem = 150.0 + 0.5 * _math.hypot(destino[0] - origem[0], destino[1] - origem[1])
                _bb = _box(min(p[0] for p in bb) - _margem, min(p[1] for p in bb) - _margem,
                           max(p[0] for p in bb) + _margem, max(p[1] for p in bb) + _margem)
                nos = [origem, destino]
                vistos = {(round(origem[0]), round(origem[1])), (round(destino[0]), round(destino[1]))}

                def _add(pt):
                    kk = (round(pt[0]), round(pt[1]))
                    if kk in vistos:
                        return
                    vistos.add(kk)
                    if not lots_erod.is_empty and lots_erod.contains(_Pt2(pt)):
                        return
                    nos.append((float(pt[0]), float(pt[1])))

                for t in tree.query(_bb):
                    lot = lot_polys[t]
                    cen = lot.centroid
                    ring = list(lot.exterior.coords)
                    for (vx, vy) in ring[:-1]:
                        dx, dy = vx - cen.x, vy - cen.y
                        nn = _math.hypot(dx, dy)
                        if nn > 0:
                            _add((vx + dx / nn * 5.0, vy + dy / nn * 5.0))
                    for k2 in range(len(ring) - 1):
                        (ax, ay), (bx, by) = ring[k2], ring[k2 + 1]
                        elen = _math.hypot(bx - ax, by - ay)
                        if elen > 20.0:
                            mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
                            nx2, ny2 = -(by - ay) / elen, (bx - ax) / elen
                            if nx2 * (mx - cen.x) + ny2 * (my - cen.y) < 0:
                                nx2, ny2 = -nx2, -ny2
                            _add((mx + nx2 * 5.0, my + ny2 * 5.0))
                if len(nos) < 3:
                    return None
                arr = _np.array(nos)
                d2 = ((arr[:, None, :] - arr[None, :, :]) ** 2).sum(axis=2)
                n = len(nos)
                adj = [[] for _ in range(n)]
                _cache_e = {}

                def _aresta(a_i, b_i):
                    kk = (a_i, b_i) if a_i < b_i else (b_i, a_i)
                    if kk in _cache_e:
                        return _cache_e[kk]
                    ok = _seg_limpo(nos[a_i], nos[b_i], tol=0.5)
                    _cache_e[kk] = ok
                    return ok

                for a_i in range(n):
                    viz = _np.argsort(d2[a_i])[1:9]
                    for b_i in viz:
                        if _aresta(a_i, int(b_i)):
                            w = _math.hypot(arr[a_i][0] - arr[b_i][0], arr[a_i][1] - arr[b_i][1])
                            adj[a_i].append((int(b_i), w))
                            adj[b_i].append((a_i, w))
                # Dijkstra 0 -> 1
                dist_d = {0: 0.0}
                ant = {}
                abertos = [(0.0, 0)]
                vistos_d = set()
                while abertos:
                    du, u = heapq.heappop(abertos)
                    if u in vistos_d:
                        continue
                    vistos_d.add(u)
                    if u == 1:
                        break
                    for (v, w) in adj[u]:
                        nd = du + w
                        if nd < dist_d.get(v, 1e18):
                            dist_d[v] = nd
                            ant[v] = u
                            heapq.heappush(abertos, (nd, v))
                if 1 not in ant and 1 not in dist_d:
                    return None
                if 1 not in vistos_d and 1 not in ant:
                    return None
                path = []
                cur = 1
                while cur != 0:
                    path.append(nos[cur])
                    cur = ant.get(cur, 0)
                path.append(nos[0])
                path.reverse()
                return path

            _roteado_feito = set()
            for i, end, proj, dist, alvo_j in bloqueados:
                if (i, key(end)) in _roteado_feito:
                    continue
                ri = flat[i][0]
                simp = _rota_astar(end, proj, alvo_j)
                if not simp:
                    simp = _rota_vis(end, proj, alvo_j)
                if not simp or len(simp) < 2:
                    continue
                plen = sum(_math.hypot(simp[k + 1][0] - simp[k][0], simp[k + 1][1] - simp[k][1])
                           for k in range(len(simp) - 1))
                if plen > min(450.0, dist * 2.5 + 80.0):
                    continue
                ln = LineString(simp)
                if not lots_erod.is_empty and any(
                        LineString([simp[k], simp[k + 1]]).intersection(lots_erod).length > 0.5
                        for k in range(len(simp) - 1)):
                    continue
                # tecido urbano: >=60% das amostras a <=30 m de algum lote
                amostras = []
                d_acc = 0.0
                for k in range(len(simp) - 1):
                    seg_len = ln.length and _math.hypot(simp[k + 1][0] - simp[k][0], simp[k + 1][1] - simp[k][1])
                    n_am = max(1, int(seg_len // 10))
                    for a_i in range(n_am):
                        t_par = a_i / n_am
                        amostras.append((simp[k][0] + (simp[k + 1][0] - simp[k][0]) * t_par,
                                         simp[k][1] + (simp[k + 1][1] - simp[k][1]) * t_par))
                if amostras and tree is not None:
                    perto = 0
                    for ap in amostras:
                        pp = _Pt2(ap)
                        if any(pp.distance(lot_polys[t]) <= 30.0 for t in tree.query(pp.buffer(30.0))):
                            perto += 1
                    if perto / len(amostras) < 0.8:
                        continue
                for k in range(len(simp) - 1):
                    novos.append((ri, simp[k], simp[k + 1]))
                stats["fechos_roteados"] += 1
                _roteado_feito.add((i, key(end)))

        # 3c) CONTOUR (UPD-261): ligacao entre juncoes/quinas por caminho
        #     rente aos lotes (frente faltante de quarteirao) — segmento que
        #     nunca foi tracado: nao ha ponta terminal p/ o fecho enxergar.
        try:
            from shapely.geometry import Point as _PtC
            _ends_c = []
            for _kk, _inc in _incid.items():
                _dirs_c = _dirs(_inc)
                _is_junc = len(_inc) >= 3
                _is_quina = (len(_inc) == 2 and len(_dirs_c) == 2
                             and -0.77 < (_dirs_c[0][0] * _dirs_c[1][0] + _dirs_c[0][1] * _dirs_c[1][1]) < 0.77)
                if _is_junc or _is_quina:
                    _ends_c.append((_inc[0][0], _inc[0][1]))
            _pts_c = [_PtC(p) for _i, p in _ends_c]
            _tree_c = STRtree(_pts_c) if _pts_c else None
            _uso_c = {}

            def _amostras_ok(path_pts, frac_lote=0.8, frac_rua_max=0.3):
                _ln = LineString(path_pts)
                _am = []
                _n = max(2, int(_ln.length // 10))
                for _ai in range(_n + 1):
                    _pp = _ln.interpolate(_ai / _n, normalized=True)
                    _am.append(_pp)
                if not _am:
                    return False
                _perto_lote = 0
                _perto_rua = 0
                for _pp in _am:
                    if any(_pp.distance(lot_polys[t]) <= 12.0 for t in tree.query(_pp.buffer(12.0))):
                        _perto_lote += 1
                    for _jj in seg_tree.query(_pp.buffer(5.0)):
                        if _pp.distance(seg_lines[alive_idx[_jj]]) <= 5.0:
                            _perto_rua += 1
                            break
                return (_perto_lote / len(_am) >= frac_lote
                        and _perto_rua / len(_am) <= frac_rua_max)

            _pares = []
            if _tree_c is not None:
                for _ii, (_si, _pa) in enumerate(_ends_c):
                    for _jj in _tree_c.query(_pts_c[_ii].buffer(250.0)):
                        if _jj <= _ii:
                            continue
                        _pb = _ends_c[_jj][1]
                        _dist = _pts_c[_ii].distance(_pts_c[_jj])
                        if 30.0 <= _dist <= 250.0:
                            _pares.append((_dist, _ii, int(_jj)))
            _pares.sort()
            _tentativas = 0
            for _dist, _ii, _jj in _pares:
                _si, _pa = _ends_c[_ii]
                _sj, _pb = _ends_c[_jj]
                if _uso_c.get(_ii, 0) >= 2 or _uso_c.get(_jj, 0) >= 2:
                    continue
                _mid = _PtC(((_pa[0] + _pb[0]) / 2.0, (_pa[1] + _pb[1]) / 2.0))
                if tree is None or not any(_mid.distance(lot_polys[t]) <= 15.0
                                           for t in tree.query(_mid.buffer(15.0))):
                    continue
                _tentativas += 1
                if _tentativas > 15000:
                    break
                # SO reto rente a lote: caminho por visibilidade criava web
                # dentro de vazio/bolso (borrao no diagnostico, UPD-261)
                _path = None
                _ln0 = LineString([_pa, _pb])
                if (lots_erod.is_empty or _ln0.intersection(lots_erod).length <= 0.5) and _amostras_ok([_pa, _pb]):
                    _path = [_pa, _pb]
                if not _path:
                    continue
                _ri_c = flat[_si][0]
                for _k2 in range(len(_path) - 1):
                    novos.append((_ri_c, _path[_k2], _path[_k2 + 1]))
                _uso_c[_ii] = _uso_c.get(_ii, 0) + 1
                _uso_c[_jj] = _uso_c.get(_jj, 0) + 1
                stats["contorno"] = stats.get("contorno", 0) + 1
        except Exception:
            pass

        for segs_novo in novos:
            flat.append(segs_novo)
            alive.append(True)

    # 4) FRONTAGE (UPD-263): cadeia de arestas externas de lote SEM rua a
    #    <=12 m (frente faltante de quarteirao-ilha) vira rua de contorno
    #    deslocada 7 m p/ fora, ligada nas ruas das duas pontas. Divisa
    #    interna entre lotes nao conta (ponto 4 m p/ fora dentro de outro lote).
    if lot_polys and tree is not None:
        try:
            from shapely.geometry import Point as _PtF
            _segF = [LineString([a, b]) for _ri, a, b in flat if True]
            _aliveF = [i for i in range(len(flat)) if alive[i]]
            _linesF = [_segF[i] for i in _aliveF]
            _streeF = STRtree(_linesF) if _linesF else None
            _erodF = lots_u.buffer(-0.3)

            def _perto_rua(pp, dist):
                if _streeF is None:
                    return False
                return any(pp.distance(_linesF[t]) <= dist for t in _streeF.query(pp.buffer(dist)))

            def _dentro_outro(pp, skip):
                return any(pp.within(lot_polys[t]) for t in tree.query(pp.buffer(1.0)) if t != skip)

            _edgesF = []  # (ka, kb, a, b, normal_fora, lote_idx)
            for _li, _lot in enumerate(lot_polys):
                _cen = _lot.centroid
                _ring = list(_lot.exterior.coords)
                for _k in range(len(_ring) - 1):
                    _a, _b = _ring[_k], _ring[_k + 1]
                    _elen = ((_b[0] - _a[0]) ** 2 + (_b[1] - _a[1]) ** 2) ** 0.5
                    if _elen < 12.0:
                        continue
                    _mx, _my = (_a[0] + _b[0]) / 2.0, (_a[1] + _b[1]) / 2.0
                    _nx, _ny = -(_b[1] - _a[1]) / _elen, (_b[0] - _a[0]) / _elen
                    if _nx * (_mx - _cen.x) + _ny * (_my - _cen.y) < 0:
                        _nx, _ny = -_nx, -_ny
                    if _dentro_outro(_PtF(_mx + _nx * 4.0, _my + _ny * 4.0), _li):
                        continue
                    _cov = 0
                    for _t in range(5):
                        _pp = _PtF(_a[0] + (_b[0] - _a[0]) * _t / 4.0, _a[1] + (_b[1] - _a[1]) * _t / 4.0)
                        if _perto_rua(_pp, 12.0):
                            _cov += 1
                    if _cov <= 1:
                        _edgesF.append((_a, _b, (_nx, _ny), _li))
            # cadeia: grafo vertice->arestas; caminha das pontas (grau 1)
            _adjF = {}
            for _ei, (_a, _b, _nn, _li) in enumerate(_edgesF):
                _adjF.setdefault(key(_a), []).append(_ei)
                _adjF.setdefault(key(_b), []).append(_ei)
            _usadaF = [False] * len(_edgesF)

            def _walk_F(start_ei, start_pt):
                # descobre a componente e comeca de uma ponta (grau 1) dela
                _comp = {start_ei}
                _stack = [start_ei]
                while _stack:
                    _e = _stack.pop()
                    for _v in (_edgesF[_e][0], _edgesF[_e][1]):
                        for _x in _adjF.get(key(_v), []):
                            if _x not in _comp and not _usadaF[_x]:
                                _comp.add(_x)
                                _stack.append(_x)
                _degc = {}
                for _e in _comp:
                    for _v in (_edgesF[_e][0], _edgesF[_e][1]):
                        _degc[key(_v)] = _degc.get(key(_v), 0) + 1
                _ends = {k for k, v in _degc.items() if v == 1}
                if _ends:
                    for _e in _comp:
                        if key(_edgesF[_e][0]) in _ends:
                            start_pt = _edgesF[_e][0]
                            break
                        if key(_edgesF[_e][1]) in _ends:
                            start_pt = _edgesF[_e][1]
                            break
                _ei0 = [x for x in _adjF.get(key(start_pt), []) if not _usadaF[x]]
                if not _ei0:
                    return [], [], 0.0
                path_pts = [start_pt]
                normais = []
                ei = _ei0[0]
                cur = start_pt
                total = 0.0
                while ei is not None and not _usadaF[ei]:
                    _usadaF[ei] = True
                    _a, _b, _nn, _li = _edgesF[ei]
                    nxt = _b if key(cur) == key(_a) else _a
                    total += ((nxt[0] - cur[0]) ** 2 + (nxt[1] - cur[1]) ** 2) ** 0.5
                    normais.append(_nn)
                    path_pts.append(nxt)
                    # proxima aresta nao usada no vertice (mais reta preferida)
                    _cands = [x for x in _adjF.get(key(nxt), []) if not _usadaF[x]]
                    if not _cands:
                        break
                    if len(_cands) == 1:
                        ei = _cands[0]
                    else:
                        _vx, _vy = nxt[0] - cur[0], nxt[1] - cur[1]
                        _vn = (_vx * _vx + _vy * _vy) ** 0.5 or 1.0
                        ei = max(_cands, key=lambda x: ((_edgesF[x][1] if key(_edgesF[x][0]) == key(nxt) else _edgesF[x][0])[0] - nxt[0]) * _vx / _vn
                                 + ((_edgesF[x][1] if key(_edgesF[x][0]) == key(nxt) else _edgesF[x][0])[1] - nxt[1]) * _vy / _vn)
                    cur = nxt
                    if total > 950.0:
                        break
                return path_pts, normais, total

            def _proj_street(pt):
                _pp = _PtF(pt)
                best = (1e18, None)
                for _t in _streeF.query(_pp.buffer(60.0)):
                    _d = _pp.distance(_linesF[_t])
                    if _d < best[0]:
                        best = (_d, _linesF[_t].interpolate(_linesF[_t].project(_pp)))
                return best

            for _ei in range(len(_edgesF)):
                if _usadaF[_ei]:
                    continue
                # comeca de uma ponta da cadeia se houver; senao da aresta atual
                _a0 = _edgesF[_ei][0]
                _path_pts, _normais, _total = _walk_F(_ei, _a0)
                if len(_path_pts) < 2 or _total < 20.0:
                    continue
                _is_loop = len(_path_pts) > 3 and key(_path_pts[-1]) == key(_path_pts[0])
                # offset 7 m: normal media dos vizinhos em cada vertice
                _off = []
                for _vi, _vp in enumerate(_path_pts):
                    _ns = []
                    if _vi > 0:
                        _ns.append(_normais[_vi - 1])
                    if _vi < len(_normais):
                        _ns.append(_normais[_vi])
                    _ax = sum(n[0] for n in _ns) / len(_ns)
                    _ay = sum(n[1] for n in _ns) / len(_ns)
                    _an = (_ax * _ax + _ay * _ay) ** 0.5 or 1.0
                    _off.append((_vp[0] + _ax / _an * 7.0, _vp[1] + _ay / _an * 7.0))
                if _is_loop:
                    # laco de contorno de quarteirao: aceita se toca rua
                    # existente (<=12 m) em >=2 pontos e o perimetro cabe
                    if _total > 900.0:
                        continue
                    _toques = 0
                    for _op in _off:
                        _dd0, _pp0x = _proj_street(_op)
                        if _pp0x is not None and _dd0 <= 12.0:
                            _toques += 1
                    if _toques < 2:
                        continue
                    _poly = list(_off) + [_off[0]]
                else:
                    if _total > 900.0:
                        continue
                    _d0, _p0 = _proj_street(_off[0])
                    _d1, _p1 = _proj_street(_off[-1])
                    if _p0 is None or _p1 is None or _d0 > 35.0 or _d1 > 35.0:
                        continue
                    _poly = [(float(_p0.x), float(_p0.y))] + _off + [(float(_p1.x), float(_p1.y))]
                # simplifica colineares
                _simp = [_poly[0]]
                for _vi in range(1, len(_poly) - 1):
                    _a1, _b1, _c1 = _simp[-1], _poly[_vi], _poly[_vi + 1]
                    _cross = abs((_b1[0] - _a1[0]) * (_c1[1] - _b1[1]) - (_b1[1] - _a1[1]) * (_c1[0] - _b1[0]))
                    if _cross > 1.0:
                        _simp.append(_b1)
                _simp.append(_poly[-1])
                if any((not _erodF.is_empty) and LineString([_simp[_k], _simp[_k + 1]]).intersection(_erodF).length > 0.5
                       for _k in range(len(_simp) - 1)):
                    continue
                # rua dona: a da ponta inicial (continuidade de nome)
                _ri_f = flat[_aliveF[0]][0] if _aliveF else 0
                _pp0 = _PtF(_off[0])
                _best_ri = None
                _best_d = 1e18
                for _t in _streeF.query(_pp0.buffer(60.0)):
                    _dd = _pp0.distance(_linesF[_t])
                    if _dd < _best_d:
                        _best_d = _dd
                        _best_ri = flat[_aliveF[_t]][0]
                if _best_ri is not None:
                    _ri_f = _best_ri
                for _k in range(len(_simp) - 1):
                    if _simp[_k] != _simp[_k + 1]:
                        flat.append((_ri_f, _simp[_k], _simp[_k + 1]))
                        alive.append(True)
                stats["frente"] = stats.get("frente", 0) + 1
        except Exception:
            pass

    out = []
    por_rua = {}
    for i, (ri, a, b) in enumerate(flat):
        if alive[i]:
            por_rua.setdefault(ri, []).append([[round(a[0], 2), round(a[1], 2)], [round(b[0], 2), round(b[1], 2)]])
    for ri, (nome, _segs) in enumerate(clipped):
        trs = por_rua.get(ri, [])
        if not trs:
            stats["ruas_perdidas"] += 1
            continue
        comp = sum(((t[1][0] - t[0][0]) ** 2 + (t[1][1] - t[0][1]) ** 2) ** 0.5 for t in trs)
        out.append({"nome": nome, "trechos": trs, "comprimento_m": round(comp, 1)})
    stats["trechos_depois"] = sum(len(r["trechos"]) for r in out)
    return out, stats
