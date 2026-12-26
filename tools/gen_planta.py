#!/usr/bin/env python3
"""GF3 v3 — gerador deterministico de PLANTAS (UPD-238).

Planeja a construcao antes de modelar: volumes complexos (alas/anexos/podium/torre)
dentro dos limites do lote, subdivididos em comodos com tipos, tamanhos e posicoes
sorteados pela seed do lote dentro de faixas por tipo. Regras rigidas de arquitetura:
circulacao acessivel a partir da entrada, nucleo molhado agrupado (e empilhado entre
pavimentos), escada alinhada por pavimento, quartos/salas com janela externa,
servico separado do publico. Saida = plano JSON consumido por gen_construcao_v3.py.

Uso: python tools/gen_planta.py <lote_id> [--out plano.json] [--ascii]
"""
import argparse, json, math, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import frame_do_lote, ROOT  # noqa: E402

# ---------------- configuracao por tipo ----------------
# telhado: podia/2aguas/1agua/plana/monitor ; pe: pe-direito por pavimento-padrao
CFG = {
    "casa": dict(max_w=14, max_d=24, area_min=55, area_max=230, cover=0.62, niveis=(1, 2),
                pe=2.7, telhado=("2aguas", "1agua"), entrada="hall",
                volumes=[("principal", 0.52, 0.8, 1), ("suite", 0.3, 0.55, 2), ("servico", 0.4, 0.5, 2),
                         ("garagem", 0.2, 0.3, 1)],
                wet=["cozinha", "banheiro", "lavabo", "banheiro", "lavanderia"], publico=["estar", "jantar"],
                privado=["quarto", "quarto", "suite", "escritorio"], resto=["despensa", "closet", "deposito"]),
    "casa_abandonada": None,  # = casa
    "comercio_pequeno": dict(max_w=14, max_d=20, area_min=45, area_max=260, cover=0.85, niveis=(1, 1),
                             pe=3.4, telhado=("plana", "2aguas", "1agua"), entrada="salao",
                             volumes=[("salao", 0.6, 0.85, 1), ("deposito", 0.5, 0.6, 1), ("servico", 0.35, 0.4, 1)],
                             wet=["banheiro", "copa", "banheiro"], publico=["salao"], privado=["escritorio"],
                             resto=["deposito", "estoque"]),
    "cortico": dict(max_w=16, max_d=24, area_min=70, area_max=320, cover=0.7, niveis=(1, 2),
                    pe=2.6, telhado=("2aguas", "1agua"), entrada="circulacao",
                    volumes=[("unidades", 0.8, 0.95, 1), ("comunal", 0.35, 0.45, 1)],
                    wet=["banho_comum", "lavanderia", "banho_comum"], publico=[], privado=["unidade"],
                    resto=["deposito"]),
    "predio_residencial": dict(max_w=14, max_d=20, area_min=220, area_max=1600, cover=0.75, niveis=(2, 8),
                               pe=2.8, telhado=("plana", "2aguas"), entrada="hall",
                               volumes=[("podium", 0.85, 1.0, 1), ("torre", 0.55, 0.8, 2)],
                               wet=["banheiro", "area_servico"], publico=["hall"], privado=["apartamento"],
                               resto=["apartamento", "deposito"]),
    "galpao_ativo": dict(max_w=18, max_d=30, area_min=120, area_max=520, cover=0.8, niveis=(1, 1),
                         pe=5.2, telhado=("monitor", "2aguas", "1agua"), entrada="escritorio",
                         volumes=[("nave", 0.8, 1.0, 1), ("escritorio", 0.4, 0.5, 1), ("deposito", 0.4, 0.5, 2)],
                         wet=["banheiro"], publico=["recepcao"], privado=["escritorio"],
                         resto=["deposito", "producao"]),
    "galpao_abandonado": None,
    "escola": dict(max_w=20, max_d=26, area_min=260, area_max=1400, cover=0.6, niveis=(1, 2),
                   pe=3.1, telhado=("2aguas", "plana"), entrada="hall",
                   volumes=[("aulas", 0.65, 0.85, 1), ("admin", 0.4, 0.5, 1), ("ginasio", 0.45, 0.6, 1),
                            ("refeitorio", 0.35, 0.45, 1)],
                   wet=["banheiro", "cozinha", "banheiro"], publico=["hall", "biblioteca"],
                   privado=["sala_aula", "sala_aula", "laboratorio"], resto=["deposito", "diretoria"]),
    "igreja": dict(max_w=16, max_d=26, area_min=180, area_max=700, cover=0.6, niveis=(1, 1),
                   pe=9.0, telhado=("2aguas",), entrada="nave", nave_pe=9.0,
                   volumes=[("nave", 0.6, 0.85, 1), ("sacristia", 0.35, 0.45, 1), ("secretaria", 0.3, 0.4, 1)],
                   wet=["banheiro"], publico=["nave"], privado=["sacristia", "secretaria"],
                   resto=["deposito"]),
    "posto_saude": dict(max_w=16, max_d=18, area_min=120, area_max=600, cover=0.7, niveis=(1, 2),
                        pe=3.0, telhado=("plana",), entrada="recepcao",
                        volumes=[("principal", 0.6, 0.85, 1), ("servico", 0.4, 0.5, 1), ("triagem", 0.35, 0.45, 1)],
                        wet=["banheiro", "esterilizacao", "banheiro"], publico=["recepcao", "espera"],
                        privado=["consultorio", "consultorio", "farmacia"], resto=["deposito", "copa"]),
    "teatro_ativo": dict(max_w=18, max_d=24, area_min=320, area_max=1200, cover=0.65, niveis=(1, 1),
                         pe=10.0, telhado=("plana", "2aguas"), entrada="foyer",
                         volumes=[("sala", 0.7, 0.85, 1), ("foyer", 0.5, 0.6, 1), ("camarins", 0.4, 0.5, 1),
                                  ("torre_cena", 0.45, 0.55, 1)],
                         wet=["banheiro", "camari m"], publico=["foyer", "bilheteria"],
                         privado=["camarim", "camarim"], resto=["deposito_cenario"]),
    "teatro_abandonado": None,
    "museu": dict(max_w=18, max_d=20, area_min=240, area_max=1000, cover=0.6, niveis=(1, 2),
                  pe=3.6, telhado=("2aguas", "plana"), entrada="recepcao",
                  volumes=[("galerias", 0.6, 0.85, 1), ("ala", 0.4, 0.5, 2), ("reserva", 0.4, 0.5, 1)],
                  wet=["banheiro"], publico=["galeria", "recepcao"], privado=["galeria", "admin"],
                  resto=["reserva_tecnica", "deposito"]),
    "industria_abandonada": dict(max_w=18, max_d=32, area_min=300, area_max=900, cover=0.75, niveis=(1, 1),
                                 pe=5.5, telhado=("monitor", "1agua", "2aguas"), entrada="escritorio",
                                 volumes=[("producao", 0.8, 1.0, 1), ("caldeira", 0.4, 0.5, 1), ("escritorio", 0.35, 0.45, 1)],
                                 wet=["banheiro", "vestiario"], publico=["recepcao"], privado=["escritorio"],
                                 resto=["deposito", "almoxarifado"]),
}
CFG["casa_abandonada"] = CFG["casa"]
CFG["galpao_abandonado"] = CFG["galpao_ativo"]
CFG["teatro_abandonado"] = CFG["teatro_ativo"]
CFG["teatro_ativo"] = dict(CFG["teatro_ativo"], wet=["banheiro", "banheiro"])

