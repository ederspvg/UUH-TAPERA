# CHECKLIST_PROJETO.md — Esteira SCRUM Completa

> Legenda: `[x]` Concluída e Testada | `[~]` Em Andamento | `[ ]` Pendente
> Fonte dos Sprints 01–09 e adendos: `GDD-UUH-TAPERA/STATUS.MD` §2/§2A + `GDD-UUH-TAPERA/sprints/SPRINT-01.MD` … `SPRINT-09.MD`.
> **Atenção (2026-12-14):** marcações `[x]` herdadas (S0.2/S0.4/S0.5) foram validadas na **máquina original**, com evidência commitada (Clara FBX, terreno Z01, GUT smoke). **Não foram revalidadas nesta máquina** — revalidação é pré-requisito antes de fechar qualquer sprint aqui.

## Épico 0 — Fundação, Arquitetura & Ferramentas FLOSS
* [x] `0.0` Bootstrap `AMBIENTE-GAME-DEV.MD` Seção 0 Caso B nesta máquina: auditoria de ferramentas, `AGENTS.md`, `CEREBRO/` completa, `.opencode/skills/` (1+6), `.opencode/agents/` (3), `.opencode/commands/` (3), `.opencode/plugins/cg999-guard.js` e merge seguro em `opencode.json` (MCPs Godot/Blender desativados, CLI leve) — 2026-12-14, commit/push aprovados pelo Mestre Éder
* [x] `0.1` Validar ambiente local, `.gitignore` e estrutura de projeto na Engine (Godot 4) — **concluída nesta máquina 2026-12-14:** Godot `4.8.stable` via winget (`godot.exe` hardlink; fallback `4.7.2` preservado), Blender `5.3.0` no PATH de usuário, `uv/uvx 0.13.15`, Krita `5.3.5`, GIMP `3.2.4` (já instalado, PATH adicionado), Audacity `4.0.2`; import headless + GUT smoke verdes (ver S0.5). MPFB2/Sapling no Blender são escopo da `01.1`, não desta tarefa
* [~] `0.2` Documentar Especificação Técnica de Arte em `CEREBRO/SPECS_ARTE.md` — SPECS oficial criada em 2026-12-16 (pivô semi-realista Graphic Novel/Noir + pipeline 4 camadas + shader `uuh_noir_*`); falta apenas a paleta hex completa aprovada pelo Mestre Éder
* [ ] `0.3` Modelar Core Loop e Teoria dos Jogos em `CEREBRO/DESIGN_TEORIA_JOGOS.md` — esqueleto criado; faltam matrizes de payoff, faucets/sinks e verificação anti-dominância
* [ ] `0.4` Definir Análise de Mercado & Plataformas em `CEREBRO/MERCADO_DEPLOY.md` — esqueleto criado; faltam gênero/preço/plataformas/lojas
* [x] `0.5` Revisão V8 do mapa espacial canônico (`mapa-level-design-tapera.json` Passo G + `GDD-UUH-TAPERA/MAPA-REVISAO-V8.MD`) — **concluída 2026-12-14 a pedido do Mestre Éder:** nó urbano NW, âncoras novas aprovadas (Prefeitura, Museu Ferroviário, Fábrica Desativada, Galpão do Sindicato, Casa Solarengo, Drive-In etc.), Casas de Máquinas/Alojamentos espalhados no Ramal (âncoras TR-01 preservadas), rede viária, hidrografia e grafo subterrâneo (26 nós/24 arestas), tags `acesso_v8` em 34/34 POIs — detalhe [UPD-004]; implementação física segue Sprints 04–08
* [x] `0.6` Criar banco de referências versionado `REFERENCIAS-CONCEPT-ART/` (personagens ×9, npcs, inimigos, criaturas, ambientes, materiais + `README.md` de fluxo/proveniência) — **concluída 2026-12-14:** 29 pastas com `.gitkeep`, dentro do git por decisão do Mestre Éder (refs de IA generativa dele cruzadas com lore/texto na criação de cada asset)
* [x] `0.7` Retomada Caso A **na outra máquina (C:\DEV)** (2026-12-15): pull fast-forward `04e35a4→808833e` (9 commits da outra máquina), auditoria de ferramentas locais (Godot 4.8 via shim, Blender 5.3.0, Python 3.11.9, FFmpeg 9.1, git 2.51, gh 2.107, uv 0.10.2 — Node/Krita/GIMP/Audacity fora do PATH, pendência registrada), `cwd` do `godot-mcp` corrigido `D:\EDER\...→C:\DEV\GITHUB\UUH-TAPERA` (segue `disabled:true`), GUT smoke revalidado **2/2 exit 0** — detalhe [UPD-008]
* [x] `0.8` Piloto de triagem local Ollama + fila noturna (2026-12-17): subagente `cg999-triagem` (qwen2.5-coder:7b, somente-leitura, saída estruturada com evidências) + `tools/ollama_overnight_runner.py` (saídas em quarentena `temp_assets/overnight/`, `state.json` retomável, `run_log.jsonl`); piloto 3/3 tarefas concluídas (resumo de log 130,6s / inventário de refs 139,6s / classificação de diff 45,9s) — resultados factuais no núcleo, interpretação rasa num ponto: delegar só com spot-check do agente principal, nunca julgamento/escrita/commit — detalhe [UPD-016]
* [x] `0.9` Retomada pós-pull nesta máquina C:\DEV (2026-12-17): sync FF `6f74c9b→f5b3902`, núcleo validado (import/GUT 2/2/probe Blender 12/12), instalações GIMP 3.2.6 + Node portátil v26.15.1 + Audacity no PATH (Krita pendente — UAC/portátil 404; packs Spike A só pós-gate) — detalhe [UPD-024]
* [x] `0.8` Retomada Caso A **nesta máquina (D:\EDER, de volta)** (2026-12-16): pull fast-forward `808833e→5f041fa` (4 commits: retomada C:\DEV + Dimitri base/3 ciclos + refs Clara/Dimitri), auditoria completa (Godot 4.8 hardlink, Blender 5.3.0, MPFB/Sapling `(True,True)` + packs 372 MB presentes, Python 3.14 deps ok, FFmpeg 9.1 `libvorbis`, uv 0.13.15, Node 24, Krita/GIMP/Audacity no PATH c/ Krita no fim), `cwd`/`GODOT_MCP_PROJECT_DIR` do `godot-mcp` corrigidos de volta p/ `D:\EDER\DEV\PROJETOS_GITHUB\UUH-TAPERA` (segue `disabled:true`), `py_compile` 7/7, import+editor Godot exit 0, probe Dimitri **9.063 tris/53 ossos/16 anims**, GUT **2/2 exit 0** — detalhe [UPD-011]
* [x] `0.9` Retomada Caso A **nesta máquina (D:\EDER, de volta)** (2026-12-17): descarte do local (`reset --hard origin/main` + `clean -fd`, só não rastreados removidos) e pull `d4b2d03→6f74c9b` (6 commits); `cwd`/`GODOT_MCP_PROJECT_DIR` do `godot-mcp` neutralizados p/ `"."` no `opencode.json` versionado (**sem caminho absoluto de máquina** — encerrado o ping-pong C:/D: de [UPD-008]/[UPD-011]); MCPs seguem `disabled:true` (github incluso desde [UPD-020]; ativar só quando for usar — AMBIENTE §2.1); campo "Último Commit" do checkpoint corrigido p/ `6f74c9b` — detalhe [UPD-019]. Commit/push aguardando aprovação do Mestre Éder
* [x] `0.10` Handoff multi-máquina reorganizado (2026-12-17): `STATUS-DEV.MD` reestruturado (§1 foto do projeto datada c/ ponteiro p/ a fonte viva em `CEREBRO/` · §2 log de ambiente append-only por máquina + manifesto §2.1 dos 5 packs MPFB externos com SHA-256 conferido nos zips, fonte oficial e destino no user-data · §3 rotina pós-pull em 10 passos · §4 rebuild resumido c/ ponteiros [UPD-002]/[UPD-003]/[UPD-006]); evidências finais do gate Spike A versionadas em `evidencias/spike_modeloA/` (11 PNGs/2,43 MB — iterações rejeitadas ficam no temp local); `LICENSES-TERCEIROS.MD` criado (atribuição CC-BY Elvaerwyn `hair02` + CC0 por cortesia, regra de texto integral em redistribuição); packs **fora do Git** por decisão (limite 100 MB/inchaço — manifesto+hash substitui) — detalhe [UPD-021]. Commit local; push aguardando aprovação do Mestre Éder

