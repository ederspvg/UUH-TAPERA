#!/usr/bin/env python3
"""Etapa 1.3 (UPD-286): campo de altura urbano unico do tile piloto sobre a
malha NOVA (candidato do citygen refeito, UPD-285).

- DEM: data/terrain_tapera_altura.npy (500x500 a 10 m, linha=y) suavizado.
- Plataforma por face (quarteirao): max(mediana, P75) do DEM na face,
  suavizada 2x entre faces vizinhas (raio 30 m).
- Rua: IDW das plataformas vizinhas - 0,25 m (20-30 cm abaixo, na media).
- Fora da malha: DEM suavizado (talude natural).
Saida: height_grid.npy (1 m) + stats.json + preview.png + perfis.png
Uso: python tools/gen_tile_altura.py [--malha mapa-city.json] [--origin 1450 4100] [--size 250]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
from shapely import contains_xy
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEM_P = os.path.join(ROOT, "data", "terrain_tapera_altura.npy")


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

    dem = np.load(DEM_P).astype(np.float64)
    dem_s = ndimage.gaussian_filter(dem, 1.0)
    cell = 5000.0 / dem.shape[1]

    def dem_h(x, y):
        fx = min(max(x / cell - 0.5, 0.0), dem.shape[1] - 1.001)
        fy = min(max(y / cell - 0.5, 0.0), dem.shape[0] - 1.001)
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        v00 = dem_s[iy, ix]; v10 = dem_s[iy, ix + 1]
        v01 = dem_s[iy + 1, ix]; v11 = dem_s[iy + 1, ix + 1]
        return float((v00 * (1 - tx) + v10 * tx) * (1 - ty) + (v01 * (1 - tx) + v11 * tx) * ty)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d

    segs = []  # (LineString, meia-largura)
    for r in m.get("ruas", []):
        nome = r.get("nome", "")
        hw = 11.0 if nome.startswith("Avenida") else (4.0 if nome.startswith("Travessa") else 6.0)
        for tr in r.get("trechos", []):
            if len(tr) < 2:
                continue
            ls = LineString([(float(p[0]), float(p[1])) for p in tr])
            inter = ls.intersection(rect.buffer(40))
            if inter.is_empty:
                continue
            for g in (list(inter.geoms) if hasattr(inter, "geoms") else [inter]):
                if g.geom_type == "LineString" and g.length > 1.0:
                    segs.append((g, hw))
    uni = unary_union([s for s, _ in segs]) if segs else Polygon()
    faces = []
    for f in polygonize(uni):
        fc = f.intersection(rect)  # UPD-286b: face da borda entra recortada
        for g in (list(fc.geoms) if hasattr(fc, "geoms") else [fc]):
            if g.geom_type == "Polygon" and g.area > 80:
                faces.append(g)
    print(f"[1.3] tile {ox:.0f},{oy:.0f} segmentos={len(segs)} faces={len(faces)}")

    # plataforma por face a partir do DEM (amostragem 5 m)
    plat0 = []
    for f in faces:
        mnx, mny, mxx, mxy = f.bounds
        xs = np.arange(mnx + 2.5, mxx, 5.0)
        ys = np.arange(mny + 2.5, mxy, 5.0)
        if len(xs) == 0 or len(ys) == 0:
            plat0.append(dem_h(f.centroid.x, f.centroid.y))
            continue
        XX, YY = np.meshgrid(xs, ys)
        inside = contains_xy(f, XX, YY)
        vals = np.array([dem_h(float(X), float(Y)) for X, Y in zip(XX[inside], YY[inside])])
        if len(vals) < 3:
            vals = np.array([dem_h(f.centroid.x, f.centroid.y)])
        plat0.append(float(max(np.median(vals), np.percentile(vals, 75))))
    plat = list(plat0)
    cents = [f.centroid for f in faces]
    # vizinhas = poligonos a <25 m (rua entre elas); suaviza 4x p/ degrau pequeno
    _nb_lists = []
    for i, f in enumerate(faces):
        _nb_lists.append([j for j in range(len(faces)) if j != i and f.distance(faces[j]) < 25.0])
    for _ in range(4):
        new = []
        for i in range(len(faces)):
            nb = [plat[j] for j in _nb_lists[i]]
            new.append(0.5 * plat0[i] + 0.5 * float(np.mean(nb)) if nb else plat0[i])
        plat = new

    # grade 1 m
    n = int(size)
    xs = ox + np.arange(n) + 0.5
    ys = oy + np.arange(n) + 0.5
    XX, YY = np.meshgrid(xs, ys)
    grid = np.zeros((n, n))
    dem_grid = np.vectorize(dem_h)(XX, YY)
    grid[:, :] = dem_grid
    in_face = np.zeros((n, n), dtype=bool)
    face_id_grid = np.full((n, n), -1, dtype=np.int32)
    for i, f in enumerate(faces):
        inside = contains_xy(f, XX, YY)
        grid[inside] = plat[i]
        in_face |= inside
        face_id_grid[inside] = i
    # transicao face->DEM (UPD-286c): fora da face, mistura plataforma da face
    # mais próxima (EDT) ate 15 m plenas, zera a 60 m (talude suave, sem penhasco)
    if faces:
        _dist_f, _ind_f = ndimage.distance_transform_edt(~in_face, return_indices=True)
        _near_id = face_id_grid[_ind_f[0], _ind_f[1]]
        _near_plat = np.where(_near_id >= 0, np.array(plat)[np.maximum(_near_id, 0)], dem_grid)
        _alpha = np.clip(1.0 - (_dist_f - 15.0) / 45.0, 0.0, 1.0)
        _blend = _alpha * _near_plat + (1.0 - _alpha) * dem_grid
        grid = np.where(in_face, grid, _blend)

    seg_lines = [s for s, _ in segs]
    seg_hw = [hw0 for _, hw0 in segs]
    tree_s = STRtree(seg_lines) if seg_lines else None
    tree_f = STRtree(faces) if faces else None

    def street_h(x, y):
        """Altura da rua no ponto: media ponderada das plataformas ADJACENTES
        (poligonos a <=25 m) -0,25, travada em [menor-0,35, menor-0,18];
        sem face a <=25 m, IDW ate 60 m sem trava; longe disso, None (DEM)."""
        if tree_f is None:
            return None
        pt = Point(x, y)
        cand = [int(ti) for ti in tree_f.query(pt.buffer(25.0))]
        if cand:
            ds = np.array([faces[j].distance(pt) for j in cand])
            ps = np.array([plat[j] for j in cand])
            w = 1.0 / (ds + 2.0) ** 2
            h = float(np.sum(w * ps) / np.sum(w)) - 0.25
            pmin = float(ps.min())
            return float(min(max(h, pmin - 0.35), pmin - 0.18)), pmin
        cand = [int(ti) for ti in tree_f.query(pt.buffer(60.0))]
        if not cand:
            return None
        ds = np.array([faces[j].distance(pt) for j in cand])
        ps = np.array([plat[j] for j in cand])
        w = 1.0 / (ds + 3.0) ** 2
        h = float(np.sum(w * ps) / np.sum(w)) - 0.25
        return h, float(ps.min())

    def street_h_val(x, y):
        r = street_h(x, y)
        return r[0] if r else dem_h(x, y)

    diffs = []
    _street_caps = []
    ys_idx, xs_idx = np.where(~in_face)
    for iy, ix in zip(ys_idx.tolist(), xs_idx.tolist()):
        x, y = float(xs[ix]), float(ys[iy])
        pt = Point(x, y)
        hw_here = None
        if tree_s is not None:
            for ti in tree_s.query(pt.buffer(11.0)):
                ti = int(ti)
                if seg_lines[ti].distance(pt) <= seg_hw[ti]:
                    hw_here = True
                    break
        if hw_here is None:
            continue
        r = street_h(x, y)
        if r is None:
            continue
        h_street, pmin = r
        _street_caps.append((iy, ix, pmin))
        grid[iy, ix] = h_street
    # suaviza a grade (transicoes) e re-trava a rua logo abaixo da menor plataforma
    grid = ndimage.gaussian_filter(grid, 1.0)
    diffs = []
    for iy, ix, pmin in _street_caps:
        if grid[iy, ix] > pmin - 0.15:
            grid[iy, ix] = pmin - 0.15
        diffs.append(pmin - float(grid[iy, ix]))

    def grid_h(x, y):
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    slopes = []
    for s in seg_lines:
        L = s.length
        if L < 10:
            continue
        steps = max(2, int(L // 5))
        hs = []
        for k in range(steps + 1):
            pt = s.interpolate(k / steps, normalized=True)
            hs.append(street_h_val(pt.x, pt.y))
        # suaviza (janela 3) — grade e da superficie de rolamento, nao do degrau do meio-fio
        hs_sm = []
        for k in range(len(hs)):
            lo = max(0, k - 1); hi = min(len(hs), k + 2)
            hs_sm.append(float(np.mean(hs[lo:hi])))
        dist = L / steps
        for _ha, _hb in zip(hs_sm, hs_sm[1:]):
            if dist > 0:
                slopes.append(abs(_hb - _ha) / dist * 100.0)
    slopes = np.array(slopes) if slopes else np.array([0.0])
    stats = {
        "tile": {"origem": [ox, oy], "tamanho": size, "celula_m": 1.0},
        "faces": len(faces),
        "plataformas_m": [round(float(p), 2) for p in plat],
        "rua_abaixo_plataforma_m": {
            "media": round(float(np.mean(diffs)), 3) if diffs else None,
            "min": round(float(np.min(diffs)), 3) if diffs else None,
            "max": round(float(np.max(diffs)), 3) if diffs else None,
            "amostras": len(diffs)},
        "grade_rua_pct": {"p95": round(float(np.percentile(slopes, 95)), 2),
                          "max": round(float(slopes.max()), 2)},
        "cotas_borda_m": {"min": round(float(min(grid[0].min(), grid[-1].min(), grid[:, 0].min(), grid[:, -1].min())), 2),
                          "max": round(float(max(grid[0].max(), grid[-1].max(), grid[:, 0].max(), grid[:, -1].max())), 2)},
        "dem_fonte": "data/terrain_tapera_altura.npy (linha=y; altitude_m dos lotes e normalizado 0-255, nao usado)",
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_altura", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    np.save(os.path.join(odir, "height_grid.npy"), grid.astype(np.float32))
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # preview: altura em rampa + ruas azuis + faces verdes
    from PIL import Image, ImageDraw
    S = 1000
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img)
    lo, hi = float(grid.min()), float(grid.max())
    _t = (grid - lo) / max(hi - lo, 1e-6)
    _stops = [(0.0, (86, 128, 84)), (0.5, (196, 196, 140)), (1.0, (178, 124, 84))]
    _rgb = np.zeros(grid.shape + (3,), dtype=np.uint8)
    for _c in range(3):
        _rgb[:, :, _c] = np.interp(_t, [_s[0] for _s in _stops], [_s[1][_c] for _s in _stops]).astype(np.uint8)
    gim = Image.fromarray(_rgb, mode="RGB").resize((S, S), Image.NEAREST)
    img.paste(gim, (0, 0))
    dr = ImageDraw.Draw(img, "RGBA")

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    for (s, hw) in segs:
        dr.line([XY(x, y) for x, y in s.coords], fill=(50, 50, 220), width=2)
    for f in faces:
        dr.polygon([XY(x, y) for x, y in f.exterior.coords], outline=(30, 160, 60), width=2)
    dr.rectangle([8, S - 92, 640, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 84), f"ALTURA do tile (cinza: {lo:.1f}-{hi:.1f} m) | AZUL rua | VERDE plataforma(face)", fill=(30, 30, 30))
    dr.text((16, S - 64), f"rua abaixo da plataforma: media {stats['rua_abaixo_plataforma_m']['media']} m", fill=(30, 30, 30))
    dr.text((16, S - 44), f"grade p95 {stats['grade_rua_pct']['p95']}% max {stats['grade_rua_pct']['max']}%", fill=(30, 30, 30))
    dr.text((16, S - 24), "plataforma = face nivelada p/ cima (max mediana/P75 DEM), rua -0,25 m (IDW)", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview.png"))

    # perfis EW/NS pelo centro
    prof = Image.new("RGB", (900, 360), (255, 255, 255))
    pd = ImageDraw.Draw(prof)
    def plot(vals, y0, cor, rot):
        vmin, vmax = float(min(vals)), float(max(vals))
        rng = max(vmax - vmin, 1.0)
        pts = []
        for i, v in enumerate(vals):
            px = 40 + i * (820 / max(len(vals) - 1, 1))
            py = y0 + 110 - (v - vmin) / rng * 100
            pts.append((px, py))
        pd.line(pts, fill=cor, width=2)
        pd.text((40, y0 - 14), f"{rot}: {vmin:.1f}..{vmax:.1f} m", fill=cor)
    cy = oy + size / 2
    ew = [grid_h(ox + t, cy) for t in np.linspace(0, size, 251)]
    cx = ox + size / 2
    ns = [grid_h(cx, oy + t) for t in np.linspace(0, size, 251)]
    plot(ew, 20, (200, 40, 40), "EW centro")
    plot(ns, 190, (40, 80, 200), "NS centro")
    prof.save(os.path.join(odir, "perfis.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
