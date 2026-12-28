#!/usr/bin/env python3
"""
tools/gen_mapa_html_citygen.py — mapa interativo v2 (autonomo) da cidade gerada.

Le o canonico atualizado (malha_urbana_citygen + mata/trilhas/subsolo/faccoes/
infra) e o relevo, e escreve um HTML unico com visualizador em canvas:
pan/zoom estilo Google Maps (rotulos de bairro em zoom baixo, ruas no medio,
numeros de lote no alto), camadas ligaveis (malha, abandonados, POIs, Ramal/
Usina, mata, trilhas, hidro, relevo, faccoes, subsolo por nivel), busca por
bairro/rua/POI/faccao e ficha do lote ao clicar.

Uso: python tools/gen_mapa_html_citygen.py [--saida mapa-interativo-tapera-citygen-v2.html]
"""
import argparse
import base64
import io
import json
import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
TERRAIN = os.path.join(ROOT, "data", "terrain_tapera_altura.npy")


def _ints(pts):
    return [[int(round(float(x))), int(round(float(y)))] for x, y in pts]


def _extrair_polylines(obj, rotulo, saida, prof=0):
    if prof > 6:
        return
    if isinstance(obj, list) and obj and all(
            isinstance(p, (list, tuple)) and len(p) >= 2
            and isinstance(p[0], (int, float)) and isinstance(p[1], (int, float)) for p in obj):
        if max(abs(float(p[0])) for p in obj) > 10:
            saida.append({"rotulo": rotulo, "pts": _ints(obj)})
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            _extrair_polylines(v, rotulo, saida, prof + 1)
    elif isinstance(obj, list):
        for v in obj:
            _extrair_polylines(v, rotulo, saida, prof + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=os.path.join(ROOT, "mapa-interativo-tapera-citygen-v2.html"))
    ap.add_argument("--canonico", default=CANON)
    ap.add_argument("--mapa-city", default="",
                    help="UPD-284: mapa-city candidato (malha nova); POIs caem para coordenada crua")
    ap.add_argument("--pois-vinculados", default="",
                    help="UPD-292: mapa canonico com endereco_vinculado religado (link_citygen_pois)")
    args = ap.parse_args()

    canon = json.load(open(args.canonico, encoding="utf-8"))
    mapa = canon["malha_urbana_citygen"]
    _malha_nova = False
    if args.mapa_city:
        _mc = json.load(open(args.mapa_city, encoding="utf-8"))
        mapa = _mc["malha_urbana_citygen"] if "malha_urbana_citygen" in _mc else _mc
        _malha_nova = True
    lots = mapa["lotes"]
    lot_by_id = {l["id"]: l for l in lots}

    def _cadeias(segs):
        # UPD-172: encadeia os segmentos soltos de cada via em polylines continuas
        from collections import defaultdict
        adj = defaultdict(list)
        for i, (a, b) in enumerate(segs):
            a = (int(round(a[0])), int(round(a[1]))); b = (int(round(b[0])), int(round(b[1])))
            adj[a].append((i, b)); adj[b].append((i, a))
        used = set(); out = []

        def walk(start):
            path = [list(start)]; cur = start
            while True:
                nxt = None
                for ei, nb in adj[cur]:
                    if ei not in used:
                        nxt = (ei, nb); break
                if not nxt:
                    break
                used.add(nxt[0]); cur = nxt[1]; path.append(list(cur))
            return path

        for s in [p for p, ns in adj.items() if len(ns) == 1]:
            if any(ei not in used for ei, _ in adj[s]):
                out.append(walk(s))
        for i, (a, b) in enumerate(segs):
            if i not in used:
                out.append(walk((int(round(a[0])), int(round(a[1])))))
        return out

    dados = {
        "lotes": [[l["id"], l["numero"], l["bairro"], l["rua"], l["tipo_lote"], l["area_m2"],
                   [int(round(l["centroide"][0])), int(round(l["centroide"][1]))],
                   l["altitude_m"], _ints(l["poligono"]),
                   [_ints(p) for p in (l.get("predios") or [])]] for l in lots],
        "ruas": [{"nome": r["nome"], "linhas": _cadeias(r["trechos"]),
                  "comprimento_m": r["comprimento_m"]} for r in mapa.get("ruas", [])],
        "pontes": [_ints(p) for p in mapa.get("pontes", [])],
        "bairros": mapa.get("bairros", []),
    }
    # UPD-328: plataformas por lote (paralelo a dados["lotes"]) + corredores de
    # rua na largura real da seção (a linha fina deixava o relevo vazar como
    # faixa verde entre a rua e a testada do lote).
    dados["plataformas"] = [[l.get("plataforma_cota_m"), l.get("plataforma_desnivel_m"),
                             l.get("quadra_ref_m")] for l in lots]
    from shapely.geometry import LineString as _LS
    from shapely.ops import unary_union as _uu

    def _half_rua(nome):
        return 15.0 if str(nome).startswith("Avenida") else (7.0 if str(nome).startswith("Travessa") else 8.0)

    _corr = []
    for _r in dados["ruas"]:
        _polys = [_LS(_ln).buffer(_half_rua(_r["nome"])) for _ln in _r["linhas"] if len(_ln) >= 2]
        if not _polys:
            continue
        _u = _uu(_polys).simplify(1.5, preserve_topology=True)
        _rings = []
        for _pg in (list(_u.geoms) if hasattr(_u, "geoms") else [_u]):
            if _pg.is_empty:
                continue
            _rings.append([_ints(list(_pg.exterior.coords)[:-1])] +
                          [_ints(list(_h.coords)[:-1]) for _h in _pg.interiors])
        if _rings:
            _corr.append({"nome": _r["nome"], "polys": _rings})
    dados["corredores"] = _corr

    # POIs realocados (economia + locais) com endereco
    pois = []
    _poi_src = canon
    if args.pois_vinculados:  # UPD-292: POIs religados ao candidato
        _poi_src = json.load(open(args.pois_vinculados, encoding="utf-8"))
    eco = _poi_src.get("economia_urbana_camada_0", {})
    loc = _poi_src.get("locais_camada_0", {})
    for lista in (eco.get("comercios_e_servicos", []), eco.get("hospedagens_e_alugueis", []),
                  loc.get("espacos_publicos_e_interesse_urbano", []),
                  loc.get("exploraveis_cidade_e_periferia", [])):
        for poi in lista or []:
            if not isinstance(poi, dict):
                continue
            ev = poi.get("endereco_vinculado") or {}
            co = poi.get("coordenada") or [0, 0, 0]
            _lotp = lot_by_id.get(ev.get("lote_id")) if ev else None
            if _lotp:
                # UPD-329: icone ancorado NO lote (ponto do poligono mais
                # proximo do POI), nunca no centroide — centroide de parque
                # de vale caia no meio do rio.
                from shapely.geometry import Polygon as _PgP, Point as _PtP
                from shapely.ops import nearest_points as _npP
                _polyP = _PgP(_lotp["poligono"])
                _ox = float(co[0]) * 50 + 25 if abs(float(co[0])) <= 200 else float(co[0])
                _oy = float(co[1]) * 50 + 25 if abs(float(co[1])) <= 200 else float(co[1])
                _origP = _PtP(_ox, _oy)
                _dispP = _origP if _polyP.contains(_origP) else _npP(_polyP, _origP)[0]
                _px, _py = int(round(_dispP.x)), int(round(_dispP.y))
            else:
                _px = int(co[0] * 50 + 25)
                _py = int(co[1] * 50 + 25)
            pois.append({"nome": poi.get("nome", poi.get("id", "POI")),
                         "x": _px, "y": _py, "z": co[2] if len(co) > 2 else 0,
                         "lote": ev.get("lote_id") if ev else None,
                         "endereco": (f"{ev.get('rua', '')}, {ev.get('numero', '')} — {ev.get('bairro', '')}"
                                      if ev else "sem endereco vinculado")})
    dados["pois"] = pois

    infra = canon.get("infraestrutura_camada_0", {})
    dados["infra"] = {"ramal": infra.get("ramal"), "usina": infra.get("usina")}
    mata = canon.get("lotes_mata_camada_0", {})
    dados["mata"] = [{"id": l["id"], "nome": l["nome"], "tipo": l["tipo"], "poligono": _ints(l["poligono"]),
                      "centroide": _ints([l["centroide"]])[0], "area_m2": l["area_m2"]}
                     for l in mata.get("lotes", [])]
    trilhas = canon.get("trilhas_mata_camada_0", {})
    # UPD-329: trilha so desenha fora da mancha urbana (recortada dos lotes) —
    # trajeto bruto reta 16 km retalhava quadras como viga amarela.
    from shapely.geometry import LineString as _LsT, Polygon as _PgT
    from shapely.ops import unary_union as _uuT
    _clean_t = []
    for l_ in lots:
        _g_t = _PgT(l_["poligono"])
        if not _g_t.is_valid:
            _g_t = _g_t.buffer(0)
        if not _g_t.is_empty:
            _clean_t.append(_g_t)
    _lots_u_t = _uuT(_clean_t).buffer(2)
    dados["trilhas"] = []
    for t in trilhas.get("trilhas", []):
        _parts_t = []
        _tr = t.get("trajeto") or []
        if len(_tr) >= 2:
            _diff_t = _LsT(_tr).difference(_lots_u_t)
            for _pp in (list(_diff_t.geoms) if hasattr(_diff_t, "geoms") else [_diff_t]):
                if not _pp.is_empty and _pp.length > 5:
                    _parts_t.append(_ints(list(_pp.coords)))
        dados["trilhas"].append({"nome": t["nome"], "tipo": t["tipo"], "trajetos": _parts_t})

    sub = canon.get("subsolo_enderecos_camada_0", {})
    dados["subsolo"] = [{"id": l["id"], "nome": l["nome"], "tipo": l["tipo"], "nivel": l["nivel"], "z": l["z"],
                         "poligono": _ints(l["poligono"]), "centroide": _ints([l["centroide"]])[0],
                         "acima": l.get("endereco_acima", {})} for l in sub.get("lotes", [])]
    dados["tuneis"] = [{"tipo": t.get("tipo", ""), "z": t.get("z"),
                        "trajeto": _ints(t["trajeto"]) if t.get("trajeto") else []}
                       for t in sub.get("tuneis", [])]

    fac_markers = []
    for f in canon.get("faccoes_enderecos", {}).get("faccoes", []):
        for papel, alvo in (("esconderijo", f.get("esconderijo")),):
            if not alvo:
                continue
            lid = alvo.get("lote_id") or alvo.get("id")
            lot = None if _malha_nova else lot_by_id.get(lid)
            sublot = next((s for s in dados["subsolo"] if s["id"] == lid), None)
            xy = sublot["centroide"] if sublot else (lot["centroide"] if lot else None)
            if xy:
                fac_markers.append({"faccao": f["faccao"], "papel": papel, "x": int(xy[0]), "y": int(xy[1]),
                                    "nivel": alvo.get("nivel", "Superficie")})
        for fr in f.get("frentes_legitimas", []) or []:
            lid = fr.get("lote_id") or fr.get("id")
            lot = None if _malha_nova else lot_by_id.get(lid)
            if lot:
                fac_markers.append({"faccao": f["faccao"], "papel": "frente_legitima",
                                    "x": int(lot["centroide"][0]), "y": int(lot["centroide"][1]),
                                    "nivel": "Superficie"})
    dados["faccoes"] = fac_markers

    hidro = []
    hid = canon.get("hidrografia_camada_0", {})

    def _cel2m(pts):
        return [[int(round(p[0] * 50 + 25)), int(round(p[1] * 50 + 25))] for p in pts]

    def _chaikin(pts, iters=2):
        pts = [(float(x), float(y)) for x, y in pts]
        for _ in range(iters):
            if len(pts) < 3:
                break
            nova = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                nova.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
                nova.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
            nova.append(pts[-1])
            pts = nova
        return [[int(round(x)), int(round(y))] for x, y in pts]

    def _blob(x0, y0, x1, y1, seed_nome):
        # lago organico: elipse com perturbacao harmonica deterministica (nao retangulo)
        import hashlib as _hl
        _sd = int(_hl.sha1(seed_nome.encode("utf-8")).hexdigest()[:6], 16)
        _r = np.random.default_rng(_sd)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(30.0, (x1 - x0) / 2), max(30.0, (y1 - y0) / 2)
        f1, f2, f3 = _r.uniform(0.5, 1.5, 3); p1, p2 = _r.uniform(0, 6.28, 2)
        pts = []
        for k in range(24):
            th = 2 * math.pi * k / 24
            rr = 1 + 0.22 * math.sin(3 * th + p1) + 0.13 * math.sin(5 * th + p2) + 0.07 * math.sin(8 * th + f3)
            pts.append([int(round(cx + rx * rr * math.cos(th))), int(round(cy + ry * rr * math.sin(th)))])
        return pts

    rio = hid.get("rio_principal") or {}
    if rio.get("percurso_celulas"):
        hidro.append({"rotulo": rio.get("nome", "Rio"), "largura_m": 30, "pts": _chaikin(_cel2m(rio["percurso_celulas"]))})
    for trib in hid.get("tributarios", []) or []:
        if trib.get("percurso_celulas"):
            hidro.append({"rotulo": trib.get("nome", "Corrego"), "largura_m": 12, "pts": _chaikin(_cel2m(trib["percurso_celulas"]))})
    for lago in hid.get("lagos", []) or []:
        if lago.get("x_range") and lago.get("y_range"):
            x0, x1 = lago["x_range"][0] * 50, (lago["x_range"][1] + 1) * 50
            y0, y1 = lago["y_range"][0] * 50, (lago["y_range"][1] + 1) * 50
            hidro.append({"rotulo": lago.get("nome", "Lago"), "largura_m": 0,
                          "pts": _blob(x0, y0, x1, y1, str(lago.get("nome", "lago")))})
    try:
        _uz = loc.get("zona_serra_do_mar_camada_0", {}).get("usina_atlantica_superficie", {})
        _rz = _uz["setores_z0"][0]
        x0, x1 = _rz["x_range"][0] * 50, (_rz["x_range"][1] + 1) * 50
        y0, y1 = _rz["y_range"][0] * 50, (_rz["y_range"][1] + 1) * 50
        hidro.append({"rotulo": "Represa da Usina", "largura_m": 0,
                      "pts": _blob(x0, y0, x1, y1, "represa usina atlantica")})
    except Exception:
        pass
    # UPD-284: malha nova carrega corpos_agua proprios — eles mandam
    _ca = mapa.get("corpos_agua") or {}
    if _ca.get("lagos") or _ca.get("cursos"):
        hidro = []
        for _i_ca, _pts_ca in enumerate(_ca.get("lagos", [])):
            hidro.append({"rotulo": f"Lago {_i_ca + 1}", "largura_m": 0, "pts": _ints(_pts_ca)})
        for _i_ca, _pts_ca in enumerate(_ca.get("cursos", [])):
            hidro.append({"rotulo": f"Curso {_i_ca + 1}", "largura_m": 6, "pts": _ints(_pts_ca)})
    dados["hidro"] = hidro

    # lugares pesquisaveis (UPD-175): POIs + infra (Ramal/Usina) + subsolo (Catacumbas/criptas)
    # + mata + trilhas + hidro + faccoes + bairros + ruas, c/ camada a ligar ao navegar
    lugares = []

    def _lug(nome, x, y, zoom, info, camada=None, z=None):
        lugares.append({"nome": nome, "x": int(round(float(x))), "y": int(round(float(y))),
                        "zoom": zoom, "info": info, "camada": camada, "z": z})

    for p in pois:
        _lug(p["nome"], p["x"], p["y"], 1.2,
             p["endereco"] + (f" · lote {p['lote']}" if p["lote"] else ""))
    _ram = dados["infra"].get("ramal")
    _usi = dados["infra"].get("usina")
    if _ram:
        for _a in ("Ramal Ferroviário Atlântico", "Ramal Ferroviário Serra Atlântica", "Ramal Atlântica (corredor)"):
            _lug(_a, _ram["centroide"][0], _ram["centroide"][1], 0.5,
                 "Corredor ferroviário (x=2250 m) · lote INFRA_RAMAL_ATLANTICO", "L-infra")
    if _usi:
        for _a in ("Usina Atlântica", "Usina Atlântica (superfície)"):
            _lug(_a, _usi["centroide"][0], _usi["centroide"][1], 0.5,
                 "Complexo da usina · lote INFRA_USINA_ATLANTICA", "L-infra")
    for s in dados["subsolo"]:
        _ac = s.get("acima") or {}
        _lug(s["nome"], s["centroide"][0], s["centroide"][1], 1.6,
             f"{s['nivel']} · acima: {_ac.get('rua', '')}, {_ac.get('numero', '')} — {_ac.get('bairro', '')}",
             "L-subsolo", s["z"])
    _profundos = [s for s in dados["subsolo"]
                  if "cript" in (s["nome"] + " " + s["tipo"]).lower()
                  or "catacumb" in (s["nome"] + " " + s["tipo"]).lower()]
    if _profundos:
        _prof = max(_profundos, key=lambda s: abs(s["z"]))
        _lug("Catacumbas", _prof["centroide"][0], _prof["centroide"][1], 1.6,
             "Rede de catacumbas sob a cidade · estrato mais profundo: " + _prof["nome"] + f" ({_prof['nivel']})",
             "L-subsolo", _prof["z"])
        _lug("Criptas do Cemitério", _prof["centroide"][0], _prof["centroide"][1], 1.6,
             "Criptas sob o Cemitério Municipal · mais profundo: " + _prof["nome"], "L-subsolo", _prof["z"])
    for m in dados["mata"]:
        _lug(m["nome"], m["centroide"][0], m["centroide"][1], 1.4,
             f"Lote de mata · {m['tipo']} · {m['id']}", "L-mata")
    for t in dados["trilhas"]:
        if t.get("trajetos"):
            _mid = t["trajetos"][0][len(t["trajetos"][0]) // 2]
            _lug(t["nome"], _mid[0], _mid[1], 1.0, f"Trilha · {t['tipo']}", "L-trilhas")
    for hd in hidro:
        if hd["pts"]:
            _mid = hd["pts"][len(hd["pts"]) // 2]
            _lug(hd["rotulo"], _mid[0], _mid[1], 0.8, "Curso/plano de água canônico", "L-hidro")
    for f in dados["faccoes"]:
        _lug(f["faccao"], f["x"], f["y"], 1.2, f"{f['papel']} · {f.get('nivel', '')}", "L-faccoes")
    _por_bairro = {}
    for l in lots:
        _por_bairro.setdefault(l["bairro"], []).append(l["centroide"])
    for _bn, _cs in _por_bairro.items():
        _lug(_bn, sum(c[0] for c in _cs) / len(_cs), sum(c[1] for c in _cs) / len(_cs), 0.5,
             f"Bairro · {len(_cs)} lotes")
    for r in dados["ruas"]:
        for _ln in r.get("linhas") or []:
            if _ln:
                _mid = _ln[len(_ln) // 2]
                _lug(r["nome"], _mid[0], _mid[1], 1.2, "Via da malha urbana")
                break
    dados["lugares"] = lugares

    # relevo sombreado (hillshade) como imagem embutida
    relevo_uri = ""
    if os.path.exists(TERRAIN):
        H = np.load(TERRAIN).astype(np.float32)
        gy, gx = np.gradient(H, 10.0)
        shade = np.clip(0.62 + (-gx * 0.7 + -gy * 0.7) * 2.2, 0.25, 1.05)
        hmin, hmax = float(H.min()), float(H.max())
        hn = np.clip((H - hmin) / max(1e-6, hmax - hmin), 0, 1)
        stops = [(0.00, (46, 107, 52)), (0.30, (122, 169, 92)), (0.55, (194, 178, 128)),
                 (0.78, (154, 107, 79)), (1.00, (245, 240, 230))]
        rgb = np.zeros(H.shape + (3,), dtype=np.float32)
        for i in range(3):
            rgb[..., i] = np.interp(hn, [s[0] for s in stops], [s[1][i] for s in stops])
        img8 = np.clip(rgb * shade[..., None], 0, 255).astype(np.uint8)
        pil = Image.fromarray(img8, mode="RGB").resize((500, 500))
        buf = io.BytesIO()
        pil.save(buf, format="PNG", optimize=True)
        relevo_uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    html = TEMPLATE.replace("__DATA_JSON__", json.dumps(dados, ensure_ascii=False, separators=(",", ":")))
    if _malha_nova:  # UPD-284: titulo/versao da malha nova
        html = html.replace("Mapa Interativo v2", "Mapa Interativo v3")
        html = html.replace("MAPA INTERATIVO v2", "MAPA INTERATIVO v3")
    html = html.replace("__RELEVO_IMG__", relevo_uri)
    with open(args.saida, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[html] {args.saida} ({os.path.getsize(args.saida) / 1e6:.2f} MB) "
          f"lotes={len(dados['lotes'])} ruas={len(dados['ruas'])} pois={len(pois)} "
          f"mata={len(dados['mata'])} subsolo={len(dados['subsolo'])} faccoes={len(fac_markers)} lugares={len(lugares)}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tapera — Mapa Interativo v3 (CityGen)</title>
<style>
 html,body{margin:0;height:100%;font-family:system-ui,Segoe UI,Arial;background:#14181c;color:#e8e2d4}
 #top{position:absolute;top:0;left:0;right:0;padding:8px 12px;background:#101418e8;display:flex;gap:10px;align-items:center;z-index:5;flex-wrap:wrap}
 #top b{color:#ffd98a} input[type=search]{background:#1d242c;color:#e8e2d4;border:1px solid #445;padding:6px 8px;border-radius:6px;min-width:220px}
 #painel{position:absolute;top:52px;left:10px;background:#101418d9;border:1px solid #33404d;border-radius:8px;padding:10px 12px;z-index:5;font-size:13px;max-width:230px;max-height:calc(100vh - 70px);overflow-y:auto}
 @media (max-width:700px){ #painel{max-width:170px;font-size:12px} #top{font-size:13px} input[type=search]{min-width:140px} }
 #painel label{display:block;margin:3px 0;cursor:pointer}
 #painel select{width:100%;margin-top:4px;background:#1d242c;color:#e8e2d4}
 #cv{position:absolute;inset:0;width:100%;height:100%;cursor:grab}
 #cv:active{cursor:grabbing}
 #info{position:absolute;right:10px;top:52px;background:#101418e8;border:1px solid #b48a3c;border-radius:8px;padding:10px 12px;z-index:5;font-size:13px;max-width:320px;display:none}
 #info b{color:#ffd98a} #zoom{position:absolute;right:10px;bottom:16px;z-index:5;display:flex;flex-direction:column;gap:6px}
 #zoom button{width:38px;height:38px;border-radius:8px;background:#1d242c;color:#fff;border:1px solid #556;font-size:18px;cursor:pointer}
 #coord{position:absolute;left:10px;bottom:8px;font-size:12px;color:#9fb4c4;z-index:5}
 .leg{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:6px;vertical-align:-1px}
</style></head><body>
<div id="top"><b>TAPERA — Mapa Interativo v3</b>
 <input id="busca" list="sugestoes" placeholder="Buscar bairro, rua, local, facção...">
 <datalist id="sugestoes"></datalist>
 <select id="base-style" style="background:#1d242c;color:#e8e2d4;padding:6px;border-radius:6px">
  <option value="google">Google claro</option><option value="relevo">Relevo colorido</option><option value="escuro">Escuro</option></select>
 <button id="btn-painel" style="background:#1d242c;color:#e8e2d4;border:1px solid #445;padding:6px 10px;border-radius:6px;cursor:pointer">☰ Camadas</button>
 <span id="zoomlbl"></span></div>
<div id="painel">
 <b>Camadas</b>
 <label><input type="checkbox" id="L-relevo" checked> Relevo</label>
 <label><input type="checkbox" id="L-hidro" checked> Hidrografia</label>
 <label><input type="checkbox" id="L-malha" checked> Lotes da cidade</label>
 <label><input type="checkbox" id="L-ruas" checked> Ruas e pontes</label>
 <label><input type="checkbox" id="L-bairros" checked> Nomes de bairros</label>
 <label><input type="checkbox" id="L-numeros" checked> Números dos lotes</label>
 <label><input type="checkbox" id="L-pois" checked> Pontos de interesse</label>
 <label><input type="checkbox" id="L-abandonados" checked> Locais abandonados</label>
 <label><input type="checkbox" id="L-infra" checked> Ramal / Usina</label>
 <label><input type="checkbox" id="L-mata" checked> Lotes de mata</label>
 <label><input type="checkbox" id="L-trilhas" checked> Trilhas</label>
 <label><input type="checkbox" id="L-faccoes" checked> Facções</label>
 <label><input type="checkbox" id="L-subsolo"> Subsolo</label>
 <select id="nivel-sub"><option value="">Subsolo: todos</option></select>
 <div style="margin-top:8px;font-size:12px;line-height:1.7">
  <span class="leg" style="background:#c9a86a"></span>residencial<br>
  <span class="leg" style="background:#7fb069"></span>comércio/serviço<br>
  <span class="leg" style="background:#e4572e"></span>abandonado<br>
  <span class="leg" style="background:#4ea8de"></span>água<br>
  <span class="leg" style="background:#b388ff"></span>subsolo/túnel<br>
  <span class="leg" style="background:#ffd166"></span>trilha/mata
 </div>
</div>
<div id="info"></div>
<canvas id="cv"></canvas>
<div id="zoom"><button id="z-in">+</button><button id="z-out">−</button><button id="z-home" title="Enquadrar">⌂</button></div>
<div id="coord"></div>
<script>
const DATA = __DATA_JSON__;
const RELEVO = "__RELEVO_IMG__";
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
let W=0,H=0,DPR=1;
let view={cx:2500,cy:2500,s:0.18}; // centro (m) e px por metro
const CORES={casa:'#c9a86a',casa_abandonada:'#e4572e',comercio_pequeno:'#7fb069',comercio_abandonado:'#e4572e',
 galpao_abandonado:'#e4572e',industria_abandonada:'#e4572e',terreno_vago_especial:'#e8c872',zona_de_mata:'#2e5d3a',
 shopping_ativo:'#6ec1d8',hospital:'#f2f2f2',escola:'#a8dba8',cemiterio:'#8d99ae',rodoviaria:'#ffd166'};
function corTipo(t){ if(t && t.includes('abandonado')) return '#e4572e'; return CORES[t]||'#b8a888'; }
function resize(){ DPR=Math.min(2,window.devicePixelRatio||1); W=innerWidth; H=innerHeight;
  cv.width=W*DPR; cv.height=H*DPR; ctx.setTransform(DPR,0,0,DPR,0,0); desenhar(); }
addEventListener('resize',resize);
function X(x){ return (x-view.cx)*view.s + W/2; }
function Y(y){ return (y-view.cy)*view.s + H/2; }
function visivel(x0,y0,x1,y1){ const m=200; return X(x1)>-m && X(x0)<W+m && Y(y1)>-m && Y(y0)<H+m; }
let BASE={bg:'#ece7da',lotAlpha:0.85,street:'#ffffff',label:'#263238',relevoAlpha:0.35,corridor:'#ffffff'};
function aplicarBase(){ const v=document.getElementById('base-style').value;
  if(v==='google') BASE={bg:'#ece7da',lotAlpha:0.85,street:'#ffffff',label:'#263238',relevoAlpha:0.35,corridor:'#ffffff'};
  else if(v==='relevo') BASE={bg:'#20301f',lotAlpha:0.18,street:'#ffffff',label:'#ffffff',relevoAlpha:1.0,corridor:'#ddd6c2'};
  else BASE={bg:'#101418',lotAlpha:0.55,street:'#d9c9a3',label:'#ffffff',relevoAlpha:0.85,corridor:'#8f8672'}; }
const L=id=>document.getElementById(id).checked;
const relevoImg=new Image(); if(RELEVO) relevoImg.src=RELEVO;
let destaque=null;
function iconePOI(p,px,py){
  const t=Math.min(Math.max(14*view.s,13),34); // tamanho responsivo (px), nao fixo em metros
  const n=p.nome.toLowerCase();
  ctx.save(); ctx.translate(px,py);
  ctx.fillStyle='rgba(20,20,26,0.85)'; ctx.strokeStyle='#ffd166'; ctx.lineWidth=1.4;
  ctx.fillRect(-t/2,-t/2,t,t); ctx.strokeRect(-t/2,-t/2,t,t);
  ctx.strokeStyle='#ffe9b0'; ctx.fillStyle='#ffe9b0'; ctx.lineWidth=1.4;
  if(n.includes('estadio')||n.includes('estádio')){ ctx.beginPath(); ctx.ellipse(0,0,t*0.36,t*0.26,0,0,7); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(0,0,t*0.2,t*0.13,0,0,7); ctx.stroke(); }
  else if(n.includes('prefeitura')){ ctx.fillRect(-t*0.32,-t*0.05,t*0.64,t*0.32);
    ctx.beginPath(); ctx.moveTo(-t*0.38,-t*0.08); ctx.lineTo(0,-t*0.34); ctx.lineTo(t*0.38,-t*0.08); ctx.closePath(); ctx.stroke(); }
  else if(n.includes('hospital')){ ctx.fillRect(-t*0.3,-t*0.3,t*0.6,t*0.6); ctx.fillStyle='#10141a';
    ctx.fillRect(-t*0.07,-t*0.22,t*0.14,t*0.44); ctx.fillRect(-t*0.22,-t*0.07,t*0.44,t*0.14); }
  else if(n.includes('cemiterio')||n.includes('cemitério')||n.includes('igreja')){ ctx.fillRect(-t*0.06,-t*0.34,t*0.12,t*0.68);
    ctx.fillRect(-t*0.2,-t*0.18,t*0.4,t*0.12); ctx.beginPath(); ctx.arc(t*0.22,t*0.18,t*0.1,0,7); ctx.stroke(); }
  else if(n.includes('rodoviaria')||n.includes('ramal')){ ctx.fillRect(-t*0.34,-t*0.18,t*0.68,t*0.3);
    ctx.beginPath(); ctx.arc(-t*0.2,t*0.2,t*0.09,0,7); ctx.arc(t*0.2,t*0.2,t*0.09,0,7); ctx.fill(); }
  else if(n.includes('escola')){ ctx.fillRect(-t*0.3,-t*0.12,t*0.6,t*0.36);
    ctx.beginPath(); ctx.moveTo(0,-t*0.12); ctx.lineTo(0,-t*0.34); ctx.lineTo(t*0.22,-t*0.27); ctx.lineTo(0,-t*0.2); ctx.stroke(); }
  else if(n.includes('biblioteca')){ ctx.fillRect(-t*0.3,-t*0.28,t*0.6,t*0.56);
    ctx.beginPath(); for(let i=-1;i<=1;i++){ ctx.moveTo(i*t*0.15,-t*0.28); ctx.lineTo(i*t*0.15,-t*0.05);} ctx.stroke(); }
  else if(n.includes('shopping')){ ctx.fillRect(-t*0.28,-t*0.1,t*0.56,t*0.42);
    ctx.beginPath(); ctx.arc(0,-t*0.1,t*0.16,Math.PI,0); ctx.stroke(); }
  else if(n.includes('usina')){ ctx.beginPath(); ctx.moveTo(-t*0.34,t*0.24); ctx.lineTo(-t*0.12,-t*0.3);
    ctx.lineTo(t*0.1,t*0.24); ctx.closePath(); ctx.stroke(); ctx.beginPath(); ctx.arc(t*0.2,0,t*0.16,0,7); ctx.stroke(); }
  else if(n.includes('boteco')||n.startsWith('bar ')){ ctx.fillRect(-t*0.2,-t*0.3,t*0.4,t*0.6);
    ctx.beginPath(); ctx.arc(t*0.28,0,t*0.14,0,7); ctx.stroke(); }
  else if(n.includes('restaurante')||n.includes('cantina')){ ctx.beginPath(); ctx.arc(0,t*0.05,t*0.3,Math.PI,0); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-t*0.38,t*0.16); ctx.lineTo(t*0.38,t*0.16); ctx.stroke(); }
  else if(n.includes('café')||n.includes('cafe')||n.includes('lanchonete')){ ctx.fillRect(-t*0.24,-t*0.12,t*0.42,t*0.36);
    ctx.beginPath(); ctx.arc(t*0.24,t*0.06,t*0.12,0,7); ctx.stroke(); }
  else if(n.includes('mercearia')||n.includes('mercado')){ ctx.fillRect(-t*0.3,-t*0.02,t*0.6,t*0.34);
    ctx.beginPath(); ctx.arc(0,-t*0.02,t*0.18,Math.PI,0); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(0,0,t*0.2,0,7); ctx.fill(); }
  ctx.restore();
}
function desenhar(){
  ctx.clearRect(0,0,W,H); ctx.fillStyle=BASE.bg; ctx.fillRect(0,0,W,H);
  ctx.lineJoin='round'; ctx.lineCap='round';
  if(L('L-relevo') && relevoImg.src && relevoImg.complete){ ctx.save(); ctx.globalAlpha=BASE.relevoAlpha;
    ctx.drawImage(relevoImg, X(0),Y(0),5000*view.s,5000*view.s); ctx.restore(); }
  // corredores de rua (seção inteira: pista + calçada — sem vazar relevo na testada)
  if(L('L-ruas') && DATA.corredores){ ctx.fillStyle=BASE.corridor; ctx.globalAlpha=0.92;
    for(const c of DATA.corredores) for(const poly of c.polys){ ctx.beginPath();
      poly.forEach(ring=>{ ring.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath(); });
      ctx.fill('evenodd'); }
    ctx.globalAlpha=1; }
  // lotes
  const s=view.s;
  if(L('L-malha')||L('L-abandonados')){
    for(const lt of DATA.lotes){
      const poly=lt[8]; let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
      for(const p of poly){ if(p[0]<x0)x0=p[0]; if(p[0]>x1)x1=p[0]; if(p[1]<y0)y0=p[1]; if(p[1]>y1)y1=p[1]; }
      if(!visivel(x0,y0,x1,y1)) continue;
      const aband = lt[4].includes('abandonado');
      if(aband && !L('L-abandonados')) continue;
      if(s>=0.30){ ctx.beginPath(); poly.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath();
        ctx.fillStyle = L('L-abandonados')&&aband ? '#e4572e' : corTipo(lt[4]); ctx.globalAlpha=BASE.lotAlpha; ctx.fill(); ctx.globalAlpha=1;
        ctx.strokeStyle='rgba(20,16,8,0.5)'; ctx.lineWidth=0.5; ctx.stroke();
        if(s>=0.8 && lt[9]){ for(const pd of lt[9]){ ctx.beginPath();
          pd.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath();
          ctx.fillStyle='#5b4a3a'; ctx.globalAlpha=0.92; ctx.fill(); ctx.globalAlpha=1;
          ctx.strokeStyle='#2e2419'; ctx.lineWidth=0.8; ctx.stroke(); } } }
    } }
  if(L('L-hidro')){
    for(const hd of DATA.hidro){
      if(hd.largura_m===0){ ctx.beginPath(); hd.pts.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1])));
        ctx.closePath(); ctx.fillStyle='rgba(78,168,222,0.85)'; ctx.fill(); continue; }
      ctx.strokeStyle='#4ea8de'; ctx.lineCap='round';
      for(let i=0;i<hd.pts.length-1;i++){ const a=hd.pts[i], b=hd.pts[i+1];
        ctx.lineWidth=Math.min(Math.max(1.1,hd.largura_m*(0.35+0.65*i/Math.max(1,hd.pts.length-1))*view.s),30);
        ctx.beginPath(); ctx.moveTo(X(a[0]),Y(a[1])); ctx.lineTo(X(b[0]),Y(b[1])); ctx.stroke(); } } }
  // ruas e pontes
  if(L('L-ruas')){
    ctx.strokeStyle=BASE.street;
    for(const r of DATA.ruas){ ctx.lineWidth=Math.min(Math.max(0.8,(r.nome.startsWith('Avenida')?15:9)*view.s),44);
      ctx.beginPath();
      for(const ln of r.linhas){ if(ln.length<2) continue;
        ctx.moveTo(X(ln[0][0]),Y(ln[0][1]));
        for(let i=1;i<ln.length-1;i++){ const mx=(ln[i][0]+ln[i+1][0])/2, my=(ln[i][1]+ln[i+1][1])/2;
          ctx.quadraticCurveTo(X(ln[i][0]),Y(ln[i][1]),X(mx),Y(my)); }
        const _last=ln[ln.length-1]; ctx.lineTo(X(_last[0]),Y(_last[1])); }
      ctx.stroke(); }
    for(const p of DATA.pontes){ if(p.length<2) continue;
      const _ext=(a,b,f)=>[a[0]+(a[0]-b[0])*f, a[1]+(a[1]-b[1])*f];
      const trajeto=[_ext(p[0],p[1],0.35),...p,_ext(p[p.length-1],p[p.length-2],0.35)];
      const wdt=Math.min(Math.max(1.6,15*view.s),38);
      ctx.lineCap='butt';
      ctx.strokeStyle='#4a3a5c'; ctx.lineWidth=wdt+3; ctx.beginPath();
      trajeto.forEach((pt,i)=> i?ctx.lineTo(X(pt[0]),Y(pt[1])):ctx.moveTo(X(pt[0]),Y(pt[1]))); ctx.stroke();
      ctx.strokeStyle='#f2ecff'; ctx.lineWidth=wdt; ctx.beginPath();
      trajeto.forEach((pt,i)=> i?ctx.lineTo(X(pt[0]),Y(pt[1])):ctx.moveTo(X(pt[0]),Y(pt[1]))); ctx.stroke();
      ctx.setLineDash([5,5]); ctx.strokeStyle='#7a5ba0'; ctx.lineWidth=Math.max(1,wdt*0.18); ctx.beginPath();
      trajeto.forEach((pt,i)=> i?ctx.lineTo(X(pt[0]),Y(pt[1])):ctx.moveTo(X(pt[0]),Y(pt[1]))); ctx.stroke(); ctx.setLineDash([]);
      ctx.lineCap='round'; } }
  // infra
  if(L('L-infra')){
    const ram=DATA.infra.ramal, usi=DATA.infra.usina;
    if(ram){ ctx.strokeStyle='#ffd166'; ctx.globalAlpha=0.55; ctx.lineWidth=Math.min(Math.max(1.5,34*view.s),26); ctx.beginPath();
      ctx.moveTo(X(2250),Y(0)); ctx.lineTo(X(2250),Y(5000)); ctx.stroke(); }
    if(usi){ ctx.strokeStyle='#ffd166'; ctx.lineWidth=2; ctx.beginPath();
      usi.poligono.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath(); ctx.stroke(); }
    ctx.globalAlpha=1; }
  }
  // mata + trilhas
  if(L('L-mata')){
    for(const m of DATA.mata){ ctx.beginPath(); m.poligono.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath();
      ctx.fillStyle='#ffd16688'; ctx.fill(); ctx.strokeStyle='#ffd166'; ctx.lineWidth=1; ctx.stroke(); } }
  if(L('L-trilhas')){ ctx.strokeStyle='#ffd166'; ctx.setLineDash([6,4]); ctx.lineWidth=Math.min(Math.max(1,5*view.s),14);
    for(const t of DATA.trilhas){ for(const tr of (t.trajetos||[])){ ctx.beginPath(); tr.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.stroke(); } }
    ctx.setLineDash([]); }
  // subsolo
  const nivSel=document.getElementById('nivel-sub').value;
  if(L('L-subsolo')){
    ctx.strokeStyle='#b388ff'; ctx.lineWidth=Math.max(0.8,7*view.s);
    for(const t of DATA.tuneis){ if(nivSel && String(t.z)!==nivSel && !(Array.isArray(t.z)&&t.z.includes(+nivSel))) continue;
      ctx.beginPath(); t.trajeto.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.stroke(); }
    for(const sb of DATA.subsolo){ if(nivSel && String(sb.z)!==nivSel) continue;
      ctx.beginPath(); sb.poligono.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath();
      ctx.fillStyle='#b388ff66'; ctx.fill(); ctx.strokeStyle='#b388ff'; ctx.stroke(); } }
  // POIs (UPD-174: varios no mesmo endereco/lote ganham coluna de icones + rotulos empilhados e sem sobreposicao)
  if(L('L-pois')){ ctx.fillStyle='#ffd166'; ctx.font='11px system-ui'; ctx.textAlign='left';
    const vis=[];
    for(const p of DATA.pois){ const px=X(p.x), py=Y(p.y); if(px<-40||py<-40||px>W+40||py>H+40) continue; vis.push({p,px,py}); }
    const clusters=[]; const emCluster=new Set();
    for(const v of vis){ if(emCluster.has(v)) continue; const g=[v]; emCluster.add(v);
      for(const w of vis){ if(w!==v && !emCluster.has(w) && Math.hypot(w.px-v.px,w.py-v.py)<26){ g.push(w); emCluster.add(w); } }
      clusters.push(g); }
    const ocupados=[]; // retangulos {x0,y0,x1,y1} dos rotulos ja colocados (evita sobreposicao)
    const retLivre=(x,y,tw)=>{ const r={x0:x-3,y0:y-11,x1:x+tw+3,y1:y+3};
      return ocupados.some(o=> r.x0<o.x1 && r.x1>o.x0 && r.y0<o.y1 && r.y1>o.y0) ? null : r; };
    const passoI=Math.min(Math.max(14*view.s,13),34)+4;
    for(const g of clusters){
      const n=g.length, iy0=g[0].py-(n-1)*passoI/2;
      g.forEach((v,i)=>{ v.ix=v.px; v.iy = n>1 ? iy0+i*passoI : v.py; });
      for(const v of g){
        if(n>1){ ctx.strokeStyle='rgba(255,209,102,0.7)'; ctx.lineWidth=1; ctx.beginPath();
          ctx.moveTo(v.px,v.py); ctx.lineTo(v.ix,v.iy); ctx.stroke(); }
        iconePOI(v.p,v.ix,v.iy); }
      if(view.s>=0.5){
        g.forEach((v,i)=>{
          const tw=ctx.measureText(v.p.nome).width;
          const cand=[ // direita do icone deslocado, pilha no ponto real, esquerda, abaixo, acima
            [v.ix+12, v.iy-4],
            [v.px+12, v.py-(n-1)*7+i*14],
            [v.ix-tw-12, v.iy-4],
            [v.px+12, v.py+18+i*14],
            [v.px+12, v.py-14-(n-1-i)*14] ];
          let pos=null, ret=null;
          for(const c of cand){ ret=retLivre(c[0],c[1],tw); if(ret){ pos=c; break; } }
          if(!pos){ // varredura em volta do ponto ate achar espaco livre
            outer: for(let dy=-84; dy<=84; dy+=14){ for(const dx of [12,-tw-12]){ const c=[v.px+dx, v.py+dy];
              ret=retLivre(c[0],c[1],tw); if(ret){ pos=c; break outer; } } } }
          if(!pos) return; // sem espaco: icone fica, rotulo omitido (clique/busca ainda acham o POI)
          ocupados.push(ret);
          if(Math.abs(pos[0]-v.ix)>14 || Math.abs(pos[1]-v.iy)>6){ ctx.strokeStyle='rgba(255,233,176,0.55)'; ctx.lineWidth=1;
            ctx.beginPath(); ctx.moveTo(v.ix+(pos[0]<v.ix?-10:10), v.iy); ctx.lineTo(pos[0]+(pos[0]<v.ix?tw:0), pos[1]-3); ctx.stroke(); }
          ctx.strokeStyle='rgba(0,0,0,0.65)'; ctx.lineWidth=3; ctx.strokeText(v.p.nome,pos[0],pos[1]);
          ctx.fillStyle='#ffe9b0'; ctx.fillText(v.p.nome,pos[0],pos[1]); ctx.fillStyle='#ffd166'; });
        ctx.textAlign='left'; } } }
  // faccoes
  if(L('L-faccoes')){ ctx.fillStyle='#ff5470';
    for(const f of DATA.faccoes){ const px=X(f.x), py=Y(f.y); if(px<-40||py<-40||px>W+40||py>H+40) continue;
      ctx.beginPath(); ctx.moveTo(px,py-7); ctx.lineTo(px+6,py); ctx.lineTo(px,py+7); ctx.lineTo(px-6,py); ctx.closePath(); ctx.fill();
      if(view.s>=0.35){ ctx.fillStyle='#ffb3c1'; ctx.fillText(f.faccao+' ('+f.papel+')',px+8,py+3); ctx.fillStyle='#ff5470'; } } }
  // rotulos de bairro / ruas / numeros (nivel de detalhe por zoom)
  if(L('L-bairros') && view.s>=0.12 && view.s<0.9){
    ctx.font='600 '+(view.s>=0.5?15:12)+'px system-ui'; ctx.textAlign='center';
    const porB={}; for(const lt of DATA.lotes){ (porB[lt[2]]=porB[lt[2]]||[]).push(lt); }
    for(const bname in porB){ const ls=porB[bname]; let nowhere=false; const cx=ls.reduce((a,l)=>a+l[6][0],0)/ls.length, cy=ls.reduce((a,l)=>a+l[6][1],0)/ls.length;
      const px=X(cx),py=Y(cy); if(px<-80||py<-40||px>W+80||py>H+40) continue;
      const _tw=ctx.measureText(bname).width;
      ctx.fillStyle = BASE.label==='#263238' ? 'rgba(255,255,255,0.88)' : 'rgba(16,20,24,0.82)';
      ctx.beginPath(); if(ctx.roundRect)ctx.roundRect(px-_tw/2-7,py-13,_tw+14,19,9); else ctx.rect(px-_tw/2-7,py-13,_tw+14,19); ctx.fill();
      ctx.fillStyle=BASE.label; ctx.fillText(bname,px,py+1); }
    ctx.textAlign='left'; }
  if(L('L-ruas') && view.s>=0.45 && view.s<2.4){
    ctx.font='11px system-ui';
    for(const r of DATA.ruas){ let best=null,bl=0;
      for(const _ln of r.linhas){ for(let _i=0;_i<_ln.length-1;_i++){ const sg=[_ln[_i],_ln[_i+1]];
        const dx=sg[1][0]-sg[0][0], dy=sg[1][1]-sg[0][1], ll=dx*dx+dy*dy;
        if(ll>bl){ bl=ll; best=[(sg[0][0]+sg[1][0])/2,(sg[0][1]+sg[1][1])/2,Math.atan2(dy,dx)]; } } }
      if(!best || Math.sqrt(bl)*view.s<80) continue; const px=X(best[0]), py=Y(best[1]); if(px<-60||py<-20||px>W+60||py>H+20) continue;
      ctx.save(); ctx.translate(px,py); let _ang=best[2]; if(_ang>Math.PI/2)_ang-=Math.PI; if(_ang<-Math.PI/2)_ang+=Math.PI; ctx.rotate(_ang); ctx.textAlign='center';
      ctx.strokeStyle='rgba(0,0,0,0.6)'; ctx.lineWidth=3; ctx.strokeText(r.nome,0,0);
      ctx.fillStyle='#fff3cf'; ctx.fillText(r.nome,0,0); ctx.restore(); } }
  if(L('L-numeros') && view.s>=1.6){
    ctx.font='10px system-ui'; ctx.fillStyle='#ffe9b0';
    for(const lt of DATA.lotes){ if(!lt[1]) continue; const px=X(lt[6][0]), py=Y(lt[6][1]); if(px<-20||py<-20||px>W+20||py>H+20) continue;
      ctx.fillText(lt[1],px-6,py+3); } }
  if(destaque){ ctx.strokeStyle='#ff5470'; ctx.lineWidth=2.5; ctx.beginPath();
    ctx.arc(X(destaque[0]),Y(destaque[1]),16,0,7); ctx.stroke(); }
  document.getElementById('zoomlbl').textContent = 'zoom ' + view.s.toFixed(2) + ' px/m';
}
// interacoes
let arrastando=null;
cv.addEventListener('mousedown',e=>{ arrastando={x:e.clientX,y:e.clientY,moved:false}; });
addEventListener('mousemove',e=>{
  const r=cv.getBoundingClientRect();
  const wx=view.cx+(e.clientX-r.left-W/2)/view.s, wy=view.cy+(e.clientY-r.top-H/2)/view.s;
  document.getElementById('coord').textContent = `x ${wx.toFixed(0)} m · y ${wy.toFixed(0)} m`;
  if(arrastando){ const dx=e.clientX-arrastando.x, dy=e.clientY-arrastando.y;
    if(Math.abs(dx)+Math.abs(dy)>3) arrastando.moved=true;
    view.cx-=dx/view.s; view.cy-=dy/view.s; arrastando.x=e.clientX; arrastando.y=e.clientY; desenhar(); } });
