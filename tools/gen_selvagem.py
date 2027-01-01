#!/usr/bin/env python3
"""Etapa 9.7 do CityGenMapPlan — Areas Selvagens Guiadas (NE/SE).

Camada de superficie autorada para os quadrantes Nordeste e Sudeste,
no mesmo padrao do Ramal (etapa 9.6): Usina Atlantica de superficie
com a barragem FECHANDO a boca de uma baia do grande lago do leste
(corda mais curta sobre a agua, pontas em terra, reservatorio de um
lado e casa de forca no pe a jusante — UPD-404), bunkers espalhados
pela mata, trilhas de caminhada ligando
estacao do Ramal, Usina, lagos e bunkers, areas de camping em claros
planos perto das trilhas/agua e cabanas de caca junto as trilhas.
Posicionamento por amostragem com rejeicao (nunca em agua, fora da
zona urbana e do corredor do Ramal, declive compativel, espacamento
minimo por tipo) + trilhas autoradas suavizadas com waypoints
empurrados p/ terra. Deterministica (seed), 1 comando.
Saidas em data/mapa_city/selvagem/: selvagem.json, stats.json + previews.
"""
import argparse
import json
import math
import os
import random
import time

import numpy as np
import cv2
from shapely.geometry import LineString, MultiPolygon, Polygon, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0
QUADS = {"NE": (2600.0, 2600.0, 4950.0, 4950.0),
         "SE": (2600.0, 50.0, 4950.0, 2400.0)}

CORES = {"usina": (225, 50, 170), "bunker": (150, 160, 90),
         "cabana": (170, 120, 75), "camping": (110, 220, 140),
         "trilha": (245, 215, 110)}


def log(msg):
    print(f"[SELVAGEM] {msg}", flush=True)


def chaikin_aberta(pts, iters=2):
    pts = list(pts)
    for _ in range(iters):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        out.append(pts[-1])
        pts = out
    return pts


