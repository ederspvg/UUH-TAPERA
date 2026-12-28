#!/usr/bin/env python3
"""Prep (sistema, c/ shapely) p/ o builder Blender do tile (UPD-297).

Simplifica footprints (0,20 m) e muros (0,15 m), recorta muros pelo asfalto
1.4 (mesma regra da colisao 1.13) e salva anéis/segmentos prontos em
build_data.json — o Blender (py3.13, sem shapely) so monta malha/exporta.
Uso: python tools/gen_tile_build_data.py [--origin 1450 4100]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import triangulate, unary_union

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
        # UPD-304: telhado inclinado (quadril) triangulado no prep — o plano
        # chapado do pack lia como caixa; z por vertice = distancia ao segmento
        # de cumieira (eixo do retangulo minimo), encontra o beiral sem vao.
        telhado_tri = []
        if c["tipo"] not in ("predio_residencial", "galpao_ativo", "galpao_abandonado"):
            _simp_t = simp
            _mrr_t = _simp_t.minimum_rotated_rectangle
            _mc_t = list(_mrr_t.exterior.coords)
            _edges_t = [(_mc_t[i], _mc_t[i + 1]) for i in range(len(_mc_t) - 1)]
            (_ea_t, _eb_t) = max(_edges_t, key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
            _ux_t, _uy_t = _eb_t[0] - _ea_t[0], _eb_t[1] - _ea_t[1]
            _lu_t = math.hypot(_ux_t, _uy_t) or 1.0
            _ux_t, _uy_t = _ux_t / _lu_t, _uy_t / _lu_t
            _vx_t, _vy_t = -_uy_t, _ux_t
            _ring_t = [(float(x), float(y)) for x, y in _simp_t.exterior.coords]
            _us_t = [_x * _ux_t + _y * _uy_t for _x, _y in _ring_t]
            _vs_t = [_x * _vx_t + _y * _vy_t for _x, _y in _ring_t]
            _umin_t, _umax_t = min(_us_t), max(_us_t)
            _vmin_t, _vmax_t = min(_vs_t), max(_vs_t)
            _larg_t = max(_vmax_t - _vmin_t, 0.1)
            _comp_t = max(_umax_t - _umin_t, 0.1)
            _umid_t = (_umin_t + _umax_t) / 2
            _vmid_t = (_vmin_t + _vmax_t) / 2
            _half_ridge_t = max(0.2, (_comp_t - _larg_t) / 2)
            _ra_t = (_umid_t * _ux_t + _vmid_t * _vx_t - _ux_t * _half_ridge_t,
                     _umid_t * _uy_t + _vmid_t * _vy_t - _uy_t * _half_ridge_t)
            _rb_t = (_umid_t * _ux_t + _vmid_t * _vx_t + _ux_t * _half_ridge_t,
                     _umid_t * _uy_t + _vmid_t * _vy_t + _uy_t * _half_ridge_t)
            _rise_t = min(2.4, max(0.8, (_larg_t / 2) * 0.53))
            if c["tipo"] == "igreja":
                _rise_t *= 1.4
            _eave_t = zb + PE.get(c["tipo"], 2.8) * int(c["pavimentos"]) + 0.02
            _mat_t = "telha_zinco" if c["tipo"] in ("galpao_ativo", "galpao_abandonado") else "telha_barro"

            def _z_telhado_t(_x, _y):
                _dx, _dy = _rb_t[0] - _ra_t[0], _rb_t[1] - _ra_t[1]
                _L2 = _dx * _dx + _dy * _dy
                _tt = 0.0 if _L2 < 1e-12 else max(0.0, min(1.0, ((_x - _ra_t[0]) * _dx + (_y - _ra_t[1]) * _dy) / _L2))
                _px, _py = _ra_t[0] + _tt * _dx, _ra_t[1] + _tt * _dy
                _d = math.hypot(_x - _px, _y - _py)
                return _eave_t + _rise_t * max(0.0, 1.0 - _d / (_larg_t / 2))

            for _tri_t in triangulate(_simp_t):
                _cl_t = _tri_t.intersection(_simp_t)
                for _tt2_t in (list(_cl_t.geoms) if hasattr(_cl_t, "geoms") else [_cl_t]):
                    if _tt2_t.geom_type != "Polygon" or _tt2_t.area < 1e-6:
                        continue
                    _verts_t = [[round(float(_vx), 2), round(float(_vy), 2),
                                 round(_z_telhado_t(float(_vx), float(_vy)), 3)]
                                for _vx, _vy in list(_tt2_t.exterior.coords)[:3]]
                    telhado_tri.append({"material": _mat_t, "tri": _verts_t})
        out_cons.append({
            "telhado_tri": telhado_tri,
            "lote_id": c["lote_id"], "tipo": c["tipo"],
            "mat_parede": "parede_" + c["materiais_parede"][0],
            "mat_telhado": "telha_zinco" if c["tipo"] in ("galpao_ativo", "galpao_abandonado") else "telha_barro",
            "altura_m": PE.get(c["tipo"], 2.8) * int(c["pavimentos"]),
            "z_base_m": round(zb, 3), "ring": ring,
            "muro_altura_m": c["muro_altura_m"], "muro_segs": muros,
        })
    # UPD-301: bandas RECORTADAS pelos discos de juncao e pelo retangulo do
    # tile (trianguladas no prep, z interpolado na borda original da faixa) —
    # faixa nao desenha mais por cima da peca da juncao nem fora do tile.
    _dr_b = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_ruas",
                                        "tile_1450_4100", "ruas_tile.json"), encoding="utf-8"))
    _dj_b = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_juncoes",
                                        "tile_1450_4100", "juncoes_tile.json"), encoding="utf-8"))
    _discs_b = [Point(float(j["centro"][0]), float(j["centro"][1])).buffer(float(j["raio_m"]))
                for j in _dj_b["juncoes"]]
    _rect_b = box(ox, oy, ox + float(n), oy + float(n))

    def _z_na_borda(pts_ring, x, y):
        # UPD-301b: mistura ponderada pelas DUAS bordas do strip (externa =
        # metade inicial dos pts, interna = metade final invertida). O vizinho
        # unico alternava o z ao longo do arco do disco e serilhava a faixa.
        def _nearest(edge):
            best_d = None; best_p = None; best_z = 0.0
            for i in range(len(edge) - 1):
                ax, ay, az = edge[i]
                bx, by, bz = edge[i + 1]
                dx, dy = bx - ax, by - ay
                L2 = dx * dx + dy * dy
                t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
                px, py = ax + t * dx, ay + t * dy
                d = (x - px) ** 2 + (y - py) ** 2
                if best_d is None or d < best_d:
                    best_d = d; best_p = (px, py); best_z = az + t * (bz - az)
            return best_d, best_z

        half_b = len(pts_ring) // 2
        d_o, z_o = _nearest(pts_ring[:half_b])
        d_i, z_i = _nearest(pts_ring[half_b:][::-1])
        if d_o is None:
            return z_i or 0.0
        if d_i is None:
            return z_o
        so, si = math.sqrt(d_o), math.sqrt(d_i)
        if so + si < 1e-9:
            return (z_o + z_i) / 2
        return z_i * (so / (so + si)) + z_o * (si / (so + si))

    bandas_tri = []
    for _ri_b, _rua_b in enumerate(_dr_b["ruas"]):
        for _bi_b, _bd_b in enumerate(_rua_b["bandas"]):
            _pts_b = [(float(p[0]), float(p[1]), float(p[2])) for p in _bd_b["pts"]]
            if len(_pts_b) < 4:
                continue
            _poly_b = Polygon([(p[0], p[1]) for p in _pts_b]).buffer(0)
            if not any(_poly_b.intersects(_d_b) for _d_b in _discs_b):
                continue  # longe de juncao: builder usa o strip liso original
            for _g_b in (list(_poly_b.geoms) if hasattr(_poly_b, "geoms") else [_poly_b]):
                _rest_b = _g_b
                for _disc_b in _discs_b:
                    if _rest_b.intersects(_disc_b):
                        _rest_b = _rest_b.difference(_disc_b)
                _rest_b = _rest_b.intersection(_rect_b)
                for _part_b in (list(_rest_b.geoms) if hasattr(_rest_b, "geoms") else [_rest_b]):
                    if _part_b.geom_type != "Polygon" or _part_b.area < 0.05:
                        continue
                    for _tri_b in triangulate(_part_b):
                        _cl_b = _tri_b.intersection(_part_b)
                        for _t_b in (list(_cl_b.geoms) if hasattr(_cl_b, "geoms") else [_cl_b]):
                            if _t_b.geom_type != "Polygon" or _t_b.area < 1e-6:
                                continue
                            _ring_t = list(_t_b.exterior.coords)[:3]
                            _verts_t = [[round(float(_vx), 2), round(float(_vy), 2),
                                         round(_z_na_borda(_pts_b, float(_vx), float(_vy)), 3)]
                                        for _vx, _vy in _ring_t]
                            bandas_tri.append({"material": _bd_b["material"], "tri": _verts_t,
                                               "banda_id": [_ri_b, _bi_b]})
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
        # UPD-301: bueiro sobre o asfalto tambem sai (lugar dele e a sarjeta;
        # o circulo do Mestre era bueiro no meio da pista)
        if any(g.contains(Point(_x, _y)) for g in asf):
            _spots_fora.append({"tipo": _s["tipo"], "motivo": "sobre asfalto"})
            continue
        _spots_ok.append(_s)
    # UPD-303: mascara de rebaixamento do terreno sob as ruas (1 m): o builder
    # subtrai 0,12 m nas celulas dentro das bandas — terreno nunca fura a
    # secao da rua (foto 2 do Mestre), mesmo com interpolacao diferente.
    _street_u = unary_union([Polygon([(float(p[0]), float(p[1])) for p in _bd2["pts"]]).buffer(0)
                             for _rua2 in _dr_b["ruas"] for _bd2 in _rua2["bandas"]])
    _off = np.zeros((n, n), dtype=np.float32)
    if not _street_u.is_empty:
        _xs_o = ox + (np.arange(n) + 0.5)
        _ys_o = oy + (np.arange(n) + 0.5)
        _XX_o, _YY_o = np.meshgrid(_xs_o, _ys_o)
        from shapely import contains_xy as _contains_o
        _off[_contains_o(_street_u, _XX_o, _YY_o)] = -0.12

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_tile", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    np.save(os.path.join(odir, "terrain_offset.npy"), _off)
    json.dump({"construcoes": out_cons, "spots": _spots_ok, "spots_filtrados": _spots_fora,
               "bandas_tri": bandas_tri},
              open(os.path.join(odir, "build_data.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    print(f"build_data: {len(out_cons)} construcoes, bandas_tri={len(bandas_tri)}, "
          f"spots {len(_spots_ok)} ok / {len(_spots_fora)} filtrados -> {odir}/build_data.json")


if __name__ == "__main__":
    main()
