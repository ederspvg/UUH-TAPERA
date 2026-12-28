#!/usr/bin/env python3
"""Etapas 1.9/1.10 (UPD-291): inventario dos lotes do tile piloto na malha nova.

Por lote do candidato que toca o tile: classe (tipo_lote), area, frente
(distancia ao trecho de rua mais perto), esquina (>=2 ruas a <=15 m),
invalido (poligono), sobreposicao com outros lotes. NAO refaz a subdivisao:
mede a herdada do UPD-285 (a correcao e na fusao 1.12).
Uso: python tools/gen_tile_lotes.py [--origin 1450 4100] [--size 250]
"""
import argparse, json, os
from collections import Counter
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--malha", default=os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    size = a.size
    rect = box(ox, oy, ox + size, oy + size)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
    lots = []
    for l in m["lotes"]:
        p = Polygon(l["poligono"])
        if p.intersects(rect):
            lots.append((l, p, p.is_valid))
    segs = []  # (LineString, nome)
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                if ls.intersects(rect.buffer(20)):
                    segs.append((ls, r.get("nome", "")))
    tree_s = STRtree([s for s, _ in segs]) if segs else None
    polys = [p.buffer(0) if not v else p for _, p, v in lots]
    tree_l = STRtree(polys) if polys else None

    inv = []
    n_inv = 0; n_sem_frente = 0; n_esquina = 0
    pares = []
    for i, (l, p, valid) in enumerate(lots):
        if not valid:
            n_inv += 1
        frente = 1e9; ruas_perto = set()
        if tree_s is not None:
            for ti in tree_s.query(p.buffer(15.0)):
                ti = int(ti)
                dd = p.distance(segs[ti][0])
                frente = min(frente, float(dd))
                if dd <= 15.0:
                    ruas_perto.add(segs[ti][1])
        if frente > 12.0:
            n_sem_frente += 1
        esquina = len(ruas_perto) >= 2
        n_esquina += 1 if esquina else 0
        sobrep = 0.0
        if tree_l is not None:
            for tj in tree_l.query(p):
                tj = int(tj)
                if tj > i:
                    ov = polys[i].intersection(polys[tj]).area
                    if ov > 1.0:
                        sobrep += ov
                        pares.append([lots[i][0].get("id"), lots[tj][0].get("id"), round(float(ov), 1)])
        inv.append({"id": l.get("id"), "tipo": l.get("tipo_lote"), "uso": l.get("uso"),
                    "area_m2": round(float(p.area), 1), "frente_m": round(float(frente), 2) if frente < 1e8 else None,
                    "esquina": bool(esquina), "invalido": bool(not valid),
                    "sobreposicao_m2": round(float(sobrep), 1),
                    "rua": l.get("rua"), "bairro": l.get("bairro"), "numero": l.get("numero")})
    stats = {
        "lotes_no_tile": len(lots),
        "por_tipo": dict(Counter(l.get("tipo_lote", "?") for l, _, _ in lots)),
        "invalidos": n_inv,
        "sem_frente_12m": n_sem_frente,
        "em_esquina": n_esquina,
        "pares_sobrepostos": len(pares),
        "area_sobreposicao_total_m2": round(sum(p2[2] for p2 in pares), 1),
        "pares_top": sorted(pares, key=lambda z: -z[2])[:10],
        "fontes": "candidato UPD-285 (subdivisao herdada; correcao na fusao 1.12)",
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_lotes", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "stats": stats, "lotes": inv},
              open(os.path.join(odir, "lotes_tile.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    cores = {"casa": (205, 210, 200), "comercio_pequeno": (235, 200, 110), "predio_residencial": (170, 170, 200),
             "parque": (150, 205, 150), "zona_de_mata": (90, 140, 90), "condominio_residencial": (205, 130, 235),
             "rodoviaria": (240, 200, 120)}
    _bad = {r["id"] for r in inv if r["invalido"] or r["sobreposicao_m2"] > 1.0 or (r["frente_m"] or 99) > 12.0}
    for (l, p, v), rec in zip(lots, inv):
        if p.geom_type == "Polygon":
            fill = cores.get(l.get("tipo_lote", ""), (190, 195, 185))
            ol = (230, 30, 30) if rec["id"] in _bad else (150, 155, 145)
            wd = 3 if rec["id"] in _bad else 1
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=fill, outline=ol, width=wd)
    for ls, _ in segs:
        dr.line([XY(x, y) for x, y in ls.coords], fill=(60, 60, 200), width=2)
    dr.rectangle([8, S - 92, 680, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "LOTES do tile por classe (tipo_lote do candidato) | VERMELHO = invalido/sem frente/sobreposto", fill=(30, 30, 30))
    dr.text((16, S - 64), f"lotes={len(lots)} invalidos={n_inv} sem_frente12m={n_sem_frente} esquina={n_esquina}", fill=(30, 30, 30))
    dr.text((16, S - 44), f"pares sobrepostos={len(pares)} area={stats['area_sobreposicao_total_m2']} m2", fill=(30, 30, 30))
    dr.text((16, S - 24), "subdivisao herdada do UPD-285; correcao dentro das faces = fusao 1.12", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
