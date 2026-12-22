# REPO_GITHUB.md — Repositório Oficial & Regras de Versionamento (CG999)

* **URL oficial:** https://github.com/ederspvg/UUH-TAPERA.git
* **Remote `origin`:** `fetch`/`push` → `https://github.com/ederspvg/UUH-TAPERA.git`
* **Branch principal:** `main`
* **Último commit confirmado nesta máquina (2026-12-14):** `20bf6bd Adicionado arquivo que prepara o ambiente OpenCode`
* **Proposta/GDD de referência:** pasta `GDD-UUH-TAPERA/` (`GDD.MD`, `ESCOPO-GAME.MD`, `STATUS.MD`, `sprints/SPRINT-01.MD` … `SPRINT-09.MD`)
* **Repositório auxiliar de assets (GOBLIN-ASSETS):** https://github.com/ederspvg/GOBLIN-ASSETS — canal do Mestre Éder para compartilhar assets e exemplos gerados/coletados por ele (texturas, referências, construções), de qualquer máquina. **Regra:** antes de testes/construções com assets do Mestre, conferir este repo (clonar/pull em pasta temporária de estudo); asset só é adotado no UUH-TAPERA após conferência de licença/proveniência e medição — nada entra direto em `assets/` sem validação.

## Regras de branch/commit
1. **Gate humano:** NUNCA executar `git push` sem apresentar o resumo do marco e obter aprovação explícita do **Mestre Éder**.
2. Incluir sempre nos commits de marco: `AMBIENTE-GAME-DEV.MD`, `AGENTS.md`, `.opencode/` e `CEREBRO/` (protegendo segredos/caches no `.gitignore`, ex.: `.env` nunca versionado).
3. Um marco SCRUM por commit, após Portão A (automatizado) + Portão B (visual/gameplay real), conforme `GDD-UUH-TAPERA/PLANO-DE-TESTE.MD`.
4. No Windows, se o push falhar por SSL, usar `git -c http.sslBackend=openssl push` (registrado em `GDD-UUH-TAPERA/STATUS.MD`).
5. Tags por sprint conforme `GDD-UUH-TAPERA/ESCOPO-GAME.MD` §4 (ex.: Sprint 01 → `v1.01.0`), somente após validação.
