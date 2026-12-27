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


def limpar_trechos(ruas, lot_polys, clip_tol_m=0.0, poda_dist_m=8.0):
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

    stats = {"trechos_antes": 0, "trechos_depois_clip": 0, "podas": 0, "ruas_perdidas": 0}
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
