# UPDATE.MD — Registro Cronológico de Ajustes, Bugs & Correções do Projeto

> Toda falha detectada durante testes unitários, de integração ou visuais deve gerar uma entrada `[UPD-XXX]` aqui antes de avançar no Checklist.

## Índice
| ID | Data | Tarefa | Área | Resumo |
| :--- | :--- | :--- | :--- | :--- |
| [UPD-001] | 2026-12-14 | Seção 0 | Bootstrap CG999 | Caso A inaplicável neste clone (CEREBRO nunca versionado); executado Caso B autorizado e merge V2 de MCPs |
| [UPD-002] | 2026-12-14 | 0.1 / S0.1 | Ambiente | Godot 4.8 + Blender no PATH + uv/Krita/Audacity instalados; bin do Krita fora da frente do PATH (sombreava o FFmpeg); GUT smoke revalidado 2/2 |

## Registros Detalhados
### [UPD-001] Seção 0 Caso A não se confirmou — CEREBRO/ nunca foi commitado; bootstrap refeito como Caso B
* **Data:** 2026-12-14 | **Tarefa:** Seção 0 (AMBIENTE-GAME-DEV.MD)
* **Problema / Sintoma:** Ordem recebida era "Seção 0 (Caso A — Retomada)", mas neste clone `CEREBRO/STATUS_SESSAO.md` e `.opencode/skills/` **não existem**. `git ls-files` confirma que `CEREBRO/`, `AGENTS.md` e `.opencode/skills/` nunca foram commitados (só `AMBIENTE-GAME-DEV.MD` e `.opencode/godot-rules.md` vieram no histórico). Ler os 4 arquivos do `CEREBRO/` (passo 4 do Caso A) era impossível; nada havia para não-sobrescrever (passo 1).
* **Causa Raiz:** A infraestrutura CG999 foi criada (se foi) apenas na máquina original e nunca entrou no Git. O clone novo só pode retomar o que está versionado.
* **Ajuste Aplicado (Arquivos):** Com autorização explícita do Mestre Éder: (a) auditoria completa de ferramentas nesta máquina; (b) merge seguro em `opencode.json` preservando `mcp.servers.godot-mcp`/`github`, adaptado ao **OpenCode V2** (`mcp.servers.<nome>` + `disabled: true`, conforme https://opencode.ai/docs/mcp-servers) em vez do bloco V1 `enabled:false` da Seção 2.2; `godot-mcp.cwd`/`GODOT_MCP_PROJECT_DIR` corrigidos de `C:\DEV\GITHUB\UUH-TAPERA` (máquina antiga) para `D:\EDER\DEV\PROJETOS_GITHUB\UUH-TAPERA` e `disabled:false→true` (MCPs desativados = CLI leve, escolha do Mestre; permissões V2 `permissions[].action=shell` para `git push *` = `ask`); (c) criação de `AGENTS.md`, `CEREBRO/` completa (7 arquivos, com checklist/status reais baseados em `GDD-UUH-TAPERA/STATUS.MD`), `.opencode/skills/` (1+6), `.opencode/agents/` (3), `.opencode/commands/` (3) e `.opencode/plugins/cg999-guard.js`. `.opencode/godot-rules.md` preservado intacto.
* **Validação Pós-Ajuste:** `Test-Path CEREBRO`/`Test-Path .opencode\skills` = `False` antes da criação; `opencode.json` validado com `python -c json.load` (JSON OK) e `git diff` conferido (só `instructions` alterado no passo Caso A). Divergências de ambiente registradas: Godot instalado `4.7.2.stable` vs. projeto `4.8`; Blender `5.3.0` fora do PATH; Krita/GIMP/Audacity/`uv`/`uvx` ausentes.
* **Impacto no Projeto Original / Regra Preventiva:** O estado pendente no `GDD-UUH-TAPERA/STATUS.MD` (S0.3 parcial, S0.6, 01.1…) continua válido como histórico da máquina original, mas **não** foi revalidado aqui. Regra: **nunca assumir Caso A sem evidência no disco** (`Test-Path` + `git ls-files`); todo checkpoint útil só existe se estiver em `CEREBRO/`+`.opencode/`+`AGENTS.md` **commitados** — por isso o gate humano de commit deste bootstrap é obrigatório.

### [UPD-002] Regularização de ambiente: Godot 4.8, Blender no PATH, uv/Krita/Audacity — e bin do Krita removido da frente do PATH
* **Data:** 2026-12-14 | **Tarefa:** `0.1` / `S0.1`
* **Problema / Sintoma:** Nesta máquina: Godot `4.7.2.stable` instalado vs. `project.godot` `4.8`; Blender `5.3.0` instalado mas fora do PATH; `uv`/`uvx`, Krita e Audacity ausentes; GIMP `3.2.4` já instalado per-user (`%LOCALAPPDATA%\Programs\GIMP 3`) mas fora do PATH (auditoria inicial só procurou em `Program Files` — falso negativo). Durante os testes, colocar `C:\Program Files\Krita (x64)\bin` na frente do PATH fez `ffmpeg` resolver para o FFmpeg bundled do Krita (sem `libvorbis`) — sombreamento real.
* **Causa Raiz:** Máquina nova sem provisionamento (o PATH/versões do `STATUS.MD` do GDD eram da máquina original). Winget sem privilégio de admin não cria symlinks de alias (`godot`/`uv` nos Links ficaram vazios — só os diretórios de pacote entraram no PATH). `PATHEXT` resolve `.COM` antes de `.EXE` (por isso `krita` → `krita.com`, console, que é o comportamento desejado p/ CLI).
* **Ajuste Aplicado (Arquivos/Ambiente):** `winget install`: `GodotEngine.GodotEngine` **4.8** (hash do GitHub `4.8-stable` verificado), `astral-sh.uv` **0.13.15**, `KDE.Krita` **5.3.5.0**, `Audacity.Audacity` **4.0.2**. `godot.exe`/`godot_console.exe` em `%LOCALAPPDATA%\Programs\Godot` substituídos por **hardlinks** para o pacote winget 4.8 (exe antigo `4.7.2` preservado como `godot_4.7.2.exe.bak` + exes versionados já existentes). PATH de **usuário**: adicionados na frente `Blender 5.3` e `GIMP 3\bin`; `Krita (x64)\bin` e `Audacity 4\bin` movidos para o **fim** do PATH (acesso por nome sem sombrear `ffmpeg`). Nenhum arquivo do repo foi alterado pela regularização em si — só o checkpoint em `CEREBRO/` (`0.1`/`S0.1`/`S0.5` marcados, `STATUS_SESSAO.md` atualizado).
* **Validação Pós-Ajuste:** Terminal novo simulado (PATH = Machine+User do registro): `godot --version` → `4.8.stable.official.6b1d9928d`; `blender --version` → `5.3.0` via PATH; `uv/uvx 0.13.15`; `krita --version` → `5.3.5`; `gimp-console --version` → `3.2.4`; `Audacity4` FileVersion `4.0.2` (via VersionInfo, GUI não aberta); `ffmpeg 9.1` com `libvorbis` + encode smoke `.ogg` OK (5237 bytes em temp); Python `3.14.0` com numpy/Pillow/scipy importando. Projeto: `godot --headless --import --quit` exit `0` com árvore git limpa; **GUT smoke Portão A 2/2 testes, 3/3 asserts, exit 0, 0,389 s** (Godot 4.8.0/GUT 9.7.1) — S0.5 revalidado nesta máquina. Blender headless probe exit `0` (`BPY_VERSION: 5.3.0`) mas `BLENDER_EXTS_PROBE: []` — **MPFB2/Sapling não instalados aqui** (pendência da `01.1`, não mascarada).
* **Impacto no Projeto Original / Regra Preventiva:** Nenhum código/asset do jogo mudou; o histórico da máquina original (S0.2/S0.4/S0.5) ganha revalidação parcial aqui (S0.5 integral; S0.4 só a contagem das 9 regiões via assert, FPS não remedido). Regras: (1) nunca colocar `bin` de suite GUI bundled (Krita) na frente do PATH — sombreia `ffmpeg` e afins; (2) após upgrade do Godot via winget, **refazer o hardlink** `godot.exe`; (3) shell/OpenCode já aberto não herda PATH novo — validar sempre com PATH Machine+User do registro ou terminal novo; (4) MPFB2/Sapling são extensões por-perfil do Blender: existência do binário ≠ pipeline pronto.

<!-- Template:
### [UPD-XXX] Título curto
* **Data:** YYYY-MM-DD | **Tarefa:** X.Y
* **Problema / Sintoma:** ...
* **Causa Raiz:** ...
* **Ajuste Aplicado (Arquivos):** ...
* **Validação Pós-Ajuste:** ...
* **Impacto no Projeto Original / Regra Preventiva:** ...
-->
