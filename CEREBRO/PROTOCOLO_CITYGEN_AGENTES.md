# PROTOCOLO_CITYGEN_AGENTES.md — como um agente de IA usa o CityGenMapPlan

Ferramenta oficial: `tools/citygen_mapplan/` (agnóstica; artefatos em
`data/citygen/<slug>/`). Três portas de entrada, **uma** fonte de
parâmetros (`tools/citygen_mapplan/schema.py`):

| Porta | Comando | Uso |
|---|---|---|
| Web | `python -m tools.citygen_mapplan serve --port 8765` | humano (abas + IA) |
| CLI | `python -m tools.citygen_mapplan run --config <json>` | scripts/CI |
| MCP | `python -m tools.citygen_mapplan mcp` | agentes de IA (stdio, JSON-RPC 2.0) |

## Regras de economia de tokens (agentes)

1. **Nunca** leia artefatos grandes (`.npy`, PNGs de classe, HTML
   gerado, `*_database.json` inteiro). Leia só `stats.json` das
   etapas e os resumos do manifesto.
2. Descubra parâmetros só via `citygen_schema` (MCP) ou
   `python -m tools.citygen_mapplan schema` — nunca scrapeie os
   geradores `gen_*.py`.
3. Planeje antes de rodar: `citygen_plan` / `run --plan` lista as
   etapas e o destino sem executar nada.
4. Geração é **assíncrona**: `citygen_run` devolve `job` na hora;
   faça poll em `citygen_status` com intervalo ≥20 s (uma rodada
   completa leva ~2–4 min). Não fique em loop curto.
5. Config = objeto JSON parcial sobre os padrões do schema
   (chaves desconhecidas são descartadas; valores são coagidos e
   clampados nas faixas declaradas). Nome da cidade vira slug
   (minúsculas, sem acento) e nomeia pasta, banco e HTML.

## Ferramentas MCP

| Ferramenta | Entrada | Saída enxuta |
|---|---|---|
| `citygen_schema` | — | abas, campos, padrões, faixas |
| `citygen_plan` | `{config}` | slug, destino, nomes de etapas |
| `citygen_ai_fill` | `{provider, model, descricao, config?}` | parcial validado + avisos |
| `citygen_run` | `{config}` | `{job, slug}` |
| `citygen_status` | `{job}` | estado + últimas 30 linhas de log |
| `citygen_cities` | — | slugs gerados |

Snippet para clientes MCP (ex.: `opencode.json`, fora do versionamento
do jogo — ativar só quando for usar):

```json
{
  "mcp": {
    "citygen": {
      "type": "local",
      "command": ["python", "-m", "tools.citygen_mapplan", "mcp"],
      "enabled": true
    }
  }
}
```

## Fluxo típico

1. `citygen_schema` (uma vez por sessão).
2. Opcional: `citygen_ai_fill` com a descrição do Mestre
   (provedor `local` = Ollama; `openai`/`gemini` = web, chave **só**
   em variável de ambiente do servidor: `CITYGEN_OPENAI_KEY`,
   `CITYGEN_GEMINI_KEY`).
3. `citygen_plan` para conferir etapas/destino.
4. `citygen_run` → poll `citygen_status` até `concluido`.
5. Entregue ao Mestre: caminho de `data/citygen/<slug>/<slug>_database.json`
   e de `mapa_html/mapa-interativo-<slug>.html` + 3–5 números dos
   `stats.json` das etapas (nada de despejar artefato no contexto).

## Garantias

- Determinístico por config (seed única; mesma config = mesma cidade).
- Não escreve fora de `data/citygen/<slug>/` (exceto leitura dos
  geradores em `tools/`); não toca em `data/mapa_city/` (histórico de
  Tapera) nem em nada do jogo Godot.
- Falha de etapa aborta a cadeia com o nome da etapa no erro/log.
