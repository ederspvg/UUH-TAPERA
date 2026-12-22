#!/usr/bin/env python3
"""
tools/gen_image_gemini.py — geracao de imagens via Google Gemini (Nano Banana) (UPD-088).

Le a chave com seguranca (nunca imprime): variavel de ambiente GEMINI_API_KEY,
senao .env na raiz do projeto, senao tools/asset_scout/.env.
Uso como CLI:
  python tools/gen_image_gemini.py --check-key
  python tools/gen_image_gemini.py --prompt "..." --out-dir assets/textures --name parede_tijolo --ext png
Uso como biblioteca:
  from gen_image_gemini import generate_image
  generate_image("prompt...", "assets/textures", "parede_tijolo", ext="png")

REGRA DO ESTUDIO: gerar textura/arte de asset so com permissao explicita do Mestre
por lote. Este programa NAO gera nada sozinho — so quando chamado com prompt.
"""
import argparse
import base64
import json
import os
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MODEL = "gemini-2.5-flash-image"  # Nano Banana (free tier)


def _read_env_value(path: str, key: str) -> str | None:
    try:
        with open(path, encoding="utf-8") as fp:
            for line in fp:
                s = line.strip()
                if s.startswith(key + "="):
                    return s[len(key) + 1:].strip().strip('"').strip("'") or None
    except OSError:
        return None
    return None


KEY_ALIASES = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENERATIVE_AI_API_KEY")


def load_gemini_key() -> str | None:
    """Ordem: env (GEMINI_API_KEY/GOOGLE_API_KEY/...) -> .env raiz -> tools/asset_scout/.env. Nunca loga o valor."""
    for name in KEY_ALIASES:
        env_v = os.environ.get(name)
        if env_v:
            return env_v
    for cand in (os.path.join(ROOT, ".env"), os.path.join(ROOT, "tools", "asset_scout", ".env")):
        for name in KEY_ALIASES:
            v = _read_env_value(cand, name)
            if v:
                return v
    return None


def key_present() -> bool:
    return load_gemini_key() is not None


def generate_image(prompt: str, out_dir: str, filename: str, ext: str = "png",
                   model: str = DEFAULT_MODEL, aspect_ratio: str | None = None,
                   ref_image: str | None = None) -> str:
    """Gera uma imagem e salva em out_dir/filename.ext. Retorna o caminho absoluto."""
    key = load_gemini_key()
    if not key:
        raise RuntimeError(
            "GEMINI_API_KEY nao encontrada (env, .env raiz ou tools/asset_scout/.env). "
            "O Mestre deve inserir a chave em um desses lugares (arquivos .env ja estao no .gitignore).")
    ext = ext.lower().lstrip(".")
    if ext not in ("png", "jpg", "jpeg"):
        raise ValueError(f"extensao nao suportada: {ext} (use png ou jpg)")
    gen_cfg: dict = {"responseModalities": ["IMAGE"]}
    if aspect_ratio:
        gen_cfg["imageConfig"] = {"aspectRatio": aspect_ratio}
    parts: list[dict] = [{"text": prompt}]
    if ref_image:
        # Imagem de referencia (estilo/composicao) enviada inline ao modelo
        mime = "image/png" if ref_image.lower().endswith(".png") else "image/jpeg"
        with open(ref_image, "rb") as fp:
            ref_b64 = base64.b64encode(fp.read()).decode("ascii")
        parts.append({"inlineData": {"mimeType": mime, "data": ref_b64}})
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": gen_cfg,
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        raise RuntimeError(f"Gemini HTTP {e.code} (modelo={model}): {detail}") from None
    data_b64 = None
    for cand in payload.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                data_b64 = inline["data"]
                break
        if data_b64:
            break
    if not data_b64:
        raise RuntimeError("resposta do Gemini sem imagem (candidates vazio ou so texto)")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{filename}.{ext}")
    with open(path, "wb") as fp:
        fp.write(base64.b64decode(data_b64))
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description="Gerar imagem via Gemini (com permissao do Mestre)")
    ap.add_argument("--check-key", action="store_true", help="so reporta se a chave existe (nunca o valor)")
    ap.add_argument("--prompt", type=str, default="")
    ap.add_argument("--out-dir", type=str, default=os.path.join("assets", "textures"))
    ap.add_argument("--name", type=str, default="gen_texture")
    ap.add_argument("--ext", type=str, default="png", choices=["png", "jpg", "jpeg"])
    ap.add_argument("--model", type=str, default=DEFAULT_MODEL)
    ap.add_argument("--aspect-ratio", type=str, default=None)
    ap.add_argument("--ref-image", type=str, default=None, help="imagem de referencia de estilo (opcional)")
    args = ap.parse_args()
    if args.check_key:
        found = key_present()
        print("[GEMINI KEY] presente=" + ("sim" if found else "nao") +
              " (procura env GEMINI_API_KEY, .env raiz, tools/asset_scout/.env; valor nunca exibido)")
        return
    if not args.prompt:
        ap.error("--prompt e obrigatorio (ou use --check-key)")
    out = generate_image(args.prompt, args.out_dir, args.name, ext=args.ext,
                         model=args.model, aspect_ratio=args.aspect_ratio, ref_image=args.ref_image)
    print(f"[GEMINI OK] salva em {out} ({os.path.getsize(out)} bytes, modelo={args.model})")


if __name__ == "__main__":
    main()
