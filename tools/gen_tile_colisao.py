#!/usr/bin/env python3
"""Etapa 1.13 (UPD-296): COLISAO desde a fonte do tile piloto.

Terreno = a MESMA grade 1.3 (height_grid.npy) usada em 1.11/1.4-1.8.
Paredes = caixas ORIENTADAS por segmento do footprint simplificado (interior
livre). Muros = caixas orientadas por segmento da divisa (1.11). Spots solidos
(poste/arvore/banco/planter) = caixas no proprio spot; bueiro EXCLUIDO (grade
flush no piso, sem obstaculo). Nada de AABB reconstruida depois: cada caixa
nasce do segmento-fonte. O empacotamento em cena (1.14) funde as caixas por
origem em trimesh (1 no por grupo) — contagem de caixas aqui e dado de fonte.
Pe-direito por pavimento (fonte p/ o GLB 1.14 conferir): 2,8 m casa/predio,
3,2 m comercio, 4,0 m galpao/igreja.
Uso: python tools/gen_tile_colisao.py [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
from collections import Counter
import numpy as np
from shapely.geometry import Polygon, LineString, Point
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PE = {"casa": 2.8, "casa_abandonada": 2.8, "predio_residencial": 2.8,
      "comercio_pequeno": 3.2, "galpao_ativo": 4.0, "galpao_abandonado": 4.0, "igreja": 4.0}
ESP_PAREDE, ESP_MURO = 0.30, 0.15
SPOT_COL = {  # tipo: (largura_m, altura_m) — bueiro fica fora de proposito
    "poste_luz": (0.25, 6.0), "poste_energia": (0.30, 9.0),
    "arvore_calcada": (0.40, 3.0), "banco": (1.8, 0.45), "planter": (0.8, 0.6)}


def caixa(origem, ref, p0, p1, esp, zb, alt):
    return {"origem": origem, "ref": ref,
            "p0": [round(float(p0[0]), 2), round(float(p0[1]), 2)],
            "p1": [round(float(p1[0]), 2), round(float(p1[1]), 2)],
            "espessura_m": esp, "z_base_m": round(float(zb), 3),
            "altura_m": round(float(alt), 2)}


def dentro_caixa(cx, pt):
    """Ponto dentro da caixa orientada? (dist. ao segmento + faixa longitudinal)"""
    a = np.array(cx["p0"]); b = np.array(cx["p1"]); p = np.array(pt, float)
    ab = b - a; L = float(ab @ ab)
    if L < 1e-9:
        return False
    t = float((p - a) @ ab / L)
    if t < 0.0 or t > 1.0:
        return False
    proj = a + t * ab
    return float(np.hypot(*(p - proj))) <= cx["espessura_m"] / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--construcoes", default=os.path.join(
        ROOT, "temp_assets", "novo_level_construcoes", "tile_1450_4100", "construcoes_tile.json"))
    ap.add_argument("--spots", default=os.path.join(
        ROOT, "temp_assets", "novo_level_spots", "tile_1450_4100", "spots_tile.json"))
    ap.add_argument("--ruas", default=os.path.join(
        ROOT, "temp_assets", "novo_level_ruas", "tile_1450_4100", "ruas_tile.json"))
    ap.add_argument("--altura", default=os.path.join(
        ROOT, "temp_assets", "novo_level_altura", "tile_1450_4100", "height_grid.npy"))
    ap.add_argument("--origin", nargs=2, type=float, default=[1450, 4100])
    ap.add_argument("--size", type=float, default=250.0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ox, oy = a.origin; size = a.size; n = int(size)
    grid = np.load(a.altura).astype(np.float64)

    def grid_h(x, y):  # MESMA amostragem de gen_tile_construcoes.py (1.11)
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    dc = json.load(open(a.construcoes, encoding="utf-8"))

    # banda de asfalto do tile (1.4): muro NAO pode estar na pista — recorte na
    # fonte (divisas dos lotes 7989/7992/9280/9281 invadem o asfalto do
    # candidato; defeito herdado da malha, declarado no stats).
    dr0 = json.load(open(a.ruas, encoding="utf-8"))
    asf_limpo = []
    for r in dr0["ruas"]:
        for b in r["bandas"]:
            if b["material"] == "asfalto" and len(b["pts"]) >= 4:
                q = Polygon([(float(p[0]), float(p[1])) for p in b["pts"]]).buffer(0)
                asf_limpo.extend(g for g in (list(q.geoms) if hasattr(q, "geoms") else [q])
                                 if g.geom_type == "Polygon")
    recortes_muro = {"segmentos": 0, "lotes": []}

    def sem_pista(seg_ls):
        resto = seg_ls
        for g in asf_limpo:
            resto = resto.difference(g)
            if resto.is_empty:
                break
        return resto

    caixas = []
    diffs_z = []
    probes_parede = [0, 0]   # [dentro, total]
    interiores = [0, 0]      # [livres, centroides dentro do footprint]
    for c in dc["construcoes"]:
        fp = Polygon(c["footprint"]).buffer(0)
        if fp.geom_type == "MultiPolygon":
            fp = max(fp.geoms, key=lambda g: g.area)
        diffs_z.append(abs(grid_h(fp.centroid.x, fp.centroid.y) - c["z_base_m"]))
        alt = PE.get(c["tipo"], 2.8) * int(c["pavimentos"])
        simp = fp.simplify(0.20, preserve_topology=True)
        if simp.geom_type == "MultiPolygon":
            simp = max(simp.geoms, key=lambda g: g.area)
        coords = list(simp.exterior.coords)
        minhas = []
        for p0, p1 in zip(coords, coords[1:]):
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) >= 0.6:
                cx = caixa("parede", c["lote_id"], p0, p1, ESP_PAREDE,
                           grid_h((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2), alt)
                caixas.append(cx); minhas.append(cx)
                mid = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2]
                probes_parede[1] += 1
                probes_parede[0] += 1 if dentro_caixa(cx, mid) else 0
        cen = fp.centroid
        if fp.contains(Point(cen.x, cen.y)):
            interiores[1] += 1
            interiores[0] += 0 if any(dentro_caixa(cx, (cen.x, cen.y)) for cx in minhas) else 1
        for linha in c.get("muro", []):
            if len(linha) < 2:
                continue
            seg = LineString([(float(x), float(y)) for x, y in linha]).simplify(0.15)
            pts = list(seg.coords)
            for p0, p1 in zip(pts, pts[1:]):
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 0.5:
                    continue
                resto = sem_pista(LineString([p0, p1]))
                if resto.length < 0.5:
                    recortes_muro["segmentos"] += 1
                    if c["lote_id"] not in recortes_muro["lotes"]:
                        recortes_muro["lotes"].append(c["lote_id"])
                    continue
                if resto.length < math.hypot(p1[0] - p0[0], p1[1] - p0[1]) - 0.01:
                    recortes_muro["segmentos"] += 1
                    if c["lote_id"] not in recortes_muro["lotes"]:
                        recortes_muro["lotes"].append(c["lote_id"])
                for sub in (list(resto.geoms) if hasattr(resto, "geoms") else [resto]):
                    sp = list(sub.coords)
                    for q0, q1 in zip(sp, sp[1:]):
                        if math.hypot(q1[0] - q0[0], q1[1] - q0[1]) >= 0.5:
                            zb = grid_h((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
                            caixas.append(caixa("muro", c["lote_id"], q0, q1, ESP_MURO,
                                                zb, c["muro_altura_m"]))

    ds = json.load(open(a.spots, encoding="utf-8"))
    spot_excl = Counter()
    for s in ds["spots"]:
        tipo = s["tipo"]
        if tipo not in SPOT_COL:
            spot_excl[tipo] += 1
            continue
        larg, alt = SPOT_COL[tipo]
        x, y = float(s["xy"][0]), float(s["xy"][1])
        yaw = math.radians(float(s.get("yaw_deg", 0.0)))
        dx, dy = math.cos(yaw) * larg / 2, math.sin(yaw) * larg / 2
        caixas.append(caixa("spot_" + tipo, tipo, (x - dx, y - dy), (x + dx, y + dy),
                            larg, float(s["z"]), alt))

    # sonda rua: centro de caixa de parede/muro sobre o asfalto (bandas 1.4)?
    dr = json.load(open(a.ruas, encoding="utf-8"))
    asfalto = []
    for r in dr["ruas"]:
        for b in r["bandas"]:
            if b["material"] == "asfalto" and len(b["pts"]) >= 4:
                asfalto.append(Polygon([(float(p[0]), float(p[1])) for p in b["pts"]]))
    limpas = []
    for p in asfalto:
        q = p.buffer(0)
        limpas.extend(g for g in (list(q.geoms) if hasattr(q, "geoms") else [q])
                      if g.geom_type == "Polygon")
    sobre_asfalto = 0; sondadas = 0
    for cx in caixas:
        if cx["origem"] in ("parede", "muro"):
            sondadas += 1
            mx, my = (cx["p0"][0] + cx["p1"][0]) / 2, (cx["p0"][1] + cx["p1"][1]) / 2
            if any(g.contains(Point(mx, my)) for g in limpas):
                sobre_asfalto += 1

    stats = {
        "caixas_total": len(caixas),
        "por_origem": dict(Counter(c["origem"] for c in caixas)),
        "spots_excluidos": dict(spot_excl),
        "terreno": {"grade": list(grid.shape), "celula_m": 1.0,
                    "mesma_grade_1_3": True,
                    "z_min": round(float(grid.min()), 2), "z_max": round(float(grid.max()), 2)},
        "zbase_construcoes_vs_grade_max_diff_m": round(float(max(diffs_z)), 3) if diffs_z else 0.0,
        "sonda_parede_dentro": f"{probes_parede[0]}/{probes_parede[1]}",
        "interior_livre": f"{interiores[0]}/{interiores[1]} centroides dentro do footprint sem caixa",
        "caixas_sobre_asfalto": f"{sobre_asfalto}/{sondadas} centros de parede/muro",
        "muros_recortados_pelo_asfalto": recortes_muro,
        "nos_se_empacotar_trimesh_por_origem": len(set(c["origem"] for c in caixas)) + 2,
        "nota_nos": "caixas sao dado-fonte; nos de cena dependem do pack trimesh da 1.14",
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_colisao", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"tile": {"origem": [ox, oy], "tamanho": size}, "stats": stats, "caixas": caixas},
              open(os.path.join(odir, "colisao_tile.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    drw = ImageDraw.Draw(img)

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for c in dc["construcoes"]:
        drw.polygon([XY(p[0], p[1]) for p in c["footprint"]], fill=(246, 230, 200))
    cores = {"parede": (200, 40, 40), "muro": (120, 80, 40)}
    for cx in caixas:
        cor = cores.get(cx["origem"], (40, 80, 200))
        w = 2 if cx["origem"] == "parede" else (2 if cx["origem"] == "muro" else 3)
        drw.line([XY(*cx["p0"]), XY(*cx["p1"])], fill=cor, width=w)
    drw.rectangle([8, S - 92, 760, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    drw.text((16, S - 84), "COLISAO da fonte: vermelho=parede marrom=muro azul=spot solido", fill=(30, 30, 30))
    drw.text((16, S - 64), f"caixas={len(caixas)} {stats['por_origem']}", fill=(30, 30, 30))
    drw.text((16, S - 44), f"parede dentro {stats['sonda_parede_dentro']} | interior livre {stats['interior_livre']}", fill=(30, 30, 30))
    drw.text((16, S - 24), f"sobre asfalto {stats['caixas_sobre_asfalto']} | bueiro excluido (flush) | terreno=grade 1.3", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
