#!/usr/bin/env python3
"""GF3 v2: comercio_pequeno CENARIO (deterministico, seed da prancha SW; UPD-238).

Reaproveita a base da casa cenario (frame do lote, parede fatiada por
aberturas, vidro de cenario) e troca o programa da fachada:
vitrine + porta de loja na frente, pe-direito comercial alto, marquise/
toldo e faixa de letreiro por estilo, laje+platibanda no centro_moderno ou
telhado como na casa. Sem interior (heroi = GF3b, com porta de atendente).

Uso: python tools/gen_comercio_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import Gen, envelope, materiais as materiais_casa, ROOT  # noqa: E402


class ComercioGen(Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.plinto = 0.15
        self.pe = 3.4
        self.topo = self.plinto + self.pe

    def gerar(self):
        W, D, rng = self.W, self.D, self.rng
        estilo = self.rec["perfil_estilo"]
        self.add("piso_loja", "box", (0, self.plinto / 2, 0), [W + 0.4, self.plinto, D + 0.4], "mat_pedra")
        # FRENTE: vitrine larga + porta de loja ao lado
        vit_larg = min(W * 0.55, 7.0)
        vit_cx = -W / 2 + vit_larg / 2 + 0.4
        porta_cx = vit_cx + vit_larg / 2 + 1.3
        if porta_cx + 0.9 > W / 2 - 0.3:  # lote estreito: porta encosta na vitrine
            porta_cx = W / 2 - 1.2
            vit_larg = max(2.0, porta_cx - 0.9 - (vit_cx + vit_larg / 2))
            vit_cx = -W / 2 + 0.4 + vit_larg / 2
        frente = [(vit_cx, vit_larg, 0.3, 2.6), (porta_cx, 1.8, 0.0, 2.4)]
        fundo = [(-W / 4, 0.8, 0.0, 2.0), (W / 4, 1.0, 1.2, 1.1)]
        lat_esq = [(0, 0.9, 1.4, 1.0)] if D >= 4 else []
        lat_dir = [(0, 0.9, 1.4, 1.0)] if D >= 4 else []
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fundo, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_esq, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_dir, "mat_parede")
        # vitrine de cenario (fume + painel) e folha de correr envidracada fechada
        self.janela("x", D / 2, vit_cx, vit_larg, 0.3, 2.6, lado=-1)
        self.add("folha_loja", "box", (porta_cx, self.plinto + 1.2, D / 2 + 0.02), [1.8, 2.4, 0.05], "mat_esquadria")
        self.add("puxador_loja", "box", (porta_cx + 0.55, self.plinto + 1.2, D / 2 + 0.09), [0.05, 0.8, 0.05], "mat_pedra", "acessorio")
        self.add("folha_vidro", "box", (porta_cx, self.plinto + 1.35, D / 2 + 0.06), [1.3, 1.8, 0.03], "mat_vidro_cenario", "vidro")
        for c, w, s, h in fundo:
            if s > 0:
                self.janela("x", -D / 2, c, w, s, h, lado=1)
            else:
                self.add("folha", "box", (c, self.plinto + 1.0, -D / 2), [w, h, 0.06], "mat_porta")
        for c, w, s, h in lat_esq:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_dir:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        # faixa de letreiro sobre a vitrine (painel; texto/decal entra na cena)
        self.add("letreiro", "box", (vit_cx, self.topo - 0.45, D / 2 + 0.1), [vit_larg + 0.4, 0.7, 0.12], "mat_faixa", "ornamento")
        # v2 UPD-238: calcada da loja, pilastras entre vitrine/porta, respiro de fundos (deposito/servico)
        self.patamar_frontal(prof=1.9)
        self.pilastras_frente([-W / 2 + 0.18, vit_cx + vit_larg / 2 + 0.28, W / 2 - 0.18],
                              y0=self.plinto, y1=self.topo - 0.75)
        dep_w = min(4.0, W * 0.45)
        self.volume_solido("deposito_fundos", -W / 6, -D / 2 - 0.5, dep_w, 2.5, 2.0, y0=0.05)
        self.add("deposito_telhado", "box", (-W / 6, 0.05 + 2.5 + 0.16, -D / 2 - 0.5),
                 [dep_w + 0.5, 0.08, 2.6], "mat_telhado", rot=(-10, 0, 0))
        self.porta_aplicada(-W / 6 - dep_w / 4, -D / 2 - 1.53, 0.05, lado=-1)
        self.janela("x", -D / 2 - 1.5, -W / 6 + dep_w / 4, 1.1, 0.7, 1.0, lado=1)
        # marquise/toldo por estilo: chapa inclinada com maos-francesas encostadas na parede
        if estilo in ("centro_antigo", "centro_moderno", "vintage") and rng.random() < 0.75:
            my = self.plinto + 2.65  # abaixo do letreiro (topo-0.45), nao o cobre
            self.add("marquise", "box", ((vit_cx + porta_cx) / 2, my, D / 2 + 0.85), [W * 0.8, 0.07, 1.7], "mat_telhado", rot=(10, 0, 0))
            for bx in (-W * 0.4 + (vit_cx + porta_cx) / 2, W * 0.4 + (vit_cx + porta_cx) / 2):
                self.add("mao_francesa", "box", (bx, my - 0.3, D / 2 + 0.5), [0.07, 0.85, 0.07], "mat_esquadria", "acessorio", rot=(45, 0, 0))
        # cobertura: laje+platibanda no centro_moderno; senao telhado da casa
        if estilo == "centro_moderno":
            self.add("laje", "box", (0, self.topo + 0.05, 0), [W + 0.3, 0.1, D + 0.3], "mat_pedra")
            ph = 0.9
            self.add("plat_f", "box", (0, self.topo + ph / 2, D / 2 - 0.1), [W, ph, 0.2], "mat_parede")
            self.add("plat_t", "box", (0, self.topo + ph / 2, -D / 2 + 0.1), [W, ph, 0.2], "mat_parede")
            self.add("plat_e", "box", (-W / 2 + 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
            self.add("plat_d", "box", (W / 2 - 0.1, self.topo + ph / 2, 0), [0.2, ph, D], "mat_parede")
        elif estilo == "periferia" and rng.random() < 0.5:
            self._telhado_1agua()
        else:
            self._telhado_2aguas()
        if estilo == "centro_moderno" and rng.random() < 0.4:
            # sobre a laje (topo+0.10), base encostada — nunca flutuando
            self.add("caixa_agua", "cylinder", (W / 2 - 1.2, self.topo + 0.1 + 0.35, -D / 2 + 1.2), [0.9, 0.7, 0.9], "mat_agua_azul", "acessorio")
        # v2: equipamento de cobertura assentado na laje + descidas nos cantos
        if estilo == "centro_moderno":
            self.add("hvac", "box", (-W / 4, self.topo + 0.45, -D / 4), [1.8, 0.7, 1.2], "mat_esquadria", "acessorio")
            self.add("hvac_vent", "cylinder", (-W / 4, self.topo + 0.95, -D / 4), [0.5, 0.3, 0.5], "mat_pedra", "acessorio")
        self.descidas()


def gerar(rec):
    if rec["tipo_lote"] not in ("comercio_pequeno", "comercio_abandonado"):
        raise SystemExit(f"este gerador so faz comercio_pequeno/abandonado; lote {rec['lote_id']} e {rec['tipo_lote']}")
    if rec["modo"] != "cenario":
        raise SystemExit(f"lote {rec['lote_id']} modo={rec['modo']}: heroi e GF3b")
    g = ComercioGen(rec)
    g.gerar()
    mats = materiais_casa(rec)
    mats.append({"id": "mat_faixa", "cor_base_hex": "#7a3b2e", "padrao_procedural": "metal_painted"})
    return {
        "modelo_id": f"gf_comercio_cenario_lote{rec['lote_id']}",
        "titulo": f"Comercio cenario GF3 — lote {rec['lote_id']} ({rec['bairro']}, {rec['perfil_estilo']})",
        "categoria": "arquitetura",
        "$nota_fw": "Gerado por tools/gen_comercio_cenario.py (deterministico). Cenario: vitrine+porta de loja, pe-direito 3,4 m, vidro fume+painel, sem interior. Conversao p/ heroi (GF3b) regenera o miolo com a mesma seed e exige porta de atendente.",
        "dimensoes_totais_m": envelope(g.pecas),
        "materiais": mats,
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
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", f"gf_comercio_cenario_lote{a.lote_id}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