## Spikes pré-Sprint 01 (01.0 — antes de 01.1, GDD STATUS §2A)
* [x] `S0.1` PATH do Blender 5.3 + `godot --version` conferidos — **[x] na máquina original e revalidado nesta máquina 2026-12-14:** `blender --version` → `Blender 5.3.0` via PATH de usuário; `godot --version` → `4.8.stable.official.6b1d9928d`
* [x] `S0.2` MPFB2 no Blender 5.3: Clara vestida gerada headless (máquina original; evidência: `assets/models/characters/clara_lopez.fbx`) — **revalidada tecnicamente nesta máquina 2026-12-14** (packs CC0/CC-BY instalados, candidata regenerada e renderizada; look não promovido — ver `01.3`/[UPD-006])
* [ ] `S0.3` Pele/rosto pintados — **parcial** (skin, cabelo roxo e binding FBX feitos; sobrancelhas/pintura facial/animação pendentes — detalhe em `GDD-UUH-TAPERA/STATUS.MD`)
* [x] `S0.4` Terrain3D v1.1.0 + terreno Z01 em `gl_compatibility` com FPS medido (máquina original; evidência: `assets/terrain/z01_data/` 9 regiões)
* [x] `S0.5` GUT smoke test verde headless (máquina original; evidência: `tests/test_spike_smoke.gd`, `.gutconfig.json`) — **revalidado nesta máquina 2026-12-14 (Godot 4.8.0/GUT 9.7.1): 2/2 testes, 3 asserts, exit 0, 0,389 s**
* [ ] `S0.6` Áudio (**REATIVADO via MECHA-ORCHESTRA em [UPD-022]** — spec em `CEREBRO/SPECS_AUDIO.md`, skill `mecha-orchestra-audio` sob demanda, guia versionado em `MECHA-ORCHESTRA/GUIA_AGENTES.md`): gerar spike em `temp_assets/audio_spike/` (3 loops — trilha/ambiente/SFX de assinatura — + 1 fala de personagem), auditar relatórios MECHA, **escutar com o Mestre Éder (Portão B)** e registrar o gate; músicas/cançao completa **pendentes de teste** (Mirli/ACE-Step) — batch de `.ogg` só após este spike

