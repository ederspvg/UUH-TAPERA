#!/usr/bin/env python3
"""
GOBLIN-SCENE-3D — CLI local (padrao MECHA: CLI e o caminho; MCP opcional por maquina, v2).

Comandos:
    validate <schema.json>                 valida (critico/warning) e sai 0/1
    index                                  reconstroi a biblioteca SQLite dos schemas/
    search <termo> | list                  busca na biblioteca (sem tokens)
    build <schema.json> <saida.glb> [--render png]   builder deterministico (Blender headless)
    prompt "<especificacao da peca>"        imprime o prompt p/ Gemini (o Mestre cola na mao)
    generate "<especificacao>"              chama o Gemini (sua chave, via load_gemini_key —
                                            nunca imprime) -> salva em schemas-scene-models/ + valida + indexa.
                                            Sem chave: erro explicito (o CG999 gera o schema na mao).

Uso: python tools/goblin_scene_3d/cli.py <cmd> ...
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, TOOLS)

from schema import summarize, validate_modelo  # noqa: E402


def cmd_validate(a):
    data = json.load(open(a.alvo, encoding="utf-8"))
    issues = validate_modelo(data)
    crit, warn = summarize(issues)
    for i in issues:
        print(f"[{i['severity'].upper()}] {i['code']} {i['pieceIds']}: {i['message']} -> {i['suggestion']}")
    print(f"[validate] {data.get('modelo_id', '?')}: crit={crit} warn={warn} pecas={len(data.get('pecas', []))}")
    return 1 if crit else 0


def cmd_index(_a):
    import library
    n = library.index_db()
    print(f"[index] {n} schemas na biblioteca ({library.DB})")
    return 0


def cmd_search_list(a):
    import library
    rows = library.search(a.termo or "") if a.cmd == "search" else library.list_all()
    for r in rows:
        print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]} pecas | {r[4]}")
    print(f"[lib] {len(rows)} encontrado(s)")
    return 0


def _prep1024(srcdir, tag):
    """<=1024; opaco RGB vira JPEG q85 (GLB leve), alpha/normal ficam PNG."""
    from PIL import Image
    dst = os.path.abspath(os.path.join(TOOLS, "..", "temp_assets", "goblin_scene_3d", f"resized_{tag}"))
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(srcdir):
        if not f.lower().endswith(".png"):
            continue
        im = Image.open(os.path.join(srcdir, f))
        if max(im.size) > 1024:
            im.thumbnail((1024, 1024))
        base = os.path.splitext(f)[0]
        if im.mode in ("RGBA", "LA") or base.endswith("_normal"):
            im.save(os.path.join(dst, f))
        else:
            im.convert("RGB").save(os.path.join(dst, base + ".jpg"), quality=85)
    return dst


def cmd_build(a):
    blender = os.environ.get("BLENDER_EXE", "blender")
    cmd = [blender, "-b", "--python", os.path.join(HERE, "build_glb.py"), "--", a.schema, a.saida]
    if a.render:
        cmd += ["--render", a.render]
    if a.textures:
        cmd += ["--textures", _prep1024(a.textures, "texturas")]
    if a.decals:
        cmd += ["--decals", _prep1024(a.decals, "decals")]
    if getattr(a, "lod", False):
        cmd += ["--lod"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    for line in (r.stdout or "").splitlines():
        if "[build]" in line or "Error" in line or "Traceback" in line:
            print(line)
    falhou = (r.returncode != 0 or not os.path.exists(a.saida)
              or (a.render and not os.path.exists(a.render))
              or "Traceback" in (r.stdout or "") or "Traceback" in (r.stderr or ""))
    if falhou:
        print((r.stderr or "")[-1500:])
        print((r.stdout or "")[-1500:])
        return 1
    return 0


PROMPT_TEMPLATE = """Voce e um arquiteto, engenheiro e designer de objetos 3D de jogo. Gere UM modelo de cena 3D como JSON no schema "scene-model-3D" abaixo descrito, com nivel de detalhe real (nada de cubo generico: desmembre o objeto em PECAS reais — ex.: cama = pernas, estrado, cabiceira, colchao, travesseiros, coberta; pneu = borracha, aro, calota, 5 parafusos, eixo).

