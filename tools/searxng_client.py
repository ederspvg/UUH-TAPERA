#!/usr/bin/env python3
"""
tools/searxng_client.py — busca web local via SearXNG (Docker) p/ todo o projeto.

Uso como biblioteca:
    from searxng_client import search_clean, fetch_text, is_healthy
    itens = search_clean("arvores da mata atlantica", max_results=5)
    texto = fetch_text(itens[0]["url"], max_chars=4000)

Uso como CLI (saida enxuta, pouco token):
    python tools/searxng_client.py "sua busca" [--max 5] [--lang pt-BR]
    python tools/searxng_client.py --fetch <url> [--chars 4000]

Requer o container: docker compose -f tools/searxng/docker-compose.yml up -d
(URL em SEARXNG_URL, padrao http://127.0.0.1:8888). Padrao adaptado do
SearXNGProvider do projeto DEMETER (ederspvg/demeter): healthz com cache,
localhost->127.0.0.1 no Windows e auto-start do container via Compose.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE_URL = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8888").rstrip("/")
if "://localhost" in BASE_URL:
    BASE_URL = BASE_URL.replace("://localhost", "://127.0.0.1")
TIMEOUT = float(os.environ.get("SEARXNG_TIMEOUT_SEC", "30"))
_UA = {"User-Agent": "UUH-TAPERA-SearXNG-Client/1.0", "Accept": "application/json"}
_health_cache = {"t": 0.0, "ok": False}
_compose_attempted = False


def _compose_file():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "searxng", "docker-compose.yml")


def _tentar_subir_container():
    global _compose_attempted
    if _compose_attempted:
        return False
    _compose_attempted = True
    docker_bin = shutil.which("docker") or shutil.which("docker.exe")
    if not docker_bin:
        p = r"C:\Program Files\Docker\Docker\resources\bin\docker.exe"
        docker_bin = p if os.path.exists(p) else None
    if not docker_bin or not os.path.exists(_compose_file()):
        return False
    try:
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.Popen([docker_bin, "compose", "-f", _compose_file(), "up", "-d"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=creationflags)
        return True
    except Exception:
        return False


def is_healthy(force=False):
    """GET /healthz com cache de 30 s; sobe o container via Compose se preciso."""
    now = time.time()
    if not force and now - _health_cache["t"] < 30.0:
        return _health_cache["ok"]
    _health_cache["t"] = now
    for attempt in range(2):
        try:
            req = urllib.request.Request(BASE_URL + "/healthz", headers=_UA)
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                if resp.status == 200:
                    _health_cache["ok"] = True
                    return True
        except Exception:
            pass
        if attempt == 0 and _tentar_subir_container():
            time.sleep(3.0)
            continue
        break
    _health_cache["ok"] = False
    return False


def _sanitizar_query(q):
    q = str(q).strip()
    if q.startswith(("{", "[")):
        try:
            parsed = json.loads(q)
            if isinstance(parsed, dict):
                for v in parsed.values():
                    if isinstance(v, str) and len(v) > 3:
                        q = v
                        break
            elif isinstance(parsed, list):
                q = " ".join(str(x) for x in parsed if isinstance(x, str))
        except Exception:
            pass
    return re.sub(r'[{}\[\]"\'\\]', "", q).strip()[:200]


def search_clean(query, max_results=5, language="pt-BR", categories="general", pageno=1):
    """Busca e devolve lista enxuta [{titulo, url, dominio, snippet}] (snippet <=240 chars)."""
    if not is_healthy():
        raise ConnectionError(
            f"SearXNG offline em {BASE_URL}. Suba com: docker compose -f tools/searxng/docker-compose.yml up -d")
    q = _sanitizar_query(query)
    if not q:
        raise ValueError("query vazia apos sanitizacao")
    params = {"q": q, "format": "json", "language": language,
              "pageno": pageno, "categories": categories}
    url = BASE_URL + "/search?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    out, seen = [], set()
    for item in data.get("results", []):
        u = (item.get("url") or "").strip()
        if not u or u in seen:
            continue
        seen.add(u)
        snippet = re.sub(r"\s+", " ", (item.get("content") or "")).strip()
        out.append({
            "titulo": re.sub(r"\s+", " ", (item.get("title") or "Sem titulo")).strip(),
            "url": u,
            "dominio": urllib.parse.urlparse(u).netloc,
            "snippet": snippet[:240],
            "engine": item.get("engine", ""),
        })
        if len(out) >= max_results:
            break
    return out


class _TextExtractor(HTMLParser):
    _SKIP = {"script", "style", "nav", "header", "footer", "aside", "noscript", "svg", "form"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._li_depth = 0
        self.parts = []
        self.li_parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self._SKIP:
            self._skip_depth += 1
        elif tag in ("p", "li", "tr", "h1", "h2", "h3", "h4", "div", "br"):
            self.parts.append("\n")
            if tag == "li":
                self._li_depth += 1
                self.li_parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self._SKIP and self._skip_depth > 0:
            self._skip_depth -= 1
        elif tag == "li" and self._li_depth > 0:
            self._li_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0:
            self.parts.append(data)
            if self._li_depth > 0:
                self.li_parts.append(data)


def fetch_text(url, max_chars=6000, timeout=30, min_len=25, items_only=False):
    """Baixa a pagina e extrai texto limpo (sem script/nav/ruido), truncado."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (UUH-TAPERA local)"})
    raw = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
    parser = _TextExtractor()
    try:
        parser.feed(raw)
    except Exception:
        pass
    lines, seen = [], set()
    for line in "".join(parser.li_parts if items_only else parser.parts).splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if len(line) < min_len or line.lower() in seen:
            continue
        seen.add(line.lower())
        lines.append(line)
    return "\n".join(lines)[:max_chars]


def main():
    ap = argparse.ArgumentParser(description="Busca web local via SearXNG (Docker)")
    ap.add_argument("query", nargs="?", default="", help="texto da busca")
    ap.add_argument("--max", type=int, default=5)
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--fetch", default="", help="URL para extrair texto limpo")
    ap.add_argument("--chars", type=int, default=6000)
    ap.add_argument("--json", action="store_true", help="saida JSON em vez de texto")
    args = ap.parse_args()

    if args.fetch:
        print(fetch_text(args.fetch, max_chars=args.chars))
        return
    if not args.query:
        ap.error("informe a busca ou --fetch URL")
    try:
        itens = search_clean(args.query, max_results=args.max, language=args.lang)
    except (ConnectionError, ValueError) as e:
        print(f"[searxng] {e}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(itens, ensure_ascii=False, indent=1))
        return
    for i, it in enumerate(itens, 1):
        print(f'{i}. {it["titulo"]} ({it["dominio"]})')
        if it["snippet"]:
            print(f'   {it["snippet"]}')
        print(f'   {it["url"]}')


if __name__ == "__main__":
    main()
