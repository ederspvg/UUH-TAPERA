#!/usr/bin/env python3
"""tools/gen_poi_network.py — redes de POIs comum e especial (FLUXO_RERUN2, etapas 4-5).

POIs comuns: sorteio ponderado por classe de terreno derivada do mapa de
altitude + declive (75% planalto / 20% ondulado / 5% abismo / 0% montanhoso),
tipos neutros T01.. com quantidade sorteada entre --minimo e --maximo, apenas
dentro do mapa urbano secundario (etapa 2).

POIs especiais de planalto: para cada POI comum, altura media na janela
--janela-m centrada nele; marca pontos a cada --passo-m nas 8 direcoes onde a
altitude esta na faixa media do entorno +/- --tolerancia-alt-m, nunca em agua
nem na zona ciliar (lago 300 m / rio 30 m / corrego 15 m), so dentro do mapa
urbano.

Saidas: pois_comuns.json, pois_especiais.json, stats.json + previews.
"""
import argparse
import json
import math
import os
import random
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CLASSES = ("planalto", "ondulado", "abismo", "montanhoso")
CORES_CLASSE = {"planalto": (250, 220, 80), "ondulado": (245, 140, 40),
                "abismo": (70, 200, 220), "montanhoso": (160, 160, 160)}


def classificar(H, slope):
    """Classe de terreno por altitude + declive suavizado (FLUXO_RERUN2)."""
    code = np.full(H.shape, 3, dtype=np.int8)  # montanhoso
    code[(H >= 0) & (H < 80) & (slope <= 0.28)] = 0      # planalto
    code[(H < 0) & (slope <= 0.28)] = 2                  # abismo
    ond = (slope > 0.28) & (slope <= 0.50)
    code[ond] = 1                                        # ondulado por declive
    code[(H >= 80) & (H < 130) & (slope <= 0.50)] = 1    # ondulado por altitude
    code[(H >= 130) | (slope > 0.50)] = 3                # montanhoso vence
    return code


def margens_ciliares(water, cell):
    """Mascaras de agua por classe + margens ciliares (lago 300/rio 30/corrego 15)."""
    edtd = ndimage.distance_transform_edt(water)
    width_m = np.where(water, np.maximum(0.0, (2.0 * edtd - 1.0) * cell), 0.0)
    _yy, _xx = np.ogrid[-3:4, -3:4]
    disk = (_xx ** 2 + _yy ** 2) <= 9
    opened = ndimage.binary_opening(water, structure=disk)
    lab, nw = ndimage.label(opened, structure=np.ones((3, 3), dtype=int))
    sz = np.bincount(lab.ravel()); sz[0] = 0
    lake = np.isin(lab, [i for i in range(1, nw + 1) if sz[i] >= 100])
    stream = water & (width_m <= cell)
    river = water & ~lake & (width_m > cell)

    def buf(m, d):
        return ndimage.distance_transform_edt(~m) * cell <= d

    m_lake = buf(lake, 300.0)
    m_river = buf(river, 30.0) & ~m_lake
    m_stream = buf(stream, 15.0) & ~m_lake & ~m_river
    return {"lago": lake, "rio": river, "corrego": stream,
            "margem_lago": m_lake, "margem_rio": m_river, "margem_corrego": m_stream,
            "qualquer": (m_lake | m_river | m_stream)}


