#!/usr/bin/env python3
"""Etapa 1.8 (UPD-290): SPOTS-URBANOS do tile piloto sobre a malha nova.

Regras (posicao/orientacao/espacamento nos passeios):
- poste_luz: Avenida 35 m / Rua 40 m / Travessa 50 m, lados alternados,
  recuo meia-largura-0,7 (beira da calcada); poste_energia so Avenida 45 m.
- arvore_calcada: Avenida 30 m / Rua 22 m / Travessa 25 m, dois lados
  desencontrados, recuo meia-largura-1,1 (Rua) ou -1,4 (Avenida).
- bueiro: por braco de juncao, a raio+2 m do no, na sarjeta do lado direito
  do trafego que chega (aprox. v1 declarada).
- banco: grade 25 m dentro de lote parque, voltado p/ rua mais proxima.
- planter: centroide de cada canto de calcada de juncao (1.5).
- monumento: centroide do maior parque do tile.
Z do campo 1.3. Spots sobre lote erodido sao contados como defeito herdado.
Uso: python tools/gen_tile_spots.py [--malha mapa-city.json]
"""
import argparse, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_tile_ruas import encadear, PERFIS, GUIA_LARG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGRAS = {
    "poste_luz": {"Avenida": 35.0, "Rua": 40.0, "Travessa": 50.0, "recuo": 0.7},
    "poste_energia": {"Avenida": 45.0, "recuo": 0.4},
    "arvore_calcada": {"Avenida": 30.0, "Rua": 22.0, "Travessa": 25.0, "recuo": 1.1},
}


