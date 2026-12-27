#!/usr/bin/env python3
"""Bake resumivel do quadrante SW da GF5 (turno noturno, UPD-262).

Ordem BFS a partir das celulas ja bakeadas (expansao contigua), lotes primeiro;
lotes de 12:
  A) gen_gf5_celula --bake --lod (Blender, 4 celulas em paralelo) nas com lotes
  B) godot --headless --import (uma vez por lote — GLB novo exige .import)
  C) gen_gf5_ruas + bake_gf5_cell (pack) em todas (inclui so-ruas)
Atualiza o indice a cada lote. Retomavel: celula com cena montada + (manifesto
com tris OU ruas.json com tris) e pulada. Log em data/gf5/bake_sw_progress.log.
Uso: python tools/bake_gf5_sw.py [--max-celulas N]
"""
import json
import os
import statistics
import subprocess
import sys
import time
from collections import deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
GODOT = r"C:\Godot\Godot_v4.8-stable_win64.exe"
LOG = os.path.join(ROOT, "data", "gf5", "bake_sw_progress.log")
RECT = (0, 39, 50, 94)  # cx0..39, cy50..94 (grade SW com lotes da prancha)


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(cmd, timeout=1800):
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout or "")[-400:] + (r.stderr or "")[-400:]
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"
    except Exception as e:  # noqa: BLE001
        return False, str(e)[:300]


def cell_done(cx, cy):
    cena = os.path.join(ROOT, "scenes", "gf5", f"cell_{cx:02d}_{cy:02d}.tscn")
    if not os.path.exists(cena):
        return False
    man_p = os.path.join(ROOT, "data", "gf5", f"cell_{cx}_{cy}", "manifesto.json")
    if os.path.exists(man_p):
        try:
            man = json.load(open(man_p, encoding="utf-8"))
            if any(x.get("tris") for x in man.get("lotes", [])):
                return True
        except Exception:
            pass
    ruas_p = os.path.join(ROOT, "data", "gf5", f"cell_{cx}_{cy}", "ruas.json")
    if os.path.exists(ruas_p):
        try:
            rj = json.load(open(ruas_p, encoding="utf-8"))
            if rj.get("asfalto"):
                return True
        except Exception:
            pass
    return False


def cells_with_lots():
    pr = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))["lotes"]
    out = set()
    for l in pr:
        cx, cy = l["centroide"]
        out.add((int(cx // 50), int(cy // 50)))
    return out


def bfs_order(done):
    x0, x1, y0, y1 = RECT
    if not done:
        done = {(30, 86)}
    seen = set(done)
    q = deque(sorted(done))
    order = []
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (cx + dx, cy + dy)
            if nb in seen or not (x0 <= nb[0] <= x1 and y0 <= nb[1] <= y1):
                continue
            seen.add(nb)
            q.append(nb)
            order.append(nb)
    return order


def update_index():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "make_gf5_index.py")],
                       cwd=ROOT, capture_output=True, text=True)
    for line in (r.stdout or "").splitlines():
        if line.startswith("INDICE"):
            log(line)


def main():
    max_cells = None
    if "--max-celulas" in sys.argv:
        max_cells = int(sys.argv[sys.argv.index("--max-celulas") + 1])
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with_lots = cells_with_lots()
    x0, x1, y0, y1 = RECT
    all_done = {(cx, cy) for cx in range(x0, x1 + 1) for cy in range(y0, y1 + 1) if cell_done(cx, cy)}
    log(f"inicio: feitas={len(all_done)} com_lotes={len(with_lots)}")
    _bfs = [c for c in bfs_order(all_done) if c not in all_done]
    # lotes primeiro (construcoes), so-ruas depois (fecho de ruas do streaming)
    order = [c for c in _bfs if c in with_lots] + [c for c in _bfs if c not in with_lots]
    if max_cells:
        order = order[:max_cells]
    log(f"fila={len(order)} (com_lotes={sum(1 for c in order if c in with_lots)})")
    BATCH = 12
    WORKERS = 4
    processed = 0
    for bi in range(0, len(order), BATCH):
        batch = order[bi:bi + BATCH]
        t0 = time.time()
        # Fase A PARALELA: GLBs das celulas com lotes (pastas distintas por celula)
        from concurrent.futures import ThreadPoolExecutor

        def _gen(cell):
            cx, cy = cell
            return cell, run([sys.executable, os.path.join(ROOT, "tools", "gen_gf5_celula.py"),
                              str(cx), str(cy), "--bake", "--lod"])

        _alvo_a = [c for c in batch if c in with_lots]
        if _alvo_a:
            with ThreadPoolExecutor(max_workers=WORKERS) as _ex:
                for (cx, cy), (ok, tail) in _ex.map(_gen, _alvo_a):
                    if not ok:
                        log(f"FALHA bake {cx},{cy}: {tail[-200:]}")
        # Fase B: import Godot uma vez
        run([GODOT, "--headless", "--path", ".", "--import"], timeout=1800)
        # Fase C: ruas + pack
        for cx, cy in batch:
            if (cx, cy) in with_lots:
                ok_r, _ = run([sys.executable, os.path.join(ROOT, "tools", "gen_gf5_ruas.py"), str(cx), str(cy)], timeout=600)
            else:
                ok_r, _ = run([sys.executable, os.path.join(ROOT, "tools", "gen_gf5_ruas.py"), str(cx), str(cy)], timeout=600)
                # so-ruas sem asfalto nenhum: nao monta cena (evita vazios no indice)
                ruas_p = os.path.join(ROOT, "data", "gf5", f"cell_{cx}_{cy}", "ruas.json")
                tem_asfalto = False
                if os.path.exists(ruas_p):
                    try:
                        rj = json.load(open(ruas_p, encoding="utf-8"))
                        tem_asfalto = bool(rj.get("asfalto"))
                    except Exception:
                        tem_asfalto = False
                if not tem_asfalto:
                    log(f"so-ruas vazia {cx},{cy}: pulada")
                    processed += 1
                    continue
            run([sys.executable, os.path.join(ROOT, "tools", "gen_gf5_terrain.py"), str(cx), str(cy)], timeout=600)
            ok_p, tail = run([GODOT, "--headless", "--path", ".", "-s", "res://tools/bake_gf5_cell.gd",
                              "--", f"--cell={cx},{cy}"], timeout=900)
            log(f"{'OK' if ok_p else 'FALHA pack'} {cx},{cy}")
            processed += 1
        update_index()
        log(f"lote ate {batch[-1]} processadas={processed} tempo_lote={time.time()-t0:.0f}s")
    update_index()
    log("FIM bake SW")


if __name__ == "__main__":
    main()
