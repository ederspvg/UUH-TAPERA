#!/usr/bin/env python3
"""tools/gen_mapa_urbano.py — mapa urbano secundario em quadrantes (FLUXO_RERUN2, etapa 2).

Divide o mapa em N x N quadrantes (--divisoes) e marca a zona urbana por
Linha/Coluna (1-based, Linha 1 = primeira linha do array, como o DEM).
FINALIDADE UNICA: indicar onde os POIs comuns e especiais serao sorteados.
Nao tem relacao com altimetria e nao restringe o movimento das formigas.

Saidas: <out>/mapa_urbano.npy (mascara na grade do DEM), mapa_urbano.json,
stats.json e preview com a grade numerada.
"""
import argparse
import json
import os
import time

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "mapa_city", "mapa_urbano"))
    ap.add_argument("--ativo", action=argparse.BooleanOptionalAction, default=True,
                    help="etapa Mapa Urbano do FLUXO_RERUN2; --no-ativo pula sem escrever nada")
    ap.add_argument("--divisoes", type=int, default=10, help="quadrantes por lado (NxN)")
    ap.add_argument("--tamanho-m", type=float, default=5000.0)
    ap.add_argument("--celula-m", type=float, default=10.0, help="celula da grade do DEM de saida")
    ap.add_argument("--linha-ini", type=int, default=2, help="primeira linha urbana (1-based)")
    ap.add_argument("--coluna-ini", type=int, default=2, help="primeira coluna urbana (1-based)")
    ap.add_argument("--linha-fim", type=int, default=9, help="ultima linha urbana (1-based, inclusiva)")
    ap.add_argument("--coluna-fim", type=int, default=4, help="ultima coluna urbana (1-based, inclusiva)")
    ap.add_argument("--preview-dir", default=os.path.join(ROOT, "evidencias", "mapa_city", "mapa_urbano"))
    args = ap.parse_args()
    if not args.ativo:
        print("[URBANO] etapa DESATIVADA (--no-ativo): nada gerado", flush=True)
        return
    t0 = time.time()
    n = args.divisoes
    for nome, v in (("linha-ini", args.linha_ini), ("linha-fim", args.linha_fim),
                    ("coluna-ini", args.coluna_ini), ("coluna-fim", args.coluna_fim)):
        if not (1 <= v <= n):
            raise SystemExit(f"[URBANO] {nome}={v} fora de 1..{n}")
    if args.linha_fim < args.linha_ini or args.coluna_fim < args.coluna_ini:
        raise SystemExit("[URBANO] retangulo invalido (fim < inicio)")

    # mascara de quadrantes + raster na grade do DEM
    quad = np.zeros((n, n), dtype=bool)
    quad[args.linha_ini - 1:args.linha_fim, args.coluna_ini - 1:args.coluna_fim] = True
    g = int(round(args.tamanho_m / args.celula_m))
    cell_px = g // n
    mask = np.repeat(np.repeat(quad, cell_px, axis=0), cell_px, axis=1)[:g, :g].astype(np.uint8)
    if mask.shape != (g, g):
        raise SystemExit(f"[URBANO] grade {mask.shape} != {g}x{g} (tamanho/divisoes nao fecha)")

    os.makedirs(args.out, exist_ok=True)
    np.save(os.path.join(args.out, "mapa_urbano.npy"), mask)
    q_m = args.tamanho_m / n
    meta = {
        "etapa": "mapa urbano secundario (FLUXO_RERUN2 etapa 2)",
        "finalidade": "indicar onde POIs comuns e especiais sao sorteados; sem relacao com altimetria",
        "divisoes": n, "tamanho_m": args.tamanho_m, "celula_m": args.celula_m, "grade_dem": [g, g],
        "quadrante_m": q_m,
        "zona_urbana": {"linha_ini": args.linha_ini, "coluna_ini": args.coluna_ini,
                        "linha_fim": args.linha_fim, "coluna_fim": args.coluna_fim,
                        "ordem": "Linha, Coluna (1-based, inclusivo)"},
        "retangulo_array_m": {"u_ini": (args.coluna_ini - 1) * q_m, "u_fim": args.coluna_fim * q_m,
                              "v_ini_linha_topo": (args.linha_ini - 1) * q_m,
                              "v_fim_linha_topo": args.linha_fim * q_m,
                              "nota": "u=leste em metros do array; v=metros a partir da linha 0 (norte)"},
        "celulas_urbanas": int(mask.sum()), "area_km2": round(float(mask.sum() * args.celula_m ** 2) / 1e6, 3),
        "tempo_s": round(time.time() - t0, 2),
    }
    with open(os.path.join(args.out, "mapa_urbano.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)
    with open(os.path.join(args.out, "stats.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, ensure_ascii=False, indent=1)

    # preview: grade numerada + zona urbana destacada
    S = 1000
    img = Image.new("RGB", (S, S), (24, 28, 24))
    dr = ImageDraw.Draw(img, "RGBA")
    sc = S / args.tamanho_m
    for r in range(n):
        for c in range(n):
            x0, y0 = c * q_m * sc, r * q_m * sc
            x1, y1 = (c + 1) * q_m * sc, (r + 1) * q_m * sc
            if quad[r, c]:
                dr.rectangle([x0, y0, x1, y1], fill=(52, 96, 52, 255))
            dr.rectangle([x0, y0, x1, y1], outline=(150, 160, 150, 255), width=1)
            dr.text((x0 + 6, y0 + 5), f"L{r + 1} C{c + 1}", fill=(220, 225, 210))
    dr.rectangle([0, 0, S, 34], fill=(10, 12, 14))
    dr.text((12, 9), f"MAPA URBANO {n}x{n} — zona de sorteio de POIs: L{args.linha_ini} C{args.coluna_ini} ate L{args.linha_fim} C{args.coluna_fim}",
            fill=(235, 225, 200))
    pdir = args.preview_dir if os.path.isabs(args.preview_dir) else os.path.join(ROOT, args.preview_dir)
    os.makedirs(pdir, exist_ok=True)
    out_png = os.path.join(pdir, "preview_mapa_urbano.png")
    img.save(out_png)
    print(f"[URBANO] {n}x{n} zona L{args.linha_ini}C{args.coluna_ini}-L{args.linha_fim}C{args.coluna_fim} "
          f"area={meta['area_km2']:.2f} km2 preview={out_png} ({time.time() - t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
