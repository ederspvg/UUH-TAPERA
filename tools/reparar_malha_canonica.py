#!/usr/bin/env python3
"""tools/reparar_malha_canonica.py — reparo determinístico da malha canônica (UPD-328).

Aplica sobre GDD-UUH-TAPERA/mapa-level-design-tapera.json (malha_urbana_citygen) as
mesmas regras que a fase 5b do citygen.py corrigiu na fonte:
  1. micro-lotes (<60 m2, fantasmas do residual) fundidos no vizinho de maior
     testada compartilhada (desempate: menor distância de centroide, depois id);
  2. lotes zona_de_mata encravados em miolo de junção (<3000 m2, sem tocar lote):
     removidos (viram espaço viário/plaza — o desenho do corredor no HTML cobre);
     os que tocam lote são fundidos como micro; grandes legítimos ficam;
  3. plataforma por lote (proposta do Mestre, UPD-328): componentes de lotes que
     se tocam = quadras; referência = maior altitude_m da quadra; cota do lote =
     degraus constantes de 0,9 m descendo da referência até a altitude do lote
     (plano em quadra plana, escada em quadra acidentada). Campos gravados:
     plataforma_cota_m, plataforma_desnivel_m, quadra_ref_m, quadra_lotes.
  4. (--vinculado) copia endereco_vinculado/coordenada dos POIs do arquivo
     religado (link_citygen_pois corrigido: 1 POI/lote, bônus de área teto 2000).

Uso: python tools/reparar_malha_canonica.py [--canonico PATH] [--vinculado PATH] [--dry-run]
"""
import argparse
import json
import math
import os

from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP_M = 0.9
MICRO_M2 = 60.0


def _poly_of(lot):
    p = lot.get("poligono") or []
    if not p:
        return Polygon()
    g = Polygon(p)
    if not g.is_valid:
        g = g.buffer(0)
    return g


def _simple(g):
    """Polígono com buraco -> simples via ponte de fenda fina (anel único do canônico)."""
    for _ in range(12):
        if not g.interiors:
            break
        ext = [(float(x), float(y)) for x, y in g.exterior.coords[:-1]]
        hole = [(float(x), float(y)) for x, y in g.interiors[0].coords[:-1]]
        best = None
        for i, (ex, ey) in enumerate(ext):
            for j, (hx, hy) in enumerate(hole):
                dd = (ex - hx) ** 2 + (ey - hy) ** 2
                if best is None or dd < best[0]:
                    best = (dd, i, j)
        _, i, j = best
        E = ext[i]
        H = hole[j]
        d = math.hypot(H[0] - E[0], H[1] - E[1])
        if d < 1e-9:
            break
        # fenda fina ligando buraco ao exterior: vira entalhe (simples, válido)
        dl = min(0.15, d / 4.0)
        ng = g.difference(LineString([E, H]).buffer(dl))
        if isinstance(ng, MultiPolygon):
            ng = max(ng.geoms, key=lambda q: q.area)
        if not ng.is_valid:
            ng = ng.buffer(0)
            if isinstance(ng, MultiPolygon):
                ng = max(ng.geoms, key=lambda q: q.area)
        if not isinstance(ng, Polygon) or ng.is_empty:
            break
        g = ng
    return g


def _ring(g):
    if isinstance(g, MultiPolygon):
        g = max(g.geoms, key=lambda q: q.area)
    if g.is_empty:
        return []
    if g.interiors:
        g = _simple(g)
    return [[round(float(x), 3), round(float(y), 3)] for x, y in g.exterior.coords[:-1]]


def _parts(g):
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    if isinstance(g, Polygon):
        return [g] if not g.is_empty else []
    if hasattr(g, "geoms"):
        out = []
        for sub in g.geoms:
            out.extend(_parts(sub))
        return out
    return []


def _sync_lot(lot, g):
    ring = _ring(g)
    if ring and not Polygon(ring).is_valid:
        # arredondamento criou auto-interseção: volta às coords do buffer(0)
        g2 = g.buffer(0)
        if isinstance(g2, MultiPolygon):
            g2 = max(g2.geoms, key=lambda q: q.area)
        ring = [[float(x), float(y)] for x, y in g2.exterior.coords[:-1]]
    lot["poligono"] = ring
    c = g.centroid
    lot["centroide"] = [round(c.x, 1), round(c.y, 1)]
    lot["area_m2"] = round(g.area, 1)


