#!/usr/bin/env python3
"""Etapa 12 do CityGenMapPlan — Mapa Interativo HTML (autonomo).

Gera um HTML unico estilo Google Maps (pan/zoom proprios, sem CDN)
sobre a planta congelada: 3 temas de cores, camadas (base de classes,
relevo sombreado, hidrografia, lotes, ruas, bairros, POIs, enderecos,
Ramal, subsolo por nivel com tuneis/camaras/entradas/conexoes), busca
sem acentos por endereco/rua/bairro/POI e clique para inspecionar.
Consome: nomeacao (9.5), pixel (10), ramal (9.6), subsolo (11), DEM.
Saida: data/rerun2/mapa_html/mapa-interativo-tapera.html + stats.json.
"""
import argparse
import base64
import io
import json
import math
import os
import time

import numpy as np
from shapely.geometry import LineString, MultiPolygon, Polygon
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0


def log(msg):
    print(f"[HTML] {msg}", flush=True)


def b64_png(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# Paleta categorica PADRAO (UPD-391): mesma do pixel (classes), matizes
# separados + luminancias distintas por familia. Claro/Noir derivam por
# HLS preservando matiz+saturacao (sem lavagem uniforme que fundia as
# classes): claro clareia lotes/fundos e mantem vias escuras; noir
# escurece mantendo a separacao de matiz.
PADRAO_PALETTE = {
    "fora_da_zona_urbana": (38, 51, 42), "agua": (0, 114, 178),
    "vazio_urbano": (157, 179, 138),
    # UPD-395: rua e UM elemento so (asfalto), sem cor por origem/formiga
    "rua": (110, 110, 110), "ponte": (150, 105, 55),
    "lote_residencial_denso": (195, 178, 224),
    "lote_residencial": (245, 203, 167), "lote_comercial": (214, 69, 51),
    "lote_publico_grandes": (127, 163, 200), "lote_unico": (196, 139, 60),
    "lote_equipamento": (126, 79, 163), "lote_abandonado": (107, 79, 58),
    "via_ferrea": (176, 125, 43), "lote_ferroviario": (74, 74, 82),
    "area_usina": (62, 107, 140), "bunker_superficie": (122, 132, 80),
    "trilha": (245, 197, 66), "camping": (127, 209, 174),
    "cabana_caca": (138, 90, 51),
}
_LINHAS = {"rua", "ponte", "via_ferrea", "trilha"}


def _hls(cor, dl=None, lmin=None, lmax=None):
    import colorsys
    h, l, s = colorsys.rgb_to_hls(cor[0] / 255, cor[1] / 255, cor[2] / 255)
    if dl is not None:
        l = l + dl
    if lmin is not None:
        l = max(l, lmin)
    if lmax is not None:
        l = min(l, lmax)
    l = min(0.96, max(0.03, l))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


def temas_base(cls_idx, legenda):
    nomes = {int(k): v["nome"] for k, v in legenda["classes"].items()}
    sub = cls_idx[::2, ::2]
    temas = {}
    for tema in ("padrao", "claro", "noir"):
        lut = np.zeros((256, 3), np.uint8)
        for cid, nome in nomes.items():
            base = PADRAO_PALETTE.get(nome, (128, 128, 128))
            if tema == "padrao":
                c = base
            elif tema == "claro":
                if nome == "fora_da_zona_urbana":
                    c = (233, 229, 211)
                elif nome == "vazio_urbano":
                    c = (214, 222, 196)
                elif nome in _LINHAS:
                    c = _hls(base, dl=-0.06, lmin=0.18)
                elif nome == "agua":
                    c = _hls(base, dl=0.14)
                else:
                    c = _hls(base, lmin=0.72)
            else:
                if nome == "fora_da_zona_urbana":
                    c = (12, 16, 13)
                elif nome == "vazio_urbano":
                    c = (34, 42, 32)
                elif nome in _LINHAS:
                    c = _hls(base, dl=0.10, lmin=0.42)
                else:
                    c = _hls(base, dl=-0.16, lmin=0.14)
            lut[cid] = c
        from PIL import Image
        temas[tema] = b64_png(Image.fromarray(lut[sub]))
    return temas


def hillshade_png(dem):
    from PIL import Image
    gy, gx = np.gradient(dem.astype(np.float32), 10.0, 10.0)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az = math.radians(315.0)
    alt = math.radians(45.0)
    sh = (np.cos(alt) * np.cos(slope)
          + math.sin(alt) * np.sin(slope) * np.cos(az - aspect))
    sh = np.clip(sh, 0, 1)
    lo, hi = np.nanpercentile(sh, 2), np.nanpercentile(sh, 98)
    f_sh = 0.5 + 0.65 * np.clip((sh - lo) / max(hi - lo, 1e-9), 0, 1)
    # hipsometria: verde (planicie) -> ocre -> marrom -> rocha/pico claro,
    # modulada pela sombra do relevo
    elo, ehi = np.nanpercentile(dem, 3), np.nanpercentile(dem, 97)
    t = np.clip((dem - elo) / max(ehi - elo, 1e-9), 0, 1).ravel()
    stops_x = [0.0, 0.35, 0.62, 0.84, 1.0]
    stops = [(96, 128, 84), (170, 168, 112), (158, 116, 78),
             (130, 102, 98), (240, 238, 230)]
    chans = [np.interp(t, stops_x, [c[i] for c in stops]) for i in range(3)]
    img = np.dstack([np.clip(c.reshape(dem.shape) * f_sh, 0, 255)
                     for c in chans]).astype(np.uint8)
    return b64_png(Image.fromarray(img))


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 12: HTML")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--nomeacao", default=os.path.join(
        ROOT, "data", "rerun2", "nomeacao", "nomeacao.json"))
    ap.add_argument("--lotes-nomeados", default=os.path.join(
        ROOT, "data", "rerun2", "nomeacao", "lotes_nomeados.json"))
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "rerun2", "ruas_emergentes", "streets.json"))
    ap.add_argument("--ramal", default=os.path.join(
        ROOT, "data", "rerun2", "ramal", "ramal.json"))
    ap.add_argument("--subsolo", default=os.path.join(
        ROOT, "data", "rerun2", "subsolo", "subsolo.json"))
    ap.add_argument("--classes-png", default=os.path.join(
        ROOT, "data", "rerun2", "pixel_map_1m", "mapa_classes_1m.png"))
    ap.add_argument("--legenda", default=os.path.join(
        ROOT, "data", "rerun2", "pixel_map_1m", "legenda.json"))
    ap.add_argument("--selvagem", default=os.path.join(
        ROOT, "data", "rerun2", "selvagem", "selvagem.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "rerun2", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "rerun2", "terrain_tapera_agua.npy"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "rerun2", "mapa_html"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    from PIL import Image
    import cv2
    nomeacao = json.load(open(args.nomeacao, encoding="utf-8"))
    lots = json.load(open(args.lotes_nomeados, encoding="utf-8"))
    streets = json.load(open(args.streets, encoding="utf-8"))
    ramal = json.load(open(args.ramal, encoding="utf-8")) \
        if os.path.exists(args.ramal) else {"estruturas": [], "eixo": [],
                                            "faixa_poligono": []}
    subsolo = json.load(open(args.subsolo, encoding="utf-8")) \
        if os.path.exists(args.subsolo) else {"niveis": [],
                                             "conexoes_verticais": []}
    selvagem = json.load(open(args.selvagem, encoding="utf-8")) \
        if os.path.exists(args.selvagem) else {"trilhas": [], "estruturas": []}
    legenda = json.load(open(args.legenda, encoding="utf-8"))
    cls_idx = np.array(Image.open(args.classes_png))

    def ipts(pts):
        return [[int(round(float(x))), int(round(float(y)))] for x, y in pts]

    # ruas com geometria encadeada
    arestas = streets["grafo"]["arestas"]
    ruas = []
    for r in nomeacao["ruas"]:
        pts = []
        for ei in r["arestas"]:
            pts.extend(ipts(arestas[ei].get("pts", [])))
        if pts:
            ruas.append({"n": r["nome"], "c": r["classe"],
                         "pm": [int(round(r["ponto_medio"][0])),
                                int(round(r["ponto_medio"][1]))],
                         "p": pts})
    # UPD-394: poligonos-fonte das ruas (os mesmos do pixel), subtraidos dos
    # lotes. O desenho antigo pintava tracos de 11/16 m centrados no eixo por
    # cima dos lotes (vazava nas curvas/pontas e parecia "rua cortando lote");
    # os poligonos reais so ocupam os vaos entre lotes, por construcao.
    _lot_polys = [Polygon(l["pts"]) for l in lots]
    _lot_tree = STRtree(_lot_polys)
    # UPD-397: ruas tambem subtraem a agua (elemento nao cruza elemento);
    # a etapa 9 ja clipa as fontes, isto e a garantia no desenho.
    _union_agua_html = Polygon()
    try:
        _ag_h = (np.load(args.agua) > 0).astype(np.uint8)
        _cts_h, _ = cv2.findContours(_ag_h, cv2.RETR_EXTERNAL,
                                     cv2.CHAIN_APPROX_SIMPLE)
        _wp_h = []
        for _c in _cts_h:
            _pts_h = [(float(p[0][0]) * 10 + 5, MAP_M - float(p[0][1]) * 10 - 5)
                      for p in _c]
            if len(_pts_h) >= 4:
                _gp_h = Polygon(_pts_h)
                if not _gp_h.is_valid:
                    _gp_h = _gp_h.buffer(0)
                if not _gp_h.is_empty:
                    _wp_h.append(_gp_h)
        if _wp_h:
            from shapely.ops import unary_union as _uu_h
            # UPD-403: agua CRUA (sem folga): a fonte nao e mais subtraida;
            # a interseccao fonte ∩ agua vira o deck de ponte desenhado.
            _union_agua_html = _uu_h(_wp_h)
    except Exception:
        _union_agua_html = Polygon()
    ruas_poly = {}
    pontes_fonte_poly = []
    for t in streets.get("trechos_fonte", []):
        partes = []
        for poly in t["poligono"]:
            try:
                g = Polygon(poly[0],
                            [r for r in poly[1:] if len(r) >= 4])
            except Exception:
                continue
            if not g.is_valid:
                g = g.buffer(0)
            for idx in _lot_tree.query(g):
                if not g.is_empty:
                    g = g.difference(_lot_polys[idx])
            # UPD-403: a agua NAO subtrai a fonte (a rua cruza o rio);
            # o trecho sobre a agua e coletado como ponte (abaixo).
            if g.is_empty:
                continue
            if isinstance(g, MultiPolygon):
                partes.extend(g.geoms)
            elif isinstance(g, Polygon):
                partes.append(g)
        aneis = []
        for g in partes:
            aneis.append(ipts(g.exterior.coords))
            for ring in g.interiors:
                aneis.append(ipts(ring.coords))
            # UPD-403: deck = fonte ∩ agua crua, so sobre a agua (sem
            # extensao de margem): e o trecho que o pixel pinta ponte.
            if not _union_agua_html.is_empty:
                _inter_p = g.intersection(_union_agua_html)
                _partes_inter = []
                if isinstance(_inter_p, MultiPolygon):
                    _partes_inter = list(_inter_p.geoms)
                elif isinstance(_inter_p, Polygon) and not _inter_p.is_empty:
                    _partes_inter = [_inter_p]
                for _gp2 in _partes_inter:
                    aneis_p2 = [ipts(_gp2.exterior.coords)]
                    for _ring_p2 in _gp2.interiors:
                        aneis_p2.append(ipts(_ring_p2.coords))
                    pontes_fonte_poly.append(aneis_p2)
        if aneis:
            ruas_poly.setdefault(t["classe"], []).append(aneis)
    # UPD-401: pontes sao decks sobre a agua (etapa 9): aqui so subtraem
    # lotes; a agua NAO subtrai (ponte existe sobre ela, por desenho).
    pontes_poly = []
    for p in streets.get("pontes", []):
        aneis_p = []
        for poly in p["poligono"]:
            try:
                g = Polygon(poly[0], [r for r in poly[1:] if len(r) >= 4])
            except Exception:
                continue
            if not g.is_valid:
                g = g.buffer(0)
            for idx in _lot_tree.query(g):
                if not g.is_empty:
                    g = g.difference(_lot_polys[idx])
            if g.is_empty:
                continue
            _partes_p = list(g.geoms) if isinstance(g, MultiPolygon) \
                else [g]
            for _gp in _partes_p:
                aneis_p.append(ipts(_gp.exterior.coords))
                for _ring_p in _gp.interiors:
                    aneis_p.append(ipts(_ring_p.coords))
        if aneis_p:
            pontes_poly.append(aneis_p)
    pontes_poly.extend(pontes_fonte_poly)
    # lotes
    lotes_out = []
    for l in lots:
        # ponto representativo GARANTIDO dentro do poligono (a media de
        # vertices caia no lote vizinho em lote nao-convexo - UPD-388)
        rp = Polygon(l["pts"]).representative_point()
        lotes_out.append({
            "id": l["id"], "s": l["schema"], "a": int(round(l["area_m2"])),
            "num": l["numero"], "rua": l["rua_nome"],
            "bairro": l["bairro_nome"], "end": l["endereco"],
            "poi": l["poi_canonico"], "disp": l["disposicao"],
            "ct": [int(round(rp.x)), int(round(rp.y))],
            "p": ipts(l["pts"]),
        })
    by_id = {l["id"]: l for l in lotes_out}
    pois = []
    for li in nomeacao["pois_canonicos_ligados"]:
        lot = by_id.get(li["lote_id"])
        if lot:
            rua_p = lot["rua"]
            endc = (f"{rua_p}, {lot['num']}" if lot["num"] is not None
                    else (f"{rua_p} (sem numero)" if rua_p else "(sem rua)"))
            if lot["bairro"]:
                endc += f" — {lot['bairro']}"
            endc += f" ({li['poi_nome']})"
            pois.append({"n": li["poi_nome"], "id": li["poi_id"],
                         "end": li["endereco"], "endc": endc,
                         "num": lot["num"], "rua": lot["rua"],
                         "bairro": lot["bairro"],
                         "x": lot["ct"][0], "y": lot["ct"][1],
                         "lote": li["lote_id"]})
    bairros = [{"n": b["nome"], "r": [int(round(v)) for v in b["celula_m"]],
                "ct": [int(round(b["centro"][0])), int(round(b["centro"][1]))]}
               for b in nomeacao["bairros"]]
    ramal_out = {
        "eixo": [[int(round(e["x"])), int(round(e["y"])),
                  round(float(e["z"]), 0)] for e in ramal.get("eixo", [])],
        "faixa": ipts(ramal["faixa_poligono"][0]) if ramal.get("faixa_poligono") else [],
        "estruturas": [{"n": e["nome"], "t": e["tipo"],
                        "ct": [int(round(e["centro"][0])),
                               int(round(e["centro"][1]))],
                        "p": ipts(e["pts"])} for e in ramal.get("estruturas", [])],
    }
    niveis_out = []
    for nv in subsolo.get("niveis", []):
        tun = []
        for t in nv["tuneis"]:
            ls = LineString(t["pts"]).simplify(6.0, preserve_topology=False)
            if ls.is_empty:
                continue
            tun.append(ipts(list(ls.coords)))
        niveis_out.append({
            "nome": nv["nome"], "z": nv["nivel"], "zf": nv["z_faixa"],
            "tipo": nv["tipo"], "estilo": nv["estilo"], "sis": nv["sistema"],
            "area": [int(round(v)) for v in nv["area"]],
            "tun": tun,
            "cam": [{"p": ipts(c["pts"]),
                     "ct": [int(round(c["centro"][0])),
                            int(round(c["centro"][1]))],
                     "f": c["forma"]} for c in nv["camaras"]],
            "ent": [{"x": int(round(e["x"])), "y": int(round(e["y"])),
                     "n": e["origem_nome"], "t": e["origem_tipo"]}
                    for e in nv["entradas"]],
        })
    selvagem_out = {
        "trilhas": [{"n": t["nome"], "c": t["comprimento_m"],
                     "g": t["desnivel_positivo_m"],
                     "p": ipts(LineString(t["pts"]).simplify(
                         5.0, preserve_topology=False).coords)}
                    for t in selvagem.get("trilhas", [])],
        "estruturas": [{"n": e["nome"], "t": e["tipo"], "q": e["quadrante"],
                        "ct": [int(round(e["centro"][0])),
                               int(round(e["centro"][1]))],
                        "a": int(round(e["area_m2"])),
                        "p": ipts(e["pts"])}
                       for e in selvagem.get("estruturas", [])],
    }
    conexoes = [{"x": int(round(c["x"])), "y": int(round(c["y"])),
                 "a": c["de_nivel"], "b": c["para_nivel"],
                 "sa": c["de_sistema"], "sb": c["para_sistema"]}
                for c in subsolo.get("conexoes_verticais", [])]
    # hidrografia vetorial simplificada da mascara 10 m
    agua = (np.load(args.agua) > 0).astype(np.uint8)
    contornos, _ = cv2.findContours(agua, cv2.RETR_EXTERNAL,
                                    cv2.CHAIN_APPROX_SIMPLE)
    hidro = []
    for c in contornos:
        approx = cv2.approxPolyDP(c, 1.5, True)
        pts = [(float(p[0][0]) * 10 + 5, MAP_M - float(p[0][1]) * 10 - 5)
               for p in approx]
        # Chaikin fechado x2: lago/rio organicos, nao poligono facetado
        for _ in range(2):
            if len(pts) < 4:
                break
            out = []
            for i in range(len(pts)):
                a = pts[i]
                b = pts[(i + 1) % len(pts)]
                out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
                out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
            pts = out
        pts_i = [[int(round(x)), int(round(y))] for x, y in pts]
        if len(pts_i) >= 4:
            hidro.append(pts_i)
    dem = np.load(args.altura)

    dados = {"ruas": ruas, "ruas_poly": ruas_poly, "pontes_poly": pontes_poly,
             "lotes": lotes_out,
             "pois": pois,
             "bairros": bairros, "ramal": ramal_out,
             "selvagem": selvagem_out,
             "niveis": niveis_out, "conexoes": conexoes, "hidro": hidro}
    bases = temas_base(cls_idx, legenda)
    dados["_bases"] = bases
    dados["_relevo"] = hillshade_png(dem)

    html = TEMPLATE.replace("__DADOS__", json.dumps(dados, ensure_ascii=False,
                                                     separators=(",", ":")))
    destino = os.path.join(args.out, "mapa-interativo-tapera.html")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(html)
    stats = {"etapa": "mapa interativo HTML (CityGenMapPlan etapa 12)",
             "seed": args.seed,
             "resumo": {"ruas": len(ruas), "lotes": len(lotes_out),
                        "pois": len(pois), "bairros": len(bairros),
                        "niveis_subsolo": len(niveis_out),
                        "conexoes": len(conexoes),
                        "hidro_poligonos": len(hidro),
                        "arquivo_bytes": os.path.getsize(destino),
                        "arquivo": "mapa-interativo-tapera.html"},
             "tempo_total_s": round(time.time() - t0, 1)}
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"html {stats['resumo']['arquivo_bytes']/1e6:.2f} MB "
        f"ruas={len(ruas)} lotes={len(lotes_out)} pois={len(pois)} "
        f"niveis={len(niveis_out)} tempo={time.time() - t0:.0f}s")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Tapera — Mapa Interativo (CityGenMapPlan)</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
:root{--bg:#1d2b23;--panel:#14201aee;--txt:#e8e4d8;--acc:#ffb347;--acc2:#37d67a}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--txt);font:14px/1.45 system-ui,Segoe UI,sans-serif;overflow:hidden}
#app{position:relative;width:100%;height:100dvh}
canvas#map{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab;touch-action:none}
canvas#map:active{cursor:grabbing}
.panel{position:absolute;background:var(--panel);border:1px solid #ffffff2a;border-radius:10px;padding:10px 12px;backdrop-filter:blur(3px)}
#layers{left:calc(10px + env(safe-area-inset-left));top:calc(10px + env(safe-area-inset-top));width:228px;max-height:calc(100% - 130px);overflow:auto;z-index:30}
#layers-toggle{display:none;width:100%;margin-bottom:6px;background:#0d1512;color:var(--txt);border:1px solid #ffffff33;border-radius:6px;padding:7px 10px;font-size:14px;cursor:pointer;text-align:left}
#layers.collapsed{width:auto;padding:6px 8px}
#layers.collapsed>*:not(#layers-toggle){display:none!important}
#layers h3,#info h3{margin:0 0 6px;font-size:13px;color:var(--acc);letter-spacing:.04em}
#layers label{display:block;padding:1px 0;cursor:pointer}
#layers select{width:100%;margin:2px 0 6px;background:#0d1512;color:var(--txt);border:1px solid #ffffff33;border-radius:6px;padding:4px}
.tema{display:flex;gap:6px;margin-bottom:8px}
.tema button{flex:1;background:#0d1512;color:var(--txt);border:1px solid #ffffff33;border-radius:6px;padding:5px 0;cursor:pointer}
.tema button.on{border-color:var(--acc);color:var(--acc)}
#searchbox{left:50%;transform:translateX(-50%);top:10px;width:min(430px,52vw)}
#search{width:100%;background:#0d1512;color:var(--txt);border:1px solid #ffffff33;border-radius:8px;padding:8px 10px;font-size:14px}
#results{margin-top:6px;max-height:280px;overflow:auto}
#results div{padding:5px 8px;border-radius:6px;cursor:pointer}
#results div:hover,#results div.sel{background:#ffffff1c}
#results small{color:#b9bfae;display:block}
#info{right:calc(10px + env(safe-area-inset-right));top:calc(10px + env(safe-area-inset-top));width:280px;max-height:60%;overflow:auto;z-index:25}
#info-close{position:absolute;top:6px;right:8px;width:30px;height:30px;border-radius:8px;border:1px solid #ffffff33;background:#0d1512;color:var(--txt);font-size:16px;cursor:pointer}
#info .row{margin:3px 0}#info .k{color:#9fb3a4}
#zoomctl{right:calc(10px + env(safe-area-inset-right));bottom:64px;display:flex;flex-direction:column;gap:6px;padding:6px;z-index:20}
#zoomctl button{width:34px;height:34px;font-size:18px;background:#0d1512;color:var(--txt);border:1px solid #ffffff33;border-radius:8px;cursor:pointer}
#coords{left:calc(10px + env(safe-area-inset-left));bottom:calc(10px + env(safe-area-inset-bottom));font-variant-numeric:tabular-nums}
#scale{right:calc(10px + env(safe-area-inset-right));bottom:calc(10px + env(safe-area-inset-bottom));text-align:right}
#scalebar{height:5px;border:1px solid var(--txt);border-top:none;margin-left:auto}
#hint{left:50%;transform:translateX(-50%);bottom:10px;color:#cfe0cf;font-size:12px}
@media(max-width:1150px){#searchbox{top:auto;bottom:56px}}
@media(pointer:coarse){#zoomctl button{width:44px;height:44px;font-size:20px}#layers label{padding:6px 0}#search{padding:11px 12px;font-size:16px}#results div{padding:10px 8px}input[type=checkbox]{width:18px;height:18px;vertical-align:-3px}}
@media(max-width:760px){
 #layers-toggle{display:block}
 #layers{width:min(258px,76vw);max-height:54dvh}
 #searchbox{left:8px;right:8px;top:calc(54px + env(safe-area-inset-top));bottom:auto;width:auto;transform:none;z-index:20}
 #zoomctl{top:calc(118px + env(safe-area-inset-top));bottom:auto}
 #coords{font-size:12px}
 #hint{display:none}
 #info{left:8px;right:8px;top:auto;bottom:calc(8px + env(safe-area-inset-bottom));width:auto;max-height:38dvh;transform:translateY(135%);transition:transform .25s ease}
 #info.show{transform:none}
}
@media(max-height:500px){
 #layers{max-height:calc(100dvh - 70px)}
 #info{max-height:72dvh}
}
</style>
</head>
<body>
<div id="app">
<canvas id="map"></canvas>
<div class="panel" id="layers">
<button id="layers-toggle" type="button">Camadas &#9662;</button>
<h3>TEMA</h3>
<div class="tema"><button id="t-padrao" class="on">Padrao</button><button id="t-claro">Claro</button><button id="t-noir">Noir</button></div>
<h3>CAMADAS</h3>
<label><input type="checkbox" id="L-base" checked> Base (classes do artefato)</label>
<label><input type="checkbox" id="L-relevo"> Relevo sombreado</label>
<label><input type="checkbox" id="L-hidro" checked> Hidrografia</label>
<label><input type="checkbox" id="L-lotes" checked> Lotes</label>
<label><input type="checkbox" id="L-ruas" checked> Ruas e avenidas</label>
<label><input type="checkbox" id="L-bairros" checked> Bairros</label>
<label><input type="checkbox" id="L-pois" checked> POIs canonicos</label>
<label><input type="checkbox" id="L-ramal" checked> Ramal ferroviario</label>
<label><input type="checkbox" id="L-selvagem" checked> Areas selvagens (Usina/bunkers/trilhas)</label>
<h3>SUBSOLO</h3>
<label><input type="checkbox" id="L-sub"> Mostrar subsolo</label>
<select id="sub-nivel"></select>
<label><input type="checkbox" id="L-sub-cam" checked> Camaras</label>
<label><input type="checkbox" id="L-sub-ent" checked> Entradas</label>
<label><input type="checkbox" id="L-sub-con" checked> Conexoes verticais</label>
</div>
<div class="panel" id="searchbox">
<input id="search" placeholder="Buscar rua, bairro, POI ou endereco (sem acento)..." autocomplete="off">
<div id="results"></div>
</div>
<div class="panel" id="info"><h3>INSPECIONAR</h3><button id="info-close" type="button" aria-label="Fechar">&times;</button><div id="info-body">Clique num lote, rua, POI, estrutura do Ramal ou camara do subsolo.<br><br>Arraste para mover · roda = zoom · duplo clique = aproximar.</div></div>
<div class="panel" id="zoomctl"><button id="zin">+</button><button id="zout">−</button><button id="zreset" title="Enquadrar">&#8962;</button></div>
<div class="panel" id="coords">x — · y —</div>
<div class="panel" id="scale"><div id="scalebar"></div><span id="scalelab"></span></div>
<div class="panel" id="hint">Tapera interativa · arraste, role e clique para inspecionar</div>
</div>
<script>
const D=__DADOS__;
const cv=document.getElementById('map'),ctx=cv.getContext('2d');
let W=0,H=0,DPR=1;
const view={cx:2500,cy:2500,s:0.3};
const imgs={};
for(const k in D._bases){const im=new Image();im.decoding='async';im.src=D._bases[k];imgs[k]=im;}
const hill=new Image();hill.decoding='async';hill.src=D._relevo;
let tema='padrao';
const sofa=s=>(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toUpperCase();
function bbox(p){let a=1e18,b=-1e18,c=1e18,d=-1e18;for(const q of p){if(q[0]<a)a=q[0];if(q[0]>b)b=q[0];if(q[1]<c)c=q[1];if(q[1]>d)d=q[1];}return[a,c,b,d];}
function prep(arr,keyPts){for(const f of arr){f._b=bbox(keyPts(f));}return arr;}
prep(D.lotes,f=>f.p);prep(D.ruas,f=>f.p);prep(D.bairros,f=>[[f.r[0],f.r[1]],[f.r[2],f.r[3]]]);
prep(D.ramal.estruturas,f=>f.p); if(D.ramal.faixa.length)D.ramal._fb=bbox(D.ramal.faixa);
prep(D.selvagem.estruturas,f=>f.p);prep(D.selvagem.trilhas,f=>f.p);
const CORES_SELV={usina_barragem:'#3e6b8c',usina_casa_forca:'#3e6b8c',usina_patio:'#3e6b8c',usina_vila:'#3e6b8c',usina_acesso:'#3e6b8c',bunker:'#7a8450',cabana_caca:'#8a5a33',camping:'#7fd1ae'};
for(const nv of D.niveis){prep(nv.cam,f=>f.p);}
const CORES_RUA={avenida_comum:'#6e6e6e',avenida_especial:'#6e6e6e',rua_interna:'#6e6e6e',faixa_fileira:'#6e6e6e',perimetro:'#6e6e6e'}; // UPD-395: um elemento so — asfalto unico, sem cor por origem
const CORES_LOTE={residencial_denso:'#c3b2e0',residencial:'#f5cba7',comercial:'#d64533',publico_grandes:'#7fa3c8',unico:'#c48b3c',equipamento:'#7e4fa3',ferroviario:'#4a4a52'};
const PALETA_SUB=['#ff5a3c','#ff9628','#ffc83c','#78dc78','#00dcd2','#509cff','#a06eff','#dc5ac8','#ff5aa0','#c8c8c8','#ff7878','#ffb45a','#aaaaaa'];
const EL=id=>document.getElementById(id);const L=id=>EL(id).checked;
// lotes de Path2D por camada (UPD-388: desenho vetorial por ponto em JS a
// cada frame era o gargalo do filtro/pan; Path2D nativo + transformacao
// de mundo torna o redesenho instantaneo)
function mkPath(p,close){const pa=new Path2D();p.forEach((q,i)=>i?pa.lineTo(q[0],q[1]):pa.moveTo(q[0],q[1]));if(close)pa.closePath();return pa;}
function mkMulti(list,close){const pa=new Path2D();for(const p of list){p.forEach((q,i)=>i?pa.lineTo(q[0],q[1]):pa.moveTo(q[0],q[1]));if(close)pa.closePath();}return pa;}
const lotesBatch={};
for(const l of D.lotes){const k=l.disp==='abandonado'?'aband':l.s;if(!lotesBatch[k])lotesBatch[k]={path:new Path2D(),fill:k==='aband'?'#5f4b3c':(CORES_LOTE[l.s]||'#00b9af')};const pa=lotesBatch[k].path;const p=l.p;pa.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)pa.lineTo(p[i][0],p[i][1]);pa.closePath();}
// UPD-394: ruas desenhadas pelos poligonos-fonte (recortados aos lotes no
// gerador), nao por tracos centrados no eixo — traco de 11/16 m vazava sobre
// os lotes nas curvas/pontas e parecia rua cortando lote
const ruasPolyBatch={};
for(const c in D.ruas_poly){const pa=new Path2D();for(const aneis of D.ruas_poly[c])for(const ring of aneis){if(ring.length<3)continue;pa.moveTo(ring[0][0],ring[0][1]);for(let i=1;i<ring.length;i++)pa.lineTo(ring[i][0],ring[i][1]);pa.closePath();}ruasPolyBatch[c]=pa;}
const pontesPath=new Path2D();for(const aneis of (D.pontes_poly||[]))for(const ring of aneis){if(ring.length<3)continue;pontesPath.moveTo(ring[0][0],ring[0][1]);for(let i=1;i<ring.length;i++)pontesPath.lineTo(ring[i][0],ring[i][1]);pontesPath.closePath();}
const hidroPath=mkMulti(D.hidro,true);
const ramalFaixaPath=D.ramal.faixa.length?mkPath(D.ramal.faixa,true):null;
const ramalEixoPath=D.ramal.eixo.length?mkPath(D.ramal.eixo.map(e=>[e[0],e[1]]),false):null;
const ramalEstrPath=mkMulti(D.ramal.estruturas.map(e=>e.p),true);
const selvTrilhaPath=mkMulti(D.selvagem.trilhas.map(t=>t.p),false);
const selvEstrBatch={};
for(const e of D.selvagem.estruturas){const k=e.t.startsWith('usina')?'usina':e.t;if(!selvEstrBatch[k])selvEstrBatch[k]={path:new Path2D(),fill:CORES_SELV[e.t]||CORES_SELV[k]||'#888'};const pa=selvEstrBatch[k].path;const p=e.p;pa.moveTo(p[0][0],p[0][1]);for(let i=1;i<p.length;i++)pa.lineTo(p[i][0],p[i][1]);pa.closePath();}
for(const nv of D.niveis){nv._tun=mkMulti(nv.tun,false);nv._cam=mkMulti(nv.cam.map(c=>c.p),true);}
function X(x){return (x-view.cx)*view.s+W/2;}
function Y(y){return (view.cy-y)*view.s+H/2;}
function inv(px,py){return [view.cx+(px-W/2)/view.s, view.cy-(py-H/2)/view.s];}
function vis(b){return b && b[2]>view.cx-(W/2)/view.s-60 && b[0]<view.cx+(W/2)/view.s+60 && b[3]>view.cy-(H/2)/view.s-60 && b[1]<view.cy+(H/2)/view.s+60;}
function pathOf(p){ctx.beginPath();p.forEach((q,i)=>{const a=X(q[0]),b=Y(q[1]);i?ctx.lineTo(a,b):ctx.moveTo(a,b);});}
function resize(){const r=cv.getBoundingClientRect();DPR=Math.min(2,window.devicePixelRatio||1);W=r.width;H=r.height;cv.width=W*DPR;cv.height=H*DPR;ctx.setTransform(DPR,0,0,DPR,0,0);document.documentElement.classList.toggle('mobile',W<=760);draw();}
window.addEventListener('resize',resize);
if(window.visualViewport)window.visualViewport.addEventListener('resize',resize);
let _sched=false;
function draw(){if(_sched)return;_sched=true;requestAnimationFrame(()=>{_sched=false;drawNow();});}
function drawNow(){
 ctx.setTransform(DPR,0,0,DPR,0,0);
 ctx.clearRect(0,0,W,H);
 ctx.fillStyle=tema==='claro'?'#e9e5d3':(tema==='noir'?'#0b0f0d':'#1e2d24');ctx.fillRect(0,0,W,H);
 const bx=X(0),by=Y(5000),bw=5000*view.s;
 if(L('L-base')&&imgs[tema].complete)ctx.drawImage(imgs[tema],bx,by,bw,bw);
 if(L('L-relevo')&&hill.complete){ctx.globalAlpha=.55;ctx.drawImage(hill,bx,by,bw,bw);ctx.globalAlpha=1;}
 ctx.lineJoin='round';
 // mundo (metros, y para cima via escala negativa)
 ctx.save();
 ctx.translate(W/2,H/2);ctx.scale(view.s,-view.s);ctx.translate(-view.cx,-view.cy);
 if(L('L-hidro')){ctx.fillStyle='#3f8fe0';ctx.fill(hidroPath);}
 // abaixo de 0,35 px/m a base de classes ja mostra os lotes: pular o
 // vetor de 4.331 poligonos e a maior economia de frame no celular
 if(L('L-lotes')&&view.s>=0.35){ctx.globalAlpha=.55;for(const k in lotesBatch){ctx.fillStyle=lotesBatch[k].fill;ctx.fill(lotesBatch[k].path);}ctx.globalAlpha=1;}
 if(L('L-lotes')&&view.s>=0.35){ctx.strokeStyle='rgba(15,15,15,.28)';ctx.lineWidth=Math.max(0.7/view.s,1.2);for(const k in lotesBatch)ctx.stroke(lotesBatch[k].path);}
 if(L('L-ruas')){for(const c in ruasPolyBatch){ctx.fillStyle=CORES_RUA[c]||'#888';ctx.fill(ruasPolyBatch[c],'evenodd');}ctx.fillStyle='#96693c';ctx.fill(pontesPath,'evenodd');}
 if(L('L-bairros')){ctx.strokeStyle='#ffe600aa';ctx.lineWidth=Math.max(1.5/view.s,3);for(const b of D.bairros){if(!vis(b._b))continue;ctx.beginPath();ctx.rect(b.r[0],b.r[3],b.r[2]-b.r[0],-(b.r[3]-b.r[1]));ctx.stroke();}}
 if(L('L-ramal')){
   if(ramalFaixaPath){ctx.fillStyle='#d7a03c99';ctx.fill(ramalFaixaPath);ctx.strokeStyle='#d7a03c';ctx.lineWidth=Math.max(2/view.s,2);ctx.stroke(ramalFaixaPath);}
   if(ramalEixoPath){ctx.strokeStyle='#fff';ctx.lineWidth=Math.max(2/view.s,2);ctx.stroke(ramalEixoPath);}
   ctx.fillStyle='#5a5a66';ctx.fill(ramalEstrPath);ctx.strokeStyle='#e032aa';ctx.lineWidth=Math.max(2/view.s,2);ctx.stroke(ramalEstrPath);
 }
 if(L('L-selvagem')){
   ctx.strokeStyle='#f5d76e';ctx.lineWidth=Math.max(3.6/view.s,1.6);ctx.stroke(selvTrilhaPath);
   ctx.strokeStyle='rgba(0,0,0,.7)';ctx.lineWidth=Math.max(1.4/view.s,1.2);
   for(const k in selvEstrBatch){ctx.fillStyle=selvEstrBatch[k].fill;ctx.fill(selvEstrBatch[k].path);ctx.stroke(selvEstrBatch[k].path);}
 }
 if(L('L-sub'))drawSubsolo();
 ctx.restore();
 // ROTULOS com declutter (UPD-391): prioridade bairro > estruturas >
 // POI > rua > numero; cada rotulo so entra se o retangulo de tela nao
 // colide com os ja postos (nomes nao competem mais com os pontos)
 const labelRects=[];
 function tryLabel(txt,x,y,cor,fonte,halo){
   ctx.font=fonte;
   const w=ctx.measureText(txt).width,h=13;
   const r={x1:x-2,y1:y-h-2,x2:x+w+2,y2:y+3};
   for(const o of labelRects){if(!(r.x2<o.x1||r.x1>o.x2||r.y2<o.y1||r.y1>o.y2))return false;}
   labelRects.push(r);
   ctx.strokeStyle=halo||'rgba(0,0,0,.65)';ctx.lineWidth=3;ctx.strokeText(txt,x,y);
   ctx.fillStyle=cor;ctx.fillText(txt,x,y);
   return true;
 }
 // pontos de POI ocupam territorio ANTES de qualquer rotulo (incl. o
  // numero do lote, desenhado no mesmo ponto ct): nenhum elemento
  // informativo pode ser pintado sobre um ponto (UPD-396)
  if(L('L-pois')&&view.s>0.22){for(const p of D.pois){const a=X(p.x),b=Y(p.y);if(a<-10||a>W+10||b<-10||b>H+10)continue;labelRects.push({x1:a-5,y1:b-5,x2:a+5,y2:b+5});}}
  if(L('L-bairros')&&view.s>0.16){ctx.font='600 13px system-ui';for(const b of D.bairros){if(!vis(b._b))continue;const w=ctx.measureText(b.n).width;tryLabel(b.n,X(b.ct[0])-w/2,Y(b.ct[1]),'#fff','600 13px system-ui');}}
 let nEstr=0;
 if(L('L-ramal')&&view.s>0.5){for(const e of D.ramal.estruturas){if(nEstr>=18)break;if(!vis(e._b))continue;if(tryLabel(e.n,X(e.ct[0])+4,Y(e.ct[1]),'#ffd7f2','11px system-ui'))nEstr++;}}
 if(L('L-selvagem')&&view.s>0.5){for(const e of D.selvagem.estruturas){if(nEstr>=18)break;if(!vis(e._b))continue;const a=X(e.ct[0]),b=Y(e.ct[1]);if(a<-20||a>W||b<0||b>H)continue;if(tryLabel(e.n,a+4,b-3,'#ffe9a8','11px system-ui'))nEstr++;}for(const t of D.selvagem.trilhas){if(!vis(t._b))continue;const m=t.p[t.p.length>>1];tryLabel(t.n,X(m[0])+4,Y(m[1])-4,'#f5d76e','11px system-ui');}}
 if(L('L-sub')&&view.s>0.3){for(const i of niveisVisiveis()){const nv=D.niveis[i];tryLabel(nv.nome+' (z='+nv.z+')',X(nv.area[0])+6,Y(nv.area[3])-8,PALETA_SUB[i%PALETA_SUB.length],'600 12px system-ui');}}
 if(L('L-pois')&&view.s>0.22){for(const p of D.pois){const a=X(p.x),b=Y(p.y);if(a<-10||a>W+10||b<-10||b>H+10)continue;ctx.fillStyle='#ff2e88';ctx.strokeStyle='#fff';ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(a,b,3.5,0,7);ctx.fill();ctx.stroke();}
   if(view.s>1.15){const cand=D.pois.filter(p=>{const a=X(p.x),b=Y(p.y);return a>=-10&&a<=W+10&&b>=-10&&b<=H+10;}).sort((a2,b2)=>Math.hypot(a2.x-view.cx,a2.y-view.cy)-Math.hypot(b2.x-view.cx,b2.y-view.cy));let np2=0;for(const p of cand){if(np2>=12)break;if(tryLabel(p.n.slice(0,34),X(p.x)+9,Y(p.y)-4,'#ff9ae6','11px system-ui'))np2++;}}}
 if(L('L-ruas')&&view.s>0.55){const prio={avenida_especial:0,avenida_comum:1,rua_interna:2,faixa_fileira:3,perimetro:4};const cand=D.ruas.filter(r=>vis(r._b)).sort((a2,b2)=>(prio[a2.c]??9)-(prio[b2.c]??9));let nrot=0;for(const r of cand){if(nrot>=28)break;const a=X(r.pm[0]),b=Y(r.pm[1]);if(a<-20||a>W||b<0||b>H)continue;if(tryLabel(r.n,a+3,b-3,'#fff','11px system-ui'))nrot++;}}
 if(L('L-lotes')&&view.s>2.2){let nnum=0;for(const l of D.lotes){if(nnum>=220)break;if(!vis(l._b)||l.num==null)continue;if(tryLabel(String(l.num),X(l.ct[0])-5,Y(l.ct[1])+3,'#111','10px system-ui','rgba(255,255,255,.75)'))nnum++;}}
 const alvo=140/view.s;const cand=[5000,2000,1000,500,200,100,50,20,10,5,2,1];let m=cand.find(c=>c<=alvo)||1;
 EL('scalebar').style.width=(m*view.s)+'px';EL('scalelab').textContent=m>=1000?(m/1000)+' km':m+' m';
}
function niveisVisiveis(){const v=EL('sub-nivel').value;return v==='all'?D.niveis.map((_,i)=>i):[parseInt(v)];}
function drawSubsolo(){
 // chamado dentro da transformacao de mundo (metros, y para cima)
 const sel=niveisVisiveis();
 for(const i of sel){const nv=D.niveis[i];const cor=PALETA_SUB[i%PALETA_SUB.length];
  ctx.strokeStyle=cor;ctx.lineWidth=Math.max(1.4/view.s,2);
  ctx.beginPath();ctx.rect(nv.area[0],nv.area[3],nv.area[2]-nv.area[0],-(nv.area[3]-nv.area[1]));ctx.stroke();
  if(L('L-sub-cam')){ctx.fillStyle=cor;ctx.globalAlpha=.85;ctx.fill(nv._cam);ctx.globalAlpha=1;}
  ctx.strokeStyle=cor;ctx.lineWidth=Math.max(2.2/view.s,1.8);ctx.stroke(nv._tun);
  if(L('L-sub-ent')){ctx.fillStyle='#ffff00';ctx.strokeStyle='#000';ctx.lineWidth=Math.max(1/view.s,1.5);
   for(const e of nv.ent){ctx.beginPath();ctx.arc(e.x,e.y,Math.max(4.5/view.s,7),0,7);ctx.fill();ctx.stroke();}}
 }
 if(L('L-sub-con')){const conj=new Set(sel);ctx.strokeStyle='#fff';ctx.lineWidth=Math.max(1.6/view.s,2);
  for(const c of D.conexoes){const ia=D.niveis.findIndex(n=>n.sis===c.sa&&n.z===c.a),ib=D.niveis.findIndex(n=>n.sis===c.sb&&n.z===c.b);if(!conj.has(ia)&&!conj.has(ib))continue;ctx.beginPath();ctx.arc(c.x,c.y,Math.max(6/view.s,9),0,7);ctx.stroke();}
 }
}
// pan/zoom (mouse + toque; pinch com 2 dedos no smartphone)
let drag=null,moved=false,pinch=null;
const pointers=new Map();
cv.addEventListener('pointerdown',e=>{
 pointers.set(e.pointerId,{x:e.offsetX,y:e.offsetY});
 try{cv.setPointerCapture(e.pointerId);}catch(_e){}
 if(pointers.size===2){
   const pts=[...pointers.values()];
   pinch={d:Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y),
          mx:(pts[0].x+pts[1].x)/2,my:(pts[0].y+pts[1].y)/2};
   drag=null;moved=true;
 }else if(pointers.size===1){drag={x:e.offsetX,y:e.offsetY};moved=false;}
});
cv.addEventListener('pointermove',e=>{
 const [wx,wy]=inv(e.offsetX,e.offsetY);
 EL('coords').textContent='x '+Math.round(wx)+' m · y '+Math.round(wy)+' m';
 if(pointers.has(e.pointerId))pointers.set(e.pointerId,{x:e.offsetX,y:e.offsetY});
 if(pinch&&pointers.size===2){
   const pts=[...pointers.values()];
   const nd=Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y);
   const mx=(pts[0].x+pts[1].x)/2,my=(pts[0].y+pts[1].y)/2;
   if(nd>10&&pinch.d>10)zoomEm(mx,my,nd/pinch.d);
   pinch={d:nd,mx,my};moved=true;return;
 }
 if(!drag)return;const dx=e.offsetX-drag.x,dy=e.offsetY-drag.y;
 if(Math.abs(dx)+Math.abs(dy)>3)moved=true;
 view.cx-=dx/view.s;view.cy+=dy/view.s;drag={x:e.offsetX,y:e.offsetY};draw();
});
function soltaPonteiro(e){
 const eraUm=pointers.size===1;
 pointers.delete(e.pointerId);
 if(pointers.size<2)pinch=null;
 if(eraUm){const wasMoved=moved;drag=null;if(!wasMoved)inspecionar(e.offsetX,e.offsetY);}
 else if(pointers.size===1){const p=[...pointers.values()][0];drag={x:p.x,y:p.y};}
}
cv.addEventListener('pointerup',soltaPonteiro);
cv.addEventListener('pointercancel',soltaPonteiro);
cv.addEventListener('wheel',e=>{e.preventDefault();const f=e.deltaY<0?1.13:1/1.13;zoomEm(e.offsetX,e.offsetY,f);},{passive:false});
cv.addEventListener('dblclick',e=>zoomEm(e.offsetX,e.offsetY,1.6));
function zoomEm(px,py,f){const [wx,wy]=inv(px,py);view.s=Math.min(8,Math.max(0.08,view.s*f));const [nx,ny]=inv(px,py);view.cx+=wx-nx;view.cy+=wy-ny;draw();}
function enquadrar(){view.cx=2500;view.cy=2500;view.s=Math.min(W,H)/5050;draw();}
EL('zin').onclick=()=>zoomEm(W/2,H/2,1.35);EL('zout').onclick=()=>zoomEm(W/2,H/2,1/1.35);EL('zreset').onclick=enquadrar;
EL('layers-toggle').onclick=()=>EL('layers').classList.toggle('collapsed');
EL('info-close').onclick=()=>{EL('info').classList.remove('show');EL('info-body').innerHTML='Clique num lote, rua, POI, estrutura do Ramal ou camara do subsolo.';};
// UPD-393: era L(id).onchange — L() devolve o booleano .checked, entao o
// handler caia num primitivo e os filtros nunca redesenhavam (so o tema,
// que usa EL(), atualizava o mapa)
for(const id of ['L-base','L-relevo','L-hidro','L-lotes','L-ruas','L-bairros','L-pois','L-ramal','L-selvagem','L-sub','L-sub-cam','L-sub-ent','L-sub-con'])EL(id).addEventListener('change',draw);
for(const t of ['padrao','claro','noir']){EL('t-'+t).onclick=()=>{tema=t;for(const k of ['padrao','claro','noir'])EL('t-'+k).classList.toggle('on',k===t);draw();};}
const sel=EL('sub-nivel');sel.innerHTML='<option value="all">Todos os niveis</option>'+D.niveis.map((n,i)=>'<option value="'+i+'">'+n.nome+' · z='+n.z+' ('+n.tipo+')</option>').join('');
sel.value='1';sel.onchange=draw;
// busca
const indice=[];
for(const r of D.ruas)indice.push({t:'Rua',n:r.n,s:sofa(r.n),x:r.pm[0],y:r.pm[1],z:1.2});
for(const b of D.bairros)indice.push({t:'Bairro',n:b.n,s:sofa(b.n),x:b.ct[0],y:b.ct[1],z:0.45});
for(const p of D.pois)indice.push({t:'POI',n:p.n,s:sofa(p.n)+' '+sofa(p.endc||p.end),x:p.x,y:p.y,z:2.2,extra:p.endc||p.end});
for(const l of D.lotes){if(l.end)indice.push({t:'Endereco',n:l.end,s:sofa(l.end),x:l.ct[0],y:l.ct[1],z:2.2});}
for(const e of D.selvagem.estruturas)indice.push({t:'Area selvagem',n:e.n,s:sofa(e.n+' '+e.t+' '+e.q+' usina bunker cabana camping'),x:e.ct[0],y:e.ct[1],z:1.4});
for(const t of D.selvagem.trilhas){const m=t.p[t.p.length>>1];indice.push({t:'Trilha',n:t.n,s:sofa(t.n+' trilha'),x:m[0],y:m[1],z:0.5});}
for(const nv of D.niveis){indice.push({t:'Subsolo',n:nv.nome+' (z='+nv.z+')',s:sofa(nv.nome+' '+nv.tipo+' subsolo'),x:(nv.area[0]+nv.area[2])/2|0,y:(nv.area[1]+nv.area[3])/2|0,z:0.6});
 for(const e of nv.ent)indice.push({t:'Entrada subsolo',n:e.n+' — '+nv.nome,s:sofa(e.n+' '+nv.nome),x:e.x,y:e.y,z:1.6});}
const busca=EL('search'),res=EL('results');
busca.addEventListener('input',()=>{
 const q=sofa(busca.value.trim());res.innerHTML='';if(q.length<2)return;
 const hits=indice.filter(h=>h.s.includes(q)).slice(0,30);
 for(const h of hits){const d=document.createElement('div');d.innerHTML='<b></b><small></small>';d.querySelector('b').textContent=h.t+': '+h.n;d.querySelector('small').textContent=h.extra||'';d.onclick=()=>{view.cx=h.x;view.cy=h.y;view.s=Math.max(view.s,h.z);res.innerHTML='';drawNow();inspecionar(W/2,H/2);};res.appendChild(d);}
 if(!hits.length)res.innerHTML='<div>Nada encontrado.</div>';
});
// inspecao por clique
function pip(poly,x,y){let inside=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const xi=poly[i][0],yi=poly[i][1],xj=poly[j][0],yj=poly[j][1];if(((yi>y)!==(yj>y))&&(x<(xj-xi)*(y-yi)/(yj-yi)+xi))inside=!inside;}return inside;}
function distSeg(px,py,a,b){const dx=b[0]-a[0],dy=b[1]-a[1];const L2=dx*dx+dy*dy||1;let t=((px-a[0])*dx+(py-a[1])*dy)/L2;t=Math.max(0,Math.min(1,t));return Math.hypot(px-(a[0]+t*dx),py-(a[1]+t*dy));}
function mostrar(h){EL('info-body').innerHTML=h;EL('info').classList.add('show');}
function endCompleto(rua,num,bairro,nome){
 let s=rua?(num!=null?rua+', '+num:rua+' (sem numero)'):'(sem rua)';
 if(bairro)s+=' — '+bairro;
 if(nome)s+=' ('+nome+')';
 return s;
}
function inspecionar(px,py){
 const [x,y]=inv(px,py);
 const pxM=10/view.s; // limiar de clique em pixels de tela, nao metros fixos
 if(L('L-sub')){for(const i of niveisVisiveis()){const nv=D.niveis[i];
  for(const e of nv.ent){if(Math.hypot(e.x-x,e.y-y)<=pxM){mostrar('<h3>Entrada de superficie</h3><div class="row"><span class="k">Nivel:</span> '+nv.nome+' (z='+nv.z+', faixa '+nv.zf.join(' a ')+')</div><div class="row"><span class="k">Tipo:</span> '+nv.tipo+'</div><div class="row"><span class="k">Origem:</span> '+e.t+' — '+e.n+'</div>');return;}}
  if(L('L-sub-cam'))for(const c of nv.cam){if(pip(c.p,x,y)){mostrar('<h3>Camara subterranea</h3><div class="row"><span class="k">Nivel:</span> '+nv.nome+' (z='+nv.z+')</div><div class="row"><span class="k">Sistema/tipo:</span> '+nv.sis+' / '+nv.tipo+'</div><div class="row"><span class="k">Forma:</span> '+c.f+'</div>');return;}}
 }}
 if(L('L-ramal'))for(const e of D.ramal.estruturas){if(pip(e.p,x,y)){mostrar('<h3>'+e.n+'</h3><div class="row"><span class="k">Tipo:</span> estrutura ferroviaria ('+e.t+')</div><div class="row"><span class="k">Centro:</span> x='+e.ct[0]+' m · y='+e.ct[1]+' m</div>');return;}}
 if(L('L-selvagem')){
   for(const e of D.selvagem.estruturas){if(pip(e.p,x,y)){mostrar('<h3>'+e.n+'</h3><div class="row"><span class="k">Tipo:</span> '+e.t+' · quadrante '+e.q+'</div><div class="row"><span class="k">Area:</span> '+e.a+' m²</div><div class="row"><span class="k">Centro:</span> x='+e.ct[0]+' m · y='+e.ct[1]+' m</div>');return;}}
   let bt=null,bdt=1e18;for(const t of D.selvagem.trilhas){if(!vis(t._b))continue;for(let i=0;i<t.p.length-1;i++){const dd=distSeg(x,y,t.p[i],t.p[i+1]);if(dd<bdt){bdt=dd;bt=t;}}}
   if(bt&&bdt<=Math.max(8/view.s,3)){mostrar('<h3>'+bt.n+'</h3><div class="row"><span class="k">Trilha de caminhada</span></div><div class="row"><span class="k">Comprimento:</span> '+Math.round(bt.c)+' m</div><div class="row"><span class="k">Desnivel positivo:</span> '+Math.round(bt.g)+' m</div>');return;}
 }
 // lote primeiro (ponto dentro do poligono = resposta exata); o POI
 // por proximidade so vale fora de lote ou a <=10px do seu ponto
 if(L('L-lotes'))for(const l of D.lotes){if(vis(l._b)&&pip(l.p,x,y)){
   mostrar('<h3>Lote '+(l.num??'')+(l.poi?' — '+l.poi:'')+'</h3><div class="row"><span class="k">Endereco completo:</span> '+endCompleto(l.rua,l.num,l.bairro,l.poi)+'</div><div class="row"><span class="k">Bairro:</span> '+(l.bairro||'—')+'</div><div class="row"><span class="k">Schema:</span> '+l.s+'</div><div class="row"><span class="k">Area:</span> '+l.a+' m²</div><div class="row"><span class="k">Disposicao:</span> '+l.disp+'</div>'+(l.poi?'<div class="row"><span class="k">Lugar canonico:</span> '+l.poi+'</div>':'')+'<div class="row"><span class="k">ID:</span> '+l.id+'</div>');return;}}
 if(L('L-pois')){let bp=null,bd=1e18;for(const p of D.pois){const d=Math.hypot(p.x-x,p.y-y);if(d<bd){bd=d;bp=p;}}if(bp&&bd<=pxM){mostrar('<h3>'+bp.n+'</h3><div class="row"><span class="k">Endereco completo:</span> '+endCompleto(bp.rua,bp.num,bp.bairro,bp.n)+'</div><div class="row"><span class="k">POI canonico:</span> '+bp.id+'</div><div class="row"><span class="k">Lote:</span> '+bp.lote+'</div>');return;}}
 if(L('L-ruas')){let br=null,bd=1e18;for(const r of D.ruas){if(!vis(r._b))continue;for(let i=0;i<r.p.length-1;i++){const d=distSeg(x,y,r.p[i],r.p[i+1]);if(d<bd){bd=d;br=r;}}}if(br&&bd<=Math.max(8/view.s,3)){mostrar('<h3>'+br.n+'</h3><div class="row"><span class="k">Classe:</span> '+br.c+'</div><div class="row"><span class="k">Ponto medio:</span> x='+br.pm[0]+' m · y='+br.pm[1]+' m</div>');return;}}
 mostrar('<div class="row"><span class="k">Ponto:</span> x='+Math.round(x)+' m · y='+Math.round(y)+' m</div><div class="row">Sem feicao clicavel aqui nesta escala/camada.</div>');
}
resize();enquadrar();
if(window.matchMedia('(max-width:760px)').matches)EL('layers').classList.add('collapsed');
imgs.padrao.onload=draw;hill.onload=draw;
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