BIG = {  # papel -> tipo de comodo unico (sem subdivisao)
    "nave": "producao", "ginasio": "ginasio", "sala": "sala_espetaculo", "torre_cena": "palco_torre",
    "producao": "producao", "garagem": "garagem",
}
JANELA = {  # tipo -> (largura, peitoril, altura)
    "quarto": (1.25, 0.9, 1.25), "suite": (1.4, 0.9, 1.35), "estar": (1.7, 0.75, 1.5), "jantar": (1.6, 0.8, 1.4),
    "cozinha": (1.2, 1.25, 1.0), "banheiro": (0.65, 1.6, 0.7), "lavabo": (0.55, 1.5, 0.6), "lavanderia": (0.9, 1.2, 0.9),
    "despensa": (0.6, 1.4, 0.6), "closet": (0.6, 1.4, 0.6), "escritorio": (1.3, 0.9, 1.3), "sala_aula": (2.1, 1.0, 1.6),
    "consultorio": (1.5, 1.0, 1.35), "circulacao": (0.85, 1.7, 0.8), "unidade": (1.1, 0.9, 1.15),
    "apartamento": (1.45, 0.9, 1.35), "galeria": (1.8, 1.1, 1.6), "recepcao": (1.6, 0.9, 1.4), "hall": (1.5, 0.9, 1.4),
    "espera": (1.6, 0.9, 1.4), "farmacia": (1.3, 1.0, 1.2), "deposito": (0.9, 1.3, 0.9), "camarim": (1.1, 1.0, 1.2),
    "foyer": (1.8, 0.8, 1.8), "salao": (2.4, 0.45, 2.2), "producao": (1.8, 2.2, 1.4), "ginasio": (2.0, 2.4, 1.5),
    "nave_igreja": (1.2, 2.2, 3.4),
}
PADRAO_POR_TIPO = {
    "banheiro": "industrial", "lavabo": "industrial", "producao": "industrial", "ginasio": "industrial",
    "quarto": "colonial", "suite": "colonial", "estar": "tradicional", "jantar": "heritage",
    "sala_aula": "industrial", "consultorio": "prairie", "apartamento": "tradicional",
    "galeria": "elegant", "foyer": "victorian", "nave_igreja": "victorian", "salao": "plaza",
    "circulacao": "craftsman", "unidade": "craftsman", "hall": "colonial",
}


def _overlap(a, b, eps=0.02):
    return not (a["x"] + a["w"] <= b["x"] + eps or b["x"] + b["w"] <= a["x"] + eps or
                a["z"] + a["d"] <= b["z"] + eps or b["z"] + b["d"] <= a["z"] + eps)


def _clamp(v, lo, hi):
    lo_c = min(lo, hi)  # lote miudo: o teto manda, nunca estoura o quadro
    return max(lo_c, min(hi, v))