## Sprint 01 — Fundação, Plugins & Oficina Cartoon Noir (`GDD-UUH-TAPERA/sprints/SPRINT-01.MD`)
* [x] `01.1` Criar `.gitignore`, diretórios `res://`, `project.godot` (`gl_compatibility` + Input Map), instalar `GUT` + `Terrain3D v1.1.0+`, validar `MPFB2` + `Sapling`, extrair `tools/*.py` de `FERRAMENTAS.MD` e salvar os 4 shaders — **concluída nesta máquina 2026-12-14:** 7 `tools/*.py` + 4 shaders extraídos literalmente das fences (contagens conferem, `py_compile` OK); pastas oficiais criadas (24 com `.gitkeep`; `sprints/` da raiz pulado — canônico em `GDD-UUH-TAPERA/sprints/`); `.gitignore` fundido com o template do Passo 1.2 (+`.env`); `project.godot` pré-existente **preservado** (não sobrescrito pelo mínimo do roteiro) + Input Map do Passo 1.4 (14 ações, script temporário apagado); GUT `9.7.1`/Terrain3D `1.1.0` validados (import+editor+GUT verdes); MPFB2/Sapling instalados via `extension install`, **habilitados persistentes** (`addon_enable`+save prefs — detalhes [UPD-003]) e validados em processo novo (HumanService importável; `curve.tree_add` ok). **Ressalva:** System Assets Pack do MPFB não verificado nesta máquina (data bundled 69,6 MB presente) — tratar na revalidação S0.2/`01.3`
* [x] `01.2` Gerar 10 texturas Noir, 5 terrenos, 4 floras e 5 kits arquitetônicos — **concluída nesta máquina 2026-12-14, sem ajustes nos scripts:** 30 PNG (`gen_textures --all --size 512`, exit 0); 15 arquivos de terreno (5 zonas × height16/splat/meta, exit 0; `z01_data/` do spike preservado); 4 GLB de flora (3 árvores via **Sapling real** + `fern_atlantic`, exit 0); 29 GLB de kits na distribuição oficial (5/5/7/5/7, exit 0). Validação: header `glTF` v2 de 33/33 GLB confere (magic/versão/comprimento), `godot_console --import` exit 0 sem erros, GUT smoke regressão 2/2. **Pendente validação visual/estética do Mestre Éder** (artefatos no repo; instruções de visualização apresentadas no fechamento da tarefa)
* [~] `01.3` Gerar 12 humanos `MPFB2` + 8 criaturas + 15 `.ogg` base e rodar `--import` — **Revalidação da Clara concluída nesta máquina 2026-12-14 (sem batch, sem áudio):** packs `makehuman_system_assets_cc0` (267 MB/CC0) + `hair02_ccby` (68 MB/CC-BY Elvaerwyn) baixados dos mirrors oficiais e extraídos no user-data do MPFB (6/6 assets localizados); Clara gerada isolada em `temp_assets/spike/` (MPFB real: **12.669 tris / 7 meshes / 53 ossos / 16 animações** vs. canônica 15.580 tris/10 meshes — renders comparativos em `temp_assets/spike/clara_*.png` + `clara_old_*.png`); **candidata NÃO promovida** (look casual azul perdeu para o preto+cap da iteração S0.3 — decisão estética aguarda refs de IA do Mestre em `REFERENCIAS-CONCEPT-ART/personagens/clara_lopez/`); **áudio reativado no plano via MECHA-ORCHESTRA ([UPD-022])** — spike S0.6 (falas/SFX/ambiente + escuta do Mestre) antecede o batch dos 15 `.ogg`; músicas pendentes de teste; atenção de orçamento: total 12.669 tris >meta 10k do futuro teste da 01.4 (afinar decimate de roupas/cabelo no batch) — detalhe [UPD-006]; **Dimitri Guerra base gerado nesta máquina 2026-12-15** (promovido a `assets/models/characters/`: 9.063 tris/53 ossos/16 anims; pele middleage + cabelo longo tingido c/ volume + tint vinho/preto; 3 ciclos MPFB vs fichas — braid01 e colar procedural rejeitados por evidência visual e removidos; renders `temp_assets/spike_dimitri/render_src_*.png`; aguarda validação visual do Mestre; tranças/tatuagem/colar/máscaras/olhos = refinamento) — detalhe [UPD-009]/[UPD-010]; **Clara Lopez recriada pelas novas refs em 2026-12-18 ([UPD-031])**: REF01 nova + Kits 1–3/Máscaras/Itens versionados; base promovida (cabelo bordô via `hair_flat` + `decimate_hair` 0,045 do gerador, outfit casual escuro; 9.796 tris/53 ossos/16 anims; jaqueta/cargo/bandoleira do Kit1 e cabelo-pixie são refinamento Camada 3) + hachura grossa no `uuh_noir_toon` — capturas em `evidencias/clara_teste_recriada/`; **Refs do Luiz Nero depositadas pelo Mestre em 2026-12-17** (2 JPEGs versionados, [UPD-023]; geração aguarda o gate visual — batch segue travado); **Mamba Black base gerado/promovido 2026-12-17** (5.507 tris/53 ossos/16 anims, 6/6 texturas ligadas no FBX embutido; crude tee sem logo tintada escura + cargo cortu inflada + biker boots (mistura punk do acervo; regata procedural rejeitada — deleção de mangas apaga o tronco) + afro01 `hair_bulge .82`; colete jeans/luvas/tatuagem/máscaras = refinamento) — detalhe [UPD-017]/[UPD-018]; **Luiz Nero base gerado/promovido 2026-12-17** (9.227 tris/53 ossos/16 anims, 6/6 texturas; terno escuro tintado + biker boots — cardigan longo rejeitado por render robe/transparente; máscaras abóbora/praga/slasher = acessórios) — detalhe [UPD-026]; **Lucrecia base gerada/promovida 2026-12-17** (9.300 tris/53 ossos/16 anims, 6/6 texturas; terno escuro tintado — cardigan rejeitado por render robe/transparente; máscaras coruja/corvo/shutter = acessórios) + **teste Godot do Dimitri** (uuh_noir âmbar/ciano, outline calibrado 0.00003) — detalhe [UPD-027]; **Dimitri REFEITO pelas novas fichas 2026-12-17** (9.383 tris/53 ossos/16 anims, 7/7 texturas; cabelo curto + polo escura + cargo inflada 12mm + biker boots — base de cabelo longo superada, refs antigas em `BKP-DIMITRI/`; floral/regata/tatuagem/pingente/máscaras = refinamento) — detalhe [UPD-028]; **Luiz Nero base gerado/promovido 2026-12-17** (9.227 tris/53 ossos/16 anims, 6/6 texturas; terno escuro tintado + biker boots — cardigan longo rejeitado por render robe/transparente; máscaras abóbora/praga/slasher = acessórios) — detalhe [UPD-019]; **Spike A `modelo_xyz` (2026-12-16, [UPD-012]):** targets granulares 11/11 + `Suits01` CC0 (terno Toigo) + `skin_paint` (poros/olhos/stubble) headless OK e deformação limpa — **NÃO promovido**: 10.984 tris >10k, rosto ainda liso, bugs de outline next_pass (blob preto) e de link de albedo no FBX; gate de pipeline com o Mestre pendente
* [ ] `01.4` Instalar `tests/visual_audit.gd`, criar `AssetShowcase.tscn` + `test_sprint01_assets_v2.gd`, validar Portão A & B, Commit Inicial & Push (`v1.01.0`)

