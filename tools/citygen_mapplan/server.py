"""Servidor web do CityGenMapPlan (somente biblioteca padrao).

Sirva a interface em abas e a API JSON/IPC:
  GET  /                      interface web
  GET  /api/schema            campos/parametros (fonte: schema.py)
  GET  /api/ai/models         modelos por provedor (local lista o Ollama)
  POST /api/ai/fill           IA preenche parametros a partir da descricao
  POST /api/run               inicia geracao (thread) -> {job}
  GET  /api/status?job=...    estado + log (polling simples)
  GET  /api/cities            cidades em data/citygen/ com link do mapa
  GET  /artifacts/<slug>/...  arquivos gerados (somente dentro de data/citygen)
"""
import json
import os
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import ai as _ai
from . import runner as _runner
from . import schema as _schema

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = _runner.ROOT
OUT_ROOT = _runner.OUT_ROOT
_jobs = {}


def _run_job(job_id, cfg):
    job = _jobs[job_id]
    job["estado"] = "rodando"
    try:
        res = _runner.run(cfg, log=lambda m: job["log"].append(m), out_root=OUT_ROOT)
        job.update(estado="concluido", database=os.path.relpath(res["database"], ROOT),
                   html=os.path.relpath(res["html"], ROOT))
    except Exception as e:  # noqa: BLE001 - reporta no status
        job.update(estado="falhou", erro=str(e))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/":
                with open(os.path.join(HERE, "web_ui.html"), encoding="utf-8") as f:
                    body = f.read().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif u.path == "/api/schema":
                self._json(_schema.schema_publico())
            elif u.path == "/api/ai/models":
                prov = q.get("provider", ["local"])[0]
                self._json({"provedor": prov, "modelos": _ai.list_models(prov)})
            elif u.path == "/api/status":
                job = _jobs.get(q.get("job", [""])[0])
                self._json(job or {"estado": "desconhecido"}, 200 if job else 404)
            elif u.path == "/api/cities":
                cidades = []
                if os.path.isdir(OUT_ROOT):
                    for slug in sorted(os.listdir(OUT_ROOT)):
                        d = os.path.join(OUT_ROOT, slug, "mapa_html")
                        html_name = f"mapa-interativo-{slug}.html"
                        if os.path.exists(os.path.join(d, html_name)) or \
                                os.path.exists(os.path.join(d, "mapa-interativo-tapera.html")):
                            cidades.append({
                                "slug": slug, "nome": slug,
                                "html": html_name if os.path.exists(os.path.join(d, html_name))
                                else "mapa-interativo-tapera.html"})
                self._json({"cidades": cidades})
            elif u.path.startswith("/artifacts/"):
                rel = urllib.parse.unquote(u.path[len("/artifacts/"):])
                full = os.path.normpath(os.path.join(OUT_ROOT, rel))
                if os.path.commonpath([full, OUT_ROOT]) != OUT_ROOT or not os.path.isfile(full):
                    self._json({"erro": "artefato nao encontrado"}, 404)
                    return
                with open(full, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type",
                                 "text/html; charset=utf-8" if full.endswith(".html")
                                 else "application/octet-stream")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._json({"erro": "rota desconhecida"}, 404)
        except Exception as e:  # noqa: BLE001
            self._json({"erro": str(e)}, 500)

    def do_POST(self):
        try:
            payload = self._body()
            if self.path == "/api/ai/fill":
                cfg = _schema.validate(payload.get("atuais") or {})
                parcial, avisos = _ai.fill(payload.get("provider", "local"),
                                           payload.get("model", ""),
                                           payload.get("descricao", ""), cfg)
                self._json({"parcial": parcial, "avisos": avisos})
            elif self.path == "/api/run":
                cfg = _schema.validate(payload.get("config") or {})
                import time as _t
                job_id = f"{cfg['slug']}-{int(_t.time())}"
                _jobs[job_id] = {"estado": "iniciado", "log": [f"job {job_id}"]}
                threading.Thread(target=_run_job, args=(job_id, cfg), daemon=True).start()
                self._json({"job": job_id, "slug": cfg["slug"]})
            else:
                self._json({"erro": "rota desconhecida"}, 404)
        except Exception as e:  # noqa: BLE001
            self._json({"erro": str(e)}, 400)


def serve(port=8765, host="127.0.0.1"):
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"[citygen] web em http://{host}:{port} (Ctrl+C para parar)", flush=True)
    srv.serve_forever()