addEventListener('mouseup',e=>{ const foiClique=arrastando && !arrastando.moved; arrastando=null; if(foiClique) clicar(e); });
cv.addEventListener('wheel',e=>{ e.preventDefault();
  const f=e.deltaY<0?1.18:0.85; const r=cv.getBoundingClientRect();
  const wx=view.cx+(e.clientX-r.left-W/2)/view.s, wy=view.cy+(e.clientY-r.top-H/2)/view.s;
  view.s=Math.max(0.08,Math.min(6,view.s*f));
  view.cx=wx-(e.clientX-r.left-W/2)/view.s; view.cy=wy-(e.clientY-r.top-H/2)/view.s; desenhar(); },{passive:false});
document.getElementById('z-in').onclick=()=>{ view.s=Math.min(6,view.s*1.3); desenhar(); };
document.getElementById('z-out').onclick=()=>{ view.s=Math.max(0.08,view.s/1.3); desenhar(); };
document.getElementById('z-home').onclick=()=>{ view={cx:2500,cy:2500,s:Math.min(W,H)/5200}; desenhar(); };
document.querySelectorAll('#painel input[type=checkbox], #nivel-sub').forEach(el=>el.addEventListener('change',desenhar));
document.getElementById('base-style').addEventListener('change',()=>{ aplicarBase(); desenhar(); });
document.getElementById('btn-painel').onclick=()=>{ const p=document.getElementById('painel'); p.style.display=(p.style.display==='none'?'block':'none'); };
aplicarBase();
function pointInPoly(x,y,poly){ let inside=false; for(let i=0,j=poly.length-1;i<poly.length;j=i++){
  const xi=poly[i][0],yi=poly[i][1],xj=poly[j][0],yj=poly[j][1];
  if(((yi>y)!==(yj>y)) && (x < (xj-xi)*(y-yi)/(yj-yi)+xi)) inside=!inside; } return inside; }