## Sprint 02 — Core Base & `Player.gd` Definitivo
* [ ] `02.1` Implementar `EventBus.gd`, `SettingsManager.gd`, `StateMachine.gd` + `State.gd` e os 4 estados (`Idle`, `Walk`, `Sprint`, `Crouch`)
* [ ] `02.2` Implementar `Player.gd` & `Player.tscn` (câmera 360° OTS, 1ª pessoa, lanterna, fisiologia HP/Estamina/Fome/Sede/Sangramento/Tosse)
* [ ] `02.3` Conectar `AnimationPlayer` real dos `.glb`/`.fbx` com `LOOP_LINEAR`
* [ ] `02.4` Validar em `PlayerPlayground.tscn` (Portão A + B) + Commit & Push (`v1.02.0`)

## Sprint 03 — Sistemas UUH, 9 Personagens, Fórum & Proibição 1–9
* [ ] `03.1` Criar Resources e os 9 perfis `.tres` (`clara_lopez` a `kitsune_999`)
* [ ] `03.2` Implementar `TimeCycleManager.gd` (Lua Cheia), `SaveSystem.gd` e `ZoneRouter.gd`
* [ ] `03.3` Implementar `ProhibitionSystem.gd` (1–9) e `ForumSmartphoneUI`
* [ ] `03.4` Implementar `CharacterSelectUI.tscn` + validar Portão A & B + Commit & Push (`v1.03.0`)

