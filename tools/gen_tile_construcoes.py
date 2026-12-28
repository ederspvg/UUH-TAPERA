#!/usr/bin/env python3
"""Etapa 1.11 (UPD-294): CONSTRUCOES do tile piloto sobre a malha nova.

Footprint por lote construido (candidato): lote erodido 1,5 m recuado 4 m da
frente (rua mais proxima), escalado para a cobertura-alvo por tipo e SEMPRE
intersectado com o erodido (contencao 100% por construcao). Pavimentos por
tipo/area; muro = divisa sem o vao da frente (2 m casa / 3 m comercio-predio
/ 5 m galpao-igreja); >=2 materiais de parede por tipo (paleta deterministica
por id). Base z do campo 1.3. GLB/planta GF3 detalhada = fusao 1.12.
Pula: parque, zona_de_mata, invalido, sem frente (listados no stats).
Uso: python tools/gen_tile_construcoes.py [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree
from shapely import affinity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COBERTURA = {"casa": 0.45, "casa_abandonada": 0.40, "comercio_pequeno": 0.60,
             "predio_residencial": 0.70, "cortico": 0.65, "galpao_ativo": 0.65,
             "galpao_abandonado": 0.60, "igreja": 0.60, "escola": 0.55}
MURO_H = {"casa": 2.0, "casa_abandonada": 2.0, "comercio_pequeno": 3.0,
          "predio_residencial": 3.0, "cortico": 3.0, "galpao_ativo": 5.0,
          "galpao_abandonado": 5.0, "igreja": 5.0, "escola": 3.0}
PALETA = {
    "casa": ["tijolo_palha", "reboco_salvia"],
    "comercio_pequeno": ["reboco_branco", "azulejo"],
    "predio_residencial": ["concreto_aparente", "tijolo_vintage"],
    "galpao_ativo": ["zinco", "fibrocimento"],
    "igreja": ["reboco_creme", "pedra_calcaria"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--malha", default=os.path.join(ROOT, "data", "citygen_spike", "mapa-city.json"))
    ap.add_argument("--lotes-tile", default=os.path.join(
        ROOT, "temp_assets", "novo_level_lotes", "tile_1450_4100", "lotes_tile.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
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
    inv = json.load(open(a.lotes_tile, encoding="utf-8"))["lotes"]
    inv_by_id = {r["id"]: r for r in inv}
    segs = []
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                if ls.intersects(rect.buffer(20)):
                    segs.append(ls)
    tree_s = STRtree(segs) if segs else None

    construcoes = []
    pulados = []
    for l in m["lotes"]:
        rec = inv_by_id.get(l.get("id"))
        if rec is None:
            continue
        tipo = l.get("tipo_lote", "?")
        if tipo in ("parque", "zona_de_mata"):
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "sem construcao (verde)"})
            continue
        if rec.get("invalido"):
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "lote invalido no candidato"})
            continue
        _fr = rec.get("frente_m")
        if _fr is None or _fr > 12.0:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "sem frente a <=12 m"})
            continue
        lot = Polygon(l["poligono"]).buffer(0)
        if lot.geom_type != "Polygon" or lot.area < 60:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "lote pequeno/degenerado"})
            continue
        erod = lot.buffer(-1.5)
        if erod.is_empty or erod.area < 20:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "erodido vazio"})
            continue
        # frente: ponto da rua mais perto do lote
        front_pt = None
        if tree_s is not None:
            _cands = [int(ti) for ti in tree_s.query(lot.buffer(15.0))]
            if _cands:
                _bi = min(_cands, key=lambda ti: lot.distance(segs[ti]))
                front_pt = nearest_points(lot, segs[_bi])[0]
        cen = lot.centroid
        if front_pt is None:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "sem rua proxima"})
            continue
        din = (cen.x - front_pt.x, cen.y - front_pt.y)
        nd = math.hypot(*din) or 1.0
        din = (din[0] / nd, din[1] / nd)
        base = (front_pt.x + din[0] * 4.0, front_pt.y + din[1] * 4.0)
        perp = (-din[1], din[0])
        half = Polygon([(base[0] + perp[0] * 500, base[1] + perp[1] * 500),
                        (base[0] - perp[0] * 500, base[1] - perp[1] * 500),
                        (base[0] - perp[0] * 500 + din[0] * 500, base[1] - perp[1] * 500 + din[1] * 500),
                        (base[0] + perp[0] * 500 + din[0] * 500, base[1] + perp[1] * 500 + din[1] * 500)])
        foot0 = erod.intersection(half)
        if foot0.geom_type == "MultiPolygon":
            foot0 = max(foot0.geoms, key=lambda g: g.area)
        if foot0.is_empty or foot0.area < 15:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "sem area apos recuo de frente"})
            continue
        alvo = COBERTURA.get(tipo, 0.45) * lot.area
        escala = math.sqrt(min(alvo, foot0.area * 0.98) / foot0.area) if foot0.area > 0 else 1.0
        cenf = foot0.centroid
        foot = affinity.scale(foot0, xfact=escala, yfact=escala, origin=(cenf.x, cenf.y))
        foot = foot.intersection(erod).intersection(half)
        if foot.geom_type == "MultiPolygon":
            foot = max(foot.geoms, key=lambda g: g.area)
        if foot.is_empty or foot.area < 10:
            pulados.append({"id": l.get("id"), "tipo": tipo, "motivo": "footprint degenerado"})
            continue
        if tipo == "predio_residencial":
            pav = int(min(8, max(2, lot.area // 300)))
        elif tipo == "casa":
            pav = 1 + (int(l.get("id", 0)) % 2)
        else:
            pav = 1
        paleta = PALETA.get(tipo, ["reboco_padrao", "tijolo_padrao"])
        mat1 = paleta[int(l.get("id", 0)) % len(paleta)]
        mat2 = paleta[(int(l.get("id", 0)) + 1) % len(paleta)]
        muro_h = MURO_H.get(tipo, 2.0)
        parede = lot.boundary.difference(Point(front_pt.x, front_pt.y).buffer(2.0))
        muro_linhas = []
        for g in (list(parede.geoms) if hasattr(parede, "geoms") else [parede]):
            if g.geom_type == "LineString" and g.length > 0.5:
                muro_linhas.append([[round(float(x), 2), round(float(y), 2)] for x, y in g.coords])
        construcoes.append({
            "lote_id": l.get("id"), "tipo": tipo, "pavimentos": pav,
            "z_base_m": round(grid_h(cenf.x, cenf.y), 3),
            "footprint": [[round(float(x), 2), round(float(y), 2)] for x, y in foot.exterior.coords],
            "area_footprint_m2": round(float(foot.area), 1),
            "cobertura_pct": round(100.0 * foot.area / lot.area, 1),
            "contido_pct": round(100.0 * foot.intersection(lot).area / foot.area, 2) if foot.area else 0.0,
            "muro_altura_m": muro_h, "muro": muro_linhas,
            "materiais_parede": [mat1, mat2],
            "rua_frente": l.get("rua"), "bairro": l.get("bairro"),
        })
    stats = {
        "construcoes": len(construcoes),
        "pulados": len(pulados),
        "pulados_detalhe": pulados,
        "contencao_min_pct": round(min((c["contido_pct"] for c in construcoes), default=100.0), 2),
        "cobertura_media_pct": round(float(np.mean([c["cobertura_pct"] for c in construcoes])), 1) if construcoes else 0.0,
        "por_tipo": {},
    }
    from collections import Counter
    stats["por_tipo"] = dict(Counter(c["tipo"] for c in construcoes))
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_construcoes", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size},
               "construcoes": construcoes, "pulados": pulados, "stats": stats},
              open(os.path.join(odir, "construcoes_tile.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for l in m["lotes"]:
        p = Polygon(l["poligono"]).buffer(0)
        if p.geom_type == "Polygon" and p.intersects(rect):
            dr.polygon([XY(x, y) for x, y in p.exterior.coords], fill=(215, 218, 208), outline=(170, 175, 165))
    for r in m.get("ruas", []):
        for tr in r.get("trechos", []):
            if len(tr) >= 2:
                ls = LineString([(float(p[0]), float(p[1])) for p in tr])
                if ls.intersects(rect):
                    dr.line([XY(x, y) for x, y in ls.coords], fill=(60, 60, 200), width=2)
    for c in construcoes:
        fill = (240, 200, 120) if c["pavimentos"] == 1 else ((230, 150, 90) if c["pavimentos"] == 2 else (200, 90, 70))
        dr.polygon([XY(p[0], p[1]) for p in c["footprint"]], fill=fill, outline=(60, 40, 20))
        for linha in c["muro"]:
            if len(linha) >= 2:
                dr.line([XY(p[0], p[1]) for p in linha], fill=(110, 80, 50), width=2)
    dr.rectangle([8, S - 92, 680, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), "CONSTRUCOES do tile: footprint por pavimentos (claro=1, medio=2, escuro=3+) marrom=muro", fill=(30, 30, 30))
    dr.text((16, S - 64), f"construcoes={len(construcoes)} pulados={len(pulados)} contencao_min={stats['contencao_min_pct']}%", fill=(30, 30, 30))
    dr.text((16, S - 44), f"cobertura media {stats['cobertura_media_pct']}% | planta GF3 detalhada/GLB = fusao 1.12", fill=(30, 30, 30))
    dr.text((16, S - 24), "recuo 4m da frente + 1,5m laterais; muro sem vao de portao na frente", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
