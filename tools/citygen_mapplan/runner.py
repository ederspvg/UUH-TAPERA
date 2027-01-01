"""Orquestrador agnostico do CityGenMapPlan.

Encadeia os geradores existentes (tools/gen_*.py) com caminhos
explicitos por cidade — nenhum default aponta para data/mapa_city.
Saida padrao oficial: data/citygen/<slug>/ (config, banco de dados
JSON da cidade, artefatos por etapa e mapa interativo nomeado).
"""
import json
import os
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TOOLS = os.path.join(ROOT, "tools")
OUT_ROOT = os.path.join(ROOT, "data", "citygen")


def city_dir(cfg, out_root=None):
    return os.path.join(out_root or OUT_ROOT, cfg["slug"])


def build_steps(cfg, base):
    """Lista ordenada de (nome, script, args) para a cidade em `base`."""
    slug = cfg["slug"]
    terr = os.path.join(base, f"terrain_{slug}")
    alt = terr + "_altura.npy"
    agu = terr + "_agua.npy"
    urb_npy = os.path.join(base, "mapa_urbano", "mapa_urbano.npy")
    pv = lambda s: os.path.join(base, "previews", s)
    steps = []
    steps.append(("01-relevo", "gen_terrain_grid.py", [
        "--saida", terr, "--hidro-forca", str(cfg["hidro_forca"]),
        "--anel-borda-m", str(cfg["anel_borda_m"]),
        "--montanha-min-m", str(cfg["montanha_min_m"]),
        "--tamanho", str(cfg["tamanho_m"]), "--celula", str(cfg["celula_m"]),
        "--semente", "7", "--preview", "--preview-dir", pv("relevo")]))
    steps.append(("02-mapa-urbano", "gen_mapa_urbano.py", [
        "--out", os.path.join(base, "mapa_urbano"),
        "--divisoes", str(cfg["divisoes"]), "--tamanho-m", str(cfg["tamanho_m"]),
        "--celula-m", str(cfg["celula_m"]),
        "--linha-ini", str(cfg["linha_ini"]), "--coluna-ini", str(cfg["coluna_ini"]),
        "--linha-fim", str(cfg["linha_fim"]), "--coluna-fim", str(cfg["coluna_fim"]),
        "--preview-dir", pv("mapa_urbano")]))
    steps.append(("03-poi-network", "gen_poi_network.py", [
        "--altura", alt, "--agua", agu, "--mapa-urbano", urb_npy,
        "--out", os.path.join(base, "poi_network"),
        "--preview-dir", pv("poi_network"), "--seed", str(cfg["seed"]),
        "--minimo", str(cfg["pois_minimo"]), "--maximo", str(cfg["pois_maximo"]),
        "--passo-m", str(cfg["especiais_passo_m"]),
        "--especial-raio-max-m", str(cfg["especiais_raio_max_m"])]))
    if cfg["comuns_ativo"]:
        steps.append(("04-formigas-comuns", "gen_swarm_rerun.py", [
            "--altura", alt, "--agua", agu,
            "--out", os.path.join(base, "swarm_comum"),
            "--pois-comuns", os.path.join(base, "poi_network", "pois_comuns.json"),
            "--cycles", str(cfg["comuns_ciclos"]),
            "--agents", str(cfg["comuns_agentes"]),
            "--min-destinos", str(cfg["comuns_dest_min"]),
            "--max-destinos", str(cfg["comuns_dest_max"]),
            "--decay", str(cfg["comuns_decay"]),
            "--agua-largura-max-m", str(cfg["agua_largura_max_m"]),
            "--x-max", str(cfg["tamanho_m"]), "--seed", str(cfg["seed"]),
            "--preview-dir", pv("swarm_comum")]))
    if cfg["especiais_ativo"]:
        steps.append(("05-formigas-especiais", "gen_swarm_special.py", [
            "--avenues", os.path.join(base, "swarm_comum", "avenues.json"),
            "--pois-comuns", os.path.join(base, "poi_network", "pois_comuns.json"),
            "--pois-especiais", os.path.join(base, "poi_network", "pois_especiais.json"),
            "--altura", alt, "--agua", agu,
            "--out", os.path.join(base, "swarm_especial"),
            "--preview-dir", pv("swarm_especial"), "--seed", str(cfg["seed"]),
            "--agents", str(cfg["especiais_agentes"]),
            "--cycles", str(cfg["especiais_ciclos"]),
            "--estilo-caminhada", str(cfg["especiais_estilo"]),
            "--salto-max-m", str(cfg["especiais_salto_max_m"])]))
    steps.append(("06-lotes", "gen_lichen_lots.py", [
        "--altura", alt, "--agua", agu,
        "--avenues-comuns", os.path.join(base, "swarm_comum", "avenues.json"),
        "--special-avenues", os.path.join(base, "swarm_especial", "special_avenues.json"),
        "--pois-especiais", os.path.join(base, "poi_network", "pois_especiais.json"),
        "--mapa-urbano", urb_npy,
        "--out", os.path.join(base, "lichen_lots"),
        "--preview-dir", pv("lichen_lots"), "--seed", str(cfg["seed"]),
        "--modo-lichen", str(cfg["modo_lichen"]),
        "--lote-min-m2", str(cfg["lote_min_m2"]),
        "--largura-rua-interna-m", str(cfg["largura_rua_interna_m"]),
        "--declive-max-lote", str(cfg["declive_max_lote"]),
        "--equipamento-chance", str(cfg["equipamento_chance"]),
        "--equipamento-min-m2", str(cfg["equipamento_min_m2"]),
        "--equipamento-max-m2", str(cfg["equipamento_max_m2"])]))
    steps.append(("07-ruas", "gen_ruas_emergentes.py", [
        "--lots", os.path.join(base, "lichen_lots", "lots.json"),
        "--fontes", os.path.join(base, "lichen_lots", "fontes_ruas.json"),
        "--stats-etapa8", os.path.join(base, "lichen_lots", "stats.json"),
        "--avenues-comuns", os.path.join(base, "swarm_comum", "avenues.json"),
        "--special-avenues", os.path.join(base, "swarm_especial", "special_avenues.json"),
        "--mapa-urbano", urb_npy, "--agua", agu,
        "--out", os.path.join(base, "ruas_emergentes"),
        "--preview-dir", pv("ruas_emergentes"), "--seed", str(cfg["seed"]),
        "--perimetro" if cfg["perimetro"] else "--no-perimetro"]))
    poi_canon = cfg.get("pois_canonicos") or ""
    if poi_canon and not os.path.isabs(poi_canon) and not os.path.exists(poi_canon):
        cand = os.path.join(ROOT, poi_canon)
        poi_canon = cand if os.path.exists(cand) else poi_canon
    steps.append(("08-nomeacao", "gen_nomeacao.py", [
        "--streets", os.path.join(base, "ruas_emergentes", "streets.json"),
        "--lots-pos", os.path.join(base, "ruas_emergentes", "lotes_pos_ruas.json"),
        "--mapa-urbano", urb_npy, "--pois-canonicos", poi_canon,
        "--agua", agu, "--altura", alt,
        "--subsolo", os.path.join(base, "subsolo", "subsolo.json"),
        "--out", os.path.join(base, "nomeacao"),
        "--preview-dir", pv("nomeacao"), "--seed", str(cfg["seed"])]))
    ramal_json = os.path.join(base, "ramal", "ramal.json")
    if cfg["ramal_ativo"]:
        steps.append(("09-ramal", "gen_ramal.py", [
            "--lots-pos", os.path.join(base, "ruas_emergentes", "lotes_pos_ruas.json"),
            "--mapa-urbano", urb_npy, "--altura", alt, "--agua", agu,
            "--out", os.path.join(base, "ramal"),
            "--preview-dir", pv("ramal"), "--seed", str(cfg["seed"])]))
    pixel_args = [
        "--lotes-pos", os.path.join(base, "ruas_emergentes", "lotes_pos_ruas.json"),
        "--streets", os.path.join(base, "ruas_emergentes", "streets.json"),
        "--altura", alt, "--agua", agu, "--mapa-urbano", urb_npy,
        "--out", os.path.join(base, "pixel_map_1m"),
        "--preview-dir", pv("pixel_map_1m"), "--seed", str(cfg["seed"]),
        "--ramal", ramal_json,
        "--perimetro" if cfg["perimetro"] else "--no-perimetro"]
    if cfg["pixel_ativo"]:
        if cfg["selvagem_ativo"]:
            steps.append(("10a-pixel-sem-selvagem", "gen_mapa_pixels_1m.py",
                          pixel_args + ["--no-selvagem"]))
            steps.append(("09b-selvagem", "gen_selvagem.py", [
                "--classes-png", os.path.join(base, "pixel_map_1m", "mapa_classes_1m.png"),
                "--altura", alt, "--agua", agu, "--mapa-urbano", urb_npy,
                "--ramal", ramal_json,
                "--out", os.path.join(base, "selvagem"),
                "--preview-dir", pv("selvagem"), "--seed", str(cfg["seed"])]))
        steps.append(("10-pixel", "gen_mapa_pixels_1m.py",
                      pixel_args + ([] if cfg["selvagem_ativo"] else ["--no-selvagem"])))
    if cfg["subsolo_ativo"]:
        steps.append(("11-subsolo", "gen_subsolo.py", [
            "--nomeacao", os.path.join(base, "nomeacao", "nomeacao.json"),
            "--lotes-nomeados", os.path.join(base, "nomeacao", "lotes_nomeados.json"),
            "--lots-pos", os.path.join(base, "ruas_emergentes", "lotes_pos_ruas.json"),
            "--streets", os.path.join(base, "ruas_emergentes", "streets.json"),
            "--ramal", ramal_json,
            "--classes-png", os.path.join(base, "pixel_map_1m", "mapa_classes_1m.png"),
            "--agua", agu,
            "--out", os.path.join(base, "subsolo"),
            "--preview-dir", pv("subsolo"), "--seed", str(cfg["seed"])]))
    if cfg["html_ativo"]:
        steps.append(("12-html", "gen_mapa_html.py", [
            "--nomeacao", os.path.join(base, "nomeacao", "nomeacao.json"),
            "--lotes-nomeados", os.path.join(base, "nomeacao", "lotes_nomeados.json"),
            "--streets", os.path.join(base, "ruas_emergentes", "streets.json"),
            "--ramal", ramal_json,
            "--subsolo", os.path.join(base, "subsolo", "subsolo.json"),
            "--classes-png", os.path.join(base, "pixel_map_1m", "mapa_classes_1m.png"),
            "--legenda", os.path.join(base, "pixel_map_1m", "legenda.json"),
            "--selvagem", os.path.join(base, "selvagem", "selvagem.json"),
            "--altura", alt, "--agua", agu,
            "--out", os.path.join(base, "mapa_html"),
            "--seed", str(cfg["seed"])]))
    return steps


