#!/usr/bin/env python3
"""
tools/goblin_texture_catalog.py — catalogo de texturas do GoblinConstructor (UPD-104).

Mecanismo de escolha automatica de textura por elemento: cada prefixo em
assets/textures/ tem metadados (elementos que serve, palavras-chave PT/EN,
tom, acabamento). `recommend()` pontua por mencao explicita do prefixo no
prompt e por palavras-chave, com desempate deterministico por prefixo.

Uso como biblioteca:
    from goblin_texture_catalog import recommend_texture, CATALOG
    prefix = recommend_texture("door", "porta de madeira escura envelhecida", seed=42)

Uso como CLI:
    python tools/goblin_texture_catalog.py --list
    python tools/goblin_texture_catalog.py --element door --keywords "madeira escura rustica"
"""
import argparse
import os
import re
import sys

# elemento -> (palavras-chave, tom, acabamento)
CATALOG = {
    # --- paredes / fachadas ---
    "mansao_ext_plaster": (["wall", "exterior", "plaster", "reboco", "fachada", "colonial", "branco", "cal"], "light", "matte"),
    "mansao_int_cream": (["wall", "interior", "plaster", "reboco", "creme", "bege"], "light", "matte"),
    "mansao_board_concrete": (["wall", "concrete", "concreto", "board-formed", "brutalist", "cinza"], "mid", "matte"),
    "osasco_neon_wall": (["wall", "interior", "concrete", "concreto", "urbano", "noir", "cinza"], "mid", "matte"),
    "gothic_plaster": (["wall", "interior", "plaster", "reboco", "gotico", "velho", "sujo"], "mid", "rough"),
    "concrete_mold": (["wall", "concrete", "concreto", "industrial", "mofo", "umido"], "mid", "rough"),
    "brick_red_wall": (["wall", "brick", "tijolo", "vermelho", "aparente"], "dark", "matte"),
    "brick_railway": (["wall", "brick", "tijolo", "ferrovia", "escuro", "velho"], "dark", "rough"),
    # --- pisos ---
    "mansao_peroba": (["floor", "wood", "madeira", "peroba", "tabuas", "quente"], "mid", "satin"),
    "mansao_ceramic": (["floor", "ceramic", "ceramica", "porcelanato", "azulejo", "cinza"], "light", "satin"),
    "mansao_garage": (["floor", "concrete", "garagem", "rampa", "concreto", "pneu"], "mid", "rough"),
    "mansao_deck": (["floor", "deck", "madeira", "cumaru", "exterior", "ripas"], "mid", "satin"),
    "mansao_saotome": (["floor", "stone", "pedra", "sao tome", "quartzo", "passeio"], "light", "matte"),
    "mansao_basalt": (["floor", "stone", "basalto", "pedra", "escura", "piscina"], "dark", "matte"),
    "mansao_court": (["floor", "court", "quadra", "esporte", "acrilico", "tingido"], "dark", "matte"),
    "mansao_grass": (["ground", "grass", "grama", "terra", "jardim", "verde"], "dark", "matte"),
    "mansao_pool": (["floor", "pool", "piscina", "agua", "azul"], "mid", "glossy"),
    "sidewalk_slab": (["floor", "concrete", "calcada", "lajes", "passeio"], "light", "matte"),
    "asphalt_cracked": (["floor", "asphalt", "asfalto", "rachado", "rua", "molhado"], "dark", "rough"),
    "asphalt_new": (["floor", "asphalt", "asfalto", "novo", "rua"], "dark", "matte"),
    "asphalt_worn": (["floor", "asphalt", "asfalto", "gasto", "velho"], "mid", "rough"),
    "forest_mud": (["ground", "mud", "lama", "floresta", "terra"], "dark", "rough"),
    "wood_old_planks": (["wood", "madeira", "tabuas", "velha", "rustica", "porta", "door"], "mid", "rough"),
    "wood_rotten": (["wood", "madeira", "apodrecida", "velha", "porta", "door", "tapume"], "dark", "rough"),
    # --- telhados ---
    "mansao_roof_clay": (["roof", "telhado", "clay", "barro", "capa canal", "colonial", "terracota"], "mid", "matte"),
    "roof_terracotta": (["roof", "telhado", "clay", "barro", "terracota"], "mid", "matte"),
    "mansao_solar": (["roof", "solar", "painel", "fotovoltaico", "laje"], "dark", "glossy"),
    "roof_fibrocement": (["roof", "telhado", "fibrocimento", "ondulado", "galpao"], "light", "matte"),
    "roof_zinc_rust": (["roof", "telhado", "zinco", "metalico", "ferrugem", "galpao"], "mid", "rough"),
    "mansao_darkwood": (["wood", "madeira", "escura", "tesouras", "vigas", "cachorros"], "dark", "rough"),
    # --- portas / janelas / caixilhos ---
    "mansao_guilhotina": (["window", "janela", "guilhotina", "colonial", "verde-petroleo", "teal"], "dark", "matte"),
    "mansao_peroba_porta": (["door", "porta", "madeira", "peroba", "envernizada"], "mid", "satin"),
    # --- vegetacao / outros ---
    "bark_moss": (["bark", "tronco", "casca", "musgo", "arvore"], "dark", "rough"),
    "palm_frond": (["palm", "palmeira", "frond", "folha", "tropical"], "dark", "matte"),
    "foliage_atlantic": (["foliage", "folhagem", "mata", "atlantica", "verde"], "dark", "matte"),
    "canopy_leaves": (["canopy", "copa", "folhas", "arvore"], "dark", "matte"),
}

