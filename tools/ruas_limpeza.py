#!/usr/bin/env python3
"""Limpeza cirurgica da rede de ruas (UPD-256, cirurgia aprovada pelo Mestre).

Duas correcoes na fonte (stage 8 do citygen) / no canonico atual:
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
   a ponta e movida p/ o ponto de contato (snap), sem trecho novo.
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
             "fechos": 0, "snaps": 0}
    # 1) clip por lotes
    clipped = []
    for rua in ruas:
        segs = _segs_of(rua)
        stats["trechos_antes"] += len(segs)
        novos = []
        for a, b in segs:
            diff = LineString([a, b]).difference(lots_u)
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
                if deg.get(key(end), 0) == 1 and not seg_perto_de_lote(a, b, limiar_classe(nome_rua)):
                    alive[i] = False
                    stats["podas"] += 1
                    changed = True
                    break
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
        terminais = []
        for i in alive_idx:
            _ri, a, b = flat[i]
            for end in (a, b):
                if deg_f.get(key(end), 0) == 1:
                    terminais.append((i, end))
        novos = []
        for i, end in terminais:
            ri, a, b = flat[i]
            pt = _Pt2(end)
            best = (1e18, None, None)
            for k in seg_tree.query(pt.buffer(fecho_max_m)):
                j = alive_idx[k]
                if j == i:
                    continue
                ln = seg_lines[j]
                dist = pt.distance(ln)
                if dist < best[0]:
                    best = (dist, j, ln.interpolate(ln.project(pt)))
            dist, _j, proj_pt = best
            if proj_pt is None or dist > fecho_max_m or dist <= 0.05:
                continue
            proj = (float(proj_pt.x), float(proj_pt.y))
            if dist < 1.0:
                # snap: encosta de vertice — move a ponta p/ o contato (sem trecho novo)
                flat[i] = (ri, proj, b) if end == a else (ri, a, proj)
                stats["snaps"] += 1
                continue
            conn = LineString([end, proj])
            if lot_polys and not lots_erod.is_empty and conn.intersection(lots_erod).length > 0.5:
                continue
            mid = _Pt2((end[0] + proj[0]) / 2.0, (end[1] + proj[1]) / 2.0)
            if tree is not None and not any(mid.distance(lot_polys[t]) <= 25.0
                                            for t in tree.query(mid.buffer(25.0))):
                continue
            novos.append((ri, end, proj))
            stats["fechos"] += 1
        for segs_novo in novos:
            flat.append(segs_novo)
            alive.append(True)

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
