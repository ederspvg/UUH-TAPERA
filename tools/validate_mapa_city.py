#!/usr/bin/env python3
"""Validador independente de mapa-city (candidato v2 vs canonico atual).
Uso: python validate_candidate.py <mapa-city.json> [<canonico.json>]
Metricas: lotes, sobreposicao entre lotes, rua no miolo (erodido -0.3),
pontas de rua dentro do recorte, lotes sem frente (<=12 m de trecho)."""
import json, sys
from collections import Counter
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from shapely.strtree import STRtree


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    if "malha_urbana_citygen" in d:
        return d["malha_urbana_citygen"]
    return d


def measure(name, m):
    _raw = [Polygon(l["poligono"]) for l in m["lotes"]]
    invalidos = sum(1 for p in _raw if not p.is_valid)
    lots = [p.buffer(0) if not p.is_valid else p for p in _raw]
    print(f"[{name}] lotes_invalidos={invalidos}")
    segs = []
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                segs.append(LineString([(float(p[0]), float(p[1])) for p in tr]))
    lots_u = unary_union(lots)
    lots_er = lots_u.buffer(-0.3)
    miolo = sum(s.intersection(lots_er).length for s in segs)
    # sobreposicao entre lotes
    tree = STRtree(lots)
    overlaps = 0
    for i, p in enumerate(lots):
        for j in tree.query(p):
            if j > i and p.intersection(lots[j]).area > 1.0:
                overlaps += 1
    # pontas (grau 1) com coordenadas arredondadas a 1 m
    deg = Counter()
    for s in segs:
        cs = list(s.coords)
        deg[(round(cs[0][0]), round(cs[0][1]))] += 1
        deg[(round(cs[-1][0]), round(cs[-1][1]))] += 1
    dead = [k for k, v in deg.items() if v == 1]
    # lotes sem frente: centroide/distancia > 12 m de qualquer trecho
    stree = STRtree(segs) if segs else None
    sem_frente = 0
    for p in lots:
        if stree is None:
            sem_frente += 1
            continue
        near = [segs[int(i)] for i in stree.query(p.buffer(12))]
        if not near or min(p.distance(s) for s in near) > 12:
            sem_frente += 1
    tipos = Counter(l.get("tipo_lote", "?") for l in m["lotes"])
    print(f"[{name}] lotes={len(lots)} vias={len(m.get('ruas', []))} trechos={len(segs)}")
    print(f"[{name}] sobreposicoes={overlaps} rua_no_miolo_m={miolo:.1f} "
          f"pontas_grau1={len(dead)} lotes_sem_frente12m={sem_frente}")
    print(f"[{name}] tipos(parque/mata)={ {k: v for k, v in tipos.items() if k in ('parque', 'zona_de_mata')} }")
    # UPD-298: ponte x rua, contagem de rodoviaria (sem trava de lugar) e
    # altitude exportada (metros x faixa normalizada antiga).
    alts = [float(l["altitude_m"]) for l in m["lotes"] if l.get("altitude_m") is not None]
    bridges = [LineString([(float(x), float(y)) for x, y in b]) for b in m.get("pontes", [])
               if len(b) >= 2]
    pontes_sem_rua = sum(1 for b in bridges
                         if not segs or min(s.distance(b) for s in segs) > 1.0)
    water_parts = []
    corpos = m.get("corpos_agua") or {}
    for g in corpos.get("lagos", []):
        if len(g) >= 3:
            water_parts.append(Polygon(g).buffer(0))
    for g in corpos.get("cursos", []):
        if len(g) >= 2:
            water_parts.append(LineString([(float(x), float(y)) for x, y in g]).buffer(3.0))
    travessias = 0
    travessias_sem_ponte = 0
    if water_parts:
        water_u = unary_union(water_parts)
        for s in segs:
            inter = s.intersection(water_u)
            for g in (list(inter.geoms) if hasattr(inter, "geoms") else [inter]):
                if g.geom_type == "LineString" and g.length > 3.0:
                    travessias += 1
                    mid = g.interpolate(g.length / 2)
                    if not bridges or min(mid.distance(b) for b in bridges) > 1.0:
                        travessias_sem_ponte += 1
    print(f"[{name}] pontes={len(bridges)} pontes_sem_rua={pontes_sem_rua} "
          f"travessias={travessias} travessias_sem_ponte={travessias_sem_ponte} "
          f"rodoviaria={tipos.get('rodoviaria', 0)} "
          f"altitude_m=({min(alts):.1f}..{max(alts):.1f})" if alts else
          f"[{name}] pontes={len(bridges)} pontes_sem_rua={pontes_sem_rua} "
          f"travessias={travessias} travessias_sem_ponte={travessias_sem_ponte} "
          f"rodoviaria={tipos.get('rodoviaria', 0)} altitude_m=ausente")


if __name__ == "__main__":
    measure(sys.argv[1].split("/")[-1], load(sys.argv[1]))
    if len(sys.argv) > 2:
        measure("canonico-atual", load(sys.argv[2]))
