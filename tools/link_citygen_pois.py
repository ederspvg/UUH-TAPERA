#!/usr/bin/env python3
"""Vincula POIs do JSON do jogo aos lotes do CityGen (programa separado).

Le o mapa canonico, para cada POI com coordenada procura o lote mais proximo
de tipo_lote compativel (matriz de compatibilidade por palavra-chave), grava
endereco (numero, rua, bairro, tipo_lote) e atualiza a coordenada para o
centroide do lote (em celulas de 50 m, mesmo formato original).
Casos especiais de Tapera (ex.: bairro Morro Velho por altitude) ficam aqui
(adapta\ufffd\ufffdo --adaptar-tapera), NUNCA dentro do citygen.py generico.
"""
import argparse
import json
import math
import os
import sys


def poi_point(poi):
    c = poi.get("coordenada")
    if isinstance(c, list) and len(c) >= 2 and all(isinstance(v, (int, float)) for v in c[:2]):
        if max(abs(c[0]), abs(c[1])) <= 200:  # celulas de 50 m
            return float(c[0]) * 50 + 25, float(c[1]) * 50 + 25
        return float(c[0]), float(c[1])
    xr, yr = poi.get("x_range"), poi.get("y_range")
    if isinstance(xr, list) and isinstance(yr, list) and len(xr) == 2 and len(yr) == 2:
        return ((xr[0] + xr[1]) / 2) * 50 + 25, ((yr[0] + yr[1]) / 2) * 50 + 25
    return None


REGRAS = [
    ("CASARAO", {"casa_abandonada", "galpao_abandonado", "predio_residencial", "terreno_vago_especial"}),
    ("RODOVIARIA", {"rodoviaria"}),
    ("BIBLIOTECA", {"biblioteca"}),
    ("CEMITERIO", {"cemiterio"}),
    ("MUSEU", {"museu"}),
    ("TEATRO", {"teatro_ativo", "teatro_abandonado"}),
    ("ESTADIO", {"estadio"}),
    ("AQUARIO", {"aquario"}),
    ("HOSPITAL", {"hospital"}),
    ("HOTEL", {"predio_residencial", "comercio_pequeno"}),
    ("ALBERGUE", {"predio_residencial", "comercio_pequeno", "cortico"}),
    ("EMPORIO", {"comercio_pequeno"}),
    ("MERCADO", {"comercio_pequeno"}),
    ("PREFEITURA", {"prefeitura_atual", "prefeitura_abandonada"}),
]


def tipos_aceitos(poi):
    txt = (str(poi.get("id", "")) + " " + str(poi.get("nome", ""))).upper()
    for chave, tipos in REGRAS:
        if chave in txt:
            return tipos, chave
    return None, ""


