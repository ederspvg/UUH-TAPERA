#!/usr/bin/env python3
"""
tools/ollama_overnight_runner.py
Fila noturna de triagem local (Ollama): executa tarefas repetitivas de leitura
(inventários, resumos de log, classificação de diff) com modelo local, para o
agente principal revisar só os resumos curtos de manhã. NUNCA escreve fora do
diretório de saída (quarentena, padrão: temp_assets/overnight/).

Uso:
  python tools/ollama_overnight_runner.py --queue temp_assets/overnight/pilot_queue.json
  python tools/ollama_overnight_runner.py --queue tools/overnight_queue.example.json --force

Formato da fila (JSON):
  {"tasks": [{"id": "log_godot", "title": "...", "prompt": "...",
              "inputs": ["caminho/relativo_ou_absoluto.txt"], "output": "log_godot.md"}]}

Estado (retomada): <out-dir>/state.json marca tarefas concluídas; rode sem
--force para pular as já feitas. Log JSONL: <out-dir>/run_log.jsonl.
Exit codes: 0 = tudo ok, 2 = sucesso parcial, 1 = erro fatal (Ollama fora do ar).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

OLLAMA_HOST = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5-coder:7b-instruct-q4_K_M"

SYSTEM_PROMPT = (
    "Você é o CG999-Triagem, trabalhador local somente-leitura do projeto UUH-TAPERA. "
    "Analise apenas os conteúdos fornecidos. Nunca invente nomes, valores ou conclusões. "
    "Responda em português, no máximo ~60 linhas, exatamente neste formato:\n"
    "## Fatos\n- ...\n\n## Evidências\n- `arquivo:linha` — trecho ou dado\n\n"
    "## Riscos / lacunas\n- ...\n\n## Sugestão para o agente principal\n- ...\n"
    "Se faltar evidência, escreva 'não verificado'."
)


def log_line(out_dir: str, record: dict) -> None:
    path = os.path.join(out_dir, "run_log.jsonl")
    with open(path, "a", encoding="utf-8") as fp:
        fp.write(json.dumps(record, ensure_ascii=False) + "\n")


def ollama_up() -> bool:
    try:
        with urllib.request.urlopen(OLLAMA_HOST + "/api/tags", timeout=10) as resp:
            return resp.status == 200
    except Exception:
        return False


def read_input(path: str, max_chars: int, root: str) -> tuple[str, bool]:
    full = path if os.path.isabs(path) else os.path.join(root, path)
    try:
        with open(full, "r", encoding="utf-8", errors="replace") as fp:
            text = fp.read()
    except OSError as exc:
        return f"[ERRO ao ler {path}: {exc}]", False
    if len(text) > max_chars:
        return text[:max_chars] + "\n[...TRUNCADO pelo runner...]\n", True
    return text, False


def call_ollama(model: str, user_prompt: str, timeout_s: int, num_ctx: int) -> str:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": num_ctx},
    }
    req = urllib.request.Request(
        OLLAMA_HOST + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return str(data.get("message", {}).get("content", "")).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Fila noturna de triagem local (Ollama)")
    parser.add_argument("--queue", required=True, help="JSON da fila de tarefas")
    parser.add_argument("--out-dir", default="temp_assets/overnight", help="Quarentena de saídas")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Modelo Ollama local")
    parser.add_argument("--timeout", type=int, default=1800, help="Timeout por tarefa (s)")
    parser.add_argument("--num-ctx", type=int, default=16384, help="Contexto enviado ao Ollama")
    parser.add_argument("--max-chars", type=int, default=60000, help="Máx. caracteres por arquivo de entrada")
    parser.add_argument("--force", action="store_true", help="Refazer tarefas já concluídas")
    args = parser.parse_args()

    root = os.getcwd()
    os.makedirs(args.out_dir, exist_ok=True)
    if not ollama_up():
        print("[ERRO FATAL] Ollama nao responde em " + OLLAMA_HOST + " (inicie: ollama serve)", file=sys.stderr)
        return 1

    with open(args.queue, "r", encoding="utf-8") as fp:
        queue = json.load(fp)
    tasks: list[dict] = queue.get("tasks", [])

    state_path = os.path.join(args.out_dir, "state.json")
    state: dict = {}
    if os.path.exists(state_path):
        with open(state_path, "r", encoding="utf-8") as fp:
            state = json.load(fp)

    failures = 0
    for task in tasks:
        task_id = str(task.get("id", "sem_id"))
        if state.get(task_id) == "done" and not args.force:
            print(f"[SKIP] {task_id} (ja concluida; use --force p/ refazer)")
            continue
        started = datetime.now(timezone.utc).isoformat()
        t0 = time.time()
        print(f"[RUN ] {task_id}: {task.get('title', '')}")
        try:
            parts: list[str] = [f"Tarefa: {task.get('prompt', '')}"]
            total_in = 0
            for rel in task.get("inputs", []):
                text, truncated = read_input(str(rel), args.max_chars, root)
                total_in += len(text)
                parts.append(f"\n=== {rel}{' (TRUNCADO)' if truncated else ''} ===\n{text}")
            answer = call_ollama(args.model, "\n".join(parts), args.timeout, args.num_ctx)
            out_name = str(task.get("output", task_id + ".md"))
            out_path = os.path.join(args.out_dir, out_name)
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            with open(out_path, "w", encoding="utf-8") as fp:
                fp.write(f"# {task.get('title', task_id)}\n\n{answer}\n")
            secs = round(time.time() - t0, 1)
            state[task_id] = "done"
            log_line(args.out_dir, {
                "task_id": task_id, "status": "done", "started": started,
                "seconds": secs, "chars_in": total_in, "chars_out": len(answer),
                "output": out_name, "model": args.model,
            })
            print(f"[ OK ] {task_id} em {secs}s -> {out_path}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            failures += 1
            secs = round(time.time() - t0, 1)
            log_line(args.out_dir, {
                "task_id": task_id, "status": "error", "started": started,
                "seconds": secs, "error": str(exc), "model": args.model,
            })
            print(f"[ERRO] {task_id}: {exc}", file=sys.stderr)
        with open(state_path, "w", encoding="utf-8") as fp:
            json.dump(state, fp, ensure_ascii=False, indent=2)

    print(f"[FIM] falhas={failures} de {len(tasks)} tarefas; saidas em {args.out_dir}")
    return 2 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