function mostrarInfo(html){ const d=document.getElementById('info'); d.innerHTML=html; d.style.display='block'; }
function clicar(e){
  const r=cv.getBoundingClientRect();
  const wx=view.cx+(e.clientX-r.left-W/2)/view.s, wy=view.cy+(e.clientY-r.top-H/2)/view.s;
  // POIs primeiro
  for(const p of DATA.pois){ if(Math.hypot(wx-p.x,wy-p.y)<90/view.s+20){
    mostrarInfo(`<b>${p.nome}</b><br>${p.endereco}<br>lote ${p.lote||'-'} · x ${p.x} m · y ${p.y} m`); destaque=[p.x,p.y]; desenhar(); return; } }
  for(let li=0; li<DATA.lotes.length; li++){ const lt=DATA.lotes[li]; if(pointInPoly(wx,wy,lt[8])){
    const pf=(DATA.plataformas||[])[li];
    mostrarInfo(`<b>Lote ${lt[0]} — nº ${lt[1]}</b><br>Tipo: ${lt[4]}<br>Área: ${lt[5]} m² · Altitude: ${lt[7]} m<br>Rua: ${lt[3]}<br>Bairro: ${lt[2]}` + (pf && pf[0]!=null ? `<br>Plataforma: cota ${pf[0]} m · desnível ${pf[1]} m (quadra ref ${pf[2]} m)` : ''));
    destaque=lt[6]; desenhar(); return; } }
  document.getElementById('info').style.display='none'; }
