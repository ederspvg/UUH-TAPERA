#!/usr/bin/env python3
"""
tools/goblin_prompt_architect.py — GoblinPromptArchitect (UPD-092, F2).

Le um prompt (livre, de preset, com imagem de planta/mood opcionais) e gera um
planta-baixa.json validado para o GoblinConstructor, usando a chave Gemini do
Mestre (leitura segura via gen_image_gemini.load_gemini_key — nunca imprime).

Exemplos:
  python tools/goblin_prompt_architect.py --preset casa_periferia_2pav \
      --building-id sobrado_tijolo_01 --width 10 --depth 12 --floors 2
  python tools/goblin_prompt_architect.py --prompt-file nota.txt \
      --floorplan-img planta.png --building-id custom_01
  python tools/goblin_prompt_architect.py --from-fixture data/buildings/casa_br_terrea.planta.json
  python tools/goblin_prompt_architect.py --validate data/buildings/x.planta.json

Saidas: <out>.planta.json (validado) + <out>.planta.svg (preview p/ aprovacao).
Se a validacao falhar apos as rodadas de feedback: grava <out>.candidato.json
e <out>.erros.json e sai com codigo 2 (nenhum GLB e gerado a partir daqui).
Modelo: env GEMINI_TEXT_MODEL ou padrao gemini-3.5-flash (configuravel).
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_image_gemini import load_gemini_key  # noqa: E402
from goblin_schema import ASSET_TYPES, FLOOR_MATERIALS, validate_and_normalize  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_MODEL = os.environ.get("GEMINI_TEXT_MODEL", "").strip() or "gemini-3.5-flash"

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "schema_version": {"type": "integer"},
        "building_id": {"type": "string"},
        "title": {"type": "string"},
        "seed": {"type": "integer"},
        "entrance_room_id": {"type": "string"},
        "features": {"type": "array", "items": {"type": "string",
            "enum": ["caixa_dagua", "antena", "toldo_porta", "ac_externo", "grades_janelas"]}},
        "roof": {"type": "object", "properties": {
            "type": {"type": "string", "enum": ["laje", "duas_aguas", "piramide", "sotao", "misto"]},
            "material": {"type": "string", "enum": ["barro", "fibrocimento", "zinco", "concreto", "metalico"]},
            "end_wall_material": {"type": "string", "enum": ["concrete", "brick", "wood", "metal", "plaster", "tile"]},
            "height": {"type": "number"}, "parapet_height": {"type": "number"}},
            "required": ["type", "material", "end_wall_material", "height"]},
        "stairs": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string"}, "from_level": {"type": "integer"}, "to_level": {"type": "integer"},
            "x": {"type": "number"}, "z": {"type": "number"}, "width": {"type": "number"},
            "length": {"type": "number"}, "dir": {"type": "string", "enum": ["north", "south", "east", "west"]}},
            "required": ["id", "from_level", "to_level", "x", "z", "width", "length", "dir"]}},
        "floors": {"type": "array", "items": {"type": "object", "properties": {
            "level": {"type": "integer"}, "name": {"type": "string"}, "ceiling_height": {"type": "number"},
            "rooms": {"type": "array", "items": {"type": "object", "properties": {
                "id": {"type": "string"}, "label": {"type": "string"}, "type": {"type": "string"},
                "rect": {"type": "object", "properties": {"x": {"type": "number"}, "z": {"type": "number"},
                           "w": {"type": "number"}, "d": {"type": "number"}}, "required": ["x", "z", "w", "d"]},
                "floor_material": {"type": "string", "enum": list(FLOOR_MATERIALS)}},
                "required": ["id", "label", "type", "rect", "floor_material"]}},
            "walls": {"type": "array", "items": {"type": "object", "properties": {
                "id": {"type": "string"}, "label": {"type": "string"},
                "x1": {"type": "number"}, "z1": {"type": "number"}, "x2": {"type": "number"}, "z2": {"type": "number"},
                "thickness": {"type": "number"},
                "material": {"type": "string", "enum": ["concrete", "brick", "wood", "metal", "plaster", "tile"]},
                "openings": {"type": "array", "items": {"type": "object", "properties": {
                    "type": {"type": "string", "enum": ["door", "window", "gate", "shutter"]},
                    "offset_m": {"type": "number"}, "width": {"type": "number"}, "height": {"type": "number"},
                    "sill": {"type": "number"}, "style": {"type": "string"}, "main": {"type": "boolean"}},
                    "required": ["type", "offset_m", "width", "height", "sill"]}}},
                "required": ["id", "x1", "z1", "x2", "z2", "thickness", "material", "openings"]}},
            "assets": {"type": "array", "items": {"type": "object", "properties": {
                "type": {"type": "string", "enum": list(ASSET_TYPES)},
                "room": {"type": "string"}, "x": {"type": "number"}, "z": {"type": "number"},
                "rot_y": {"type": "number"}, "scale": {"type": "number"}},
                "required": ["type", "room", "x", "z"]}}},
            "required": ["level", "name", "ceiling_height", "rooms", "walls", "assets"]}},
    },
    "required": ["schema_version", "building_id", "title", "seed", "features", "roof", "stairs", "floors"],
}


def slugify(text, fallback="custom_building"):
    s = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    s = re.sub(r"_+", "_", s)
    if not s:
        return fallback
    if s[0].isdigit():
        s = "b_" + s
    return s[:48].rstrip("_") or fallback


def read_image_part(path):
    mime = mimetypes.guess_type(path)[0] or "image/png"
    if mime not in ("image/png", "image/jpeg", "image/webp"):
        raise ValueError(f"imagem nao suportada ({mime}): {path}")
    with open(path, "rb") as fp:
        return {"inlineData": {"mimeType": mime, "data": base64.b64encode(fp.read()).decode("ascii")}}


def call_gemini(model, system_text, user_text, image_parts, key):
    parts = [{"text": user_text}] + list(image_parts)
    body = {
        "systemInstruction": {"parts": [{"text": system_text}]},
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "temperature": 0.35,
            "maxOutputTokens": 16384,
            "responseMimeType": "application/json",
            "responseSchema": RESPONSE_SCHEMA,
        },
    }
    req = urllib.request.Request(
        f"{API_BASE}/{model}:generateContent",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    payload = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:600]
            if e.code in (429, 503) and attempt < 2:
                wait = 20 * (attempt + 1)
                print(f"[ARQUITETO] HTTP {e.code} (demanda/cota) — aguardando {wait}s e tentando de novo (tentativa {attempt + 2}/3)")
                time.sleep(wait)
                continue
            raise RuntimeError(f"Gemini HTTP {e.code} (modelo={model}): {detail}") from None
    if payload is None:
        raise RuntimeError("Gemini sem resposta apos retries")
    texts = []
    for cand in payload.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if isinstance(part.get("text"), str):
                texts.append(part["text"])
    raw = "".join(texts).strip()
    if not raw:
        raise RuntimeError("Gemini retornou resposta vazia")
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw)
    return json.loads(raw)


# ------------------------------------------------------------------- SVG
ROOM_COLORS = {
    "quarto": "#3a4a6b", "sala": "#5b4a3a", "cozinha": "#4a5b3a", "banheiro": "#2a5b66",
    "corredor": "#555b66", "escada": "#6b3a4a", "varanda": "#4a6b4a", "salao": "#5b3a4a",
    "estacionamento": "#3d3d3d", "deposito": "#4a4033", "escritorio": "#3a3a5b",
    "servico": "#55503a", "default": "#444b57",
}


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_svg(data):
    floors = sorted(data["floors"], key=lambda f: int(f["level"]))
    panel_w, panel_h, gap = 860, 520, 24
    width = panel_w
    height = len(floors) * (panel_h + gap) + 48
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
           '<rect width="100%" height="100%" fill="#0b0f16"/>',
           f'<text x="20" y="28" fill="#e8b34a" font-family="monospace" font-size="15" font-weight="bold">'
           f'{_esc(data.get("building_id", ""))} — {_esc(data.get("title", ""))}</text>']
    y0 = 44
    for f in floors:
        rooms = f.get("rooms") or []
        walls = f.get("walls") or []
        xs = [r["rect"]["x"] for r in rooms] + [r["rect"]["x"] + r["rect"]["w"] for r in rooms]
        zs = [r["rect"]["z"] for r in rooms] + [r["rect"]["z"] + r["rect"]["d"] for r in rooms]
        if xs:
            x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
        else:
            x0, x1, z0, z1 = -5, 5, -5, 5
        span_x = max(1.0, x1 - x0)
        span_z = max(1.0, z1 - z0)
        scale = min((panel_w - 60) / span_x, (panel_h - 90) / span_z)
        ox = 30 - x0 * scale
        oy = y0 + 34 - z0 * scale

        def px(x):
            return ox + x * scale

        def pz(z):
            return oy + z * scale

        out.append(f'<text x="20" y="{y0 + 20}" fill="#9fc3e8" font-family="monospace" font-size="13">'
                   f'Nível {f.get("level")} — {_esc(f.get("name", ""))} · pé-direito {f.get("ceiling_height")} m · '
                   f'{span_x:.1f}×{span_z:.1f} m</text>')
        for r in rooms:
            rect = r["rect"]
            fill = ROOM_COLORS.get(str(r.get("type", "")).lower(), ROOM_COLORS["default"])
            out.append(f'<rect x="{px(rect["x"]):.1f}" y="{pz(rect["z"]):.1f}" width="{rect["w"] * scale:.1f}" '
                       f'height="{rect["d"] * scale:.1f}" fill="{fill}" fill-opacity="0.55" stroke="#8aa8cc" stroke-width="1"/>')
            out.append(f'<text x="{px(rect["x"]) + 5:.1f}" y="{pz(rect["z"]) + 16:.1f}" fill="#dfe9f5" '
                       f'font-family="monospace" font-size="11">{_esc(r.get("label", r.get("id", "")))}</text>')
        for wseg in walls:
            out.append(f'<line x1="{px(wseg["x1"]):.1f}" y1="{pz(wseg["z1"]):.1f}" x2="{px(wseg["x2"]):.1f}" '
                       f'y2="{pz(wseg["z2"]):.1f}" stroke="#e8e2d0" stroke-width="3"/>')
            import math as _m
            L = _m.hypot(wseg["x2"] - wseg["x1"], wseg["z2"] - wseg["z1"]) or 1.0
            ux, uz = (wseg["x2"] - wseg["x1"]) / L, (wseg["z2"] - wseg["z1"]) / L
            for op in wseg.get("openings") or []:
                cx = wseg["x1"] + ux * float(op.get("offset_m", 0))
                cz = wseg["z1"] + uz * float(op.get("offset_m", 0))
                half = float(op.get("width", 1.0)) / 2
                color = "#ffd34a" if op.get("type") == "door" else "#4ad2ff" if op.get("type") == "window" else "#ff8a4a"
                out.append(f'<line x1="{px(cx - ux * half):.1f}" y1="{pz(cz - uz * half):.1f}" '
                           f'x2="{px(cx + ux * half):.1f}" y2="{pz(cz + uz * half):.1f}" stroke="{color}" stroke-width="5"/>')
                if op.get("main"):
                    out.append(f'<circle cx="{px(cx):.1f}" cy="{pz(cz):.1f}" r="6" fill="#ffd34a"/>')
        for st in data.get("stairs") or []:
            if int(st.get("from_level", 0)) != int(f["level"]) and int(st.get("to_level", 0)) != int(f["level"]):
                continue
            out.append(f'<rect x="{px(st["x"] - 0.5):.1f}" y="{pz(st["z"] - 0.5):.1f}" width="8" height="8" fill="#ff4a7a"/>')
            out.append(f'<text x="{px(st["x"]) + 10:.1f}" y="{pz(st["z"]) + 4:.1f}" fill="#ff8fb0" '
                       f'font-family="monospace" font-size="11">escada {_esc(st.get("id", ""))} → L{st.get("to_level")}</text>')
        for a in f.get("assets") or []:
            if a.get("x") is None:
                continue
            out.append(f'<circle cx="{px(float(a["x"])):.1f}" cy="{pz(float(a["z"])):.1f}" r="4" fill="#7ae08a"/>')
        y0 += panel_h + gap
    out.append("</svg>")
    return "\n".join(out)


def write_outputs(data, out_base):
    os.makedirs(os.path.dirname(os.path.abspath(out_base)), exist_ok=True)
    json_path = out_base + ".planta.json"
    svg_path = out_base + ".planta.svg"
    with open(json_path, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2, ensure_ascii=False)
    with open(svg_path, "w", encoding="utf-8") as fp:
        fp.write(build_svg(data))
    return json_path, svg_path


def report(data, errors, warnings, tag):
    nf = len(data.get("floors") or [])
    nr = sum(len(f.get("rooms") or []) for f in data.get("floors") or [])
    nw = sum(len(f.get("walls") or []) for f in data.get("floors") or [])
    print(f"[{tag}] building_id={data.get('building_id')} niveis={nf} salas={nr} paredes={nw} "
          f"telhado={data.get('roof', {}).get('type')} escadas={len(data.get('stairs') or [])}")
    for w in warnings:
        print(f"[{tag} WARN] {w}")
    for e in errors:
        print(f"[{tag} ERRO] {e}")


def main():
    ap = argparse.ArgumentParser(description="GoblinPromptArchitect: prompt -> planta-baixa.json validado")
    ap.add_argument("--prompt", default="", help="instrucao livre do diretor")
    ap.add_argument("--preset", default="", help="preset em tools/prompts/<nome>.txt")
    ap.add_argument("--prompt-file", default="")
    ap.add_argument("--building-id", default="")
    ap.add_argument("--width", type=float, default=0.0)
    ap.add_argument("--depth", type=float, default=0.0)
    ap.add_argument("--floors", type=int, default=0)
    ap.add_argument("--basement", action="store_true")
    ap.add_argument("--floorplan-img", default="", help="imagem de planta baixa (Slot A)")
    ap.add_argument("--mood-img", default="", help="imagem de referencia/mood (Slot B)")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--out-dir", default="data/buildings")
    ap.add_argument("--feedback-rounds", type=int, default=1)
    ap.add_argument("--from-fixture", default="", help="offline: valida/normaliza um JSON existente (sem Gemini)")
    ap.add_argument("--validate", default="", help="offline: valida um JSON e sai (codigo 2 se houver erros)")
    args = ap.parse_args()

    if args.validate:
        with open(args.validate, encoding="utf-8") as fp:
            data, errors, warnings = validate_and_normalize(json.load(fp))
        report(data, errors, warnings, "ARQUITETO VALIDATE")
        raise SystemExit(2 if errors else 0)

    if args.from_fixture:
        with open(args.from_fixture, encoding="utf-8") as fp:
            data, errors, warnings = validate_and_normalize(json.load(fp))
        report(data, errors, warnings, "ARQUITETO FIXTURE")
        if errors:
            raise SystemExit(2)
        out_base = os.path.join(args.out_dir, data["building_id"])
        jp, sp = write_outputs(data, out_base)
        print(f"[ARQUITETO OK] json={jp} svg={sp}")
        return

    prompt_parts = []
    if args.preset:
        preset_path = os.path.join(ROOT, "tools", "prompts", f"{slugify(args.preset, '')}.txt") if args.preset else ""
        if not os.path.exists(preset_path):
            preset_path = os.path.join(ROOT, "tools", "prompts", f"{args.preset}.txt")
        with open(preset_path, encoding="utf-8") as fp:
            prompt_parts.append(fp.read().strip())
    if args.prompt_file:
        with open(args.prompt_file, encoding="utf-8") as fp:
            prompt_parts.append(fp.read().strip())
    if args.prompt.strip():
        prompt_parts.append(args.prompt.strip())
    if not prompt_parts:
        ap.error("informe --preset, --prompt-file ou --prompt")
    constraints = []
    if args.width > 0:
        constraints.append(f"Largura maxima do predio: {args.width:g} m em x.")
    if args.depth > 0:
        constraints.append(f"Profundidade maxima: {args.depth:g} m em z.")
    if args.floors > 0:
        constraints.append(f"Andares acima do terreo (incluindo terreo): {args.floors}.")
    if args.basement:
        constraints.append("Inclua um subsolo no nivel -1 acessivel por escada declarada.")
    if constraints:
        prompt_parts.append("Restricoes dimensionais: " + " ".join(constraints))
    user_text = "\n\n".join(prompt_parts)

    with open(os.path.join(ROOT, "tools", "prompts", "arquiteto_sistema.txt"), encoding="utf-8") as fp:
        system_text = fp.read()

    images = []
    if args.floorplan_img:
        images.append(read_image_part(args.floorplan_img))
        user_text += "\n\nA imagem anexada e a planta baixa de referencia: extraia paredes, portas, janelas, zonas e ancoras fiéis, escalando para as dimensoes pedidas."
    if args.mood_img:
        images.append(read_image_part(args.mood_img))
        user_text += "\n\nA segunda imagem e referencia de mood/materiais: derive paleta e desgaste dela."

    key = load_gemini_key()
    if not key:
        print("[ARQUITETO ERRO] GEMINI_API_KEY ausente (env ou .env) — nada gerado.")
        raise SystemExit(2)

    data = None
    errors = ["sem tentativa"]
    warnings = []
    for attempt in range(args.feedback_rounds + 1):
        text = user_text
        if attempt > 0:
            text += ("\n\nA geracao anterior foi rejeitada pela validacao do construtor. "
                     "Corrija TODOS os erros abaixo mantendo a intencao do projeto:\n- " + "\n- ".join(errors))
        try:
            raw = call_gemini(args.model, system_text, text, images, key)
        except RuntimeError as e:
            print(f"[ARQUITETO ERRO] {e}")
            errors = [str(e)]
            break
        if args.building_id:
            raw["building_id"] = slugify(args.building_id)
        elif raw.get("building_id"):
            raw["building_id"] = slugify(str(raw["building_id"]))
        raw.setdefault("schema_version", 1)
        data, errors, warnings = validate_and_normalize(raw)
        report(data, errors, warnings, f"ARQUITETO try{attempt}")
        if not errors:
            break
    if errors:
        bid = slugify(args.building_id or (data or {}).get("building_id", ""))
        cand = os.path.join(args.out_dir, f"{bid}.candidato.json")
        os.makedirs(args.out_dir, exist_ok=True)
        with open(cand, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=2, ensure_ascii=False)
        with open(os.path.join(args.out_dir, f"{bid}.erros.json"), "w", encoding="utf-8") as fp:
            json.dump({"errors": errors, "warnings": warnings}, fp, indent=2, ensure_ascii=False)
        print(f"[ARQUITETO FAIL] candidato={cand} (nenhum GLB sera gerado a partir dele)")
        raise SystemExit(2)
    out_base = os.path.join(args.out_dir, data["building_id"])
    jp, sp = write_outputs(data, out_base)
    print(f"[ARQUITETO OK] modelo={args.model} json={jp} svg={sp}")
    print("[ARQUITETO] Revise o SVG e aprove antes de rodar o GoblinConstructor.")


if __name__ == "__main__":
    main()
