#!/usr/bin/env python3
"""Esqueleto da mascara de rua da fatia de pixels (data/tapera_atual/pixel)
como grafo limpo para o populator pixel+kit:
  mascara suavizada (abertura+fechamento 3x3) -> afinamento Zhang-Suen ->
  poda de espinhos -> pixels de juncao (grau>=3) DILATADOS viram
  territorios-no (o esqueleto cru forma aglomerados de juncao);
  pontas (grau 1) sao nos; os componentes do esqueleto fora dos
  territorios sao as arestas entre nos.
Saida: skeleton.json (nos com centro/raio em px, arestas com pts locais,
larguras 2*EDT e alturas por ponto)."""
import json
import os

import numpy as np
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIX = os.path.join(ROOT, "data", "tapera_atual", "pixel")
SIZE_M = 250.0


def zhang_suen(img):
    img = img.astype(bool).copy()
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1)
            P2 = P[:-2, 1:-1]; P3 = P[:-2, 2:]; P4 = P[1:-1, 2:]
            P5 = P[2:, 2:]; P6 = P[2:, 1:-1]; P7 = P[2:, :-2]
            P8 = P[1:-1, :-2]; P9 = P[:-2, :-2]
            B = (P2.astype(int) + P3 + P4 + P5 + P6 + P7 + P8 + P9)
            seq = [P2, P3, P4, P5, P6, P7, P8, P9, P2]
            A = np.zeros_like(B)
            for a, b in zip(seq, seq[1:]):
                A += ((~a) & b).astype(int)
            if step == 0:
                cond = (B >= 2) & (B <= 6) & (A == 1) & ~(P2 & P4 & P6) & ~(P4 & P6 & P8)
            else:
                cond = (B >= 2) & (B <= 6) & (A == 1) & ~(P2 & P4 & P8) & ~(P2 & P6 & P8)
            remove = img & cond
            if remove.any():
                changed = True
                img[remove] = False
    return img


def _nbs(r, c, h, w):
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w:
                yield nr, nc


def prune_spurs(skel, max_len_px=9):
    """Remove ramos terminais curtos (espinhos de borda) ate a 1a juncao."""
    kern = np.ones((3, 3), dtype=int)
    kern[1, 1] = 0
    h, w = skel.shape
    for _ in range(12):
        deg = ndimage.convolve(skel.astype(int), kern, mode="constant")
        removed = False
        ends = [(r, c) for r in range(h) for c in range(w)
                if skel[r, c] and deg[r, c] == 1]
        for (r, c) in ends:
            if not skel[r, c]:
                continue
            path = [(r, c)]
            prev = None
            cur = (r, c)
            hit = False
            steps = 0
            while steps < max_len_px + 2:
                nbs = [(nr, nc) for nr, nc in _nbs(cur[0], cur[1], h, w)
                       if skel[nr, nc] and (nr, nc) != prev]
                if not nbs:
                    break
                nxt = nbs[0]
                if deg[nxt] >= 3:
                    hit = True
                    break
                path.append(nxt)
                prev, cur = cur, nxt
                steps += 1
                if deg[cur] >= 3:
                    hit = True
                    break
            if hit and len(path) <= max_len_px:
                for (pr, pc) in path:
                    skel[pr, pc] = False
                removed = True
        if not removed:
            break
    return skel


def simplify(pts, eps=0.9):
    if len(pts) <= 2:
        return pts
    keep = [pts[0]]
    a = pts[0]
    i = 1
    while i < len(pts) - 1:
        b = pts[-1]
        ax, az = a[0], a[2]
        bx, bz = b[0], b[2]
        dx, dz = bx - ax, bz - az
        L2 = dx * dx + dz * dz
        best_j = None
        j = i
        while j < len(pts) - 1:
            px, pz = pts[j][0], pts[j][2]
            t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / L2)) if L2 > 0 else 0.0
            d = ((px - (ax + t * dx)) ** 2 + (pz - (az + t * dz)) ** 2) ** 0.5
            if d > eps:
                best_j = j
                break
            j += 1
        if best_j is None:
            break
        keep.append(pts[best_j])
        a = pts[best_j]
        i = best_j + 1
    keep.append(pts[-1])
    return keep


def order_path(pixels):
    """Ordena os pixels de um caminho simples (vizinho nao visitado)."""
    S = set(pixels)
    ends = [p for p in S if sum(1 for q in _nbs(p[0], p[1], 10 ** 9, 10 ** 9) if q in S) <= 1]
    start = ends[0] if ends else next(iter(S))
    path = [start]
    prev = None
    cur = start
    while True:
        nbs = [q for q in _nbs(cur[0], cur[1], 10 ** 9, 10 ** 9) if q in S and q != prev]
        if not nbs:
            break
        nxt = nbs[0]
        path.append(nxt)
        prev, cur = cur, nxt
        if len(path) > len(S) + 2:
            break
    return path