## Sprint 04 — `Z01_CidadeTapera` Real: Hub Osasco Cyberpunk Neon
* [ ] `04.1` Implementar `TerrainLoader.gd` e `FloraScatter.gd`
* [ ] `04.2` Construir `Z01_CidadeTapera.tscn`
* [ ] `04.3` Implementar `HubNPC.gd` + `HubOverlayUI.gd` (RPG Social)
* [ ] `04.4` Validar Portão A & B + Commit & Push (`v1.04.0`)

## Sprint 05 — `Z02_CasaraoMorroVelho` Real: Desafio Inicial
* [ ] `05.1` Construir `Z02_CasaraoMorroVelho.tscn` sobre terreno `z02_morro_velho`
* [ ] `05.2` Implementar pisos podres, incêndio apagável e `SocialDisposition`
* [ ] `05.3` Implementar Troféu Noturno das 3 Fotos + pista rumo à Ferrovia
* [ ] `05.4` Validar Portão A & B + Commit & Push (`v1.05.0`)

## Sprint 06 — `Z03_EstacaoFerroviaria` Real: Paranapiacaba + Osasco
* [ ] `06.1` Construir `Z03_EstacaoFerroviaria.tscn` (locomotiva, vagões, galpões)
* [ ] `06.2` Implementar Casas de Máquinas + puzzle elétrico/comportas
* [ ] `06.3` Integrar Vigias Noturnos e Cães Ferais
* [ ] `06.4` Validar Portão A & B + Commit & Push (`v1.06.0`)

