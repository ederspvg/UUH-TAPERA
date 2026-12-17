---
name: mecha-orchestra-audio
description: Estúdio de geração de áudio do UUH-TAPERA via MECHA-ORCHESTRA — falas de personagem, trilhas sonoras, efeitos sonoros, som ambiente e músicas (song pendente de teste), com prompts montados a partir do Manifesto Sonoro (CEREBRO/SPECS_AUDIO.md). Carregar apenas quando a tarefa for gerar/planejar áudio do jogo.
---

# MECHA-ORCHESTRA — Geração de áudio do jogo (carregar só quando necessário)

## 1. Quando carregar (e quando não)
* **Carregar** somente em tarefas de áudio: gerar fala de personagem, trilha de zona/cena, SFX de assinatura, loop de ambiente ou música — e ao planejar prompt/lote de áudio.
* **Não carregar** em tarefas de código, arte 3D, level design ou docs sem áudio. O custo de contexto desta skill + do manifesto só se paga gerando.
* Leituras irmãs obrigatórias ao usar: `CEREBRO/SPECS_AUDIO.md` (estética — blocos de prompt por personagem/zona) e `MECHA-ORCHESTRA/GUIA_AGENTES.md` (operação vinculante da ferramenta: MCP/CLI/REST, receitas, troubleshooting). Em conflito de operação, vale o guia; em conflito de estética, vale o manifesto.

## 2. Pré-requisitos por máquina (nada disso viaja no Git do jogo)
* **Localizar a instalação do MECHA** fora deste repo (nesta máquina D:\EDER: `D:\EDER\DEV\PROJETOS_GITHUB\MECHA-ORCHESTRA`, `.venv` presente via `uv sync`; outra máquina: achar a sua — se houver só o `GUIA_AGENTES.md`, a ferramenta ainda não foi instalada lá).
* **Caminho padrão = CLI** na raiz do MECHA: `uv run python -m mcps.mecha_audio_cli …` (headless, manifesto/fila retomável). **MCP `mecha-audio` é opcional** (inspeção interativa) e segue a política anti-token do projeto: registrar por máquina, usar só quando valer, desligar depois — **o caminho absoluto da instalação nunca é commitado** no `opencode.json` versionado (mesma regra de [UPD-019]; registro local diverge do exemplo do GUIA §1 de propósito). Ativação temporária jamais vira commit.
* **Saídas:** default `<MECHA>/output` (config `allowed_roots`). Fluxo normal = gerar lá, auditar, **promover por cópia** p/ `assets/audio/…` só após escuta aprovada. Escrever direto na pasta do jogo exige adicionar o jogo a `allowed_roots` em `mcps/mecha_config.json` (config da máquina, fora deste repo).
* **Bridge neural (Stable Audio/ACE):** exige Mirli aberto + modelo baixado (`mecha_neural_models`/`mecha_neural_download`); sem isso, erro explícito — nunca render fingido nem fallback silencioso.

## 3. Fluxo padrão de toda geração (nunca pular etapa)
1. **Saúde e cotas:** `mecha_health`/CLI `--health` (fila, modo, FluidSynth, refs); Google TTS só após `mecha_google_quota`. Modo: `diurno_rapido` p/ teste interativo, `noturno_qualidade` p/ lote/série.
2. **Prompt do manifesto:** montar `[personagem/zona] + [cena] + [bloco §2/§3 do SPECS_AUDIO] + [duração/loop/mono]` — proibido prompt genérico de "terror". Raimundo Silva = **sem fala falada** (só reações não verbais se o asset pedir).
3. **Gerar serial:** jobs entram na fila única do worker; `wait=true` + polling `mecha_job_status` até `done|error|cancelled`. **Nunca disparar gerações em paralelo.** Lote = manifesto + fila com retomada dos `done` (`retry_failed` só p/ falha real).
4. **Auditar:** conferir `mecha_report_*.json` do job (motor, modo, licença, tetos) e, em lote, `audit_batch.py <report> --manifest <manifesto>` (padrão validado do teste do Dimitri, GUIA §4f: esperado todos aprovados).
5. **Escuta (Portão B de áudio):** asset só promove após audição do Mestre Éder — relatório verde sem ouvido aprovado não é entrega. Spike S0.6 = 3 loops + 1 fala antes de qualquer batch.
6. **Promover e registrar:** copiar aprovado p/ `assets/audio/` como `categoria_personagem_cena.ogg` (Vorbis; `channels:"mono"` quando for 3D), conferir licença do motor, registrar no `CEREBRO/UPDATE.MD` com prompt/motor usados.

## 4. Receitas por categoria (resumo — executar pelo GUIA §4/§5)
* **Falas:** `mecha_generate_voice(text, character_id, tts_engine, voice_model, voice_style)` com timbre do bloco §3.x-c do manifesto; `429`/cota = parar e aguardar reset (reuso idêntico = cache, sem gastar cota); timbre travado do personagem nunca é trocado em silêncio em caso de falha.
* **Trilhas:** dois caminhos — (a) partitura: `mecha_score_render(prompt em PT descritivo, engine="orchestra")` (ABC validado no retorno); (b) neural: `mecha_neural_generate(prompt EN, model_key="stable-audio-3-small-music", duration_s, loop)` — **licença Community (amarela): comercial só com `license_confirmed=true` consciente**, modelos vermelhos bloqueados (`LICENSE_BLOCKED` = trocar modelo/preset, nunca insistir).
* **Efeitos sonoros / ambiente:** `mecha_generate_sfx` / `mecha_generate_ambience` com objeto-fonte identificável do bloco §3.x-b (ex.: "medidor EMF varrendo, estalos e chiado estático"); SFX longo p/ área = ambiente com tetos da config, não esticar SFX.
* **Músicas (canção completa):** `song_engine:"ace-step"` via bridge — **pendente de teste**; tratar como spike próprio com Mirli, nunca como caminho prometido de batch. Indisponível = erro explícito.
* **Referências (RAG/YouTube):** só schemas matemáticos entram no sistema; áudio original de referência **nunca** vira saída nem é commitado (limpeza `quarantine`).

## 5. Travas honestas
* `gpu_studio` só seleciona executores — CUDA real exige GPU na máquina; modo não muda qualidade mágica.
* Cotas Google são dinâmicas (tetos locais conservadores no `.env` do MECHA — nunca ler/imprimir `.env`).
* Job travado: `mecha_queue_list` + checar pausa; Mirli fechado/FluidSynth ausente/orquestra ausente têm conserto no GUIA §6 (`fetch_*_assets.py`, abrir o Soundbox) — diagnosticar, não reenviar no escuro.
* Nenhum asset de áudio entra no Git sem escuta aprovada + licença do motor registrada; `temp_assets/audio_spike/` é área de teste, `assets/audio/` é só o promovido.
