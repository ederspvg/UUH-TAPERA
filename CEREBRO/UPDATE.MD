# UPDATE.MD — Registro Cronológico de Ajustes, Bugs & Correções do Projeto

> Toda falha detectada durante testes unitários, de integração ou visuais deve gerar uma entrada `[UPD-XXX]` aqui antes de avançar no Checklist.

## Índice
| ID | Data | Tarefa | Área | Resumo |
| :--- | :--- | :--- | :--- | :--- |
| [UPD-001] | 2026-12-14 | Seção 0 | Bootstrap CG999 | Caso A inaplicável neste clone (CEREBRO nunca versionado); executado Caso B autorizado e merge V2 de MCPs |

## Registros Detalhados
### [UPD-001] Seção 0 Caso A não se confirmou — CEREBRO/ nunca foi commitado; bootstrap refeito como Caso B
* **Data:** 2026-12-14 | **Tarefa:** Seção 0 (AMBIENTE-GAME-DEV.MD)
* **Problema / Sintoma:** Ordem recebida era "Seção 0 (Caso A — Retomada)", mas neste clone `CEREBRO/STATUS_SESSAO.md` e `.opencode/skills/` **não existem**. `git ls-files` confirma que `CEREBRO/`, `AGENTS.md` e `.opencode/skills/` nunca foram commitados (só `AMBIENTE-GAME-DEV.MD` e `.opencode/godot-rules.md` vieram no histórico). Ler os 4 arquivos do `CEREBRO/` (passo 4 do Caso A) era impossível; nada havia para não-sobrescrever (passo 1).
* **Causa Raiz:** A infraestrutura CG999 foi criada (se foi) apenas na máquina original e nunca entrou no Git. O clone novo só pode retomar o que está versionado.
* **Ajuste Aplicado (Arquivos):** Com autorização explícita do Mestre Éder: (a) auditoria completa de ferramentas nesta máquina; (b) merge seguro em `opencode.json` preservando `mcp.servers.godot-mcp`/`github`, adaptado ao **OpenCode V2** (`mcp.servers.<nome>` + `disabled: true`, conforme https://opencode.ai/docs/mcp-servers) em vez do bloco V1 `enabled:false` da Seção 2.2; `godot-mcp.cwd`/`GODOT_MCP_PROJECT_DIR` corrigidos de `C:\DEV\GITHUB\UUH-TAPERA` (máquina antiga) para `D:\EDER\DEV\PROJETOS_GITHUB\UUH-TAPERA` e `disabled:false→true` (MCPs desativados = CLI leve, escolha do Mestre; permissões V2 `permissions[].action=shell` para `git push *` = `ask`); (c) criação de `AGENTS.md`, `CEREBRO/` completa (7 arquivos, com checklist/status reais baseados em `GDD-UUH-TAPERA/STATUS.MD`), `.opencode/skills/` (1+6), `.opencode/agents/` (3), `.opencode/commands/` (3) e `.opencode/plugins/cg999-guard.js`. `.opencode/godot-rules.md` preservado intacto.
* **Validação Pós-Ajuste:** `Test-Path CEREBRO`/`Test-Path .opencode\skills` = `False` antes da criação; `opencode.json` validado com `python -c json.load` (JSON OK) e `git diff` conferido (só `instructions` alterado no passo Caso A). Divergências de ambiente registradas: Godot instalado `4.7.2.stable` vs. projeto `4.8`; Blender `5.3.0` fora do PATH; Krita/GIMP/Audacity/`uv`/`uvx` ausentes.
* **Impacto no Projeto Original / Regra Preventiva:** O estado pendente no `GDD-UUH-TAPERA/STATUS.MD` (S0.3 parcial, S0.6, 01.1…) continua válido como histórico da máquina original, mas **não** foi revalidado aqui. Regra: **nunca assumir Caso A sem evidência no disco** (`Test-Path` + `git ls-files`); todo checkpoint útil só existe se estiver em `CEREBRO/`+`.opencode/`+`AGENTS.md` **commitados** — por isso o gate humano de commit deste bootstrap é obrigatório.

<!-- Template:
### [UPD-XXX] Título curto
* **Data:** YYYY-MM-DD | **Tarefa:** X.Y
* **Problema / Sintoma:** ...
* **Causa Raiz:** ...
* **Ajuste Aplicado (Arquivos):** ...
* **Validação Pós-Ajuste:** ...
* **Impacto no Projeto Original / Regra Preventiva:** ...
-->
