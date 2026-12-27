#!/usr/bin/env python3
"""GF3 v2: galpao_ativo / galpao_abandonado CENARIO (deterministico, seed da prancha SW; UPD-238).

Pé-direito alto, portão industrial frontal segmentado com puxador, porta social
com maçaneta, janelas altas em faixa, calha com descidas encostadas, cobertura
1 água de fibrocimento (ou 2 águas por seed), doca/plataforma no ativo.
Casca das 4 faces, sem interior. Abandonado = mesmo volume, condição muda
material/paleta (degradação fina é da passada de acabamento).

Uso: python tools/gen_galpao_cenario.py <lote_id> [--out caminho.json]
"""
import argparse, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_casa_cenario import Gen, envelope, find_tex, ROOT  # noqa: E402


class GalpaoGen(Gen):
    def __init__(self, rec):
        super().__init__(rec)
        self.D = min(self.D, 30.0)  # lote-faixa nao vira galpao-trenó de 75 m (inspecao UPD-235)
        self.plinto = 0.12
        self.pe = self.rng.choice([4.5, 5.0, 5.5, 6.0])
        self.topo = self.plinto + self.pe
        self.duas_aguas = self.rng.random() < 0.35 and self.D <= 20

    def gerar(self):
        W, D, rng = self.W, self.D, self.rng
        ativo = self.rec["tipo_lote"] == "galpao_ativo"
        # aberturas: frente = portao industrial + porta social + faixa de janelas altas
        port_x = -W / 6
        port_w = min(4.2, W * 0.4)
        soc_x = port_x + port_w / 2 + 1.2
        if soc_x > W / 2 - 0.8:
            soc_x = W / 2 - 1.0
        frente = [(port_x, port_w, 0.0, 3.2), (soc_x, 0.95, 0.0, 2.15)]
        jan_f = []
        n_jan = max(2, int(W // 3.2))
        for i in range(n_jan):
            jx = -W / 2 + 1.2 + i * ((W - 2.4) / max(n_jan - 1, 1))
            if abs(jx - port_x) > port_w / 2 + 0.7 and abs(jx - soc_x) > 1.1:
                frente.append((jx, 1.4, self.pe - 1.9, 1.3)); jan_f.append(jx)
        fundo = [(W / 4, 0.9, 0.0, 2.1)]
        jan_b = []
        for i in range(max(1, n_jan - 1)):
            jx = -W / 2 + 1.5 + i * ((W - 3.0) / max(n_jan - 2, 1))
            if abs(jx - W / 4) > 1.4:
                fundo.append((jx, 1.3, self.pe - 1.9, 1.3)); jan_b.append(jx)
        lat_e, lat_d = [], []
        if D >= 6:
            n_lat = max(1, int(D // 4.5))
            for i in range(n_lat):
                cz = -D / 2 + D * (i + 0.5) / n_lat
                lat_e.append((cz, 1.3, self.pe - 1.9, 1.3))
                lat_d.append((cz, 1.3, self.pe - 1.9, 1.3))
        self.add("piso_galpao", "box", (0, self.plinto / 2, 0), [W + 0.4, self.plinto, D + 0.4], "mat_pedra")
        self.parede_com_aberturas("x", D / 2, -W / 2, W / 2, frente, "mat_parede")
        self.parede_com_aberturas("x", -D / 2, -W / 2, W / 2, fundo, "mat_parede")
        self.parede_com_aberturas("z", -W / 2, -D / 2, D / 2, lat_e, "mat_parede")
        self.parede_com_aberturas("z", W / 2, -D / 2, D / 2, lat_d, "mat_parede")
        for jx in jan_f:
            self.janela("x", D / 2, jx, 1.4, self.pe - 1.9, 1.3, lado=-1)
        for jx in jan_b:
            self.janela("x", -D / 2, jx, 1.3, self.pe - 1.9, 1.3, lado=1)
        for c, w, s, h in lat_e:
            self.janela("z", -W / 2, c, w, s, h, lado=1)
        for c, w, s, h in lat_d:
            self.janela("z", W / 2, c, w, s, h, lado=-1)
        # portao industrial: 4 panos horizontais fechados + trilho superior + puxador central
        for i in range(4):
            py = self.plinto + 0.4 + i * 0.8
            self.add("portao_pano", "box", (port_x, py, D / 2 + 0.02), [port_w, 0.78, 0.05], "mat_portao_galpao")
        self.add("trilho", "box", (port_x, self.plinto + 3.3, D / 2 + 0.08), [port_w + 0.3, 0.1, 0.12], "mat_esquadria")
        self.add("puxador_portao", "box", (port_x, self.plinto + 1.1, D / 2 + 0.1), [0.7, 0.06, 0.06], "mat_pedra", "acessorio")
        # porta social com folha + maçaneta; servico dos fundos idem
        self.add("folha_social", "box", (soc_x, self.plinto + 1.07, D / 2), [0.95, 2.15, 0.06], "mat_porta")
        self.add_handle(soc_x + 0.3, self.plinto + 1.02, D / 2 + 0.06)
        self.add("folha_servico", "box", (W / 4, self.plinto + 1.05, -D / 2), [0.9, 2.1, 0.06], "mat_porta")
        self.add_handle(W / 4 + 0.28, self.plinto + 1.0, -D / 2 - 0.06)
        # doca de carga (so ativo, por seed): plataforma encostada na frente, com borda
        if ativo and rng.random() < 0.7:
            self.add("doca", "box", (port_x, 0.45, D / 2 + 1.1), [port_w + 0.8, 0.9, 2.2], "mat_pedra")
            self.add("doca_etiqueta", "box", (port_x, 0.92, D / 2 + 2.18), [port_w + 0.8, 0.05, 0.06], "mat_esquadria", "acessorio")
        # cobertura + calha com descidas (tubos encostados na parede ate o chao)
        if self.duas_aguas:
            self._telhado_2aguas()
        else:
            self._telhado_1agua()
        # calha continua na cumeeira baixa (frente) + descidas encostadas nos dois cantos
        self.add("calha", "box", (0, self.topo + 0.12, D / 2 + 0.45), [W + 0.4, 0.12, 0.12], "mat_esquadria", "acessorio")
        for sx in (-1, 1):
            self.add("descida", "cylinder", (sx * (W / 2 - 0.3), self.topo / 2, D / 2 + 0.42), [0.09, self.topo, 0.09], "mat_esquadria", "acessorio")
        # exaustor redondo na fachada, acima do portao (anel + pa)
        self.add("exaustor", "cylinder", (port_x, self.topo - 0.7, D / 2 + 0.12), [0.7, 0.18, 0.7], "mat_esquadria", "acessorio", rot=(90, 0, 0))
        # ---- v2 UPD-238: porticos/pilastras de ritmo, faixa de topo, patio, claraboia-monitor, anexo-escritorio ----
        self.patamar_frontal(prof=3.2)
        self.faixa_pavimento(self.topo - 0.3)
        n_port = max(2, int(D // 4.5))
        for i in range(n_port + 1):
            pz_ = -D / 2 + D * i / n_port
            for sx in (-1, 1):
                self.add("pilastra_lat", "box", (sx * (W / 2 + 0.06), (self.plinto + self.topo) / 2, pz_),
                         [0.26, self.topo - self.plinto, 0.5], "mat_parede")
        for px_ in (port_x - port_w / 2 - 0.15, port_x + port_w / 2 + 0.15, -W / 2 + 0.18, W / 2 - 0.18):
            self.add("pilastra_frente", "box", (px_, (self.plinto + self.topo) / 2, D / 2 + 0.05),
                     [0.3, self.topo - self.plinto, 0.14], "mat_parede")
        # claraboia-monitor assentada na agua (base embutida) com respiros sobre a capa
        z_mon = -D / 6
        if self.duas_aguas:
            meio = D / 2 + 0.4; sub = meio * math.tan(math.radians(18))
            y_mon = self.topo + sub * (1 - abs(z_mon) / (D / 2))
        else:
            comp = D + 0.8; sub = comp * math.tan(math.radians(10))
            y_mon = self.topo + sub * (0.5 - z_mon / comp)
        self.add("monitor", "box", (0, y_mon - 0.1 + 0.28, z_mon), [W * 0.55, 0.55, 1.4], "mat_telhado")
        self.add("monitor_capa", "box", (0, y_mon + 0.5, z_mon), [W * 0.55 + 0.4, 0.09, 1.9], "mat_esquadria", "acessorio")
        for vx in (-W * 0.18, 0.0, W * 0.18):
            self.add("monitor_vent", "cylinder", (vx, y_mon + 0.55 + 0.25, z_mon), [0.34, 0.5, 0.34], "mat_esquadria", "acessorio")
        # anexo-escritorio/deposito nos fundos (volume baixo, laje propria, porta+janelas aplicados)
        self.volume_solido("anexo_galpao", -W / 5, -D / 2 - 0.5, 4.0, 3.0, 2.0, y0=0.05)
        self.add("anexo_laje", "box", (-W / 5, 0.05 + 3.0 + 0.06, -D / 2 - 0.5), [4.4, 0.12, 2.4], "mat_telhado")
        self.porta_aplicada(-W / 5 - 1.2, -D / 2 - 1.53, 0.05, lado=-1)
        self.janela("x", -D / 2 - 1.5, -W / 5 + 0.2, 1.2, 0.8, 1.1, lado=1)
        self.janela("x", -D / 2 - 1.5, -W / 5 + 1.6, 1.2, 0.8, 1.1, lado=1)
        for sx in (-1, 1):  # descidas dos fundos com grampos na parede
            dx = sx * (W / 2 - 0.28)
            self.add("descida_fundo", "cylinder", (dx, self.topo / 2, -D / 2 - 0.3), [0.09, self.topo, 0.09], "mat_esquadria", "acessorio")
            self.add("grampo_fundo", "box", (dx, 1.6, -D / 2 - 0.14), [0.07, 0.07, 0.3], "mat_esquadria", "acessorio")


def materiais(rec):
    tex_parede = find_tex(["mansao_board_concrete_albedo.png", "brick_red_wall_albedo.png"])
    tex_tel = find_tex(["roof_fibrocement_albedo.png", "roof_zinc_rust_albedo.png", "concrete_mold_albedo.png"])
    abandonado = "abandonado" in rec["tipo_lote"] or rec.get("condicao") == "abandonado"
    mats = [
        {"id": "mat_parede", "cor_base_hex": "#8f8a7d" if not abandonado else "#77705f", "padrao_procedural": "concrete", "tile_m": 2.2},
        {"id": "mat_pedra", "cor_base_hex": "#9c9484", "padrao_procedural": "concrete", "tile_m": 2.0},
        {"id": "mat_porta", "cor_base_hex": "#5d4630", "padrao_procedural": "wood", "tile_m": 1.2},
        {"id": "mat_esquadria", "cor_base_hex": "#4a5058", "padrao_procedural": "metal_painted", "tile_m": 1.0},
        {"id": "mat_vidro_cenario", "cor_base_hex": "#2b3844", "padrao_procedural": "glass", "alpha": 0.38},
        {"id": "mat_painel_escuro", "cor_base_hex": "#14181d", "padrao_procedural": "concrete"},
        {"id": "mat_telhado", "cor_base_hex": "#b9b3a6" if not abandonado else "#9a958a", "padrao_procedural": "concrete", "tile_m": 2.4},
        {"id": "mat_portao_galpao", "cor_base_hex": "#6d7a84" if not abandonado else "#5f5a52", "padrao_procedural": "metal_painted", "tile_m": 1.4},
    ]
    if tex_parede:
        mats[0]["arquivo_textura"] = tex_parede
    if tex_tel:
        mats[6]["arquivo_textura"] = tex_tel
    # UPD-241 (acabamento): abandonado usa variante envelhecida da mesma textura.
    if abandonado:
        if tex_parede == "mansao_board_concrete_albedo.png":
            aw = find_tex(["mansao_board_concrete_aged_albedo.png"])
            if aw:
                mats[0]["arquivo_textura"] = aw
        if tex_tel == "roof_fibrocement_albedo.png":
            at = find_tex(["roof_fibrocement_aged_albedo.png"])
            if at:
                mats[6]["arquivo_textura"] = at
    return mats


def gerar(rec):
    if rec["tipo_lote"] not in ("galpao_ativo", "galpao_abandonado"):
        raise SystemExit(f"este gerador so faz galpoes; lote {rec['lote_id']} e {rec['tipo_lote']}")
    if rec["modo"] == "heroi":
        raise SystemExit(f"lote {rec['lote_id']} modo=heroi: interior e GF3b")
    # especial_revisar: casca de galpao agora; classificacao final e da prancha (GF2)
    g = GalpaoGen(rec)
    g.gerar()
    return {
        "modelo_id": f"gf_galpao_cenario_lote{rec['lote_id']}",
        "titulo": f"Galpao cenario GF3 — lote {rec['lote_id']} ({rec['bairro']}, {rec['tipo_lote']})",
        "categoria": "arquitetura",
        "$nota_fw": "Gerado por tools/gen_galpao_cenario.py (deterministico). Cenario industrial: portao segmentado, porta social c/ macaneta, faixa de janelas altas, calha+descidas apoiadas, exaustor. Sem interior.",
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
    out = a.out or os.path.join(ROOT, "tools", "goblin_scene_3d", "schemas-scene-models", f"gf_galpao_cenario_lote{rec['lote_id']}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    print(f"schema: {out} pecas={len(schema['pecas'])} tipo={rec['tipo_lote']} estilo={rec['perfil_estilo']} modo={rec['modo']} {schema['dimensoes_totais_m']}")


if __name__ == "__main__":
    main()
