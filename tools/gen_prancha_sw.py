#!/usr/bin/env python3
"""Prancha do quadrante Sudoeste (GF2, UPD-223): plano 2D p/ aprovacao do Mestre.

Le o canonico (malha_urbana_citygen), recorta o SW (centroide x<2500, y>=2500),
classifica cada lote em modo (heroi/cenario/vazio/especial_revisar), sugere
perfil de estilo por regras deterministicas (distancia ao centro + tipo +
bairro), propoe nome p/ instituicoes sem POI (marcado proposta_a_aprovar),
calcula a pegada com recuo e a frente de rua (aresta mais longa).
Saidas: data/prancha_sw.json + PNG desenhado (padrao temp_assets/prancha/).

Uso: python tools/gen_prancha_sw.py [--png caminho]
"""
import argparse, collections, hashlib, json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INST = {"escola", "igreja", "posto_saude", "hospital", "biblioteca", "prefeitura_atual",
        "prefeitura_abandonada", "rodoviaria", "cemiterio", "estadio", "shopping_ativo",
        "shopping_abandonado", "teatro_ativo", "teatro_abandonado", "cinema", "museu",
        "equipamento_publico", "centro_esportivo"}

COLORS = {
    "casa": (138, 122, 92), "comercio_pequeno": (176, 122, 63), "predio_residencial": (111, 127, 154),
    "cortico": (154, 111, 111), "escola": (255, 210, 63), "igreja": (255, 210, 63),
    "rodoviaria": (255, 77, 77), "zona_de_mata": (46, 107, 52), "terreno_vago_especial": (85, 85, 85),
    "galpao_ativo": (150, 140, 110), "galpao_abandonado": (110, 100, 85),
}
DEFAULT_COLOR = (170, 170, 170)


def _chaikin(pts, iters=2):
    """Mesmo desenho organico do mapa HTML (tools/gen_mapa_html_citygen.py)."""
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
    return [[round(x, 1), round(y, 1)] for x, y in pts]


def _blob(x0, y0, x1, y1, seed_nome):
    """Lago organico: elipse c/ perturbacao harmonica deterministica (metodo do HTML)."""
    import hashlib as hl
    sd = int(hl.sha1(seed_nome.encode("utf-8")).hexdigest()[:6], 16)
    try:
        import numpy as _np
        r = _np.random.default_rng(sd)
        f1, f2, f3 = r.uniform(0.5, 1.5, 3); p1, p2 = r.uniform(0, 6.28, 2)
        fases = (float(f1), float(f2), float(f3), float(p1), float(p2))
    except Exception:
        import random as _rnd
        r = _rnd.Random(sd)
        fases = (r.uniform(0.5, 1.5), r.uniform(0.5, 1.5), r.uniform(0.5, 1.5), r.uniform(0, 6.28), r.uniform(0, 6.28))
    _f1, _f2, f3, p1, p2 = fases
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(30.0, (x1 - x0) / 2), max(30.0, (y1 - y0) / 2)
    pts = []
    for k in range(24):
        th = 2 * math.pi * k / 24
        rr = 1 + 0.22 * math.sin(3 * th + p1) + 0.13 * math.sin(5 * th + p2) + 0.07 * math.sin(8 * th + f3)
        pts.append([round(cx + rx * rr * math.cos(th), 1), round(cy + ry * rr * math.sin(th), 1)])
    return pts


def seed_of(lote_id):
    return int(hashlib.md5(f"lote{lote_id}".encode()).hexdigest()[:8], 16)


def estilo_de(lot):
    tipo = lot["tipo_lote"]
    cx, cy = lot["centroide"]
    dc = math.hypot(cx - 2500, cy - 2500)
    if tipo in ("industria_abandonada", "galpao_abandonado", "ferro_velho", "galpao_ativo"):
        est = "industrial_abandonado"
    elif dc < 900:
        est = "centro_moderno" if tipo in ("predio_residencial", "comercio_pequeno") else "centro_antigo"
    elif dc < 1600:
        est = "centro_antigo" if seed_of(lot["id"]) % 2 else "vintage"
    else:
        est = "periferia"
    cond = "abandonado" if "abandonad" in tipo else ""
    return est, cond