def _base_rgb(H, water, size_px=1200):
    hn = np.clip((H - H.min()) / max(1e-9, H.max() - H.min()), 0, 1)
    stops = [(0.0, (46, 107, 52)), (0.3, (122, 169, 92)), (0.55, (194, 178, 128)),
             (0.78, (154, 107, 79)), (1.0, (245, 240, 230))]
    rgb = np.zeros(H.shape + (3,), dtype=np.float32)
    for ci in range(3):
        rgb[..., ci] = np.interp(hn, [s[0] for s in stops], [s[1][ci] for s in stops])
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize(
        (size_px, size_px), Image.NEAREST)
    arr = np.array(img).astype(np.float32)
    wm = np.array(Image.fromarray((water * 255).astype(np.uint8)).resize(
        (size_px, size_px), Image.NEAREST)) > 0
    arr[wm] = arr[wm] * 0.4 + np.array([60, 140, 220], dtype=np.float32) * 0.6
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def _ponto_img(dr, x, y, size_m, S, cor, r=5):
    px, py = x / size_m * S, (size_m - y) / size_m * S
    dr.ellipse([px - r, py - r, px + r, py + r], fill=cor, outline=(10, 10, 10))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altura", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_altura.npy"))
    ap.add_argument("--agua", default=os.path.join(ROOT, "data", "mapa_city", "terrain_tapera_agua.npy"))
    ap.add_argument("--mapa-urbano", default=os.path.join(ROOT, "data", "mapa_city", "mapa_urbano", "mapa_urbano.npy"),
                    help="mascara .npy da etapa 2 (so filtra onde POIs sao sorteados)")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "poi_network"))
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "mapa_city", "poi_network"))
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="etapas POI do FLUXO_RERUN2; --no-ativo pula sem escrever nada")
    ap.add_argument("--pois-comuns-ativo", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--pois-especiais-ativo", action=argparse.BooleanOptionalAction, default=True)
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--quantidade-tipos", type=int, default=9)
    ap.add_argument("--minimo", type=int, default=9)
    ap.add_argument("--maximo", type=int, default=16)
    ap.add_argument("--separacao-min-m", type=float, default=120.0)
    ap.add_argument("--tentativas-por-poi", type=int, default=2000)
    ap.add_argument("--janela-m", type=float, default=500.0)
    ap.add_argument("--passo-m", type=float, default=75.0,
                    help="distancia entre POIs especiais semeados (calibracao CityGenMapPlan: 100 -> 50 -> 75 m; +25% via raio 350 m)")
    ap.add_argument("--especial-raio-max-m", type=float, default=350.0,
                    help="distancia maxima (euclidiana) do POI Comum de origem ate um POI Especial semeado")
    ap.add_argument("--tolerancia-alt-m", type=float, default=100.0)
    ap.add_argument("--especial-separacao-min-m", type=float, default=82.0,
                    help="separacao minima entre POIs Especiais aceitos (dedupe); calibrado p/ ~25% do quantitativo anterior")
    args = ap.parse_args()
    if not args.ativo:
        print("[POI] etapas DESATIVADAS (--no-ativo): nada gerado", flush=True)
        return
    t0 = time.time()
    rng = random.Random(args.seed)
    H = np.load(args.altura).astype(np.float64)
    water = np.load(args.agua) > 0
    urban = np.load(args.mapa_urbano) > 0
    assert urban.shape == H.shape == water.shape, "grade de entrada incompativel"
    hh, ww = H.shape
    cell = 5000.0 / ww
    size_m = ww * cell
    gy, gx = np.gradient(H, cell)
    slope = ndimage.uniform_filter(np.hypot(gx, gy), size=5, mode="nearest")
    code = classificar(H, slope)
    masks = margens_ciliares(water, cell)
    print(f"[POI] DEM {ww}x{hh} celula {cell:.0f}m urbano={urban.mean()*100:.1f}% "
          f"margem_ciliar={masks['qualquer'].mean()*100:.1f}%", flush=True)

    def coord(iy, ix):
        return ((ix + 0.5) * cell, size_m - (iy + 0.5) * cell)

    # ---------- POIs comuns ----------
    comuns, stats_comuns = [], {}
    if args.pois_comuns_ativo:
        pools = {}
        for ci, nome in enumerate(CLASSES[:3]):
            sel = urban & ~water & (code == ci)
            ys, xs = np.nonzero(sel)
            pools[nome] = (ys, xs)
            print(f"[POI] pool {nome}: {len(ys)} celulas urbanas", flush=True)
        contagens = {f"T{i + 1:02d}": rng.randint(args.minimo, args.maximo)
                     for i in range(args.quantidade_tipos)}
        total = sum(contagens.values())
        n_plan = int(round(total * 0.75)); n_ond = int(round(total * 0.20))
        rotulos = (["planalto"] * n_plan + ["ondulado"] * n_ond +
                   ["abismo"] * (total - n_plan - n_ond))
        rng.shuffle(rotulos)
        stats_comuns = {"quantidade_tipos": args.quantidade_tipos, "minimo": args.minimo,
                        "maximo": args.maximo, "total_planejado": total,
                        "planejado_por_classe": {"planalto": n_plan, "ondulado": n_ond,
                                                 "abismo": total - n_plan - n_ond},
                        "planejado_por_tipo": contagens, "gerado_por_tipo": {}, "gerado_por_classe": {},
                        "falhas_por_tipo": {}, "separacao_min_m": args.separacao_min_m,
                        "pool_celulas": {k: int(len(v[0])) for k, v in pools.items()}}
        idx_lab = 0
        aceitos_xy = []
        for tipo in sorted(contagens):
            ger = fal = 0
            for _ in range(contagens[tipo]):
                classe = rotulos[idx_lab]; idx_lab += 1
                ys, xs = pools[classe]
                ok = False
                for _t in range(args.tentativas_por_poi):
                    if len(ys) == 0:
                        break
                    k = rng.randrange(len(ys))
                    iy, ix = int(ys[k]), int(xs[k])
                    x, y = coord(iy, ix)
                    if all(math.hypot(x - ax, y - ay) >= args.separacao_min_m for ax, ay in aceitos_xy):
                        aceitos_xy.append((x, y))
                        comuns.append({
                            "id": f"PC{len(comuns) + 1:03d}", "tipo": tipo, "classe_terreno": classe,
                            "coordenada": [round(x, 1), round(y, 1)],
                            "altitude_m": round(float(H[iy, ix]), 1),
                            "declive": round(float(slope[iy, ix]), 3),
                            "celula": [iy, ix]})
                        ger += 1; ok = True
                        break
                if not ok:
                    fal += 1
            stats_comuns["gerado_por_tipo"][tipo] = ger
            stats_comuns["falhas_por_tipo"][tipo] = fal
        for nome in CLASSES[:3]:
            stats_comuns["gerado_por_classe"][nome] = sum(1 for p in comuns if p["classe_terreno"] == nome)
        print(f"[POI] comuns gerados={len(comuns)}/{total} por_classe={stats_comuns['gerado_por_classe']}",
              flush=True)
    else:
        stats_comuns = {"ativo": False}

    # ---------- POIs especiais de planalto ----------
    especiais, stats_esp = [], {"candidatos_avaliados": 0, "rejeicoes": {}}
    if args.pois_especiais_ativo and args.pois_comuns_ativo:
        integ = np.pad(H.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        half = int(round((args.janela_m / 2.0) / cell))
        dirs = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
        passos = list(range(1, int(math.ceil(args.especial_raio_max_m / args.passo_m)) + 1))
        vistos, aceitos_xy = set(), []
        rej = {"fora_mapa_urbano": 0, "em_agua": 0, "margem_ciliar": 0,
               "fora_faixa_altimetrica": 0, "duplicado_ou_proximo": 0}
        for poi in comuns:
            iy0, ix0 = poi["celula"]
            y1, y2 = max(0, iy0 - half), min(hh, iy0 + half + 1)
            x1, x2 = max(0, ix0 - half), min(ww, ix0 + half + 1)
            area = integ[y2, x2] - integ[y1, x2] - integ[y2, x1] + integ[y1, x1]
            media = float(area / max(1, (y2 - y1) * (x2 - x1)))
            for k in passos:
                off = int(round(k * args.passo_m / cell))
                for dy, dx in dirs:
                    if math.hypot(dx, dy) * k * args.passo_m > args.especial_raio_max_m:
                        continue  # fora do raio maximo de semeadura ao redor do POI Comum
                    stats_esp["candidatos_avaliados"] += 1
                    iy, ix = iy0 + dy * off, ix0 + dx * off
                    if not (0 <= iy < hh and 0 <= ix < ww and urban[iy, ix]):
                        rej["fora_mapa_urbano"] += 1; continue
                    if water[iy, ix]:
                        rej["em_agua"] += 1; continue
                    if masks["qualquer"][iy, ix]:
                        rej["margem_ciliar"] += 1; continue
                    if abs(float(H[iy, ix]) - media) > args.tolerancia_alt_m:
                        rej["fora_faixa_altimetrica"] += 1; continue
                    x, y = coord(iy, ix)
                    if (iy, ix) in vistos or any(
                            math.hypot(x - ax, y - ay) < args.especial_separacao_min_m
                            for ax, ay in aceitos_xy):
                        rej["duplicado_ou_proximo"] += 1; continue
                    vistos.add((iy, ix)); aceitos_xy.append((x, y))
                    especiais.append({
                        "id": f"PE{len(especiais) + 1:03d}", "tipo": "ESPECIAL_PLANALTO",
                        "coordenada": [round(x, 1), round(y, 1)],
                        "poi_origem": poi["id"], "distancia_m": round(float(k * args.passo_m), 1),
                        "media_entorno_m": round(media, 1),
                        "altitude_m": round(float(H[iy, ix]), 1),
                        "declive": round(float(slope[iy, ix]), 3),
                        "classe_terreno": CLASSES[int(code[iy, ix])],
                        "celula": [iy, ix]})
        stats_esp["rejeicoes"] = rej
        stats_esp.update({"janela_m": args.janela_m, "passo_m": args.passo_m,
                          "raio_max_semeadura_m": args.especial_raio_max_m,
                          "tolerancia_alt_m": args.tolerancia_alt_m,
                          "gerados": len(especiais)})
        print(f"[POI] especiais gerados={len(especiais)} rejeicoes={rej}", flush=True)
    elif args.pois_especiais_ativo:
        stats_esp = {"motivo": "pois comuns desativados: especiais nao rodam"}

    # ---------- saidas ----------
    os.makedirs(args.out, exist_ok=True)
    for nome, dados in (("pois_comuns.json", comuns), ("pois_especiais.json", especiais)):
        limpos = [{k: v for k, v in p.items() if k != "celula"} for p in dados]
        with open(os.path.join(args.out, nome), "w", encoding="utf-8") as fp:
            json.dump(limpos, fp, ensure_ascii=False, indent=1)
    stats = {"etapa": "redes de POIs (FLUXO_RERUN2 etapas 4-5)", "seed": args.seed,
             "ativo": bool(args.ativo), "pois_comuns": stats_comuns, "pois_especiais": stats_esp,
             "celula_m": cell, "convencao": "coordenada canonica [x leste, y norte do sul] em metros",
             "tempo_s": round(time.time() - t0, 1)}
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(stats, fp, ensure_ascii=False, indent=1)

    # ---------- previews ----------
    pdir = args.preview_dir if os.path.isabs(args.preview_dir) else os.path.join(ROOT, args.preview_dir)
    os.makedirs(pdir, exist_ok=True)
    S = 1200
    for nome_arq, titulo, mostrar_esp in (
            ("preview_pois_comuns.png", "POIs COMUNS por classe (amarelo=planalto laranja=ondulado ciano=abismo)", False),
            ("preview_pois_especiais.png", "POIs ESPECIAIS DE PLANALTO (magenta) sobre comuns (branco) + margens ciliares", True)):
        img = _base_rgb(H, water, S)
        arr = np.array(img).astype(np.float32)
        um = np.array(Image.fromarray((urban * 255).astype(np.uint8)).resize((S, S), Image.NEAREST)) > 0
        arr[um] = arr[um] * 0.75 + np.array([40, 90, 40], dtype=np.float32) * 0.25
        if mostrar_esp:
            mm = np.array(Image.fromarray((masks["qualquer"] * 255).astype(np.uint8)).resize((S, S), Image.NEAREST)) > 0
            arr[mm] = arr[mm] * 0.55 + np.array([200, 60, 60], dtype=np.float32) * 0.45
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(img, "RGBA")
        for p in comuns:
            _ponto_img(dr, p["coordenada"][0], p["coordenada"][1], size_m, S,
                       CORES_CLASSE[p["classe_terreno"]] + (255,), r=4)
        if mostrar_esp:
            for p in especiais:
                _ponto_img(dr, p["coordenada"][0], p["coordenada"][1], size_m, S, (255, 0, 255, 255), r=5)
        dr.rectangle([0, 0, S, 34], fill=(10, 12, 14))
        dr.text((12, 9), titulo, fill=(235, 225, 200))
        img.save(os.path.join(pdir, nome_arq))
    print(f"[POI] fim comuns={len(comuns)} especiais={len(especiais)} ({time.time() - t0:.1f}s) "
          f"saida={args.out} preview_dir={pdir}", flush=True)


if __name__ == "__main__":
    main()
