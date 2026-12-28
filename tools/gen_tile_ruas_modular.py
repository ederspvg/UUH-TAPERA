#!/usr/bin/env python3
"""UPD-306/307: kit modular de rua sobre o terreno (PIVO do Mestre).

Substitui as FAIXAS CONTINUAS trianguladas da 1.4/1.5 (rejeitadas: ruas
deformadas — earcut de banda recortada na juncao, calcada em z da grade
bruta, disco so com vertice no perimetro).

Catalogo de pecas (secao transversal resolvida, mesma tabela da 1.4):
  RETA_<classe>      modulo reto de 4,0 m entre duas estacoes do eixo
  CURVA_<classe>     modulo entre estacoes com mudanca de rumo >= 2,5 deg
                     (setor anular aproximado pelas cordas do arco suavizado)
  JUNCAO             disco proprio em aneis regulares (centro + 2 aneis),
                     z do campo 1.3 DESFOCADO (blur 7x7) — sem pico de perimetro
Assentamento (regra unica, por peca):
  - eixo das cadeias: Chaikin 1 passada + reamostragem a cada 4,0 m;
  - normal por estacao = media dos segmentos adjacentes, suavizada (janela 5);
  - altura do eixo = grade 1.3 amostrada no eixo, suavizada gaussiana
    (sigma 1,5 estacao) + clamp de rampa 15% entre estacoes;
  - perfil fixo relativo ao eixo (NUNCA a grade bruta no ponto):
    asfalto coroa +0,06 -> 0,0 | sarjeta -0,02 | guia +0,15 | calcada +0,18;
  - modulo cujo centro cai dentro do disco de juncao nao desenha
    (a peca JUNCAO cobre; perto da borda do tile, fora do retangulo, fora).
Saida: pecas_rua_tile.json (catalogo + pecas c/ triangulos por material +
juncoes em aneis) + preview topo c/ emendas entre pecas visiveis.
Uso: python tools/gen_tile_ruas_modular.py [--malha ...] [--origin 1450 4100]
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import LineString, box

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERFIS = {
    "Avenida": {"asfalto": 7.0, "sarjeta": 0.6, "calcada": 3.0},
    "Rua": {"asfalto": 3.5, "sarjeta": 0.5, "calcada": 2.0},
    "Travessa": {"asfalto": 2.0, "sarjeta": 0.4, "calcada": 1.5},
}
GUIA_LARG = 0.25
MODULO_M = 4.0
DZ = {"coroa": 0.06, "asfalto_borda": 0.0, "sarjeta": -0.02, "guia": 0.15, "calcada": 0.18}


def chave(p):
    return (round(float(p[0]), 1), round(float(p[1]), 1))


def encadear(trechos):
    """Mesma cadeia do grafo (continuacao mais reta) — copiada do 1.4 p/ o
    modulo nao depender da faixa continua aposentada."""
    from collections import defaultdict
    adj = defaultdict(list)
    segs = []
    for tr in trechos:
        if len(tr) < 2:
            continue
        a = (float(tr[0][0]), float(tr[0][1])); b = (float(tr[1][0]), float(tr[1][1]))
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.5:
            continue
        ei = len(segs)
        segs.append((a, b))
        adj[chave(a)].append((ei, chave(b)))
        adj[chave(b)].append((ei, chave(a)))
    pt_of = {}
    for a, b in segs:
        pt_of[chave(a)] = a; pt_of[chave(b)] = b
    used, cadeias = set(), []

    def walk(start_k, first_ei):
        pts = [pt_of[start_k]]
        cur_k, ei = start_k, first_ei
        while True:
            used.add(ei)
            a, b = segs[ei]
            nxt_k = chave(b) if chave(a) == cur_k else chave(a)
            pts.append(pt_of[nxt_k])
            cur_k = nxt_k
            if cur_k == start_k:
                break
            cands = [(e2, k2) for e2, k2 in adj[cur_k] if e2 not in used]
            if not cands:
                break
            if len(cands) == 1:
                ei = cands[0][0]
                continue
            d = (pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
            nd = math.hypot(*d) or 1.0
            d = (d[0] / nd, d[1] / nd)

            def dot(c):
                e2, k2 = c
                p2 = pt_of[k2]
                v = (p2[0] - pts[-1][0], p2[1] - pts[-1][1])
                nv = math.hypot(*v) or 1.0
                return (v[0] * d[0] + v[1] * d[1]) / nv

            ei = max(cands, key=dot)[0]
        return pts

    nos = [k for k, ns in adj.items() if len(ns) == 1]
    for k in nos:
        for ei, _ in list(adj[k]):
            if ei not in used:
                cadeias.append(walk(k, ei))
    for ei in range(len(segs)):
        if ei not in used:
            cadeias.append(walk(chave(segs[ei][0]), ei))
    return [c for c in cadeias if len(c) >= 2]


def chaikin(pts):
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
        out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
    out.append(pts[-1])
    return out


def reamostrar(ls, passo=MODULO_M):
    """Estacoes a cada `passo` m ao longo da linha (inclui a ponta final)."""
    total = ls.length
    n = max(1, int(total // passo))
    ds = [passo * k for k in range(n + 1)]
    if total - ds[-1] > 1.2:
        ds.append(total)
    elif ds[-1] < total:
        ds[-1] = total
    return [ls.interpolate(d) for d in ds]


def suavizar_gauss(v, sigma=1.5):
    v = np.asarray(v, dtype=np.float64)
    if len(v) < 3:
        return v.copy()
    r = int(max(1, round(3 * sigma)))
    x = np.arange(-r, r + 1)
    k = np.exp(-(x ** 2) / (2 * sigma ** 2))
    k = k / k.sum()
    pad = np.pad(v, r, mode="edge")
    return np.convolve(pad, k, mode="valid")


def clamp_rampa(h, passo=MODULO_M, grade_max=0.15):
    h = h.copy()
    mx = grade_max * passo
    for i in range(1, len(h)):
        h[i] = min(max(h[i], h[i - 1] - mx), h[i - 1] + mx)
    for i in range(len(h) - 2, -1, -1):
        h[i] = min(max(h[i], h[i + 1] - mx), h[i + 1] + mx)
    return h


def perfil(classe):
    """Pontos do perfil (dist_com_sinal, dz, material_a_esquerda/intervalo).
    Ordem: -outer..+outer. Intervalos rotulados pelo material entre k e k+1."""
    P = PERFIS[classe]
    a = P["asfalto"]; s = a + P["sarjeta"]; g = s + GUIA_LARG; o = g + P["calcada"]
    # (dist, dz): calcada externa 0,18 -> topo da guia 0,15 -> sarjeta -0,02
    # -> borda do asfalto 0,0 -> coroa +0,06 (e espelho). Intervalo g->s e a
    # FACE da guia (dz desce 0,15 -> -0,02); s->a e a sarjeta junto ao asfalto.
    limpos = [(-o, DZ["calcada"]), (-g, DZ["guia"]), (-s, DZ["sarjeta"]),
              (-a, DZ["asfalto_borda"]), (0.0, DZ["coroa"]), (a, DZ["asfalto_borda"]),
              (s, DZ["sarjeta"]), (g, DZ["guia"]), (o, DZ["calcada"])]
    mats = ["calcada", "guia", "sarjeta", "asfalto",
            "asfalto", "sarjeta", "guia", "calcada"]
    return limpos, mats, o


def tri_ccw(a, b, c):
    cz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return [a, b, c] if cz > 0 else [a, c, b]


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
    grid = np.load(a.altura).astype(np.float64)
    n = grid.shape[0]

    def grid_h(x, y, g=None):
        g = grid if g is None else g
        fx = min(max(x - ox - 0.5, 0.0), n - 1.001)
        fy = min(max(y - oy - 0.5, 0.0), n - 1.001)
        ix, iy = int(fx), int(fy); tx, ty = fx - ix, fy - iy
        return float((g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty)
                     + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty)

    # grade desfocada (blur 7x7 por soma cumulativa) p/ z das JUNCOES
    from numpy.lib.stride_tricks import sliding_window_view
    pad = np.pad(grid, 3, mode="edge")
    grid_blur = sliding_window_view(pad, (7, 7)).mean(axis=(-1, -2))

    discs = []
    if os.path.exists(a.juncoes):
        dj = json.load(open(a.juncoes, encoding="utf-8"))
        discs = [(float(j["centro"][0]), float(j["centro"][1]), float(j["raio_m"]))
                 for j in dj["juncoes"]]

    def em_juncao(x, y, fator=0.98):
        return any((x - dx) ** 2 + (y - dy) ** 2 < (rr * fator) ** 2 for dx, dy, rr in discs)

    d = json.load(open(a.malha, encoding="utf-8"))
    m = d["malha_urbana_citygen"] if "malha_urbana_citygen" in d else d

    pecas = []
    arm_entries = {}  # indice do disco -> [(x, y, h_eixo)] entradas dos bracos
    stats = {"pecas": 0, "tris": 0, "por_tipo": {}, "dev_eixo_max_m": 0.0,
             "grade_max_pct": 0.0, "mudanca_rumo_max_deg": 0.0, "juncoes": 0}
    desvs, grades = [], []

    for r in m.get("ruas", []):
        nome = r.get("nome", "")
        classe = "Avenida" if nome.startswith("Avenida") else ("Travessa" if nome.startswith("Travessa") else "Rua")
        prof, prof_mats, _half = perfil(classe)
        for pts in encadear(r.get("trechos", [])):
            ls = LineString(pts)
            inter = ls.intersection(rect.buffer(6))
            parts = [inter] if inter.geom_type == "LineString" else \
                [g for g in getattr(inter, "geoms", []) if g.geom_type == "LineString"]
            for part in parts:
                if part.length < 3:
                    continue
                suave = LineString(chaikin(list(part.coords)))
                esta = reamostrar(suave)
                if len(esta) < 2:
                    continue
                # rumos por estacao (segmentos adjacentes)
                rumos = []
                for p0, p1 in zip(esta, esta[1:]):
                    dx, dy = p1.x - p0.x, p1.y - p0.y
                    nd = math.hypot(dx, dy) or 1.0
                    rumos.append((dx / nd, dy / nd))
                # normais por estacao: media dos rumos adjacentes, janela 5
                nrm = []
                for i in range(len(esta)):
                    if i == 0:
                        dx, dy = rumos[0]
                    elif i == len(esta) - 1:
                        dx, dy = rumos[-1]
                    else:
                        dx = rumos[i - 1][0] + rumos[i][0]
                        dy = rumos[i - 1][1] + rumos[i][1]
                    nrm.append((-dy, dx))
                nrm_s = []
                for i in range(len(nrm)):
                    lo, hi = max(0, i - 2), min(len(nrm), i + 3)
                    mx = sum(v[0] for v in nrm[lo:hi]) / (hi - lo)
                    my = sum(v[1] for v in nrm[lo:hi]) / (hi - lo)
                    nd = math.hypot(mx, my) or 1.0
                    nrm_s.append((mx / nd, my / nd))
                # altura do eixo: grade no eixo -> gaussiana LEVE -> clamp de rampa
                h_raw = np.array([grid_h(p.x, p.y) for p in esta])
                h_ax = clamp_rampa(suavizar_gauss(h_raw, sigma=0.8), grade_max=0.20)
                _di = int(np.argmax(np.abs(h_ax - h_raw))) if len(h_raw) else 0
                if len(h_raw) and abs(h_ax[_di] - h_raw[_di]) > stats.get("_dev_pior", 0):
                    stats["_dev_pior"] = float(abs(h_ax[_di] - h_raw[_di]))
                    stats["_dev_pior_em"] = [round(esta[_di].x, 1), round(esta[_di].y, 1), nome]
                if len(h_raw) > 1:
                    desvs.append(float(np.max(np.abs(h_ax - h_raw))))
                    grades.append(float(np.max(np.abs(np.diff(h_ax)) / MODULO_M * 100)))
                # vertices do perfil por estacao
                est_prof = []
                for p, (nx, ny), hc in zip(esta, nrm_s, h_ax):
                    linha = []
                    for dist, dz in prof:
                        linha.append([round(p.x + nx * dist, 2),
                                      round(p.y + ny * dist, 2),
                                      round(float(hc + dz), 3)])
                    est_prof.append(linha)
                rumo_ant = None
                for i in range(len(esta) - 1):
                    p0, p1 = esta[i], esta[i + 1]
                    dxs, dys = p1.x - p0.x, p1.y - p0.y
                    seg_len = math.hypot(dxs, dys) or 1.0
                    # intervalos visiveis de t: dentro do retangulo do tile e
                    # FORA dos discos de juncao (corte exato na borda do disco,
                    # sem vao nem sobreposicao — defeito do preview anterior)
                    vis = [(0.0, 1.0)]
                    for c0, dc, lo_c, hi_c in ((p0.x, dxs, ox, ox + size),
                                               (p0.y, dys, oy, oy + size)):
                        if abs(dc) < 1e-12:
                            if not (lo_c <= c0 <= hi_c):
                                vis = []
                            continue
                        ta = (lo_c - c0) / dc; tb = (hi_c - c0) / dc
                        lo_t, hi_t = min(ta, tb), max(ta, tb)
                        vis = [(max(x0, lo_t), min(x1, hi_t)) for x0, x1 in vis
                               if min(x1, hi_t) > max(x0, lo_t)]
                    for _di_disc, (dcx, dcy, rr) in enumerate(discs):
                        rf = rr * 0.995
                        fx, fy = p0.x - dcx, p0.y - dcy
                        Aq = dxs * dxs + dys * dys
                        Bq = 2 * (fx * dxs + fy * dys)
                        Cq = fx * fx + fy * fy - rf * rf
                        disc_q = Bq * Bq - 4 * Aq * Cq
                        if disc_q <= 0 or Aq < 1e-12:
                            continue
                        sq = math.sqrt(disc_q)
                        ta = (-Bq - sq) / (2 * Aq); tb = (-Bq + sq) / (2 * Aq)
                        # registra a altura do eixo de cada braco na borda do
                        # disco (interpola h_ax) — a JUNCAO rampa entre elas
                        for _tc in (ta, tb):
                            if 0.0 <= _tc <= 1.0:
                                _ex = p0.x + dxs * _tc; _ey = p0.y + dys * _tc
                                _eh = float(h_ax[i] + (h_ax[i + 1] - h_ax[i]) * _tc)
                                arm_entries.setdefault(_di_disc, []).append(
                                    (round(_ex, 2), round(_ey, 2), round(_eh, 3)))
                        novo = []
                        for x0, x1 in vis:
                            if ta > x0:
                                novo.append((x0, min(x1, ta)))
                            if tb < x1:
                                novo.append((max(x0, tb), x1))
                        vis = [(x0, x1) for x0, x1 in novo if x1 - x0 > 1e-9]
                    if not vis:
                        rumo_ant = rumos[i]
                        continue
                    ang = rumos[i]
                    mud = 0.0
                    if rumo_ant is not None:
                        cosv = max(-1.0, min(1.0, ang[0] * rumo_ant[0] + ang[1] * rumo_ant[1]))
                        mud = math.degrees(math.acos(cosv))
                    rumo_ant = ang
                    stats["mudanca_rumo_max_deg"] = max(stats["mudanca_rumo_max_deg"], mud)
                    tipo = f"CURVA_{classe}" if mud >= 2.5 else f"RETA_{classe}"

                    def _interp_prof(k, t):
                        A = est_prof[i][k]; B = est_prof[i + 1][k]
                        return [round(A[0] + (B[0] - A[0]) * t, 2),
                                round(A[1] + (B[1] - A[1]) * t, 2),
                                round(A[2] + (B[2] - A[2]) * t, 3)]

                    for (t0, t1) in vis:
                        if (t1 - t0) * seg_len < 0.8:
                            continue
                        v0 = [_interp_prof(k, t0) for k in range(len(prof))]
                        v1 = [_interp_prof(k, t1) for k in range(len(prof))]
                        malhas = {}
                        for k, mat in enumerate(prof_mats):
                            tris = [tri_ccw(v0[k], v0[k + 1], v1[k + 1]),
                                    tri_ccw(v0[k], v1[k + 1], v1[k])]
                            malhas.setdefault(mat, []).extend(
                                [[list(map(float, v)) for v in t] for t in tris])
                            stats["tris"] += 2
                        pecas.append({
                            "id": f"{nome}|{len(pecas)}", "tipo": tipo, "classe": classe,
                            "nome": nome, "mudanca_rumo_deg": round(mud, 1),
                            "malhas": malhas})
                        stats["pecas"] += 1
                        stats["por_tipo"][tipo] = stats["por_tipo"].get(tipo, 0) + 1

    # JUNCOES como pecas em ANEIS regulares sobre os poligonos da 1.5
    juncoes_out = []
    if os.path.exists(a.juncoes):
        for _ji, j in enumerate(dj["juncoes"]):
            # campo da peca JUNCAO: IDW suave das alturas do eixo dos bracos
            # na borda do disco — rampa continua entre bracos (degrau do campo
            # 1.3 entre faces vira rampa no diametro do disco, nao dobra).
            _entr = arm_entries.get(_ji, [])
            _cxj, _cyj = float(j["centro"][0]), float(j["centro"][1])
            if not _entr:
                _entr = [(_cxj, _cyj, grid_h(_cxj, _cyj))]

            def _campo_juncao(x, y, _entr=_entr):
                sw = 0.0; sh = 0.0
                for (ex, ey, eh) in _entr:
                    w = 1.0 / ((x - ex) ** 2 + (y - ey) ** 2 + 4.0)
                    sw += w; sh += w * eh
                return sh / sw if sw else grid_h(x, y)

            _h_centro = sum(e[2] for e in _entr) / len(_entr)
            _Rj = float(j["raio_m"])

            def _campo_calcada(x, y, _entr=_entr):
                """Z do canto de calcada: altura do BRAÇO mais próximo
                (interpola entrada->centro ao longo da direcao do braco)
                +0,18. Sem dono por braço o canto herdado da 1.5 virava
                estrela dobrada (fotos 02/04)."""
                vx, vy = x - _cxj, y - _cyj
                nv = math.hypot(vx, vy)
                if nv < 1e-6:
                    return _h_centro + 0.18
                ux, uy = vx / nv, vy / nv
                melhor = None; melhor_cos = -2.0
                for (ex, ey, eh) in _entr:
                    dxe, dye = ex - _cxj, ey - _cyj
                    ne = math.hypot(dxe, dye)
                    if ne < 1e-6:
                        continue
                    cosang = (ux * dxe + uy * dye) / ne
                    if cosang > melhor_cos:
                        melhor_cos = cosang
                        t = max(0.0, min(_Rj, vx * dxe / ne + vy * dye / ne))
                        melhor = _h_centro + (eh - _h_centro) * (t / _Rj if _Rj else 0.0)
                return (melhor if melhor is not None else _h_centro) + 0.18

            malhas = {}
            # JUNCAO v1 modular: DISCO CHEIO de asfalto (z do campo dos
            # bracos) e nada mais. Medido em foto nas 3 variantes: cantos de
            # calcada herdados da 1.5 saem em estrela sobre o disco (geometria
            # = faixas cruzando o disco, nao peca de canto) — removidos;
            # asfalto recortado sem disco cheio mostrava terreno em estrela.
            # Canto de calcada volta como peca PROPRIA por braco/quadrante.
            for chave_poly, mat, off in (("__disco__", "asfalto", 0.03),):
                tris_all = []
                if chave_poly == "__disco__":
                    _polys = [[[ _cxj + _Rj * 0.995 * math.cos(2 * math.pi * k / 48),
                                 _cyj + _Rj * 0.995 * math.sin(2 * math.pi * k / 48)]
                               for k in range(48)]]
                else:
                    _polys = j.get(chave_poly, [])
                for poly in _polys:
                    if len(poly) < 3:
                        continue
                    # Delaunay (anel + grade interna 2 m + centroide) filtrado
                    # pelo poligono: drena o campo desfocado sem leque dobrado
                    # sobre concavidade (defeito do anel escalado anterior).
                    from shapely.geometry import Polygon as _Poly, Point as _Pt
                    from scipy.spatial import Delaunay as _Del
                    _pg = _Poly([(float(p[0]), float(p[1])) for p in poly]).buffer(0)
                    if _pg.geom_type == "MultiPolygon":
                        _pg = max(_pg.geoms, key=lambda g: g.area)
                    if _pg.is_empty or _pg.geom_type != "Polygon":
                        continue
                    _ring = [(float(x), float(y)) for x, y in _pg.exterior.coords[:-1]]
                    _cx = sum(p[0] for p in _ring) / len(_ring)
                    _cy = sum(p[1] for p in _ring) / len(_ring)
                    _pts = list(_ring) + [(_cx, _cy)]
                    _minx, _miny, _maxx, _maxy = _pg.bounds
                    _gx = _minx + 1.0
                    while _gx < _maxx:
                        _gy = _miny + 1.0
                        while _gy < _maxy:
                            if _pg.contains(_Pt(_gx, _gy)):
                                _pts.append((_gx, _gy))
                            _gy += 2.0
                        _gx += 2.0

                    def V(x, y, _off=off, _chave=chave_poly):
                        _z = _campo_calcada(x, y) if _chave == "calcadas_cantos" \
                            else _campo_juncao(x, y) + _off
                        return [round(x, 2), round(y, 2), round(_z, 3)]

                    _verts = [V(x, y) for x, y in _pts]
                    try:
                        _sim = _Del(np.array(_pts))
                    except Exception:
                        continue
                    for _s in _sim.simplices:
                        _cen = _Pt(sum(_pts[k][0] for k in _s) / 3,
                                   sum(_pts[k][1] for k in _s) / 3)
                        if _pg.buffer(-0.05).contains(_cen):
                            tris_all.append(tri_ccw(_verts[_s[0]], _verts[_s[1]], _verts[_s[2]]))
                if tris_all:
                    malhas.setdefault(mat, []).extend(
                        [[[float(c) for c in v] for v in t] for t in tris_all])
                    stats["tris"] += len(tris_all)
            juncoes_out.append({"centro": j["centro"], "raio_m": j["raio_m"], "malhas": malhas})
            stats["juncoes"] += 1

    stats["bracos_por_juncao"] = [len(arm_entries.get(i, [])) for i in range(len(discs))]
    stats["dev_eixo_max_m"] = round(max(desvs) if desvs else 0.0, 3)
    stats["grade_max_pct"] = round(max(grades) if grades else 0.0, 1)
    stats["mudanca_rumo_max_deg"] = round(stats["mudanca_rumo_max_deg"], 1)

    catalogo = {
        "modulo_m": MODULO_M, "perfis": PERFIS, "dz_relativo_eixo": DZ,
        "tipos": sorted({t for t in stats["por_tipo"]} | {"JUNCAO_R<raio>"}),
        "regra_assentamento": "z por estacao do eixo (grade suavizada+clamp 15%); "
                              "perfil fixo dz; juncao em aneis c/ grade blur 7x7",
    }
    print(json.dumps(stats, ensure_ascii=False, indent=2))

    odir = a.out or os.path.join(ROOT, "temp_assets", "novo_level_ruas_modular", f"tile_{int(ox)}_{int(oy)}")
    os.makedirs(odir, exist_ok=True)
    json.dump({"catalogo": catalogo, "pecas": pecas, "juncoes": juncoes_out, "stats": stats},
              open(os.path.join(odir, "pecas_rua_tile.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    json.dump(stats, open(os.path.join(odir, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)

    # preview topo: materiais + emenda de cada peca (linha fina) — a emenda
    # regular e a ASSINATURA do kit modular (faixa continua nao tem emenda)
    from PIL import Image, ImageDraw
    S = 1200
    img = Image.new("RGB", (S, S), (238, 238, 232))
    dr = ImageDraw.Draw(img, "RGBA")

    def XY(x, y):
        return ((x - ox) / size * S, S - (y - oy) / size * S)

    cores = {"calcada": (214, 196, 160, 255), "guia": (240, 240, 200, 255),
             "sarjeta": (150, 170, 190, 255), "asfalto": (70, 72, 80, 255)}
    for p in pecas:
        for mat, tris in p["malhas"].items():
            for t in tris:
                dr.polygon([XY(v[0], v[1]) for v in t], fill=cores[mat])
    for j in juncoes_out:
        for mat, tris in j["malhas"].items():
            for t in tris:
                dr.polygon([XY(v[0], v[1]) for v in t], fill=cores[mat],
                           outline=(200, 60, 40, 255))
    # emendas: aresta inicial de cada peca
    for p in pecas:
        try:
            t0 = next(iter(p["malhas"].values()))[0]
            dr.line([XY(t0[0][0], t0[0][1]), XY(t0[1][0], t0[1][1])],
                    fill=(30, 30, 30, 160), width=1)
        except Exception:
            pass
    dr.rectangle([8, S - 104, 760, S - 8], fill=(255, 255, 255), outline=(120, 120, 120))
    dr.text((16, S - 96), "KIT MODULAR (UPD-307): pecas de 4 m assentadas no terreno", fill=(30, 30, 30))
    dr.text((16, S - 76), "emenda preta = divisa entre pecas | contorno vermelho = JUNCAO", fill=(30, 30, 30))
    dr.text((16, S - 56), f"pecas={stats['pecas']} {stats['por_tipo']} juncoes={stats['juncoes']}", fill=(30, 30, 30))
    dr.text((16, S - 36), f"tris={stats['tris']} | desvio eixo/grade max {stats['dev_eixo_max_m']} m | grade max {stats['grade_max_pct']}%", fill=(30, 30, 30))
    img.save(os.path.join(odir, "preview_modular.png"))
    print(f"saida: {odir}")


if __name__ == "__main__":
    main()
