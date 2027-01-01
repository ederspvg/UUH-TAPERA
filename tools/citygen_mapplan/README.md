# CityGenMapPlan — ferramenta oficial de criação de cidades

Local oficial da ferramenta no repositório UUH-TAPERA. É um programa
**agnóstico** (não sabe que existe Tapera): gera qualquer cidade a
partir de parâmetros, reutilizando os geradores de etapa existentes
em `tools/gen_*.py` com caminhos explícitos por cidade.

## Saída padrão (artefatos)

```
data/citygen/<slug-da-cidade>/
├── <slug>_config.json          parâmetros usados
├── <slug>_database.json        banco de dados da cidade (manifesto + stats de todas as etapas)
├── terrain_<slug>_altura.npy / _agua.npy / _umidade.npy / _meta.json
├── mapa_urbano/  poi_network/  swarm_comum/  swarm_especial/
├── lichen_lots/  ruas_emergentes/  nomeacao/
├── ramal/  selvagem/  subsolo/  pixel_map_1m/
├── mapa_html/mapa-interativo-<slug>.html
└── previews/<etapa>/           PNGs de conferência por etapa
```

`data/mapa_city/` segue sendo apenas a rodada histórica/experimental de
Tapera (não é mais destino de ferramenta nova).

## Interface web (abas)

```powershell
python -m tools.citygen_mapplan serve --port 8765
# abra http://127.0.0.1:8765
```

Abas: **Cidade · Relevo & Água · Zona & POIs · Formigas · Lotes & Ruas ·
Extras · Execução**. Na aba Cidade você escreve nome e descrição; na
aba Execução escolhe o provedor/modelo de IA (Local Ollama, Web
OpenAI-compatível ou Web Gemini — modelos indicados na lista, o local
lista os instalados), manda a IA preencher os parâmetros e gera a
cidade com log ao vivo e link para o mapa interativo.

Chaves de IA web ficam **nas variáveis de ambiente do servidor**
(`CITYGEN_OPENAI_KEY`, `CITYGEN_GEMINI_KEY`, `CITYGEN_OPENAIBASE`/
`CITYGEN_OPENAI_BASE`, `CITYGEN_OLLAMA_URL`) — nunca no formulário.

## CLI

```powershell
python -m tools.citygen_mapplan schema
python -m tools.citygen_mapplan run --plan --nome "Vila Teste" --hidro-forca 35
python -m tools.citygen_mapplan run --nome "Vila Teste" --config cidade.json
python -m tools.citygen_mapplan ai-fill --provider local --model qwen2.5-coder:7b --prompt "cidade serrana chuvosa..."
```

## Protocolo para agentes de IA (MCP)

```powershell
python -m tools.citygen_mapplan mcp
```

Stdio JSON-RPC 2.0, 1 linha por mensagem, respostas enxutas.
Ferramentas: `citygen_schema` · `citygen_plan` · `citygen_ai_fill` ·
`citygen_run` (assíncrono, retorna job) · `citygen_status` ·
`citygen_cities`. Fluxo típico do agente: `citygen_schema` →
(opcional) `citygen_ai_fill` → `citygen_run` → poll `citygen_status`.
Documento completo: `CEREBRO/PROTOCOLO_CITYGEN_AGENTES.md`.

## Não conflita com o jogo

Nada aqui é carregado pelo projeto Godot: a pasta não está em
`res://`, nenhum autoload referencia o pacote e os artefatos gerados
vivem em `data/citygen/` (consumo futuro, quando houver, é decisão
separada de etapa do jogo).