def half_total(tipo):
    P = PERFIS[tipo]
    return P["asfalto"] + P["sarjeta"] + GUIA_LARG + P["calcada"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--malha", default=os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
    ap.add_argument("--juncoes", default=os.path.join(
        ROOT, "temp_assets", "novo_level_juncoes", "tile_1450_4100", "juncoes_tile.json"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    size = a.size
    rect = box(ox, oy, ox + size, oy + size)
    grid = np.load(a.altura).astype(np.float64) if os.path.exists(a.altura) else None
    n = int(size)

    def grid_h(x, y):
        if grid is None:
            return 0.0
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d
    lots = [(l, Polygon(l["poligono"]).buffer(0)) for l in m["lotes"]
            if Polygon(l["poligono"]).intersects(rect)]
    lots_er = unary_union([p.buffer(-0.3) for _, p in lots]) if lots else Polygon()

    spots = []

    def add(tipo, x, y, yaw, extra=""):
        if not (ox <= x <= ox + size and oy <= y <= oy + size):
            return
        spots.append({"tipo": tipo, "xy": [round(float(x), 2), round(float(y), 2)],
                      "z": round(grid_h(x, y), 3), "yaw_deg": round(float(yaw) % 360.0, 1),
                      "nota": extra})

    centerlines = []
    for r in m.get("ruas", []):
        nome = r.get("nome", "")
        tipo = "Avenida" if nome.startswith("Avenida") else ("Travessa" if nome.startswith("Travessa") else "Rua")
        P = PERFIS[tipo]
        half = half_total(tipo)
        for pts in encadear(r.get("trechos", [])):
            ls = LineString(pts)
            inter = ls.intersection(rect.buffer(6))
            for part in ([inter] if inter.geom_type == "LineString" else
                         [g for g in getattr(inter, "geoms", []) if g.geom_type == "LineString"]):
                if part.length < 5:
                    continue
                centerlines.append(part)

                def place(dist_from_start, lado, recuo):
                    p = part.interpolate(dist_from_start)
                    p0 = part.interpolate(max(dist_from_start - 2.0, 0.0))
                    p1 = part.interpolate(min(dist_from_start + 2.0, part.length))
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    nd = math.hypot(dx, dy) or 1.0
                    nx, ny = -dy / nd, dx / nd
                    off = half - recuo
                    return (p.x + lado * nx * off, p.y + lado * ny * off,
                            math.degrees(math.atan2(dy, dx)))

                cnt = 0
                for regulo in ("poste_luz", "poste_energia"):
                    if tipo not in REGRAS[regulo]:
                        continue
                    esp = REGRAS[regulo][tipo]
                    dist = esp * 0.5
                    lado = 1
                    while dist < part.length - 2.0:
                        x, y, yaw = place(dist, lado, REGRAS[regulo]["recuo"])
                        add(regulo, x, y, yaw, nome)
                        dist += esp
                        lado = -lado
                        cnt += 1
                esp = REGRAS["arvore_calcada"][tipo]
                rec = 1.4 if tipo == "Avenida" else REGRAS["arvore_calcada"]["recuo"]
                for lado, fase in ((1, 0.3), (-1, 0.3 + 0.5)):
                    dist = esp * fase
                    while dist < part.length - 2.0:
                        x, y, yaw = place(dist, lado, rec)
                        add("arvore_calcada", x, y, yaw, nome)
                        dist += esp

    # bueiros: por braco das juncoes (1.5), na sarjeta antes do disco
    if os.path.exists(a.juncoes):
        dj = json.load(open(a.juncoes, encoding="utf-8"))
        seg_tree = STRtree(centerlines) if centerlines else None
        for j in dj.get("juncoes", []):
            cx, cy = j["centro"]
            node = Point(cx, cy)
            if seg_tree is None:
                break
            for ti in seg_tree.query(node.buffer(j["raio_m"] + 25)):
                ls = centerlines[int(ti)]
                d_no = ls.project(node)
                for sentido in (-1, 1):
                    ds = d_no + sentido * (j["raio_m"] + 2.0)
                    if not (0 < ds < ls.length):
                        continue
                    p = ls.interpolate(ds)
                    p0 = ls.interpolate(max(ds - 2.0, 0.0))
                    p1 = ls.interpolate(min(ds + 2.0, ls.length))
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    nd = math.hypot(dx, dy) or 1.0
                    # lado direito de quem chega (sentido -1 aproxima do no)
                    lado = 1 if sentido < 0 else -1
                    off = PERFIS["Rua"]["asfalto"] + PERFIS["Rua"]["sarjeta"] * 0.5
                    bx, by = p.x + lado * (-dy / nd) * off, p.y + lado * (dx / nd) * off
                    add("bueiro", bx, by, math.degrees(math.atan2(dy, dx)), "sarjeta antes da juncao")

    # bancos em parques + monumento no maior parque + planters nos cantos
    parques = [(l, p) for l, p in lots if l.get("tipo_lote") == "parque" and p.geom_type == "Polygon"]
    for l, p in parques:
        mnx, mny, mxx, mxy = p.bounds
        gx = mnx + 12.5
        while gx < mxx:
            gy = mny + 12.5
            while gy < mxy:
                if p.covers(Point(gx, gy)):
                    add("banco", gx, gy, 0.0, f"parque lote {l.get('id')}")
                gy += 25.0
            gx += 25.0
    if parques:
        big = max(parques, key=lambda lp: lp[1].area)[1]
        c = big.centroid
        add("monumento", c.x, c.y, 0.0, "maior parque do tile")
    if os.path.exists(a.juncoes):
        dj = json.load(open(a.juncoes, encoding="utf-8"))
        for j in dj.get("juncoes", []):
            for poly in j.get("calcadas_cantos", []):
                pp = Polygon([(q[0], q[1]) for q in poly])
                if pp.is_valid and pp.area > 1.0:
                    cen = pp.centroid
                    add("planter", cen.x, cen.y, 0.0, f"canto juncao {j['centro']}")

    counts = {}
    sobre_lote = 0
    for s in spots:
        counts[s["tipo"]] = counts.get(s["tipo"], 0) + 1
        if not lots_er.is_empty and lots_er.covers(Point(s["xy"])):
            sobre_lote += 1
    stats = {"spots": len(spots), "por_tipo": counts,
             "spots_sobre_lote": sobre_lote,
             "regras": {k: v for k, v in REGRAS.items()}}
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_spots", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "spots": spots, "stats": stats},
              open(os.path.join(odir, "spots_tile.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for l, p in lots:
        if p.geom_type == "Polygon":
            t = l.get("tipo_lote", "")
            fill = (150, 205, 150) if t == "parque" else (205, 210, 200)
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=fill, outline=(170, 175, 165))
    for ls in centerlines:
        dr.line([XY(x, y) for x, y in ls.coords], fill=(60, 60, 200), width=2)
    cores = {"poste_luz": (240, 180, 0), "poste_energia": (255, 110, 0), "arvore_calcada": (30, 160, 60),
             "bueiro": (0, 140, 220), "banco": (160, 90, 200), "planter": (220, 60, 160),
             "monumento": (220, 30, 30)}
    for s in spots:
        cx, cy = XY(s["xy"][0], s["xy"][1])
        r = 7 if s["tipo"] == "monumento" else 4
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cores.get(s["tipo"], (0, 0, 0)), outline=(40, 40, 40))
    dr.rectangle([8, S - 112, 720, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 104), "SPOTS URBANOS: amarelo poste_luz | laranja poste_energia | verde arvore", fill=(30, 30, 30))
    dr.text((16, S - 84), "azul bueiro | roxo banco | rosa planter | vermelho monumento", fill=(30, 30, 30))
    dr.text((16, S - 64), f"total={len(spots)} {counts}", fill=(30, 30, 30))
    dr.text((16, S - 44), f"spots sobre lote (defeito herdado do candidato): {sobre_lote}", fill=(30, 30, 30))
    dr.text((16, S - 24), "regras: espacamentos por hierarquia nos passeios; bueiro por braco de juncao", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