def rect_poly(cx, cy, comp, prof, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for a, b in ((-comp / 2, -prof / 2), (comp / 2, -prof / 2),
                 (comp / 2, prof / 2), (-comp / 2, prof / 2)):
        pts.append((cx + a * ca - b * sa, cy + a * sa + b * ca))
    return Polygon(pts)


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 9.7: areas selvagens")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--bunkers-ne", type=int, default=6)
    ap.add_argument("--bunkers-se", type=int, default=6)
    ap.add_argument("--cabanas-ne", type=int, default=4)
    ap.add_argument("--cabanas-se", type=int, default=4)
    ap.add_argument("--campings-ne", type=int, default=5)
    ap.add_argument("--campings-se", type=int, default=5)
    ap.add_argument("--classes-png", default=os.path.join(
        ROOT, "data", "mapa_city", "pixel_map_1m", "mapa_classes_1m.png"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--ramal", default=os.path.join(
        ROOT, "data", "mapa_city", "ramal", "ramal.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "selvagem"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "mapa_city", "selvagem"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    rng = random.Random(args.seed)

    if not args.ativo:
        json.dump({"ativo": False, "trilhas": [], "estruturas": []},
                  open(os.path.join(args.out, "selvagem.json"), "w",
                       encoding="utf-8"), ensure_ascii=False)
        json.dump({"etapa": "areas selvagens (CityGenMapPlan etapa 9.7)",
                   "ativo": False, "seed": args.seed, "resumo": {"estruturas": 0}},
                  open(os.path.join(args.out, "stats.json"), "w",
                       encoding="utf-8"), ensure_ascii=False, indent=1)
        log("desativado (--no-ativo)")
        return

    from PIL import Image
    cls = np.array(Image.open(args.classes_png))
    dem = np.load(args.altura).astype(np.float32)
    agua10 = (np.load(args.agua) > 0).astype(np.uint8)
    urb = np.load(args.mapa_urbano) > 0
    cols = np.where(urb.any(axis=0))[0]
    ux1 = float((cols.max() + 1) * 10.0)
    urb_rect = Polygon([(500.0, 500.0), (ux1, 500.0), (ux1, 4500.0), (500.0, 4500.0)])
    ramal = json.load(open(args.ramal, encoding="utf-8")) \
        if os.path.exists(args.ramal) else {"faixa_poligono": [], "estruturas": [], "eixo": []}
    faixa_polys = []
    for ring in ramal.get("faixa_poligono", []):
        faixa_polys.append(Polygon(ring))
    faixa_union = None
    if faixa_polys:
        from shapely.ops import unary_union
        faixa_union = unary_union(faixa_polys)

    gy, gx = np.gradient(dem, 10.0, 10.0)
    slope = np.hypot(gx, gy)
    dist_agua = cv2.distanceTransform(1 - agua10, cv2.DIST_L2, 5) * 10.0

    def cell(x, y):
        return (min(499, max(0, int((MAP_M - y) // 10.0))),
                min(499, max(0, int(x // 10.0))))

    def em_agua(x, y):
        r, c = cell(x, y)
        return int(cls[min(4999, max(0, 5000 - int(round(y)))),
                       min(4999, max(0, int(round(x))))]) == 1

    def decl_at(x, y):
        r, c = cell(x, y)
        return float(slope[r, c])

    def z_at(x, y):
        r, c = cell(x, y)
        return float(dem[r, c])

    def dist_agua_at(x, y):
        r, c = cell(x, y)
        return float(dist_agua[r, c])

    def fracao_agua(poly):
        minx, miny, maxx, maxy = [int(v) for v in poly.bounds]
        minx, miny = max(0, minx), max(0, miny)
        maxx, maxy = min(4999, maxx), min(4999, maxy)
        if maxx <= minx or maxy <= miny:
            return 1.0
        crop = (cls[5000 - maxy:5000 - miny, minx:maxx] == 1).astype(np.uint8)
        m = np.zeros(crop.shape, np.uint8)
        ext = np.array([[round(float(x)) - minx, maxy - round(float(y))]
                        for x, y in poly.exterior.coords], dtype=np.int32)
        if len(ext) >= 3:
            cv2.fillPoly(m, [ext], 1)
        tot = int(m.sum())
        return float((crop & m).sum()) / tot if tot else 1.0

    def em_terra(poly, max_frac=0.02):
        return fracao_agua(poly) <= max_frac

    def fora_proibido(poly, margem=0.0):
        if poly.intersects(urb_rect.buffer(margem)):
            return False
        if faixa_union is not None and poly.distance(faixa_union) < margem:
            return False
        return True

    def ponto_terra(x, y):
        if not em_agua(x, y):
            return (x, y)
        for r in (25, 50, 90, 140, 220, 320):
            for k in range(16):
                a = 2 * math.pi * k / 16
                nx_, ny_ = x + r * math.cos(a), y + r * math.sin(a)
                if 10 <= nx_ <= 4990 and 10 <= ny_ <= 4990 and not em_agua(nx_, ny_):
                    return (nx_, ny_)
        return (x, y)

    # ---------- margem da Usina (maior lago do leste) ----------
    agua1m = (cls == 1).astype(np.uint8)
    ncomp, lab, cstats, cen = cv2.connectedComponentsWithStats(agua1m, 8)
    melhor = None
    for i in range(1, ncomp):
        if cen[i][0] > 3000 and (melhor is None or cstats[i, 4] > cstats[melhor, 4]):
            melhor = i
    cy_row = int(round(cen[melhor][1]))
    linha_agua = np.where(lab[cy_row] == melhor)[0]
    margem_x = float(linha_agua.min())
    margem_y = MAP_M - cy_row
    log(f"Usina: margem oeste do lago em x={margem_x:.0f} y={margem_y:.0f}")
    # ponto do Ramal mais proximo da Usina (acesso + vies de sitio)
    est_pt = min(ramal.get("eixo", [{"x": 2250.0, "y": 2475.0}]),
                 key=lambda e: math.hypot(e["x"] - 2250.0, e["y"] - 2475.0),
                 default={"x": 2250.0, "y": 2475.0})

    estruturas = []

    def registra(eid, nome, tipo, quad, poly, meta=None):
        cenp = poly.centroid
        reg = {"id": eid, "nome": nome, "tipo": tipo, "quadrante": quad,
               "centro": [round(cenp.x, 1), round(cenp.y, 1)],
               "area_m2": round(float(poly.area), 1),
               "pts": [[round(float(x), 1), round(float(y), 1)]
                        for x, y in poly.exterior.coords[:-1]],
               "fracao_em_agua": round(fracao_agua(poly), 3)}
        if meta:
            reg.update(meta)
        estruturas.append(reg)
        return reg

    # ---------- complexo da Usina (superficie) ----------
    # UPD-404 (referencias do Mestre): a barragem NAO e um retangulo
    # plantado em terra ao lado do lago — ela FECHA a boca de uma baia:
    # corda mais curta sobre a agua entre duas pontas de terra, com o
    # reservatorio (lago) de um lado e, encostados no pe a jusante, a
    # casa de forca e o patio/subestacao; a estrada cruza a crista.
    # Busca deterministica no contorno do componente do lago.
    _cent_lago = (float(cen[melhor][0]), MAP_M - float(cen[melhor][1]))

    def _water_pt(x, y):
        _xi, _yi = int(round(x)), int(round(MAP_M - y))
        return bool(0 <= _xi < 5000 and 0 <= _yi < 5000
                    and lab[_yi, _xi] == melhor)

    def _land_frac(cx, cy, r):
        _xi, _yi = int(round(cx)), int(round(MAP_M - cy))
        _x0, _x1 = max(0, _xi - r), min(5000, _xi + r + 1)
        _y0, _y1 = max(0, _yi - r), min(5000, _yi + r + 1)
        _sub = lab[_y0:_y1, _x0:_x1]
        return float((_sub != melhor).mean()) if _sub.size else 0.0

    _comp_u8 = (lab == melhor).astype(np.uint8)
    _cnts, _ = cv2.findContours(_comp_u8, cv2.RETR_EXTERNAL,
                                cv2.CHAIN_APPROX_NONE)
    _cnt = max(_cnts, key=cv2.contourArea)[:, 0, :]
    _pts_margem = []
    for _i in range(0, len(_cnt), 12):
        _x, _y = float(_cnt[_i][0]), MAP_M - float(_cnt[_i][1])
        if _x < _cent_lago[0] - 250.0:
            _pts_margem.append((_x, _y))
    _sitio = None
    for _ia in range(len(_pts_margem)):
        _ax, _ay = _pts_margem[_ia]
        for _ib in range(_ia + 1, len(_pts_margem)):
            _bx, _by = _pts_margem[_ib]
            _L = math.hypot(_bx - _ax, _by - _ay)
            if _L < 130.0 or _L > 380.0:
                continue
            _mx, _my = (_ax + _bx) / 2.0, (_ay + _by) / 2.0
            if not _water_pt(_mx, _my):
                continue
            _ok = 0
            for _t in range(25):
                _s = _t / 24.0
                if _water_pt(_ax + (_bx - _ax) * _s, _ay + (_by - _ay) * _s):
                    _ok += 1
            if _ok / 25.0 < 0.85:
                continue
            _ux, _uy = (_bx - _ax) / _L, (_by - _ay) / _L
            _nx, _ny = -_uy, _ux
            if _nx * (_cent_lago[0] - _mx) + _ny * (_cent_lago[1] - _my) < 0:
                _nx, _ny = -_nx, -_ny
            if not _water_pt(_mx + _nx * 150.0, _my + _ny * 150.0):
                continue
            _jx, _jy = _mx - _nx * 95.0, _my - _ny * 95.0
            _jf = _land_frac(_jx, _jy, 45)
            if _jf < 0.80:
                continue
            _ea = (_ax - _ux * 28.0, _ay - _uy * 28.0)
            _eb = (_bx + _ux * 28.0, _by + _uy * 28.0)
            if _water_pt(*_ea) or _water_pt(*_eb):
                continue
            _ef = min(_land_frac(_ea[0], _ea[1], 28),
                      _land_frac(_eb[0], _eb[1], 28))
            if _ef < 0.55:
                continue
            if faixa_union is not None:
                _d_ramal = Point(_mx, _my).distance(faixa_union)
            else:
                _d_ramal = math.hypot(_mx - est_pt["x"], _my - est_pt["y"])
            _score = _L - 120.0 * _jf - 60.0 * _ef + 0.25 * _d_ramal
            if _sitio is None or _score < _sitio[0]:
                _sitio = (_score, _mx, _my, _ux, _uy, _nx, _ny, _L, _ea, _eb)
    if _sitio is not None:
        _, _mx, _my, _ux, _uy, _nx, _ny, _Ldam, _ea, _eb = _sitio
        _sitio_info = {"metodo": "corda_mais_curta_boca_de_baia",
                       "ponto_medio": [round(_mx, 1), round(_my, 1)],
                       "extremidades_terra": [[round(_ea[0], 1), round(_ea[1], 1)],
                                              [round(_eb[0], 1), round(_eb[1], 1)]],
                       "comprimento_corda_m": round(_Ldam, 1)}
    else:
        log("AVISO: sem boca de baia viavel; barragem na margem oeste (fallback)")
        _mx, _my, _ux, _uy, _nx, _ny, _Ldam = margem_x - 12.0, margem_y, 0.0, 1.0, 1.0, 0.0, 330.0
        _ea = (_mx, _my - _Ldam / 2.0)
        _eb = (_mx, _my + _Ldam / 2.0)
        _sitio_info = {"metodo": "fallback_margem_oeste",
                       "ponto_medio": [round(_mx, 1), round(_my, 1)],
                       "comprimento_corda_m": round(_Ldam, 1)}
    log(f"Usina (UPD-404): barragem no estrangulamento x={_mx:.0f} y={_my:.0f} "
        f"corda={_Ldam:.0f}m metodo={_sitio_info['metodo']}")
    _ang = math.atan2(_uy, _ux)
    _dx, _dy = -_nx, -_ny  # jusante (afasta do reservatorio)
    barragem = rect_poly(_mx, _my, _Ldam + 56.0, 26.0, _ang)
    if not barragem.is_valid:
        barragem = barragem.buffer(0)
    _usina_polys = [barragem]
    registra("USINA_BARRAGEM", "Barragem da Usina Atlantica", "usina_barragem",
             "SE", barragem,
             {"poi_canonico": "INFRA_USINA_ATLANTICA",
              "sitio": _sitio_info})

    def _coloca_rel(comp, prof, downs, lats, dist_min=2.0):
        for _down in downs:
            for _lat in lats:
                _cx = _mx + _ux * _lat + _dx * _down
                _cy = _my + _uy * _lat + _dy * _down
                _poly = rect_poly(_cx, _cy, comp, prof, _ang)
                if not _poly.is_valid:
                    _poly = _poly.buffer(0)
                _b = _poly.bounds
                if _b[0] < 10 or _b[1] < 10 or _b[2] > 4990 or _b[3] > 4990:
                    continue
                if not em_terra(_poly, 0.05) or not fora_proibido(_poly, 0.0):
                    continue
                if all(_poly.distance(_q) >= dist_min for _q in _usina_polys):
                    _usina_polys.append(_poly)
                    return _poly
        return None

    def _lats_ordem(vals, alvo):
        return sorted(vals, key=lambda v: abs(v - alvo))

    # casa de forca: encostada no pe da barragem, a jusante
    _lats_cf = _lats_ordem([float(v) for v in range(-160, 161, 40)][:9],
                           _ux * (est_pt["x"] - _mx) + _uy * (est_pt["y"] - _my) * 0.0)
    casa_forca = _coloca_rel(90.0, 34.0, [float(v) for v in range(34, 230, 12)],
                             _lats_cf)
    if casa_forca is None:
        casa_forca = rect_poly(_mx + _dx * 34.0, _my + _dy * 34.0, 90.0, 34.0, _ang)
        _usina_polys.append(casa_forca)
    registra("USINA_CASA_FORCA", "Casa de Forca da Usina Atlantica",
             "usina_casa_forca", "SE", casa_forca,
             {"poi_canonico": "INFRA_USINA_ATLANTICA"})
    # patio/subestacao: ao lado da casa de forca, mais a jusante
    _lat_est = _ux * (est_pt["x"] - _mx) + _uy * (est_pt["y"] - _my)
    patio = _coloca_rel(95.0, 55.0, [float(v) for v in range(95, 310, 12)],
                        _lats_ordem([float(v) for v in range(-200, 201, 40)],
                                    _lat_est))
    if patio is None:
        patio = rect_poly(_mx + _dx * 120.0, _my + _dy * 120.0, 95.0, 55.0, _ang)
        _usina_polys.append(patio)
    registra("USINA_PATIO", "Patio e Subestacao da Usina Atlantica",
             "usina_patio", "SE", patio, {"poi_canonico": "LOC_SE_USINA"})
    # vila operaria: fileiras a jusante, alinhadas ao eixo da barragem
    for vi in range(6):
        _down0 = 175.0 + (vi // 3) * 58.0
        _lat0 = -75.0 + (vi % 3) * 75.0
        poly = _coloca_rel(16.0, 12.0,
                           [_down0 + 14.0 * k for k in range(8)],
                           _lats_ordem([_lat0 + float(v) for v in range(-60, 61, 20)],
                                       _lat0),
                           dist_min=6.0)
        if poly is None:
            poly = rect_poly(_mx + _ux * _lat0 + _dx * _down0,
                             _my + _uy * _lat0 + _dy * _down0, 16.0, 12.0, _ang)
            _usina_polys.append(poly)
        registra(f"USINA_VILA_{vi + 1}", f"Casa da Vila Operaria {vi + 1} (Usina)",
                 "usina_vila", "SE", poly,
                 {"poi_canonico": "INFRA_USINA_ATLANTICA", "indice": vi + 1})
    # acesso: ramal -> patio -> casa de forca -> crista da barragem -> outra margem
    _longe = _ea if math.hypot(_ea[0] - est_pt["x"], _ea[1] - est_pt["y"]) >= \
        math.hypot(_eb[0] - est_pt["x"], _eb[1] - est_pt["y"]) else _eb
    _meio_ac = ((est_pt["x"] + patio.centroid.x) / 2.0,
                (est_pt["y"] + patio.centroid.y) / 2.0)
    acesso_wp = [(est_pt["x"], est_pt["y"]),
                 ponto_terra(*_meio_ac),
                 (patio.centroid.x, patio.centroid.y),
                 (casa_forca.centroid.x, casa_forca.centroid.y),
                 (_mx, _my),
                 _longe]
    acesso_line = LineString(chaikin_aberta(acesso_wp, 1))
    acesso_poly = acesso_line.buffer(5.0, resolution=2)
    if isinstance(acesso_poly, MultiPolygon):
        acesso_poly = max(acesso_poly.geoms, key=lambda p: p.area)
    registra("USINA_ACESSO", "Estrada de Acesso da Usina (do Ramal)",
             "usina_acesso", "SE", acesso_poly,
             {"poi_canonico": "INFRA_USINA_ATLANTICA"})

    # ---------- bunkers espalhados ----------
    def sorteia_ponto(quad, decl_max, dist_min_rs, tenta=4000):
        x0, y0, x1, y1 = QUADS[quad]
        for _ in range(tenta):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if em_agua(x, y) or dist_agua_at(x, y) < dist_min_rs:
                continue
            if decl_at(x, y) > decl_max:
                continue
            p = Point(x, y)
            if not fora_proibido(p.buffer(30.0), 10.0):
                continue
            if any(math.hypot(x - e["centro"][0], y - e["centro"][1]) < 180.0
                   for e in estruturas):
                continue
            return (x, y)
        return None

    bunker_nomes = {
        "NE": [("Bunker da Serra NE", "CAM_BUNKER_NE"),
               ("Bunker do Mirante Norte", None),
               ("Bunker do Bosque Norte", None),
               ("Bunker da Divisa NE", None),
               ("Bunker do Lago do Norte", None),
               ("Bunker Selado da Serra", None)],
        "SE": [("Bunker da Encosta SE", "CAM_BUNKER_ENCOSTA_SE"),
               ("Bunker do Lago da Usina", None),
               ("Bunker da Mata Sul", None),
               ("Bunker da Garganta SE", None),
               ("Bunker Selado da Encosta", None),
               ("Bunker do Rio SE", None)],
    }
    bunkers = {}
    for quad, n_necess in (("NE", args.bunkers_ne), ("SE", args.bunkers_se)):
        bunkers[quad] = []
        for bi in range(n_necess):
            colocado = False
            for _tent in range(60):
                pt = sorteia_ponto(quad, 0.45, 30.0, tenta=300)
                if pt is None:
                    continue
                poly = rect_poly(pt[0], pt[1], rng.uniform(11, 17),
                                 rng.uniform(7, 10), rng.uniform(0, math.pi))
                if not em_terra(poly, 0.02):
                    continue
                if any(poly.distance(Polygon(e["pts"])) < 150.0
                       for e in estruturas):
                    continue
                nome, canon = bunker_nomes[quad][bi % len(bunker_nomes[quad])]
                reg = registra(f"BUNKER_{quad}_{bi + 1}", nome, "bunker", quad,
                               poly, {"poi_canonico": canon} if canon else {})
                bunkers[quad].append(reg)
                colocado = True
                break
            if not colocado:
                log(f"AVISO: bunker {quad} #{bi + 1} nao coube em lugar valido")

    # ---------- trilhas ----------
    _cf = (casa_forca.centroid.x, casa_forca.centroid.y)
    trilhas_def = [
        ("TRA_01", "Trilha da Estacao ao Lago da Usina",
         [(est_pt["x"], est_pt["y"]),
          ponto_terra(est_pt["x"] + 180.0, est_pt["y"] - 120.0),
          ponto_terra(_cf[0] - 240.0, _cf[1] - 80.0),
          _cf]),
        ("TRA_02", "Trilha da Serra do Mar",
         [_cf,
          ponto_terra(_cf[0] - 40.0, _cf[1] + 320.0),
          ponto_terra(_cf[0] + 90.0, min(4850.0, _cf[1] + 750.0)),
          ponto_terra(_cf[0] + 180.0, min(4900.0, _cf[1] + 1250.0)),
          ponto_terra(_cf[0] + 240.0, min(4950.0, _cf[1] + 1900.0))]),
        ("TRA_03", "Circuito do Lago do Norte",
         [(2720.0, 4350.0), (2950.0, 4780.0), (3400.0, 4900.0),
          (3950.0, 4820.0), (4500.0, 4520.0), (4600.0, 4120.0),
          (4200.0, 3950.0), (3600.0, 4020.0), (3050.0, 4100.0),
          (2720.0, 4350.0)]),
    ]
    # T4 liga os 3 bunkers SE mais proximos da Usina (alcancaveis a pe)
    se_b = sorted(bunkers.get("SE", []),
                  key=lambda e: math.hypot(e["centro"][0] - casa_forca.centroid.x,
                                           e["centro"][1] - casa_forca.centroid.y))[:3]
    se_b = sorted(se_b, key=lambda e: -e["centro"][1])
    if len(se_b) >= 2:
        wp = [(casa_forca.centroid.x, casa_forca.centroid.y)]
        wp += [(e["centro"][0], e["centro"][1]) for e in se_b]
        wp.append((2680.0, 680.0))
        trilhas_def.append(("TRA_04", "Trilha dos Bunkers da Encosta", wp))
    trilhas = []
    trilhas_lines = []
    # roteamento A* sobre a grade de terra 10 m (nunca atravessa agua;
    # custo = 1 + declive*25 + encosto na margem): a reta autorada entre
    # waypoints cortava bracos de lago — medido e corrigido aqui
    import heapq
    custo_grid = (1.0 + slope * 8.0).astype(np.float32)
    # bloqueia pela agua do artefato 1 m (contorno suavizado, mais larga
    # que a mascara 10 m): trilha roteada nunca pisa no pixel de agua
    agua_cls10 = (cls.reshape(500, 10, 500, 10) == 1).any(axis=(1, 3))
    custo_grid[(agua10 > 0) | agua_cls10] = np.inf

    def celula_de(x, y):
        return (min(499, max(0, int((MAP_M - y) // 10.0))),
                min(499, max(0, int(x // 10.0))))

    def centro_celula(r, c):
        return (c * 10.0 + 5.0, MAP_M - (r * 10.0 + 5.0))

    def astar(a_xy, b_xy):
        (ra, ca), (rb, cb) = celula_de(*a_xy), celula_de(*b_xy)
        for margem in (60, 150, 300, 499):
            r_ = _astar_caixa(ra, ca, rb, cb, margem)
            if r_ is not None:
                return r_
        log(f"AVISO: A* sem caminho entre {a_xy} e {b_xy} (reta de emergencia)")
        return [a_xy, b_xy]

    def _astar_caixa(ra, ca, rb, cb, margem):
        r0 = max(0, min(ra, rb) - margem)
        r1 = min(500, max(ra, rb) + margem + 1)
        c0 = max(0, min(ca, cb) - margem)
        c1 = min(500, max(ca, cb) + margem + 1)
        W_, H_ = c1 - c0, r1 - r0
        g = np.full((H_, W_), np.inf, np.float32)
        pai = np.full((H_, W_), -1, np.int32)
        gr, gc = ra - r0, ca - c0
        tr_, tc = rb - r0, cb - c0
        g[gr, gc] = 0.0
        heap = [(math.hypot(tr_ - gr, tc - gc), 0.0, gr, gc)]
        viz = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
               (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
        while heap:
            _f, gcusto, r_, c_ = heapq.heappop(heap)
            if gcusto > g[r_, c_] + 1e-6:
                continue
            if r_ == tr_ and c_ == tc:
                break
            for dr, dc, mult in viz:
                nr, nc = r_ + dr, c_ + dc
                if not (0 <= nr < H_ and 0 <= nc < W_):
                    continue
                cc = custo_grid[nr + r0, nc + c0]
                if not np.isfinite(cc):
                    continue
                ng = gcusto + mult * float(cc)
                if ng < g[nr, nc]:
                    g[nr, nc] = ng
                    pai[nr, nc] = r_ * W_ + c_
                    heapq.heappush(heap, (ng + math.hypot(tr_ - nr, tc - nc),
                                          ng, nr, nc))
        caminho = []
        r_, c_ = tr_, tc
        if not np.isfinite(g[r_, c_]):
            return None
        while not (r_ == gr and c_ == gc):
            caminho.append(centro_celula(r_ + r0, c_ + c0))
            pidx = int(pai[r_, c_])
            if pidx < 0:
                break
            r_, c_ = divmod(pidx, W_)
        caminho.append(centro_celula(ra, ca))
        return list(reversed(caminho))

    for tid, tnome, wp in trilhas_def:
        wp2 = []
        for (x, y) in wp:
            wp2.append(ponto_terra(x, y))
        rota = []
        for a, b in zip(wp2[:-1], wp2[1:]):
            perna = astar(a, b)
            rota.extend(perna[:-1] if rota else perna)
        if wp2 and (not rota or rota[-1] != wp2[-1]):
            rota.append(wp2[-1])
        ls_bruta = LineString(rota)
        ls = ls_bruta.simplify(6.0, preserve_topology=False)
        # simplificacao nao pode reintroduzir agua: confere amostrado
        def _frac_eixo(linha):
            nn = max(2, int(linha.length / 5.0) + 1)
            return sum(1 for i in range(nn)
                       if em_agua(linha.interpolate(linha.length * i / (nn - 1)).x,
                                  linha.interpolate(linha.length * i / (nn - 1)).y)) / nn
        if _frac_eixo(ls) > 0.01:
            ls = ls_bruta.simplify(2.0, preserve_topology=False)
        if _frac_eixo(ls) > 0.01:
            ls = ls_bruta
        # amostras finais: nudge CURTO (<=25 m) so p/ recorte de quina de
        # celula; salto longo aqui criava corda sobre o braco do lago
        def nudge_curto(x, y):
            if not em_agua(x, y):
                return (x, y)
            for r in (5.0, 10.0, 15.0, 25.0):
                for k in range(16):
                    a = 2 * math.pi * k / 16
                    nx_, ny_ = x + r * math.cos(a), y + r * math.sin(a)
                    if 5 <= nx_ <= 4995 and 5 <= ny_ <= 4995 \
                            and not em_agua(nx_, ny_):
                        return (nx_, ny_)
            return ponto_terra(x, y)
        pts25 = []
        n_am = max(2, int(ls.length / 25.0) + 1)
        for i in range(n_am):
            p = ls.interpolate(ls.length * i / (n_am - 1))
            pts25.append(nudge_curto(p.x, p.y))
        ls = LineString(pts25)
        zs = [z_at(x, y) for x, y in pts25]
        ganho = sum(max(0.0, zs[i + 1] - zs[i]) for i in range(len(zs) - 1))
        poly = ls.buffer(1.8, resolution=1)
        if isinstance(poly, MultiPolygon):
            poly = max(poly.geoms, key=lambda p: p.area)
        # fracao do EIXO em agua (amostragem 5 m): a faixa de 3,6 m
        # encostada na margem conta na fracao do poligono, nao do eixo
        n5 = max(2, int(ls.length / 5.0) + 1)
        n_agua = 0
        for i in range(n5):
            p = ls.interpolate(ls.length * i / (n5 - 1))
            if em_agua(p.x, p.y):
                n_agua += 1
        trilhas.append({
            "id": tid, "nome": tnome,
            "pts": [[round(float(x), 1), round(float(y), 1)] for x, y in pts25],
            "z": [round(z, 1) for z in zs],
            "comprimento_m": round(float(ls.length), 1),
            "desnivel_positivo_m": round(ganho, 1),
            "poligono": [[round(float(x), 1), round(float(y), 1)]
                         for x, y in poly.exterior.coords[:-1]],
            "fracao_em_agua": round(n_agua / n5, 3),
            "fracao_faixa_em_agua": round(fracao_agua(poly), 3),
        })
        trilhas_lines.append(ls)
    trilhas_union = None
    if trilhas_lines:
        from shapely.ops import unary_union
        trilhas_union = unary_union(trilhas_lines)

    # ---------- cabanas de caca (junto as trilhas) ----------
    def ponto_perto_trilha():
        ls = rng.choice(trilhas_lines)
        s = rng.uniform(60, ls.length - 60)
        p = ls.interpolate(s)
        q = ls.interpolate(min(ls.length, s + 10))
        tx, ty = q.x - p.x, q.y - p.y
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        lado = rng.choice([1, -1])
        dist = rng.uniform(28, 95)
        return (p.x + nx * lado * dist, p.y + ny * lado * dist)

    for quad, n_necess in (("NE", args.cabanas_ne), ("SE", args.cabanas_se)):
        feitos = 0
        tent = 0
        while feitos < n_necess and tent < 400:
            tent += 1
            x, y = ponto_perto_trilha()
            if not (QUADS[quad][0] <= x <= QUADS[quad][2]
                    and QUADS[quad][1] <= y <= QUADS[quad][3]):
                continue
            if em_agua(x, y) or dist_agua_at(x, y) < 20.0 or decl_at(x, y) > 0.32:
                continue
            if trilhas_union is not None and trilhas_union.distance(Point(x, y)) < 22.0:
                continue
            if any(math.hypot(x - e["centro"][0], y - e["centro"][1]) < 250.0
                   for e in estruturas if e["tipo"] == "cabana_caca"):
                continue
            poly = rect_poly(x, y, rng.uniform(9, 13), rng.uniform(6, 8),
                             rng.uniform(0, math.pi))
            if not em_terra(poly, 0.02) or not fora_proibido(poly, 5.0):
                continue
            feitos += 1
            registra(f"CABANA_{quad}_{feitos}", f"Cabana de Caca {quad}-{feitos}",
                     "cabana_caca", quad, poly)

    # ---------- campings (claros planos perto de trilha/agua) ----------
    for quad, n_necess in (("NE", args.campings_ne), ("SE", args.campings_se)):
        feitos = 0
        tent = 0
        while feitos < n_necess and tent < 500:
            tent += 1
            if rng.random() < 0.6:
                x, y = ponto_perto_trilha()
                x += rng.uniform(-60, 60)
                y += rng.uniform(-60, 60)
            else:
                x0, y0, x1, y1 = QUADS[quad]
                x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if not (QUADS[quad][0] <= x <= QUADS[quad][2]
                    and QUADS[quad][1] <= y <= QUADS[quad][3]):
                continue
            if em_agua(x, y) or decl_at(x, y) > 0.18:
                continue
            dw = dist_agua_at(x, y)
            if dw < 15.0 or dw > 400.0:
                continue
            if trilhas_union is not None and trilhas_union.distance(Point(x, y)) < 18.0:
                continue
            if any(math.hypot(x - e["centro"][0], y - e["centro"][1]) < 200.0
                   for e in estruturas if e["tipo"] == "camping"):
                continue
            raio = rng.uniform(12, 20)
            nv = 10
            fat = [rng.uniform(0.75, 1.25) for _ in range(nv)]
            pts = [(x + raio * fat[i] * math.cos(2 * math.pi * i / nv),
                    y + raio * fat[i] * math.sin(2 * math.pi * i / nv))
                   for i in range(nv)]
            poly = Polygon(pts)
            if not em_terra(poly, 0.02) or not fora_proibido(poly, 5.0):
                continue
            feitos += 1
            registra(f"CAMPING_{quad}_{feitos}", f"Area de Camping {quad}-{feitos}",
                     "camping", quad, poly)

    # ---------- saidas ----------
    selvagem = {
        "etapa": "areas selvagens guiadas (CityGenMapPlan etapa 9.7)",
        "seed": args.seed, "ativo": True,
        "parametros": {"bunkers_ne": args.bunkers_ne,
                       "bunkers_se": args.bunkers_se,
                       "cabanas_ne": args.cabanas_ne,
                       "cabanas_se": args.cabanas_se,
                       "campings_ne": args.campings_ne,
                       "campings_se": args.campings_se,
                       "largura_trilha_m": 3.6},
        "ancoras": {"usina_margem_lago": [round(_mx, 1), round(_my, 1)],
                    "usina_barragem": _sitio_info},
        "trilhas": trilhas,
        "estruturas": estruturas,
    }
    with open(os.path.join(args.out, "selvagem.json"), "w", encoding="utf-8") as f:
        json.dump(selvagem, f, ensure_ascii=False)
    ov_urb = sum(Polygon(e["pts"]).intersection(urb_rect).area
                 for e in estruturas)
    ov_ramal = 0.0
    if faixa_union is not None:
        ov_ramal = sum(Polygon(e["pts"]).intersection(faixa_union).area
                       for e in estruturas if e["tipo"] != "usina_acesso")
    from collections import Counter
    stats = {
        "etapa": "areas selvagens guiadas (CityGenMapPlan etapa 9.7)",
        "seed": args.seed, "ativo": True,
        "resumo": {
            "trilhas": len(trilhas),
            "comprimento_trilhas_m": round(sum(t["comprimento_m"] for t in trilhas), 1),
            "estruturas": len(estruturas),
            "por_tipo": dict(Counter(e["tipo"] for e in estruturas)),
            "por_quadrante": dict(Counter(e["quadrante"] for e in estruturas)),
        },
        "usina_sitio": _sitio_info,
        "trilhas_detalhe": [{"nome": t["nome"],
                             "comprimento_m": t["comprimento_m"],
                             "desnivel_positivo_m": t["desnivel_positivo_m"],
                             "fracao_em_agua": t["fracao_em_agua"]}
                            for t in trilhas],
        "validacao": {
            "sobreposicao_com_zona_urbana_m2": round(float(ov_urb), 2),
            "sobreposicao_com_faixa_ramal_m2": round(float(ov_ramal), 2),
            "estruturas_em_agua": [{"id": e["id"], "fracao": e["fracao_em_agua"]}
                                   for e in estruturas
                                   if e["fracao_em_agua"] > 0.05
                                   and e["tipo"] != "usina_barragem"],
            "barragens_sobre_agua": [{"id": e["id"], "fracao_em_agua": e["fracao_em_agua"]}
                                     for e in estruturas
                                     if e["tipo"] == "usina_barragem"],
        },
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"trilhas={len(trilhas)} ({stats['resumo']['comprimento_trilhas_m']}m) "
        f"estruturas={len(estruturas)} ov_urbano={ov_urb:.1f} ov_ramal={ov_ramal:.1f}")

    # ---------- previews ----------
    from PIL import Image, ImageDraw
    lots_pos = []
    p_lots = os.path.join(ROOT, "data", "mapa_city", "ruas_emergentes",
                          "lotes_pos_ruas.json")
    if os.path.exists(p_lots):
        lots_pos = json.load(open(p_lots, encoding="utf-8"))

    def desenha(x0, y0, x1, y1, scale, nome):
        w_px = int((x1 - x0) * scale)
        h_px = int((y1 - y0) * scale)
        img = Image.new("RGB", (w_px, h_px), (16, 24, 18))
        d = ImageDraw.Draw(img)
        def T(x, y):
            return ((x - x0) * scale, (y1 - y) * scale)
        r0 = int((MAP_M - y1) // 10)
        r1 = int((MAP_M - y0) // 10)
        c0 = int(x0 // 10)
        c1 = int(x1 // 10)
        for r in range(r0, r1, 2):
            for c in range(c0, c1, 2):
                if agua10[r, c] > 0:
                    px = (c * 10 - x0) * scale
                    py = (y1 - (MAP_M - r * 10)) * scale
                    d.rectangle([px, py, px + 20 * scale, py + 20 * scale],
                                fill=(60, 130, 210))
        for l in lots_pos:
            pts = [T(float(x), float(y)) for x, y in l["pts"]]
            if any(0 <= px < w_px and 0 <= py < h_px for px, py in pts):
                d.polygon(pts, fill=(215, 190, 150), outline=(30, 30, 30))
        if faixa_union is not None:
            for pg in (faixa_polys):
                d.polygon([T(float(x), float(y)) for x, y in pg.exterior.coords],
                          fill=(255, 140, 0))
        for t in trilhas:
            d.line([T(float(x), float(y)) for x, y in t["pts"]],
                   fill=CORES["trilha"], width=max(1, int(round(3.6 * scale))),
                   joint="curve")
        for e in estruturas:
            cor = CORES["usina"] if e["tipo"].startswith("usina") \
                else CORES.get(e["tipo"], (200, 200, 200))
            pts = [T(float(x), float(y)) for x, y in e["pts"]]
            d.polygon(pts, fill=cor, outline=(0, 0, 0))
            cx, cy = T(e["centro"][0], e["centro"][1])
            if 0 <= cx < w_px and 0 <= cy < h_px:
                d.text((cx + 3, cy - 4), e["nome"][:30], fill=(255, 255, 0))
        for t in trilhas:
            mx, my = t["pts"][len(t["pts"]) // 2]
            px, py = T(float(mx), float(my))
            if 0 <= px < w_px and 0 <= py < h_px:
                d.text((px + 3, py - 4), t["nome"][:30], fill=(255, 240, 180))
        d.rectangle([T(2600.0, 5000.0), T(5000.0, 2500.0)],
                    outline=(255, 230, 0), width=2)
        d.rectangle([T(2600.0, 2500.0), T(5000.0, 0.0)],
                    outline=(255, 230, 0), width=2)
        d.rectangle([T(500.0, 4500.0), T(ux1, 500.0)],
                    outline=(255, 255, 255), width=2)
        img.save(os.path.join(args.preview_dir, nome))
        log(f"preview {nome} {w_px}x{h_px}")
    desenha(0.0, 0.0, MAP_M, MAP_M, 0.25, "preview_selvagem_completo.png")
    desenha(2400.0, 2400.0, 5000.0, 5000.0, 0.5, "preview_selvagem_ne.png")
    desenha(2400.0, 0.0, 5000.0, 2600.0, 0.5, "preview_selvagem_se.png")


if __name__ == "__main__":
    main()
