#!/usr/bin/env python3
"""Prep (sistema, c/ shapely) p/ o builder Blender do tile (UPD-297).

Simplifica footprints (0,20 m) e muros (0,15 m), recorta muros pelo asfalto
1.4 (mesma regra da colisao 1.13) e salva anéis/segmentos prontos em
build_data.json — o Blender (py3.13, sem shapely) so monta malha/exporta.
Uso: python tools/gen_tile_build_data.py [--origin 1450 4100]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PE = {"casa": 2.8, "casa_abandonada": 2.8, "predio_residencial": 2.8,
      "comercio_pequeno": 3.2, "galpao_ativo": 4.0, "galpao_abandonado": 4.0, "igreja": 4.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin
    grid = np.load(os.path.join(ROOT, "temp_assets", "novo_level_altura",
                                "tile_1450_4100", "height_grid.npy")).astype(np.float64)
    n = grid.shape[0]

    def grid_h(x, y):
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    dr = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_ruas",
                                     "tile_1450_4100", "ruas_tile.json"), encoding="utf-8"))
    asf = []
    for r in dr["ruas"]:
        for bd in r["bandas"]:
            if bd["material"] == "asfalto":
                p = Polygon([(float(q[0]), float(q[1])) for q in bd["pts"]]).buffer(0)
                asf.extend(g for g in (list(p.geoms) if hasattr(p, "geoms") else [p])
                           if g.geom_type == "Polygon" and g.area > 1)

    def sem_pista(ls):
        resto = ls
        for g in asf:
            resto = resto.difference(g)
            if resto.is_empty:
                break
        return resto

    dc = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_construcoes",
                                     "tile_1450_4100", "construcoes_tile.json"), encoding="utf-8"))
    out_cons = []
    for c in dc["construcoes"]:
        fp = Polygon(c["footprint"]).buffer(0)
        if fp.geom_type == "MultiPolygon":
            fp = max(fp.geoms, key=lambda g: g.area)
        simp = fp.simplify(0.20, preserve_topology=True)
        if simp.geom_type == "MultiPolygon":
            simp = max(simp.geoms, key=lambda g: g.area)
        ring = [[round(float(x), 2), round(float(y), 2)] for x, y in list(simp.exterior.coords)[:-1]]
        zb = grid_h(simp.centroid.x, simp.centroid.y)
        muros = []
        for linha in c.get("muro", []):
            if len(linha) < 2:
                continue
            seg = LineString([(float(x), float(y)) for x, y in linha]).simplify(0.15)
            for p0, p1 in zip(list(seg.coords), list(seg.coords)[1:]):
                resto = sem_pista(LineString([p0, p1]))
                for sub in (list(resto.geoms) if hasattr(resto, "geoms") else [resto]):
                    sp = list(sub.coords)
                    for q0, q1 in zip(sp, sp[1:]):
                        if math.hypot(q1[0] - q0[0], q1[1] - q0[1]) >= 0.5:
                            muros.append([[round(float(q0[0]), 2), round(float(q0[1]), 2)],
                                          [round(float(q1[0]), 2), round(float(q1[1]), 2)]])
        out_cons.append({
            "lote_id": c["lote_id"], "tipo": c["tipo"],
            "mat_parede": "parede_" + c["materiais_parede"][0],
            "mat_telhado": "telha_zinco" if c["tipo"] in ("galpao_ativo", "galpao_abandonado") else "telha_barro",
            "altura_m": PE.get(c["tipo"], 2.8) * int(c["pavimentos"]),
            "z_base_m": round(zb, 3), "ring": ring,
            "muro_altura_m": c["muro_altura_m"], "muro_segs": muros,
        })
    # UPD-300: spots solidos sobre o asfalto (ou fora do tile) NAO entram no
    # pack — planter/arvore/poste na pista era o defeito circulado pelo Mestre.
    # Bueiro fica (grade flush na sarjeta por regra). Filtro na fonte (prep).
    _ds = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_spots",
                                      "tile_1450_4100", "spots_tile.json"), encoding="utf-8"))
    _spots_ok = []
    _spots_fora = []
    for _s in _ds["spots"]:
        _x, _y = float(_s["xy"][0]), float(_s["xy"][1])
        if not (ox <= _x <= ox + float(n) and oy <= _y <= oy + float(n)):
            _spots_fora.append({"tipo": _s["tipo"], "motivo": "fora do tile"})
            continue
        if _s["tipo"] != "bueiro" and any(g.contains(Point(_x, _y)) for g in asf):
            _spots_fora.append({"tipo": _s["tipo"], "motivo": "sobre asfalto"})
            continue
        _spots_ok.append(_s)
    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_tile", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"construcoes": out_cons, "spots": _spots_ok, "spots_filtrados": _spots_fora},
              open(os.path.join(odir, "build_data.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print(f"build_data: {len(out_cons)} construcoes, spots {len(_spots_ok)} ok / "
          f"{len(_spots_fora)} filtrados -> {odir}/build_data.json")


if __name__ == "__main__":
    main()