def _best_neighbor(idx, geoms, alive, tree):
    g = geoms[idx]
    best, best_key = None, None
    for j_raw in tree.query(g.buffer(2.0)):
        j = int(j_raw)
        if j == idx or not alive[j]:
            continue
        shared = g.boundary.intersection(geoms[j].boundary).length
        dcent = g.centroid.distance(geoms[j].centroid)
        key = (-shared, dcent, j)
        if best_key is None or key < best_key:
            best_key, best = key, j
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonico", default=os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json"))
    ap.add_argument("--vinculado", default="", help="mapa_vinculado.json do link_citygen_pois corrigido")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    canon = json.load(open(args.canonico, encoding="utf-8"))
    malha = canon["malha_urbana_citygen"]
    lots = malha["lotes"]
    geoms = [_poly_of(l) for l in lots]
    # 0) validade: polígono inválido (ex.: arredondamento de fusão) -> buffer(0)
    _n_inv = 0
    for _i0, _g0 in enumerate(geoms):
        _raw0 = Polygon(lots[_i0]["poligono"]) if lots[_i0].get("poligono") else _g0
        if not _raw0.is_empty and not _raw0.is_valid:
            _g0 = _raw0
            _g0 = _g0.buffer(0)
            if isinstance(_g0, MultiPolygon):
                _g0 = max(_g0.geoms, key=lambda q: q.area)
            geoms[_i0] = _g0
            if _g0.is_valid:
                _sync_lot(lots[_i0], _g0)
                _n_inv += 1
    print(f"[REPARO] poligonos invalidos corrigidos: {_n_inv}")
    alive = [not g.is_empty for g in geoms]
    stats = {"micro_fundidos": 0, "mata_fundidos": 0, "mata_removidos": 0, "mata_mantidos": 0}

    def rebuild_tree():
        return STRtree([g if alive[i] else Polygon() for i, g in enumerate(geoms)])

    def merge_into(src, dst):
        """Funde src em dst; partes secundárias >=60 viram lotes novos (retornam p/ lista)."""
        merged = geoms[dst].union(geoms[src])
        if not merged.is_valid:
            merged = merged.buffer(0)
        parts = sorted(_parts(merged), key=lambda q: -q.area)
        extra = []
        if parts:
            geoms[dst] = parts[0]
            alt_old = float(lots[dst].get("altitude_m", 0) or 0)
            alt_src = float(lots[src].get("altitude_m", 0) or 0)
            a_dst = max(geoms[dst].area, 0.0)
            a_src = max(geoms[src].area, 0.0)
            lots[dst]["altitude_m"] = round((alt_old * a_dst + alt_src * a_src) / max(a_dst + a_src, 1e-9), 1)
            _sync_lot(lots[dst], geoms[dst])
            for q in parts[1:]:
                if q.area >= MICRO_M2:
                    nl = dict(lots[src])
                    nl["id"] = 900000 + len(extra) + (src * 7 % 1000)
                    geoms.append(q)
                    lots.append(nl)
                    alive.append(True)
                    _sync_lot(nl, q)
                    extra.append(nl["id"])
                # <60: some no espaço viário (não ressuscita como lote)
        alive[src] = False
        return extra

    # 1) micro-lotes fantasmas -> vizinho de maior testada
    tree = rebuild_tree()
    micros = sorted([i for i in range(len(lots)) if alive[i] and geoms[i].area < MICRO_M2],
                    key=lambda i: geoms[i].area)
    for src in micros:
        if src >= len(alive) or not alive[src]:
            continue
        dst = _best_neighbor(src, geoms, alive, tree)
        if dst is None:
            continue
        merge_into(src, dst)
        stats["micro_fundidos"] += 1
    print("[REPARO] micro:", stats["micro_fundidos"])

    # 2) zona_de_mata encravada: toca lote -> funde; sem tocar e <3000 -> remove (praça/viário)
    tree = rebuild_tree()
    for i, lot in enumerate(list(lots)):
        if i >= len(alive) or not alive[i] or lot.get("tipo_lote") != "zona_de_mata":
            continue
        g = geoms[i]
        dst = _best_neighbor(i, geoms, alive, tree)
        touches = dst is not None and g.distance(geoms[dst]) < 0.5
        if touches:
            merge_into(i, dst)
            stats["mata_fundidos"] += 1
        elif g.area < 3000:
            alive[i] = False
            stats["mata_removidos"] += 1
            print(f"[REPARO] mata removida (miolo): id={lot.get('id')} area={g.area:.0f}")
        else:
            stats["mata_mantidos"] += 1
            print(f"[REPARO] mata mantida (grande/legítima): id={lot.get('id')} area={g.area:.0f}")
    print("[REPARO] mata:", {k: v for k, v in stats.items() if k.startswith("mata")})

    lots = [l for i, l in enumerate(lots) if alive[i]]
    geoms = [g for i, g in enumerate(geoms) if alive[i]]
    malha["lotes"] = lots
    print(f"[REPARO] lotes finais: {len(lots)}")

    # 2b) franja do recuo (UPD-329): anel de ate 11 m dos lotes, fora do
    # corredor de rua, e devolvido as testadas que o cercam — lote encosta
    # no corredor em todas as frentes (o anel externo da cidade fica fora).
    from shapely.geometry import LineString as _LS2
    def _half_draw(nome):
        return 15.0 if str(nome).startswith("Avenida") else (7.0 if str(nome).startswith("Travessa") else 8.0)
    _corr_parts = []
    _rua_lines_all = []
    for r in malha.get("ruas", []):
        for tj in r.get("trechos", []):
            if len(tj) >= 2:
                _ls = _LS2(tj)
                _rua_lines_all.append(_ls)
                _corr_parts.append(_ls.buffer(_half_draw(r.get("nome", ""))))
    _corr_u = unary_union(_corr_parts) if _corr_parts else Polygon()
    _rua_u = unary_union(_rua_lines_all) if _rua_lines_all else Polygon()
    _lots_u = unary_union(geoms)
    _ring_u = _lots_u.buffer(11).difference(_lots_u).difference(_corr_u)
    _outer_b = _lots_u.buffer(11).boundary
    _tree_f = STRtree(geoms)
    _n_fringe = 0
    _n_fringe_fail = 0
    for _comp in _parts(_ring_u):
        if _comp.area < 1.0:
            continue
        if not _comp.is_valid:
            _comp = _comp.buffer(0)
            if _comp.is_empty:
                continue
        try:
            _ext_share = _comp.boundary.intersection(_outer_b).length / max(_comp.length, 1e-9)
        except Exception:
            _n_fringe_fail += 1
            continue
        if _ext_share > 0.25:
            continue  # anel externo da mancha urbana: nao e franja de testada
        try:
            _cands = [int(j) for j in _tree_f.query(_comp.buffer(12))]
            _cands.sort(key=lambda j: -_comp.boundary.intersection(geoms[j].buffer(12).boundary).length)
        except Exception:
            _n_fringe_fail += 1
            continue
        _claimed = Polygon()
        for _ci in _cands:
            try:
                _piece = _comp.intersection(geoms[_ci].buffer(12)).difference(_claimed)
            except Exception:
                _n_fringe_fail += 1
                continue
            if _piece.is_empty or _piece.area < 0.5:
                continue
            _claimed = _claimed.union(_piece)
            if not _claimed.is_valid:
                _claimed = _claimed.buffer(0)
            _merged = geoms[_ci].union(_piece)
            if not _merged.is_valid:
                _merged = _merged.buffer(0)
            _mp = sorted(_parts(_merged), key=lambda q: -q.area)
            if _mp:
                geoms[_ci] = _mp[0]
                _sync_lot(lots[_ci], geoms[_ci])
                _n_fringe += 1
    print(f"[REPARO] franja: falhas de overlay isoladas={_n_fringe_fail}")
    print(f"[REPARO] franja fundida em testadas: {_n_fringe} pecas")

    # 2c) parque/mata sem testada nao tem endereco (UPD-329): numero zerado
    _n_sem_num = 0
    for _l2, _g2 in zip(lots, geoms):
        if _l2.get("tipo_lote") in ("parque", "zona_de_mata") and _l2.get("numero"):
            if _g2.distance(_rua_u) > 25.0:
                _l2["numero"] = 0
                _n_sem_num += 1
    print(f"[REPARO] parque/mata sem numero (sem testada): {_n_sem_num}")

    # 2d) sobreposicoes residuais da franja: a interseccao sai do lote menor
    _tree_o = STRtree(geoms)
    _n_ov = 0
    for _i3, _g3 in enumerate(list(geoms)):
        if _g3.is_empty:
            continue
        for _j3raw in _tree_o.query(_g3):
            _j3 = int(_j3raw)
            if _j3 <= _i3:
                continue
            try:
                _inter = geoms[_i3].intersection(geoms[_j3])
            except Exception:
                continue
            if _inter.is_empty or _inter.area <= 1.0:
                continue
            _min_a = min(geoms[_i3].area, geoms[_j3].area)
            if _inter.area >= 0.9 * _min_a:
                _loser = _i3 if geoms[_i3].area >= geoms[_j3].area else _j3
            else:
                _loser = _i3 if geoms[_i3].area <= geoms[_j3].area else _j3
            _nova = geoms[_loser].difference(_inter)
            if not _nova.is_valid:
                _nova = _nova.buffer(0)
            _mp3 = sorted(_parts(_nova), key=lambda q: -q.area)
            if not _mp3 or _mp3[0].area < 1.0:
                _loser = _j3 if _loser == _i3 else _i3
                _nova = geoms[_loser].difference(_inter)
                if not _nova.is_valid:
                    _nova = _nova.buffer(0)
                _mp3 = sorted(_parts(_nova), key=lambda q: -q.area)
            if _mp3:
                geoms[_loser] = _mp3[0]
                _sync_lot(lots[_loser], geoms[_loser])
                _n_ov += 1
    print(f"[REPARO] sobreposicoes resolvidas: {_n_ov}")

    # 3) plataformas por lote (quadra = componente de lotes que se tocam)
    parent = list(range(len(lots)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    tree = STRtree(geoms)
    for i, g in enumerate(geoms):
        for j_raw in tree.query(g.buffer(0.05)):
            j = int(j_raw)
            if j > i and g.distance(geoms[j]) < 0.05:
                union(i, j)
    comps = {}
    for i in range(len(lots)):
        comps.setdefault(find(i), []).append(i)
    for root_i, members in comps.items():
        ref = max(float(lots[m].get("altitude_m", 0) or 0) for m in members)
        for m in members:
            alt = float(lots[m].get("altitude_m", 0) or 0)
            steps = math.floor(max(ref - alt, 0.0) / STEP_M)
            cota = round(ref - steps * STEP_M, 2)
            lots[m]["plataforma_cota_m"] = cota
            lots[m]["plataforma_desnivel_m"] = round(cota - alt, 2)
            lots[m]["quadra_ref_m"] = round(ref, 1)
            lots[m]["quadra_lotes"] = len(members)
    print(f"[REPARO] quadras (componentes): {len(comps)}")

    # 4) POIs religados (exclusividade) de volta ao canônico
    if args.vinculado:
        vinc = json.load(open(args.vinculado, encoding="utf-8"))

        def walk_pois(obj, out):
            if isinstance(obj, dict):
                if "id" in obj and "nome" in obj:
                    out.append(obj)
                for v in obj.values():
                    walk_pois(v, out)
            elif isinstance(obj, list):
                for v in obj:
                    walk_pois(v, out)

        p_canon, p_vinc = [], []
        walk_pois(canon, p_canon)
        walk_pois(vinc, p_vinc)
        # o religador só coleta quem tem coordenada; filtra igual aqui
        def poi_point(poi):
            c = poi.get("coordenada")
            if isinstance(c, list) and len(c) >= 2 and all(isinstance(v, (int, float)) for v in c[:2]):
                return True
            xr, yr = poi.get("x_range"), poi.get("y_range")
            return isinstance(xr, list) and isinstance(yr, list) and len(xr) == 2 and len(yr) == 2

        p_canon = [p for p in p_canon if poi_point(p)]
        n = min(len(p_canon), len(p_vinc))
        # p_vinc já vem filtrado pelo mesmo critério no religador; pareia por ordem
        for a, b in zip(p_canon, p_vinc):
            if "endereco_vinculado" in b:
                a["endereco_vinculado"] = b["endereco_vinculado"]
                if "coordenada" in b:
                    a["coordenada"] = b["coordenada"]
                if "coordenada_metros" in b:
                    a["coordenada_metros"] = b["coordenada_metros"]
        print(f"[REPARO] POIs pareados: {n} (canon {len(p_canon)} / vinc {len(p_vinc)})")

    if args.dry_run:
        print("[REPARO] dry-run: nada gravado")
        return
    with open(args.canonico, "w", encoding="utf-8") as fp:
        json.dump(canon, fp, ensure_ascii=False, indent=1)
    print(f"[REPARO] gravado: {args.canonico} stats={stats}")


if __name__ == "__main__":
    main()

