#!/usr/bin/env python3
"""GF3 v2: tipos especiais CENARIO (casca por planta-guia, UPD-238) — deterministico, seed da prancha SW.

escola / igreja / posto_saude / teatro_ativo / teatro_abandonado / museu /
industria_abandonada / estadio. Lotes `heroi` recebem a CASCA provisoria (mesma
forma que o predio usara no interior GF3b); `especial_revisar` idem.
Defeito de construcao nunca e adiado: toda coluna/chapa nasce apoiada (chao,
plinto, parede ou cobertura) e toda folha fechada tem macaneta/puxador.

Uso: python tools/gen_especiais_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import Gen, envelope, materiais as materiais_casa, find_tex, ROOT  # noqa: E402
from gen_galpao_cenario import GalpaoGen  # noqa: E402


def _janelas_ritmo(x0, x1, passo, larg):
    xs, n = [], max(1, int((x1 - x0) // passo))
    p = (x1 - x0) / n
    for i in range(n):
        xs.append(x0 + p * (i + 0.5))
    return xs


class TelhadoMixin:
    def _telhado_inclinado(self, ang_deg):
        W, D = self.W, self.D
        ang = math.radians(ang_deg)
        meio = D / 2 + 0.4
        subida = meio * math.tan(ang)
        comp = math.hypot(meio, subida) + 0.4
        y_ridge = self.topo + subida
        cy = (self.topo + y_ridge) / 2 + 0.02
        self.add("telhado_f", "box", (0, cy, meio / 2), [W + 0.8, 0.09, comp], "mat_telhado", rot=(ang_deg, 0, 0))
        self.add("telhado_t", "box", (0, cy, -meio / 2), [W + 0.8, 0.09, comp], "mat_telhado", rot=(-ang_deg, 0, 0))
        self.add("cumeeira", "box", (0, y_ridge + 0.06, 0), [W + 0.84, 0.12, 0.3], "mat_telhado")
        fatias = max(12, math.ceil(D / 0.5))
        queda = (D / fatias / 2) * math.tan(ang) + 0.05
        for sx in (-1, 1):
            for i in range(fatias):
                zc = -D / 2 + D * (i + 0.5) / fatias
                h = subida * (1 - abs(zc) / (D / 2)) - queda
                if h < 0.04:
                    continue
                self.add("empena", "box", (sx * (W / 2 - 0.075), self.topo + h / 2, zc),
                         [0.15, h, D / fatias], "mat_parede")

    def _laje_platibanda(self, ph=0.9, caixa=True):
        W, D = self.W, self.D
        self.add("laje", "box", (0, self.topo + 0.05, 0), [W + 0.3, 0.1, D + 0.3], "mat_pedra")
        self.add("plat_f", "box", (0, self.topo + ph / 2, D / 2 - 0.1), [W, ph, 0.2], "mat_parede")
        self.add("plat_t", "box", (0, self.topo + ph / 2, -D / 2 + 0.1), [W, ph, 0.2], "mat_parede")
        self.add("plat_e", "box", (-W / 2 + 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
        self.add("plat_d", "box", (W / 2 - 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
        if caixa:
            self.add("caixa_agua", "cylinder", (W / 2 - 1.4, self.topo + 0.45, -D / 2 + 1.4),
                     [1.1, 0.7, 1.1], "mat_agua_azul", "acessorio")

    def _porta_dupla(self, x, y0, z, lado=1, w=1.8, h=2.3):
        self.add("folha_dupla", "box", (x, y0 + h / 2, z), [w, h, 0.06], "mat_esquadria")
        for dx in (-0.14, 0.14):
            self.add("puxador", "box", (x + dx, y0 + 1.1, z + lado * 0.08), [0.05, 0.7, 0.05],
                     "mat_pedra", "acessorio")

    def _marquise_colunas(self, x, z_front, my, larg=2.8, prof=1.6):
        W = self.W
        self.add("marquise", "box", (x, my, z_front + prof / 2 - 0.15),
                 [larg, 0.1, prof], "mat_pedra")
        for dx in (-larg / 2 + 0.15, larg / 2 - 0.15):
            # coluna ate o chao (y=0) com sapata — nunca flutua
            self.add("coluna", "cylinder", (x + dx, my / 2, z_front + prof - 0.25),
                     [0.14, my, 0.14], "mat_esquadria")
            self.add("sapata", "box", (x + dx, 0.075, z_front + prof - 0.25),
                     [0.34, 0.15, 0.34], "mat_pedra")


class EscolaGen(TelhadoMixin, Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.D = min(self.D, 14.0)  # corpo principal menor: o restante da profundidade vira ginásio anexo (v2)
        self.plinto = 0.15
        self.pavimentos = 2 if rec["perfil_estilo"] != "periferia" else self.rng.randint(1, 2)
        self.pe = 3.2 + 2.9 * (self.pavimentos - 1)
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D = self.W, self.D
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.5, self.plinto, D + 0.5], "mat_pedra")
        frente, fund, lat_e, lat_d = [(0, 1.8, 0.0, 2.3)], [(W / 3, 0.9, 0.0, 2.1)], [], []
        jf, jb = [], []
        for andar in range(self.pavimentos):
            base = 0.0 if andar == 0 else 3.2 + 2.9 * (andar - 1)
            for jx in _janelas_ritmo(-W / 2 + 0.9, W / 2 - 0.9, 2.4, 1.5):
                if andar == 0 and abs(jx) < 1.8:
                    continue
                frente.append((jx, 1.5, base + 1.0, 1.4)); jf.append((jx, base))
                if abs(jx - W / 3) > 1.5 or andar:
                    fund.append((jx, 1.3, base + 1.0, 1.3)); jb.append((jx, base))
            if D >= 5:
                lat_e.append((0, 1.2, base + 1.0, 1.3)); jf.append(("lat_e", base))
                lat_d.append((0, 1.2, base + 1.0, 1.3)); jf.append(("lat_d", base))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fund, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx, base in jf:
            if isinstance(jx, str):
                continue
            self.janela("x", D / 2, jx, 1.5, base + 1.0, 1.4, lado=-1)
        for jx, base in jb:
            self.janela("x", -D / 2, jx, 1.3, base + 1.0, 1.3, lado=1)
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        self._porta_dupla(0, self.plinto, D / 2)
        self.add("folha_servico", "box", (W / 3, self.plinto + 1.05, -D / 2), [0.9, 2.1, 0.06], "mat_porta")
        self.add_handle(W / 3 + 0.28, self.plinto + 1.0, -D / 2 - 0.06)
        self._marquise_colunas(0, D / 2, self.plinto + 2.7)
        # faixa de letreiro entre pavimentos, acima da marquise (placa lisa:
        # texto e da passada de acabamento/POI) — nunca sobre janelas (UPD-237)
        self.add("faixa_letreiro", "box", (0, self.plinto + 3.02, D / 2 + 0.08),
                 [min(W * 0.6, 6.0), 0.6, 0.1], "mat_esquadria", "ornamento")
        # ---- v2 UPD-238: ginasio anexo nos fundos, fiadas/pilastras, descidas, ventilacao da cobertura ----
        gw = W * 0.72; gz = -D / 2 - 1.25
        self.volume_solido("ginasio", 0, gz, gw, 5.4, 2.5, y0=0.05)
        self.add("ginasio_telhado", "box", (0, 0.05 + 5.4 + 0.2, gz), [gw + 0.6, 0.09, 3.1], "mat_telhado", rot=(8, 0, 0))
        for sx in (-1, 1):
            self.janela("z", sx * gw / 2, gz, 2.2, 1.05, 2.6, lado=-sx)
        for gx in (-gw / 4, gw / 4):
            self.janela("x", gz - 1.25, gx, 1.6, 1.05, 2.0, lado=1)
        self.porta_aplicada(0, gz - 1.28, 0.05, w=1.2, h=2.2, lado=-1, mat="mat_esquadria")
        for andar in range(self.pavimentos):
            base = 0.0 if andar == 0 else 3.2 + 2.9 * (andar - 1)
            self.faixa_pavimento(self.plinto + base + 0.12, fundos=False, laterais=True)
        centros = _janelas_ritmo(-W / 2 + 0.9, W / 2 - 0.9, 2.4, 1.5)
        limites = [-W / 2 + 0.35] + [(a + b) / 2 for a, b in zip(centros, centros[1:])] + [W / 2 - 0.35]
        self.pilastras_frente([x for x in limites if abs(x) > 1.3])
        if self.rec["perfil_estilo"] == "centro_moderno":
            self._laje_platibanda()
            self.add("hvac", "box", (-W / 4, self.topo + 0.1 + 0.35, -D / 5), [1.9, 0.7, 1.2], "mat_esquadria", "acessorio")
            self.add("hvac_vent", "cylinder", (-W / 4, self.topo + 0.1 + 0.85, -D / 5), [0.5, 0.3, 0.5], "mat_pedra", "acessorio")
        else:
            self._telhado_2aguas()
            self.descidas()
            meio = D / 2 + 0.4; y_ridge = self.topo + meio * math.tan(math.radians(18))
            for vx in (-W / 5, W / 5):
                self.add("vent_telhado", "cylinder", (vx, y_ridge + 0.35, 0), [0.45, 0.9, 0.45], "mat_esquadria", "acessorio")
                self.add("vent_capa", "cone", (vx, y_ridge + 0.95, 0), [0.7, 0.35, 0.7], "mat_esquadria", "acessorio")


class PostoGen(TelhadoMixin, Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.D = min(self.D, 14.0)
        self.plinto = 0.15
        self.pavimentos = self.rng.choice([1, 2])
        self.pe = 3.4 + 2.8 * (self.pavimentos - 1)
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D = self.W, self.D
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.5, self.plinto, D + 0.5], "mat_pedra")
        frente, fund, lat_e, lat_d = [(0, 1.2, 0.0, 2.3)], [], [], []
        jf, jb = [], []
        for andar in range(self.pavimentos):
            base = 0.0 if andar == 0 else 3.4 + 2.8 * (andar - 1)
            for jx in _janelas_ritmo(-W / 2 + 0.9, W / 2 - 0.9, 2.6, 1.8):
                if abs(jx) < 1.6:
                    continue  # eixo central livre: porta no terreo, faixa da cruz acima (UPD-237)
                frente.append((jx, 1.8, base + 0.9, 1.5)); jf.append((jx, base))
                fund.append((jx, 1.4, base + 0.9, 1.3)); jb.append((jx, base))
            if D >= 5:
                lat_e.append((0, 1.2, base + 0.9, 1.3)); lat_d.append((0, 1.2, base + 0.9, 1.3))
        fund.insert(0, (W / 4, 0.9, 0.0, 2.1))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fund, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx, base in jf:
            self.janela("x", D / 2, jx, 1.8, base + 0.9, 1.5, lado=-1)
        for jx, base in jb:
            self.janela("x", -D / 2, jx, 1.4, base + 0.9, 1.3, lado=1)
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        self.add("folha", "box", (0, self.plinto + 1.15, D / 2), [1.2, 2.3, 0.06], "mat_porta")
        self.add_handle(0.35, self.plinto + 1.05, D / 2 + 0.06)
        self.add("folha_servico", "box", (W / 4, self.plinto + 1.05, -D / 2), [0.9, 2.1, 0.06], "mat_porta")
        self.add_handle(W / 4 + 0.28, self.plinto + 1.0, -D / 2 - 0.06)
        self._marquise_colunas(0, D / 2, self.plinto + 2.6, larg=3.2, prof=1.8)
        # cruz geometrica sobre faixa branca (simbolo de saude, sem texto)
        by = self.topo - 0.42
        self.add("faixa_cruz", "box", (0, by, D / 2 + 0.07), [2.2, 0.8, 0.08], "mat_pedra", "ornamento")
        self.add("cruz_v", "box", (0, by, D / 2 + 0.13), [0.28, 0.62, 0.05], "mat_cruz", "ornamento")
        self.add("cruz_h", "box", (0, by, D / 2 + 0.13), [0.62, 0.28, 0.05], "mat_cruz", "ornamento")
        # ---- v2 UPD-238: anexo de servico/ambulancia, HVAC na laje, canteiros, fiadas, pilastras ----
        self.patamar_frontal(prof=1.8)
        anx_x = -W / 5
        self.volume_solido("anexo_servico", anx_x, -D / 2 - 0.5, 4.0, 3.0, 2.0, y0=0.05)
        self.add("anexo_laje", "box", (anx_x, 0.05 + 3.0 + 0.06, -D / 2 - 0.5), [4.4, 0.12, 2.4], "mat_pedra")
        self.porta_aplicada(anx_x - 1.0, -D / 2 - 1.53, 0.05, w=1.4, h=2.3, lado=-1, mat="mat_esquadria")
        self.janela("x", -D / 2 - 1.5, anx_x + 0.9, 1.3, 0.85, 1.2, lado=1)
        self.janela("z", anx_x + 2.0, -D / 2 - 0.5, 1.4, 0.95, 1.3, lado=-1)
        for sx in (-1, 1):
            px = sx * (W / 2 - 1.1)
            self.add("canteiro", "box", (px, 0.11 + 0.225, D / 2 + 1.35), [1.4, 0.45, 0.45], "mat_pedra", "acessorio")
            self.add("arbusto", "sphere", (px, 0.11 + 0.45 + 0.3, D / 2 + 1.35), [0.95, 0.7, 0.95], "mat_campo", "ornamento")
        for andar in range(self.pavimentos):
            base = 0.0 if andar == 0 else 3.4 + 2.8 * (andar - 1)
            self.faixa_pavimento(self.plinto + base + 0.12, fundos=False)
        self.pilastras_frente([-W / 2 + 0.35, W / 2 - 0.35])
        self._laje_platibanda()
        for hx in (-W / 4, W / 5):
            self.add("hvac", "box", (hx, self.topo + 0.1 + 0.35, -D / 5), [1.7, 0.7, 1.1], "mat_esquadria", "acessorio")
            self.add("hvac_vent", "cylinder", (hx, self.topo + 0.1 + 0.85, -D / 5), [0.45, 0.3, 0.45], "mat_pedra", "acessorio")


class IgrejaGen(TelhadoMixin, Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.W = max(8.0, self.W - 3.0)  # nave central menor: as naves laterais ocupam o restante (v2)
        self.D = min(self.D, 24.0)
        self.plinto = 0.3
        self.pe = 9.0
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D = self.W, self.D
        torre_x = -W / 4
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.6, self.plinto, D + 0.6], "mat_pedra")
        frente = [(0, 1.8, 0.0, 2.6), (0, 2.2, 5.6, 2.2)]  # porta + rosacea
        fund = [(0, 1.2, 0.0, 2.2), (0, 1.2, 2.4, 3.2)]
        lat_e, lat_d = [], []
        for i in range(3):
            cz = -D / 4 + i * D / 4
            lat_e.append((cz, 1.1, 2.2, 3.6)); lat_d.append((cz, 1.1, 2.2, 3.6))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fund, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        self.janela("x", -D / 2, 0, 1.2, 2.4, 3.2, lado=1)
        # rosacea: disco de vidro + moldura + cruz de verganha sobre a porta
        ry = self.plinto + 5.6 + 1.1
        self.add("rosacea", "cylinder", (0, ry, D / 2), [2.2, 0.14, 2.2], "mat_vidro_cenario", "vidro", rot=(90, 0, 0))
        self.add("rosacea_mold", "torus", (0, ry, D / 2 + 0.06), [2.45, 0.16, 2.45], "mat_esquadria", "ornamento", rot=(90, 0, 0))
        self.add("rosacea_v", "box", (0, ry, D / 2 + 0.08), [0.1, 2.2, 0.05], "mat_esquadria", "acessorio")
        self.add("rosacea_h", "box", (0, ry, D / 2 + 0.08), [2.2, 0.1, 0.05], "mat_esquadria", "acessorio")
        self._porta_dupla(0, self.plinto, D / 2, w=1.8, h=2.6)
        self.add("folha_fundos", "box", (0, self.plinto + 1.1, -D / 2), [1.2, 2.2, 0.06], "mat_porta")
        self.add_handle(0.38, self.plinto + 1.05, -D / 2 - 0.06)
        # escadaria frontal larga (3 degraus sob a porta)
        for i in range(3):
            self.add("degrau", "box", (0, self.plinto - 0.1 * (i + 1) + 0.05, D / 2 + 0.3 + 0.3 * i),
                     [3.0, 0.1, 0.3], "mat_pedra")
        # torre sineira encostada na frente (nasce do chao, capitel conico, cruz assentada)
        th = self.topo + 3.4
        self.add("torre", "box", (torre_x, th / 2, D / 2 + 0.35), [2.6, th, 1.1], "mat_parede")
        self.add("sineira", "box", (torre_x, th - 1.0, D / 2 + 0.93), [1.5, 1.5, 0.06], "mat_painel_escuro", "vidro")
        self.add("sineira_mold", "box", (torre_x, th - 1.0, D / 2 + 0.96), [1.7, 0.12, 0.05], "mat_esquadria")
        self.add("capitel", "cone", (torre_x, th + 0.6, D / 2 + 0.35), [3.2, 1.2, 1.7], "mat_telhado")
        cy = th + 1.2
        self.add("cruz_torre_v", "box", (torre_x, cy + 0.45, D / 2 + 0.35), [0.09, 0.9, 0.09], "mat_esquadria", "ornamento")
        self.add("cruz_torre_h", "box", (torre_x, cy + 0.62, D / 2 + 0.35), [0.55, 0.09, 0.09], "mat_esquadria", "ornamento")
        # contrafortes nas laterais encostados na parede
        for sx in (-1, 1):
            for i in range(3):
                cz = -D / 4 + i * D / 4
                self.add("contraforte", "box", (sx * (W / 2 + 0.3), (self.plinto + 5.0) / 2, cz),
                         [0.6, self.plinto + 5.0, 0.8], "mat_parede")
        # ---- v2 UPD-238: naves laterais baixas, abside semicircular, torrezinhas de canto, faixa da nave ----
        ad = D * 0.68; acz = -D * 0.05
        for sx in (-1, 1):
            acx = sx * (W / 2 + 1.0)
            self.volume_solido("nave_lat", acx, acz, 2.0, 5.2, ad, y0=self.plinto)
            self.add("nave_telhado", "box", (acx, self.plinto + 5.2 + 0.22, acz),
                     [2.7, 0.09, ad + 0.4], "mat_telhado", rot=(0, 0, -12 if sx > 0 else 12))
            self.add("nave_fascia", "box", (sx * (W / 2 + 2.02), self.plinto + 5.0, acz),
                     [0.1, 0.35, ad + 0.4], "mat_pedra", "ornamento")
            for wz in (acz - ad / 4, acz, acz + ad / 4):
                self.janela("z", sx * (W / 2 + 2.0), wz, 1.1, 1.7, 2.8, lado=-sx)
            tz = acz + ad / 2 - 0.3
            self.add("torrezinha", "box", (sx * (W / 2 + 0.6), self.plinto + 5.2 + 0.45, tz),
                     [0.55, 1.1, 0.55], "mat_parede")
            self.add("torrezinha_cap", "cone", (sx * (W / 2 + 0.6), self.plinto + 5.2 + 1.25, tz),
                     [0.8, 0.6, 0.8], "mat_telhado", "acessorio")
        self.add("abside", "cylinder", (0, self.plinto + 2.6, -D / 2 - 0.7), [4.4, 5.2, 4.4], "mat_parede")
        self.add("abside_telhado", "cone", (0, self.plinto + 5.2 + 0.85, -D / 2 - 0.7), [5.0, 1.7, 5.0], "mat_telhado")
        self.faixa_pavimento(self.plinto + 4.9, fundos=False, laterais=False)
        self._telhado_inclinado(32)


class TeatroGen(TelhadoMixin, Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.D = min(self.D, 18.0)
        self.plinto = 0.15
        self.pe = 10.0
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D = self.W, self.D
        frente = [(0, 2.0, 0.0, 2.6)]
        fundos = [(W / 4, 1.0, 0.0, 2.2)]
        lat_e = [(0, 1.0, 1.2, 1.6)]; lat_d = [(0, 1.0, 1.2, 1.6)]
        for i in range(max(2, int(W // 3))):
            jx = -W / 2 + 1.2 + i * ((W - 2.4) / max(int(W // 3) - 1, 1))
            frente.append((jx, 1.2, self.pe - 1.7, 0.9))  # janelas de ventilacao da torre de cena
        frente.append((-W / 3, 1.3, 4.2, 2.2)); frente.append((W / 3, 1.3, 4.2, 2.2))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fundos, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx, w, s, h in [f for f in frente if f[2] > 0]:
            self.janela("x", D / 2, jx, w, s, h, lado=-1)
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        self._porta_dupla(0, self.plinto, D / 2, w=2.0, h=2.6)
        self.add("folha_cena", "box", (W / 4, self.plinto + 1.1, -D / 2), [1.0, 2.2, 0.06], "mat_porta")
        self.add_handle(W / 4 + 0.3, self.plinto + 1.05, -D / 2 - 0.06)
        # cartazes laterais do foyer: painel escuro com moldura encostado na parede
        for sx in (-1, 1):
            px = sx * (W / 2 - 1.6)
            self.add("cartaz", "box", (px, self.plinto + 1.5, D / 2 + 0.05), [1.3, 2.0, 0.06], "mat_painel_escuro", "acessorio")
            self.add("cartaz_mold_t", "box", (px, self.plinto + 2.55, D / 2 + 0.06), [1.5, 0.1, 0.06], "mat_esquadria")
            self.add("cartaz_mold_b", "box", (px, self.plinto + 0.45, D / 2 + 0.06), [1.5, 0.1, 0.06], "mat_esquadria")
        # marquise generosa sobre colunas ate o chao + faixa luminosa lisa no alto
        self._marquise_colunas(0, D / 2, self.plinto + 3.1, larg=min(W * 0.8, 8.0), prof=2.0)
        self.add("faixa_marq", "box", (0, self.plinto + 3.55, D / 2 + 0.08),
                 [min(W * 0.8, 8.0), 0.8, 0.1], "mat_esquadria", "ornamento")
        # placa perpendicular (lamina) na quina, com braco apoiado na parede
        lx = W / 2 - 0.4
        self.add("lamina", "box", (lx + 0.45, self.plinto + 4.4, D / 2 + 0.05), [0.12, 2.2, 1.1], "mat_esquadria", "ornamento")
        self.add("lamina_braco", "box", (lx + 0.2, self.plinto + 5.3, D / 2 + 0.35), [0.55, 0.08, 0.08], "mat_esquadria", "acessorio")
        # torre de cena: volume mais alto nos fundos (nasce do chao, laje propria)
        tw, td, th = W * 0.62, D * 0.38, self.topo + 3.0
        self.add("torre_cena", "box", (0, th / 2, -D / 2 + td / 2 - 0.05), [tw, th, td], "mat_parede")
        self.add("torre_cena_laje", "box", (0, th + 0.06, -D / 2 + td / 2 - 0.05), [tw + 0.3, 0.12, td + 0.3], "mat_pedra")
        # ---- v2 UPD-238: foyer projetado c/ vidro+porta aplicados, bilheterias, anexo de cena, ventilacao ----
        fw = min(W * 0.55, 7.0)
        self.volume_solido("foyer", 0, D / 2 + 0.7, fw, 4.4, 1.4, y0=self.plinto)
        self.add("foyer_teto", "box", (0, self.plinto + 4.4 + 0.06, D / 2 + 0.8), [fw + 0.3, 0.12, 2.0], "mat_pedra")
        self.porta_aplicada(0, D / 2 + 1.42, self.plinto, w=1.8, h=2.6, lado=1, mat="mat_esquadria")
        for gx in (-(fw / 4 + 0.7), fw / 4 + 0.7):
            self.janela("x", D / 2 + 1.4, gx, 1.3, 0.55, 2.2, lado=-1)
        for sx in (-1, 1):
            bx = sx * (fw / 2 + 1.05)
            self.volume_solido("bilheteria", bx, D / 2 + 0.8, 1.5, 2.5, 1.3, y0=0.0)
            self.add("bilheteria_teto", "box", (bx, 2.56, D / 2 + 0.8), [1.8, 0.12, 1.6], "mat_telhado")
            self.janela("x", D / 2 + 1.45, bx, 1.1, 1.05, 0.9, lado=-1)
        anx_x = W / 5
        self.volume_solido("anexo_cena", anx_x, -D / 2 - 0.5, 4.0, 4.0, 2.0, y0=0.05)
        self.add("anexo_laje", "box", (anx_x, 0.05 + 4.0 + 0.06, -D / 2 - 0.5), [4.4, 0.12, 2.4], "mat_pedra")
        self.porta_aplicada(anx_x - 0.9, -D / 2 - 1.53, 0.05, w=1.2, h=2.3, lado=-1, mat="mat_esquadria")
        self.janela("x", -D / 2 - 1.5, anx_x + 0.9, 1.2, 1.4, 1.2, lado=1)
        for vx in (-tw / 4, 0.0, tw / 4):  # aberturas altas da torre de cena voltadas ao foyer internalizado
            self.add("torre_vent", "box", (vx, self.topo + 1.5, -D / 2 + td - 0.01), [1.2, 1.5, 0.07], "mat_painel_escuro", "vidro")
        for hx in (-W / 4, W / 4):
            self.add("hvac", "box", (hx, self.topo + 0.1 + 0.3, D / 6), [1.4, 0.6, 0.9], "mat_esquadria", "acessorio")
        self.patamar_frontal(larg=min(W * 0.8, 8.0), prof=2.0)
        self._laje_platibanda(caixa=False)


class MuseuGen(TelhadoMixin, Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.W = max(8.0, self.W - 3.0)  # corpo central menor: alas laterais ocupam o restante (v2)
        self.D = min(self.D, 16.0)
        self.plinto = 0.45
        self.pe = 7.0
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D = self.W, self.D
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.6, self.plinto, D + 0.6], "mat_pedra")
        frente = [(0, 1.8, 0.0, 2.6)]
        fund = [(0, 1.0, 0.0, 2.1)]
        lat_e, lat_d = [], []
        for andar, base in ((0, 0.0), (1, 3.8)):
            for jx in _janelas_ritmo(-W / 2 + 1.0, W / 2 - 1.0, 2.8, 1.3):
                if andar == 0 and abs(jx) < 1.8:
                    continue
                frente.append((jx, 1.3, base + 1.1, 1.5))
                fund.append((jx, 1.2, base + 1.1, 1.4))
            if D >= 5:
                lat_e.append((0, 1.2, base + 1.1, 1.4)); lat_d.append((0, 1.2, base + 1.1, 1.4))
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fund, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx, w, s, h in [f for f in frente if f[2] > 0]:
            self.janela("x", D / 2, jx, w, s, h, lado=-1)
        for jx, w, s, h in [f for f in fund if f[2] > 0]:
            self.janela("x", -D / 2, jx, w, s, h, lado=1)
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        self._porta_dupla(0, self.plinto, D / 2, w=1.8, h=2.6)
        self.add("folha_fundos", "box", (0, self.plinto + 1.05, -D / 2), [1.0, 2.1, 0.06], "mat_porta")
        self.add_handle(0.32, self.plinto + 1.0, -D / 2 - 0.06)
        # escadaria frontal + portico classico: colunas sobre o plinto, entablamento e frontao
        pw = min(W * 0.74, 10.0)
        for i in range(3):
            self.add("degrau", "box", (0, self.plinto - 0.15 * (i + 1) + 0.075,
                     D / 2 + 2.6 - 0.3 * i), [pw + 0.6, 0.15, 0.3], "mat_pedra")
        self.add("varanda", "box", (0, self.plinto - 0.06, D / 2 + 1.55), [pw + 0.4, 0.12, 3.1], "mat_pedra")
        col_top = self.plinto + 4.6
        for i in range(4):
            cx = -pw / 2 + 0.4 + i * ((pw - 0.8) / 3)
            self.add("coluna_portico", "cylinder", (cx, (self.plinto + col_top) / 2, D / 2 + 2.9),
                     [0.36, col_top - self.plinto, 0.36], "mat_pedra")
            self.add("capitel", "box", (cx, col_top - 0.1, D / 2 + 2.9), [0.5, 0.2, 0.5], "mat_pedra")
        self.add("entablamento", "box", (0, col_top + 0.25, D / 2 + 2.9), [pw + 0.5, 0.5, 1.2], "mat_pedra")
        self.add("friso", "box", (0, col_top + 0.55, D / 2 + 2.9), [pw + 0.3, 0.12, 1.0], "mat_esquadria")
        # frontao assentado sobre o friso em degraus cheios (prisma lia como arco no bake)
        fw = pw + 0.3
        fy = col_top + 0.61
        for i, frac in enumerate((1.0, 0.74, 0.48, 0.24)):
            self.add("frontao", "box", (0, fy + 0.18 + i * 0.36, D / 2 + 2.9),
                     [fw * frac, 0.36, 1.0], "mat_parede")
        self.add("cornija", "box", (0, self.topo - 0.12, D / 2 + 0.06), [W + 0.2, 0.24, 0.12], "mat_pedra", "ornamento")
        # ---- v2 UPD-238: alas laterais baixas, anexo tecnico, claraboia sobre a cumeeira ----
        wd = D * 0.72; wz = -D / 6
        for sx in (-1, 1):
            acx = sx * (W / 2 + 1.1)
            self.volume_solido("ala_museu", acx, wz, 2.2, 4.8, wd, y0=self.plinto)
            self.add("ala_telhado", "box", (acx, self.plinto + 4.8 + 0.2, wz),
                     [2.9, 0.09, wd + 0.4], "mat_telhado", rot=(0, 0, -10 if sx > 0 else 10))
            for wz2 in (wz - wd / 4, wz + wd / 4):
                self.janela("z", sx * (W / 2 + 2.2), wz2, 1.3, 1.1, 1.6, lado=-sx)
                self.janela("z", sx * (W / 2 + 2.2), wz2, 1.1, 3.4, 1.0, lado=-sx)
        self.volume_solido("anexo_tecnico", 0, -D / 2 - 0.5, 4.0, 3.2, 2.0, y0=0.05)
        self.add("anexo_laje", "box", (0, 0.05 + 3.2 + 0.06, -D / 2 - 0.5), [4.4, 0.12, 2.4], "mat_pedra")
        self.porta_aplicada(-0.9, -D / 2 - 1.53, 0.05, w=1.2, h=2.3, lado=-1, mat="mat_esquadria")
        self.janela("x", -D / 2 - 1.5, 0.9, 1.2, 0.9, 1.1, lado=1)
        self.faixa_pavimento(self.plinto + 3.7, fundos=False, laterais=False)
        self.pilastras_frente([-W / 2 + 0.35, W / 2 - 0.35])
        self._telhado_2aguas()
        meio = D / 2 + 0.4; sub = meio * math.tan(math.radians(18)); z_sk = -D / 6
        y_sk = self.topo + sub * (1 - abs(z_sk) / (D / 2))
        self.add("claraboia", "box", (0, y_sk - 0.1 + 0.33, z_sk), [W * 0.45, 0.65, 1.5], "mat_telhado")
        self.add("claraboia_capa", "box", (0, y_sk + 0.6, z_sk), [W * 0.45 + 0.4, 0.09, 1.9], "mat_esquadria", "acessorio")
        self.add("claraboia_vidro", "box", (0, y_sk + 0.28, z_sk - 0.76), [W * 0.45 - 0.4, 0.4, 0.05], "mat_vidro_cenario", "vidro")


class IndustriaGen(GalpaoGen):
    def gerar(self):
        super().gerar()
        W, D = self.W, self.D
        zc = -D / 4
        if self.duas_aguas:
            ang = math.radians(18); meio = D / 2 + 0.4
            subida = meio * math.tan(ang)
            y_sup = self.topo + subida * (1 - abs(zc) / (D / 2))
        else:
            comp = D + 0.8; subida = comp * math.tan(math.radians(10))
            y_sup = self.topo + subida * (0.5 - zc / comp)
        # chamine industrial assentada na cobertura (base embutida 0.4 m) + anel e capa
        ch_h = 4.0
        self.add("chamine", "cylinder", (W / 4, y_sup - 0.4 + ch_h / 2, zc),
                 [1.1, ch_h, 1.1], "mat_telhado")
        self.add("chamine_anel", "torus", (W / 4, y_sup + ch_h - 0.75, zc), [1.3, 0.18, 1.3], "mat_esquadria", "acessorio")
        self.add("chamine_capa", "cone", (W / 4, y_sup - 0.4 + ch_h + 0.25, zc), [1.5, 0.6, 1.5], "mat_esquadria", "acessorio")
        # respiros de telhado menores
        for dx in (-W / 4, 0):
            self.add("respiro", "cylinder", (dx, y_sup - 0.2 + 0.55, D / 5),
                     [0.5, 1.3, 0.5], "mat_esquadria", "acessorio")
            self.add("respiro_capa", "cone", (dx, y_sup + 0.2, D / 5), [0.75, 0.4, 0.75], "mat_esquadria", "acessorio")
        # ---- v2 UPD-238: casa de caldeiras anexa c/ chamine propria, tanque horizontal sobre selas, tubulacao ----
        acx = -W / 5
        self.volume_solido("caldeira", acx, -D / 2 - 0.5, 4.5, 3.2, 2.0, y0=0.05)
        self.add("caldeira_laje", "box", (acx, 0.05 + 3.2 + 0.06, -D / 2 - 0.5), [4.9, 0.12, 2.4], "mat_telhado")
        self.porta_aplicada(acx - 1.3, -D / 2 - 1.53, 0.05, w=1.2, h=2.3, lado=-1, mat="mat_esquadria")
        self.janela("x", -D / 2 - 1.5, acx + 0.9, 1.3, 0.9, 1.2, lado=1)
        self.add("chamine_calderia", "cylinder", (acx + 1.5, 3.25 + 1.3, -D / 2 - 0.5), [0.7, 2.6, 0.7], "mat_telhado")
        self.add("chamine_calderia_cap", "cone", (acx + 1.5, 3.25 + 2.6 + 0.25, -D / 2 - 0.5), [1.0, 0.5, 1.0], "mat_esquadria", "acessorio")
        tx = acx - 0.7
        for dx in (-0.9, 0.9):
            self.add("sela_tanque", "box", (tx + dx, 3.25 + 0.18, -D / 2 - 0.5), [0.45, 0.36, 0.85], "mat_pedra", "acessorio")
        self.add("tanque", "cylinder", (tx, 3.25 + 0.36 + 0.55, -D / 2 - 0.5), [1.1, 2.6, 1.1], "mat_esquadria", "acessorio", rot=(0, 0, 90))
        self.add("tubo_subida", "cylinder", (tx, 5.1, -D / 2 - 0.25), [0.16, 3.8, 0.16], "mat_esquadria", "acessorio")
        for gy in (4.2, 5.8):
            self.add("grampo_tubo", "box", (tx, gy, -D / 2 - 0.12), [0.08, 0.08, 0.3], "mat_esquadria", "acessorio")
        self.add("tubo_conexao", "box", (tx, 6.9, -D / 2 + 0.3), [0.16, 0.16, 1.2], "mat_esquadria", "acessorio")


class EstadioGen(Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.W, self.D = 96.0, 64.0
        self.a, self.b = 46.0, 30.0
        self.plinto = 0.0
        self.pe = 6.0
        self.topo = self.pe

    def _yaw_tangente(self, t, a, b):
        dx, dz = -a * math.sin(t), b * math.cos(t)
        return math.degrees(math.atan2(-dz, dx))

    def gerar(self):
        a, b = self.a, self.b
        self.add("plataforma", "box", (0, 0.1, 0), [2 * a + 14, 0.2, 2 * b + 14], "mat_pedra")
        self.add("gramado", "box", (0, 0.26, 0), [2 * a * 0.72, 0.12, 2 * b * 0.72], "mat_campo")
        # ---- v2 UPD-238: marcacoes do campo + traves apoiadas no gramado ----
        fw_, fd_ = 2 * a * 0.72, 2 * b * 0.72
        self.add("linha_central", "box", (0, 0.34, 0), [0.3, 0.05, fd_ * 0.92], "mat_branco", "acessorio")
        self.add("circulo_central", "torus", (0, 0.34, 0), [9.0, 0.07, 9.0], "mat_branco", "acessorio")
        for sx in (-1, 1):
            ex = sx * (fw_ / 2 - 4.5)
            self.add("linha_area", "box", (ex, 0.34, 0), [0.25, 0.05, 14.0], "mat_branco", "acessorio")
            for sz in (-1, 1):
                self.add("linha_area_lat", "box", (ex - sx * 2.25, 0.34, sz * 7.0), [4.5, 0.05, 0.25], "mat_branco", "acessorio")
            gx = sx * (fw_ / 2 - 1.2)
            for gz in (-3.65, 3.65):
                self.add("trave_poste", "cylinder", (gx, 0.32 + 0.65, gz), [0.14, 1.3, 0.14], "mat_branco", "acessorio")
            self.add("trave_topo", "box", (gx, 0.32 + 1.3, 0), [0.14, 0.14, 7.45], "mat_branco", "acessorio")
        n = 28
        per = 2 * math.pi * math.sqrt((a * a + b * b) / 2)
        seg = per / n
        # v2: arquibancadas em 3 tiers escalonados (corpo do tier + faixa de assentos no topo)
        def junto_ao_eixo(t):
            return min(abs((t - k + math.pi) % (2 * math.pi) - math.pi) for k in (0, math.pi / 2, math.pi, 3 * math.pi / 2))
        for camada, escala, alt, mat, y0p in (("anel_ext", 1.0, 6.0, "mat_parede", 0.2),
                                              ("tier1", 0.94, 2.0, "mat_pedra", 0.2),
                                              ("tier2", 0.885, 3.4, "mat_parede", 0.2),
                                              ("tier3", 0.83, 4.8, "mat_pedra", 0.2),
                                              ("anel_int", 0.86, 1.0, "mat_pedra", 0.2)):
            aa, bb = a * escala, b * escala
            for i in range(n):
                t = 2 * math.pi * i / n
                dist = abs((t - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)
                if camada == "anel_ext" and dist < 0.16:
                    continue  # vao de entrada na frente (+Z)
                if camada.startswith("tier") and junto_ao_eixo(t) < 0.09:
                    continue  # vomitorios nos 4 eixos
                x, z = aa * math.cos(t), bb * math.sin(t)
                yaw = self._yaw_tangente(t, aa, bb)
                self.add(camada, "box", (x, y0p + alt / 2, z), [seg * escala * 1.12, alt, 0.7],
                         mat, rot=(0, yaw, 0))
                if camada == "anel_ext":
                    self.add("platibanda_anel", "box", (x, y0p + alt + 0.12, z),
                             [seg * 1.12, 0.24, 1.0], "mat_pedra", rot=(0, yaw, 0))
                if camada.startswith("tier"):
                    cor = "mat_assento_vm" if (i + len(camada)) % 2 == 0 else "mat_assento_az"
                    self.add("assentos", "box", (x * 0.985, y0p + alt + 0.11, z * 0.985),
                             [seg * escala * 1.12, 0.22, 1.15], cor, rot=(0, yaw, 0))
        # escadas radiais nos vomitorios: degraus descendo do tier3 ao campo, apoiados no corpo dos tiers
        for t0 in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            yaw_r = math.degrees(math.atan2(-math.sin(t0), math.cos(t0)))
            for s_ in range(3):
                esc = 0.96 - 0.06 * s_
                self.add("degrau_vomitorio", "box",
                         (a * esc * math.cos(t0), 0.6 + s_ * 1.5 + 0.6, b * esc * math.sin(t0)),
                         [2.4, 0.35, 1.5], "mat_pedra", rot=(0, yaw_r, 0))
        # pista: aneis planos entre gramado e arquibancada interna
        for i in range(n):
            t = 2 * math.pi * i / n
            x, z = (a * 0.80) * math.cos(t), (b * 0.80) * math.sin(t)
            yaw = self._yaw_tangente(t, a * 0.80, b * 0.80)
            self.add("pista", "box", (x, 0.23, z), [seg * 0.8, 0.06, 3.2], "mat_pista", rot=(0, yaw, 0))
        # pilares do vao de entrada + bilheterias assentadas no chao
        for sx in (-1, 1):
            self.add("pilarm_vazio", "box", (sx * a * 0.14, 3.2, b + 0.35), [0.8, 6.4, 0.8], "mat_parede")
            bx = sx * (a * 0.14 + 2.2)
            self.add("bilheteria", "box", (bx, 1.5, b + 2.4), [2.2, 2.6, 2.0], "mat_parede")
            self.add("bilheteria_teto", "box", (bx, 2.9, b + 2.4), [2.6, 0.15, 2.4], "mat_telhado")
            self.add("bilheteria_janela", "box", (bx, 1.7, b + 3.42), [1.6, 1.0, 0.06],
                     "mat_painel_escuro", "vidro")
        # torres de iluminacao nos 4 cantos: sapata + poste + travessa + refletores
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            px, pz = sx * (a + 4), sz * (b + 4)
            self.add("sapata_torre", "box", (px, 0.35, pz), [1.4, 0.5, 1.4], "mat_pedra")
            self.add("poste", "cylinder", (px, 0.6 + 7.0, pz), [0.35, 14.0, 0.35], "mat_esquadria")
            yaw = math.degrees(math.atan2(pz, -px))  # painel voltado ao centro
            self.add("travessa", "box", (px, 14.8, pz), [3.4, 0.18, 0.18], "mat_esquadria", "acessorio",
                     rot=(0, yaw, 0))
            for ddx in (-1.2, 0, 1.2):
                hx = px - math.sin(math.radians(yaw)) * 0  # refletores sobre a travessa
                self.add("refletor", "box", (px + ddx * math.cos(math.radians(yaw)),
                         15.05, pz - ddx * math.sin(math.radians(yaw))),
                         [0.7, 0.45, 0.25], "mat_painel_escuro", "acessorio", rot=(0, yaw, 0))
        # ---- v2: placar sobre postes nos fundos + cobertura parcial da arquibancada norte sobre colunas ----
        for px_ in (-4.0, 4.0):
            self.add("poste_placar", "cylinder", (px_, 0.2 + 3.0, -(b + 3.5)), [0.3, 6.0, 0.3], "mat_esquadria")
        self.add("placar", "box", (0, 7.4, -(b + 3.5)), [10.0, 3.0, 0.4], "mat_painel_escuro", "acessorio")
        self.add("placar_mold_t", "box", (0, 8.95, -(b + 3.5) + 0.22), [10.3, 0.18, 0.06], "mat_branco", "acessorio")
        self.add("placar_mold_b", "box", (0, 5.85, -(b + 3.5) + 0.22), [10.3, 0.18, 0.06], "mat_branco", "acessorio")
        for i in range(n):
            t = 2 * math.pi * i / n
            if math.sin(t) > -0.15:
                continue  # cobertura so sobre a arquibancada dos fundos (-Z)
            yaw = self._yaw_tangente(t, a, b)
            cx_, cz_ = a * 1.07 * math.cos(t), b * 1.07 * math.sin(t)
            self.add("coluna_cobertura", "cylinder", (cx_, 0.2 + 3.5, cz_), [0.28, 7.0, 0.28], "mat_esquadria")
            self.add("cobertura_anel", "box", (a * math.cos(t), 7.35, b * math.sin(t)),
                     [seg * 1.05, 0.18, 3.6], "mat_telhado", rot=(0, yaw, 0))
            self.add("cobertura_fascia", "box", (a * 0.95 * math.cos(t), 7.2, b * 0.95 * math.sin(t)),
                     [seg * 1.05, 0.3, 0.15], "mat_pedra", rot=(0, yaw, 0))


TIPOS = {
    "escola": EscolaGen,
    "igreja": IgrejaGen,
    "posto_saude": PostoGen,
    "teatro_ativo": TeatroGen,
    "teatro_abandonado": TeatroGen,
    "museu": MuseuGen,
    "industria_abandonada": IndustriaGen,
    "estadio": EstadioGen,
}


def materiais(rec):
    base = materiais_casa(rec) if rec["tipo_lote"] != "industria_abandonada" else None
    if rec["tipo_lote"] == "industria_abandonada":
        tex_p = find_tex(["mansao_board_concrete_albedo.png", "concrete_mold_albedo.png"])
        tex_t = find_tex(["roof_zinc_rust_albedo.png", "roof_fibrocement_albedo.png"])
        base = [
            {"id": "mat_parede", "cor_base_hex": "#77685a", "padrao_procedural": "concrete", "tile_m": 2.4},
            {"id": "mat_pedra", "cor_base_hex": "#8a7f6e", "padrao_procedural": "concrete", "tile_m": 2.0},
            {"id": "mat_porta", "cor_base_hex": "#4d3a28", "padrao_procedural": "wood", "tile_m": 1.2},
            {"id": "mat_esquadria", "cor_base_hex": "#3f444b", "padrao_procedural": "metal_painted", "tile_m": 1.0},
            {"id": "mat_vidro_cenario", "cor_base_hex": "#232f38", "padrao_procedural": "glass", "alpha": 0.4},
            {"id": "mat_painel_escuro", "cor_base_hex": "#11151a", "padrao_procedural": "concrete"},
            {"id": "mat_telhado", "cor_base_hex": "#7d5a43", "padrao_procedural": "metal_painted", "tile_m": 2.2},
            {"id": "mat_portao_galpao", "cor_base_hex": "#5d6a72", "padrao_procedural": "metal_painted", "tile_m": 1.4},
            {"id": "mat_agua_azul", "cor_base_hex": "#1c5fa8", "padrao_procedural": "metal_painted"},
        ]
        if tex_p:
            base[0]["arquivo_textura"] = tex_p
        if tex_t:
            base[6]["arquivo_textura"] = tex_t
    ids = {m["id"] for m in base}
    extras = [
        {"id": "mat_cruz", "cor_base_hex": "#b3392e", "padrao_procedural": "metal_painted"},
        {"id": "mat_campo", "cor_base_hex": "#3d6b34", "padrao_procedural": "concrete", "tile_m": 3.0},
        {"id": "mat_pista", "cor_base_hex": "#9c5a3c", "padrao_procedural": "concrete", "tile_m": 2.0},
        {"id": "mat_assento_vm", "cor_base_hex": "#9e3a30", "padrao_procedural": "concrete", "tile_m": 1.2},
        {"id": "mat_assento_az", "cor_base_hex": "#37597e", "padrao_procedural": "concrete", "tile_m": 1.2},
        {"id": "mat_branco", "cor_base_hex": "#ddd6c4", "padrao_procedural": "concrete", "tile_m": 1.5},
    ]
    return base + [m for m in extras if m["id"] not in ids]


def gerar(rec):
    tipo = rec["tipo_lote"]
    if tipo not in TIPOS:
        raise SystemExit(f"este gerador nao faz {tipo}; lote {rec['lote_id']}")
    g = TIPOS[tipo](rec)
    g.gerar()
    return {
        "modelo_id": f"gf_{tipo}_cenario_lote{rec['lote_id']}",
        "titulo": f"{tipo} cenario GF3 (casca provisoria) — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']})",
        "categoria": "arquitetura",
        "$nota_fw": ("Gerado por tools/gen_especiais_cenario.py (deterministico, seed do lote). "
                     "Casca CENARIO provisoria: forma e aberturas da tipica construcao do tipo, sem interior. "
                     f"Modo prancha={rec['modo']}: heroi-interior e GF3b sobre esta mesma casca."),
        "dimensoes_totais_m": envelope(g.pecas),
        "materiais": materiais(rec),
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
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models",
                                f"gf_{rec['tipo_lote']}_cenario_lote{rec['lote_id']}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} "
          f"estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