def walk_pois(obj, out):
    if isinstance(obj, dict):
        if "id" in obj and "nome" in obj and poi_point(obj) is not None:
            out.append(obj)
        for v in obj.values():
            walk_pois(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk_pois(v, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mapa", default=os.path.join("GDD-UUH-TAPERA", "mapa-level-design-tapera.json"))
    ap.add_argument("--lots", default=os.path.join("data", "citygen_spike", "marco2_lots.json"))
    ap.add_argument("--out", default=os.path.join("data", "citygen_spike", "mapa_vinculado.json"))
    ap.add_argument("--adaptar-tapera", action="store_true",
                    help="renomeia para Morro Velho o bairro de maior altitude media no quadrante NW")
    ap.add_argument("--tolerancia", type=float, default=600.0)
    args = ap.parse_args()

    with open(args.mapa, encoding="utf-8") as fp:
        mapa = json.load(fp)
    with open(args.lots, encoding="utf-8") as fp:
        lots_raw = json.load(fp)
    if isinstance(lots_raw, dict):  # UPD-292: aceita mapa-city (candidato) inteiro
        lots_raw = lots_raw.get("malha_urbana_citygen", lots_raw).get("lotes", [])

    lots = []
    for i, l in enumerate(lots_raw):
        poly = l.get("poligono") or []
        if not poly:
            continue
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        lots.append({
            "idx": i, "id": l.get("id", i + 1), "cx": cx, "cy": cy, "tipo_lote": l.get("tipo_lote", "?"),
            "bairro": l.get("bairro", "?"), "rua": l.get("rua", "?"),
            "numero": l.get("numero", 0), "altitude_m": float(l.get("altitude_m", 0) or 0),
            "area": 0.0,
        })
    # area aproximada pelo retangulo dos vertices (suficiente p/ desempate)
    for lt in lots:
        poly = lots_raw[lt["idx"]].get("poligono") or []
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        lt["area"] = (max(xs) - min(xs)) * (max(ys) - min(ys)) if xs else 0.0

    bairro_renomeado = None
    if args.adaptar_tapera and lots:
        por_bairro = {}
        for lt in lots:
            if lt["cx"] < 2500 and lt["cy"] < 2500:  # quadrante canonico NW
                por_bairro.setdefault(lt["bairro"], []).append(lt)
        if por_bairro:
            melhor_bairro = max(
                por_bairro.items(),
                key=lambda kv: sum(x["altitude_m"] for x in kv[1]) / len(kv[1]),
            )[0]
            if melhor_bairro != "Morro Velho":
                for lt in lots:
                    if lt["bairro"] == melhor_bairro:
                        lt["bairro"] = "Morro Velho"
                bairro_renomeado = melhor_bairro
                print(f"[LINK] adaptador Tapera: bairro '{melhor_bairro}' (maior altitude media no NW) -> 'Morro Velho'")

    pois = []
    walk_pois(mapa, pois)
    vinculados = 0
    sem_lote = []
    # UPD-329: agua do canonico — POI comum nao cai em lote cujo centroide
    # esta nela (parques do vale empilhados no rio); parque/mata so p/ POI
    # de natureza parque (penalidade), nunca por bonus de area.
    from shapely.geometry import Polygon as _Pg, Point as _Pt
    from shapely.ops import unary_union as _uu_lk
    _ca_lk = (mapa.get("malha_urbana_citygen") or {}).get("corpos_agua") or {}
    _agua_parts = []
    for _p in _ca_lk.get("lagos", []) or []:
        try:
            _agua_parts.append(_Pg(_p).buffer(10))
        except Exception:
            pass
    for _p in _ca_lk.get("cursos", []) or []:
        try:
            from shapely.geometry import LineString as _Ls_lk
            _agua_parts.append(_Ls_lk(_p).buffer(10))
        except Exception:
            pass
    _AGUA_LK = _uu_lk(_agua_parts) if _agua_parts else _Pg()

    def _eh_parque_like(txt_upper):
        return any(k in txt_upper for k in ("PARQUE", "MIRANTE", "CAMPING", "MATA", "TRILHA", "RAMAL", "USINA", "BOSQUE"))
    _pendentes = []  # UPD-293: (poi, pt, aceitos, regra, txt) p/ busca em estagios

    _tomados = set()  # UPD-328: um POI por lote (cafe+mercearia no mesmo endereco era este furo)

    def _vincular(poi, melhor, regra_nome, pt):
        _tomados.add(melhor["id"])
        poi["endereco_vinculado"] = {
            "lote_indice": melhor["idx"],
            "lote_id": melhor["id"],
            "tipo_lote": melhor["tipo_lote"],
            "bairro": melhor["bairro"],
            "rua": melhor["rua"],
            "numero": melhor["numero"],
            "regra_compatibilidade": regra_nome or "qualquer",
            "distancia_m": round(math.hypot(melhor["cx"] - pt[0], melhor["cy"] - pt[1]), 1),
        }
        poi["coordenada"] = [int(melhor["cx"] // 50), int(melhor["cy"] // 50), 0]
        poi["coordenada_metros"] = [round(melhor["cx"], 1), round(melhor["cy"], 1)]

    for poi in pois:
        pt = poi_point(poi)
        if pt is None:
            continue
        aceitos, regra = tipos_aceitos(poi)
        txt = (str(poi.get("id", "")) + " " + str(poi.get("nome", ""))).upper()
        melhor = None
        melhor_score = None
        for lt in lots:
            if lt["id"] in _tomados:
                continue
            if aceitos is not None and lt["tipo_lote"] not in aceitos:
                continue
            d = math.hypot(lt["cx"] - pt[0], lt["cy"] - pt[1])
            if d > args.tolerancia:
                continue
            if not _eh_parque_like(txt) and _AGUA_LK.contains(_Pt(lt["cx"], lt["cy"])):
                continue
            score = d - min(lt["area"], 2000.0) / 100.0
            if not _eh_parque_like(txt) and lt["tipo_lote"] in ("parque", "zona_de_mata"):
                score += 500.0
            if ("CASARAO" in txt or "MORRO" in txt) and lt["bairro"] == "Morro Velho":
                score -= 300.0
            if melhor_score is None or score < melhor_score:
                melhor_score = score
                melhor = lt
        # UPD-298 (ordem do Mestre): SEM regra de sitio — nenhum POI e travado
        # a lugar nenhum (a antiga regra da rodoviaria foi removida); quem nao
        # casar na tolerancia segue p/ busca ampliada por tipo compativel.
        _regra_site = regra
        if melhor is None:
            _pendentes.append((poi, pt, aceitos, regra, txt))
            continue
        _vincular(poi, melhor, _regra_site, pt)
        vinculados += 1

    # UPD-293 (ordem do Mestre): NENHUM POI sem candidato — busca em estagios:
    # B) tipo compativel a <=2000 m; C) tipo compativel em qualquer lugar;
    # D) lote mais proximo (qualquer tipo). Lore nao prende POI a micro-regiao.
    def _buscar(pt, aceitos, txt, tol):
        melhor = None; melhor_score = None
        for lt in lots:
            if lt["id"] in _tomados:
                continue
            if lt["tipo_lote"] == "zona_de_mata":
                continue
            if aceitos is not None and lt["tipo_lote"] not in aceitos:
                continue
            d = math.hypot(lt["cx"] - pt[0], lt["cy"] - pt[1])
            if tol is not None and d > tol:
                continue
            if not _eh_parque_like(txt) and _AGUA_LK.contains(_Pt(lt["cx"], lt["cy"])):
                continue
            score = d - min(lt["area"], 2000.0) / 100.0
            if not _eh_parque_like(txt) and lt["tipo_lote"] in ("parque", "zona_de_mata"):
                score += 500.0
            if ("CASARAO" in txt or "MORRO" in txt) and lt["bairro"] == "Morro Velho":
                score -= 300.0
            if melhor_score is None or score < melhor_score:
                melhor_score = score; melhor = lt
        return melhor

    _estagios = []
    for _rotulo, _tol, _aceita_tipo in (("busca_ampliada_2000", 2000.0, True),
                                       ("tipo_compativel_distante", None, True),
                                       ("lote_mais_proximo", None, False)):
        _restantes = []
        for (poi, pt, aceitos, regra, txt) in _pendentes:
            _acc = aceitos if _aceita_tipo else None
            _mel = _buscar(pt, _acc, txt, _tol)
            if _mel is None:
                _restantes.append((poi, pt, aceitos, regra, txt))
                continue
            _vincular(poi, _mel, f"{regra or 'qualquer'}|{_rotulo}", pt)
            vinculados += 1
            _estagios.append((poi.get("id", "?"), _rotulo, _mel["id"],
                              round(math.hypot(_mel["cx"] - pt[0], _mel["cy"] - pt[1]), 1)))
        _pendentes = _restantes
        if not _pendentes:
            break
    sem_lote = [p[0].get("id", "?") for p in _pendentes]
    if _estagios:
        print(f"[LINK] estagios de ampliacao vincularam {len(_estagios)} POIs:")
        for _e in _estagios:
            print(f"[LINK]   {_e[0]} via {_e[1]} -> lote {_e[2]} a {_e[3]} m")

    with open(args.out, "w", encoding="utf-8") as fp:
        json.dump(mapa, fp, ensure_ascii=False, indent=1)
    print(f"[LINK] POIs encontrados={len(pois)} vinculados={vinculados} sem_lote_compativel={len(sem_lote)}")
    if sem_lote:
        print("[LINK] sem lote (fora do NW ou sem tipo compativel):", ", ".join(sem_lote[:20]))
    print(f"[LINK] saida={args.out} morro_velho_de={bairro_renomeado}")


if __name__ == "__main__":
    main()
