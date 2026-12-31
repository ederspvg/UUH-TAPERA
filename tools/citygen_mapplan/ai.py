"""Preenchimento de parametros por IA generativa (local ou web).

Provedores (chaves sempre via variavel de ambiente, nunca no form):
- local (Ollama): CITYGEN_OLLAMA_URL (padrao http://localhost:11434)
- openai (compativel OpenAI): CITYGEN_OPENAI_KEY, CITYGEN_OPENAI_BASE
- gemini: CITYGEN_GEMINI_KEY
A IA devolve SOMENTE um JSON com as chaves liberadas (schema.AI_KEYS);
o servidor valida/clampa tudo contra o schema antes de aplicar.
"""
import json
import os
import re
import urllib.request

from . import schema as _schema

PRESETS = {
    "local": ["llama3.1:8b", "qwen2.5-coder:7b", "qwen2.5:14b", "mistral:7b",
              "phi4:14b"],
    "openai": ["gpt-4o-mini", "gpt-4o", "gpt-5-mini"],
    "gemini": ["gemini-2.5-flash", "gemini-2.5-pro"],
}

SYSTEM = (
    "Voce configura um gerador procedural de cidades (CityGenMapPlan). "
    "A partir da descricao do usuario, devolva SOMENTE um objeto JSON "
    "(sem texto antes/depois, sem markdown) com subconjunto destas "
    "chaves, usando os padroes enviados como referencia:\n"
    + "\n".join(
        f"- {f[0]} ({f[3]}, padrao {f[4]!r}, "
        f"{f[5]}..{f[6] if f[6] is not None else 'livre'}): {f[7]}"
        for f in _schema.FIELDS if f[8] and f[0] != "descricao")
    + "\nnome_cidade: nome curto e evocativo da cidade (sem acento). "
      "hidro_forca: 0 deserto arido ... 35 temperado com rios ... "
      "100 diluvio. Inclua apenas chaves que a descricao justifique."
)


def _http_json(url, payload=None, headers=None, timeout=180):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def list_models(provider):
    """Modelos indicados; no local, tenta listar os instalados no Ollama."""
    if provider == "local":
        base = os.environ.get("CITYGEN_OLLAMA_URL", "http://localhost:11434")
        try:
            d = _http_json(base.rstrip("/") + "/api/tags", timeout=5)
            names = [m.get("name") for m in d.get("models", []) if m.get("name")]
            return names or list(PRESETS["local"])
        except Exception:
            return list(PRESETS["local"])
    return list(PRESETS.get(provider, []))


def _extract_json(text):
    text = re.sub(r"```(?:json)?|```", "", text or "").strip()
    i, j = text.find("{"), text.rfind("}")
    if i < 0 or j <= i:
        raise ValueError("IA nao devolveu JSON")
    return json.loads(text[i:j + 1])


def fill(provider, model, descricao, atuais):
    """Devolve (parcial_validado, avisos)."""
    if not (descricao or "").strip():
        raise ValueError("descricao vazia")
    user = (f"Parametros atuais (padroes de referencia): "
            f"{json.dumps({k: atuais.get(k) for k in _schema.AI_KEYS}, ensure_ascii=False)}\n"
            f"Descricao da cidade desejada:\n{descricao}")
    if provider == "local":
        base = os.environ.get("CITYGEN_OLLAMA_URL", "http://localhost:11434")
        d = _http_json(base.rstrip("/") + "/api/chat", {
            "model": model or PRESETS["local"][0],
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}],
            "stream": False, "format": "json",
            "options": {"temperature": 0.4},
        })
        text = d.get("message", {}).get("content", "")
    elif provider == "openai":
        key = os.environ.get("CITYGEN_OPENAI_KEY", "")
        if not key:
            raise ValueError("defina CITYGEN_OPENAI_KEY no ambiente do servidor")
        base = os.environ.get("CITYGEN_OPENAI_BASE",
                              "https://api.openai.com/v1").rstrip("/")
        d = _http_json(base + "/chat/completions", {
            "model": model or PRESETS["openai"][0],
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": user}],
            "response_format": {"type": "json_object"},
            "temperature": 0.4,
        }, headers={"Authorization": f"Bearer {key}"})
        text = d["choices"][0]["message"]["content"]
    elif provider == "gemini":
        key = os.environ.get("CITYGEN_GEMINI_KEY", "")
        if not key:
            raise ValueError("defina CITYGEN_GEMINI_KEY no ambiente do servidor")
        model = model or PRESETS["gemini"][0]
        d = _http_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={key}", {
                "system_instruction": {"parts": [{"text": SYSTEM}]},
                "contents": [{"parts": [{"text": user}]}],
                "generationConfig": {"responseMimeType": "application/json",
                                     "temperature": 0.4},
            })
        text = d["candidates"][0]["content"]["parts"][0]["text"]
    else:
        raise ValueError(f"provedor desconhecido: {provider}")
    bruto = _extract_json(text)
    parcial, avisos = {}, []
    by_key = {f[0]: f for f in _schema.FIELDS}
    for k, v in (bruto or {}).items():
        if k not in by_key or k not in _schema.AI_KEYS:
            avisos.append(f"chave ignorada: {k}")
            continue
        parcial[k] = _schema.coerce(by_key[k], v)
        if k == "nome_cidade":
            parcial[k] = str(v).strip()[:60] or atuais.get(k, "cidade")
    if "nome_cidade" not in parcial:
        parcial["nome_cidade"] = atuais.get("nome_cidade", "cidade")
    return parcial, avisos
