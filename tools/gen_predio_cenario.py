#!/usr/bin/env python3
"""GF3 v2: predio_residencial CENARIO (deterministico, seed da prancha SW; UPD-238).

Multi-pavimento com ritmo de janelas por andar, pe-direito do terreo maior,
portaria com marquise/colunas/placa/intercomunicador, sacadas com guarda-corpo
apoiado (balaustres, nunca flutuando), platibanda no centro_moderno ou telhado
de 2 aguas nos demais, caixa-d'agua/antena na cobertura. Casca 4 faces, sem miolo.

Uso: python tools/gen_predio_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import Gen, envelope, materiais as materiais_casa, ROOT  # noqa: E402


class PredioGen(Gen):
    def __init__(self, rec):
        super().__init__(rec)
        rng = self.rng
        estilo = rec["perfil_estilo"]
        if estilo == "centro_moderno":
            self.pavimentos = rng.randint(4, 8)
        elif estilo in ("centro_antigo", "vintage", "colonial"):
            self.pavimentos = rng.randint(3, 5)
        else:
            self.pavimentos = rng.randint(2, 4)
        self.plinto = 0.15
        self.pe_terreo = 3.4
        self.pe_piso = 2.8
        self.pe = self.pe_terreo + self.pe_piso * (self.pavimentos - 1)
        self.topo = self.plinto + self.pe
        self.sacadas = rng.random() < 0.5
        if rec["modo"] == "especial_revisar":
            self.D = min(self.D, 20.0)  # lote especial grande: bloco provisório, não lâmina de 58 m

    def _base_pav(self, andar):
        return 0.0 if andar == 0 else self.pe_terreo + self.pe_piso * (andar - 1)

    def gerar(self):
        W, D, rng = self.W, self.D, self.rng
        estilo = self.rec["perfil_estilo"]
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.5, self.plinto, D + 0.5], "mat_pedra")
        # colunas de ritmo por andar
        def janelas_da_faixa(x0, x1, base, peitoril_rel=0.9, alt=1.3, larg=1.2):
            xs = []
            n = max(1, int((x1 - x0) // 2.2))
            passo = (x1 - x0) / n
            for i in range(n):
                xs.append(x0 + passo * (i + 0.5))
            return xs
        frente, fund, lat_e, lat_d = [], [], [], []
        jantelas = {"frente": [], "fundo": [], "esq": [], "dir": []}
        porta_x = -W / 4
        # terreo: portaria dupla + janela larga do hall; fundos: servico + janelas
        frente.append((porta_x, 1.6, 0.0, 2.3))
        for jx in janelas_da_faixa(-W / 2 + 0.8, W / 2 - 0.8, 0):
            if abs(jx - porta_x) > 1.6:
                frente.append((jx, 1.4, 0.9, 1.5)); jantelas["frente"].append((jx, 0))
        fund.append((W / 3, 0.9, 0.0, 2.1))
        for jx in janelas_da_faixa(-W / 2 + 0.8, W / 2 - 0.8, 0):
            if abs(jx - W / 3) > 1.6:  # janela nao pode sobrepor a porta de servico (UPD-234)
                fund.append((jx, 1.1, 0.9, 1.2)); jantelas["fundo"].append((jx, 0))
        for andar in range(1, self.pavimentos):
            base = self._base_pav(andar)
            for jx in janelas_da_faixa(-W / 2 + 0.8, W / 2 - 0.8, base):
                frente.append((jx, 1.2, base + 0.9, 1.3)); jantelas["frente"].append((jx, andar))
                fund.append((jx, 1.1, base + 0.9, 1.2)); jantelas["fundo"].append((jx, andar))
            if D >= 5:
                lat_e.append((0, 1.0, base + 0.9, 1.2)); jantelas["esq"].append((0, andar))
                lat_d.append((0, 1.0, base + 0.9, 1.2)); jantelas["dir"].append((0, andar))
        lat_e.insert(0, (0, 1.0, 1.4, 1.1)) if D >= 5 else None
        lat_d.insert(0, (0, 1.0, 1.4, 1.1)) if D >= 5 else None
        if D >= 5:
            jantelas["esq"].append((0, 0)); jantelas["dir"].append((0, 0))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fund, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx, andar in jantelas["frente"]:
            base = self._base_pav(andar)
            self.janela("x", D / 2, jx, 1.2 if andar else 1.4, base + 0.9, 1.3 if andar else 1.5, lado=-1)
            if andar and self.sacadas:
                self._sacada(jx, base)
        for jx, andar in jantelas["fundo"]:
            base = self._base_pav(andar)
            self.janela("x", -D / 2, jx, 1.1, base + 0.9, 1.2, lado=1)
        for c, andar in jantelas["esq"]:
            base = self._base_pav(andar)
            self.janela("z", -W / 2, c, 1.0, (1.4 if andar == 0 else base + 0.9), 1.1 if andar == 0 else 1.2, lado=1)
        for c, andar in jantelas["dir"]:
            base = self._base_pav(andar)
            self.janela("z", W / 2, c, 1.0, (1.4 if andar == 0 else base + 0.9), 1.1 if andar == 0 else 1.2, lado=-1)
        # portaria: folha dupla fechada com puxadores, marquise sobre colunas, placa e intercomunicador
        self.add("folha_portaria", "box", (porta_x, self.plinto + 1.15, D / 2), [1.6, 2.3, 0.06], "mat_esquadria")
        self.add("puxador", "box", (porta_x - 0.12, self.plinto + 1.1, D / 2 + 0.08), [0.05, 0.7, 0.05], "mat_pedra", "acessorio")
        self.add("puxador", "box", (porta_x + 0.12, self.plinto + 1.1, D / 2 + 0.08), [0.05, 0.7, 0.05], "mat_pedra", "acessorio")
        my = self.plinto + 2.6
        self.add("marquise", "box", (porta_x, my, D / 2 + 0.8), [2.6, 0.1, 1.6], "mat_pedra")
        for dx in (-1.15, 1.15):
            # coluna vai ate o chao (y=0) com sapata — nunca nasce flutuando fora do plinto
            self.add("coluna", "cylinder", (porta_x + dx, my / 2, D / 2 + 1.45),
                     [0.14, my, 0.14], "mat_esquadria")
            self.add("sapata", "box", (porta_x + dx, 0.075, D / 2 + 1.45), [0.34, 0.15, 0.34], "mat_pedra")
        self.add("intercomunicador", "box", (porta_x + 1.15, self.plinto + 1.3, D / 2 + 0.1), [0.22, 0.35, 0.08], "mat_esquadria", "acessorio")
        self.add("placa_numero", "box", (porta_x - 1.15, self.plinto + 1.6, D / 2 + 0.1), [0.5, 0.35, 0.04], "mat_pedra", "ornamento")
        for bx, w, s, h in fund:
            if s == 0:
                self.add("folha_servico", "box", (bx, self.plinto + h / 2, -D / 2), [w, h, 0.06], "mat_porta")
                self.add_handle(bx + 0.25, self.plinto + 1.0, -D / 2 - 0.06)
        # ---- v2 UPD-238: fiadas por pavimento, podium, pilastras de ritmo, escadaria, descidas ----
        for andar in range(self.pavimentos):
            self.faixa_pavimento(self.plinto + self._base_pav(andar) + 0.12)
        self.faixa_pavimento(self.plinto + 0.45, mat="mat_esquadria", fundos=False)
        centros = janelas_da_faixa(-W / 2 + 0.8, W / 2 - 0.8, 0)
        limites = [-W / 2 + 0.35] + [(a + b) / 2 for a, b in zip(centros, centros[1:])] + [W / 2 - 0.35]
        self.pilastras_frente([x for x in limites if abs(x - porta_x) > 1.2])
        self.patamar_frontal(larg=3.2, prof=2.2)
        for i, (yy, zz) in enumerate(((0.075, D / 2 + 1.95), (0.225, D / 2 + 1.6))):
            self.add("degrau_portaria", "box", (porta_x, yy, zz), [2.4, 0.15, 0.35], "mat_pedra")
        if estilo != "centro_moderno":
            self.descidas()
        else:
            for sx in (-1, 1):  # descidas da platibanda presas por grampos na parede
                dx = sx * (W / 2 - 0.28)
                self.add("descida", "cylinder", (dx, (self.topo + 0.8) / 2, D / 2 + 0.18),
                         [0.09, self.topo + 0.8, 0.09], "mat_esquadria", "acessorio")
                for gy in (1.2, 2.8, 4.4):
                    if gy < self.topo:
                        self.add("grampo_descida", "box", (dx, gy, D / 2 + 0.08), [0.07, 0.07, 0.2], "mat_esquadria", "acessorio")
        # cobertura
        if estilo == "centro_moderno":
            self.add("laje", "box", (0, self.topo + 0.05, 0), [W + 0.3, 0.1, D + 0.3], "mat_pedra")
            ph = 0.9
            self.add("plat_f", "box", (0, self.topo + ph / 2, D / 2 - 0.1), [W, ph, 0.2], "mat_parede")
            self.add("plat_t", "box", (0, self.topo + ph / 2, -D / 2 + 0.1), [W, ph, 0.2], "mat_parede")
            self.add("plat_e", "box", (-W / 2 + 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
            self.add("plat_d", "box", (W / 2 - 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
            self.add("caixa_agua", "cylinder", (W / 2 - 1.4, self.topo + 0.45, -D / 2 + 1.4), [1.1, 0.7, 1.1], "mat_agua_azul", "acessorio")
            self.add("antena", "cylinder", (-W / 2 + 1.2, self.topo + 1.1, -D / 2 + 1.0), [0.06, 2.0, 0.06], "mat_esquadria", "acessorio")
            # v2: casa de maquinas recuada sobre a laje + HVAC assentado + capa da platibanda
            pw_, pd_, px_, pz_ = min(W * 0.42, 5.0), 3.0, -W / 6, -D / 6
            self.volume_solido("casa_maquinas", px_, pz_, pw_, 2.4, pd_, y0=self.topo + 0.1)
            self.add("cm_teto", "box", (px_, self.topo + 0.1 + 2.46, pz_), [pw_ + 0.3, 0.12, pd_ + 0.3], "mat_pedra")
            self.janela("x", pz_ + pd_ / 2, px_, 1.8, self.topo + 1.0 - self.plinto, 1.1, lado=-1)
            for hx in (W / 5, W / 2 - 1.6):
                self.add("hvac", "box", (hx, self.topo + 0.1 + 0.35, D / 4), [1.6, 0.7, 1.1], "mat_esquadria", "acessorio")
                self.add("hvac_vent", "cylinder", (hx, self.topo + 0.1 + 0.85, D / 4), [0.45, 0.3, 0.45], "mat_pedra", "acessorio")
            self.add("capa_plat_f", "box", (0, self.topo + ph + 0.05, D / 2 - 0.1), [W + 0.1, 0.1, 0.3], "mat_pedra", "ornamento")
            self.add("capa_plat_t", "box", (0, self.topo + ph + 0.05, -D / 2 + 0.1), [W + 0.1, 0.1, 0.3], "mat_pedra", "ornamento")
            self.add("capa_plat_e", "box", (-W / 2 + 0.1, self.topo + ph + 0.05, 0), [0.3, 0.1, D + 0.1], "mat_pedra", "ornamento")
            self.add("capa_plat_d", "box", (W / 2 - 0.1, self.topo + ph + 0.05, 0), [0.3, 0.1, D + 0.1], "mat_pedra", "ornamento")
        else:
            self._telhado_2aguas()
            self.add("cornija", "box", (0, self.topo - 0.12, D / 2 + 0.06), [W + 0.2, 0.24, 0.12], "mat_pedra", "ornamento")
            # v2: chamines na cumeeira (base embutida) + antena enterrada no ridge
            meio = D / 2 + 0.4; y_ridge = self.topo + meio * math.tan(math.radians(18))
            for cx_ in (-W / 5, W / 5):
                self.chamine(cx_, 0.0, y_ridge + 0.03, h=1.1, w=0.5)
            self.add("antena", "cylinder", (-W / 4, y_ridge + 0.8, 0), [0.06, 1.8, 0.06], "mat_esquadria", "acessorio")

    def _sacada(self, jx, base):
        W, D = self.W, self.D
        y = self.plinto + base + 0.75  # logo abaixo do peitoril (0,9)
        zc = D / 2 + 0.55
        self.add("sacada", "box", (jx, y, zc), [1.7, 0.1, 1.1], "mat_pedra")
        for dx in (-0.7, 0.7):  # maos-francesas encostadas na parede sob a laje da sacada
            self.add("mao_francesa", "box", (jx + dx, y - 0.22, D / 2 + 0.28), [0.07, 0.62, 0.07], "mat_esquadria", rot=(45, 0, 0))
        self.add("guarda_sac", "box", (jx, y + 0.5, zc + 0.52), [1.7, 0.06, 0.05], "mat_esquadria", "acessorio")
        for dx in (-0.8, -0.27, 0.27, 0.8):  # balaustres apoiando o guarda (nunca flutuante)
            self.add("bal_sac", "box", (jx + dx, y + 0.25, zc + 0.52), [0.05, 0.5, 0.05], "mat_esquadria", "acessorio")


def gerar(rec):
    if rec["tipo_lote"] != "predio_residencial":
        raise SystemExit(f"este gerador so faz predio_residencial; lote {rec['lote_id']} e {rec['tipo_lote']}")
    if rec["modo"] == "heroi":
        raise SystemExit(f"lote {rec['lote_id']} modo=heroi: heroi e GF3b")
    # especial_revisar: casca provisoria de predio (classificacao final e da prancha/GF2)
    g = PredioGen(rec)
    g.gerar()
    return {
        "modelo_id": f"gf_predio_cenario_lote{rec['lote_id']}",
        "titulo": f"Predio cenario GF3 — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']}, {g.pavimentos} pavimentos)",
        "categoria": "arquitetura",
        "$nota_fw": "Gerado por tools/gen_predio_cenario.py (deterministico). Cenario multi-pavimento: ritmo de janelas, portaria com marquise/puxadores/intercomunicador, sacadas com balaustres quando a seed pede. Sem interior.",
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
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", f"gf_predio_cenario_lote{rec['lote_id']}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