// niveis de subsolo no select
(function(){ const zs=[...new Set(DATA.subsolo.map(s=>s.z))].sort((a,b)=>a-b);
  const sel=document.getElementById('nivel-sub');
  for(const z of zs){ const o=document.createElement('option'); o.value=z; o.textContent='Subsolo '+Math.abs(z); sel.appendChild(o); } })();
// busca (UPD-175: indice unico de lugares — POIs, Ramal/Usina, subsolo/Catacumbas, mata,
// trilhas, hidro, faccoes, bairros, ruas — com casamento sem acento/parcial e Enter)
(function(){ const norm=s=>String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().trim();
  const nomes=new Set();
  (DATA.lugares||[]).forEach(l=>nomes.add(l.nome));
  DATA.bairros.forEach(b=>nomes.add(b.nome));
  DATA.ruas.forEach(r=>nomes.add(r.nome));
  const dl=document.getElementById('sugestoes');
  for(const n of [...nomes].sort()){ const o=document.createElement('option'); o.value=n; dl.appendChild(o); }
  function ir(l){ view.cx=l.x; view.cy=l.y; view.s=Math.max(view.s,l.zoom||1.2); destaque=[l.x,l.y];
    if(l.camada){ const cb=document.getElementById(l.camada); if(cb) cb.checked=true;
      if(l.camada==='L-subsolo' && l.z!==undefined && l.z!==null){ const sel=document.getElementById('nivel-sub'); if(sel) sel.value=String(l.z); } }
    mostrarInfo('<b>'+l.nome+'</b><br>'+(l.info||'')); desenhar(); }
  function buscar(q0){ const q=norm(q0); if(!q) return;
    const L0=DATA.lugares||[];
    const achado=L0.find(l=>norm(l.nome)===q)
      || L0.find(l=>norm(l.nome).includes(q))
      || L0.find(l=>q.split(/\s+/).every(t=>norm(l.nome).includes(t)))
      || L0.find(l=>norm(l.nome).split(/\s+/).every(t=>q.includes(t)));
    if(achado){ ir(achado); return; }
    const b=DATA.bairros.find(b=>norm(b.nome)===q || norm(b.nome).includes(q));
    if(b){ const ls=DATA.lotes.filter(l=>l[2]===b.nome); if(ls.length){ view.cx=ls.reduce((a,l)=>a+l[6][0],0)/ls.length; view.cy=ls.reduce((a,l)=>a+l[6][1],0)/ls.length; view.s=Math.max(view.s,0.5); destaque=[view.cx,view.cy]; desenhar(); } } }
  const inp=document.getElementById('busca');
  inp.addEventListener('change',e=>buscar(e.target.value));
  inp.addEventListener('keydown',e=>{ if(e.key==='Enter'){ e.preventDefault(); buscar(e.target.value); } });
})();
view.s=0.17; resize();
</script></body></html>
"""


if __name__ == "__main__":
    main()
