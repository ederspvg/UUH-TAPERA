#!/usr/bin/env python3
"""Validador do catalogo de pecas de rua (1R.1, UPD-309).

Uso: python tools/validar_catalogo_pecas_rua.py [catalogo] [catalogo_gf1b]
Exit 0 = catalogo integro; exit 1 lista os problemas. Stdlib apenas.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_textures() -> set:
    found = set()
    base = os.path.join(ROOT, "assets", "textures")
    for dirpath, _dirs, files in os.walk(base):
        for f in files:
            found.add(f)
    return found


def main() -> int:
    cat_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools", "catalogo_pecas_rua.json")
    gf1b_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "tools", "catalogo_pecas.json")
    errors = []

    def err(msg):
        errors.append(msg)

    with open(cat_path, encoding="utf-8") as fh:
        cat = json.load(fh)
    with open(gf1b_path, encoding="utf-8") as fh:
        gf1b = json.load(fh)

    for key in ("meta", "materiais", "perfis_classe", "schemas"):
        if key not in cat:
            err(f"chave ausente no catalogo: {key}")

    textures = find_textures()

    # Materiais: arquivo real no repo + tile_m sao
    for mid, mat in cat.get("materiais", {}).items():
        fname = mat.get("arquivo_textura", "")
        cor = mat.get("cor_rgb")
        cor_ok = isinstance(cor, list) and len(cor) == 3 and all(isinstance(c, (int, float)) and 0.0 <= c <= 1.0 for c in cor)
        if not fname and not cor_ok:
            err(f"material {mid}: arquivo_textura vazio e sem cor_rgb valido (fallback branco proibido)")
        elif fname and fname not in textures:
            err(f"material {mid}: textura nao encontrada em assets/textures: {fname}")
        if not (isinstance(mat.get("tile_m"), (int, float)) and mat["tile_m"] > 0):
            err(f"material {mid}: tile_m invalido")

    # Perfis por classe: soma das bandas (meia-secao x2) = largura total
    classes = cat.get("meta", {}).get("classes_via", [])
    for cls in classes:
        prof = cat.get("perfis_classe", {}).get(cls)
        if prof is None:
            err(f"perfil ausente para a classe {cls}")
            continue
        half = sum(b["largura_m"] for b in prof["bandas_meia_secao"])
        if abs(half * 2.0 - float(prof["total_m"])) > 0.02:
            err(f"classe {cls}: bandas somam {half * 2:.2f} m != total {prof['total_m']} m")
        for b in prof["bandas_meia_secao"]:
            if b.get("material_id") not in cat.get("materiais", {}):
                err(f"classe {cls} banda {b.get('banda')}: material_id nao catalogado: {b.get('material_id')}")
            dz = b.get("dz_m")
            if not (isinstance(dz, (int, float)) or dz == "plataforma"):
                err(f"classe {cls} banda {b.get('banda')}: dz_m invalido: {dz!r}")

    # Schemas: ids unicos, familias/formas, geometria, colisao, orcamento
    schemas = cat.get("schemas", [])
    ids = [s.get("id") for s in schemas]
    if len(ids) != len(set(ids)):
        err("ids de schema duplicados")
    familias = {s.get("familia") for s in schemas}
    for fam in ("rua", "ponte", "muro_arrimo", "plataforma", "escada"):
        if fam not in familias:
            err(f"familia ausente: {fam}")
    formas_rua = {s.get("forma") for s in schemas if s.get("familia") == "rua"}
    for forma in ("reta", "curva", "juncao", "canto"):
        if forma not in formas_rua:
            err(f"forma de rua ausente: {forma}")
    gf1b_circ = {c.get("id") for c in gf1b.get("circulacao", [])}
    for s in schemas:
        sid = s.get("id", "?")
        geo = s.get("geometria", {})
        if geo.get("tipo") not in ("perfil_extrudado", "referencia_catalogo", "composicao_modular"):
            err(f"{sid}: geometria.tipo invalido: {geo.get('tipo')!r}")
        if geo.get("tipo") == "perfil_extrudado" and s.get("familia") == "rua":
            if not str(geo.get("perfil_ref", "")).startswith("perfis_classe."):
                err(f"{sid}: perfil_ref deve apontar para perfis_classe.<classe>")
            cv = s.get("parametros", {}).get("classes_via", [])
            for cls in classes:
                if cls not in cv:
                    err(f"{sid}: classes_via nao cobre {cls}")
        if geo.get("tipo") == "referencia_catalogo":
            for ref_id in geo.get("ids", []):
                if ref_id not in gf1b_circ:
                    err(f"{sid}: id nao existe em catalogo_pecas.json/circulacao: {ref_id}")
        if not s.get("colisao", {}).get("regra"):
            err(f"{sid}: colisao.regra ausente")
        orc = s.get("orcamento_tris", {})
        if not any(isinstance(v, (int, float)) and v > 0 for v in orc.values()):
            err(f"{sid}: orcamento_tris ausente ou zerado")

    # Primitivas deformadas: funcao do builder existe quando status=disponivel
    for p in cat.get("primitivas_deformadas", []):
        bfile = os.path.join(ROOT, p.get("builder_arquivo", ""))
        if not os.path.isfile(bfile):
            err(f"primitiva {p.get('id')}: builder nao encontrado: {p.get('builder_arquivo')}")
            continue
        if p.get("status") == "disponivel":
            fn = p.get("builder_funcao", "").split()[0]
            with open(bfile, encoding="utf-8") as fh:
                if f"def {fn}" not in fh.read():
                    err(f"primitiva {p.get('id')}: funcao {fn} nao esta em {p.get('builder_arquivo')}")

    # Pecas hero de referencia: campos minimos
    for h in cat.get("pecas_heroi_referencia", []):
        for campo in ("id", "colisao", "uso", "dimensoes_totais_m"):
            if not h.get(campo):
                err(f"heroi {h.get('id', '?')}: campo ausente: {campo}")

    if errors:
        print(f"CATALOGO REPROVADO ({len(errors)} problemas):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(
        f"CATALOGO OK: {len(cat['materiais'])} materiais, "
        f"{len(cat['perfis_classe'])} classes, {len(schemas)} schemas, "
        f"{len(cat.get('primitivas_deformadas', []))} primitivas deformadas, "
        f"{len(cat.get('pecas_heroi_referencia', []))} pecas hero de referencia."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
