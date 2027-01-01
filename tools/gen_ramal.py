#!/usr/bin/env python3
"""Etapa 9.6 do CityGenMapPlan — Ramal Ferroviario Guiado (autorada).

A ferrovia historica NAO emerge de formigas: e um tracado projetado.
Esta etapa planta o eixo do Ramal a LESTE da zona urbana (perto da
cidade, sem invadir o retangulo urbano), com leito, estruturas tipadas
(estacao, patio/oficinas, casas de maquina 1-7, fabrica, torre de vigia,
caixa d'agua, vilas de alojamento) e pontes onde o eixo cruza agua.
Coordenadas canonicas dos POIs ferroviarios sao ancoras aproximadas:
cada estrutura e realocada ao longo do corredor (desvio registrado).
A emenda e lateral: lotes urbanos nao sao tocados (sobreposicao
medida e exigida ~0); nomeacao/pixel da cidade seguem validos e o
pixel consome este artefato como camada adicional.
Saidas em data/mapa_city/ramal/: ramal.json, lotes_ferroviarios.json,
stats.json + previews completo/leste/estacao.
"""
import argparse
import json
import math
import os
import time

import numpy as np
from shapely.geometry import LineString, Polygon, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_M = 5000.0

# eixo autorado (x > borda leste urbana 2000): sul selado -> leste da
# cidade acompanhando a serra -> norte selado
EIXO_ANCORAS = [
    (2280.0, 650.0), (2190.0, 1200.0), (2260.0, 1800.0), (2170.0, 2400.0),
    (2240.0, 3000.0), (2200.0, 3600.0), (2320.0, 4200.0), (2450.0, 4550.0),
]
# id, nome, tipo, poi_canonico, (x,y) canonico em celulas de 50 m,
# y_alvo no eixo (m), comp. ao longo da via (m), profundidade (m), lado pref.
ESTRUTURAS = [
    ("estacao_velha", "Estacao Velha & Plataformas Cobertas", "estacao",
     "FER_ESTACAO_VELHA", (1975.0, 2475.0), 2475.0, 120.0, 28.0, -1),
    ("patio_oficinas", "Patio e Oficinas do Ramal", "oficina",
     "FER_CASAS_MAQUINAS_OFICINAS", (2625.0, 2525.0), 2250.0, 180.0, 45.0, 1),
    ("cm1", "Casa de Maquina n1 (extremo norte selado)", "casa_maquina",
     "FER_CM1", (2575.0, 375.0), 4450.0, 36.0, 18.0, 1),
    ("cm2", "Casa de Maquina n2", "casa_maquina",
     "FER_CM2", (1975.0, 725.0), 3950.0, 36.0, 18.0, 1),
    ("cm3", "Casa de Maquina n3", "casa_maquina",
     "FER_CM3", (1975.0, 725.0), 3550.0, 36.0, 18.0, 1),
    ("cm4", "Casa de Maquina n4 (sul do patio)", "casa_maquina",
     "FER_CM4", (2625.0, 3725.0), 2150.0, 36.0, 18.0, 1),
    ("cm5", "Casa de Maquina n5", "casa_maquina",
     "FER_CM5", (2025.0, 3925.0), 1750.0, 36.0, 18.0, 1),
    ("cm6", "Casa de Maquina n6 (ponta sul selada)", "casa_maquina",
     "FER_CM6", (1975.0, 4125.0), 850.0, 36.0, 18.0, 1),
    ("cm7", "Casa de Maquina n7 & Oficina do Incidente do Z do Capricho",
     "casa_maquina", "FER_CM7", (2675.0, 1925.0), 2850.0, 44.0, 22.0, 1),
    ("fabrica", "Fabrica Desativada do Ramal Sul", "fabrica",
     "FER_FABRICA_DESATIVADA", (1975.0, 2825.0), 1050.0, 90.0, 35.0, 1),
    ("torre_vigia", "Torre de Vigia do Ramal (TR-10)", "torre_vigia",
     "FER_TORRE_VIGIA_RAMAL", (1975.0, 3175.0), 3150.0, 12.0, 12.0, 1),
    ("caixa_dagua", "Caixa d'Agua do Ramal", "caixa_dagua",
     "INFRA_RAMAL_ATLANTICO", (2625.0, 2525.0), 1950.0, 10.0, 10.0, 1),
    ("vila_1", "Nucleo de Alojamentos Ferroviarios A", "vila_alojamento",
     "FER_VILA_ALOJAMENTOS", (1975.0, 2025.0), 1400.0, 70.0, 30.0, 1),
    ("vila_2", "Nucleo de Alojamentos Ferroviarios B", "vila_alojamento",
     "FER_VILA_ALOJAMENTOS", (1975.0, 2025.0), 2650.0, 70.0, 30.0, 1),
    ("vila_3", "Nucleo de Alojamentos Ferroviarios C", "vila_alojamento",
     "FER_VILA_ALOJAMENTOS", (1975.0, 2025.0), 3300.0, 70.0, 30.0, 1),
]


