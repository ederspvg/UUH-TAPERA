"""MCP minimo (stdio, JSON-RPC) do CityGenMapPlan para agentes de IA.

Protocolo/custo: 1 linha JSON por mensagem, respostas enxutas.
Ferramentas: citygen_schema, citygen_plan, citygen_ai_fill,
citygen_run (assincrono -> job), citygen_status, citygen_cities.
Uso: python -m tools.citygen_mapplan mcp
"""
import json
import sys
import threading
import time

from . import ai as _ai
from . import runner as _runner
from . import schema as _schema

_jobs = {}

TOOLS = [
    {"name": "citygen_schema",
     "description": "Schema compacto de parametros do CityGenMapPlan (campos, abas, padroes, faixas).",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citygen_plan",
     "description": "Lista as etapas que rodariam para a config, sem executar nada.",
     "inputSchema": {"type": "object",
                     "properties": {"config": {"type": "object"}},
                     "required": ["config"]}},
    {"name": "citygen_ai_fill",
     "description": "Preenche parametros a partir de descricao em texto (IA local Ollama ou web).",
     "inputSchema": {"type": "object",
                     "properties": {"provider": {"type": "string", "enum": ["local", "openai", "gemini"]},
                                    "model": {"type": "string"},
                                    "descricao": {"type": "string"},
                                    "config": {"type": "object"}},
                     "required": ["descricao"]}},
    {"name": "citygen_run",
     "description": "Inicia a geracao completa em background; retorna job id.",
     "inputSchema": {"type": "object",
                     "properties": {"config": {"type": "object"}},
                     "required": ["config"]}},
    {"name": "citygen_status",
     "description": "Estado e ultimas linhas de log de um job.",
     "inputSchema": {"type": "object",
                     "properties": {"job": {"type": "string"}},
                     "required": ["job"]}},
    {"name": "citygen_cities",
     "description": "Lista cidades geradas em data/citygen/.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def _run_job(job_id, cfg):
    job = _jobs[job_id]
    job["estado"] = "rodando"
    try:
        res = _runner.run(cfg, log=lambda m: job["log"].append(m))
        job.update(estado="concluido",
                   database=res["database"].replace("\\", "/"),
                   html=res["html"].replace("\\", "/"))
    except Exception as e:  # noqa: BLE001
        job.update(estado="falhou", erro=str(e))


def call_tool(name, args):
    if name == "citygen_schema":
        return _schema.schema_publico()
    if name == "citygen_plan":
        cfg = _schema.validate(args.get("config") or {})
        base = _runner.city_dir(cfg)
        return {"slug": cfg["slug"], "destino": base,
                "etapas": [{"nome": n, "script": s} for n, s, _a in _runner.build_steps(cfg, base)]}
    if name == "citygen_ai_fill":
        cfg = _schema.validate(args.get("config") or {})
        parcial, avisos = _ai.fill(args.get("provider", "local"), args.get("model", ""),
                                   args.get("descricao", ""), cfg)
        return {"parcial": parcial, "avisos": avisos,
                "config_resultante": _schema.validate({**cfg, **parcial})}
    if name == "citygen_run":
        cfg = _schema.validate(args.get("config") or {})
        job_id = f"{cfg['slug']}-{int(time.time())}"
        _jobs[job_id] = {"estado": "iniciado", "log": [f"job {job_id}"]}
        threading.Thread(target=_run_job, args=(job_id, cfg), daemon=True).start()
        return {"job": job_id, "slug": cfg["slug"]}
    if name == "citygen_status":
        job = _jobs.get(args.get("job", ""))
        if not job:
            return {"estado": "desconhecido"}
        return {"estado": job.get("estado"), "erro": job.get("erro"),
                "database": job.get("database"), "html": job.get("html"),
                "log_final": job["log"][-30:]}
    if name == "citygen_cities":
        import os
        out = _runner.OUT_ROOT
        slugs = sorted(os.listdir(out)) if os.path.isdir(out) else []
        return {"cidades": slugs}
    raise ValueError(f"ferramenta desconhecida: {name}")


def serve():
    def send(obj):
        sys.stdout.write(json.dumps(obj) + "\n")
        sys.stdout.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        mid = msg.get("id")
        method = msg.get("method", "")
        params = msg.get("params") or {}
        if method == "initialize":
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "citygen-mapplan", "version": "1.0"}}})
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            try:
                res = call_tool(params.get("name", ""), params.get("arguments") or {})
                send({"jsonrpc": "2.0", "id": mid, "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}]}})
            except Exception as e:  # noqa: BLE001
                send({"jsonrpc": "2.0", "id": mid, "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": str(e)}]}})
        elif method == "ping":
            send({"jsonrpc": "2.0", "id": mid, "result": {}})
        elif mid is not None:
            send({"jsonrpc": "2.0", "id": mid,
                  "error": {"code": -32601, "message": f"metodo nao suportado: {method}"}})