def _ensure_special_stub(base):
    """Etapa 8 le special_avenues.json mesmo com Especiais desligadas."""
    p = os.path.join(base, "swarm_especial", "special_avenues.json")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump([], f)


def _collect_stats(base):
    out = {}
    for root, _dirs, files in os.walk(base):
        for fn in files:
            if fn == "stats.json":
                rel = os.path.relpath(os.path.join(root, fn), base)
                try:
                    with open(os.path.join(root, fn), encoding="utf-8") as f:
                        out[rel] = json.load(f)
                except Exception:
                    pass
    return out


def finalize(cfg, base):
    """Renomeia o HTML com o slug e grava a base de dados da cidade."""
    slug = cfg["slug"]
    html_src = os.path.join(base, "mapa_html", "mapa-interativo-tapera.html")
    html_dst = os.path.join(base, "mapa_html", f"mapa-interativo-{slug}.html")
    if os.path.exists(html_src) and slug != "tapera":
        os.replace(html_src, html_dst)
    elif os.path.exists(html_src):
        html_dst = html_src
    db = {
        "cidade": cfg["nome_cidade"],
        "slug": slug,
        "gerado_em": time.strftime("%Y-%m-%d %H:%M:%S"),
        "parametros": {k: v for k, v in cfg.items() if k != "descricao"},
        "descricao": cfg.get("descricao", ""),
        "artefato_html": os.path.relpath(html_dst, ROOT) if os.path.exists(html_dst) else None,
        "etapas_stats": _collect_stats(base),
    }
    db_path = os.path.join(base, f"{slug}_database.json")
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=1)
    return db_path, html_dst


def run(cfg, log=lambda m: print(m, flush=True), out_root=None, only=None):
    base = city_dir(cfg, out_root)
    os.makedirs(base, exist_ok=True)
    with open(os.path.join(base, f"{cfg['slug']}_config.json"), "w",
              encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    _ensure_special_stub(base)
    steps = build_steps(cfg, base)
    if only:
        steps = [s for s in steps if s[0] in only]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for nome, script, args in steps:
        log(f"[citygen] etapa {nome}: {script}")
        proc = subprocess.run([sys.executable, os.path.join(TOOLS, script), *args],
                              cwd=ROOT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True,
                              encoding="utf-8", errors="replace")
        for line in proc.stdout.splitlines():
            log(f"  {line}")
        if proc.returncode != 0:
            raise RuntimeError(f"etapa {nome} falhou (exit {proc.returncode})")
    db_path, html_dst = finalize(cfg, base)
    log(f"[citygen] banco de dados: {os.path.relpath(db_path, ROOT)}")
    if os.path.exists(html_dst):
        log(f"[citygen] mapa interativo: {os.path.relpath(html_dst, ROOT)}")
    return {"base": base, "database": db_path, "html": html_dst,
            "etapas": [s[0] for s in steps]}
