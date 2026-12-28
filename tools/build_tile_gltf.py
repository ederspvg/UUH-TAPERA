#!/usr/bin/env python3
"""Etapa 1.14 (UPD-297): GLB do tile piloto desde as fontes 1.3-1.13 (Blender).

Terreno = grade 1.3 amostrada a 2 m; bandas 1.4 como strips 3D; juncoes 1.5
planas em z_no_m; construcoes 1.11: paredes por segmento do footprint
simplificado com altura = pe-direito x pavimentos (2,8/3,2/4,0 — MESMA tabela
da colisao 1.13), telhado plano na cota do topo; muros 1.11 com o mesmo
recorte pelo asfalto da 1.13; spots 1.8 como primitivas (poste=haste+braco+
luminaria, arvore=tronco+copa, banco, planter, bueiro=disco flush).
Um mesh por material (nomes da fusao 1.12). Objetos em coordenadas canonicas
(x leste, y norte, z altitude); o exporter glTF converte p/ Y-up da Godot.
Uso: blender -b --python tools/build_tile_gltf.py -- --origin 1450 4100
       [--out assets/models/novo_level/tile_1450_4100.glb]
"""
import json, math, os, sys
import numpy as np
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PE = {"casa": 2.8, "casa_abandonada": 2.8, "predio_residencial": 2.8,
      "comercio_pequeno": 3.2, "galpao_ativo": 4.0, "galpao_abandonado": 4.0, "igreja": 4.0}
CORES = {
    "terreno": (0.42, 0.50, 0.33, 1), "asfalto": (0.20, 0.21, 0.24, 1),
    "sarjeta": (0.42, 0.47, 0.53, 1), "guia": (0.62, 0.59, 0.53, 1),
    "calcada": (0.70, 0.66, 0.57, 1), "telha_barro": (0.58, 0.33, 0.21, 1),
    "telha_zinco": (0.52, 0.58, 0.64, 1), "muro": (0.52, 0.40, 0.27, 1),
    "parede_tijolo_palha": (0.72, 0.59, 0.39, 1), "parede_reboco_salvia": (0.58, 0.66, 0.56, 1),
    "parede_reboco_branco": (0.83, 0.80, 0.74, 1), "parede_azulejo": (0.46, 0.62, 0.66, 1),
    "parede_concreto_aparente": (0.54, 0.54, 0.52, 1), "parede_tijolo_vintage": (0.64, 0.45, 0.34, 1),
    "parede_pedra_calcaria": (0.69, 0.63, 0.54, 1), "parede_reboco_creme": (0.85, 0.79, 0.65, 1),
    "parede_zinco": (0.52, 0.58, 0.64, 1),
    "poste_metal": (0.16, 0.18, 0.20, 1), "luminaria": (1.0, 0.85, 0.52, 1),
    "tronco": (0.33, 0.25, 0.17, 1), "copa": (0.28, 0.46, 0.20, 1),
    "banco_madeira": (0.45, 0.33, 0.20, 1), "planter": (0.42, 0.38, 0.34, 1),
    "bueiro": (0.12, 0.13, 0.15, 1),
    "vidro": (0.10, 0.14, 0.19, 1), "porta": (0.25, 0.16, 0.10, 1),
}
V, F = {}, {}


def mat(m):
    V.setdefault(m, []); F.setdefault(m, [])


def vi(m, p):
    V.setdefault(m, []); F.setdefault(m, [])
    V[m].append(tuple(float(c) for c in p))
    return len(V[m]) - 1


def tri(m, a, b, c):
    F[m].append((a, b, c))


def quad_up(m, a, b, c, d):
    """Quad a-b-c-d com normal p/ cima (z>0) garantida."""
    ab = np.array(b) - np.array(a); ad = np.array(d) - np.array(a)
    if np.cross(ab, ad)[2] < 0:
        b, d = d, b
    ia, ib, ic, idd = vi(m, a), vi(m, b), vi(m, c), vi(m, d)
    tri(m, ia, ib, ic); tri(m, ia, ic, idd)