ELEMENT_ALIASES = {
    "door": ["door", "porta"],
    "window": ["window", "janela"],
    "roof": ["roof", "telhado", "cobertura"],
    "wall_interior": ["wall", "interior"],
    "wall_exterior": ["wall", "exterior"],
    "floor": ["floor", "piso"],
    "ground": ["ground", "chao"],
    "wood": ["wood", "madeira"],
    "foliage": ["foliage", "folhagem", "palm", "leaf"],
}


def _tokens(text):
    return set(re.findall(r"[a-zà-ÿ0-9]+", (text or "").lower()))


def available_prefixes(tex_dir):
    out = []
    if os.path.isdir(tex_dir):
        for name in os.listdir(tex_dir):
            if name.endswith("_albedo.png"):
                out.append(name[:-len("_albedo.png")])
    return sorted(out)


def score_entry(prefix, element, keywords_text):
    tags, _tone, _finish = CATALOG.get(prefix, ([], "", ""))
    text_tokens = _tokens(keywords_text) | _tokens(prefix.replace("_", " "))
    aliases = ELEMENT_ALIASES.get(element, [element])
    score = 0
    if any(a in tags for a in aliases):
        score += 3
    if prefix.lower() in (keywords_text or "").lower():
        score += 10
    for kw in tags:
        if kw.lower() in text_tokens or kw.lower() in (keywords_text or "").lower():
            score += 2
    # tokens do proprio nome do arquivo contam como palavra-chave fraca
    for tok in _tokens(prefix):
        if tok in text_tokens and tok not in ("mansao",):
            score += 1
    return score


def recommend_texture(element, keywords_text="", tex_dir="assets/textures", seed=42):
    """Retorna o prefixo de textura mais indicado p/ o elemento (deterministico)."""
    candidates = [p for p in available_prefixes(tex_dir)]
    if not candidates:
        return None
    ranked = sorted(candidates, key=lambda p: (-score_entry(p, element, keywords_text), p))
    return ranked[0]


def rank_textures(element, keywords_text="", tex_dir="assets/textures", limit=8):
    candidates = available_prefixes(tex_dir)
    ranked = sorted(candidates, key=lambda p: (-score_entry(p, element, keywords_text), p))
    return [(p, score_entry(p, element, keywords_text), CATALOG.get(p, ([], "", ""))) for p in ranked[:limit]]


def main():
    ap = argparse.ArgumentParser(description="Catalogador de texturas do GoblinConstructor")
    ap.add_argument("--list", action="store_true", help="lista prefixos disponiveis e metadados")
    ap.add_argument("--element", default="", help="door/window/roof/wall_exterior/floor/...")
    ap.add_argument("--keywords", default="")
    ap.add_argument("--tex", default="assets/textures")
    args = ap.parse_args()
    if args.list or not args.element:
        for p in available_prefixes(args.tex):
            meta = CATALOG.get(p)
            print(f"{p}: {meta if meta else '(sem metadados — palavras-chave do nome)'}")
        return
    print(f"elemento={args.element} keywords={args.keywords!r}")
    for prefix, score, meta in rank_textures(args.element, args.keywords, args.tex):
        print(f"  {score:3d}  {prefix}  {meta}")


if __name__ == "__main__":
    main()
