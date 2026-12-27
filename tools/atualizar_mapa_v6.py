#!/usr/bin/env python3
"""
tools/atualizar_mapa_v6.py — nomeacao + JSON de referencia + HTML v2 (UPD-119).

Le data/roadmesh_v6/cells (malha hibrida v6.3), numera cada lote, constroi
vias nomeadas encadeando fragmentos por continuacao mais reta no grafo, gera
nomes de ruas/avenidas/travessas/pracas/parques com o Ollama LOCAL (prompt com
resumo de Tapera salvo em disco; fallback tematico se o Ollama nao responder),
atualiza o dicionario canonico GDD-UUH-TAPERA/mapa-level-design-tapera.json
com a chave malha_urbana_v6 (lotes numerados, vias nomeadas, POIs marcados
definidos) e gera mapa-interativo-tapera-v2.html na raiz (o atual e mantido).

Uso: python tools/atualizar_mapa_v6.py [--no-ollama]
"""
import argparse
import glob
import json
import math
import os
import random
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V6_DIR = os.path.join(ROOT, "data", "roadmesh_v6")
MAP_JSON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
HTML_OUT = os.path.join(ROOT, "mapa-interativo-tapera-v2.html")

CITY_SUMMARY = (
    "Tapera e uma cidade ficticia brasileira na encosta da Serra do Mar/Serra Atlantica, "
    "tema noir/urbex: hub comercial no sudoeste com a Rodoviaria e a Lan House CyberTapera, "
    "centro historico no noroeste com prefeitura, biblioteca, escola municipal e o Cemiterio "
    "com Igreja Gotica, o Casarao abandonado do Morro Velho no topo de um morro, o Rio Tapera "
    "cortando a cidade de norte a sul e virando para oeste no sul, corrego e lagos nos Parques "
    "Norte e Sul (Praca da Matriz), o Ramal Ferroviario subindo a serra, comercio de beco e "
    "fliperama retro, hospedagens de beira de estrada, periferias ao sul e a leste, clima "
    "umido de mata atlantica, neblina no vale e casaroes antigos convivendo com predios novos."
)

PROMPT_BODY = """Voce ajuda a dar nomes de vias para o mapa de um jogo. A cidade e Tapera: {summary}

Gere listas de NOMES (sem repetir, em portugues, estilo de cidade brasileira do interior paulista/mata atlantica, misturando referencias de serra, rio, mata, arvores, historia local, comercio, fe, cores e elementos noir/urbex sutis):
- "avenidas": 25 nomes completos (ex.: "Avenida Central")
- "ruas": 60 nomes completos (ex.: "Rua das Araucarias")
- "travessas": 40 nomes completos de travessas/ruelas/becos curtos (ex.: "Travessa do Beija-Flor")
- "pracas": 20 nomes de pracas e parques (ex.: "Praca da Matriz", "Parque do Lago Norte")
Responda SOMENTE com JSON valido: {{"avenidas": [...], "ruas": [...], "travessas": [...], "pracas": [...]}}
"""

FALLBACK_ROOTS = [
    "Central", "do Rio Tapera", "da Serra Azul", "do Morro Velho", "das Araucarias", "do Parque Norte",
    "do Cemiterio", "da Estacao Velha", "do Ramal", "do Lago", "da Matriz", "das Palmeiras",
    "do Comercio", "dos Botecos", "das Quitandas", "do Mercado", "da Rodoviaria", "do Shopping",
    "das Figueiras", "do Corrego", "da Ponte Nova", "do Vale", "das Hortensias", "do Beija-Flor",
    "das Samambaias", "do Cruzeiro", "da Lapa", "dos Pinheiros", "das Margaridas", "do Largo",
    "da Feira", "dos Operarios", "da Colonia", "das Acacias", "do Mirante", "da Cachoeira",
    "das Orquideas", "do Banhado", "das Pitangueiras", "do Portal", "da Vila Nova", "das Lavandas",
    "do Beco do Fliperama", "das Jabuticabeiras", "do Espigao", "das Capoeiras", "do Terreiro", "da Vista Alegre",
]
FALLBACK_PARCOS = [
    "do Lago Norte", "do Lago Sul", "da Matriz", "do Parque Norte", "do Parque Sul", "do Cemiterio",
    "da Serra", "do Morro Velho", "das Araucarias", "do Corrego", "da Feira", "do Cruzeiro",
    "do Mirante", "das Palmeiras", "do Largo Central", "da Ponte", "do Bosque", "das Pitangueiras",
    "do Portal", "da Vista Alegre", "do Vale", "das Hortensias", "do Espigao", "da Cachoeira",
]


