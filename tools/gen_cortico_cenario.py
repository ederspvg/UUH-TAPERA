#!/usr/bin/env python3
"""GF3 v2: cortico CENARIO (deterministico, seed da prancha SW; UPD-238).

Fileira de unidades habitacionais: portas repetidas por unidade (uma por
~3 m de frente) com janela ao lado, 1 pavimento ou 2 com corredor externo
e escada frontal quando a seed pede. Casca das 4 faces, sem interior.

Uso: python tools/gen_cortico_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import Gen, envelope, materiais as materiais_casa, ROOT  # noqa: E402


class CorticoGen(Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.plinto = 0.3
        self.pisos = 2 if (self.rng.random() < 0.4 and self.D >= 5) else 1
        self.pe_piso = 2.6
        self.pe = self.pe_piso * self.pisos
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D, rng = self.W, self.D, self.rng
        estilo = self.rec["perfil_estilo"]
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.6, self.plinto, D + 0.6], "mat_pedra")
        n_un = max(2, min(8, int(W // 3.0)))
        passo = W / n_un
        portas = [-W / 2 + passo * (i + 0.5) - 0.5 for i in range(n_un)]
        frente, janelas_f = [], []
        fundo, janelas_b = [], []
        for andar in range(self.pisos):
            base = andar * self.pe_piso
            for i, px in enumerate(portas):
                frente.append((px, 0.9, base, 2.1))
                jx = px + 0.95
                if jx < W / 2 - 0.5:
                    frente.append((jx, 0.9, base + 0.9, 1.1))
                    janelas_f.append((jx, base))
            for i in range(n_un):
                if i % 2 == 0:
                    bx = -W / 2 + passo * (i + 0.5)
                    fundo.append((bx, 0.9, base + 0.9, 1.1))
                    janelas_b.append((bx, base))
        if self.pisos == 1 and rng.random() < 0.8:
            fundo.append((W / 2 - 1.2, 0.8, 0.0, 2.0))
        lat_e = [(0, 0.9, 0.9, 1.1)] if D >= 4 else []
        lat_d = [(0, 0.9, 0.9, 1.1)] if D >= 4 else []
        if self.pisos == 2:
            lat_e.append((0, 0.9, self.pe_piso + 0.9, 1.1))
            lat_d.append((0, 0.9, self.pe_piso + 0.9, 1.1))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fundo, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for c, base in janelas_f:
            self.janela("x", D / 2, c, 0.9, base + 0.9, 1.1, lado=-1)
        for c, base in janelas_b:
            self.janela("x", -D / 2, c, 0.9, base + 0.9, 1.1, lado=1)
        for c, w, s, h in lat_e + lat_d:
            pass
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        # folhas fechadas das unidades (terreo e, se houver, superior)
        for andar in range(self.pisos):
            base = andar * self.pe_piso
            for px in portas:
                self.add("folha_un", "box", (px, self.plinto + base + 1.05, D / 2), [0.9, 2.1, 0.06], "mat_porta")
                self.add_handle(px + 0.28, self.plinto + base + 1.0, D / 2 + 0.06)
        for bx, w, s, h in fundo:
            if s == 0:
                self.add("folha", "box", (bx, self.plinto + 1.0, -D / 2), [w, h, 0.06], "mat_porta")
        if self.pisos == 2:
            self._corredor_e_escada(portas)
        # ---- v2 UPD-238: degraus por porta, AC apoiado, pilastras entre unidades, anexo comunal, toldo no 1PAV ----
        self.patamar_frontal(prof=1.5)
        for px in portas:
            self.add("degrau_un", "box", (px, 0.09, D / 2 + 0.28), [1.3, 0.18, 0.55], "mat_pedra")
        for k, (jx, base) in enumerate(janelas_f):
            if base == 0 and k % 2 == 0:  # ar-condicionado de janela sobre prateleira encostada na parede
                uy = self.plinto + base + 0.9 - 0.28
                self.add("ac_janela", "box", (jx, uy, D / 2 + 0.26), [0.72, 0.52, 0.38], "mat_pedra", "acessorio")
                self.add("ac_prateleira", "box", (jx, uy - 0.29, D / 2 + 0.16), [0.8, 0.06, 0.42], "mat_esquadria", "acessorio")
        limites = [-W / 2 + 0.18] + [-W / 2 + passo * i for i in range(1, n_un)] + [W / 2 - 0.18]
        self.pilastras_frente(limites)
        anx_w = min(3.5, W * 0.4)
        self.volume_solido("anexo_comunal", -W / 5, -D / 2 - 0.5, anx_w, 2.4, 2.0, y0=0.05)
        self.add("anexo_telhado", "box", (-W / 5, 0.05 + 2.4 + 0.16, -D / 2 - 0.5),
                 [anx_w + 0.5, 0.08, 2.6], "mat_telhado", rot=(-10, 0, 0))
        self.porta_aplicada(-W / 5 - anx_w / 4, -D / 2 - 1.53, 0.05, lado=-1)
        self.janela("x", -D / 2 - 1.5, -W / 5 + anx_w / 4, 1.0, 0.65, 1.0, lado=1)
        if self.pisos == 1:
            my = self.plinto + 2.3
            self.add("toldo_un", "box", (0, my, D / 2 + 0.65), [W, 0.07, 1.3], "mat_telhado", rot=(8, 0, 0))
            for lx in limites:
                self.add("pilar_toldo", "cylinder", (lx, (0.11 + my) / 2, D / 2 + 1.2),
                         [0.1, my - 0.11, 0.1], "mat_esquadria")
        if estilo == "periferia" and rng.random() < 0.5:
            telhado_kind = "1agua"; self._telhado_1agua()
        else:
            telhado_kind = "2aguas"; self._telhado_2aguas()
        if rng.random() < 0.5:
            # caixa-d'agua assentada na superficie real do telhado (base embutida 0,05 m) — nunca flutuando
            z_tk = -D / 2 + 1.2
            if telhado_kind == "2aguas":
                meio = D / 2 + 0.4; sub = meio * math.tan(math.radians(18))
                y_sup = self.topo + sub * (1 - abs(z_tk) / (D / 2))
            else:
                comp = D + 0.8; sub = comp * math.tan(math.radians(10))
                y_sup = self.topo + sub * (0.5 - z_tk / comp)
            self.add("caixa_agua", "cylinder", (W / 2 - 1.2, y_sup - 0.05 + 0.35, z_tk),
                     [0.9, 0.7, 0.9], "mat_agua_azul", "acessorio")
        self.descidas()

    def _corredor_e_escada(self, portas):
        W, D = self.W, self.D
        y = self.plinto + self.pe_piso
        zc = D / 2 + 0.65
        self.add("corredor", "box", (0, y - 0.06, zc), [W, 0.12, 1.3], "mat_pedra")
        self.add("guarda", "box", (0, y + 0.5, zc + 0.62), [W, 0.08, 0.06], "mat_esquadria", "acessorio")
        # balaustres: o corrimao nunca flutua — vertical a cada ~0,85 m ligando laje ao topo
        n_bal = max(2, int(W / 0.85))
        for i in range(n_bal + 1):
            bx = -W / 2 + W * i / n_bal
            self.add("balaustre", "box", (bx, y + 0.25, zc + 0.62), [0.05, 0.5, 0.05], "mat_esquadria", "acessorio")
        n_post = max(2, int(W // 4))
        x0 = -W / 2 + 0.6
        deg = 9
        run = 0.28
        escada_fim_x = x0 + deg * run
        for i in range(n_post + 1):
            px = -W / 2 + W * i / n_post
            if px < escada_fim_x + 0.4:  # nao plantar pilar no meio da escada
                continue
            self.add("pilar", "box", (px, self.plinto + (y - self.plinto) / 2, zc + 0.55),
                     [0.12, y - self.plinto, 0.12], "mat_esquadria")
        # escada externa: pisos apoiados em longarinas inclinadas + corrimao (nunca degraus flutuantes)
        rise = self.pe_piso / deg
        total_run = deg * run
        hip = math.hypot(total_run, self.pe_piso)
        ang = math.degrees(math.atan2(self.pe_piso, total_run))
        for i in range(deg):
            self.add("piso_esc", "box", (x0 + run * (i + 0.5), self.plinto + rise * (i + 1) - 0.035, zc),
                     [run + 0.04, 0.07, 1.1], "mat_pedra")
        for dz in (-0.5, 0.5):
            self.add("longarina", "box", (x0 + total_run / 2, self.plinto + self.pe_piso / 2 - 0.12, zc + dz),
                     [hip, 0.18, 0.06], "mat_esquadria", rot=(0, 0, ang))
        self.add("corrimao", "box", (x0 + total_run / 2, self.plinto + self.pe_piso / 2 + 0.85, zc + 0.55),
                 [hip, 0.06, 0.06], "mat_esquadria", rot=(0, 0, ang))
        for i in (0, deg // 2, deg - 1):  # montantes do corrimao: pe no piso, topo no corrimao
            mx = x0 + run * (i + 0.5)
            base_y = self.plinto + rise * (i + 1)
            self.add("montante", "box", (mx, base_y + 0.42, zc + 0.55), [0.06, 0.85, 0.06], "mat_esquadria", "acessorio")
        self.add("patamar", "box", (escada_fim_x + 0.35, y - 0.06, zc), [0.7, 0.12, 1.3], "mat_pedra")


def gerar(rec):
    if rec["tipo_lote"] != "cortico":
        raise SystemExit(f"este gerador so faz cortico; lote {rec['lote_id']} e {rec['tipo_lote']}")
    if rec["modo"] != "cenario":
        raise SystemExit(f"lote {rec['lote_id']} modo={rec['modo']}: heroi e GF3b")
    g = CorticoGen(rec)
    g.gerar()
    return {
        "modelo_id": f"gf_cortico_cenario_lote{rec['lote_id']}",
        "titulo": f"Cortico cenario GF3 — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']}, {g.pisos} pavimento(s))",
        "categoria": "arquitetura",
        "$nota_fw": "Gerado por tools/gen_cortico_cenario.py (deterministico). Cenario: fileira de unidades, portas repetidas, corredor+escada externos se 2 pavimentos. Sem interior.",
        "dimensoes_totais_m": envelope(g.pecas),
        "materiais": materiais_casa(rec),
        "pecas": g.pecas,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lote_id", type=int)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    prancha = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))
    rec = next((r for r in prancha["lotes"] if r["lote_id"] == a.lote_id), None)
    if rec is None:
        raise SystemExit(f"lote {a.lote_id} fora da prancha SW")
    schema = gerar(rec)
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", f"gf_cortico_cenario_lote{a.lote_id}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