REGRAS:
- Unidades em METROS. Origem no centro do modelo no piso (y=0). Y para cima, Z profundidade (frente em +Z, ex.: cabiceira em -Z).
- posicao_m = CENTRO da peca; dimensoes_m = [largura_x, altura_y, profundidade_z] reais de mercado brasileiro (cama casal 1,58x2,03; porta 0,82x2,10; pneu aro 15 ~0,65 de diametro).
- Cada peca: id unico, tipo_primitiva (box|cylinder|cone|sphere|arch|extrude|torus|plane|lathe|prism), funcao (estrutural|interior|articulada|vidro|emissivo|ornamento|acessorio), material_id declarado, articulacao (fixa, ou rotacao_dobradica/deslizante/roda com eixo e limites).
- GUIA-DE-ENCAIXE: onde uma peca encosta/embute em outra, inclua "encaixe": {alvo_id (peca real), face (topo|base|frente|tras|esquerda|direita|interno_esq|interno_dir|interno_frente|interno_tras|centro), offset_m [dx,dy,dz], modo (encostar|embutir|centralizar), orientar_frente opcional}.
- Materiais: id, nome, cor_base_hex, roughness, metalness, emissive_hex/emissive_strength (neon = emissivo forte), padrao_procedural (wood|fabric|glass|metal_rusted|rubber|concrete|plaster|asphalt|metal_painted|metal_clean|military_olive|stone_medieval), weathering 0..1. Estetica: suburbio brasileiro pobre/abandonado, materiais gastos — nada de marca/texto real.
- Opcional: decals (alvo_peca_id real, tipo logo|pintura|pichacao|emblema|numeracao|placa, texto ficticio, posicao/rotacao/escala locais).
- dimensoes_totais_m deve bater com a soma das pecas; fluxo_e_level_design com entradas/saidas e colisao_sugerida (box|convex|trimesh); instrucoes_agentes curtas.
- Responda SOMENTE com o JSON valido (sem markdown, sem comentarios).

ESPECIFICACAO DO MODELO: {spec}
"""


def _prompt(spec):
    return PROMPT_TEMPLATE.replace("{spec}", spec)


def cmd_prompt(a):
    print(_prompt(a.spec))
    return 0


def cmd_generate(a):
    try:
        from gen_image_gemini import load_gemini_key
        key = load_gemini_key()
    except Exception as e:
        print(f"[generate] ERRO: nao consegui ler a chave ({e}). Use 'prompt' e gere fora, ou peca o schema ao CG999.")
        return 1
    if not key:
        print("[generate] ERRO: GEMINI_API_KEY ausente (env ou tools/asset_scout/.env) — nada gerado. "
              "Use 'prompt' p/ colar manualmente ou peca o schema ao CG999 (economico).")
        return 1
    import urllib.request
    model = os.environ.get("GEMINI_TEXT_MODEL", "").strip() or "gemini-3.5-flash"
    body = json.dumps({
        "contents": [{"parts": [{"text": _prompt(a.spec)}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        texto = payload["candidates"][0]["content"]["parts"][0]["text"]
        data = json.loads(texto)
    except Exception as e:
        print(f"[generate] ERRO na chamada/resposta do Gemini: {type(e).__name__}: {e}")
        return 1
    issues = validate_modelo(data)
    crit, warn = summarize(issues)
    pasta = os.path.join(HERE, "schemas-scene-models")
    os.makedirs(pasta, exist_ok=True)
    saida = os.path.join(pasta, f"{data.get('modelo_id', 'modelo_sem_id')}.json")
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[generate] salvo: {saida} | crit={crit} warn={warn} pecas={len(data.get('pecas', []))}")
    for i in issues:
        print(f"[{i['severity'].upper()}] {i['code']}: {i['message']}")
    import library
    library.index_db()
    return 1 if crit else 0


def main():
    ap = argparse.ArgumentParser(prog="goblin_scene_3d")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("validate"); p.add_argument("alvo"); p.set_defaults(f=cmd_validate)
    p = sub.add_parser("index"); p.set_defaults(f=cmd_index)
    p = sub.add_parser("search"); p.add_argument("termo"); p.set_defaults(f=cmd_search_list)
    p = sub.add_parser("list"); p.set_defaults(f=cmd_search_list)
    p = sub.add_parser("build"); p.add_argument("schema"); p.add_argument("saida")
    p.add_argument("--render"); p.add_argument("--textures"); p.add_argument("--decals"); p.add_argument("--lod", action="store_true")
    p.set_defaults(f=cmd_build)
    p = sub.add_parser("prompt"); p.add_argument("spec"); p.set_defaults(f=cmd_prompt)
    p = sub.add_parser("generate"); p.add_argument("spec"); p.set_defaults(f=cmd_generate)
    a = ap.parse_args()
    sys.exit(a.f(a))


if __name__ == "__main__":
    main()