def ollama_models():
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=6) as r:
            data = json.loads(r.read().decode("utf-8"))
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def ollama_generate(prompt_text):
    models = ollama_models()
    if not models:
        return None, None, "ollama nao respondeu em 127.0.0.1:11434"
    model = next((m for m in models if m.startswith("qwen2.5-coder:7b")), None) \
        or next((m for m in models if "qwen" in m.lower()), None) or models[0]
    payload = {"model": model, "stream": False, "options": {"temperature": 0.75, "num_predict": 1300},
               "messages": [{"role": "system", "content": "Voce responde apenas com JSON valido, sem texto extra."},
                            {"role": "user", "content": prompt_text}]}
    try:
        req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=240) as r:
            resp = json.loads(r.read().decode("utf-8"))
        return resp["message"]["content"], model, ""
    except Exception as e:
        return None, model, f"falha na chamada: {e}"


def parse_pools(text):
    if not text:
        return {}
    i, j = text.find("{"), text.rfind("}")
    if i < 0 or j <= i:
        return {}
    try:
        d = json.loads(text[i:j + 1])
    except Exception:
        return {}
    out = {}
    for k in ("avenidas", "ruas", "travessas", "pracas"):
        vals = [str(x).strip() for x in d.get(k, []) if str(x).strip()]
        seen = set(); uniq = []
        for v in vals:
            if v.lower() not in seen:
                seen.add(v.lower()); uniq.append(v)
        out[k] = uniq
    return out


def core_of(name):
    n = re.sub(r"^(avenida|av\.?|rua|travessa|ruela|beco|praca|par[cç]a|parque|alameda)\s+", "", name.strip(), flags=re.I)
    return n.strip() or name.strip()


