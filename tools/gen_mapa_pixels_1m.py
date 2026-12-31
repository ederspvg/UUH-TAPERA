#!/usr/bin/env python3
"""Etapa 10 do CityGenMapPlan — Mapa de pixels 1 m (guia para a Godot).

Rasteriza a planta congelada (etapa 9: lotes_pos_ruas + trechos de rua
clipados ao nao-lote) numa grade 5000x5000 (1 px = 1 m, linha 0 = norte):
mapa de classes paletizado (agua, avenidas, ruas internas/faixas,
perimetro experimental, lotes por schema/abandonado, vazio urbano,
fora da zona) + mapa de altura 16 bits NA MESMA GRADE (DEM de 10 m
subido com detalhe procedural deterministico; plataforma basica por
lote = mediana do DEM com transicao de --transicao-plataforma-m ate a
borda). Saidas em data/rerun2/pixel_map_1m/: mapa_classes_1m.png,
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
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 5000
CELL10 = 10.0

CLASSES = [
    (0, "fora_da_zona_urbana", (30, 45, 35)),
    (1, "agua", (60, 130, 210)),
    (2, "vazio_urbano", (105, 125, 95)),
    (3, "avenida_comum", (165, 165, 165)),
    (4, "avenida_especial", (225, 50, 170)),
    (5, "rua_interna", (0, 235, 90)),
    (6, "faixa_fileira", (170, 230, 0)),
    (7, "perimetro", (255, 120, 0)),
    (8, "lote_residencial_denso", (200, 185, 235)),
    (9, "lote_residencial", (245, 170, 195)),
    (10, "lote_comercial", (240, 75, 55)),
    (11, "lote_publico_grandes", (110, 130, 190)),
    (12, "lote_unico", (0, 185, 175)),
    (13, "lote_equipamento", (170, 50, 200)),
    (14, "lote_abandonado", (95, 75, 60)),
]
CID = {nome: cid for cid, nome, _c in CLASSES}


def log(msg):
    print(f"[PIXEL1M] {msg}", flush=True)


def to_px(pts):
    return np.array([(int(round(x)), int(round(N - y))) for x, y in pts],
                    dtype=np.int32)


def rasterize(classmap, polys_rings, value):
    """Pinta poligonos (lista de [exterior, buracos...]) via bbox."""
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
        ROOT, "data", "rerun2", "ruas_emergentes", "lotes_pos_ruas.json"))
    ap.add_argument("--streets", default=os.path.join(
        ROOT, "data", "rerun2", "ruas_emergentes", "streets.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "data", "rerun2", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(
        ROOT, "data", "rerun2", "terrain_tapera_agua.npy"))
    ap.add_argument("--mapa-urbano", default=os.path.join(
        ROOT, "data", "rerun2", "mapa_urbano", "mapa_urbano.npy"))
    ap.add_argument("--out", default=os.path.join(
        ROOT, "data", "rerun2", "pixel_map_1m"))
    ap.add_argument("--preview-dir", default=os.path.join(
        ROOT, "evidencias", "rerun2", "pixel_map_1m"))
    ap.add_argument("--detalhe-amplitude-m", type=float, default=0.35)
    ap.add_argument("--transicao-plataforma-m", type=float, default=15.0)
    ap.add_argument("--perimetro", action=argparse.BooleanOptionalAction,
                    default=True)
    ap.add_argument("--perimetro-largura-m", type=float, default=12.0)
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
    rasterize(cm, agua_rings, CID["agua"])
    log(f"agua: {len(agua_rings)} contornos")

    # ruas por classe (ordem de prioridade de pintura: faixa < interna <
    # avenida comum < especial; perimetro por ultimo, sobre os lotes)
    trechos = streets.get("trechos_fonte", [])
    por_classe = {}
    for t in trechos:
        por_classe.setdefault(t["classe"], []).extend(t["poligono"])
    ordem_ruas = ["faixa_fileira", "rua_interna", "avenida_comum",
                  "avenida_especial"]
    for classe in ordem_ruas:
        lst = por_classe.get(classe, [])
        if lst:
            rasterize(cm, lst, CID[classe])
            log(f"rua {classe}: {len(lst)} trechos")
    mask_ruas = np.isin(cm, [CID["avenida_comum"], CID["avenida_especial"],
                             CID["rua_interna"], CID["faixa_fileira"]])

    # lotes (pos-tratamentos da etapa 9)
    schema_cls = {
        "residencial_denso": "lote_residencial_denso",
        "residencial": "lote_residencial",
        "comercial": "lote_comercial",
        "publico_grandes": "lote_publico_grandes",
        "unico": "lote_unico",
        "equipamento": "lote_equipamento",
    }
    por_schema = {}
    for l in lots:
        nome = ("lote_abandonado" if l.get("disposicao") == "abandonado"
                else schema_cls.get(l["schema"], "lote_unico"))
        por_schema.setdefault(nome, []).append([l["pts"]])
    for nome, lst in por_schema.items():
        rasterize(cm, lst, CID[nome])
    log(f"lotes pintados: {len(lots)}")

    if args.perimetro:
        w = int(round(args.perimetro_largura_m))
        anel = Polygon([(ux0, uy0), (ux1, uy0), (ux1, uy1), (ux0, uy1)]).difference(
            Polygon([(ux0 + w, uy0 + w), (ux1 - w, uy0 + w),
                     (ux1 - w, uy1 - w), (ux0 + w, uy1 - w)]))
        rings_anel = [[[ [x, y] for x, y in ring.coords] ]
                      for ring in [anel.exterior] + list(anel.interiors)]
        rasterize(cm, [rings_anel[0]] + [[r] for r in rings_anel[1:]]
                  if False else [[rings_anel[0][0], rings_anel[1][0]]],
                  CID["perimetro"])

    cont_por_classe = {nome: int((cm == cid).sum()) for cid, nome, _c in CLASSES}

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
    legenda = {
        "descricao": "grade 5000x5000, 1 px = 1 m, linha 0 = norte, coluna 0 = oeste",
        "altura_decodifica": "altura_m = pixel_16bit / 100 + altura_min_m",
        "altura_min_m": round(hmin, 3),
        "altura_max_m": round(hmax, 3),
        "classes": {str(cid): {"nome": nome,
                               "cor_rgb": list(cor)}
                    for cid, nome, cor in CLASSES},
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
        },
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
    log(f"previews em {args.preview_dir} tempo={time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
