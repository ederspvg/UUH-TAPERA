#!/usr/bin/env python3
"""Etapa 10 do CityGenMapPlan — Mapa de pixels 1 m (guia para a Godot).

Rasteriza a planta congelada (etapa 9: lotes_pos_ruas + trechos de rua
clipados ao nao-lote) numa grade 5000x5000 (1 px = 1 m, linha 0 = norte):
mapa de classes paletizado (agua, avenidas, ruas internas/faixas,
perimetro experimental, lotes por schema/abandonado, vazio urbano,
fora da zona) + mapa de altura 16 bits NA MESMA GRADE (DEM de 10 m
subido com detalhe procedural deterministico; plataforma basica por
lote = mediana do DEM com transicao de --transicao-plataforma-m ate a
borda). Saidas em data/mapa_city/pixel_map_1m/: mapa_classes_1m.png,
mapa_altura_1m_16bit.png, legenda.json, stats.json + previews.
O vetor continua sendo a fonte da verdade; o pixel e derivado.
"""
import argparse
import json
import math
import os
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Polygon, Point

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 5000
CELL10 = 10.0

# Paleta categorica de alto contraste (UPD-391, critica do Mestre):
# matizes separados + luminancias distintas por familia (lotes claros
# vs vias saturadas escuras vs agua azul), estilo Okabe-Ito. A mesma
# paleta e a base dos 3 temas do HTML.
CLASSES = [
    (0, "fora_da_zona_urbana", (38, 51, 42)),
    (1, "agua", (0, 114, 178)),
    (2, "vazio_urbano", (157, 179, 138)),
    # UPD-395 (ordem do Mestre): rua e UM elemento so no mapa de pixels —
    # avenida comum/especial, rua interna, faixa de fileira e perimetro sao
    # todos RUA (asfalto). A origem (formiga comum/especial/recorte) segue
    # apenas como metadado vetorial das etapas 9/9.5, nao como classe pintada.
    (3, "rua", (110, 110, 110)),
    # UPD-401: travessia sobre a agua e PONTE (deck), nao rua cortada
    (4, "ponte", (150, 105, 55)),
    (5, "lote_residencial_denso", (195, 178, 224)),
    (6, "lote_residencial", (245, 203, 167)),
    (7, "lote_comercial", (214, 69, 51)),
    (8, "lote_publico_grandes", (127, 163, 200)),
    (9, "lote_unico", (196, 139, 60)),
    (10, "lote_equipamento", (126, 79, 163)),
    (11, "lote_abandonado", (107, 79, 58)),
    (12, "via_ferrea", (176, 125, 43)),
    (13, "lote_ferroviario", (74, 74, 82)),
    (14, "area_usina", (62, 107, 140)),
    (15, "bunker_superficie", (122, 132, 80)),
    (16, "trilha", (245, 197, 66)),
    (17, "camping", (127, 209, 174)),
    (18, "cabana_caca", (138, 90, 51)),
]
CID = {nome: cid for cid, nome, _c in CLASSES}


def log(msg):
    print(f"[PIXEL1M] {msg}", flush=True)


def to_px(pts):
    return np.array([(int(round(x)), int(round(N - y))) for x, y in pts],
                    dtype=np.int32)


def rasterize(classmap, polys_rings, value, first_cls=None, confusao=None):
    """Pinta poligonos (lista de [exterior, buracos...]) via bbox.

    Com first_cls/confusao: audita sobreposicao — registra a primeira
    classe pintada por pixel e conta pixels onde outra classe sobrescreve
    (par primeira->final em confusao, codigo primeira*32+final)."""
    for rings in polys_rings:
        if not rings:
            continue
        ext = to_px([(float(x), float(y)) for x, y in rings[0]])
        if len(ext) < 3:
            continue
        x0 = max(0, int(ext[:, 0].min()))
        x1 = min(N - 1, int(ext[:, 0].max()))
        y0 = max(0, int(ext[:, 1].min()))
        y1 = min(N - 1, int(ext[:, 1].max()))
        if x1 < x0 or y1 < y0:
            continue
        m = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
        off = np.array([[-x0, -y0]], dtype=np.int32).reshape(1, 1, 2)
        cv2.fillPoly(m, [ext + off], 1)
        for hole in rings[1:]:
            hp = to_px([(float(x), float(y)) for x, y in hole])
            if len(hp) >= 3:
                cv2.fillPoly(m, [hp + off], 0)
        sub = classmap[y0:y1 + 1, x0:x1 + 1]
        if first_cls is not None:
            subf = first_cls[y0:y1 + 1, x0:x1 + 1]
            sel = m > 0
            novo = sel & (subf < 0)
            subf[novo] = value
            if confusao is not None:
                conf = sel & (subf >= 0) & (subf != value)
                if conf.any():
                    codes = subf[conf].astype(int) * 32 + int(value)
                    confusao[:] += np.bincount(codes, minlength=1024)
        sub[m > 0] = value


