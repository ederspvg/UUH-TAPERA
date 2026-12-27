#!/usr/bin/env python3
"""GF3 v3 — construtor deterministico a partir da PLANTA (UPD-238).

Entrada: lote da prancha SW -> tools/gen_planta.py (plantas complexas por tipo/seed)
-> construcao 3D derivada da planta: volumes nao-retangulares, paredes fatiadas
pelas aberturas dos comodos, divisorias internas com portas do grafo de circulacao,
escadas, lajes, varios desenhos de telhado com telha MODELADA (relevo geometrico),
portas/janelas/mac anetas modeladas (primitivas deformadas do builder), cantoneiras.

Uso: python tools/gen_construcao_v3.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import envelope, materiais as materiais_casa, find_tex, ROOT  # noqa: E402
from gen_galpao_cenario import materiais as materiais_galpao  # noqa: E402
from gen_planta import gerar_planta  # noqa: E402

LADO_ROT = {"frente": 0, "fundo": 180, "direita": 90, "esquerda": -90}
# sinal do eixo local (+X da peca) em coordenadas do schema, por lado da parede
LADO_SINAL = {"frente": 1, "fundo": -1, "direita": -1, "esquerda": 1}


class Construtor:
    def __init__(self, rec, plan):
        self.rec = rec
        self.plan = plan
        self.tipo = rec["tipo_lote"]
        self.rng = random.Random(rec["seed"] ^ 0x51AB3)
        self.pecas = []
        self.n = 0
        self.vol = {v["id"]: v for v in plan["volumes"]}
        self.room = {r["id"]: r for r in plan["rooms"]}
        self.portas_int = {frozenset((p["a"], p["b"])): p for p in plan["portas_internas"]}

    def add(self, pid, prim, pos, dim, mat, funcao="estrutural", rot=(0, 0, 0), extra=None):
        self.n += 1
        p = {"id": f"{pid}_{self.n:03d}", "tipo_primitiva": prim,
             "posicao_m": [round(float(v), 3) for v in pos],
             "dimensoes_m": [round(float(v), 3) for v in dim], "rotacao_deg": list(rot),
             "material_id": mat, "funcao": funcao, "articulacao": {"tipo": "fixa"}}
        if extra:
            p.update(extra)
        self.pecas.append(p)
        return p

    # ---------- alturas ----------
    def floor_base(self, vol, nivel_abs):
        rel = nivel_abs - vol["nivel_ini"]
        if vol["papel"] == "torre":
            pod = next((v for v in self.plan["volumes"] if v["papel"] == "podium"), None)
            base_torre = 0.18 + (pod["pe_pav"] if pod else 3.4)
            return base_torre + rel * vol["pe_pav"]
        return 0.18 + rel * vol["pe_pav"]

    def vol_top(self, vol):
        ultimo = vol["nivel_ini"] + vol["niveis"] - 1
        return self.floor_base(vol, ultimo) + vol["pe_pav"]

    # ---------- parede fatiada (complemento dos furos) ----------
    def parede(self, eixo, fixo, a, b, y0, h, aberturas, mat="mat_parede", esp=0.15):
        cortes = [a, b]
        spans = []
        for c, w, sil, hh in aberturas:
            spans.append((c - w / 2, c + w / 2, y0 + sil, y0 + sil + hh))
            cortes += [c - w / 2, c + w / 2]
        cortes = sorted(set(round(c, 3) for c in cortes if a - 0.001 <= c <= b + 0.001))
        for s0, s1 in zip(cortes, cortes[1:]):
            if s1 - s0 < 0.02:
                continue
            ini = (s0 + s1) / 2
            buracos = sorted((h0, h1) for (a0, a1, h0, h1) in spans if s0 >= a0 - 0.001 and s1 <= a1 + 0.001)
            trechos, cur = [], y0
            for h0, h1 in buracos:
                if h0 > cur + 0.01:
                    trechos.append((cur, h0))
                cur = max(cur, h1)
            if cur < y0 + h - 0.01:
                trechos.append((cur, y0 + h))
            if not trechos and not buracos:
                trechos = [(y0, y0 + h)]
            for t0, t1 in trechos:
                hh2 = t1 - t0
                if hh2 < 0.02:
                    continue
                if eixo == "x":
                    self.add("par", "box", (ini, t0 + hh2 / 2, fixo), [s1 - s0, hh2, esp], mat)
                else:
                    self.add("par", "box", (fixo, t0 + hh2 / 2, ini), [esp, hh2, s1 - s0], mat)

    # ---------- kits modelados ----------
    def kit_janela(self, win, lado, fixo, y_base):
        w, hh, sil = win["larg"], win["altura"], win["sill"]
        cy = y_base + sil + hh / 2
        eixo = win["eixo"]
        rot_y = LADO_ROT[lado]
        sinal = LADO_SINAL[lado]
        # vidro + painel escuro (cenario) atras
        if eixo == "z":  # parede ao longo de x (frente/fundo): vidro no plano z=fixo
            fora = 1 if lado == "frente" else -1
            self.add("painel", "box", (win["pos"], cy, fixo - fora * 0.12), [w, hh, 0.04], "mat_painel_escuro", "vidro")
            self.add("vidro", "box", (win["pos"], cy, fixo), [w, hh, 0.04], "mat_vidro_cenario", "vidro")
            self.add("moldura", "janela_modelada", (win["pos"], cy, fixo + fora * 0.03),
                     [w + 0.06, hh + 0.06, 0.13], "mat_esquadria", "vidro", rot=(0, rot_y, 0),
                     extra={"padrao": win.get("padrao", "tradicional")})
        else:
            fora = 1 if lado == "direita" else -1
            self.add("painel", "box", (fixo - fora * 0.12, cy, win["pos"]), [0.04, hh, w], "mat_painel_escuro", "vidro")
            self.add("vidro", "box", (fixo, cy, win["pos"]), [0.04, hh, w], "mat_vidro_cenario", "vidro")
            self.add("moldura", "janela_modelada", (fixo + fora * 0.03, cy, win["pos"]),
                     [w + 0.06, hh + 0.06, 0.13], "mat_esquadria", "vidro", rot=(0, rot_y, 0),
                     extra={"padrao": win.get("padrao", "tradicional")})
        # verga saliente + avental sob o peitoril (relevo com sombra)
        room = self.room.get(win.get("room")) if isinstance(win, dict) else None
        if eixo == "z":
            fora = 1 if lado == "frente" else -1
            self.add("verga", "box", (win["pos"], cy + hh / 2 + 0.13, fixo + fora * 0.07), [w + 0.36, 0.13, 0.12], "mat_pedra", "ornamento")
            self.add("avental", "box", (win["pos"], cy - hh / 2 - 0.07, fixo + fora * 0.06), [w + 0.22, 0.09, 0.1], "mat_pedra", "ornamento")
            for sx in (-1, 1):
                self.add("caixilho_lat", "box", (win["pos"] + sx * (w / 2 + 0.1), cy, fixo + fora * 0.08),
                         [0.14, hh + 0.24, 0.07], "mat_pedra", "ornamento")
            if room and room["tipo"] in ("quarto", "suite", "apartamento", "estar", "unidade") and self.rng.random() < 0.7:
                for sx in (-1, 1):
                    self.add("veneziana", "box", (win["pos"] + sx * (w / 2 + w * 0.16 + 0.16), cy, fixo + fora * 0.07),
                             [w * 0.32, hh, 0.04], "mat_porta", "acessorio")
        else:
            fora = 1 if lado == "direita" else -1
            self.add("verga", "box", (fixo + fora * 0.07, cy + hh / 2 + 0.13, win["pos"]), [0.12, 0.13, w + 0.36], "mat_pedra", "ornamento")
            self.add("avental", "box", (fixo + fora * 0.06, cy - hh / 2 - 0.07, win["pos"]), [0.1, 0.09, w + 0.22], "mat_pedra", "ornamento")
            for sz in (-1, 1):
                self.add("caixilho_lat", "box", (fixo + fora * 0.08, cy, win["pos"] + sz * (w / 2 + 0.1)),
                         [0.07, hh + 0.24, 0.14], "mat_pedra", "ornamento")
            if room and room["tipo"] in ("quarto", "suite", "apartamento", "estar", "unidade") and self.rng.random() < 0.7:
                for sz in (-1, 1):
                    self.add("veneziana", "box", (fixo + fora * 0.07, cy, win["pos"] + sz * (w / 2 + w * 0.16 + 0.16)),
                             [0.04, hh, w * 0.32], "mat_porta", "acessorio")
        # ar-condicionado split sob a janela (unidade externa modelada c/ ventoinha ou grelha)
        if room is not None and room["tipo"] in ("quarto", "suite", "apartamento", "escritorio", "consultorio", "sala_aula", "estar") \
                and self.rng.random() < 0.32:
            fora = 1 if lado in ("frente", "direita") else -1
            ay = y_base + sil - 0.48
            if eixo == "z":
                self.add("ar_cond", "ar_condicionado", (win["pos"], ay, fixo + fora * 0.3), [0.85, 0.55, 0.35],
                         "mat_esquadria", "acessorio", rot=(0, LADO_ROT[lado], 0),
                         extra={"tipo_ar": "grade" if self.rng.random() < 0.5 else "ventoinha"})
                for bx in (-0.3, 0.3):
                    self.add("suporte_ar", "box", (win["pos"] + bx, ay - 0.36, fixo + fora * 0.16), [0.07, 0.2, 0.3], "mat_esquadria", "acessorio")
            else:
                self.add("ar_cond", "ar_condicionado", (fixo + fora * 0.3, ay, win["pos"]), [0.85, 0.55, 0.35],
                         "mat_esquadria", "acessorio", rot=(0, LADO_ROT[lado], 0),
                         extra={"tipo_ar": "grade" if self.rng.random() < 0.5 else "ventoinha"})
                for bz in (-0.3, 0.3):
                    self.add("suporte_ar", "box", (fixo + fora * 0.16, ay - 0.36, win["pos"] + bz), [0.3, 0.2, 0.07], "mat_esquadria", "acessorio")
        return sinal

    def kit_porta(self, pos, eixo, fixo, lado, y_base, larg, altura, estilo, tipo_mac="alavanca", manual=False):
        cy = y_base + altura / 2
        rot_y = LADO_ROT[lado]
        sinal = LADO_SINAL[lado]
        if eixo == "z":
            fora = 1 if lado == "frente" else -1
            self.add("porta", "porta_modelada", (pos, cy, fixo), [larg, altura, 0.07],
                     "mat_porta", "estrutural", rot=(0, rot_y, 0), extra={"painel_estilo": estilo})
            hz = fixo + fora * 0.13
            jamb = -1  # trinco no lado local esquerdo -> alavanca aponta ao centro
            hx = pos + jamb * (larg / 2 - 0.17) * sinal if not manual else pos - (larg / 2 - 0.17)
            self.add("macaneta", "macaneta_modelada", (hx, y_base + 1.02, hz), [0.16, 0.06, 0.1],
                     "mat_metal", "acessorio", rot=(0, rot_y, 0), extra={"tipo_macaneta": tipo_mac})
        else:
            fora = 1 if lado == "direita" else -1
            self.add("porta", "porta_modelada", (fixo, cy, pos), [larg, altura, 0.07],
                     "mat_porta", "estrutural", rot=(0, rot_y, 0), extra={"painel_estilo": estilo})
            hx = fixo + fora * 0.13
            jamb = -1
            hz = pos + jamb * (larg / 2 - 0.17) * sinal
            self.add("macaneta", "macaneta_modelada", (hx, y_base + 1.02, hz), [0.16, 0.06, 0.1],
                     "mat_metal", "acessorio", rot=(0, rot_y, 0), extra={"tipo_macaneta": tipo_mac})

    # ---------- segmentos expostos ----------
    def segmentos_expostos(self, vol, nivel_abs):
        vols_nivel = [v for v in self.plan["volumes"] if v["nivel_ini"] <= nivel_abs < v["nivel_ini"] + v["niveis"]]
        lados = [("frente", vol["z"] + vol["d"], vol["x"], vol["x"] + vol["w"], "z"),
                 ("fundo", vol["z"], vol["x"], vol["x"] + vol["w"], "z"),
                 ("esquerda", vol["x"], vol["z"], vol["z"] + vol["d"], "x"),
                 ("direita", vol["x"] + vol["w"], vol["z"], vol["z"] + vol["d"], "x")]
        segs = []
        for nome, fixo, a, b, eixo in lados:
            cobertos = []
            for o in vols_nivel:
                if o["id"] == vol["id"]:
                    continue
                if nome == "frente" and abs(o["z"] - (vol["z"] + vol["d"])) < 0.02:
                    cobertos.append((max(a, o["x"]), min(b, o["x"] + o["w"])))
                elif nome == "fundo" and abs(o["z"] + o["d"] - vol["z"]) < 0.02:
                    cobertos.append((max(a, o["x"]), min(b, o["x"] + o["w"])))
                elif nome == "esquerda" and abs(o["x"] + o["w"] - vol["x"]) < 0.02:
                    cobertos.append((max(a, o["z"]), min(b, o["z"] + o["d"])))
                elif nome == "direita" and abs(o["x"] - (vol["x"] + vol["w"])) < 0.02:
                    cobertos.append((max(a, o["z"]), min(b, o["z"] + o["d"])))
            livres = [(a, b)]
            for c0, c1 in cobertos:
                novos = []
                for s0, s1 in livres:
                    if c0 > s0: novos.append((s0, min(s1, c0)))
                    if c1 < s1: novos.append((max(s0, c1), s1))
                livres = [(s0, s1) for s0, s1 in novos if s1 - s0 > 0.03]
            for s0, s1 in livres:
                segs.append((nome, fixo, s0, s1, eixo))
        return segs

    # ---------- paredes externas + kits ----------
    def paredes_externas(self):
        rng = self.rng
        for vol in self.plan["volumes"]:
            for nivel_abs in range(vol["nivel_ini"], vol["nivel_ini"] + vol["niveis"]):
                y0 = self.floor_base(vol, nivel_abs)
                pe = vol["pe_pav"]
                alto = pe
                if vol["papel"] == "torre_cena":
                    alto = vol["altura_total"] - (y0 - 0.18)
                elif vol["niveis"] == 1 and vol["altura_total"] > pe + 0.5:
                    alto = vol["altura_total"] - (y0 - 0.18)
                rooms_vol = [r for r in self.plan["rooms"] if r["volume_id"] == vol["id"] and r["nivel"] == nivel_abs]
                room_ids = {r["id"] for r in rooms_vol}
                for (lado, fixo, a, b, eixo) in self.segmentos_expostos(vol, nivel_abs):
                    wins = [w for w in self.plan["janelas"] if w["room"] in room_ids and w["lado"] == lado
                            and a - 0.01 <= w["pos"] <= b + 0.01]
                    # UPD-243 (encargo do Mestre): teto da janela ABAIXO do friso/
                    # dentilhado do pavimento (alto-0,55) — o ornamento fica, o
                    # cruzamento e que nao pode existir. Vale p/ abertura e vidro.
                    for w in wins:
                        w["altura"] = round(max(0.35, min(w["altura"], alto - w["sill"] - 0.55)), 3)
                    doors = [d for d in self.plan["portas_externas"] if d["room"] in room_ids and d["lado"] == lado
                             and a - 0.01 <= d["pos"] <= b + 0.01]
                    abert = []
                    for w in wins:
                        abert.append((w["pos"], w["larg"], w["sill"], w["altura"]))
                    door_h = {}
                    for d in doors:
                        hh = 2.25 if d["tipo"] == "veiculo" else (2.4 if d["larg"] > 1.4 else 2.12)
                        door_h[d["pos"]] = hh
                        abert.append((d["pos"], d["larg"], 0.0, hh))
                    # portao de veiculo do galpao/industria na nave (frente)
                    extra_door = None
                    if self.tipo in ("galpao_ativo", "galpao_abandonado", "industria_abandonada") \
                            and vol["papel"] in ("nave", "producao") and lado == "frente" and nivel_abs == vol["nivel_ini"]:
                        extra_door = (vol["x"] + vol["w"] * 0.3, 3.4, 0.0, 3.3)
                        abert.append(extra_door)
                    # vitrine real do comercio na frente do salao (substitui janelas miudas sobrepostas)
                    shop_win = None
                    if self.tipo == "comercio_pequeno" and vol["papel"] == "salao" and lado == "frente" and nivel_abs == 0:
                        sw = min((b - a) * 0.62, 4.4); sc = a + (b - a) * 0.36
                        wins = [w for w in wins if abs(w["pos"] - sc) > sw / 2 + w["larg"] / 2 + 0.1]
                        abert = [ab for ab in abert if abs(ab[0] - sc) > sw / 2 + ab[1] / 2 + 0.1]
                        shop_win = {"pos": sc, "larg": sw, "sill": 0.35, "altura": 2.5, "padrao": "industrial", "eixo": "z"}
                        abert.append((sc, sw, 0.35, 2.5))
                    esp = 0.18 if vol["papel"] in ("nave", "producao") else 0.15
                    # segmentos usam eixo=fixedo (frente/fundo="z"); parede() usa eixo=ao longo da parede
                    self.parede("x" if eixo == "z" else "z", fixo, a, b, y0, alto, abert, "mat_parede", esp)
                    fora = 1 if lado in ("frente", "direita") else -1
                    # pilastras nos limites de comodo da fachada (ritmo da planta em relevo)
                    if lado in ("frente", "fundo"):
                        limites = sorted({round(bx, 3) for r in rooms_vol for bx in (r["x"], r["x"] + r["w"]) if a + 0.28 < bx < b - 0.28})
                        meios = []
                        mm = a + 1.6
                        while mm < b - 0.4:
                            meios.append(round(mm, 3)); mm += 3.0
                        for bx in sorted(set(limites + meios)):
                            if any(abs(bx - c) < lw / 2 + 0.6 for c, lw, _s, _h in abert):
                                continue
                            self.add("pilastra", "box", (bx, y0 + alto / 2, fixo + fora * (esp / 2 + 0.03)),
                                     [0.2, alto, 0.09], "mat_parede")
                    elif eixo == "x":
                        limites_z = sorted({round(bz, 3) for r in rooms_vol for bz in (r["z"], r["z"] + r["d"]) if a + 0.28 < bz < b - 0.28})
                        for bz in limites_z:
                            if any(abs(bz - c) < lw / 2 + 0.6 for c, lw, _s, _h in abert):
                                continue
                            self.add("pilastra", "box", (fixo + fora * (esp / 2 + 0.03), y0 + alto / 2, bz),
                                     [0.09, alto, 0.2], "mat_parede")
                        # clerestorio alto aplicado nos volumes grandes (teatro/galpao/igreja/museu)
                        if vol["papel"] in ("sala", "nave", "producao", "galerias") and alto >= 4.5:
                            pz = a + 1.4
                            while pz < b - 0.8:
                                if not any(abs(pz - c) < lw / 2 + 1.0 for c, lw, _s, _h in abert):
                                    cy2 = y0 + alto * 0.64
                                    self.add("cler_painel", "box", (fixo + fora * 0.1, cy2, pz), [0.05, 1.35, 1.5], "mat_painel_escuro", "vidro")
                                    self.add("cler_vidro", "box", (fixo + fora * 0.16, cy2, pz), [0.03, 1.25, 1.4], "mat_vidro_cenario", "vidro")
                                    self.add("cler_mold", "janela_modelada", (fixo + fora * 0.19, cy2, pz),
                                             [1.5, 1.4, 0.12], "mat_esquadria", "vidro", rot=(0, LADO_ROT[lado], 0),
                                             extra={"padrao": "industrial"})
                                pz += 3.0
                    # friso continuo no topo do segmento (relevo horizontal) —
                    # UPD-243: contorna vaos cujo topo ainda cruze a faixa
                    # (defesa em profundidade; o clamp acima cobre o caso comum)
                    if b - a > 1.2:
                        fy = y0 + alto - 0.28
                        fora = (1 if lado in ("frente", "direita") else -1)
                        spans = [(a, b)]
                        for w in wins:
                            if w["sill"] + w["altura"] > alto - 0.38:
                                c0, c1 = w["pos"] - w["larg"] / 2 - 0.12, w["pos"] + w["larg"] / 2 + 0.12
                                novos = []
                                for s0, s1 in spans:
                                    if c0 > s0:
                                        novos.append((s0, min(s1, c0)))
                                    if c1 < s1:
                                        novos.append((max(s0, c1), s1))
                                spans = [(s0, s1) for s0, s1 in novos if s1 - s0 > 0.18]
                        for s0, s1 in spans:
                            if eixo == "z":
                                self.add("friso", "box", ((s0 + s1) / 2, fy, fixo + fora * 0.1), [s1 - s0, 0.16, 0.07], "mat_pedra", "ornamento")
                            else:
                                self.add("friso", "box", (fixo + fora * 0.1, fy, (s0 + s1) / 2), [0.07, 0.16, s1 - s0], "mat_pedra", "ornamento")
                    # base bicolor + dentilhado sob a cornija (relevo continuo da fachada)
                    eh_topo = nivel_abs == vol["nivel_ini"] + vol["niveis"] - 1
                    if eixo == "z":
                        self.add("base_faixa", "box", ((a + b) / 2, y0 + 0.35, fixo + fora * (esp / 2 + 0.025)),
                                 [b - a, 0.7, 0.07], "mat_base")
                        if eh_topo:
                            dx_ = a + 0.35
                            while dx_ < b - 0.2:
                                # UPD-243: dentilho nao cruza janela alta (contorna como o friso)
                                if not any(w["sill"] + w["altura"] > alto - 0.56 and abs(dx_ - w["pos"]) < w["larg"] / 2 + 0.14 for w in wins):
                                    self.add("dentil", "box", (dx_, y0 + alto - 0.44, fixo + fora * (esp / 2 + 0.04)),
                                             [0.16, 0.13, 0.09], "mat_pedra", "ornamento")
                                dx_ += 0.5
                    else:
                        self.add("base_faixa", "box", (fixo + fora * (esp / 2 + 0.025), y0 + 0.35, (a + b) / 2),
                                 [0.07, 0.7, b - a], "mat_base")
                        if eh_topo:
                            dz_ = a + 0.35
                            while dz_ < b - 0.2:
                                if not any(w["sill"] + w["altura"] > alto - 0.56 and abs(dz_ - w["pos"]) < w["larg"] / 2 + 0.14 for w in wins):
                                    self.add("dentil", "box", (fixo + fora * (esp / 2 + 0.04), y0 + alto - 0.44, dz_),
                                             [0.09, 0.13, 0.16], "mat_pedra", "ornamento")
                                dz_ += 0.5
                    for w in wins:
                        if a - 0.01 <= w["pos"] <= b + 0.01:
                            self.kit_janela(w, lado, fixo, y0)
                            # sacada de apartamento (predio): laje mao-francesa + guarda-corpo apoiado
                            room_w = self.room.get(w["room"])
                            if self.tipo == "predio_residencial" and vol["papel"] == "torre" and lado == "frente" \
                                    and nivel_abs > vol["nivel_ini"] and room_w is not None and room_w["tipo"] == "apartamento" \
                                    and vol["x"] + 1.1 < w["pos"] - w["larg"] / 2 and w["pos"] + w["larg"] / 2 < vol["x"] + vol["w"] - 1.1 \
                                    and self.rng.random() < 0.65:
                                yb = y0 + w["sill"] - 0.18
                                self.add("sacada", "box", (w["pos"], yb, fixo + 0.48), [w["larg"] + 0.3, 0.09, 0.95], "mat_pedra")
                                for ddx in (-w["larg"] / 2, w["larg"] / 2):
                                    self.add("mao_francesa_sac", "box", (w["pos"] + ddx, yb - 0.24, fixo + 0.25),
                                             [0.07, 0.65, 0.07], "mat_esquadria", "acessorio", rot=(45, 0, 0))
                                self.add("guarda_sac", "box", (w["pos"], yb + 0.55, fixo + 0.92), [w["larg"] + 0.3, 0.06, 0.06], "mat_esquadria", "acessorio")
                                for fx in (-0.42, -0.14, 0.14, 0.42):
                                    self.add("bal_sac", "box", (w["pos"] + fx * w["larg"], yb + 0.28, fixo + 0.92),
                                             [0.05, 0.5, 0.05], "mat_esquadria", "acessorio")
                    if shop_win:
                        self.kit_janela(shop_win, lado, fixo, y0)
                    for d in doors:
                        estilo = "garagem" if d["tipo"] == "veiculo" else ("vidro" if d["larg"] > 1.4 else "lisa")
                        room = self.room[d["room"]]
                        if room["tipo"] in ("hall", "recepcao", "foyer") and d["tipo"] == "principal":
                            estilo = "vidro"
                        self.kit_porta(d["pos"], eixo, fixo, lado, y0, d["larg"], door_h[d["pos"]], estilo,
                                       tipo_mac="pomo" if estilo == "lisa" and rng.random() < 0.4 else "alavanca")
                        if estilo == "vidro" and d["tipo"] == "principal":
                            gy = y0 + door_h[d["pos"]] * 0.66
                            if eixo == "z":
                                self.add("porta_vidro", "box", (d["pos"], gy, fixo + fora * 0.1),
                                         [d["larg"] * 0.62, door_h[d["pos"]] * 0.46, 0.03], "mat_vidro_cenario", "vidro")
                            else:
                                self.add("porta_vidro", "box", (fixo + fora * 0.1, gy, d["pos"]),
                                         [0.03, door_h[d["pos"]] * 0.46, d["larg"] * 0.62], "mat_vidro_cenario", "vidro")
                    if extra_door:
                        self.kit_porta(extra_door[0], eixo, fixo, lado, y0, extra_door[1], extra_door[3], "garagem")
                        self.add("doca", "box", (extra_door[0], 0.45, fixo + 1.15), [extra_door[1] + 0.8, 0.9, 2.3], "mat_pedra")
                        self.add("doca_etiqueta", "box", (extra_door[0], 0.92, fixo + 2.28), [extra_door[1] + 0.8, 0.05, 0.06], "mat_esquadria", "acessorio")
            # plinto do volume (so no terreo dele)
            if vol["nivel_ini"] == 0:
                self.add("plinto", "box", (vol["x"] + vol["w"] / 2, 0.09, vol["z"] + vol["d"] / 2),
                         [vol["w"] + 0.35, 0.18, vol["d"] + 0.35], "mat_pedra")

    def cantoneiras(self):
        vistos = set()
        for vol in self.plan["volumes"]:
            x0, z0, x1, z1 = vol["x"], vol["z"], vol["x"] + vol["w"], vol["z"] + vol["d"]
            cantos = [((x0, z0), (1, 1)), ((x1, z0), (-1, 1)), ((x1, z1), (-1, -1)), ((x0, z1), (1, -1))]
            for nivel_abs in range(vol["nivel_ini"], vol["nivel_ini"] + vol["niveis"]):
                if nivel_abs == 0:
                    expos = {(s[0]) for s in self.segmentos_expostos(vol, nivel_abs)}
                def exposto(lado):
                    return any(s[0] == lado for s in self.segmentos_expostos(vol, nivel_abs))
                y0 = self.floor_base(vol, nivel_abs)
                h = vol["pe_pav"] if not (vol["niveis"] == 1 and vol["altura_total"] > vol["pe_pav"] + 0.5) else vol["altura_total"] - (y0 - 0.18)
                lados_canto = {(x0, z0): ("esquerda", "fundo"), (x1, z0): ("direita", "fundo"),
                               (x1, z1): ("direita", "frente"), (x0, z1): ("esquerda", "frente")}
                rot_map = {(1, -1): 0, (-1, -1): 90, (-1, 1): 180, (1, 1): 270}
                for (cx, cz), (sx, sz) in cantos:
                    l1, l2 = lados_canto[(cx, cz)]
                    if not (exposto(l1) and exposto(l2)):
                        continue
                    chave = (round(cx, 2), round(cz, 2), nivel_abs)
                    if chave in vistos:
                        continue
                    vistos.add(chave)
                    self.add("cantoneira", "cantoneira", (cx, y0 + h / 2, cz), [0.38, h, 0.38],
                             "mat_esquadria", "ornamento", rot=(0, rot_map[(sx, sz)], 0))

    # ---------- divisorias internas + portas internas ----------
    def divisorias(self):
        rooms = self.plan["rooms"]
        for i, a in enumerate(rooms):
            for b in rooms[i + 1:]:
                if a["nivel"] != b["nivel"]:
                    continue
                va = self.vol[a["volume_id"]]; vb = self.vol[b["volume_id"]]
                y0 = self.floor_base(va, a["nivel"])
                h = va["pe_pav"] if not (va["niveis"] == 1 and va["altura_total"] > va["pe_pav"] + 0.5) else va["altura_total"] - (y0 - 0.18)
                porta = self.portas_int.get(frozenset((a["id"], b["id"])))
                if abs(a["x"] + a["w"] - b["x"]) < 0.12 or abs(b["x"] + b["w"] - a["x"]) < 0.12:
                    fixo = a["x"] + a["w"] if abs(a["x"] + a["w"] - b["x"]) < 0.02 else b["x"] + b["w"]
                    ini = max(a["z"], b["z"]); fim = min(a["z"] + a["d"], b["z"] + b["d"])
                    if fim - ini < 0.8:
                        continue
                    abert = [(porta["pos"], porta["larg"], 0.0, 2.1)] if porta and abs(porta["fixo"] - fixo) < 0.03 and porta["eixo"] == "x" else []
                    self.parede("z", fixo, ini, fim, y0, h, abert, "mat_parede", 0.09)
                    if abert:
                        self._porta_interna(porta, "z", fixo, y0, a, b)
                elif abs(a["z"] + a["d"] - b["z"]) < 0.12 or abs(b["z"] + b["d"] - a["z"]) < 0.12:
                    fixo = a["z"] + a["d"] if abs(a["z"] + a["d"] - b["z"]) < 0.02 else b["z"] + b["d"]
                    ini = max(a["x"], b["x"]); fim = min(a["x"] + a["w"], b["x"] + b["w"])
                    if fim - ini < 0.8:
                        continue
                    abert = [(porta["pos"], porta["larg"], 0.0, 2.1)] if porta and abs(porta["fixo"] - fixo) < 0.03 and porta["eixo"] == "z" else []
                    self.parede("x", fixo, ini, fim, y0, h, abert, "mat_parede", 0.09)
                    if abert:
                        self._porta_interna(porta, "x", fixo, y0, a, b)

    def _porta_interna(self, porta, eixo, fixo, y0, a, b):
        # folha no va com a face virada p/ a (corredor/hall): rotacao conforme o lado de a
        if eixo == "x":
            lado = "fundo" if a["z"] + a["d"] <= fixo + 0.01 else "frente"
            self.kit_porta(porta["pos"], "z", fixo, lado, y0, porta["larg"], 2.1, "2paineis")
        else:
            lado = "esquerda" if a["x"] + a["w"] <= fixo + 0.01 else "direita"
            self.kit_porta(porta["pos"], "x", fixo, lado, y0, porta["larg"], 2.1, "2paineis")

    # ---------- lajes de piso + escadas ----------
    def pisos_e_escadas(self):
        for r in self.plan["rooms"]:
            v = self.vol[r["volume_id"]]
            y0 = self.floor_base(v, r["nivel"])
            self.add("piso", "box", (r["x"] + r["w"] / 2, y0 - 0.05, r["z"] + r["d"] / 2),
                     [r["w"], 0.1, r["d"]], "mat_piso")
        # escadas: voos de degraus dentro dos comodos escada (todos os niveis exceto o ultimo do volume)
        escadas = [r for r in self.plan["rooms"] if r["tipo"] == "escada"]
        por_vol = {}
        for r in escadas:
            por_vol.setdefault(r["volume_id"], []).append(r)
        for vid, rs in por_vol.items():
            v = self.vol[vid]
            ultimo = v["nivel_ini"] + v["niveis"] - 1
            for r in rs:
                if r["nivel"] >= ultimo and v["papel"] != "torre":
                    continue
                y0 = self.floor_base(v, r["nivel"])
                pe = v["pe_pav"]
                horizontal = r["w"] >= r["d"]
                along = max(r["w"], r["d"]); larg = min(r["w"], r["d"]) - 0.3
                ndeg = max(6, int(pe / 0.18))
                run = (along - 0.5) / ndeg
                for i in range(ndeg):
                    frac = (i + 1) / ndeg
                    yy = y0 + pe * frac - 0.05
                    if horizontal:
                        self.add("degrau", "box", (r["x"] + 0.25 + run * (i + 0.5), yy, r["z"] + r["d"] / 2),
                                 [run + 0.03, 0.09, larg], "mat_pedra")
                    else:
                        self.add("degrau", "box", (r["x"] + r["w"] / 2, yy, r["z"] + 0.25 + run * (i + 0.5)),
                                 [larg, 0.09, run + 0.03], "mat_pedra")
                # patamar no topo do lance
                if horizontal:
                    self.add("patamar_esc", "box", (r["x"] + r["w"] - 0.35, y0 + pe - 0.05, r["z"] + r["d"] / 2),
                             [0.7, 0.1, larg], "mat_pedra")
                else:
                    self.add("patamar_esc", "box", (r["x"] + r["w"] / 2, y0 + pe - 0.05, r["z"] + r["d"] - 0.35),
                             [larg, 0.1, 0.7], "mat_pedra")

    # ---------- telhados ----------
    def _empenas(self, vol, top_y, eixo_ridge, rise, ang, mat="mat_parede"):
        x0, z0, w, d = vol["x"], vol["z"], vol["w"], vol["d"]
        fatias = max(6, int((d if eixo_ridge == "x" else w) / 0.5))
        total = d if eixo_ridge == "x" else w
        half = total / 2
        queda = (total / fatias / 2) * math.tan(math.radians(ang)) + 0.04
        for i in range(fatias):
            c = (z0 if eixo_ridge == "x" else x0) + total * (i + 0.5) / fatias
            rel = (c - (z0 if eixo_ridge == "x" else x0)) - half
            hh = rise * (1 - abs(rel) / max(half, 0.01)) - queda
            if hh < 0.04:
                continue
            if eixo_ridge == "x":
                for xe in (x0 + 0.075, x0 + w - 0.075):
                    self.add("empena", "box", (xe, top_y + hh / 2, c), [0.15, hh, total / fatias], mat)
            else:
                for ze in (z0 + 0.075, z0 + d - 0.075):
                    self.add("empena", "box", (c, top_y + hh / 2, ze), [total / fatias, hh, 0.15], mat)

    def telhado_volume(self, vol):
        rng = self.rng
        x0, z0, w, d = vol["x"], vol["z"], vol["w"], vol["d"]
        cx, cz = x0 + w / 2, z0 + d / 2
        top_y = self.vol_top(vol)
        estilo = vol["telhado"]
        if self.tipo == "predio_residencial" and vol["papel"] == "torre" and self.rec["perfil_estilo"] == "centro_moderno":
            estilo = "plana"
        extra_tel = {"telha_larg_m": 0.38, "telha_alt_m": 0.34, "relevo_m": 0.04, "espessura_m": 0.05}
        if estilo == "plana":
            self.add("laje_cob", "box", (cx, top_y + 0.06, cz), [w + 0.3, 0.12, d + 0.3], "mat_pedra")
            ph = 0.55
            self.add("plat_f", "box", (cx, top_y + 0.12 + ph / 2, z0 + d - 0.09), [w, ph, 0.18], "mat_parede")
            self.add("plat_t", "box", (cx, top_y + 0.12 + ph / 2, z0 + 0.09), [w, ph, 0.18], "mat_parede")
            self.add("plat_e", "box", (x0 + 0.09, top_y + 0.12 + ph / 2, cz), [0.18, ph, d], "mat_parede")
            self.add("plat_d", "box", (x0 + w - 0.09, top_y + 0.12 + ph / 2, cz), [0.18, ph, d], "mat_parede")
            slab_top = top_y + 0.12
            if rng.random() < 0.8:
                hx = cx + rng.uniform(-w / 4, w / 4); hz = cz + rng.uniform(-d / 4, d / 4)
                self.add("hvac", "box", (hx, slab_top + 0.35, hz), [1.6, 0.7, 1.1], "mat_esquadria", "acessorio")
                self.add("hvac_vent", "cylinder", (hx, slab_top + 0.85, hz), [0.45, 0.3, 0.45], "mat_pedra", "acessorio")
            if rng.random() < 0.45 and vol["papel"] != "podium":
                self.add("caixa_agua", "caixa_agua_modelada", (x0 + w - 1.5, slab_top + 0.48, z0 + 1.5), [1.1, 0.95, 1.1], "mat_agua_azul", "acessorio")
            # antena de telhado / torre de celular / torre d'agua (UPD-239, por seed)
            if rng.random() < 0.55:
                self.add("antena", "antena_modelada", (cx + rng.uniform(-w / 4, w / 4), slab_top + 1.3, cz + rng.uniform(-d / 4, d / 4)),
                         [0.9, 2.6, 0.9], "mat_metal", "acessorio")
            if vol["papel"] == "torre" and rng.random() < 0.18:
                self.add("torre_celular", "torre_celular", (x0 + 1.6, slab_top + 4.5, z0 + 1.6), [1.6, 9.0, 1.6], "mat_esquadria", "acessorio")
            if vol["papel"] == "torre" and rng.random() < 0.3:
                self.add("torre_agua", "torre_agua", (x0 + w - 1.8, slab_top + 1.7, z0 + d - 1.8), [2.4, 3.4, 2.4], "mat_esquadria", "acessorio")
            if vol["papel"] == "torre" and self.rec["perfil_estilo"] == "centro_moderno":
                pw2, pd2 = w * 0.42, d * 0.4
                self.add("casa_maquinas", "box", (cx - w * 0.12, slab_top + 1.05, cz - d * 0.1), [pw2, 2.1, pd2], "mat_parede")
                self.add("cm_teto", "box", (cx - w * 0.12, slab_top + 2.16, cz - d * 0.1), [pw2 + 0.3, 0.12, pd2 + 0.3], "mat_pedra")
                self.add("cm_janela", "janela_modelada", (cx - w * 0.12, slab_top + 1.25, cz - d * 0.1 + pd2 / 2 + 0.06),
                         [1.7, 1.1, 0.13], "mat_esquadria", "vidro", extra={"padrao": "prairie"})
                self.add("cm_vidro", "box", (cx - w * 0.12, slab_top + 1.25, cz - d * 0.1 + pd2 / 2 + 0.02),
                         [1.6, 1.0, 0.04], "mat_vidro_cenario", "vidro")
            return
        if estilo == "monitor":
            estilo = "2aguas"
        if estilo == "1agua":
            ang = 11.0
            comp = d + 0.8; subida = comp * math.tan(math.radians(ang))
            self.add("telhado_1a", "telha_modelada", (cx, top_y + subida / 2 + 0.03, cz),
                     [w + 0.7, 0.06, comp], "mat_telhado", rot=(ang, 0, 0), extra=extra_tel)
            self.add("empena_alta", "box", (cx, top_y + subida / 2, z0 + 0.075), [w, subida, 0.15], "mat_parede")
            # UPD-241: fatias RETAS em degraus (altura na borda alta) — rotacionar
            # fazia a empena ler como rampa inclinada de tijolo nas laterais.
            for sx_ in (-1, 1):
                for i in range(10):
                    zc_ = z0 + d * (i + 0.5) / 10
                    z_hi = zc_ - (d / 10) / 2
                    hm = subida * (0.5 - (z_hi - cz) / comp)
                    if hm < 0.04:
                        continue
                    self.add("empena_lat", "box", (cx + sx_ * (w / 2 - 0.075), top_y + hm / 2, zc_),
                             [0.15, hm, d / 10], "mat_parede")
            return
        # 2aguas (com monitor opcional de galpao/industria)
        ang = 30.0 if vol["papel"] == "nave" and self.tipo == "igreja" else 19.0
        ridge_x = w >= d
        if ridge_x:
            half = d / 2 + 0.35; rise = half * math.tan(math.radians(ang))
            comp = math.hypot(half, rise) + 0.3
            cy_ = top_y + rise / 2 + 0.02
            self.add("telhado_f", "telha_modelada", (cx, cy_, cz + half / 2), [w + 0.7, 0.06, comp],
                     "mat_telhado", rot=(ang, 0, 0), extra=extra_tel)
            self.add("telhado_t", "telha_modelada", (cx, cy_, cz - half / 2), [w + 0.7, 0.06, comp],
                     "mat_telhado", rot=(-ang, 0, 0), extra=extra_tel)
            self.add("cumeeira", "box", (cx, top_y + rise + 0.07, cz), [w + 0.75, 0.13, 0.32], "mat_telhado")
            for ez in (cz - half - 0.13, cz + half + 0.13):  # UPD-241: encostada na borda da telha (0.33 flutuava)
                self.add("fascia_beiral", "box", (cx, top_y + 0.02, ez), [w + 0.75, 0.16, 0.07], "mat_esquadria", "acessorio")
            if rng.random() < 0.65 and w >= 4 and d >= 4:
                dx_ = cx + rng.uniform(-w / 4, w / 4); dz_ = cz + half * 0.42
                y_slope = top_y + rise * (1 - abs(dz_ - cz) / max(half, 0.01))
                self.add("dormer", "box", (dx_, y_slope + 0.28, dz_), [1.15, 1.05, 0.95], "mat_parede")
                self.add("dormer_painel", "box", (dx_, y_slope + 0.42, dz_ + 0.49), [0.85, 0.8, 0.04], "mat_painel_escuro", "vidro")
                self.add("dormer_vidro", "box", (dx_, y_slope + 0.42, dz_ + 0.52), [0.8, 0.75, 0.03], "mat_vidro_cenario", "vidro")
                self.add("dormer_mold", "janela_modelada", (dx_, y_slope + 0.42, dz_ + 0.55), [0.92, 0.86, 0.12],
                         "mat_esquadria", "vidro", extra={"padrao": "craftsman"})
                self.add("dormer_telhado", "telha_modelada", (dx_, y_slope + 0.98, dz_ + 0.02), [1.45, 0.06, 1.3],
                         "mat_telhado", rot=(24, 0, 0), extra=extra_tel)
            self._empenas(vol, top_y, "x", rise, ang)
            ridge_y = top_y + rise; ridge_dir = "x"
        else:
            half = w / 2 + 0.35; rise = half * math.tan(math.radians(ang))
            comp = math.hypot(half, rise) + 0.3
            cy_ = top_y + rise / 2 + 0.02
            self.add("telhado_d", "telha_modelada", (cx + half / 2, cy_, cz), [comp, 0.06, d + 0.7],
                     "mat_telhado", rot=(0, 0, -ang), extra=extra_tel)
            self.add("telhado_e", "telha_modelada", (cx - half / 2, cy_, cz), [comp, 0.06, d + 0.7],
                     "mat_telhado", rot=(0, 0, ang), extra=extra_tel)
            self.add("cumeeira", "box", (cx, top_y + rise + 0.07, cz), [0.32, 0.13, d + 0.75], "mat_telhado")
            for ex in (cx - half - 0.13, cx + half + 0.13):  # UPD-241: idem
                self.add("fascia_beiral", "box", (ex, top_y + 0.02, cz), [0.07, 0.16, d + 0.75], "mat_esquadria", "acessorio")
            if rng.random() < 0.65 and w >= 4 and d >= 4:
                dz_ = cz + rng.uniform(-d / 4, d / 4); dx_ = cx + half * 0.42
                y_slope = top_y + rise * (1 - abs(dx_ - cx) / max(half, 0.01))
                self.add("dormer", "box", (dx_, y_slope + 0.28, dz_), [0.95, 1.05, 1.15], "mat_parede")
                self.add("dormer_painel", "box", (dx_ + 0.49, y_slope + 0.42, dz_), [0.04, 0.8, 0.85], "mat_painel_escuro", "vidro")
                self.add("dormer_vidro", "box", (dx_ + 0.52, y_slope + 0.42, dz_), [0.03, 0.75, 0.8], "mat_vidro_cenario", "vidro")
                self.add("dormer_mold", "janela_modelada", (dx_ + 0.55, y_slope + 0.42, dz_), [0.92, 0.86, 0.12],
                         "mat_esquadria", "vidro", rot=(0, 90, 0), extra={"padrao": "craftsman"})
                self.add("dormer_telhado", "telha_modelada", (dx_ + 0.05, y_slope + 0.98, dz_), [1.3, 0.06, 1.45],
                         "mat_telhado", rot=(0, 0, -24), extra=extra_tel)
            self._empenas(vol, top_y, "z", rise, ang)
            ridge_y = top_y + rise; ridge_dir = "z"
        # antena de cumeeira (base enterrada no ridge)
        if rng.random() < 0.4:
            if ridge_dir == "x":
                self.add("antena", "antena_modelada", (cx + rng.uniform(-w / 4, w / 4), ridge_y + 1.0, cz), [0.9, 2.2, 0.9], "mat_metal", "acessorio")
            else:
                self.add("antena", "antena_modelada", (cx, ridge_y + 1.0, cz + rng.uniform(-d / 4, d / 4)), [0.9, 2.2, 0.9], "mat_metal", "acessorio")
        # chamine/respiros assentados na cumeeira
        if rng.random() < 0.5:
            if ridge_dir == "x":
                chx = cx + rng.uniform(-w / 4, w / 4)
                self.add("chamine", "box", (chx, ridge_y - 0.2 + 0.55, cz), [0.55, 1.3, 0.55], "mat_parede")
                self.add("chamine_capa", "box", (chx, ridge_y - 0.2 + 1.36, cz), [0.73, 0.12, 0.73], "mat_pedra", "acessorio")
            else:
                chz = cz + rng.uniform(-d / 4, d / 4)
                self.add("chamine", "box", (cx, ridge_y - 0.2 + 0.55, chz), [0.55, 1.3, 0.55], "mat_parede")
                self.add("chamine_capa", "box", (cx, ridge_y - 0.2 + 1.36, chz), [0.73, 0.12, 0.73], "mat_pedra", "acessorio")
        if vol["telhado"] == "monitor":
            # claraboia-monitor sobre a cumeeira: base embutida + capa + respiros
            if ridge_dir == "x":
                self.add("monitor", "box", (cx, ridge_y - 0.05 + 0.3, cz), [w * 0.55, 0.6, 1.3], "mat_parede")
                self.add("monitor_capa", "telha_modelada", (cx, ridge_y + 0.62, cz), [w * 0.55 + 0.5, 0.06, 1.9], "mat_telhado", extra=extra_tel)
                for vx in (-w * 0.16, 0.16 * w):
                    self.add("monitor_vent", "cylinder", (cx + vx, ridge_y + 0.9, cz), [0.34, 0.5, 0.34], "mat_esquadria", "acessorio")
            else:
                self.add("monitor", "box", (cx, ridge_y - 0.05 + 0.3, cz), [1.3, 0.6, d * 0.55], "mat_parede")
                self.add("monitor_capa", "telha_modelada", (cx, ridge_y + 0.62, cz), [1.9, 0.06, d * 0.55 + 0.5], "mat_telhado", extra=extra_tel)
                for vz in (-d * 0.16, 0.16 * d):
                    self.add("monitor_vent", "cylinder", (cx, ridge_y + 0.9, cz + vz), [0.34, 0.5, 0.34], "mat_esquadria", "acessorio")

    # ---------- entrada/terreno ----------
    def terreno(self):
        rng = self.rng
        # patamar/caminho na porta principal
        for d in self.plan["portas_externas"]:
            if d["tipo"] != "principal":
                continue
            room = self.room[d["room"]]
            vol = self.vol[room["volume_id"]]
            y0 = self.floor_base(vol, room["nivel"])
            if d["lado"] == "frente":
                zf = room["z"] + room["d"]
                self.add("patamar", "box", (d["pos"], 0.06, zf + 1.0), [d["larg"] + 1.6, 0.12, 2.0], "mat_pedra")
                self.add("degrau1", "box", (d["pos"], y0 - 0.09, zf + 0.25), [d["larg"] + 0.7, 0.1, 0.5], "mat_pedra")
                # vasos ladeando a porta + luminarias de parede + quadro eletrico ao lado (UPD-239)
                if self.tipo in ("casa", "casa_abandonada", "posto_saude", "museu", "teatro_ativo", "teatro_abandonado", "escola"):
                    for i, sx in enumerate((-1, 1)):
                        self.add("vaso", "vaso_planta", (d["pos"] + sx * (d["larg"] / 2 + 0.75), 0.5, zf + 0.55),
                                 [0.55, 0.95, 0.55], "mat_pedra" if i else "mat_telhado", "ornamento",
                                 extra={"semente": int(self.rec["seed"]) % 7919 + i * 131})
                for sx in (-1, 1):
                    lx = d["pos"] + sx * (d["larg"] / 2 + 0.42)
                    self.add("luminaria_braco", "box", (lx, y0 + 2.42, zf + 0.16), [0.05, 0.05, 0.3], "mat_poste", "acessorio")
                    self.add("luminaria", "box", (lx, y0 + 2.28, zf + 0.34), [0.17, 0.24, 0.17], "mat_poste", "acessorio")
                    self.add("luminaria_lente", "box", (lx, y0 + 2.28, zf + 0.44), [0.12, 0.17, 0.03], "mat_lampada", "acessorio")
                if self.tipo in ("predio_residencial", "comercio_pequeno", "galpao_ativo", "galpao_abandonado",
                                 "industria_abandonada", "posto_saude", "escola") and self.rng.random() < 0.7:
                    qx = d["pos"] + d["larg"] / 2 + 0.85
                    if qx < room["x"] + room["w"] - 0.35:
                        self.add("quadro", "quadro_eletrico", (qx, 1.5, zf + 0.12), [0.55, 0.8, 0.16], "mat_esquadria", "acessorio")
                if self.tipo in ("casa", "casa_abandonada"):
                    my = y0 + 2.35
                    self.add("alpendre", "box", (d["pos"], my, zf + 0.85), [3.2, 0.08, 1.7], "mat_telhado", rot=(8, 0, 0),
                             extra={"telha_larg_m": 0.38, "telha_alt_m": 0.34, "relevo_m": 0.04, "espessura_m": 0.05})
                    for dx in (-1.45, 1.45):
                        self.add("coluna_alpendre", "cylinder", (d["pos"] + dx, (0.12 + my) / 2, zf + 1.5),
                                 [0.13, my - 0.12, 0.13], "mat_pedra")
            elif d["lado"] == "fundo":
                self.add("patamar", "box", (d["pos"], 0.06, room["z"] - 1.0), [d["larg"] + 1.6, 0.12, 2.0], "mat_pedra")
            break
        if self.tipo == "comercio_pequeno":
            salao = next((r for r in self.plan["rooms"] if r["tipo"] == "salao"), None)
            if salao:
                v = self.vol[salao["volume_id"]]
                zf = salao["z"] + salao["d"]
                self.add("calcada_loja", "box", (salao["x"] + salao["w"] / 2, 0.055, zf + 0.95), [salao["w"] + 0.4, 0.11, 1.9], "mat_pedra")
                self.add("letreiro", "box", (salao["x"] + salao["w"] / 2, self.floor_base(v, 0) + 2.95, zf + 0.09),
                         [salao["w"] * 0.8, 0.65, 0.12], "mat_faixa", "ornamento")
                # neon: filetes emissivos na faixa + lamina perpendicular na quina
                for fy in (self.floor_base(v, 0) + 2.62, self.floor_base(v, 0) + 3.28):
                    self.add("neon_filete", "box", (salao["x"] + salao["w"] / 2, fy, zf + 0.17),
                             [salao["w"] * 0.8, 0.06, 0.04], "mat_neon_rosa", "acessorio")
                bx = salao["x"] + salao["w"] - 0.15
                self.add("lamina_neon_sup", "box", (bx + 0.35, self.floor_base(v, 0) + 3.1, zf + 0.3), [0.75, 0.07, 0.07], "mat_metal", "acessorio")
                self.add("lamina_neon", "box", (bx + 0.72, self.floor_base(v, 0) + 2.45, zf + 0.3), [0.07, 1.25, 0.62], "mat_neon_ciano", "acessorio")
        # calcada na frente (todos exceto galpao/industria, que tem patio proprio)
        if self.tipo not in ("galpao_ativo", "galpao_abandonado", "industria_abandonada", "comercio_pequeno", "estadio"):
            minx0 = min(v["x"] for v in self.plan["volumes"]); maxx0 = max(v["x"] + v["w"] for v in self.plan["volumes"])
            maxz0 = max(v["z"] + v["d"] for v in self.plan["volumes"])
            self.add("calcada", "box", ((minx0 + maxx0) / 2, 0.045, maxz0 + 0.95), [(maxx0 - minx0) + 0.6, 0.09, 1.9], "mat_pedra")
            self.add("meio_fio", "box", ((minx0 + maxx0) / 2, 0.07, maxz0 + 2.0), [(maxx0 - minx0) + 0.6, 0.14, 0.18], "mat_base")
        # patio + cerca frontal com portao (casa/escola/posto/museu/igreja): conjunto de rua, nao ilha no vazio
        if self.tipo in ("casa", "casa_abandonada", "escola", "posto_saude", "museu", "igreja"):
            minx = min(v["x"] for v in self.plan["volumes"]); maxx = max(v["x"] + v["w"] for v in self.plan["volumes"])
            minz = min(v["z"] for v in self.plan["volumes"]); maxz = max(v["z"] + v["d"] for v in self.plan["volumes"])
            self.add("patio", "box", ((minx + maxx) / 2, 0.03, (minz + maxz) / 2 + 0.8),
                     [(maxx - minx) + 1.6, 0.06, (maxz - minz) + 3.2], "mat_pedra")
            zfence = maxz + 1.8
            gate_x = porta_pr["pos"] if (porta_pr := next((d for d in self.plan["portas_externas"] if d["tipo"] == "principal"), None)) else (minx + maxx) / 2
            pad_grade = {"casa": "losango", "casa_abandonada": "verticais", "escola": "verticais",
                         "posto_saude": "verticais", "museu": "oval", "igreja": "losango"}.get(self.tipo, "verticais")
            for a_, b_ in ((minx - 0.2, gate_x - 1.35), (gate_x + 1.35, maxx + 0.2)):
                if b_ - a_ < 0.4:
                    continue
                self.add("cerca", "grade_modelada", ((a_ + b_) / 2, 0.06 + 0.575, zfence), [b_ - a_, 1.15, 0.06],
                         "mat_cerca", "acessorio", extra={"padrao": pad_grade})
            for gx in (gate_x - 1.35, gate_x + 1.35):
                self.add("poste_portao", "box", (gx, 0.7, zfence), [0.18, 1.35, 0.18], "mat_pedra")
            for sx in (-1, 1):
                self.add("portao", "grade_modelada", (gate_x + sx * 0.68, 0.06 + 0.55, zfence), [1.3, 1.1, 0.05],
                         "mat_cerca", "acessorio", extra={"padrao": pad_grade})
        # postes de luz na calcada + gerador nos fundos (UPD-239)
        if self.tipo not in ("galpao_ativo", "galpao_abandonado", "industria_abandonada", "estadio"):
            minx = min(v["x"] for v in self.plan["volumes"]); maxx = max(v["x"] + v["w"] for v in self.plan["volumes"])
            maxz = max(v["z"] + v["d"] for v in self.plan["volumes"])
            px = minx + 1.2 + self.rng.uniform(0, 2.0)
            while px < maxx - 0.4:
                pz = maxz + 2.15
                self.add("poste_luz", "poste_luz", (px, 2.75, pz), [1.8, 5.5, 0.2], "mat_poste", "acessorio", rot=(0, -90, 0))
                self.add("lampada_cabeca", "box", (px, 5.32, pz + 1.55), [0.3, 0.12, 0.55], "mat_poste", "acessorio")
                self.add("lampada_lente", "box", (px, 5.24, pz + 1.55), [0.22, 0.05, 0.42], "mat_lampada", "acessorio")
                px += self.rng.uniform(9.0, 13.0)
        if self.tipo in ("galpao_ativo", "galpao_abandonado", "industria_abandonada", "comercio_pequeno") and self.rng.random() < 0.65:
            minx = min(v["x"] for v in self.plan["volumes"]); minz = min(v["z"] for v in self.plan["volumes"])
            self.add("gerador", "gerador", (minx + 1.4, 0.55, minz - 1.1), [2.2, 1.05, 1.0], "mat_esquadria", "acessorio",
                     rot=(0, self.rng.choice([0, 90]), 0))
        # tanques industriais + tubulacao com valvula nos fundos (UPD-240)
        if self.tipo in ("galpao_ativo", "galpao_abandonado", "industria_abandonada"):
            minx = min(v["x"] for v in self.plan["volumes"]); maxx = max(v["x"] + v["w"] for v in self.plan["volumes"])
            minz = min(v["z"] for v in self.plan["volumes"])
            nave = next((v for v in self.plan["volumes"] if v["papel"] in ("nave", "producao")), None)
            if nave is not None:
                top_y = self.vol_top(nave)
                self.add("tubulacao_parede", "tubulacao", (nave["x"] + nave["w"] + 0.28, top_y / 2, nave["z"] + 1.2),
                         [0.35, top_y, 0.35], "mat_metal", "acessorio",
                         extra={"pontos": [[0, -top_y / 2 + 0.2, 0], [0, top_y / 2 - 0.3, 0]], "raio_m": 0.09, "valvula_em": 0})
            if self.rng.random() < 0.75:
                tx, tz = maxx - 1.9, minz - 2.1
                self.add("tanque_ind", "tanque_industrial", (tx, 1.72, tz), [2.4, 3.4, 2.4], "mat_metal", "acessorio")
                self.add("tubulacao_tanque", "tubulacao", (tx, 1.55, tz + 1.55), [0.3, 1.3, 2.2], "mat_metal", "acessorio",
                         extra={"pontos": [[0, -0.55, -1.0], [0, -0.55, 1.0]], "raio_m": 0.08, "valvula_em": 0})
        # antena parabolica em coberturas planas (UPD-240)
        if self.tipo in ("predio_residencial", "escola", "posto_saude", "museu") and self.rng.random() < 0.45:
            v0 = max(self.plan["volumes"], key=lambda v: v["w"] * v["d"])
            if v0["telhado"] == "plana":
                self.add("parabolica", "antena_parabolica", (v0["x"] + 1.5, self.vol_top(v0) + 0.12 + 0.8, v0["z"] + v0["d"] - 1.5),
                         [1.7, 1.6, 1.7], "mat_metal", "acessorio", rot=(0, self.rng.choice([0, -90, 90, 180]), 0))
        # escada com gaiola ate o telhado (predio/galpao/escola/posto)
        if self.tipo in ("predio_residencial", "galpao_ativo", "galpao_abandonado", "escola", "posto_saude") and self.rng.random() < 0.7:
            v0 = max(self.plan["volumes"], key=lambda v: v["w"] * v["d"])
            H_ = self.vol_top(v0) - 0.18
            if H_ > 3.2:
                self.add("escada_gaiola", "escada_gaiola", (v0["x"] + v0["w"] + 0.38, 0.18 + H_ / 2, v0["z"] + 1.3),
                         [0.55, H_, 0.5], "mat_esquadria", "acessorio", rot=(0, 90, 0))

    def extras_tipo(self):
        """Identidade tipologica modelada sobre os volumes da planta (torre/rose, portico, marquise, cruz)."""
        rng = self.rng
        plan = self.plan
        porta_pr = next((d for d in plan["portas_externas"] if d["tipo"] == "principal"), None)
        if porta_pr is None:
            return
        room = self.room[porta_pr["room"]]
        vol = self.vol[room["volume_id"]]
        y0 = self.floor_base(vol, room["nivel"])
        if porta_pr["lado"] == "frente":
            zf = room["z"] + room["d"]
        elif porta_pr["lado"] == "fundo":
            zf = room["z"]
        else:
            return
        fora = 1 if porta_pr["lado"] == "frente" else -1
        dx = porta_pr["pos"]
        if self.tipo == "igreja":
            nave = next((v for v in plan["volumes"] if v["papel"] == "nave"), vol)
            top = self.vol_top(nave)
            tx = nave["x"] + 1.7
            th = top + 3.2 - 0.18
            self.add("torre_sineira", "box", (tx, 0.18 + th / 2, zf + fora * 0.3), [2.4, th, 1.2], "mat_parede")
            self.add("sineira", "box", (tx, top + 2.1, zf + fora * 0.95), [1.4, 1.4, 0.08], "mat_painel_escuro", "vidro")
            self.add("sineira_mold", "box", (tx, top + 2.85, zf + fora * 0.98), [1.7, 0.14, 0.06], "mat_esquadria")
            self.add("torre_capitel", "cone", (tx, top + 3.2 + 0.55, zf + fora * 0.3), [3.0, 1.1, 1.9], "mat_telhado")
            self.add("cruz_torre_v", "box", (tx, top + 4.35 + 0.4, zf + fora * 0.3), [0.09, 0.85, 0.09], "mat_esquadria", "ornamento")
            self.add("cruz_torre_h", "box", (tx, top + 4.35 + 0.58, zf + fora * 0.3), [0.55, 0.09, 0.09], "mat_esquadria", "ornamento")
            # rosacea na empena frontal, acima da janela central da nave
            rcx = nave["x"] + nave["w"] / 2; ry = y0 + 6.9
            self.add("rosacea", "cylinder", (rcx, ry, zf + fora * 0.05), [2.0, 0.14, 2.0], "mat_vidro_cenario", "vidro", rot=(90, 0, 0))
            self.add("rosacea_mold", "torus", (rcx, ry, zf + fora * 0.12), [2.25, 0.15, 2.25], "mat_esquadria", "ornamento", rot=(90, 0, 0))
            self.add("rosacea_v", "box", (rcx, ry, zf + fora * 0.14), [0.09, 2.0, 0.05], "mat_esquadria", "acessorio")
            self.add("rosacea_h", "box", (rcx, ry, zf + fora * 0.14), [2.0, 0.09, 0.05], "mat_esquadria", "acessorio")
        elif self.tipo == "museu":
            pw_ = min(room["w"] * 0.92, porta_pr["larg"] + 4.4)
            for i in range(3):
                self.add("degrau_portico", "box", (dx, 0.06 + 0.06 * i, zf + fora * (2.3 - 0.3 * i)),
                         [pw_ + 0.7, 0.12, 0.3], "mat_pedra")
            self.add("varanda", "box", (dx, y0 - 0.06, zf + fora * 1.55), [pw_ + 0.4, 0.12, 3.1], "mat_pedra")
            col_top = y0 + 4.4
            for i in range(4):
                cx = dx - pw_ / 2 + 0.4 + i * ((pw_ - 0.8) / 3)
                self.add("coluna_portico", "cylinder", (cx, (y0 + col_top) / 2, zf + fora * 2.9),
                         [0.34, col_top - y0, 0.34], "mat_pedra")
                self.add("capitel", "box", (cx, col_top - 0.11, zf + fora * 2.9), [0.48, 0.22, 0.48], "mat_pedra")
            self.add("entablamento", "box", (dx, col_top + 0.22, zf + fora * 2.9), [pw_ + 0.5, 0.45, 1.1], "mat_pedra")
            self.add("friso", "box", (dx, col_top + 0.5, zf + fora * 2.9), [pw_ + 0.3, 0.12, 0.95], "mat_esquadria")
            fy = col_top + 0.56
            for i, frac in enumerate((1.0, 0.74, 0.48, 0.24)):
                self.add("frontao", "box", (dx, fy + 0.17 + i * 0.34, zf + fora * 2.9),
                         [(pw_ + 0.3) * frac, 0.34, 0.95], "mat_parede")
        elif self.tipo.startswith("teatro"):
            mw = min(room["w"] * 0.85, 8.5); my = y0 + 3.15
            self.add("marquise", "box", (dx, my, zf + fora * 1.0), [mw, 0.1, 2.0], "mat_esquadria")
            self.add("neon_marq", "box", (dx, my - 0.02, zf + fora * 1.98), [mw, 0.07, 0.07], "mat_neon_ambar", "acessorio")
            self.add("faixa_marq", "box", (dx, my + 0.55, zf + fora * 0.08), [mw, 0.8, 0.1], "mat_esquadria", "ornamento")
            for ddx in (-mw / 2 + 0.25, mw / 2 - 0.25):
                self.add("coluna_marq", "cylinder", (dx + ddx, my / 2, zf + fora * 1.85), [0.14, my, 0.14], "mat_esquadria")
                self.add("sapata_marq", "box", (dx + ddx, 0.075, zf + fora * 1.85), [0.34, 0.15, 0.34], "mat_pedra")
            for sx in (-1, 1):
                px = dx + sx * (porta_pr["larg"] / 2 + 1.35)
                if vol["x"] - 0.01 <= px <= vol["x"] + vol["w"] + 0.01:
                    self.add("cartaz", "box", (px, y0 + 1.55, zf + fora * 0.06), [1.25, 1.9, 0.06], "mat_painel_escuro", "acessorio")
                    self.add("cartaz_mold", "box", (px, y0 + 2.55, zf + fora * 0.07), [1.45, 0.1, 0.06], "mat_esquadria")
            # janeloes altos na empena da sala (acima do foyer)
            sala = next((v for v in plan["volumes"] if v["papel"] == "sala"), None)
            if sala is not None and porta_pr["lado"] == "frente":
                szf = sala["z"] + sala["d"]; scx = sala["x"] + sala["w"] / 2
                for wy, wh in ((y0 + 6.1, 2.1), (y0 + 8.6, 1.3)):
                    self.add("janela_sala_painel", "box", (scx, wy, szf + 0.1), [1.25, wh, 0.05], "mat_painel_escuro", "vidro")
                    self.add("janela_sala_vidro", "box", (scx, wy, szf + 0.16), [1.15, wh - 0.1, 0.03], "mat_vidro_cenario", "vidro")
                    self.add("janela_sala_mold", "janela_modelada", (scx, wy, szf + 0.2), [1.32, wh + 0.08, 0.12],
                             "mat_esquadria", "vidro", extra={"padrao": "victorian"})
        elif self.tipo == "posto_saude":
            # cobertura de entrada sobre colunas ate o chao
            my = y0 + 2.45
            self.add("cobertura_entrada", "box", (dx, my, zf + fora * 0.85), [3.4, 0.09, 1.7], "mat_pedra")
            for ddx in (-1.55, 1.55):
                self.add("coluna_cobertura", "cylinder", (dx + ddx, my / 2, zf + fora * 1.55), [0.13, my, 0.13], "mat_esquadria")
                self.add("sapata_cobertura", "box", (dx + ddx, 0.075, zf + fora * 1.55), [0.32, 0.15, 0.32], "mat_pedra")
            by = y0 + 3.05
            self.add("faixa_cruz", "box", (dx, by, zf + fora * 0.07), [2.1, 0.85, 0.08], "mat_pedra", "ornamento")
            self.add("cruz_v", "box", (dx, by, zf + fora * 0.13), [0.28, 0.62, 0.05], "mat_cruz", "ornamento")
            self.add("cruz_h", "box", (dx, by, zf + fora * 0.13), [0.62, 0.28, 0.05], "mat_cruz", "ornamento")

    def gerar(self):
        self.paredes_externas()
        self.divisorias()
        self.pisos_e_escadas()
        self.cantoneiras()
        for vol in self.plan["volumes"]:
            self.telhado_volume(vol)
        self.extras_tipo()
        self.terreno()
        return self.pecas


def materiais_v3(rec):
    if rec["tipo_lote"] in ("galpao_ativo", "galpao_abandonado", "industria_abandonada"):
        mats = materiais_galpao(rec)
    elif rec["tipo_lote"] == "estadio":
        from gen_especiais_cenario import materiais as mat_esp
        mats = mat_esp(rec)
    else:
        mats = materiais_casa(rec)
    if rec["tipo_lote"] == "predio_residencial" and rec.get("perfil_estilo") == "centro_moderno":
        for m in mats:
            if m["id"] == "mat_parede":
                m["cor_base_hex"] = "#bfb6a8"
                arq = find_tex(["mansao_board_concrete_albedo.png"])
                if arq:
                    m["arquivo_textura"] = arq
    ids = {m["id"] for m in mats}
    extras = [
        {"id": "mat_piso", "cor_base_hex": "#8a6a4a", "padrao_procedural": "wood", "tile_m": 1.6},
        {"id": "mat_metal", "cor_base_hex": "#c9ced3", "padrao_procedural": "metal_painted", "metalness": 0.9, "roughness": 0.35},
        {"id": "mat_faixa", "cor_base_hex": "#7a3b2e", "padrao_procedural": "metal_painted"},
        {"id": "mat_cruz", "cor_base_hex": "#b3392e", "padrao_procedural": "metal_painted"},
        {"id": "mat_base", "cor_base_hex": "#453d34", "padrao_procedural": "concrete", "tile_m": 2.0},
        {"id": "mat_cerca", "cor_base_hex": "#34383e", "padrao_procedural": "metal_painted"},
        {"id": "mat_poste", "cor_base_hex": "#23262b", "padrao_procedural": "metal_painted", "metalness": 0.4, "roughness": 0.55},
        {"id": "mat_lampada", "cor_base_hex": "#ffd9a0", "padrao_procedural": "metal_painted", "emissive_hex": "#ffb45e", "emissive_strength": 2.0},
        {"id": "mat_neon_rosa", "cor_base_hex": "#ff5fa2", "padrao_procedural": "metal_painted", "emissive_hex": "#ff3d8a", "emissive_strength": 2.2},
        {"id": "mat_neon_ciano", "cor_base_hex": "#5fe8ff", "padrao_procedural": "metal_painted", "emissive_hex": "#25c8e8", "emissive_strength": 2.2},
        {"id": "mat_neon_ambar", "cor_base_hex": "#ffc46b", "padrao_procedural": "metal_painted", "emissive_hex": "#ff9d2e", "emissive_strength": 2.2},
    ]
    return mats + [m for m in extras if m["id"] not in ids]


NOME_MODELO = {"comercio_pequeno": "comercio", "predio_residencial": "predio",
               "galpao_ativo": "galpao", "galpao_abandonado": "galpao"}


def nome_modelo(tipo):
    return NOME_MODELO.get(tipo, tipo)


def gerar(rec):
    if rec["tipo_lote"] == "estadio":
        from gen_especiais_cenario import gerar as gerar_esp
        return gerar_esp(rec)
    plan = gerar_planta(rec)
    c = Construtor(rec, plan)
    pecas = c.gerar()
    cont = {}
    for p in pecas:
        cont[p["material_id"]] = cont.get(p["material_id"], 0) + 1
    return {
        "modelo_id": f"gf_{nome_modelo(rec['tipo_lote'])}_cenario_lote{rec['lote_id']}",
        "titulo": f"{rec['tipo_lote']} CENARIO v3 por planta — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']})",
        "categoria": "arquitetura",
        "$nota_fw": (f"Gerado por tools/gen_construcao_v3.py + tools/gen_planta.py (deterministico, seed do lote; UPD-238). "
                     f"Planta: {len(plan['volumes'])} volumes, {len(plan['rooms'])} comodos, area {plan['area_real']} m2 "
                     f"(alvo {plan['alvo_area']}). Paredes derivadas da planta; portas/janelas/macanetas/telhas modeladas no builder. "
                     f"Modo prancha={rec['modo']}: casca provisoria; interior heroi e GF3b sobre esta planta."),
        "dimensoes_totais_m": envelope(pecas),
        "materiais": materiais_v3(rec),
        "pecas": pecas,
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
                                f"gf_{nome_modelo(rec['tipo_lote'])}_cenario_lote{rec['lote_id']}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} "
          f"estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