def log(msg):
    print(f"[RAMAL] {msg}", flush=True)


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


def z_em(dem, x, y):
    col = min(499, max(0, int(x // 10.0)))
    row = min(499, max(0, int((MAP_M - y) // 10.0)))
    return float(dem[row, col])


def agua_em(agua, x, y):
    col = min(499, max(0, int(x // 10.0)))
    row = min(499, max(0, int((MAP_M - y) // 10.0)))
    return bool(agua[row, col] > 0)


def rect_orientado(centro, tangente, comp, prof):
    tx, ty = tangente
    ln = math.hypot(tx, ty) or 1.0
    tx, ty = tx / ln, ty / ln
    nx, ny = -ty, tx
    cx, cy = centro
    pts = []
    for a, b in ((-comp / 2, -prof / 2), (comp / 2, -prof / 2),
                 (comp / 2, prof / 2), (-comp / 2, prof / 2)):
        pts.append((cx + tx * a + nx * b, cy + ty * a + ny * b))
    return Polygon(pts), (nx, ny)


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description="CityGenMapPlan etapa 9.6: Ramal")
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction,
                    default=True)
    ap.add_argument("--lots-pos", default=os.path.join(
        ROOT, "data", "mapa_city", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--largura-faixa-m", type=float, default=24.0)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "ramal"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "mapa_city", "ramal"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    os.makedirs(args.preview_dir, exist_ok=True)

    urban = np.load(args.mapa_urbano) > 0
    cols = np.where(urban.any(axis=0))[0]
    ux1 = float((cols.max() + 1) * 10.0)
    dem = np.load(args.altura)
    agua = np.load(args.agua)
    lots = json.load(open(args.lots_pos, encoding="utf-8"))

    if not args.ativo:
        stats = {"etapa": "ramal guiado (CityGenMapPlan etapa 9.6)",
                 "ativo": False, "seed": args.seed,
                 "resumo": {"estruturas": 0}}
        json.dump({"ativo": False, "estruturas": [], "eixo": []},
                  open(os.path.join(args.out, "ramal.json"), "w",
                       encoding="utf-8"), ensure_ascii=False)
        json.dump([], open(os.path.join(args.out, "lotes_ferroviarios.json"),
                           "w", encoding="utf-8"))
        json.dump(stats, open(os.path.join(args.out, "stats.json"), "w",
                              encoding="utf-8"), ensure_ascii=False, indent=1)
        log("desativado (--no-ativo): nada gerado")
        return

    # ---------- eixo + perfil ----------
    eixo_xy = chaikin_aberta(EIXO_ANCORAS, 2)
    linha = LineString(eixo_xy)
    # amostras a cada ~25 m com z suavizado (media movel, janela 5)
    amostras = []
    n_am = max(2, int(linha.length / 25.0) + 1)
    for i in range(n_am):
        p = linha.interpolate(linha.length * i / (n_am - 1))
        amostras.append((p.x, p.y))
    zs = [z_em(dem, x, y) for x, y in amostras]
    zs_s = []
    for i in range(len(zs)):
        lo, hi = max(0, i - 5), min(len(zs), i + 6)
        zs_s.append(sum(zs[lo:hi]) / (hi - lo))
    eixo = [{"x": round(x, 1), "y": round(y, 1), "z": round(z, 1)}
            for (x, y), z in zip(amostras, zs_s)]
    grades = []
    for i in range(len(amostras) - 1):
        d = math.hypot(amostras[i + 1][0] - amostras[i][0],
                       amostras[i + 1][1] - amostras[i][1]) or 1.0
        grades.append(abs(zs_s[i + 1] - zs_s[i]) / d)
    faixa = linha.buffer(args.largura_faixa_m / 2.0, resolution=4)
    if isinstance(faixa, Polygon):
        faixa_polys = [faixa]
    else:
        faixa_polys = list(faixa.geoms)

    # pontes: corridas do eixo em celula de agua (10 m)
    pontes = []
    run = []

    def fecha_run(run):
        if run and run[1] - run[0] >= 20.0:
            p0 = linha.interpolate(run[0])
            p1 = linha.interpolate(run[1])
            pontes.append({"de": [round(p0.x, 1), round(p0.y, 1)],
                           "para": [round(p1.x, 1), round(p1.y, 1)],
                           "comprimento_m": round(run[1] - run[0], 1),
                           "tipo": "ponte" if run[1] - run[0] >= 30 else "passagem"})

    for s in range(0, int(linha.length) + 1, 10):
        p = linha.interpolate(float(s))
        if agua_em(agua, p.x, p.y):
            if not run:
                run = [float(s), float(s)]
            else:
                run[1] = float(s)
        elif run:
            fecha_run(run)
            run = []
    if run:
        fecha_run(run)

    # ---------- estruturas ----------
    def tangente_em(s_m):
        a = linha.interpolate(max(0.0, s_m - 5.0))
        b = linha.interpolate(min(linha.length, s_m + 5.0))
        return (b.x - a.x, b.y - a.y)

    def deslocado(s_m):
        return linha.interpolate(max(0.0, min(linha.length, s_m)))

    def agua_ratio(poly):
        minx, miny, maxx, maxy = poly.bounds
        tot = wat = 0
        for gy in range(int(miny // 10), int(maxy // 10) + 1):
            for gx in range(int(minx // 10), int(maxx // 10) + 1):
                c = Point(gx * 10 + 5, gy * 10 + 5)
                if poly.contains(c):
                    tot += 1
                    if agua_em(agua, c.x, c.y):
                        wat += 1
        return (wat / tot) if tot else 0.0

    estruturas = []
    lotes_ferro = []
    colocados = []  # footprints ja plantados: candidato nunca sobrepoe
    for (sid, nome, tipo, poi_id, canon, y_alvo, comp, prof, lado) in ESTRUTURAS:
        # s mais proximo de y_alvo no eixo
        cand = [(abs(linha.interpolate(s).y - y_alvo), s)
                for s in range(0, int(linha.length) + 1, 10)]
        s0 = min(cand)[1]
        melhor = None
        for ds in (0.0, -150.0, 150.0, -300.0, 300.0):
            for ld in (lado, -lado):
                base = deslocado(s0 + ds)
                tx, ty = tangente_em(s0 + ds)
                ln = math.hypot(tx, ty) or 1.0
                tx, ty = tx / ln, ty / ln
                nx, ny = -ty * ld, tx * ld
                off = args.largura_faixa_m / 2.0 + 8.0 + prof / 2.0
                centro = (base.x + nx * off, base.y + ny * off)
                poly, _n = rect_orientado(centro, (tx, ty), comp, prof)
                minx, miny, maxx, maxy = poly.bounds
                if minx < ux1 + 5.0:  # face nunca invade a zona urbana
                    shift = (ux1 + 5.0) - minx
                    poly = Polygon([(x + shift, y)
                                    for x, y in poly.exterior.coords])
                    centro = (centro[0] + shift, centro[1])
                if minx < 5 or miny < 5 or maxx > MAP_M - 5 or maxy > MAP_M - 5:
                    continue
                if any(poly.intersects(q.buffer(5.0)) for q in colocados):
                    continue
                wr = agua_ratio(poly)
                chave = (round(wr * 1000), abs(ds))
                if melhor is None or chave < melhor[0]:
                    melhor = (chave, poly, centro, wr, ds)
        _chave, poly, centro, wr, ds = melhor
        colocados.append(poly)
        cen = poly.centroid
        # frente: aresta do footprint voltada a via (ponto medio do lado
        # mais proximo do eixo, segmento de 60% do lado)
        base = deslocado(s0 + ds)
        dist_eixo = cen.distance(Point(base.x, base.y))
        verts = list(poly.exterior.coords)[:-1]
        melhor_ar = min(
            ((LineString([verts[i], verts[(i + 1) % len(verts)]]).distance(
                Point(base.x, base.y)), verts[i], verts[(i + 1) % len(verts)])
             for i in range(len(verts))))
        _d, va, vb = melhor_ar
        f1 = (va[0] * 0.8 + vb[0] * 0.2, va[1] * 0.8 + vb[1] * 0.2)
        f2 = (va[0] * 0.2 + vb[0] * 0.8, va[1] * 0.2 + vb[1] * 0.8)
        pts = [[round(float(x), 1), round(float(y), 1)]
               for x, y in poly.exterior.coords[:-1]]
        reg = {
            "id": f"RAMAL_{sid.upper()}", "nome": nome, "tipo": tipo,
            "poi_canonico": poi_id,
            "ancora_canonica_m": [canon[0], canon[1]],
            "desvio_da_ancora_m": round(math.hypot(
                cen.x - canon[0], cen.y - canon[1]), 1),
            "centro": [round(cen.x, 1), round(cen.y, 1)],
            "area_m2": round(float(poly.area), 1), "pts": pts,
            "frente_pts": [[round(f1[0], 1), round(f1[1], 1)],
                           [round(f2[0], 1), round(f2[1], 1)]],
            "distancia_eixo_m": round(dist_eixo, 1),
            "fracao_em_agua": round(wr, 3),
            "deslocamento_ao_longo_m": ds,
        }
        estruturas.append(reg)
        lotes_ferro.append({
            "id": reg["id"], "schema": "ferroviario",
            "area_m2": reg["area_m2"], "pts": pts,
            "frente_pts": reg["frente_pts"], "classe_rua": "via_ferrea",
            "disposicao": "com_rua", "porte": tipo, "nome": nome,
        })

    # acesso estacao: trilha da borda urbana (x=ux1) ao footprint
    est = next(e for e in estruturas if e["id"] == "RAMAL_ESTACAO_VELHA")
    acesso = [[ux1, est["centro"][1]], [est["centro"][0], est["centro"][1]]]

    # ---------- auditoria ----------
    lot_polys = [Polygon(l["pts"]) for l in lots]
    tree = STRtree(lot_polys)
    faixa_rings = []
    for pg in faixa_polys:
        faixa_rings.append([[round(float(x), 1), round(float(y), 1)]
                            for x, y in pg.exterior.coords])
    ov_faixa = 0.0
    for pg in faixa_polys:
        for j in tree.query(pg):
            ov_faixa += pg.intersection(lot_polys[int(j)]).area
    ov_estr = 0.0
    for e in estruturas:
        pg2 = Polygon(e["pts"])
        for j in tree.query(pg2):
            ov_estr += pg2.intersection(lot_polys[int(j)]).area
    urb_rect = Polygon([(500.0, 500.0), (ux1, 500.0), (ux1, 4500.0),
                        (500.0, 4500.0)])
    ov_urb = sum(pg.intersection(urb_rect).area for pg in faixa_polys) + sum(
        Polygon(e["pts"]).intersection(urb_rect).area for e in estruturas)

    ramal = {
        "etapa": "ramal guiado (CityGenMapPlan etapa 9.6)",
        "seed": args.seed, "ativo": True,
        "parametros": {"largura_faixa_m": args.largura_faixa_m,
                       "bitola_m": 1.435,
                       "borda_leste_urbana_x": ux1},
        "eixo": eixo,
        "faixa_poligono": faixa_rings,
        "comprimento_eixo_m": round(float(linha.length), 1),
        "grade_max": round(max(grades) * 100.0, 2) if grades else 0.0,
        "pontes": pontes,
        "acesso_estacao": acesso,
        "estruturas": estruturas,
    }
    with open(os.path.join(args.out, "ramal.json"), "w", encoding="utf-8") as f:
        json.dump(ramal, f, ensure_ascii=False)
    with open(os.path.join(args.out, "lotes_ferroviarios.json"), "w",
              encoding="utf-8") as f:
        json.dump(lotes_ferro, f, ensure_ascii=False)
    stats = {
        "etapa": "ramal guiado (CityGenMapPlan etapa 9.6)",
        "seed": args.seed, "ativo": True,
        "resumo": {
            "comprimento_eixo_m": ramal["comprimento_eixo_m"],
            "grade_max_pct": ramal["grade_max"],
            "grade_p95_pct": round(float(np.percentile(grades, 95)) * 100.0, 2)
            if grades else 0.0,
            "pontes": len(pontes),
            "estruturas": len(estruturas),
        },
        "validacao": {
            "sobreposicao_faixa_x_lotes_urbanos_m2": round(ov_faixa, 2),
            "sobreposicao_estruturas_x_lotes_urbanos_m2": round(ov_estr, 2),
            "sobreposicao_com_retangulo_urbano_m2": round(ov_urb, 2),
            "faixa_min_x": round(min(p.bounds[0] for p in faixa_polys), 1),
            "estruturas_em_agua": [
                {"id": e["id"], "fracao": e["fracao_em_agua"]}
                for e in estruturas if e["fracao_em_agua"] > 0.05],
        },
        "tempo_total_s": round(time.time() - t0, 1),
    }
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    log(f"eixo={ramal['comprimento_eixo_m']}m grade_max={ramal['grade_max']}% "
        f"pontes={len(pontes)} estruturas={len(estruturas)} "
        f"ov_faixa_lotes={ov_faixa:.1f}m2 ov_urbano={ov_urb:.1f}m2 "
        f"faixa_min_x={stats['validacao']['faixa_min_x']}")

    # ---------- previews ----------
    from PIL import Image, ImageDraw
    def desenha(x0, y0, x1, y1, scale, nome):
        w_px = int((x1 - x0) * scale)
        h_px = int((y1 - y0) * scale)
        img = Image.new("RGB", (w_px, h_px), (18, 28, 20))
        d = ImageDraw.Draw(img)
        def T(x, y):
            return ((x - x0) * scale, (y1 - y) * scale)
        # agua (mascara 10 m na janela, passo 2 celulas p/ velocidade)
        for r in range(int((MAP_M - y1) // 10), int((MAP_M - y1) // 10) + int((y1 - y0) // 10), 2):
            for c in range(int(x0 // 10), int(x1 // 10), 2):
                if agua[r, c] > 0:
                    px = (c * 10 - x0) * scale
                    py = (y1 - (MAP_M - r * 10)) * scale
                    d.rectangle([px, py, px + 20 * scale, py + 20 * scale],
                                fill=(60, 130, 210))
        for l in lots:
            pts = [T(float(x), float(y)) for x, y in l["pts"]]
            if any(0 <= px < w_px and 0 <= py < h_px for px, py in pts):
                d.polygon(pts, fill=(215, 190, 150), outline=(30, 30, 30))
        for pg in faixa_polys:
            d.polygon([T(float(x), float(y)) for x, y in pg.exterior.coords],
                      fill=(255, 140, 0), outline=(255, 200, 0))
        d.line([T(e["x"], e["y"]) for e in eixo], fill=(255, 255, 255),
               width=max(1, int(round(scale))))
        for e in estruturas:
            pts = [T(float(x), float(y)) for x, y in e["pts"]]
            d.polygon(pts, fill=(225, 50, 170), outline=(0, 0, 0))
            cx, cy = T(e["centro"][0], e["centro"][1])
            if 0 <= cx < w_px and 0 <= cy < h_px:
                d.text((cx + 3, cy - 4), e["nome"][:34], fill=(255, 255, 0))
        d.rectangle([T(500.0, 4500.0), T(ux1, 500.0)],
                    outline=(255, 230, 0), width=3)
        d.line([T(float(x), float(y)) for x, y in acesso],
               fill=(255, 255, 0), width=max(1, int(round(2 * scale))))
        img.save(os.path.join(args.preview_dir, nome))
        log(f"preview {nome} {w_px}x{h_px}")
    desenha(0.0, 0.0, MAP_M, MAP_M, 0.25, "preview_ramal_completo.png")
    desenha(1850.0, 400.0, 2750.0, 4700.0, 0.35, "preview_ramal_leste.png")
    desenha(1900.0, 2050.0, 2500.0, 3250.0, 1.2, "preview_ramal_estacao.png")


if __name__ == "__main__":
    main()