def quad_out(m, a, b, c, d):
    ia, ib, ic, idd = vi(m, a), vi(m, b), vi(m, c), vi(m, d)
    tri(m, ia, ib, ic); tri(m, ia, ic, idd)


def prisma_parede(m, p0, p1, esp, b0, b1, t0, t1):
    """Parede/muro como PRISMA com espessura (UPD-301): faces externa/interna
    + topo. Antes era plano unico coplanar — 'folha de papel' sem espessura,
    divergente da caixa de colisao 1.13 (0,30/0,15 m)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * esp / 2, dx / L * esp / 2
    o0 = (p0[0] + nx, p0[1] + ny); o1 = (p1[0] + nx, p1[1] + ny)
    i0 = (p0[0] - nx, p0[1] - ny); i1 = (p1[0] - nx, p1[1] - ny)
    quad_out(m, (o0[0], o0[1], b0), (o1[0], o1[1], b1), (o1[0], o1[1], t1), (o0[0], o0[1], t0))
    quad_out(m, (i1[0], i1[1], b1), (i0[0], i0[1], b0), (i0[0], i0[1], t0), (i1[0], i1[1], t1))
    quad_out(m, (i0[0], i0[1], t0), (i1[0], i1[1], t1), (o1[0], o1[1], t1), (o0[0], o0[1], t0))


def ccw(pts):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s += x1 * y2 - x2 * y1
    return pts if s > 0 else pts[::-1]


def earclip(pts):
    """Triangulacao simples (ear clipping) de poligono simples CCW."""
    idx = list(range(len(pts)))
    tris = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return (cross(a, b, p) >= -1e-9 and cross(b, c, p) >= -1e-9
                and cross(c, a, p) >= -1e-9)

    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        ear = False
        for k in range(len(idx)):
            ia, ib, ic = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[ia], pts[ib], pts[ic]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(inside(pts[j], a, b, c) for j in idx if j not in (ia, ib, ic)):
                continue
            tris.append((ia, ib, ic))
            del idx[k]
            ear = True
            break
        if not ear:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def shoelace(pts):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


TILE_RECT = None  # (minx, miny, maxx, maxy) canonico, definido no main (UPD-300)


def _clip_rect(pts):
    """Sutherland–Hodgman contra o retangulo do tile (nada flutua fora dele)."""
    if TILE_RECT is None:
        return pts
    minx, miny, maxx, maxy = TILE_RECT

    def clip_edge(poly, inside, intersect):
        if not poly:
            return poly
        out = []
        prev = poly[-1]
        prev_in = inside(prev)
        for cur in poly:
            cur_in = inside(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur))
            prev, prev_in = cur, cur_in
        return out

    def ix(c):
        def f(a, b):
            t = (c - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0.0
            return (c, a[1] + t * (b[1] - a[1]))
        return f

    def iy(c):
        def f(a, b):
            t = (c - a[1]) / (b[1] - a[1]) if b[1] != a[1] else 0.0
            return (a[0] + t * (b[0] - a[0]), c)
        return f

    pts = clip_edge(pts, lambda p: p[0] >= minx, ix(minx))
    pts = clip_edge(pts, lambda p: p[0] <= maxx, ix(maxx))
    pts = clip_edge(pts, lambda p: p[1] >= miny, iy(miny))
    pts = clip_edge(pts, lambda p: p[1] <= maxy, iy(maxy))
    return pts


def poly_face(m, pts2d, z, zfunc=None):
    pts = _clip_rect([(float(p[0]), float(p[1])) for p in pts2d])
    if len(pts) < 3:
        return
    pts = ccw(pts)
    tris = earclip(pts)
    area_tri = 0.0
    for t in tris:
        area_tri += abs((pts[t[1]][0] - pts[t[0]][0]) * (pts[t[2]][1] - pts[t[0]][1])
                        - (pts[t[1]][1] - pts[t[0]][1]) * (pts[t[2]][0] - pts[t[0]][0])) / 2
    area_poly = shoelace(pts)
    def _zv(x, y):
        return zfunc(x, y) if zfunc is not None else z

    if abs(area_tri - area_poly) > 0.05 * max(area_poly, 1.0):
        # fallback: fan do centroide medio (poligonos de juncao sao estrelados)
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        cen = vi(m, (cx, cy, _zv(cx, cy)))
        ring = [vi(m, (x, y, _zv(x, y))) for x, y in pts]
        for i in range(len(ring)):
            tri(m, cen, ring[i], ring[(i + 1) % len(ring)])
        return
    ids = [vi(m, (x, y, _zv(x, y))) for x, y in pts]
    for t in tris:
        tri(m, ids[t[0]], ids[t[1]], ids[t[2]])


def add_box(m, cx, cy, cz, sx, sy, sz, yaw=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    pts = []
    for dx, dy, dz in [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]:
        lx, ly = dx * sx / 2, dy * sy / 2
        pts.append((cx + lx * c - ly * s, cy + lx * s + ly * c, cz + dz * sz / 2))
    ids = [vi(m, p) for p in pts]
    for a, b, cc in [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
                     (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]:
        tri(m, ids[a], ids[b], ids[cc])


def add_cyl(m, cx, cy, z0, h, r, sides=8):
    bot = [vi(m, (cx + r * math.cos(2 * math.pi * k / sides),
                  cy + r * math.sin(2 * math.pi * k / sides), z0)) for k in range(sides)]
    top = [vi(m, (cx + r * math.cos(2 * math.pi * k / sides),
                  cy + r * math.sin(2 * math.pi * k / sides), z0 + h)) for k in range(sides)]
    cen = vi(m, (cx, cy, z0 + h))
    for k in range(sides):
        k2 = (k + 1) % sides
        quad_out(m, V[m][bot[k]], V[m][bot[k2]], V[m][top[k2]], V[m][top[k]])
        tri(m, cen, top[k], top[k2])


def add_sphere(m, cx, cy, cz, r, rings=5, segs=8):
    rows = []
    for ri in range(rings + 1):
        phi = -math.pi / 2 + math.pi * ri / rings
        row = []
        for si in range(segs):
            th = 2 * math.pi * si / segs
            row.append(vi(m, (cx + r * math.cos(phi) * math.cos(th),
                              cy + r * math.cos(phi) * math.sin(th),
                              cz + r * math.sin(phi))))
        rows.append(row)
    for ri in range(rings):
        for si in range(segs):
            si2 = (si + 1) % segs
            a, b = rows[ri][si], rows[ri][si2]
            c, d = rows[ri + 1][si2], rows[ri + 1][si]
            tri(m, a, b, d); tri(m, b, c, d)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    origin = [1450.0, 4100.0]; out = ""
    i = 0
    while i < len(argv):
        if argv[i] == "--origin":
            origin = [float(argv[i + 1]), float(argv[i + 2])]; i += 3
        elif argv[i] == "--out":
            out = argv[i + 1]; i += 2
        else:
            i += 1
    ox, oy = origin
    out = out or os.path.join(ROOT, "assets", "models", "novo_level", "tile_1450_4100.glb")
    odir = os.path.join(ROOT, "temp_assets", "novo_level_tile", "tile_1450_4100")
    grid = np.load(os.path.join(ROOT, "temp_assets", "novo_level_altura",
                                "tile_1450_4100", "height_grid.npy")).astype(np.float64)
    n = grid.shape[0]

    def grid_h(x, y):
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
        return float((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                     + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    global TILE_RECT
    TILE_RECT = (ox, oy, ox + float(n), oy + float(n))  # UPD-300: clip de borda
    _minx, _miny, _maxx, _maxy = TILE_RECT

    # terreno 1 m da grade 1.3 (UPD-301: a 2 m a interpolacao atravessava as
    # faixas da rua nas curvas; -0,06 p/ nunca furar a secao)
    mat("terreno")
    step = 1
    idxs = list(range(0, n, step))
    if idxs[-1] != n - 1:
        idxs.append(n - 1)
    # UPD-303: rebaixamento sob as ruas vindo do prep (nunca furar a secao)
    _toff_path = os.path.join(odir, "terrain_offset.npy")
    _toff = np.load(_toff_path).astype(np.float64) if os.path.exists(_toff_path) else None
    # UPD-307: sob a reserva viaria o terreno usa a grade DESFOCADA (blur 7x7,
    # mesma do assentamento das pecas/juncoes) — a grade bruta tem degrau de
    # 1,43 m na juncao da Av. Santo Ivo (medido) e furava o asfalto da peca.
    _pad_b = np.pad(grid, 3, mode="edge")
    _cs_b = np.cumsum(np.cumsum(_pad_b, axis=0), axis=1)
    _cs_b = np.pad(_cs_b, ((1, 0), (1, 0)), mode="constant")
    grid_blur = (_cs_b[7:, 7:] - _cs_b[:-7, 7:] - _cs_b[7:, :-7] + _cs_b[:-7, :-7]) / 49.0
    _discs_terr = []
    _dj_terr_path = os.path.join(ROOT, "temp_assets", "novo_level_juncoes",
                                 "tile_1450_4100", "juncoes_tile.json")
    if os.path.exists(_dj_terr_path):
        _dj_terr = json.load(open(_dj_terr_path, encoding="utf-8"))
        _discs_terr = [(float(j["centro"][0]), float(j["centro"][1]), float(j["raio_m"]))
                       for j in _dj_terr["juncoes"]]
    tv = {}
    for iy in idxs:
        for ix in idxs:
            _off = float(_toff[iy, ix]) if _toff is not None else 0.0
            _px = ox + ix + 0.5; _py = oy + iy + 0.5
            _sob_rua = _off < 0 or any((_px - dx) ** 2 + (_py - dy) ** 2 < rr * rr
                                        for dx, dy, rr in _discs_terr)
            if _sob_rua:
                _zt = grid_blur[iy, ix] - 0.16
            else:
                _zt = grid[iy, ix] - 0.06 + _off
            tv[(ix, iy)] = vi("terreno", (ox + ix + 0.5, oy + iy + 0.5, _zt))
    for a in range(len(idxs) - 1):
        for b in range(len(idxs) - 1):
            i0, i1, j0, j1 = idxs[a], idxs[a + 1], idxs[b], idxs[b + 1]
            tri("terreno", tv[(i0, j0)], tv[(i1, j0)], tv[(i1, j1)])
            tri("terreno", tv[(i0, j0)], tv[(i1, j1)], tv[(i0, j1)])

    # juncoes 1.5 (discos primeiro: bandas NAO desenham dentro do disco —
    # a peca propria cobre, sem faixa dupla/coplanar, UPD-300)
    dj = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_juncoes",
                                     "tile_1450_4100", "juncoes_tile.json"), encoding="utf-8"))
    _discs = [(float(j["centro"][0]), float(j["centro"][1]), float(j["raio_m"]))
              for j in dj["juncoes"]]

    def _em_juncao(cxq, cyq):
        return any((cxq - dx) ** 2 + (cyq - dy) ** 2 < (rr * 0.98) ** 2
                   for dx, dy, rr in _discs)

    # UPD-307: PECAS MODULARES (UPD-306, pivo do Mestre) — se o gerador
    # modular rodou, ele ASSUME ruas+juncoes; bandas_tri/strips/discos
    # antigos abaixo ficam como fallback so sem o arquivo modular.
    _modular = False
    _pecas_path = os.path.join(ROOT, "temp_assets", "novo_level_ruas_modular",
                               "tile_1450_4100", "pecas_rua_tile.json")
    if os.path.exists(_pecas_path):
        _dp = json.load(open(_pecas_path, encoding="utf-8"))
        def _draw_tris(malhas):
            for _m, _tris in malhas.items():
                mat(_m)
                for _t in _tris:
                    if len(_t) < 3:
                        continue
                    _ids = [vi(_m, q) for q in _t[:3]]
                    tri(_m, _ids[0], _ids[1], _ids[2])
        for _p in _dp.get("pecas", []):
            _draw_tris(_p["malhas"])
        for _j in _dp.get("juncoes", []):
            _draw_tris(_j["malhas"])
        _modular = bool(_dp.get("pecas"))
        print(f"[TILE-GLB] pecas modulares: {len(_dp.get('pecas', []))} pecas, "
              f"{len(_dp.get('juncoes', []))} juncoes (stats tris={_dp.get('stats', {}).get('tris')})")

    # bandas 1.4: preferir as trianguladas/clipadas do prep (UPD-301);
    # fallback = strips antigos com corte por disco (UPD-300)
    dr = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_ruas",
                                     "tile_1450_4100", "ruas_tile.json"), encoding="utf-8"))
    _bd_pre = json.load(open(os.path.join(odir, "build_data.json"), encoding="utf-8"))
    _bandas_tri = _bd_pre.get("bandas_tri")
    if _modular:
        dr = {"ruas": []}  # strips antigos nao desenham (peca modular assume)
        _bandas_tri = []
    if _bandas_tri:
        for _bt in _bandas_tri:
            _v = _bt["tri"]
            if len(_v) < 3:
                continue
            _a3, _b3, _c3 = _v[0], _v[1], _v[2]
            _cz = ((_b3[0] - _a3[0]) * (_c3[1] - _a3[1])
                   - (_b3[1] - _a3[1]) * (_c3[0] - _a3[0]))
            _ids = [vi(_bt["material"], q) for q in (_a3, _b3, _c3)]
            if _cz >= 0:
                tri(_bt["material"], _ids[0], _ids[1], _ids[2])
            else:
                tri(_bt["material"], _ids[0], _ids[2], _ids[1])
    _tri_keys = {(int(t["banda_id"][0]), int(t["banda_id"][1]))
                 for t in (_bandas_tri or []) if t.get("banda_id")}
    for _ri_r, r in enumerate(dr["ruas"]):
        for _bi_r, bd in enumerate(r["bandas"]):
            if (_ri_r, _bi_r) in _tri_keys:
                continue  # banda recortada do prep substitui o strip
            m = bd["material"]; mat(m)
            pts = bd["pts"]; half = len(pts) // 2
            outer, inner = pts[:half], pts[half:][::-1]
            for k in range(min(len(outer), len(inner)) - 1):
                _qs = [outer[k], outer[k + 1], inner[k + 1], inner[k]]
                _cxq = sum(float(q[0]) for q in _qs) / 4
                _cyq = sum(float(q[1]) for q in _qs) / 4
                if not (_minx <= _cxq <= _maxx and _miny <= _cyq <= _maxy):
                    continue
                if _em_juncao(_cxq, _cyq):
                    continue
                quad_up(m, outer[k], outer[k + 1], inner[k + 1], inner[k])

    # juncoes 1.5 — UPD-302: pecas DRAPADAS no campo de altura (z por vertice
    # do grid 1.3 + perfil), nao plano unico: plano furava/soterrrava em
    # trechos e o terreno aparecia no meio do cruzamento (foto do Mestre)
    for j in ([] if _modular else dj["juncoes"]):
        z = float(j["z_no_m"]) + 0.01
        for poly in j.get("asfalto", []):
            if len(poly) >= 3:
                poly_face("asfalto", poly, z, zfunc=lambda x, y: grid_h(x, y) + 0.04)
        for poly in j.get("calcadas_cantos", []):
            if len(poly) >= 3:
                poly_face("calcada", poly, z + 0.02, zfunc=lambda x, y: grid_h(x, y) + 0.18)

    # construcoes 1.11 (paredes/telhado/muros) — build_data do prep shapely;
    # altura = pe-direito x pavimentos (mesma tabela da 1.13, no prep)
    dc = json.load(open(os.path.join(odir, "build_data.json"), encoding="utf-8"))
    for c in dc["construcoes"]:
        ring = ccw([(float(x), float(y)) for x, y in c["ring"]])
        pm = c["mat_parede"]; mat(pm)
        alt = float(c["altura_m"]); zb_c = float(c["z_base_m"])
        for p0, p1 in zip(ring, ring[1:] + ring[:1]):
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 0.6:
                continue
            if not (_minx <= (p0[0] + p1[0]) / 2 <= _maxx and _miny <= (p0[1] + p1[1]) / 2 <= _maxy):
                continue  # UPD-300: parede fora do tile nao flutua no vazio
            prisma_parede(pm, p0, p1, 0.30,
                          grid_h(p0[0], p0[1]) - 0.6, grid_h(p1[0], p1[1]) - 0.6,
                          zb_c + alt, zb_c + alt)
        # telhado inclinado do prep (UPD-304) ou plano p/ predio/galpao
        _ttri = c.get("telhado_tri") or []
        if _ttri:
            for _bt in _ttri:
                _v = _bt["tri"]
                if len(_v) < 3:
                    continue
                _a3, _b3, _c3 = _v[0], _v[1], _v[2]
                _cz = ((_b3[0] - _a3[0]) * (_c3[1] - _a3[1])
                       - (_b3[1] - _a3[1]) * (_c3[0] - _a3[0]))
                _ids = [vi(_bt["material"], q) for q in (_a3, _b3, _c3)]
                if _cz >= 0:
                    tri(_bt["material"], _ids[0], _ids[1], _ids[2])
                else:
                    tri(_bt["material"], _ids[0], _ids[2], _ids[1])
        else:
            mat(c["mat_telhado"])
            poly_face(c["mat_telhado"], ring, zb_c + alt + 0.02)
        # janelas/porta nas fachadas (UPD-304): caixas de vidro/porta sobre a
        # face externa da parede (1 por pavimento), porta no maior segmento
        _pav_n = max(1, int(round(alt / PE.get(c["tipo"], 2.8))))
        _fh = alt / _pav_n
        _cenb = simp_centroid = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
        _segs_j = [(p0, p1) for p0, p1 in zip(ring, ring[1:] + ring[:1])
                   if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) >= 2.2]
        _seg_porta = max(_segs_j, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]),
                         default=None)
        for p0, p1 in _segs_j:
            _mx, _my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            if not (_minx <= _mx <= _maxx and _miny <= _my <= _maxy):
                continue
            _dxw, _dyw = p1[0] - p0[0], p1[1] - p0[1]
            _lw = math.hypot(_dxw, _dyw) or 1.0
            _nxw, _nyw = -_dyw / _lw, _dxw / _lw
            if (_mx + _nxw - _cenb[0]) ** 2 + (_my + _nyw - _cenb[1]) ** 2 < (_mx - _nxw - _cenb[0]) ** 2 + (_my - _nyw - _cenb[1]) ** 2:
                _nxw, _nyw = -_nxw, -_nyw
            _yaww = math.atan2(_dyw, _dxw)
            _nwin = max(1, int(_lw // 2.4))
            for _f in range(_pav_n):
                _zc_w = zb_c + _f * _fh + min(_fh * 0.62, 1.8)
                for _iw in range(_nwin):
                    _fr = (_iw + 1) / (_nwin + 1)
                    if _seg_porta is not None and (p0, p1) == _seg_porta and _f == 0 and abs(_fr - 0.5) < 0.2:
                        continue
                    _wx = p0[0] + _dxw * _fr + _nxw * 0.18
                    _wy = p0[1] + _dyw * _fr + _nyw * 0.18
                    add_box("vidro", _wx, _wy, _zc_w, 0.95, 0.06, min(1.2, _fh - 0.7), _yaww)
        if _seg_porta is not None:
            _p0, _p1 = _seg_porta
            _mx, _my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            if _minx <= _mx <= _maxx and _miny <= _my <= _maxy:
                _dxw, _dyw = _p1[0] - _p0[0], _p1[1] - _p0[1]
                _lw = math.hypot(_dxw, _dyw) or 1.0
                _nxw, _nyw = -_dyw / _lw, _dxw / _lw
                if (_mx + _nxw - _cenb[0]) ** 2 + (_my + _nyw - _cenb[1]) ** 2 < (_mx - _nxw - _cenb[0]) ** 2 + (_my - _nyw - _cenb[1]) ** 2:
                    _nxw, _nyw = -_nxw, -_nyw
                add_box("porta", _mx + _nxw * 0.18, _my + _nyw * 0.18, zb_c + 1.05,
                        0.95, 0.07, 2.1, math.atan2(_dyw, _dxw))
        # muros ja recortados pelo asfalto no prep (mesma regra da 1.13)
        mat("muro")
        h = float(c["muro_altura_m"])
        for q0, q1 in c["muro_segs"]:
            if not (_minx <= (q0[0] + q1[0]) / 2 <= _maxx and _miny <= (q0[1] + q1[1]) / 2 <= _maxy):
                continue
            prisma_parede("muro", q0, q1, 0.15,
                          grid_h(q0[0], q0[1]) - 0.6, grid_h(q1[0], q1[1]) - 0.6,
                          grid_h(q0[0], q0[1]) + h, grid_h(q1[0], q1[1]) + h)

    # spots 1.8 (filtrados no prep: solido sobre asfalto/fora do tile fora, UPD-300)
    _bd_spots = dc.get("spots")
    if _bd_spots is None:
        ds = json.load(open(os.path.join(ROOT, "temp_assets", "novo_level_spots",
                                         "tile_1450_4100", "spots_tile.json"), encoding="utf-8"))
        _bd_spots = ds["spots"]
    for s in _bd_spots:
        tipo = s["tipo"]; x, y, z = float(s["xy"][0]), float(s["xy"][1]), float(s["z"])
        if not (_minx <= x <= _maxx and _miny <= y <= _maxy):
            continue
        yaw = math.radians(float(s.get("yaw_deg", 0.0)))
        if tipo == "poste_luz":
            add_cyl("poste_metal", x, y, z - 0.2, 6.0, 0.07)
            hx, hy = x + math.cos(yaw) * 1.2, y + math.sin(yaw) * 1.2
            add_box("poste_metal", (x + hx) / 2, (y + hy) / 2, z + 5.9,
                    1.2, 0.08, 0.08, yaw)
            add_box("luminaria", hx, hy, z + 5.82, 0.5, 0.18, 0.08, yaw)
        elif tipo == "poste_energia":
            add_cyl("tronco", x, y, z - 0.2, 9.0, 0.14)
            add_box("tronco", x, y, z + 8.4, 0.08, 2.0, 0.08, yaw)
        elif tipo == "arvore_calcada":
            add_cyl("tronco", x, y, z - 0.1, 3.0, 0.16)
            add_sphere("copa", x, y, z + 4.3, 2.1)
        elif tipo == "banco":
            add_box("banco_madeira", x, y, z + 0.45, 1.8, 0.5, 0.08, yaw)
            add_box("banco_madeira", x, y, z + 0.22, 1.7, 0.42, 0.06, yaw)
        elif tipo == "planter":
            add_box("planter", x, y, z + 0.3, 0.8, 0.8, 0.6, yaw)
            add_box("copa", x, y, z + 0.68, 0.7, 0.7, 0.18, yaw)
        elif tipo == "bueiro":
            add_cyl("bueiro", x, y, z - 0.01, 0.045, 0.35, sides=10)

    # materiais + meshes (1 objeto por material)
    ntris = 0
    for m in sorted(V):
        if not F[m]:
            continue
        md = bpy.data.materials.new("mat_" + m)
        md.use_nodes = True
        bsdf = md.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = CORES.get(m, (0.7, 0.7, 0.7, 1))
        bsdf.inputs["Roughness"].default_value = 0.95
        if m == "luminaria":
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.8, 0.45, 1)
            bsdf.inputs["Emission Strength"].default_value = 2.0
        mesh = bpy.data.meshes.new("mesh_" + m)
        mesh.from_pydata(V[m], [], F[m])
        mesh.materials.append(md)
        ob = bpy.data.objects.new("tile_" + m, mesh)
        bpy.context.collection.objects.link(ob)
        ntris += len(F[m])
        print(f"[TILE-GLB] {m}: verts={len(V[m])} tris={len(F[m])}")

    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    os.makedirs(odir, exist_ok=True)
    json.dump({"glb": out, "tris_total": ntris,
               "materiais": sorted(m for m in V if F[m])},
              open(os.path.join(odir, "build_stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"[TILE-GLB DONE] {out} tris={ntris}")


if __name__ == "__main__":
    main()