def proposta_nome(lot):
    tipo, rua, bairro = lot["tipo_lote"], lot["rua"], lot["bairro"]
    rua_limpa = rua.replace("Avenida ", "").replace("Rua ", "")
    for _p in ("do ", "da ", "dos ", "das "):
        if rua_limpa.startswith(_p):
            rua_limpa = rua_limpa[len(_p):]
            break
    if tipo == "escola":
        return f"Escola Municipal do {rua_limpa}"
    if tipo == "igreja":
        return f"Paróquia do {rua_limpa}"
    if tipo == "posto_saude":
        return f"Posto de Saúde do {rua_limpa}"
    if tipo == "teatro_ativo":
        return f"Teatro {rua_limpa}"
    if tipo == "teatro_abandonado":
        return f"Teatro {rua_limpa} (desativado)"
    return f"{tipo.replace('_', ' ').title()} do {bairro}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", default=os.path.join(ROOT, "temp_assets", "prancha", "prancha_sw.png"))
    a = ap.parse_args()
    canon = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
    d = json.load(open(canon, encoding="utf-8"))
    lots = d["malha_urbana_citygen"]["lotes"]
    sw = [l for l in lots if l["centroide"][0] < 2500 and l["centroide"][1] >= 2500]
    # POIs nomeados por lote
    linked = collections.defaultdict(list)
    def walk(o):
        if isinstance(o, dict):
            nm, ev = o.get("nome"), o.get("endereco_vinculado")
            if nm and isinstance(ev, dict) and ev.get("lote_id") is not None:
                linked[ev["lote_id"]].append(str(nm))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    from shapely.geometry import Polygon
    out_lots = []
    for lot in sw:
        poly = Polygon(lot["poligono"])
        peg = None
        for recuo in (2.0, 1.0, 0.5):
            b = poly.buffer(-recuo)
            if not b.is_empty and b.is_valid:
                peg = b; break
        if peg is None:
            peg = poly
        if peg.geom_type == "MultiPolygon":
            peg = max(peg.geoms, key=lambda g: g.area)
        # frente: aresta mais longa, normal para fora do centroide
        coords = list(poly.exterior.coords)
        cx, cy = lot["centroide"]
        melhor, maior = None, -1
        for i in range(len(coords) - 1):
            (x1, y1), (x2, y2) = coords[i], coords[i + 1]
            L = math.hypot(x2 - x1, y2 - y1)
            if L > maior:
                maior, melhor = L, ((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1)
        mx, my, dx, dy = melhor
        nx, ny = -dy, dx
        if (mx + nx - cx) ** 2 + (my + ny - cy) ** 2 < (mx - nx - cx) ** 2 + (my - ny - cy) ** 2:
            nx, ny = -nx, -ny
        tipo = lot["tipo_lote"]
        pois = linked.get(lot["id"], [])
        if tipo in ("zona_de_mata", "terreno_vago_especial"):
            modo = "vazio"
        elif pois or tipo in INST:
            modo = "heroi"
        elif lot.get("uso") == "especial":
            modo = "especial_revisar"
        else:
            modo = "cenario"
        est, cond = estilo_de(lot)
        rec = {
            "lote_id": lot["id"], "tipo_lote": tipo, "uso": lot.get("uso"), "bairro": lot["bairro"],
            "rua": lot["rua"], "numero": lot["numero"], "centroide": lot["centroide"],
            "area_m2": lot["area_m2"], "modo": modo, "perfil_estilo": est, "condicao": cond,
            "seed": seed_of(lot["id"]), "pois_vinculados": pois,
            "frente_rua_ponto": [round(mx + nx, 1), round(my + ny, 1)],
            "pegada_m": [[round(x, 1), round(y, 1)] for x, y in peg.exterior.coords],
            "alertas": [],
        }
        if len(pois) > 1:
            rec["alertas"].append(f"{len(pois)} POIs no mesmo lote: {pois}")
        if modo == "heroi" and not pois and tipo in INST:
            rec["poi_proposta"] = proposta_nome(lot)
            rec["alertas"].append("instituicao sem POI nomeado (nomear antes de construir)")
        if pois and tipo in INST and not any(k in " ".join(pois).lower() for k in
                ("escola", "igreja", "paróquia", "paroquia", "saúde", "saude", "teatro", "rodoviár", "rodoviar")):
            rec["alertas"].append(f"POI desalinhado do tipo {tipo}: {pois}")
        out_lots.append(rec)
    out_lots.sort(key=lambda r: r["lote_id"])
    counts = dict(collections.Counter(r["modo"] for r in out_lots))
    tipos = dict(collections.Counter(r["tipo_lote"] for r in out_lots))
    alertas = [r for r in out_lots if r["alertas"]]
    meta = {"quadrante": "SW (x<2500, y>=2500)", "total_lotes": len(out_lots), "por_modo": counts,
            "por_tipo": tipos, "com_alertas": len(alertas),
            "regras_estilo": "centro<900m, meio<1600m alterna centro_antigo/vintage por seed, resto periferia; industrial/galpao = industrial_abandonado; condicao abandonado se tipo contem 'abandonad'",
            "nota": "Instituicoes nomeadas e gravadas no canonico na UPD-224 (LOC_SW_INST_*); poi_proposta so aparece se surgir lote institucional novo sem POI."}
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "prancha_sw.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "lotes": out_lots}, f, ensure_ascii=False)
    ruas = d["malha_urbana_citygen"].get("ruas", [])
    ruas_sw = []
    for rua in ruas:
        pts = [p for tr in rua.get("trechos", []) for p in tr]
        if any(p[0] < 2500 and p[1] >= 2500 for p in pts):
            ruas_sw.append(rua)
    meta["ruas_sw"] = len(ruas_sw)
    meta["ruas_sw_trechos"] = sum(len(r.get("trechos", [])) for r in ruas_sw)
    # hidrografia macro do canonico (celulas 50 m -> metros), recorte SW
    def cel(pt):
        cx, cy = pt
        return [(float(cx) + 0.5) * 50.0, (float(cy) + 0.5) * 50.0]
    hydro = d.get("hidrografia_camada_0", {})
    linhas = []
    rio = hydro.get("rio_principal") or {}
    if rio.get("percurso_celulas"):
        linhas.append({"nome": rio.get("nome", "Rio Tapera"), "tipo": "rio",
                       "pontos_m": [cel(p) for p in rio["percurso_celulas"]]})
    for t in hydro.get("tributarios", []):
        linhas.append({"nome": t.get("nome", t.get("id")), "tipo": "corrego",
                       "pontos_m": [cel(p) for p in t["percurso_celulas"]]})
    lagos = []
    for lg in hydro.get("lagos", []):
        x0, x1 = lg["x_range"]; y0, y1 = lg["y_range"]
        lagos.append({"nome": lg.get("nome"), "retangulo_m": [x0 * 50.0, y0 * 50.0, (x1 + 1) * 50.0, (y1 + 1) * 50.0]})
    linhas_sw = [l for l in linhas if any(p[0] < 2500 and p[1] >= 2500 for p in l["pontos_m"])]
    lagos_sw = [l for l in lagos if l["retangulo_m"][0] < 2500 and l["retangulo_m"][3] >= 2500]
    # geometria ORGANICA exportada p/ a GF5 consumir (mesmo metodo do mapa HTML)
    geometria = []
    for l in linhas_sw:
        geometria.append({"nome": l["nome"], "tipo": l["tipo"],
                          "largura_m": 30 if l["tipo"] == "rio" else 12,
                          "pontos_m": _chaikin(l["pontos_m"])})
    for lg in lagos_sw:
        x0, y0, x1, y1 = lg["retangulo_m"]
        geometria.append({"nome": lg["nome"], "tipo": "lago", "largura_m": 0,
                          "pontos_m": _blob(x0, y0, x1, y1, str(lg["nome"]))})
    for l in linhas:
        l["pontos_m_suavizados"] = _chaikin(l["pontos_m"])
    for lg in lagos_sw:
        x0, y0, x1, y1 = lg["retangulo_m"]
        lg["poligono_m"] = _blob(x0, y0, x1, y1, str(lg["nome"]))
    meta["hidrografia_sw"] = {"linhas": [l["nome"] for l in linhas_sw], "lagos": [l["nome"] for l in lagos_sw],
                              "geometria": geometria,
                              "fonte": "hidrografia_camada_0 do canonico (macro, celulas de 50 m) suavizada c/ o metodo organico do mapa HTML (chaikin + blob harmonico); larguras/calha em metros na GF5 a partir desta geometria"}
    # regrava com a meta completa (ruas) ja incluindo contagens finais
    out_lots.sort(key=lambda r: r["lote_id"])
    with open(os.path.join(ROOT, "data", "prancha_sw.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "lotes": out_lots}, f, ensure_ascii=False)
    draw(out_lots, a.png, ruas_sw, linhas_sw, lagos_sw)
    print("prancha SW lotes:", len(out_lots), counts)
    print("com alertas:", len(alertas))
    print("png:", a.png)


def draw(lots, png_path, ruas=(), linhas=(), lagos=()):
    from PIL import Image, ImageDraw
    S = 2000
    sc = S / 2500.0
    im = Image.new("RGB", (S, S), (24, 24, 24))
    dr = ImageDraw.Draw(im)
    # ruas desenhadas (GF2 correcao UPD-224): rede real do canonico sob os lotes
    for rua in ruas:
        av = rua.get("nome", "").lower().startswith("avenida")
        cor = (150, 130, 80) if av else (95, 95, 95)
        wdt = 6 if av else 3
        for tr in rua.get("trechos", []):
            pts = [(x * sc, (y - 2500) * sc) for x, y in tr]
            dr.line(pts, fill=cor, width=wdt)
    for r in lots:
        pts = [(x * sc, (y - 2500) * sc) for x, y in r["pegada_m"]]
        cor = COLORS.get(r["tipo_lote"], DEFAULT_COLOR)
        dr.polygon(pts, fill=cor)
        if r["modo"] == "heroi":
            dr.line(pts + [pts[0]], fill=(255, 255, 255), width=3)
        if "poi_proposta" in r:
            cx, cy = r["centroide"]
            px, py = cx * sc, (cy - 2500) * sc
            dr.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(255, 210, 63), outline=(0, 0, 0))
    # rotulos de bairro (centroide mediano dos lotes do bairro)
    por_bairro = collections.defaultdict(list)
    for r in lots:
        por_bairro[r["bairro"]].append(r["centroide"])
    for b, cs in por_bairro.items():
        xs = sorted(c[0] for c in cs); ys = sorted(c[1] for c in cs)
        mx, my = xs[len(xs) // 2], ys[len(ys) // 2]
        dr.text((mx * sc + 6, (my - 2500) * sc - 6), b, fill=(255, 255, 255))
    # hidrografia por cima dos lotes (correcao UPD-225): rio/corrego/lago do canonico
    for lg in lagos:
        poly = [(x * sc, (y - 2500) * sc) for x, y in lg.get("poligono_m", [])]
        if poly:
            dr.polygon(poly, fill=(52, 110, 190), outline=(150, 200, 255))
            dr.text((poly[0][0] + 6, poly[0][1] + 4), str(lg["nome"]), fill=(220, 240, 255))
    for ln in linhas:
        pts = [(x * sc, (y - 2500) * sc) for x, y in ln.get("pontos_m_suavizados", ln["pontos_m"])]
        wdt = 11 if ln["tipo"] == "rio" else 6
        dr.line(pts, fill=(52, 110, 190), width=wdt, joint="curve")
        # rotulo no primeiro ponto dentro do SW
        for (x, y), (px, py) in zip(ln.get("pontos_m_suavizados", ln["pontos_m"]), pts):
            if x < 2500 and y >= 2500:
                dr.text((px + 10, py - 6), str(ln["nome"]), fill=(170, 215, 255))
                break
    cx, cy = 1480.9 * sc, (4215.3 - 2500) * sc
    dr.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(255, 0, 0), width=4)
    dr.text((cx + 18, cy - 6), "RODOVIARIA (lote 7111)", fill=(255, 80, 80))
    dr.text((12, 12), "PRANCHA SW - GF2 (aguarda aprovacao)  branco=heroi  amarelo=instituicao sem nome", fill=(255, 255, 255))
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    im.save(png_path)


if __name__ == "__main__":
    main()
