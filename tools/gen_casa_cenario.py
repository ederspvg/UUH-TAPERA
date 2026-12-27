#!/usr/bin/env python3
"""Gerador deterministico GF3 v2 (base): casa CENARIO + helpers de detalhe (UPD-238).

Entrada: lote da prancha (data/prancha_sw.json) tipo casa/casa_abandonada.
Saida: schema GOBLIN-SCENE-3D (validate/bake da casa) — casca completa nas
4 faces, paredes fatiadas nas aberturas pelo compilador, vidro de cenario
(fume alpha + painel escuro atras), sem interior. A mesma seed regenera o
mesmo schema. Modo heroi = fase propria (GF3b), aqui recusado com erro claro.

Uso: python tools/gen_casa_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_tex(candidates):
    """Primeiro CANDIDATO que exista (topo ou urban/). UPD-241: a ordem dos
    candidatos manda sobre a pasta — antes o loop por pasta deixava o
    terracotta da raiz vencer o telhado de barro do Mestre em urban/."""
    dirs = [os.path.join(ROOT, s) for s in ("assets/textures", "assets/textures/urban")]
    haves = []
    for d in dirs:
        haves.append({f.lower(): f for f in os.listdir(d)} if os.path.isdir(d) else {})
    for c in candidates:
        for have in haves:
            if c.lower() in have:
                return have[c.lower()]
    return None


CANON_CACHE = None


def _canon_poly(lote_id):
    global CANON_CACHE
    if CANON_CACHE is None:
        p = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
        d = json.load(open(p, encoding="utf-8"))
        CANON_CACHE = {l["id"]: l["poligono"] for l in d["malha_urbana_citygen"]["lotes"]}
    return CANON_CACHE.get(lote_id)


def frame_do_lote(rec):
    """Retangulo rotacionado minimo do LOTE original; frente = lado voltado p/ frente_rua_ponto.
    Recuos: frente 2,0 m, fundos 1,5 m, laterais 0,8 m (a pegada da prancha tem buffer
    uniforme de 2 m, agressivo demais em lote estreito — por isso partimos do original)."""
    from shapely.geometry import Polygon
    peg = _canon_poly(rec["lote_id"]) or rec["pegada_m"]
    cx, cy = rec["centroide"]
    fx, fy = rec["frente_rua_ponto"]
    rect = Polygon(peg).minimum_rotated_rectangle
    pts = list(rect.exterior.coords)
    melhor = None
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]; x2, y2 = pts[i + 1]
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1e-6:
            continue
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        vx, vy = -uy, ux
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if (mx - cx) * vx + (my - cy) * vy < 0:
            vx, vy = -vx, -vy
        score = -math.hypot(mx - fx, my - fy)  # aresta cujo meio fica mais perto da frente da rua
        if melhor is None or score > melhor[0]:
            melhor = (score, ux, uy, vx, vy)
    _s, ux, uy, vx, vy = melhor
    us = [(x - cx) * ux + (y - cy) * uy for x, y in pts]
    vs = [(x - cx) * vx + (y - cy) * vy for x, y in pts]
    W = max(us) - min(us) - 1.6
    D = max(vs) - min(vs) - 3.5
    if D < 3.2:  # lote muito estreito: reduz recuos mantendo profundidade minima
        D = max(3.0, max(vs) - min(vs) - 1.6)
    if W < 3.2:
        W = max(3.0, max(us) - min(us) - 0.8)
    # teto de largura construida: lote-longo vira quintal lateral, nao casarão-barraco
    teto_w = 14.0 if rec["perfil_estilo"] in ("centro_antigo", "vintage", "colonial") else 12.0
    return min(max(3.0, W), teto_w), max(3.0, D)


class Gen:
    def __init__(self, rec):
        self.rec = rec
        self.rng = random.Random(rec["seed"])
        self.pecas = []
        self.n = 0
        self.W, self.D = frame_do_lote(rec)
        self.plinto = 0.45
        self.pe = 2.6 if rec["perfil_estilo"] == "periferia" else 2.8
        self.topo = self.plinto + self.pe
        self.esp = 0.15

    def add(self, pid, prim, pos, dim, mat, funcao="estrutural", rot=(0, 0, 0), extra=None):
        self.n += 1
        p = {"id": f"{pid}_{self.n:03d}", "tipo_primitiva": prim, "posicao_m": [round(float(v), 3) for v in pos],
             "dimensoes_m": [round(float(v), 3) for v in dim], "rotacao_deg": list(rot),
             "material_id": mat, "funcao": funcao, "articulacao": {"tipo": "fixa"}}
        if extra:
            p.update(extra)
        self.pecas.append(p)
        return p

    def parede_com_aberturas(self, eixo, fixo, inicio, fim, aberturas, mat):
        """Parede ao longo de um eixo (x=frente/fundo em z=fixo; z=lateral em x=fixo),
        fatiada em cheio/soleira/lintel ao redor das aberturas [(centro, larg, peitoril, altura)]."""
        y0 = self.plinto
        aberturas = sorted(aberturas)
        cortes = [inicio]
        spans = []
        for c, w, sil, h in aberturas:
            spans.append((c - w / 2, c + w / 2, sil, h))
            cortes += [c - w / 2, c + w / 2]
        cortes.append(fim)
        cortes = sorted(set(round(c, 3) for c in cortes))
        for a, b in zip(cortes, cortes[1:]):
            if b - a < 0.02:
                continue
            ini = (a + b) / 2
            # TODAS as aberturas que contem este trecho viram buracos (multi-pavimento:
            # porta do terreo + janela do superior no mesmo x). Parede = complemento dos buracos.
            buracos = []
            for s0, s1, s_i, h_i in spans:
                if a >= s0 - 0.001 and b <= s1 + 0.001:
                    buracos.append((y0 + s_i, y0 + s_i + h_i))
            buracos.sort()
            trechos = []
            cursor = y0
            for h0, h1 in buracos:
                if h0 > cursor + 0.01:
                    trechos.append((cursor, h0))
                cursor = max(cursor, h1)
            if cursor < y0 + self.pe - 0.01:
                trechos.append((cursor, y0 + self.pe))
            if not trechos and not buracos:
                trechos = [(y0, y0 + self.pe)]
            for t0, t1 in trechos:
                h = t1 - t0
                if h < 0.02:
                    continue
                if eixo == "x":
                    self.add("par", "box", (ini, t0 + h / 2, fixo), [(b - a), h, self.esp], mat)
                else:
                    self.add("par", "box", (fixo, t0 + h / 2, ini), [self.esp, h, (b - a)], mat)

    def add_handle(self, x, y, z):
        """Maçaneta: barra horizontal + botoeira — porta sem maçaneta e defeito de fabrica (UPD-233)."""
        self.add("macaneta", "box", (x, y, z), [0.18, 0.04, 0.05], "mat_esquadria", "acessorio")
        self.add("botoeira", "sphere", (x + 0.1, y, z + 0.03), [0.07, 0.07, 0.07], "mat_esquadria", "acessorio")

    def janela(self, eixo, fixo, centro, larg, peitoril, alt, lado):
        """Vidro de cenario + painel escuro + caixilho, na parede dada."""
        yc = self.plinto + peitoril + alt / 2
        # painel escuro logo atras do vidro (lado = direcao p/ dentro)
        if eixo == "x":
            self.add("painel", "box", (centro, yc, fixo + lado * 0.09), [larg, alt, 0.04], "mat_painel_escuro", "vidro")
            self.add("vidro", "box", (centro, yc, fixo), [larg, alt, 0.04], "mat_vidro_cenario", "vidro")
            self.add("caix", "box", (centro, yc + alt / 2 + 0.04, fixo), [larg + 0.16, 0.08, 0.2], "mat_esquadria")
            self.add("caix", "box", (centro, yc - alt / 2 - 0.04, fixo), [larg + 0.16, 0.08, 0.2], "mat_esquadria")
            self.add("caix", "box", (centro - larg / 2 - 0.04, yc, fixo), [0.08, alt + 0.16, 0.2], "mat_esquadria")
            self.add("caix", "box", (centro + larg / 2 + 0.04, yc, fixo), [0.08, alt + 0.16, 0.2], "mat_esquadria")
            # muntins (verga central + travessa) do lado de fora: janela lida como esquadria, nao como buraco preto
            self.add("munt_v", "box", (centro, yc, fixo - lado * 0.055), [0.06, alt, 0.05], "mat_esquadria", "acessorio")
            self.add("munt_h", "box", (centro, yc, fixo - lado * 0.055), [larg, 0.06, 0.05], "mat_esquadria", "acessorio")
        else:
            self.add("painel", "box", (fixo + lado * 0.09, yc, centro), [0.04, alt, larg], "mat_painel_escuro", "vidro")
            self.add("vidro", "box", (fixo, yc, centro), [0.04, alt, larg], "mat_vidro_cenario", "vidro")
            self.add("caix", "box", (fixo, yc + alt / 2 + 0.04, centro), [0.2, 0.08, larg + 0.16], "mat_esquadria")
            self.add("caix", "box", (fixo, yc - alt / 2 - 0.04, centro), [0.2, 0.08, larg + 0.16], "mat_esquadria")
            self.add("caix", "box", (fixo, yc, centro - larg / 2 - 0.04), [0.2, alt + 0.16, 0.08], "mat_esquadria")
            self.add("caix", "box", (fixo, yc, centro + larg / 2 + 0.04), [0.2, alt + 0.16, 0.08], "mat_esquadria")
            self.add("munt_v", "box", (fixo - lado * 0.055, yc, centro), [0.05, alt, 0.06], "mat_esquadria", "acessorio")
            self.add("munt_h", "box", (fixo - lado * 0.055, yc, centro), [0.05, 0.06, larg], "mat_esquadria", "acessorio")

    # ---- helpers de detalhe v2 (UPD-238): toda peca nasce apoiada em chao/parede/cobertura ----
    def faixa_pavimento(self, y, mat="mat_pedra", frente=True, fundos=True, laterais=True):
        """Fiada continua (soleira/cornija) encostada nas paredes na altura y."""
        W, D = self.W, self.D
        if frente:
            self.add("faixa", "box", (0, y, D / 2 + 0.03), [W + 0.04, 0.16, 0.1], mat, "ornamento")
        if fundos:
            self.add("faixa", "box", (0, y, -D / 2 - 0.03), [W + 0.04, 0.16, 0.1], mat, "ornamento")
        if laterais:
            self.add("faixa", "box", (-W / 2 - 0.03, y, 0), [0.1, 0.16, D + 0.04], mat, "ornamento")
            self.add("faixa", "box", (W / 2 + 0.03, y, 0), [0.1, 0.16, D + 0.04], mat, "ornamento")

    def pilastras_frente(self, xs, y0=None, y1=None):
        """Pilastras rasas na fachada, do plinto ao topo (ritmo estrutural)."""
        y0 = self.plinto if y0 is None else y0
        y1 = self.topo if y1 is None else y1
        for x in xs:
            self.add("pilastra", "box", (x, (y0 + y1) / 2, self.D / 2 + 0.04),
                     [0.26, y1 - y0, 0.12], "mat_parede")

    def volume_solido(self, prefixo, cx, cz, w, h, d, y0=0.0, mat="mat_parede"):
        """Volume anexo macico (cenario): nasce no chao e encosta no volume principal."""
        return self.add(prefixo, "box", (cx, y0 + h / 2, cz), [w, h, d], mat)

    def porta_aplicada(self, x, z, y0, w=0.9, h=2.1, lado=1, mat="mat_porta"):
        """Folha fechada sobre face solida (anexo) com macaneta."""
        self.add("folha_anexo", "box", (x, y0 + h / 2, z), [w, h, 0.06], mat)
        self.add_handle(x + w / 2 - 0.18, y0 + 1.0, z + lado * 0.06)

    def chamine(self, x, z, y_base, h=1.3, w=0.55):
        """Chamine de alvenaria: fuste enterrado 0.25 m na cobertura + capa assentada."""
        self.add("chamine", "box", (x, y_base - 0.25 + h / 2, z), [w, h, w], "mat_parede")
        self.add("chamine_capa", "box", (x, y_base - 0.25 + h + 0.06, z), [w + 0.18, 0.12, w + 0.18], "mat_pedra", "acessorio")

    def descidas(self, altura=None, z=None):
        """Calha frontal continua + descidas encostadas nos cantos da frente, ate o chao."""
        altura = self.topo if altura is None else altura
        z = self.D / 2 + 0.3 if z is None else z
        self.add("calha", "box", (0, self.topo + 0.04, z + 0.12), [self.W + 0.3, 0.09, 0.09], "mat_esquadria", "acessorio")
        for sx in (-1, 1):
            dx = sx * (self.W / 2 - 0.28)
            self.add("descida", "cylinder", (dx, altura / 2, z), [0.08, altura, 0.08], "mat_esquadria", "acessorio")
            self.add("descida_base", "box", (dx, 0.09, z), [0.22, 0.18, 0.22], "mat_pedra", "acessorio")

    def patamar_frontal(self, larg=None, prof=1.7):
        """Laje de patio/portal encostada na frente (interface calcada-porta)."""
        larg = self.W + 0.6 if larg is None else larg
        self.add("patamar", "box", (0, 0.055, self.D / 2 + prof / 2), [larg, 0.11, prof], "mat_pedra")

    def gerar(self):
        W, D, rng = self.W, self.D, self.rng
        estilo = self.rec["perfil_estilo"]
        # plinto + piso
        self.add("plinto", "box", (0, self.plinto / 2, 0), [W + 0.6, self.plinto, D + 0.6], "mat_pedra")
        # aberturas por face
        porta_x = -W / 2 + 1.4 + rng.choice([0, 0.5])
        frente = [(porta_x, 0.9, 0.0, 2.1)]
        janelas_frente = []
        n_jan_f = 2 if W >= 6 else 1
        for k in range(n_jan_f):
            jx = -W / 2 + W * (0.55 + 0.3 * k) + rng.choice([-0.5, 0, 0.5])
            jx = max(-W / 2 + 0.9, min(W / 2 - 0.9, jx))
            if abs(jx - porta_x) > 1.4:
                frente.append((jx, 1.0, 0.9, 1.2)); janelas_frente.append(jx)
        fundo = []
        if rng.random() < 0.7:
            fundo.append((-W / 4, 0.8, 0.0, 2.0))
        fundo.append((W / 4, 1.0, 0.9, 1.2))
        lat_esq = [(rng.choice([-D / 6, 0, D / 6]), 0.9, 1.0, 1.1)] if D >= 3.5 else []
        lat_dir = [(rng.choice([-D / 6, 0, D / 6]), 0.9, 1.0, 1.1)] if D >= 3.5 else []
        # paredes (frente z+, fundo z-, laterais x -/+)
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fundo, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_esq, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_dir, "mat_parede")
        # janelas + vidro de cenario
        for jx in janelas_frente:
            self.janela("x", D / 2, jx, 1.0, 0.9, 1.2, lado=-1)
        for c, w, s, h in fundo:
            if s > 0:
                self.janela("x", -D / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_esq:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_dir:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        # folhas fechadas (cenario) com maçaneta
        self.add("folha", "box", (porta_x, self.plinto + 1.05, D / 2), [0.9, 2.1, 0.06], "mat_porta")
        self.add_handle(porta_x + 0.28, self.plinto + 1.0, D / 2 + 0.06)
        for c, w, s, h in fundo:
            if s == 0:
                self.add("folha", "box", (c, self.plinto + 1.0, -D / 2), [w, h, 0.06], "mat_porta")
                self.add_handle(c + 0.25, self.plinto + 1.0, -D / 2 - 0.06)
        # escadaria frontal (3 degraus descendo do plinto)
        for i in range(3):
            self.add("degrau", "box", (porta_x, self.plinto - 0.15 * (i + 1) + 0.075, D / 2 + 0.3 + 0.3 * i),
                     [1.4, 0.15, 0.3], "mat_pedra")
        # ---- v2 (UPD-238): planta-guia = hall+estar / quartos / servico; anexo de fundos, alpendre, cobertura composta ----
        # patamar + alpendre sobre a porta (laje apoiada em colunas ate o patamar, nunca flutuando)
        self.patamar_frontal()
        my = self.plinto + 2.35
        self.add("alpendre", "box", (porta_x, my, D / 2 + 0.85), [3.4, 0.09, 1.7], "mat_telhado", rot=(8, 0, 0))
        for dx in (-1.55, 1.55):
            self.add("coluna_alpendre", "cylinder", (porta_x + dx, (0.11 + my) / 2, D / 2 + 1.55),
                     [0.13, my - 0.11, 0.13], "mat_pedra")
            self.add("sapata_alpendre", "box", (porta_x + dx, 0.16, D / 2 + 1.55), [0.32, 0.12, 0.32], "mat_pedra")
        # anexo de servico nos fundos (volume baixo encostado, telha propria, porta+janela aplicados)
        anx_w = min(4.0, W * 0.45); anx_x = W / 5 if rng.random() < 0.5 else -W / 5
        self.volume_solido("anexo_fundos", anx_x, -D / 2 - 0.5, anx_w, 2.3, 2.0, y0=0.05)
        self.add("anexo_telhado", "box", (anx_x, 0.05 + 2.3 + 0.16, -D / 2 - 0.5),
                 [anx_w + 0.5, 0.08, 2.6], "mat_telhado", rot=(-10, 0, 0))
        self.porta_aplicada(anx_x - anx_w / 4, -D / 2 - 1.53, 0.05, lado=-1)
        self.janela("x", -D / 2 - 1.5, anx_x + anx_w / 4, 1.1, 0.85, 1.0, lado=1)
        # telhado principal + altura da agua p/ assentar chamine/caixa (nunca flutuando)
        if estilo == "periferia" and rng.random() < 0.5:
            telhado_kind = "1agua"; self._telhado_1agua()
        else:
            telhado_kind = "2aguas"; self._telhado_2aguas()
        def roof_y(z):
            if telhado_kind == "2aguas":
                meio = D / 2 + 0.4; sub = meio * math.tan(math.radians(18))
                return self.topo + sub * (1 - abs(z) / (D / 2))
            comp = D + 0.8; sub = comp * math.tan(math.radians(10))
            return self.topo + sub * (0.5 - z / comp)
        if estilo != "periferia" or rng.random() < 0.45:
            z_ch = 0.0 if telhado_kind == "2aguas" else -D / 5
            self.chamine(W / 4, z_ch, roof_y(z_ch) + 0.03)
        if estilo == "periferia" and rng.random() < 0.6:
            z_tk = -D / 2 + 1.2
            self.add("caixa_agua", "cylinder", (W / 2 - 1.2, roof_y(z_tk) - 0.05 + 0.35, z_tk),
                     [0.9, 0.7, 0.9], "mat_agua_azul", "acessorio")
        # ritmo de fachada: pilastras de canto + faixa continua no topo + calha com descidas ao chao
        self.pilastras_frente([-W / 2 + 0.18, W / 2 - 0.18])
        self.faixa_pavimento(self.topo - 0.3)
        self.descidas()

    def _telhado_2aguas(self):
        W, D = self.W, self.D
        ang = math.radians(18)
        meio = D / 2 + 0.4
        subida = meio * math.tan(ang)
        comp = math.hypot(meio, subida) + 0.4
        y_ridge = self.topo + subida
        cy = (self.topo + y_ridge) / 2 + 0.02
        # frente: rotX positivo inclina descendo p/ +Z (convencao medida UPD-219)
        self.add("telhado_f", "box", (0, cy, meio / 2), [W + 0.8, 0.09, comp], "mat_telhado", rot=(18, 0, 0))
        self.add("telhado_t", "box", (0, cy, -meio / 2), [W + 0.8, 0.09, comp], "mat_telhado", rot=(-18, 0, 0))
        self.add("cumeeira", "box", (0, y_ridge + 0.06, 0), [W + 0.84, 0.12, 0.3], "mat_telhado")
        # empenas escalonadas nas duas pontas, sob a linha do telhado.
        # Fatias finas (<=0,5 m) com topo rebaixado pela meia-largura x tan(18):
        # sem serrilhado furando a telha (defeito pegado nas folhas UPD-237).
        fatias = max(8, math.ceil(D / 0.5))
        queda = (D / fatias / 2) * math.tan(ang) + 0.05
        for sx in (-1, 1):
            for i in range(fatias):
                zc = -D / 2 + D * (i + 0.5) / fatias
                h = subida * (1 - abs(zc) / (D / 2)) - queda
                if h < 0.04:
                    continue
                self.add("empena", "box", (sx * (W / 2 - 0.075), self.topo + h / 2, zc),
                         [0.15, h, D / fatias], "mat_parede")

    def _telhado_1agua(self):
        W, D = self.W, self.D
        ang = math.radians(10)
        comp = D + 0.8
        subida = comp * math.tan(ang)
        self.add("telhado_1a", "box", (0, self.topo + subida / 2, 0), [W + 0.8, 0.08, comp], "mat_telhado", rot=(10, 0, 0))
        # fechamento do vão sob a agua unica: painel tras cheio + fatias laterais seguindo a inclinacao
        self.add("empena_t", "box", (0, self.topo + subida / 2, -D / 2 + 0.075), [W, subida, 0.15], "mat_parede")
        cos_a = math.cos(ang)
        fatias = 12
        for sx in (-1, 1):
            for i in range(fatias):
                zc = -D / 2 + D * (i + 0.5) / fatias
                h_mid = subida * (0.5 - zc / comp)
                if h_mid < 0.04:
                    continue
                # fatia inclinada com a agua: topo colado no plano inferior da telha,
                # sem fresta na borda alta nem aba furando a baixa (UPD-236)
                self.add("empena_lat", "box", (sx * (W / 2 - 0.075), self.topo + h_mid / 2, zc),
                         [0.15, h_mid / cos_a, (D / fatias) / cos_a], "mat_parede", rot=(10, 0, 0))
        # rufos laterais: chapa sobre a emenda telha/parede (esconde as fatias e fecha a juncao)
        for sx in (-1, 1):
            if "mat_esquadria" in [m["id"] for m in getattr(self, "_mats_extra", [])] or True:
                self.add("rufo", "box", (sx * (W / 2 + 0.02), self.topo + subida / 2, 0),
                         [0.3, 0.3, comp / cos_a], "mat_esquadria", rot=(10, 0, 0))


def materiais(rec):
    estilo = rec["perfil_estilo"]
    parede_tex = {
        "periferia": find_tex(["brick_red_wall_albedo.png"]),
        "centro_antigo": find_tex(["tijolo_palha_fachada_historico_ref01.png", "brick_red_wall_albedo.png"]),
        "vintage": find_tex(["tijolo_palha_fachada_historico_ref01.png"]),
        "colonial": find_tex(["mansao_ext_plaster_albedo.png"]),
        "centro_moderno": find_tex(["mansao_ext_plaster_albedo.png", "concrete_mold_albedo.png"]),
        "industrial_abandonado": find_tex(["concrete_mold_albedo.png", "osasco_neon_wall_albedo.png"]),
    }.get(estilo)
    cor_parede = {"periferia": "#9a5a48", "centro_moderno": "#cfc8ba"}.get(estilo, "#cbbfa5")
    esq_cor = {"centro_antigo": "#2e4f4a", "colonial": "#2e4f4a", "centro_moderno": "#1c1e22"}.get(estilo, "#8d9299")
    tel_tex = find_tex(["roof_clay_tiles_albedo.jpg", "roof_terracotta_albedo.png", "mansao_roof_clay_albedo.png"]) if estilo != "periferia" else find_tex(["roof_fibrocement_albedo.png", "roof_zinc_rust_albedo.png"])
    mats = [
        {"id": "mat_parede", "cor_base_hex": cor_parede, "padrao_procedural": "plaster", "tile_m": 1.6},
        {"id": "mat_pedra", "cor_base_hex": "#9c9484", "padrao_procedural": "concrete", "tile_m": 2.0},
        {"id": "mat_porta", "cor_base_hex": "#5d4630", "padrao_procedural": "wood", "tile_m": 1.2},
        {"id": "mat_esquadria", "cor_base_hex": esq_cor, "padrao_procedural": "metal_painted", "tile_m": 1.0},
        {"id": "mat_vidro_cenario", "cor_base_hex": "#2b3844", "padrao_procedural": "glass", "alpha": 0.38},
        {"id": "mat_painel_escuro", "cor_base_hex": "#14181d", "padrao_procedural": "concrete"},
        {"id": "mat_telhado", "cor_base_hex": "#a35c40" if estilo != "periferia" else "#b9b3a6", "padrao_procedural": "concrete", "tile_m": 3.2},
        {"id": "mat_agua_azul", "cor_base_hex": "#1c5fa8", "padrao_procedural": "metal_painted"},
    ]
    if parede_tex:
        mats[0]["arquivo_textura"] = parede_tex
    if tel_tex:
        mats[6]["arquivo_textura"] = tel_tex
    # UPD-241 (acabamento): abandonado usa variante envelhecida da MESMA
    # textura (o cor_base nao multiplica textura ligada no builder).
    abandonado = rec.get("condicao") == "abandonado" or "abandonad" in rec["tipo_lote"]
    if abandonado:
        if parede_tex == "brick_red_wall_albedo.png":
            aw = find_tex(["brick_red_wall_aged_albedo.png"])
            if aw:
                mats[0]["arquivo_textura"] = aw
        if tel_tex == "roof_fibrocement_albedo.png":
            at = find_tex(["roof_fibrocement_aged_albedo.png"])
            if at:
                mats[6]["arquivo_textura"] = at
    return mats


def envelope(pecas):
    """Envelope AABB medido das pecas (mesma aproximacao do validador)."""
    mn = [1e18] * 3; mx = [-1e18] * 3
    for p in pecas:
        pos, dim = p["posicao_m"], p["dimensoes_m"]
        r = p.get("rotacao_deg") or [0, 0, 0]
        ax = [math.radians(float(r[0])), math.radians(float(r[1])), math.radians(float(r[2]))]
        c = [math.cos(a) for a in ax]; s = [math.sin(a) for a in ax]
        R = [[c[1] * c[2], -c[1] * s[2], s[1]],
             [c[0] * s[2] + s[0] * s[1] * c[2], c[0] * c[2] - s[0] * s[1] * s[2], -s[0] * c[1]],
             [s[0] * s[2] - c[0] * s[1] * c[2], s[0] * c[2] + c[0] * s[1] * s[2], c[0] * c[1]]]
        he = [sum(abs(R[i][j]) * dim[j] / 2 for j in range(3)) for i in range(3)]
        for i in range(3):
            mn[i] = min(mn[i], pos[i] - he[i]); mx[i] = max(mx[i], pos[i] + he[i])
    return {"largura_x": round(mx[0] - mn[0], 2), "altura_y": round(mx[1] - mn[1], 2), "profundidade_z": round(mx[2] - mn[2], 2)}


def gerar(rec):
    if rec["tipo_lote"] not in ("casa", "casa_abandonada"):
        raise SystemExit(f"GF3 v1 so gera casa/casa_abandonada; lote {rec['lote_id']} e {rec['tipo_lote']}")
    if rec["modo"] != "cenario":
        raise SystemExit(f"lote {rec['lote_id']} modo={rec['modo']}: heroi e GF3b (interior), nao este gerador")
    g = Gen(rec)
    g.gerar()
    tot = envelope(g.pecas)
    return {
        "modelo_id": f"gf_casa_cenario_lote{rec['lote_id']}",
        "titulo": f"Casa cenario GF3 — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']})",
        "categoria": "arquitetura",
        "$nota_fw": "Gerado por tools/gen_casa_cenario.py v2 (deterministico, seed do lote; planta-guia UPD-238). Cenario: casca 4 faces com alpendre/colunas, anexo de fundos, chamine assentada, calha+descidas, vidro fume+painel c/ muntins, sem interior. Conversao p/ heroi regenera miolo (GF3b) sem mudar a casca.",
        "dimensoes_totais_m": tot,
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
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", f"gf_casa_cenario_lote{a.lote_id}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