def chaikin(pts, iters=2):
    pts = [(float(x), float(y)) for x, y in pts]
    for _ in range(iters):
        out = []
        n = len(pts)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        pts = out
    return pts


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 10: mapa de pixels 1 m")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--lotes-pos", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "streets.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "mapa_city", "pixel_map_1m"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "mapa_city", "pixel_map_1m"))
    ap.add_argument("--detalhe-amplitude-m", type=float, default=0.35)
    ap.add_argument("--transicao-plataforma-m", type=float, default=15.0)
    ap.add_argument("--perimetro", action=argparse.BooleanOptionalAction,
                    default=False)
    ap.add_argument("--perimetro-largura-m", type=float, default=12.0)
    ap.add_argument("--ramal", default=os.path.join(
        ROOT, "data", "mapa_city", "ramal", "ramal.json"))
    ap.add_argument("--no-ramal", action="store_true",
                    help="desliga a camada do Ramal (etapa 9.6) no pixel")
    ap.add_argument("--selvagem", default=os.path.join(
        ROOT, "data", "mapa_city", "selvagem", "selvagem.json"))
    ap.add_argument("--no-selvagem", action="store_true",
                    help="desliga as areas selvagens (etapa 9.7) no pixel")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    lots = json.load(open(args.lotes_pos, encoding="utf-8"))
    streets = json.load(open(args.streets, encoding="utf-8"))
    urban = np.load(args.mapa_urbano) > 0
    rows = np.where(urban.any(axis=1))[0]
    cols = np.where(urban.any(axis=0))[0]
    ux0, ux1 = int(cols.min() * CELL10), int((cols.max() + 1) * CELL10)
    uy1, uy0 = int(N - rows.min() * CELL10), int(N - (rows.max() + 1) * CELL10)

    # ---------- mapa de classes ----------
    cm = np.full((N, N), CID["fora_da_zona_urbana"], np.uint8)
    # dentro da zona urbana: vazio urbano base
    cm[N - uy1:N - uy0, ux0:ux1] = CID["vazio_urbano"]
    # auditoria de sobreposicao na pintura (primeira classe por pixel)
    first_cls = np.full((N, N), -1, np.int8)
    confusao = np.zeros(1024, np.int64)

    # agua: contornos da mascara 10 m suavizados (Chaikin) rasterizados a 1 m
    agua = (np.load(args.agua) > 0).astype(np.uint8)
    contornos, _h = cv2.findContours(agua, cv2.RETR_EXTERNAL,
                                     cv2.CHAIN_APPROX_SIMPLE)
    agua_rings = []
    for c in contornos:
        pts = [(float(p[0][0]) * CELL10 + CELL10 / 2.0,
                N - float(p[0][1]) * CELL10 - CELL10 / 2.0) for p in c]
        if len(pts) >= 6:
            pts = pts + [pts[0]]
            approx = cv2.approxPolyDP(
                np.array(pts, dtype=np.float32).reshape(-1, 1, 2), 15.0, True)
            flat = [(float(p[0][0]), float(p[0][1])) for p in approx]
            flat = chaikin(flat, 2)
            agua_rings.append([[ [x, y] for x, y in flat ]])
    rasterize(cm, agua_rings, CID["agua"], first_cls, confusao)
    log(f"agua: {len(agua_rings)} contornos")
    _agua_snapshot = cm == CID["agua"]  # UPD-397: rua nunca cobre a agua
    try:
        _agua10_up = np.repeat(np.repeat(
            np.load(args.agua) > 0, 10, axis=0), 10, axis=1)
    except Exception:
        _agua10_up = _agua_snapshot

    # ruas: TODOS os trechos-fonte pintam na unica classe "rua" (UPD-395);
    # a ordem entre classes-fonte vira irrelevante (mesmo elemento). A lista
    # segue so para agrupar/log e para a identidade trecho_id abaixo.
    trechos = streets.get("trechos_fonte", [])
    por_classe = {}
    for t in trechos:
        por_classe.setdefault(t["classe"], []).extend(t["poligono"])
    ordem_ruas = ["faixa_fileira", "rua_interna", "avenida_comum",
                  "avenida_especial"]
    for classe in ordem_ruas:
        lst = por_classe.get(classe, [])
        if lst:
            rasterize(cm, lst, CID["rua"], first_cls, confusao)
            log(f"rua (fonte {classe}): {len(lst)} trechos")
    # UPD-408: decks da etapa 9 NAO pintam mais direto (o contorno
    # deles, de outra reconstrucao da agua, nascia deslocado e pintava
    # marrom em terra); viram mascara-criterio para o teste topologico
    # de componentes, apos os lotes (abaixo).
    _pontes_px = streets.get("pontes", [])
    _deck_mask = np.zeros((N, N), np.uint8)
    if _pontes_px:
        rasterize(_deck_mask,
                  [_poly for p in _pontes_px for _poly in p["poligono"]], 1)
        log(f"pontes etapa9 (criterio): {len(_pontes_px)} trechos")

    # ramal (etapa 9.6): faixa antes dos lotes; estruturas entram ao fim
    # da lista de lotes (indices de lote_id existentes preservados)
    ramal = None
    if not args.no_ramal and os.path.exists(args.ramal):
        _r = json.load(open(args.ramal, encoding="utf-8"))
        if _r.get("ativo"):
            ramal = _r
            for ring in ramal["faixa_poligono"]:
                rasterize(cm, [[ring]], CID["via_ferrea"],
                          first_cls, confusao)
            for e in ramal["estruturas"]:
                lots.append({
                    "id": e["id"], "schema": "ferroviario",
                    "area_m2": e["area_m2"], "pts": e["pts"],
                    "frente_pts": e["frente_pts"],
                    "classe_rua": "via_ferrea", "disposicao": "com_rua",
                    "porte": e["tipo"],
                })
            log(f"ramal: faixa + {len(ramal['estruturas'])} estruturas")

    # areas selvagens (etapa 9.7): estruturas viram lotes ao fim da lista
    # (lote_id preserva indices); trilhas/campings pintam apos os lotes
    selvagem = None
    if not args.no_selvagem and os.path.exists(args.selvagem):
        _s = json.load(open(args.selvagem, encoding="utf-8"))
        if _s.get("ativo"):
            selvagem = _s
            _mapa_schema = {"bunker": "selvagem_bunker",
                            "cabana_caca": "selvagem_cabana"}
            for e in selvagem["estruturas"]:
                sch = ("selvagem_usina" if e["tipo"].startswith("usina")
                       else _mapa_schema.get(e["tipo"]))
                if sch is None:
                    continue  # camping: area de classe, nao lote
                lots.append({
                    "id": e["id"], "schema": sch, "area_m2": e["area_m2"],
                    "pts": e["pts"], "frente_pts": None,
                    "classe_rua": "trilha", "disposicao": "com_rua",
                    "porte": e["tipo"],
                })
            log(f"selvagem: {len(selvagem['estruturas'])} estruturas, "
                f"{len(selvagem['trilhas'])} trilhas")

    # lotes (pos-tratamentos da etapa 9)
    schema_cls = {
        "residencial_denso": "lote_residencial_denso",
        "residencial": "lote_residencial",
        "comercial": "lote_comercial",
        "publico_grandes": "lote_publico_grandes",
        "unico": "lote_unico",
        "equipamento": "lote_equipamento",
        "ferroviario": "lote_ferroviario",
        "selvagem_usina": "area_usina",
        "selvagem_bunker": "bunker_superficie",
        "selvagem_cabana": "cabana_caca",
    }
    por_schema = {}
    for l in lots:
        nome = ("lote_abandonado" if l.get("disposicao") == "abandonado"
                else schema_cls.get(l["schema"], "lote_unico"))
        por_schema.setdefault(nome, []).append([l["pts"]])
    # UPD-397: anel do perimetro antes dos lotes (lote sobrescreve o anel)
    # e agua reposta sobre a classe rua (rua x agua = 0 por construcao)
    if args.perimetro:
        w = int(round(args.perimetro_largura_m))
        anel = Polygon([(ux0, uy0), (ux1, uy0), (ux1, uy1), (ux0, uy1)]).difference(
            Polygon([(ux0 + w, uy0 + w), (ux1 - w, uy0 + w),
                     (ux1 - w, uy1 - w), (ux0 + w, uy1 - w)]))
        rings_anel = [[[ [x, y] for x, y in ring.coords] ]
                      for ring in [anel.exterior] + list(anel.interiors)]
        rasterize(cm, [[rings_anel[0][0], rings_anel[1][0]]],
                  CID["rua"], None, None)
        # UPD-403: sem repor agua sobre o anel — a repintura rua∩agua ->
        # ponte (abaixo, apos os lotes) cobre o anel como cobre as fontes
    for nome, lst in por_schema.items():
        rasterize(cm, lst, CID[nome], first_cls, confusao)
    log(f"lotes pintados: {len(lots)}")

    if selvagem is not None:
        for t in selvagem["trilhas"]:
            rasterize(cm, [[t["poligono"]]], CID["trilha"],
                      first_cls, confusao)
        camps = [[e["pts"]] for e in selvagem["estruturas"]
                 if e["tipo"] == "camping"]
        if camps:
            rasterize(cm, camps, CID["camping"], first_cls, confusao)

    # UPD-408 (prints recorrentes do Mestre): ponte decidida por
    # COMPONENTE topologico no raster — cada componente de
    # rua-sobre-agua vira ponte se (a) toca duas massas de rua em terra
    # desconectadas numa janela local de 60 m (travessia), ou
    # (b) intersecta deck verificado pelo eixo da etapa 9, ou
    # (c) avanca >=18 m sobre a agua longe da terra (terminal/pier).
    # Cunhas de curva/margem tocam 1 massa so e ficam a <18 m da terra:
    # seguem RUA. Nada de deck deslocado: pinta so pixel de agua.
    _mask_rua_agua = (cm == CID["rua"]) & _agua_snapshot
    _n_ponte_repintura = 0
    _ponte_crit = {"topologico": 0, "deck_eixo": 0, "terminal": 0}
    _ncomp, _lab, _cstats, _cen = cv2.connectedComponentsWithStats(
        _mask_rua_agua.astype(np.uint8), 8)
    _land_global = (cm == CID["rua"]) & ~_agua_snapshot
    _kern3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    for _ci in range(1, _ncomp):
        if _cstats[_ci, cv2.CC_STAT_AREA] < 15:
            continue
        _comp = (_lab == _ci)
        _bx, _by, _bw, _bh = (int(_cstats[_ci, cv2.CC_STAT_LEFT]),
                              int(_cstats[_ci, cv2.CC_STAT_TOP]),
                              int(_cstats[_ci, cv2.CC_STAT_WIDTH]),
                              int(_cstats[_ci, cv2.CC_STAT_HEIGHT]))
        _x0, _y0 = max(0, _bx - 60), max(0, _by - 60)
        _x1, _y1 = min(N, _bx + _bw + 60), min(N, _by + _bh + 60)
        _land_win = _land_global[_y0:_y1, _x0:_x1]
        _nl, _llab = cv2.connectedComponents(
            _land_win.astype(np.uint8), 8)
        _comp_win = _comp[_y0:_y1, _x0:_x1]
        _dil = cv2.dilate(_comp_win.astype(np.uint8), _kern3) > 0
        _tocadas = {int(v) for v in np.unique(_llab[_dil & _land_win])} - {0}
        _dist = cv2.distanceTransform(
            (~_land_win).astype(np.uint8), cv2.DIST_L2, 5)
        _far = float(_dist[_comp_win].max()) if _comp_win.any() else 0.0
        _tem_deck = bool(_deck_mask is not None and _deck_mask[_comp].any())
        # UPD-409: teto de largura — travessia estimada (2×dist. máx. à
        # terra) acima de 70 m sem deck do eixo nao vira ponte: rua
        # cruzando agua larga demais e artefato de fonte/extracao, nao
        # ponte (o permitido das formigas e 50 m; os 70 dao a folga de
        # travessia diagonal — o anel do perimetro cruzava 100-500 m).
        _crit = None
        if _far * 2.0 > 70.0 and not _tem_deck:
            _ponte_crit["largos_rejeitados"] = _ponte_crit.get("largos_rejeitados", 0) + 1
        elif len(_tocadas) >= 2:
            _crit = "topologico"
        elif _tem_deck:
            _crit = "deck_eixo"
        elif _far >= 18.0:
            _crit = "terminal"
        if _crit:
            # UPD-408b: componente pode fundir travessia + trecho ao
            # longo da margem; so o NUCLEO espesso (abertura 9x9 =
            # largura de rua) e o entorno de 18 m pintam ponte — a
            # faixa longitudinal fina some na abertura.
            _core = np.zeros_like(_comp, dtype=np.uint8)
            for _k in (17, 9):
                _core = cv2.morphologyEx(
                    _comp.astype(np.uint8), cv2.MORPH_OPEN,
                    cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (_k, _k)))
                if _core.any():
                    break
            if _core.any():
                _pinta = _comp & (cv2.dilate(
                    _core, cv2.getStructuringElement(
                        cv2.MORPH_ELLIPSE, (37, 37))) > 0)
            else:
                _pinta = _comp
            cm[_pinta] = CID["ponte"]
            _n_ponte_repintura += int(_pinta.sum())
            _ponte_crit[_crit] += 1
    log(f"ponte (componentes topologicos): {_n_ponte_repintura} px {_ponte_crit}")
    # poligonos do resultado p/ o HTML desenhar exatamente este marrom
    _ponte_mask_final = (cm == CID["ponte"]).astype(np.uint8)
    _cnts, _ = cv2.findContours(_ponte_mask_final, cv2.RETR_EXTERNAL,
                                cv2.CHAIN_APPROX_SIMPLE)
    _ponte_rings = []
    for _c in _cnts:
        if cv2.contourArea(_c) < 15:
            continue
        _ring = [[int(p[0][0]), int(N - p[0][1])] for p in _c]
        if len(_ring) >= 3:
            _ponte_rings.append(_ring)
    with open(os.path.join(args.out, "ponte_restrita.json"), "w",
              encoding="utf-8") as _f:
        json.dump({"descricao": "contornos da classe ponte do pixel "
                                "(decisao topologica UPD-408); coordenadas "
                                "canonicas [x leste, y norte do sul] em m",
                   "poligonos": _ponte_rings}, _f, ensure_ascii=False)
    log(f"ponte: {len(_ponte_rings)} poligonos exportados p/ HTML")

    mask_ruas = cm == CID["rua"]
    cont_por_classe = {nome: int((cm == cid).sum()) for cid, nome, _c in CLASSES}
    # UPD-397: auditoria rua x agua (meta 0; mascara 10 m de referencia)
    _rua_x_agua = 0
    try:
        _ag10 = np.load(args.agua) > 0
        _ag_up = np.repeat(np.repeat(_ag10, 10, axis=0), 10, axis=1)
        _rua_x_agua = int(((cm == CID["rua"]) & _ag_up).sum())
    except Exception:
        pass

    # ---------- rasters de identidade (1 px = no maximo 1 lote / 1 trecho) ----------
    lote_id = np.zeros((N, N), np.uint16)
    for ii, l in enumerate(lots):
        rasterize(lote_id, [[l["pts"]]], ii + 1)
    trecho_id = np.zeros((N, N), np.uint16)
    for classe in ordem_ruas:
        for ti, t in enumerate(trechos):
            if t["classe"] == classe:
                rasterize(trecho_id, t["poligono"], ti + 1)
    # trecho -> rua-cadeia (centroide do trecho -> aresta mais proxima)
    nos_g = {n["id"]: (float(n["x"]), float(n["y"]))
             for n in streets["grafo"]["nos"]}
    seg_arestas = []
    for e in streets["grafo"]["arestas"]:
        # polilinha guardada (avenida inteira/ramo); de-para era corda (UPD-384)
        seg_arestas.append(LineString(e["pts"]) if e.get("pts") else
                           LineString([nos_g[e["de"]], nos_g[e["para"]]]))
    from shapely.strtree import STRtree as _ST
    tree_seg = _ST(seg_arestas)
    aresta_rua_map = {}
    for r in streets["ruas"]:
        for ei in r["arestas"]:
            aresta_rua_map[ei] = r["id"]
    trecho_para_rua = {}
    for ti, t in enumerate(trechos):
        if not t["poligono"] or not t["poligono"][0]:
            continue
        ring0 = t["poligono"][0][0]
        cx = sum(p[0] for p in ring0) / len(ring0)
        cy = sum(p[1] for p in ring0) / len(ring0)
        j = int(tree_seg.nearest(Point(cx, cy)))
        trecho_para_rua[str(ti)] = aresta_rua_map.get(j)

    # ---------- fidelidade vetor x pixel ----------
    bc = np.bincount(lote_id.ravel(), minlength=len(lots) + 1)
    diffs = []
    for ii, l in enumerate(lots):
        vet = float(l["area_m2"])
        if vet > 0:
            diffs.append(abs(int(bc[ii + 1]) - vet) / vet)
    cent_ok = 0
    front_ok = 0
    front_tot = 0
    ruas_cls = {CID["rua"], CID["via_ferrea"]}
    for l in lots:
        poly = Polygon(l["pts"])
        c = poly.centroid
        col = min(N - 1, max(0, int(round(c.x))))
        row = min(N - 1, max(0, int(round(N - c.y))))
        esperado = (CID["lote_abandonado"] if l.get("disposicao") == "abandonado"
                    else CID[schema_cls.get(l["schema"], "lote_unico")])
        if int(cm[row, col]) == esperado:
            cent_ok += 1
        if l.get("frente_pts") and l.get("disposicao") == "com_rua":
            (x1, y1), (x2, y2) = l["frente_pts"]
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            dx, dy = x2 - x1, y2 - y1
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = dy / ln, -dx / ln
            if nx * (mx - c.x) + ny * (my - c.y) < 0:
                nx, ny = -nx, -ny
            scol = min(N - 1, max(0, int(round(mx + nx))))
            srow = min(N - 1, max(0, int(round(N - (my + ny)))))
            front_tot += 1
            if int(cm[srow, scol]) in ruas_cls:
                front_ok += 1
    from collections import Counter as _Counter
    _nomes_cls = {cid: nome for cid, nome, _c in CLASSES}
    sobreposicoes = {
        f"{_nomes_cls[a // 32]}->{_nomes_cls[a % 32]}": int(v)
        for a, v in enumerate(confusao) if v > 0 and a // 32 in _nomes_cls
    }
    fidelidade = {
        "lote_area_raster_vs_vetor_media_pct": round(
            100.0 * float(np.mean(diffs)), 2) if diffs else None,
        "lote_area_raster_vs_vetor_max_pct": round(
            100.0 * float(np.max(diffs)), 2) if diffs else None,
        "centroides_na_classe_certa": f"{cent_ok}/{len(lots)}",
        "frentes_com_rua_amostra_em_rua": f"{front_ok}/{front_tot}",
        "sobreposicoes_primeira_pintura_px": sobreposicoes,
    }

    # ---------- mapa de altura 1 m (mesma grade) ----------
    dem10 = np.load(args.altura).astype(np.float32)
    h_up = cv2.resize(dem10, (N, N), interpolation=cv2.INTER_CUBIC)
    detalhe = np.zeros((N, N), np.float32)
    amp_total = 0.0
    for i, gsz in enumerate((16, 32, 64, 128, 256, 512)):
        amp = 0.55 ** i
        grade = rng.standard_normal((gsz, gsz)).astype(np.float32)
        detalhe += amp * cv2.resize(grade, (N, N),
                                     interpolation=cv2.INTER_LINEAR)
        amp_total += amp
    detalhe *= args.detalhe_amplitude_m / max(amp_total, 1e-9) * 2.0
    h1 = h_up + detalhe
    h1[mask_ruas] = (h_up[mask_ruas]
                     + detalhe[mask_ruas] * 0.25)
    # plataforma basica por lote: mediana do entorno, transicao ate a borda
    trans = float(args.transicao_plataforma_m)
    for l in lots:
        pts = to_px(l["pts"])
        x0 = max(0, int(pts[:, 0].min()))
        x1 = min(N - 1, int(pts[:, 0].max()))
        y0 = max(0, int(pts[:, 1].min()))
        y1 = min(N - 1, int(pts[:, 1].max()))
        if x1 <= x0 or y1 <= y0:
            continue
        m = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
        off = np.array([[-x0, -y0]]).reshape(1, 1, 2)
        cv2.fillPoly(m, [pts + off], 1)
        sub = h1[y0:y1 + 1, x0:x1 + 1]
        vals = sub[m > 0]
        if vals.size == 0:
            continue
        plat = float(np.median(vals))
        if trans > 0:
            dist = cv2.distanceTransform(m, cv2.DIST_L2, 5)
            f = np.clip(dist / trans, 0.0, 1.0).astype(np.float32)
        else:
            f = np.zeros_like(sub)
        sub[m > 0] = (plat * (1.0 - f) + sub * f)[m > 0]
    log("altura: upsample + detalhe + plataformas de lote")

    hmin = float(h1.min())
    hmax = float(h1.max())
    enc = np.clip(np.round((h1 - hmin) * 100.0), 0, 65535).astype(np.uint16)

    # ---------- saidas ----------
    img_p = Image.fromarray(cm, mode="P")
    paleta = []
    for _cid, _nome, cor in CLASSES:
        paleta.extend(cor)
    paleta.extend([0] * (256 * 3 - len(paleta)))
    img_p.putpalette(paleta)
    img_p.save(os.path.join(args.out, "mapa_classes_1m.png"))
    Image.fromarray(enc).save(
        os.path.join(args.out, "mapa_altura_1m_16bit.png"))
    Image.fromarray(lote_id).save(
        os.path.join(args.out, "lote_id_1m_16bit.png"))
    Image.fromarray(trecho_id).save(
        os.path.join(args.out, "trecho_id_1m_16bit.png"))
    with open(os.path.join(args.out, "trecho_para_rua.json"), "w",
              encoding="utf-8") as f:
        json.dump({"descricao": "indice do trecho em streets.json "
                                "trechos_fonte -> id da rua-cadeia",
                   "mapa": trecho_para_rua}, f, ensure_ascii=False)
    legenda = {
        "descricao": "grade 5000x5000, 1 px = 1 m, linha 0 = norte, coluna 0 = oeste",
        "altura_decodifica": "altura_m = pixel_16bit / 100 + altura_min_m",
        "altura_min_m": round(hmin, 3),
        "altura_max_m": round(hmax, 3),
        "classes": {str(cid): {"nome": nome,
                               "cor_rgb": list(cor)}
                    for cid, nome, cor in CLASSES},
        "rasters_id": {
            "lote_id_1m_16bit.png": "valor = indice em lotes_pos_ruas.json + 1 "
                                    "(estruturas do Ramal/selvagem anexadas "
                                    "ao fim) (0 = nenhum lote)",
            "trecho_id_1m_16bit.png": "valor = indice em streets.json "
                                      "trechos_fonte + 1 (0 = nenhum trecho)",
            "trecho_para_rua.json": "trecho -> id da rua-cadeia da etapa 9",
        },
    }
    with open(os.path.join(args.out, "legenda.json"), "w",
              encoding="utf-8") as f:
        json.dump(legenda, f, ensure_ascii=False, indent=1)

    # conferencia raster x area vetorial dos lotes (amostra exata por classe)
    area_lotes_vetor = sum(float(l["area_m2"]) for l in lots)
    px_lotes = sum(v for k, v in cont_por_classe.items()
                   if k.startswith("lote_"))
    stats = {
        "etapa": "mapa de pixels 1 m (CityGenMapPlan etapa 10)",
        "seed": args.seed,
        "parametros": {
            "detalhe_amplitude_m": args.detalhe_amplitude_m,
            "transicao_plataforma_m": trans,
            "perimetro": bool(args.perimetro),
            "perimetro_largura_m": args.perimetro_largura_m,
        },
        "grade": {"largura_px": N, "altura_px": N, "px_por_metro": 1,
                  "linha0": "norte"},
        "pixels_por_classe": cont_por_classe,
        "validacao": {
            "soma_classes_bate_grade": sum(cont_por_classe.values()) == N * N,
            "area_lotes_vetor_m2": round(area_lotes_vetor, 1),
            "pixels_lote_raster": int(px_lotes),
            "altura_min_m": round(hmin, 2),
            "altura_max_m": round(hmax, 2),
            "altura_media_m": round(float(h1.mean()), 2),
            "rua_px_sobre_agua10m": _rua_x_agua,
            "rua_px_sobre_agua_desenhada": int(
                ((cm == CID["rua"]) & _agua_snapshot).sum()),
            "ponte_px_repintura_rua_x_agua": _n_ponte_repintura,
            "ponte_componentes_por_criterio": _ponte_crit,
            "pontes_deck_etapa9": len(_pontes_px),
        },
        "fidelidade_vetor_x_pixel": fidelidade,
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"classes={cont_por_classe}")

    # ---------- previews (classes + contorno/frontes por lote) ----------
    pal = np.zeros((256, 3), np.uint8)
    for cid, _nome, cor in CLASSES:
        pal[cid] = cor
    rgb = pal[cm]
    def preview_janela(x0, y0m, lado_m, w_px, nome, enriquecer=True):
        # base: recorte do mapa de classes (NEAREST, sem borrar)
        r0 = N - (y0m + lado_m)
        base = Image.fromarray(rgb[r0:r0 + lado_m, x0:x0 + lado_m])
        base = base.resize((w_px, w_px), Image.NEAREST).convert("RGBA")
        scale = w_px / float(lado_m)
        def T(x, y):
            return ((x - x0) * scale, (y0m + lado_m - y) * scale)
        if not enriquecer:
            base.convert("RGB").save(os.path.join(args.preview_dir, nome))
            return
        # alterna tom por lote (par/impar) p/ separar vizinhos da mesma classe
        ov = Image.new("RGBA", (w_px, w_px), (0, 0, 0, 0))
        dov = ImageDraw.Draw(ov)
        for k, l in enumerate(lots):
            if k % 2 == 0:
                continue
            dov.polygon([T(float(x), float(y)) for x, y in l["pts"]],
                        fill=(0, 0, 0, 30))
        base.alpha_composite(ov)
        d = ImageDraw.Draw(base)
        lw = 2 if w_px >= 1000 else 1
        for l in lots:
            pts = [T(float(x), float(y)) for x, y in l["pts"]]
            pts.append(pts[0])
            fora = all(not (-10 <= px <= w_px + 10 and -10 <= py <= w_px + 10)
                       for px, py in pts)
            if not fora:
                d.line(pts, fill=(20, 20, 20, 255), width=lw)
        for l in lots:
            if l.get("frente_pts"):
                (fx1, fy1), (fx2, fy2) = l["frente_pts"]
                p1, p2 = T(float(fx1), float(fy1)), T(float(fx2), float(fy2))
                if (-10 <= p1[0] <= w_px + 10 and -10 <= p1[1] <= w_px + 10):
                    d.line([p1, p2], fill=(255, 255, 0, 255),
                           width=max(1, lw - 1) if lw > 1 else 1)
        base.convert("RGB").save(os.path.join(args.preview_dir, nome))
    # completo limpo (so classes): contorno/tom/frente por lote viram borrao
    # preto em escala 0,3 px/m — enriquecimento so nos zooms
    preview_janela(0, 0, N, 1500, "preview_pixel_1m.png", enriquecer=False)
    preview_janela(235, 3065, 900, 1080, "preview_pixel_zoom.png")
    preview_janela(1350, 2950, 700, 1080, "preview_pixel_leste.png")
    preview_janela(1900, 2050, 600, 1080, "preview_pixel_ramal.png")
    preview_janela(2700, 300, 2200, 1080, "preview_pixel_selvagem_se.png")
    preview_janela(2700, 2600, 2200, 1080, "preview_pixel_selvagem_ne.png")
    # alta resolucao (3 px/m) da regiao circulada pelo Mestre (UPD-384),
    # mesma janela do preview_nomeacao_zoom_alta.png da etapa 9.5
    preview_janela(680, 1080, 440, 1320, "preview_pixel_zoom_alta.png")
    log(f"previews em {args.preview_dir} tempo={time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