class PlantaGen:
    def __init__(self, rec):
        self.rec = rec
        self.tipo = rec["tipo_lote"]
        cfg = CFG.get(self.tipo)
        if cfg is None:
            raise SystemExit(f"gen_planta: tipo sem config: {self.tipo}")
        self.cfg = cfg
        self.rng = random.Random(rec["seed"] ^ 0x9E3779B9)
        fw, fd = frame_do_lote(rec)
        self.W = min(fw, cfg["max_w"]); self.D = min(fd, cfg["max_d"])
        if self.W * self.D < cfg["area_min"] * 0.5:  # lote miudo: usa o quadro inteiro do lote
            self.W, self.D = fw, fd
        self.volumes = []
        self.rooms = []
        self._vid = 0

    # ---------- volumes ----------
    def _novo_volume(self, papel, x, z, w, d, nivel_ini, niveis, pe=None, altura=None):
        self._vid += 1
        pe = pe or self.cfg["pe"]
        alt = altura if altura is not None else pe * niveis
        telh = self.rng.choice(self.cfg["telhado"])
        if papel in ("nave", "producao") and self.tipo.startswith("galpao") or papel == "producao":
            telh = "monitor" if self.rng.random() < 0.6 else telh
        v = {"id": f"vol{self._vid}", "papel": papel, "x": round(x, 3), "z": round(z, 3),
             "w": round(w, 3), "d": round(d, 3), "nivel_ini": nivel_ini, "niveis": niveis,
             "pe_pav": round(alt / niveis, 3), "altura_total": round(alt, 3), "telhado": telh}
        self.volumes.append(v)
        return v

    def _cabe(self, cand, nivel_ini=0, niveis=1):
        if cand["x"] < -self.W / 2 - 0.01 or cand["z"] < -self.D / 2 - 0.01:
            return False
        if cand["x"] + cand["w"] > self.W / 2 + 0.01 or cand["z"] + cand["d"] > self.D / 2 + 0.01:
            return False
        for v in self.volumes:
            if niveis == 0:
                continue
            lo = max(nivel_ini, v["nivel_ini"]); hi = min(nivel_ini + niveis, v["nivel_ini"] + v["niveis"])
            if lo < hi and _overlap(cand, v):
                return False
        return True

    def gerar_volumes(self):
        rng, cfg = self.rng, self.cfg
        W, D = self.W, self.D
        if self.tipo == "predio_residencial":
            estilo = self.rec["perfil_estilo"]
            niveis_tot = rng.randint(4, 8) if estilo == "centro_moderno" else \
                rng.randint(3, 5) if estilo in ("centro_antigo", "vintage", "colonial") else rng.randint(2, 4)
        else:
            niveis_tot = rng.randint(*cfg["niveis"])
        alvo_area = rng.uniform(cfg["area_min"], cfg["area_max"])
        alvo_area = min(alvo_area, W * D * cfg["cover"] * max(1, niveis_tot))
        self.alvo_area = alvo_area
        alvo_foot = alvo_area / niveis_tot
        # volume principal = fracao do alvo (o restante vira alas/anexos: nunca a caixa inteira)
        mw = _clamp(W * rng.uniform(0.5, 0.85), 5.0, W)
        main_area = alvo_foot * rng.uniform(0.38, 0.62)
        md = _clamp(main_area / mw, 3.6, D)
        mx = rng.uniform(-W / 2 + mw / 2, W / 2 - mw / 2) if W > mw else 0.0
        folga_frente = max(0.0, min(1.2, D - md))
        if cfg["volumes"][0][0] == "sala":
            # teatro: reserva fixa p/ o foyer na frente da sala
            mz_front = D / 2 - min(4.2, max(0.0, D - md))
        else:
            if any(p in ("foyer", "admin", "recepcao", "triagem") for p, *_ in cfg["volumes"][1:]):
                folga_frente = max(folga_frente, min(rng.uniform(2.8, 4.2), max(0.0, D - md)))
            mz_front = D / 2 - (rng.uniform(0, folga_frente) if folga_frente > 0 else 0.0)
        papel0, _, _, _ = cfg["volumes"][0]
        altura0 = cfg.get("nave_pe") if papel0 == "nave" else None
        if self.tipo == "predio_residencial":
            main = self._novo_volume(papel0, mx - mw / 2, mz_front - md, mw, md, 0, 1, pe=3.4)
        else:
            main = self._novo_volume(papel0, mx - mw / 2, mz_front - md, mw, md, 0,
                                     1 if altura0 else niveis_tot, altura=altura0)
        area = mw * md
        if self.tipo == "predio_residencial":
            # podium terreo maior + torre recuada sobre ele (niveis sobrepostos)
            self._novo_volume("torre", mx - mw * 0.32, mz_front - md * 0.82, mw * 0.64, md * 0.82,
                              1, niveis_tot - 1)
            return
        papeis = [v for v in cfg["volumes"][1:]]
        rng.shuffle(papeis)
        for papel, wfmin, wfmax, peso in papeis:
            if area >= alvo_foot:
                break
            for _ in range(50):
                host = rng.choice(self.volumes)
                if papel == "garagem":
                    host = self.volumes[0]
                    lado = rng.choice(["left", "right"])
                elif papel == "foyer" and self.tipo.startswith("teatro"):
                    cand = [v for v in self.volumes if v["papel"] == "sala"]
                    if cand: host = cand[0]
                    lado = "front"
                elif papel in ("admin", "recepcao", "triagem", "foyer") and rng.random() < 0.7:
                    lado = "front"
                else:
                    lado = rng.choice(["left", "right", "back", "front"])
                vw = _clamp(W * rng.uniform(wfmin, wfmax) * 0.55, 2.6, W * 0.6)
                vd = _clamp(D * rng.uniform(wfmin, wfmax) * 0.55, 2.4, D * 0.6)
                if papel == "garagem":
                    vd = _clamp(vd, 4.5, 6.0); vw = _clamp(vw, 3.2, 5.5)
                if papel == "foyer":
                    vd = _clamp(rng.uniform(2.6, 3.8), 2.2, D * 0.6); vw = _clamp(rng.uniform(3.5, 5.5), 2.4, W * 0.6)
                if lado == "left":
                    cx, cz = host["x"] - vw, host["z"] + rng.uniform(-0.3, 0.5) * host["d"]
                    ov_min = min(vd, host["d"]) * 0.45
                    cz = _clamp(cz, host["z"] - vd + ov_min, host["z"] + host["d"] - ov_min)
                elif lado == "right":
                    cx, cz = host["x"] + host["w"], host["z"] + rng.uniform(-0.3, 0.5) * host["d"]
                    ov_min = min(vd, host["d"]) * 0.45
                    cz = _clamp(cz, host["z"] - vd + ov_min, host["z"] + host["d"] - ov_min)
                elif lado == "back":
                    cx, cz = host["x"] + rng.uniform(-0.3, 0.5) * host["w"], host["z"] - vd
                    ov_min = min(vw, host["w"]) * 0.45
                    cx = _clamp(cx, host["x"] - vw + ov_min, host["x"] + host["w"] - ov_min)
                else:
                    if papel in ("foyer", "admin", "triagem"):
                        cx, cz = host["x"] + rng.uniform(-0.2, 0.4) * host["w"], host["z"] + host["d"]
                    else:
                        continue
                if lado in ("left", "right") and papel != "garagem" and rng.random() < 0.6:
                    cz = host["z"] + host["d"] - vd  # fachadas alinhadas na frente (rua legivel)
                if papel == "garagem":
                    cz = D / 2 - vd - rng.choice([0.0, 0.4])
                cand = {"x": cx, "z": cz, "w": vw, "d": vd}
                if not self._cabe(cand):
                    continue
                nv = 1
                altura = None
                if papel == "nave":
                    altura = cfg.get("nave_pe", 9.0)
                elif papel in ("ginasio",):
                    altura = 6.0
                elif papel == "torre_cena":
                    altura = 13.0
                elif papel == "sala":
                    altura = 9.5
                self._novo_volume(papel, cx, cz, vw, vd, 0, nv, altura=altura)
                area += vw * vd
                break

    # ---------- comodos ----------
    def _segmentos(self, total, n, minimo=2.2):
        rng = self.rng
        if n <= 1:
            return [total]
        pesos = [rng.uniform(0.75, 1.3) for _ in range(n)]
        segs = [total * p / sum(pesos) for p in pesos]
        piso = min(1.6, total / n)  # segmento nunca miudo; soma sempre = total
        for _ in range(30):
            pequenos = [i for i, s in enumerate(segs) if s < piso - 1e-9]
            if not pequenos:
                break
            for i in pequenos:
                segs[i] = piso
            excesso = sum(segs) - total
            if excesso <= 1e-9:
                break
            grandes = [i for i, s in enumerate(segs) if s > piso + 1e-9]
            if not grandes:
                break
            tot_exced = sum(segs[i] - piso for i in grandes)
            for i in grandes:
                segs[i] -= excesso * (segs[i] - piso) / tot_exced
        return segs

    def subdividir(self):
        rng = self.rng
        for v in self.volumes:
            papel = v["papel"]
            x0, z0, w, d = v["x"], v["z"], v["w"], v["d"]
            # template unico por volume (mesmos cortes em todos os pavimentos: paredes empilham)
            horizontal = w >= d
            longo = w if horizontal else d
            curto = d if horizontal else w
            with_corr = curto >= 3.4 and ((longo >= 7.0 and rng.random() < 0.75 and v["id"] == self.volumes[0]["id"]) or
                (longo >= 8.0 and rng.random() < 0.5))
            corr_w_t = rng.uniform(1.1, 1.4) if with_corr else 0.0
            eh_principal_t = v["id"] == self.volumes[0]["id"] or v["papel"] in ("torre", "podium")
            precisa_escada_t = eh_principal_t and v["niveis"] > 1 and self.tipo != "predio_residencial"
            n_t = int(_clamp(math.ceil(longo / rng.uniform(3.0, 3.8)), 1, 7))
            if papel == "torre":
                n_t = max(3, n_t)  # andar da torre: circulacao + ao menos 2 unidades
            if self.tipo == "cortico" and papel == "unidades":
                while n_t > 2 and longo / n_t < 3.0:
                    n_t -= 1  # unidade cortico: frente minima p/ porta + janela lado a lado
            if precisa_escada_t and n_t >= 2:
                segs_t = [2.6] + self._segmentos(longo - 2.6, n_t - 1, 2.2)
            else:
                segs_t = self._segmentos(longo, n_t, 2.2)
            if self.tipo == "cortico" and papel == "unidades":
                while n_t > 2:
                    resto = segs_t[1:] if precisa_escada_t else segs_t
                    if resto and min(resto) >= 2.9:
                        break
                    n_t -= 1
                    segs_t = [2.6] + self._segmentos(longo - 2.6, n_t - 1, 2.2) if precisa_escada_t and n_t >= 2 else self._segmentos(longo, n_t, 2.2)
            thick_t = rng.uniform(2.6, 3.4)
            for nv in range(v["nivel_ini"], v["nivel_ini"] + v["niveis"]):
                nivel = nv
                if papel in BIG:
                    r = {"volume_id": v["id"], "nivel": nivel, "x": x0, "z": z0, "w": w, "d": d,
                         "tipo": BIG[papel] if papel != "nave" or self.tipo != "igreja" else "nave_igreja"}
                    if papel == "nave" and self.tipo == "igreja":
                        r315 = d * 0.72
                        self._add_room(v, nivel, x0, z0 + d - r315, w, r315, "nave_igreja")
                        self._add_room(v, nivel, x0, z0, w, d - r315, "santuario")
                    elif papel == "sala":
                        r315 = d * 0.68
                        self._add_room(v, nivel, x0, z0 + d - r315, w, r315, "sala_espetaculo")
                        self._add_room(v, nivel, x0, z0, w, d - r315, "palco")
                    elif papel == "producao":
                        self._add_room(v, nivel, x0, z0, w, d, "producao")
                    else:
                        r = dict(r); r["tipo"] = BIG[papel] if papel != "garagem" else "garagem"
                        self._add_room(v, nivel, r["x"], r["z"], r["w"], r["d"], r["tipo"])
                    continue
                # volume subdividivel: fileira(s) de comodos (+corredor) — template do volume
                with_corr = with_corr
                corr_w = corr_w_t
                precisa_escada = precisa_escada_t
                segs = segs_t
                pos = 0.0
                for i, sl in enumerate(segs):
                    eh_escada = precisa_escada and i == 0
                    if horizontal:
                        rx, rz, rw, rd = x0 + pos, z0 + corr_w, sl, curto - corr_w
                    else:
                        rx, rz, rw, rd = x0 + corr_w, z0 + pos, curto - corr_w, sl
                    if eh_escada:
                        # escada ocupa so um canto do segmento (2,6-3,4 m); resto so vira comodo se >=1,6 m
                        eixo_dim = rd if horizontal else rw
                        thick = min(eixo_dim, thick_t)
                        if eixo_dim - thick < 1.6:
                            thick = eixo_dim  # faixa miuda: escada assume o segmento inteiro
                        if horizontal:
                            self._add_room(v, nivel, rx, rz, rw, thick, "escada")
                            if rd - thick >= 1.6:
                                self._add_room(v, nivel, rx, rz + thick, rw, rd - thick, "_pendente")
                        else:
                            self._add_room(v, nivel, rx, rz, thick, rd, "escada")
                            if rw - thick >= 1.6:
                                self._add_room(v, nivel, rx + thick, rz, rw - thick, rd, "_pendente")
                    else:
                        self._add_room(v, nivel, rx, rz, rw, rd, "_pendente")
                    pos += sl
                if with_corr:
                    if horizontal:
                        self._add_room(v, nivel, x0, z0, w, corr_w, "circulacao")
                    else:
                        self._add_room(v, nivel, x0, z0, corr_w, d, "circulacao")
            if self.tipo == "predio_residencial" and v["papel"] == "torre":
                pass  # hall de andar entra pela atribuicao (circulacao/escada reservados abaixo)

    def _add_room(self, vol, nivel, x, z, w, d, tipo):
        r = {"id": f"r{len(self.rooms) + 1}", "volume_id": vol["id"], "nivel": nivel,
             "x": round(x, 3), "z": round(z, 3), "w": round(w, 3), "d": round(d, 3), "tipo": tipo}
        self.rooms.append(r)
        return r

    def _centro(self, r):
        return (r["x"] + r["w"] / 2, r["z"] + r["d"] / 2)

    def atribuir_tipos(self):
        rng, cfg = self.rng, self.cfg
        pend = [r for r in self.rooms if r["tipo"] == "_pendente"]
        if not pend:
            cand = [r for r in self.rooms if r["nivel"] == 0]
            ent = next((r for r in cand if r["tipo"] == "nave_igreja"), cand[0] if cand else None)
            self.entrada_id = ent["id"] if ent else None
            return
        area_total = sum(r["w"] * r["d"] for r in self.rooms)
        # demanda por tipo (funcao da area e dos niveis)
        def demanda():
            dem = {}
            if self.tipo in ("casa", "casa_abandonada"):
                nq = 1 + (area_total > 95) + (area_total > 155)
                dem.update({"hall": 1, "estar": 1, "cozinha": 1, "quarto": nq, "banheiro": 1 + (nq >= 3)})
                if rng.random() < 0.5: dem["lavabo"] = 1
                if area_total > 120 and nq >= 2: dem["suite"] = 1; dem["quarto"] = nq - 1
                if rng.random() < 0.45: dem["jantar"] = 1
                if rng.random() < 0.4: dem["lavanderia"] = 1
                if rng.random() < 0.35: dem["escritorio"] = 1
                if rng.random() < 0.35: dem["despensa"] = 1
            elif self.tipo == "comercio_pequeno":
                dem.update({"salao": 1, "deposito": 1, "banheiro": 1})
                if rng.random() < 0.6: dem["escritorio"] = 1
                if rng.random() < 0.4: dem["copa"] = 1
            elif self.tipo == "cortico":
                dem.update({"unidade": max(2, int(area_total // 22)), "banho_comum": 1, "lavanderia": 1})
            elif self.tipo == "predio_residencial":
                dem.update({"hall": 1, "apartamento": len(pend)})
            elif self.tipo == "escola":
                dem.update({"hall": 1, "sala_aula": max(2, int(area_total // 55)), "banheiro": 2})
                if rng.random() < 0.6: dem["biblioteca"] = 1
                if rng.random() < 0.5: dem["cozinha"] = 1
                if rng.random() < 0.6: dem["diretoria"] = 1
            elif self.tipo == "posto_saude":
                dem.update({"recepcao": 1, "consultorio": max(2, int(area_total // 70)), "banheiro": 1})
                dem["espera"] = 1
                if rng.random() < 0.6: dem["farmacia"] = 1
                if rng.random() < 0.5: dem["esterilizacao"] = 1
            elif self.tipo == "museu":
                dem.update({"recepcao": 1, "galeria": max(2, int(area_total // 90)), "banheiro": 1})
                if rng.random() < 0.6: dem["admin"] = 1
                if rng.random() < 0.5: dem["reserva_tecnica"] = 1
            elif self.tipo.startswith("galpao") or self.tipo == "industria_abandonada":
                dem.update({"recepcao": 1, "escritorio": 1, "banheiro": 1, "deposito": 1})
            elif self.tipo == "igreja":
                dem.update({"secretaria": 1, "banheiro": 1})
            elif self.tipo.startswith("teatro"):
                dem.update({"foyer": 1, "bilheteria": 1, "camarim": 2, "banheiro": 1})
            return dem
        dem = demanda()
        W, D = self.W, self.D
        def toca_frente(r):
            return abs((r["z"] + r["d"]) - D / 2) < 0.65
        def toca_fundos(r):
            return abs(r["z"] + D / 2) < 0.65
        # entrada: comodo do terreo encostado na frente, perto do eixo sorteado
        door_x = rng.uniform(-W / 4, W / 4)
        max_front_pend = max((r["z"] + r["d"] for r in pend if r["nivel"] == 0), default=D / 2)
        cand_ent = [r for r in pend if r["nivel"] == 0 and r["z"] + r["d"] >= max_front_pend - 0.65]
        if not cand_ent:
            cand_ent = [r for r in pend if r["nivel"] == 0]
        # tipos com comodo principal ja fixo (igreja): a entrada e esse comodo
        entrada_fixa = next((r for r in self.rooms if r["tipo"] in (cfg["entrada"], "nave_igreja") and r["nivel"] == 0), None)
        if entrada_fixa is not None and entrada_fixa["tipo"] != "_pendente":
            entrada = entrada_fixa
            self.entrada_id = entrada["id"]
        else:
            entrada = min(cand_ent, key=lambda r: abs(self._centro(r)[0] - door_x))
            entrada["tipo"] = cfg["entrada"]
            self.entrada_id = entrada["id"]
            pend.remove(entrada)
            if dem.get(cfg["entrada"], 0) > 0:
                dem[cfg["entrada"]] -= 1
        # lados expostos por comodo (habitavel so vai p/ comodo com fachada)
        def _lados_exp(alvo):
            # lado exposto = existe segmento livre >=1,0 m apos subtrair TODOS os vizinhos encostados
            def livre(ini, fim, cobertos):
                segs = [(ini, fim)]
                for c0, c1 in cobertos:
                    novos = []
                    for a, b in segs:
                        if c0 > a: novos.append((a, min(b, c0)))
                        if c1 < b: novos.append((max(a, c1), b))
                    segs = [(a, b) for a, b in novos if b - a >= 1.0]
                return segs
            cnt = 0
            vizinhos = [o for o in self.rooms if o is not alvo and o["nivel"] == alvo["nivel"]]
            lados = [
                [(max(alvo["z"], o["z"]), min(alvo["z"] + alvo["d"], o["z"] + o["d"]))
                 for o in vizinhos if abs(o["x"] - (alvo["x"] + alvo["w"])) < 0.12],
                [(max(alvo["z"], o["z"]), min(alvo["z"] + alvo["d"], o["z"] + o["d"]))
                 for o in vizinhos if abs(alvo["x"] - (ol_x := o["x"] + o["w"])) < 0.12],
                [(max(alvo["x"], o["x"]), min(alvo["x"] + alvo["w"], o["x"] + o["w"]))
                 for o in vizinhos if abs(o["z"] - (alvo["z"] + alvo["d"])) < 0.12],
                [(max(alvo["x"], o["x"]), min(alvo["x"] + alvo["w"], o["x"] + o["w"]))
                 for o in vizinhos if abs(alvo["z"] - (o["z"] + o["d"])) < 0.12],
            ]
            spans = [(alvo["z"], alvo["z"] + alvo["d"]), (alvo["z"], alvo["z"] + alvo["d"]),
                     (alvo["x"], alvo["x"] + alvo["w"]), (alvo["x"], alvo["x"] + alvo["w"])]
            for cobertos, (a, b) in zip(lados, spans):
                if livre(a, b, cobertos):
                    cnt += 1
            return cnt
        exp_map = {r["id"]: _lados_exp(r) for r in self.rooms}
        # nucleo molhado em dois passes: essenciais primeiro; o resto so depois de reservar
        # os comodos obrigatorios (quarto/unidade/sala), p/ a demanda nao devorar a planta miuda.
        wet_ground = []
        ancora = min((r for r in pend if r["nivel"] == 0), key=lambda r: (self._centro(r)[1] + rng.uniform(0, 2)), default=None)
        wet_ordem = [t for t in cfg["wet"] if dem.get(t, 0) > 0]
        def assign_wet(wt):
            if dem.get(wt, 0) <= 0 or not pend:
                return False
            if ancora is not None and not wet_ground and not (wt == "cozinha" and ancora["w"] < 2.2):
                alvo = ancora
            else:
                pool = [r for r in pend if r["nivel"] == 0]
                if not pool:
                    return False
                def chave(wet_r):
                    dist = min((abs(self._centro(wet_r)[0] - self._centro(w)[0]) +
                               abs(self._centro(wet_r)[1] - self._centro(w)[1]) for w in wet_ground), default=0.0)
                    if wt == "cozinha" and exp_map.get(wet_r["id"], 0) == 0:
                        dist += 6.0  # cozinha sem janela so se nao houver alternativa
                    if wt == "cozinha" and wet_r["w"] < 2.2:
                        dist += 6.0  # cozinha em vao miudo nao cabe porta + janela
                    if self.tipo == "cortico":
                        papel = next(v["papel"] for v in self.volumes if v["id"] == wet_r["volume_id"])
                        if papel not in ("comunal", "servico"):
                            dist += 6.0  # molhado do cortico fica no volume comunal, nao devora unidade
                    return dist
                alvo = min(pool, key=chave)
            alvo["tipo"] = wt
            wet_ground.append(alvo)
            pend.remove(alvo)
            dem[wt] -= 1
            return True
        for wt in wet_ordem[:2]:
            assign_wet(wt)
        def por_distancia(pool, reverso=False):
            def chave(r):
                d = abs(self._centro(r)[0] - self._centro(entrada)[0]) + abs(self._centro(r)[1] - self._centro(entrada)[1])
                return (0 if exp_map.get(r["id"], 0) > 0 else 1, -d if reverso else d)
            return sorted(pool, key=chave)
        # publicos essenciais, depois privados obrigatorios (casa miuda nao pode ficar sem estar nem quarto)
        for t in cfg["publico"]:
            while dem.get(t, 0) > 0 and pend:
                pool = [r for r in por_distancia([r for r in pend if r["nivel"] == 0] or pend) if exp_map.get(r["id"], 0) > 0]
                if not pool:
                    break  # sem comodo com fachada: nao forca habitavel no miolo
                pool[0]["tipo"] = t; pend.remove(pool[0]); dem[t] -= 1
        for t in cfg["privado"]:
            reverso = t in ("quarto", "suite")
            while dem.get(t, 0) > 0 and pend:
                pool = [r for r in por_distancia(pend, reverso=reverso) if exp_map.get(r["id"], 0) > 0]
                if not pool:
                    break
                pool[0]["tipo"] = t; pend.remove(pool[0]); dem[t] -= 1
        for wt in wet_ordem[2:]:
            assign_wet(wt)
        # molhados superiores: so sobre o nucleo molhado do terreo
        if wet_ground:
            wx0 = min(r["x"] for r in wet_ground); wx1 = max(r["x"] + r["w"] for r in wet_ground)
            wz0 = min(r["z"] for r in wet_ground); wz1 = max(r["z"] + r["d"] for r in wet_ground)
            for wt in wet_ordem:
                while dem.get(wt, 0) > 0:
                    pool = []
                    for r in pend:
                        if r["nivel"] == 0:
                            continue
                        ox = max(0, min(r["x"] + r["w"], wx1 + 0.8) - max(r["x"], wx0 - 0.8))
                        oz = max(0, min(r["z"] + r["d"], wz1 + 0.8) - max(r["z"], wz0 - 0.8))
                        if ox * oz >= 0.45 * r["w"] * r["d"]:
                            pool.append(r)
                    if not pool:
                        break
                    pool.sort(key=lambda r: -(min(r["x"] + r["w"], wx1) - max(r["x"], wx0)) *
                                (min(r["z"] + r["d"], wz1) - max(r["z"], wz0)))
                    pool[0]["tipo"] = wt
                    pend.remove(pool[0])
                    dem[wt] -= 1
        # banheiros restantes da demanda (sem campo superior elegivel viram deposito)
        MOLHADOS = {"cozinha", "banheiro", "lavabo", "lavanderia", "copa", "banho_comum", "esterilizacao", "vestiario", "area_servico"}
        for r in pend:
            escolhas = [t for t in cfg["resto"] if not (r["nivel"] > 0 and t in MOLHADOS)] or ["deposito"]
            r["tipo"] = rng.choice(escolhas)

    # ---------- grafo de portas e janelas ----------
    def _adjacentes(self, lista):
        pares = []
        for i, a in enumerate(lista):
            for b in lista[i + 1:]:
                if a["nivel"] != b["nivel"]:
                    continue
                # compartilham aresta vertical (x) ou horizontal (z)?
                if abs(a["x"] + a["w"] - b["x"]) < 0.12 or abs(b["x"] + b["w"] - a["x"]) < 0.12:
                    ov = min(a["z"] + a["d"], b["z"] + b["d"]) - max(a["z"], b["z"])
                    if ov >= 0.85:
                        pares.append((a, b, "x", (max(a["x"] + a["w"], b["x"] + b["w"]) if abs(a["x"] + a["w"] - b["x"]) < 0.02 else a["x"]),
                                      max(a["z"], b["z"]), ov))
                elif abs(a["z"] + a["d"] - b["z"]) < 0.12 or abs(b["z"] + b["d"] - a["z"]) < 0.12:
                    ov = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
                    if ov >= 0.85:
                        pares.append((a, b, "z", (max(a["z"] + a["d"], b["z"]) if abs(a["z"] + a["d"] - b["z"]) < 0.02 else a["z"]),
                                      max(a["x"], b["x"]), ov))
        return pares

    def portas(self):
        rng = self.rng
        pares = self._adjacentes(self.rooms)
        self.pares = pares
        viz = {r["id"]: [] for r in self.rooms}
        for a, b, eixo, fixo, ini, ov in pares:
            viz[a["id"]].append((b, eixo, fixo, ini, ov))
            viz[b["id"]].append((a, eixo, fixo, ini, ov))
        self.viz = viz
        priv = {"quarto", "suite", "apartamento", "unidade", "consultorio", "sala_aula"}
        def permitido(a, b):
            if a["tipo"] == "banheiro" or b["tipo"] == "banheiro":
                return a["tipo"] in priv or b["tipo"] in priv or a["tipo"] in ("hall", "circulacao", "recepcao", "lavabo", "banho_comum") or b["tipo"] in ("hall", "circulacao", "recepcao", "lavabo", "banho_comum")
            if a["tipo"] in priv and b["tipo"] in priv:
                return False  # quarto nao vira passagem p/ outro quarto
            if a["tipo"] == "closet" or b["tipo"] == "closet":
                outro = b if a["tipo"] == "closet" else a
                return outro["tipo"] in priv or outro["tipo"] in ("circulacao", "hall", "recepcao", "estar", "jantar", "foyer")
            return True
        portas = []
        def add_porta(a, b, eixo, fixo, ini, ov):
            m = rng.uniform(max(ini + 0.55, ini + ov * 0.25), min(ini + ov - 0.55, ini + ov * 0.75))
            portas.append({"a": a["id"], "b": b["id"], "eixo": eixo, "fixo": round(fixo, 3),
                           "pos": round(m, 3), "larg": 0.85})
        # arestas verticais: escada alinhada entre pavimentos + chegada por sobreposicao
        # (torre do predio sobre o podium) — sem isto o BFS nunca alcanca os andares superiores
        vert = {r["id"]: [] for r in self.rooms}
        def _ov(a, b):
            ox = max(0.0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
            oz = max(0.0, min(a["z"] + a["d"], b["z"] + b["d"]) - max(a["z"], b["z"]))
            return ox * oz
        escadas = [r for r in self.rooms if r["tipo"] == "escada"]
        for a in escadas:
            for b in escadas:
                if b["nivel"] == a["nivel"] + 1 and a["volume_id"] == b["volume_id"] and \
                   abs(a["x"] - b["x"]) < 0.02 and abs(a["z"] - b["z"]) < 0.02 and \
                   abs(a["w"] - b["w"]) < 0.02 and abs(a["d"] - b["d"]) < 0.02:
                    vert[a["id"]].append(b["id"]); vert[b["id"]].append(a["id"])
            for b in self.rooms:
                if b["nivel"] == a["nivel"] - 1 and b["tipo"] != "escada" and _ov(a, b) >= 0.8:
                    vert[a["id"]].append(b["id"]); vert[b["id"]].append(a["id"])
        alcanc = {self.entrada_id}
        fila = [self.entrada_id]
        by_id = {r["id"]: r for r in self.rooms}
        def drenar():
            while fila:
                atual = fila.pop(0)
                for nb_id in vert[atual]:
                    if nb_id not in alcanc:
                        alcanc.add(nb_id); fila.append(nb_id)
                for (nb, eixo, fixo, ini, ov) in viz[atual]:
                    if nb["id"] in alcanc:
                        continue
                    if permitido(by_id[atual], nb):
                        add_porta(by_id[atual], nb, eixo, fixo, ini, ov)
                        alcanc.add(nb["id"]); fila.append(nb["id"])
        drenar()
        mudou2 = True
        while mudou2:
            mudou2 = False
            for r in self.rooms:  # alcanca o resto pela vizinhanca mais proxima alcancada
                if r["id"] in alcanc:
                    continue
                cands = [(nb, eixo, fixo, ini, ov) for (nb, eixo, fixo, ini, ov) in viz[r["id"]] if nb["id"] in alcanc]
                if cands:
                    nb, eixo, fixo, ini, ov = cands[0]
                    add_porta(nb, r, eixo, fixo, ini, ov)
                    alcanc.add(r["id"]); fila.append(r["id"]); mudou2 = True
            if mudou2:
                drenar()
        # passe forcado: nenhum comodo isolado — porta na maior aresta compartilhada alcancavel
        mudou = True
        while mudou:
            mudou = False
            for r in self.rooms:
                if r["id"] in alcanc:
                    continue
                cands = [(nb, eixo, fixo, ini, ov) for (nb, eixo, fixo, ini, ov) in viz[r["id"]] if nb["id"] in alcanc]
                if cands:
                    cands.sort(key=lambda c: -c[4])
                    nb, eixo, fixo, ini, ov = cands[0]
                    add_porta(nb, r, eixo, fixo, ini, ov)
                    alcanc.add(r["id"])
                    mudou = True
        self.portas_internas = portas
        # portas externas
        self.portas_externas = []
        W, D = self.W, self.D
        ent = by_id[self.entrada_id]
        max_front = max(r["z"] + r["d"] for r in self.rooms if r["nivel"] == 0)
        min_back = min(r["z"] for r in self.rooms if r["nivel"] == 0)
        if ent["z"] + ent["d"] >= max_front - 0.65:
            lado_ent = "frente"
        elif ent["z"] <= min_back + 0.65:
            lado_ent = "fundo"
        else:
            lado_ent = "direita"
        self.portas_externas.append({"room": ent["id"], "lado": lado_ent, "tipo": "principal",
                                     "pos": round(_clamp(self._centro(ent)[0] if lado_ent in ("frente", "fundo") else self._centro(ent)[1], (ent["x"] if lado_ent in ("frente", "fundo") else ent["z"]) + 0.7, (ent["x"] + ent["w"] if lado_ent in ("frente", "fundo") else ent["z"] + ent["d"]) - 0.7), 3),
                                     "larg": 1.7 if self.tipo.startswith("teatro") or self.tipo == "igreja" else (1.8 if self.tipo == "comercio_pequeno" else 1.05)})
        for r in self.rooms:
            if r["nivel"] != 0:
                continue
            if r["tipo"] in ("cozinha", "deposito", "deposito_cenario", "lavanderia", "area_servico", "esterilizacao") and abs(r["z"] + D / 2) < 0.65 and all(p["room"] != r["id"] for p in self.portas_externas):
                self.portas_externas.append({"room": r["id"], "lado": "fundo", "tipo": "servico",
                                             "pos": round(r["x"] + r["w"] / 2, 3), "larg": 0.9})
            if r["tipo"] == "garagem" and abs(r["z"] + r["d"] - D / 2) < 0.65:
                self.portas_externas.append({"room": r["id"], "lado": "frente", "tipo": "veiculo",
                                             "pos": round(r["x"] + r["w"] / 2, 3), "larg": 2.4})
            if self.tipo == "cortico" and r["tipo"] == "unidade" and r["z"] + r["d"] >= max_front - 0.65 \
                    and all(p["room"] != r["id"] for p in self.portas_externas):
                # cada unidade abre direto p/ a frente, porta encostada numa borda (janela cabe ao lado)
                self.portas_externas.append({"room": r["id"], "lado": "frente", "tipo": "unidade",
                                             "pos": round(r["x"] + 0.62, 3), "larg": 0.95})
        return portas

    def janelas(self):
        rng = self.rng
        wins = []
        hab = set(JANELA) | {"santuario", "diretoria", "admin", "biblioteca", "laboratorio", "triagem",
                             "espera", "recepcao", "camarim", "bilheteria", "sala_espetaculo", "palco",
                             "producao", "ginasio", "garagem", "nave_igreja", "apartamento", "unidade"}
        for r in self.rooms:
            if r["tipo"] not in hab:
                continue
            lados = []
            # segmentos expostos por lado (subtrai vizinhos do mesmo nivel)
            vizinhos = [o for o in self.rooms if o is not r and o["nivel"] == r["nivel"]]
            lados_def = [("frente", r["z"] + r["d"], r["x"], r["x"] + r["w"], "z"),
                         ("fundo", r["z"], r["x"], r["x"] + r["w"], "z"),
                         ("esquerda", r["x"], r["z"], r["z"] + r["d"], "x"),
                         ("direita", r["x"] + r["w"], r["z"], r["z"] + r["d"], "x")]
            for nome, fixo, ini, fim, eixo in lados_def:
                # lado exposto? existe vizinho encostado neste lado cobrindo o miolo?
                cobertos = []
                for o in vizinhos:
                    if nome == "frente" and abs(o["z"] - (r["z"] + r["d"])) < 0.02:
                        cobertos.append((max(ini, o["x"]), min(fim, o["x"] + o["w"])))
                    elif nome == "fundo" and abs(o["z"] + o["d"] - r["z"]) < 0.02:
                        cobertos.append((max(ini, o["x"]), min(fim, o["x"] + o["w"])))
                    elif nome == "esquerda" and abs(o["x"] + o["w"] - r["x"]) < 0.02:
                        cobertos.append((max(ini, o["z"]), min(fim, o["z"] + o["d"])))
                    elif nome == "direita" and abs(o["x"] - (r["x"] + r["w"])) < 0.02:
                        cobertos.append((max(ini, o["z"]), min(fim, o["z"] + o["d"])))
                livres = [(ini, fim)]
                for c0, c1 in cobertos:
                    novos = []
                    for a, b in livres:
                        if c0 > a: novos.append((a, min(b, c0)))
                        if c1 < b: novos.append((max(a, c1), b))
                    livres = [(a, b) for a, b in novos if b - a >= 1.0]
                for a, b in livres:
                    if b - a < 1.05:
                        continue
                    lw, sil, alt = JANELA.get(r["tipo"], (1.2, 0.9, 1.25))
                    n = 1 + (b - a >= 3.6)
                    for k in range(n):
                        lw0 = min(lw, max(0.7, (b - a) - 0.3))  # janela menor em vao curto, nunca cortada
                        # nunca sobrepor janela a porta externa: tenta centro e depois as pontas do segmento
                        cand_pos = [a + (b - a) * (k + 0.5) / n]
                        if n == 1:
                            cand_pos += [a + lw0 / 2 + 0.22, b - lw0 / 2 - 0.22]
                        pos = None
                        for cp in cand_pos:
                            if cp < a + lw0 / 2 + 0.05 or cp > b - lw0 / 2 - 0.05:
                                continue
                            if any(d["room"] == r["id"] and d["lado"] == nome and r["nivel"] == 0 and
                                   abs(d["pos"] - cp) < d["larg"] / 2 + lw0 / 2 + 0.18 for d in self.portas_externas):
                                continue
                            pos = cp
                            break
                        if pos is None:
                            continue
                        pad = PADRAO_POR_TIPO.get(r["tipo"], "tradicional")
                        if "industrial" in pad and rng.random() < 0.15:
                            pad = "craftsman"
                        wins.append({"room": r["id"], "lado": nome, "eixo": eixo, "fixo": round(fixo, 3),
                                     "pos": round(pos, 3), "larg": round(lw0, 3), "sill": sil, "altura": alt, "padrao": pad})
        self.janelas_list = wins
        return wins

    def gerar(self):
        self.gerar_volumes()
        self.subdividir()
        # predio: escada/hall de andar na torre (reservas por pavimento)
        if self.tipo == "predio_residencial":
            for r in self.rooms:
                if r["volume_id"] == self.volumes[1]["id"] and r["nivel"] >= 1 and r["tipo"] == "_pendente":
                    pass
        self.atribuir_tipos()
        if self.tipo == "predio_residencial":
            # podium = portaria/servico (nao apartamento); torre = hall de andar + apartamentos
            for i, r in enumerate(self.rooms):
                v = next(x for x in self.volumes if x["id"] == r["volume_id"])
                if v["papel"] == "podium" and r["tipo"] == "apartamento":
                    r["tipo"] = "area_servico" if i % 2 else "deposito"
            vistos = set()
            for r in self.rooms:
                v = next(x for x in self.volumes if x["id"] == r["volume_id"])
                if v["papel"] == "torre" and r["nivel"] >= 1 and r["nivel"] not in vistos and r["tipo"] == "apartamento":
                    r["tipo"] = "circulacao"; vistos.add(r["nivel"])
        # escada real ANTES das portas: o BFS precisa das arestas verticais p/ alcancar os andares
        SeloEscada(self).garantir()
        self.portas()
        self.janelas()
        return self.to_dict()

    def to_dict(self):
        return {"lote_id": self.rec["lote_id"], "tipo": self.tipo, "seed": self.rec["seed"],
                "grupo": self.rec.get("grupo"), "W": self.W, "D": self.D,
                "alvo_area": round(getattr(self, "alvo_area", 0), 1),
                "area_real": round(sum(r["w"] * r["d"] for r in self.rooms), 1),
                "volumes": self.volumes, "rooms": self.rooms,
                "portas_internas": getattr(self, "portas_internas", []),
                "portas_externas": getattr(self, "portas_externas", []),
                "janelas": getattr(self, "janelas_list", []),
                "entrada_id": getattr(self, "entrada_id", None)}


class SeloEscada:
    """Garante o nucleo de escada alinhado: converte o comodo do terreo vizinho ao hall
    (mesmo volume) e replica o retangulo nos demais pavimentos do volume."""

    def __init__(self, p):
        self.p = p

    def garantir(self):
        p = self.p
        vols = [v for v in p.volumes if v["niveis"] > 1 or v["nivel_ini"] > 0]
        for v in vols:
            if p.tipo == "predio_residencial" and v["papel"] == "torre":
                cand = [r for r in p.rooms if r["volume_id"] == v["id"] and r["nivel"] == v["nivel_ini"]
                        and r["tipo"] == "circulacao"]
                if cand:
                    ret = (cand[0]["x"], cand[0]["z"], cand[0]["w"], cand[0]["d"])
                    for r in p.rooms:
                        if r["volume_id"] == v["id"] and (r["x"], r["z"], r["w"], r["d"]) == ret:
                            r["tipo"] = "escada"
                continue
            if any(r["volume_id"] == v["id"] and r["tipo"] == "escada" for r in p.rooms):
                continue
            cand = [r for r in p.rooms if r["volume_id"] == v["id"] and r["nivel"] == v["nivel_ini"]
                    and r["tipo"] not in ("circulacao",)]
            if not cand:
                continue
            alvo = min(cand, key=lambda r: abs(r["x"] - p._centro(next(x for x in p.rooms if x["id"] == p.entrada_id))[0]) +
                       abs(r["z"] - p._centro(next(x for x in p.rooms if x["id"] == p.entrada_id))[1])) if p.entrada_id else cand[0]
            ret = (alvo["x"], alvo["z"], alvo["w"], alvo["d"])
            for r in p.rooms:
                if r["volume_id"] == v["id"] and (r["x"], r["z"], r["w"], r["d"]) == ret:
                    r["tipo"] = "escada"
            # portas internas ja geradas podem apontar p/ escada: aceitavel (hall->escada)


def gerar_planta(rec):
    return PlantaGen(rec).gerar()


def ascii_ground(plan):
    W, D = plan["W"], plan["D"]
    cols = max(8, int(W / 0.6)); rows = max(8, int(D / 0.6))
    letras = {"hall": "H", "estar": "E", "jantar": "J", "cozinha": "C", "quarto": "Q", "suite": "S",
              "banheiro": "B", "lavabo": "L", "circulacao": "c", "escada": "e", "garagem": "G",
              "salao": "L", "deposito": "D", "unidade": "u", "apartamento": "A", "sala_aula": "A",
              "recepcao": "R", "consultorio": "C", "nave_igreja": "N", "galeria": "G", "producao": "P"}
    linhas = []
    for ri in range(rows):
        z = D / 2 - (ri + 0.5) * D / rows
        linha = ""
        for ci in range(cols):
            x = -W / 2 + (ci + 0.5) * W / cols
            ch = "."
            for r in plan["rooms"]:
                if r["nivel"] == 0 and r["x"] <= x < r["x"] + r["w"] and r["z"] <= z < r["z"] + r["d"]:
                    ch = letras.get(r["tipo"], r["tipo"][0].upper())
                    break
            linha += ch
        linhas.append(linha)
    return "\n".join(linhas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lote_id", type=int)
    ap.add_argument("--out", default=None)
    ap.add_argument("--ascii", action="store_true")
    a = ap.parse_args()
    prancha = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))
    rec = next((r for r in prancha["lotes"] if r["lote_id"] == a.lote_id), None)
    if rec is None:
        raise SystemExit(f"lote {a.lote_id} fora da prancha SW")
    plan = gerar_planta(rec)
    if a.ascii:
        print(ascii_ground(plan))
    print(f"planta lote={plan['lote_id']} tipo={plan['tipo']} W={plan['W']:.1f} D={plan['D']:.1f} "
          f"alvo={plan['alvo_area']} area_real={plan['area_real']} volumes={len(plan['volumes'])} comodos={len(plan['rooms'])}")
    for v in plan["volumes"]:
        print(f"  {v['id']} {v['papel']} x={v['x']:.1f} z={v['z']:.1f} {v['w']:.1f}x{v['d']:.1f} "
              f"niveis={v['nivel_ini']}+{v['niveis']} telhado={v['telhado']}")
    from collections import Counter
    print("  comodos:", dict(Counter(r["tipo"] for r in plan["rooms"])))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=1)
        print("planta:", a.out)


if __name__ == "__main__":
    main()