def dp_simplify(pts, tol):
    if len(pts) <= 2:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        ax, az = pts[a]; bx, bz = pts[b]
        L = math.hypot(bx - ax, bz - az) or 1e-9
        worst, wi = tol, -1
        for i in range(a + 1, b):
            d = abs((pts[i][0] - ax) * (bz - az) - (pts[i][1] - az) * (bx - ax)) / L
            if d > worst:
                worst, wi = d, i
        if wi >= 0:
            keep[wi] = True
            stack.append((a, wi)); stack.append((wi, b))
    return [p for p, k in zip(pts, keep) if k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-ollama", action="store_true")
    ap.add_argument("--dir", default=V6_DIR, help="pasta do artefato (cells/index) a nomear")
    ap.add_argument("--json-key", default="malha_urbana_v6", help="chave no JSON canonico do jogo")
    ap.add_argument("--html-out", default=HTML_OUT, help="arquivo HTML a gerar")
    args = ap.parse_args()
    globals()["V6_DIR"] = args.dir
    globals()["HTML_OUT"] = args.html_out
    rng = random.Random(20261223)
    lots_raw, pois, seg_dict = [], {}, {}
    for f in sorted(glob.glob(os.path.join(V6_DIR, "cells", "*.json"))):
        c = json.load(open(f, encoding="utf-8"))
        lots_raw.extend(c["lotes"])
        for p in c["pois"]:
            pois[p["id"]] = p
        for r in c["ruas"]:
            pts = r["pts"]
            for i in range(len(pts) - 1):
                a = (round(float(pts[i][0]), 1), round(float(pts[i][1]), 1))
                b = (round(float(pts[i + 1][0]), 1), round(float(pts[i + 1][1]), 1))
                if a == b:
                    continue
                key = (a, b) if a < b else (b, a)
                seg_dict[key] = float(r["largura"])
    lots_raw.sort(key=lambda l: l.get("id", 0))
    print(f"lotes={len(lots_raw)} fragmentos_via={len(seg_dict)} pois={len(pois)}")

    # ---- vias: cadeias por continuacao mais reta no grafo de fragmentos
    segs = [(a, b, w) for (a, b), w in sorted(seg_dict.items())]
    adj = {}
    for i, (a, b, _w) in enumerate(segs):
        adj.setdefault(a, []).append(i); adj.setdefault(b, []).append(i)
    def dir_from(i, frm):
        a, b, _w = segs[i]
        o = b if frm == a else a
        vx, vz = o[0] - frm[0], o[1] - frm[1]
        L = math.hypot(vx, vz) or 1.0
        return (vx / L, vz / L), o
    used = [False] * len(segs)
    order = sorted(range(len(segs)), key=lambda i: -segs[i][2])
    chains = []
    for s0 in order:
        if used[s0]:
            continue
        used[s0] = True
        a, b, w0 = segs[s0]
        pts = [a, b]
        widths = [w0]
        cur, prev_dir = b, dir_from(s0, a)[0]
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        while length < 1500:
            best = None
            for j in adj.get(cur, []):
                if used[j]:
                    continue
                d, nxt = dir_from(j, cur)
                dot = max(-1.0, min(1.0, prev_dir[0] * d[0] + prev_dir[1] * d[1]))
                ang = math.degrees(math.acos(dot))
                if best is None or ang < best[0]:
                    best = (ang, j, d, nxt)
            if best is None or best[0] > 55:
                break
            _ang, j, d, nxt = best
            used[j] = True
            pts.append(nxt)
            widths.append(segs[j][2])
            length += math.hypot(nxt[0] - cur[0], nxt[1] - cur[1])
            prev_dir, cur = d, nxt
        chains.append({"pts": pts, "largura": round(sorted(widths)[len(widths) // 2], 1), "comprimento_m": round(length, 1)})
    print(f"cadeias de via: {len(chains)}")

    # ---- nomes via Ollama (com fallback tematico)
    prompt_text = PROMPT_BODY.format(summary=CITY_SUMMARY)
    with open(os.path.join(V6_DIR, "nomes_prompt.txt"), "w", encoding="utf-8") as fp:
        fp.write(prompt_text)
    pools = {}
    model_used = None
    if not args.no_ollama:
        raw, model_used, err = ollama_generate(prompt_text)
        if raw:
            with open(os.path.join(V6_DIR, "nomes_resposta_ollama.txt"), "w", encoding="utf-8") as fp:
                fp.write(raw)
            pools = parse_pools(raw)
            print(f"ollama modelo={model_used} pools=" + str({k: len(v) for k, v in pools.items()}))
        else:
            print(f"ollama indisponivel ({err}); usando fallback tematico")
    cores = {}
    for k in ("avenidas", "ruas", "travessas", "pracas"):
        lst = [core_of(x) for x in pools.get(k, [])]
        cores[k] = lst
    if len(cores["avenidas"]) < 20:
        cores["avenidas"] = (cores["avenidas"] + FALLBACK_ROOTS)[:60]
    if len(cores["ruas"]) < 60:
        cores["ruas"] = (cores["ruas"] + FALLBACK_ROOTS + [f"{r} Alta" for r in FALLBACK_ROOTS])[:220]
    if len(cores["travessas"]) < 40:
        cores["travessas"] = (cores["travessas"] + FALLBACK_ROOTS)[:120]
    if len(cores["pracas"]) < 15:
        cores["pracas"] = (cores["pracas"] + FALLBACK_PARCOS)[:40]
    for k in cores:
        rng.shuffle(cores[k])

    quals = ["Alta", "Baixa", "do Norte", "do Sul", "do Centro", "Velha", "Nova", "do Alto", "das Flores"]
    counters = {k: 0 for k in cores}
    def take(pool_key, tipo):
        pool = cores[pool_key]
        i = counters[pool_key]; counters[pool_key] += 1
        core = pool[i % len(pool)]
        if i >= len(pool):
            core = f"{core} {quals[(i // len(pool)) % len(quals)]}"
        return f"{tipo} {core}"

    vias = []
    chains_sorted = sorted(chains, key=lambda c: -c["comprimento_m"])
    for ci, ch in enumerate(chains_sorted):
        if ch["comprimento_m"] >= 450 or (ch["largura"] >= 20 and ch["comprimento_m"] >= 300):
            tipo, nome = "avenida", take("avenidas", "Avenida")
        elif ch["comprimento_m"] < 180:
            tipo = "ruela" if rng.random() < 0.5 else "travessa"
            nome = take("travessas", "Travessa" if tipo == "travessa" else "Ruela")
        else:
            tipo, nome = "rua", take("ruas", "Rua")
        vias.append({"codigo": f"VIA-{ci + 1:04d}", "nome": nome, "tipo": tipo,
                     "largura_media_m": ch["largura"], "comprimento_m": ch["comprimento_m"],
                     "pts": [[round(x, 1), round(z, 1)] for x, z in dp_simplify(ch["pts"], 6.0)]})
    print(f"vias nomeadas: {len(vias)} (avenidas={sum(1 for v in vias if v['tipo']=='avenida')})")

    # ---- lotes numerados + parques nomeados
    lotes_out = []
    park_names = [take("pracas", "Praça" if rng.random() < 0.5 else "Parque") for _ in range(200)]
    park_i = 0
    def poly_centroid(poly):
        a = cx = cy = 0.0
        for i in range(len(poly)):
            x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % len(poly)]
            cr = x1 * z2 - x2 * z1
            a += cr; cx += (x1 + x2) * cr; cy += (z1 + z2) * cr
        if abs(a) < 1e-9:
            return [round(sum(p[0] for p in poly) / len(poly), 1), round(sum(p[1] for p in poly) / len(poly), 1)]
        return [round(cx / (3 * a), 1), round(cy / (3 * a), 1)]

    for n, l in enumerate(lots_raw):
        uso = l.get("uso", "residencial")
        anchor = l.get("poi_anchor")
        nome_poi = pois[anchor]["nome"] if anchor and anchor in pois else None
        nome = None
        if uso == "parque":
            nome = park_names[park_i]; park_i += 1
        lotes_out.append({
            "numero": n + 1, "codigo": f"LOTE-{n + 1:04d}", "uso": uso,
            "macro": l.get("macro"), "centro_m": poly_centroid(l["poligono"]),
            "poligono": [[round(float(x), 1), round(float(z), 1)] for x, z in l["poligono"]],
            "testada": l.get("testada"), "poi_anchor": anchor, "nome_poi": nome_poi,
            "definido": bool(anchor), "nome": nome,
        })
    definidos = sum(1 for l in lotes_out if l["definido"])
    print(f"lotes numerados: {len(lotes_out)} definidos={definidos} parques_nomeados={park_i}")

    # ---- rios para o HTML/dados
    with open(MAP_JSON, encoding="utf-8") as fp:
        mapa = json.load(fp)
    h = mapa.get("hidrografia_camada_0", {})
    def cpt(c):
        return [c[0] * 50 + 25, c[1] * 50 + 25]
    rios = []
    rp = h.get("rio_principal", {})
    if rp.get("percurso_celulas"):
        rios.append({"id": rp.get("id"), "nome": rp.get("nome"), "pts": [cpt(c) for c in rp["percurso_celulas"]], "largura_m": 30})
    for t in h.get("tributarios", []):
        if t.get("percurso_celulas"):
            rios.append({"id": t.get("id"), "nome": t.get("nome"), "pts": [cpt(c) for c in t["percurso_celulas"]], "largura_m": 18})
    lagos = [{"id": l.get("id"), "nome": l.get("nome"),
              "rect_m": [l["x_range"][0] * 50, l["y_range"][0] * 50, (l["x_range"][1] + 1) * 50, (l["y_range"][1] + 1) * 50]}
             for l in h.get("lagos", [])]

    idx = json.load(open(os.path.join(V6_DIR, "index.json"), encoding="utf-8"))
    dados = {"gerador": "tools/gen_roadmesh_v6.py + atualizar_mapa_v6.py", "seed": idx.get("seed"),
             "modelo_nomes": model_used, "totais": {"lotes": len(lotes_out), "definidos": definidos,
                                                     "vias": len(vias), "parques_nomeados": park_i},
             "lotes": lotes_out, "vias": vias, "rios": rios, "lagos": lagos,
             "pois": [{"id": p["id"], "nome": p["nome"], "centro_m": p["centro_m"]} for p in pois.values()]}
    with open(os.path.join(V6_DIR, "mapa_v6_dados.json"), "w", encoding="utf-8") as fp:
        json.dump(dados, fp, ensure_ascii=False, separators=(",", ":"))

    # ---- atualiza o dicionario canonico do jogo
    mapa[args.json_key] = {
        "descricao": "Malha hibrida v6 (espinha v4 + mosaico): lotes numerados e vias nomeadas gerados em 2026-12-23; lotes com definido=false sao vazios a completar (uso final por projeto urbano); poi_anchor referencia o POI do lote.",
        "fonte": "data/roadmesh_v6/cells + mapa_v6_dados.json (mesma geracao)",
        "seed": idx.get("seed"), "modelo_nomes_ollama": model_used,
        "totais": dados["totais"],
        "lotes": lotes_out,
        "vias": vias,
        "parques": [{"codigo": l["codigo"], "nome": l["nome"], "centro_m": l["centro_m"]} for l in lotes_out if l["uso"] == "parque" and l["nome"]],
    }
    with open(MAP_JSON, "w", encoding="utf-8") as fp:
        json.dump(mapa, fp, ensure_ascii=False, indent=1)
    print(f"mapa JSON atualizado: {MAP_JSON} (chave {args.json_key})")

    # ---- HTML interativo v2 (autonomo, canvas com camadas)
    dados_html = {
        "lotes": [{"n": l["numero"], "uso": l["uso"], "c": l["centro_m"], "p": dp_simplify([tuple(pt) for pt in l["poligono"]], 3.0),
                   "poi": l["nome_poi"], "nome": l["nome"]} for l in lotes_out],
        "vias": [{"nome": v["nome"], "tipo": v["tipo"], "pts": dp_simplify([tuple(pt) for pt in v["pts"]], 5.0)} for v in vias],
        "rios": rios, "lagos": lagos,
        "pois": dados["pois"],
    }
    html = HTML_TEMPLATE.replace("__DADOS__", json.dumps(dados_html, ensure_ascii=False, separators=(",", ":")))
    with open(HTML_OUT, "w", encoding="utf-8") as fp:
        fp.write(html)
    print(f"HTML v2 gerado: {HTML_OUT} ({os.path.getsize(HTML_OUT)/1e6:.1f} MB)")


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Tapera — Mapa Interativo v2 (malha v6)</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
 html,body{margin:0;height:100%;background:#11150f;color:#e8e4d8;font-family:Segoe UI,Arial,sans-serif}
 #bar{display:flex;gap:14px;align-items:center;padding:8px 12px;background:#1b2018;border-bottom:1px solid #39412f;flex-wrap:wrap}
 #bar b{color:#ffd76a} label{cursor:pointer} input[type=text]{background:#0d100b;color:#e8e4d8;border:1px solid #4a553c;border-radius:4px;padding:4px 8px}
 #wrap{position:relative;height:calc(100% - 46px)} canvas{position:absolute;inset:0;cursor:grab}
 #info{position:absolute;right:10px;top:10px;background:rgba(12,14,10,.88);border:1px solid #4a553c;border-radius:8px;padding:10px 12px;max-width:320px;font-size:13px;line-height:1.45}
 .dot{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
</style></head><body>
<div id="bar"><b>Tapera — Mapa v2 (malha v6)</b>
 <label><input type=checkbox id=ly-lotes checked> Lotes</label>
 <label><input type=checkbox id=ly-vias checked> Vias</label>
 <label><input type=checkbox id=ly-rios checked> Rios/lagos</label>
 <label><input type=checkbox id=ly-pois checked> POIs</label>
 <input type=text id=busca placeholder="Buscar: LOTE-0123, nome de via, POI... (Enter)" size=38>
 <span id=hint>roda=zoom · arrastar=pan · clicar=lote</span></div>
<div id=wrap><canvas id=cv></canvas><div id=info>Clique num lote ou busque um número/nome.</div></div>
<script>
const D = __DADOS__;
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), info = document.getElementById('info');
let W=0,H=0, scale=1, ox=0, oy=0, drag=null, highlight=null;
const USO = {residencial:'#8f8f7f',comercial:'#e8a55c',hospedagem:'#7fd1a8',transporte:'#6ea8ff',civico:'#d7be82',condominio:'#cd82eb',parque:'#5fd38a'};
function resize(){ const r=cv.parentElement.getBoundingClientRect(); W=cv.width=r.width; H=cv.height=r.height; draw(); }
function fit(){ scale=Math.min(W,H)/5000; ox=10; oy=10; }
function X(x){return ox+x*scale} function Y(z){return oy+z*scale}
function draw(){
 ctx.fillStyle='#141812'; ctx.fillRect(0,0,W,H);
 ctx.lineWidth=1;
 if(document.getElementById('ly-rios').checked){
   ctx.strokeStyle='#3f7fbf'; ctx.lineWidth=Math.max(1.5,26*scale);
   for(const r of D.rios){ ctx.beginPath(); r.pts.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.stroke(); }
   ctx.fillStyle='#2f6db3';
   for(const l of D.lagos){ const[x0,z0,x1,z1]=l.rect_m; ctx.beginPath(); ctx.ellipse(X((x0+x1)/2),Y((z0+z1)/2),(x1-x0)/2*scale,(z1-z0)/2*scale,0,0,7); ctx.fill(); }
 }
 if(document.getElementById('ly-lotes').checked){
   for(const l of D.lotes){
     ctx.fillStyle=USO[l.uso]||'#999'; ctx.globalAlpha=0.55;
     ctx.beginPath(); l.p.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath(); ctx.fill();
     ctx.globalAlpha=1; ctx.strokeStyle='rgba(230,230,220,.35)'; ctx.lineWidth=0.6; ctx.stroke();
   }
 }
 if(document.getElementById('ly-vias').checked){
   for(const v of D.vias){
     ctx.strokeStyle = v.tipo==='avenida' ? '#ffd76a' : (v.tipo==='rua' ? '#d8d8cc' : '#9a9a8c');
     ctx.lineWidth = v.tipo==='avenida' ? Math.max(1.4,11*scale) : Math.max(0.7,6*scale);
     ctx.beginPath(); v.pts.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.stroke();
   }
 }
 if(highlight && highlight.lote){
   const l=highlight.lote; ctx.strokeStyle='#ff4fd8'; ctx.lineWidth=3;
   ctx.beginPath(); l.p.forEach((p,i)=> i?ctx.lineTo(X(p[0]),Y(p[1])):ctx.moveTo(X(p[0]),Y(p[1]))); ctx.closePath(); ctx.stroke();
 }
 if(document.getElementById('ly-pois').checked){
   ctx.font='bold 11px Segoe UI'; ctx.fillStyle='#ffd76a';
   for(const p of D.pois){ const x=X(p.centro_m[0]),y=Y(p.centro_m[1]); ctx.beginPath(); ctx.arc(x,y,4,0,7); ctx.fill();
     if(scale>0.18) ctx.fillText(p.nome,x+6,y-6); }
 }
}
function inv(mx,my){ return [(mx-ox)/scale,(my-oy)/scale]; }
function inPoly(pt,poly){ let ins=false; for(let i=0,j=poly.length-1;i<poly.length;j=i++){ const xi=poly[i][0],yi=poly[i][1],xj=poly[j][0],yj=poly[j][1];
 if(((yi>pt[1])!==(yj>pt[1])) && (pt[0] < (xj-xi)*(pt[1]-yi)/(yj-yi)+xi)) ins=!ins; } return ins; }
function showLot(l){
 info.innerHTML = '<b>LOTE-'+String(l.n).padStart(4,'0')+'</b> · uso: '+l.uso+'<br>centro: '+l.c.map(v=>Math.round(v)).join(', ')+
  (l.poi? '<br><b>POI:</b> '+l.poi : '') + (l.nome? '<br><b>Nome:</b> '+l.nome : '') +
  '<br><span style="opacity:.75">lote vazio (a definir) se sem POI</span>';
}
cv.addEventListener('wheel',e=>{ e.preventDefault(); const f=e.deltaY<0?1.15:0.87; const r=cv.getBoundingClientRect(); const mx=e.clientX-r.left,my=e.clientY-r.top;
 const wx=(mx-ox)/scale, wy=(my-oy)/scale; scale*=f; ox=mx-wx*scale; oy=my-wy*scale; draw(); },{passive:false});
cv.addEventListener('pointerdown',e=>{ drag=[e.clientX,e.clientY]; cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove',e=>{ if(!drag) return; ox+=e.movementX; oy+=e.movementY; draw(); });
cv.addEventListener('pointerup',e=>{ const moved=drag && (Math.abs(e.clientX-drag[0])>4||Math.abs(e.clientY-drag[1])>4); drag=null;
 if(moved) return; const r=cv.getBoundingClientRect(); const pt=inv(e.clientX-r.left,e.clientY-r.top);
 for(const l of D.lotes){ if(inPoly(pt,l.p)){ highlight={lote:l}; showLot(l); draw(); return; } }
 const p=D.pois.find(p=>Math.hypot(p.centro_m[0]-pt[0],p.centro_m[1]-pt[1])<60/scale+20);
 if(p) info.innerHTML='<b>'+p.nome+'</b><br>'+p.id; highlight=null; draw(); });
document.getElementById('busca').addEventListener('keydown',e=>{
 if(e.key!=='Enter') return; const q=e.target.value.trim().toLowerCase(); if(!q) return;
 const byNum = q.match(/(\d+)/);
 const lot = D.lotes.find(l=> ('lote-'+String(l.n).padStart(4,'0'))===q || (byNum && l.n===parseInt(byNum[1]) && q.includes('lote')));
 if(lot){ highlight={lote:lot}; showLot(lot); ox=W/2-lot.c[0]*scale; oy=H/2-lot.c[1]*scale; draw(); return; }
 const poi=D.pois.find(p=>p.nome.toLowerCase().includes(q)||p.id.toLowerCase().includes(q));
 if(poi){ info.innerHTML='<b>'+poi.nome+'</b><br>'+poi.id; ox=W/2-poi.centro_m[0]*scale; oy=H/2-poi.centro_m[1]*scale; highlight=null; draw(); return; }
 const via=D.vias.find(v=>v.nome.toLowerCase().includes(q));
 if(via){ const p=via.pts[Math.floor(via.pts.length/2)]; info.innerHTML='<b>'+via.nome+'</b><br>tipo: '+via.tipo; ox=W/2-p[0]*scale; oy=H/2-p[1]*scale; highlight=null; draw(); return; }
 info.textContent='Nada encontrado para "'+e.target.value+'"';
});
for(const id of ['ly-lotes','ly-vias','ly-rios','ly-pois']) document.getElementById(id).addEventListener('change',draw);
window.addEventListener('resize',resize); resize(); fit(); draw();
</script></body></html>
"""


if __name__ == "__main__":
    main()