## Sprint 07 — `Z04_Catacumbas` Real: Galerias Fluviais & Criptas
* [ ] `07.1` Construir Z04 (`DungeonGraphGenerator`, `murky_water.gdshader`, válvulas)
* [ ] `07.2` Implementar bolsões de gás/mofo e criptas em profundidade crescente
* [ ] `07.3` Construir Cripta do Vampiro Colonial + túneis à Usina Atlântica
* [ ] `07.4` Validar Portão A & B + Commit & Push (`v1.07.0`)

## Sprint 08 — `Z05_UsinaAtlantica` Real & Bestiário Completo
* [ ] `08.1` Construir Z05 (barragem/turbinas + subníveis sci-fi/ditadura)
* [ ] `08.2` Implementar `ThreatDirector.gd` completo + Proibição Nível 9
* [ ] `08.3` Implementar Bestiário Completo (6 arquétipos de Fantasma, etc.)
* [ ] `08.4` Validar Portão A & B + Commit & Push (`v1.08.0`)

## Sprint 09 — Polimento Cartoon Noir, Áudio 3D, HUD & Release `v1.0.0`
* [ ] `09.1` Aplicar acabamento Cartoon Noir e polir `MainMenu`, HUD e `PlayerHUD`
* [ ] `09.2` Integrar `AudioDirector.gd` com os 22 `.ogg` + `OptionsMenuUI`
* [ ] `09.3` Regressão total Portão A + B nas 5 zonas (`>= 45 FPS` na Intel Iris Xe)
* [ ] `09.4` Limpar temporários, consolidar `PATCH-UPDATE.MD`, Commit Final & Tag `v1.0.0`

## Adendos Lote B/C — Trilhas TR-01…TR-30 & Sistemas V13 (detalhe atômico em `GDD-UUH-TAPERA/STATUS.MD` §2A)
* [ ] `C02` Sprint 02: humor/doença, verbos de investigação, portas por habilidade, forma bestial do Dimitri, arquitetura de trio
* [ ] `C03` Sprint 03: 32 habilidades, ranks/estrelas, trio por personagem, especiais, Fórum pós-troféu
* [ ] `C04–C09` Zonas/HUD/Áudio: economia Z01, POIs de trilha Z01–Z05, bandas de profundidade Z04, estratos Z05, HUD de humor/rank, Diário de trilhas, +7 cues de áudio (total 22 `.ogg`)
* [ ] `C09.5` Regressão de cadeias TR-01/TR-02 ponta a ponta (Clara × Raimundo), cobertura dos 155 troféus e FPS com trio

## Sprints de Produção (regra de fechamento)
* *(Cada Sprint termina obrigatoriamente com Testes Automatizados (Portão A) + Inspeção Visual/Gameplay (Portão B) + Registro em `CEREBRO/UPDATE.MD` (e no `PATCH-UPDATE.MD` do GDD quando aplicável) + Atualização deste Checklist e do `GDD-UUH-TAPERA/STATUS.MD` + Aprovação do Mestre Éder para Push no GitHub.)*