def main():
    meta = json.load(open(os.path.join(PIX, "meta.json"), encoding="utf-8"))
    w = int(meta["largura"])
    margin = float(meta["margem_m"])
    classes = np.fromfile(os.path.join(PIX, "classes_u8.bin"), dtype=np.uint8).reshape(w, w)
    height = np.fromfile(os.path.join(PIX, "height_f32.bin"), dtype="<f4").reshape(w, w)
    trecho = np.fromfile(os.path.join(PIX, "trecho_u16.bin"), dtype="<u2").reshape(w, w)
    mask = (classes == 3) | (classes == 4)
    # EIXO FIEL (UPD-419): sem abertura/fechamento — suavizar a mascara
    # deslocava o centro da rua nas curvas (defeito 3 da lista do Mestre).
    skel = prune_spurs(zhang_suen(mask))
    edt = ndimage.distance_transform_edt(mask)
    kern = np.ones((3, 3), dtype=int)
    kern[1, 1] = 0
    deg = ndimage.convolve(skel.astype(int), kern, mode="constant")
    h, ww = skel.shape

    def to_local(r, c):
        return [round(-margin + c + 0.5, 2), round(float(height[r, c]), 2),
                round(r - (SIZE_M + margin) + 0.5, 2)]

    # territorios de juncao: pixels grau>=3 dilatados (raio 4)
    jun = (deg >= 3) & skel
    jun_d = ndimage.binary_dilation(jun, structure=np.ones((3, 3)), iterations=4)
    lab_j, nj = ndimage.label(jun_d, structure=np.ones((3, 3)))
    nodes = []
    territory = np.zeros((h, ww), dtype=int)  # id do no +1
    for li in range(1, nj + 1):
        terr = lab_j == li
        rs, cs = np.where(terr)
        nid = len(nodes)
        territory[terr] = nid + 1
        cen_r, cen_c = float(rs.mean()), float(cs.mean())
        raio = float(np.sqrt(((rs - cen_r) ** 2 + (cs - cen_c) ** 2).max())) + 2.0
        nodes.append({"id": nid, "tipo": "juncao", "col": round(cen_c, 1),
                      "row": round(cen_r, 1), "raio_px": round(raio, 1),
                      "local": to_local(int(round(cen_r)), int(round(cen_c)))})
    # pontas como nos proprios
    ends = [(r, c) for r in range(h) for c in range(ww)
            if skel[r, c] and deg[r, c] == 1 and territory[r, c] == 0]
    for (r, c) in ends:
        nid = len(nodes)
        territory[r, c] = nid + 1
        nodes.append({"id": nid, "tipo": "ponta", "col": float(c), "row": float(r),
                      "raio_px": 0.0, "local": to_local(r, c)})

    # mascara de territorios p/ o populator (suprimir fita e anelar a juncao
    # no formato real do territorio, nao num disco ao redor do no)
    territory.astype("<u2").tofile(os.path.join(PIX, "territory_u16.bin"))
    # campo de distancia exato da mascara (faixas de calcada por iso-linhas)
    ndimage.distance_transform_edt(mask).astype("<f4").tofile(
        os.path.join(PIX, "edt_f32.bin"))
    # datum de rua suavizado: blur gaussiano SO dentro da mascara (o mapa de
    # altura cru tem fractal de +-0,35 m em 1 m que facetava o asfalto)
    hf = height.astype(np.float64)
    num = ndimage.gaussian_filter(hf * mask, sigma=4.0)
    den = ndimage.gaussian_filter(mask.astype(np.float64), sigma=4.0)
    street_h = np.where(mask, num / np.maximum(den, 1e-6), hf)
    street_h.astype("<f4").tofile(os.path.join(PIX, "height_street_f32.bin"))
    # campo suave p/ MALHA VISUAL do terreno da prova (colisao usa o cru);
    # sigma 6 mata o fractal de 1 m que facetava a malha (UPD-421)
    ndimage.gaussian_filter(hf, sigma=6.0).astype("<f4").tofile(
        os.path.join(PIX, "height_soft_f32.bin"))

    # arestas = componentes do esqueleto fora dos territorios
    rest = skel & (territory == 0)
    lab_e, ne = ndimage.label(rest, structure=np.ones((3, 3)))
    edges = []
    descartadas = 0
    for li in range(1, ne + 1):
        comp = list(zip(*np.where(lab_e == li)))
        comp = [(int(r), int(c)) for r, c in comp]
        adj_nodes = set()
        for (r, c) in comp:
            for nr, nc in _nbs(r, c, h, ww):
                if territory[nr, nc] > 0:
                    adj_nodes.add(int(territory[nr, nc]) - 1)
        if len(adj_nodes) != 2:
            descartadas += 1
            continue
        de, para = sorted(adj_nodes)
        path = order_path(comp)
        pts = [to_local(r, c) for r, c in path]
        spts = simplify(pts)
        sw = []
        for sp in spts:
            cc = min(max(int(round(sp[0] + margin - 0.5)), 0), ww - 1)
            rr = min(max(int(round(sp[2] + SIZE_M + margin - 0.5)), 0), h - 1)
            sw.append(round(float(edt[rr, cc]) * 2.0, 2))
        tr = sorted({int(trecho[r, c]) for r, c in path if trecho[r, c] > 0})
        comp_len = sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][2] - pts[i][2]) ** 2) ** 0.5
                       for i in range(len(pts) - 1))
        edges.append({"de": de, "para": para, "pts": spts, "larguras": sw,
                      "trechos": tr[:6], "comprimento_m": round(comp_len, 1)})
    out = {"nos": nodes, "arestas": edges,
           "descartadas_sem_dois_nos": descartadas,
           "stats": {"px_esqueleto": int(skel.sum()), "nos": len(nodes),
                     "juncoes": sum(1 for n in nodes if n["tipo"] == "juncao"),
                     "pontas": sum(1 for n in nodes if n["tipo"] == "ponta"),
                     "arestas": len(edges)}}
    with open(os.path.join(PIX, "skeleton.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(out["stats"], "descartadas:", descartadas)
    lens = sorted(e["comprimento_m"] for e in edges)
    if lens:
        print("arestas min/med/max:", lens[0], lens[len(lens) // 2], lens[-1],
              "| <5m:", sum(1 for x in lens if x < 5))
    print(f"saida: {os.path.join(PIX, 'skeleton.json')}")


if __name__ == "__main__":
    main()
