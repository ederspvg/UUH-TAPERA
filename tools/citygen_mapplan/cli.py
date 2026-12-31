"""CLI do CityGenMapPlan: plan / run / ai-fill / serve / mcp / schema."""
import argparse
import json
import os
import sys

from . import ai as _ai
from . import mcp_server as _mcp
from . import runner as _runner
from . import schema as _schema
from . import server as _server


def _load_cfg(path=None, updates=None):
    cfg = {}
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    if updates:
        cfg.update({k: v for k, v in updates.items() if v is not None})
    return _schema.validate(cfg)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="citygen",
                                 description="CityGenMapPlan — gerador agnostico de cidades")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="gera uma cidade (ou --plan p/ so listar etapas)")
    p_run.add_argument("--config", default="", help="JSON de parametros")
    p_run.add_argument("--nome", default=None)
    p_run.add_argument("--seed", type=int, default=None)
    p_run.add_argument("--hidro-forca", type=float, default=None)
    p_run.add_argument("--comuns-ciclos", type=int, default=None)
    p_run.add_argument("--especiais", action="store_true", default=None)
    p_run.add_argument("--perimetro", action="store_true", default=None)
    p_run.add_argument("--out-root", default=None)
    p_run.add_argument("--plan", action="store_true", help="so lista as etapas")

    p_ai = sub.add_parser("ai-fill", help="preenche parametros por IA a partir de descricao")
    p_ai.add_argument("--provider", default="local", choices=["local", "openai", "gemini"])
    p_ai.add_argument("--model", default="")
    p_ai.add_argument("--prompt", required=True)
    p_ai.add_argument("--config", default="")
    p_ai.add_argument("--out", default="", help="grava o JSON resultante neste arquivo")

    p_srv = sub.add_parser("serve", help="interface web em abas")
    p_srv.add_argument("--port", type=int, default=8765)
    p_srv.add_argument("--host", default="127.0.0.1")

    sub.add_parser("mcp", help="servidor MCP (stdio) para agentes de IA")
    sub.add_parser("schema", help="imprime o schema de parametros (JSON)")

    args = ap.parse_args(argv)
    if args.cmd == "schema":
        print(json.dumps(_schema.schema_publico(), ensure_ascii=False, indent=1))
        return 0
    if args.cmd == "mcp":
        _mcp.serve()
        return 0
    if args.cmd == "serve":
        _server.serve(args.port, args.host)
        return 0
    if args.cmd == "ai-fill":
        cfg = _load_cfg(args.config or None)
        parcial, avisos = _ai.fill(args.provider, args.model, args.prompt, cfg)
        merged = _schema.validate({**cfg, **parcial})
        if args.out:
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(merged, f, ensure_ascii=False, indent=1)
            print(f"config gravada em {args.out}")
        print(json.dumps({"parcial": parcial, "avisos": avisos}, ensure_ascii=False, indent=1))
        return 0
    if args.cmd == "run":
        upd = {"nome_cidade": args.nome, "seed": args.seed,
               "hidro_forca": args.hidro_forca, "comuns_ciclos": args.comuns_ciclos,
               "especiais_ativo": True if args.especiais else None,
               "perimetro": True if args.perimetro else None}
        cfg = _load_cfg(args.config or None, upd)
        base = _runner.city_dir(cfg, args.out_root)
        if args.plan:
            for nome, script, _a in _runner.build_steps(cfg, base):
                print(f"{nome}\t{script}")
            print(f"destino: {base}")
            return 0
        res = _runner.run(cfg, out_root=args.out_root)
        print(f"cidade '{cfg['nome_cidade']}' gerada em {res['base']}")
        print(f"banco de dados: {res['database']}")
        print(f"mapa interativo: {res['html']}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
