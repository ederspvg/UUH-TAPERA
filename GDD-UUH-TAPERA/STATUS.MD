# STATUS.MD — Painel de Controle & Checkpoint Atômico (*UUH: As Ruínas de Tapera*)

> **PROTOCOLO DE RETOMADA PARA O ANTIGRAVITY:**
> 1. Leia este arquivo integralmente **antes** de propor ou executar qualquer tarefa.
> 2. Consulte `GEMINI.md` e `.agents/skills/uuh-tapera-gamedev/SKILL.md` (fonte canônica: `SKILL.MD` desta pasta) para regras de execução e economia de tokens.
> 3. Consulte `ESCOPO-GAME.MD` e abra **apenas** o arquivo `sprints/SPRINT-XX.MD` do Sprint ativo.
> 4. Execute **apenas** a próxima sub-tarefa marcada como `[ ]` na Seção 2.
> 5. Nunca marque um Sprint como concluído sem aprovar **Portão A (GUT)** + **Portão B (`tests/visual_audit.gd` + validação visual real)** definidos em `PLANO-DE-TESTE.MD`.
> 6. Ao concluir qualquer sub-tarefa (ou antes do fim dos tokens), atualize obrigatoriamente as Seções 1, 2 e 5 deste arquivo.

---

## 1. ESTADO ATUAL DA SESSÃO (PONTO DE RETOMADA)

* **Versão Alvo:** `v1.0` (`UUH-TAPERA` — Arquitetura Cartoon Noir Real)
* **Sprint Ativo:** `Sprint 01 — Fundação, Plugins & Oficina Cartoon Noir` (`sprints/SPRINT-01.MD`)
* **Sub-tarefa Atual:** `01.3 retomada sob a DIRETRIZ OFICIAL 2026-12-16 (CEREBRO/SPECS_ARTE.md): personagens semi-realistas Graphic Novel/Noir por aproximação (referência → dossiê textual → assets MPFB → textura 2D painterly → shader uuh_noir_*); a base do Dimitri é relida sob a nova régua (aproximação aceitável como base; refinamento = Camadas 3/4) — próximos: dossiês textuais Clara/Dimitri e aplicação das Camadas 3/4, depois o restante do batch (ver CEREBRO/STATUS_SESSAO.md + UPDATE [UPD-009..011])`
* **Status Geral:** `Sprint 01 em andamento: 01.1 e 01.2 concluídas (GUT smoke 2/2); 01.3 bloqueada na decisão de pipeline de personagens após reprovação do Dimitri MPFB; áudio .ogg adiado (ferramenta do Mestre em melhoria)`
* **Último Commit no GitHub:** `ver git log (main rastreia origin/main; repositório oficial: https://github.com/ederspvg/UUH-TAPERA.git)`
* **Status Portão A (GUT):** `Smoke verde (2/2 testes, 3 asserts) revalidado nas máquinas original e nova`
* **Status Portão B (Visual/Gameplay):** `PENDENTE — validação visual da 01.2 e do look final da Clara pelo Mestre; Dimitri MPFB reprovado pelo Mestre (renders em temp_assets/spike_dimitri/)`
* **Espaço Livre Estimado no SSD ("Hogwarts"):** `~56 GB livres (MANTER VIGILÂNCIA — limpar .blend/.wav/temp_assets após exports)`
* **Bloqueios Conhecidos:** `Nenhum (usar git -c http.sslBackend=openssl push no Windows se necessário)`

### Próxima Ação Exata ao Acordar
1. `git pull` (branch `main`) e ler este §1 + `CEREBRO/STATUS_SESSAO.md` + `CEREBRO/UPDATE.MD` [UPD-009]/[UPD-010].
2. **Direção decidida em 2026-12-16: pivô semi-realista por aproximação adotado** (`CEREBRO/SPECS_ARTE.md`; par `uuh_noir_*` + helper criados). Seguir o batch `01.3` sob ela: dossiê textual por referência → preset/seleção de assets MPFB → Camada 3 (textura painterly/ink) → Camada 4 (shader via helper). O spike de modelo externo fica como opção futura com critérios, não como pré-requisito.
3. Clara: refs `CLARA-LOPEZ-REF01..04` já depositadas em `REFERENCIAS-CONCEPT-ART/personagens/clara_lopez/`; concluir a adaptação do concept e a validação visual da `01.2` com o Mestre.
4. Só então seguir o batch `01.3` (11 humanos restantes + 8 criaturas; áudio por último, após a ferramenta do Mestre).
5. Atualizar este `STATUS.MD` (§§1, 2 e 5) ao concluir/descidir.

---

## 2. CHECKLIST ATÔMICO DOS SPRINTS (`UUH-TAPERA`)

### Sprint 01 — Fundação, Plugins & Oficina Cartoon Noir (`sprints/SPRINT-01.MD`)
* [x] `01.1` Criar `.gitignore`, diretórios `res://`, `project.godot` (`gl_compatibility` + Input Map), instalar `GUT` + `Terrain3D v1.1.0+`, validar `MPFB2` + `Sapling`, extrair `tools/*.py` de `FERRAMENTAS.MD` e salvar os 4 shaders
* [x] `01.2` Gerar 10 texturas Noir (`gen_textures.py`), 5 terrenos (`gen_terrain.py`), 4 floras (`gen_flora.py`) e 5 kits arquitetônicos (`gen_architecture.py`: `cidade_osasco`, `casarao_morro`, `ferrovia`, `galeria_catacumba`, `usina_atlantica`)
* [ ] `01.3` Gerar 12 humanos `MPFB2` (`<= 8k` tris, incl. máscara Raposa/Oni/Hannya de `kitsune_999`) + 8 criaturas *Metaballs* (`gen_characters.py`) + 15 `.ogg` base (`gen_audio.py`; +7 cues no Adendo C09.3) e rodar `--import` — **INÍCIO:** Dimitri base gerado/promovido (`assets/models/characters/dimitri_guerra.fbx`, 9.063 tris) após 3 ciclos MPFB vs fichas, **reprovado visualmente pelo Mestre Éder (2026-12-15)**; batch pausado até a decisão de pipeline (ver §1) — detalhe `CEREBRO/UPDATE.MD [UPD-009]/[UPD-010]`
* [ ] `01.4` Instalar `tests/visual_audit.gd`, criar `AssetShowcase.tscn` + `test_sprint01_assets_v2.gd`, validar Portão A & B, Commit Inicial & Push (`v1.01.0`)

### Sprint 02 — Core Base & `Player.gd` Definitivo (`sprints/SPRINT-02.MD`)
* [ ] `02.1` Implementar `EventBus.gd`, `SettingsManager.gd`, `StateMachine.gd` + `State.gd` e os 4 estados de movimento (`Idle`, `Walk`, `Sprint`, `Crouch`)
* [ ] `02.2` Implementar `Player.gd` & `Player.tscn` (câmera 360° resiliente *Over-the-Shoulder*, giro suave do corpo, Modo 1ª Pessoa ocultando `VisualRoot`, lanterna com shader cone, fisiologia HP/Estamina/Fome/Sede/Sangramento/Tosse)
* [ ] `02.3` Conectar `AnimationPlayer` real dos `.glb` com `LOOP_LINEAR` (`Idle`, `Walk`, `Run`, `Crouch`, `Aim_Flashlight`, `Injured_Limp`)
* [ ] `02.4` Validar em `PlayerPlayground.tscn` (Portão A: giro 180° + movimento invertido + troca de animações; Portão B: `visual_audit.gd`) + Commit & Push (`v1.02.0`)

### Sprint 03 — Sistemas UUH, 9 Personagens, Fórum & Proibição 1–9 (`sprints/SPRINT-03.MD`)
* [ ] `03.1` Criar Resources (`CharacterProfile`, `ItemData`, `LoreDocument`, `ForumPostData`, `TrophyData`) e os **9 perfis `.tres` completos** (`clara_lopez` a `kitsune_999`)
* [ ] `03.2` Implementar `TimeCycleManager.gd` (Dia/Noite + **Lua Cheia** para Dimitri), `SaveSystem.gd` e `ZoneRouter.gd`
* [ ] `03.3` Implementar `ProhibitionSystem.gd` (Níveis 1–9, advertências, multas R$1k/R$10k/R$2.5k, prisão 2h, máscaras) e `ForumSmartphoneUI` (posts dinâmicos, troféus e monetização individual dos 9)
* [ ] `03.4` Implementar `CharacterSelectUI.tscn` para os 9 personagens + validar Portão A & B + Commit & Push (`v1.03.0`)

### Sprint 04 — `Z01_CidadeTapera` Real: Hub Osasco Cyberpunk Neon (`sprints/SPRINT-04.MD`)
* [ ] `04.1` Implementar `TerrainLoader.gd` (`Terrain3D` `z01_cidade_osasco`) e `FloraScatter.gd` (`MultiMeshInstance3D`)
* [ ] `04.2` Construir `Z01_CidadeTapera.tscn` (hospedagens alugáveis, lojas neon, casas Paranapiacaba/Osasco, postes, cerca e saída para o Casarão/Serra)
* [ ] `04.3` Implementar `HubNPC.gd` + `HubOverlayUI.gd` (RPG Social: espiar conversas, subornar, intimidar, PCs abrindo Fórum UUH, loja/descanso)
* [ ] `04.4` Validar Portão A & B (`visual_audit.gd` em `Z01_CidadeTapera.tscn`) + Commit & Push (`v1.04.0`)

### Sprint 05 — `Z02_CasaraoMorroVelho` Real: Desafio Inicial (`sprints/SPRINT-05.MD`)
* [ ] `05.1` Construir `Z02_CasaraoMorroVelho.tscn` sobre terreno `z02_morro_velho` (fachada gótica + interior explorável)
* [ ] `05.2` Implementar pisos podres cedendo, fiação em curto causando incêndio apagável e `SocialDisposition` do Morador de Rua (hostil vs. pacífico)
* [ ] `05.3` Implementar Troféu Noturno das 3 Fotos (quadro escondido, esqueleto e faca dos anos 70) + pista rumo à Ferrovia
* [ ] `05.4` Validar Portão A & B (`visual_audit.gd` em `Z02_CasaraoMorroVelho.tscn`) + Commit & Push (`v1.05.0`)

### Sprint 06 — `Z03_EstacaoFerroviaria` Real: Paranapiacaba + Osasco (`sprints/SPRINT-06.MD`)
* [ ] `06.1` Construir `Z03_EstacaoFerroviaria.tscn` (terreno ferroviário, plataformas, **locomotiva abandonada**, vagões lacrados, galpões/armazéns, pontes, oficinas)
* [ ] `06.2` Implementar múltiplas Casas de Máquinas + puzzle elétrico/comportas e manifestos secretos
* [ ] `06.3` Integrar Vigias Noturnos (Níveis 1–4 ligados ao `ProhibitionSystem` + Guarda Florestal) e Cães Ferais
* [ ] `06.4` Validar Portão A & B (`visual_audit.gd` em `Z03_EstacaoFerroviaria.tscn`) + Commit & Push (`v1.06.0`)

### Sprint 07 — `Z04_Catacumbas` Real: Galerias Fluviais & Criptas (`sprints/SPRINT-07.MD`)
* [ ] `07.1` Construir `Z04_Catacumbas.tscn` (terreno mata/depressão, túneis nervurados + `DungeonGraphGenerator` + galerias fluviais com `murky_water.gdshader` e válvulas)
* [ ] `07.2` Implementar bolsões de gás/mofo (filtro de máscara + tosse sonora) e **criptas em profundidade crescente**
* [ ] `07.3` Construir nível fundo com a **Cripta do Vampiro Colonial** (alvo de Clara Lopez) + túneis conectando à Usina Atlântica
* [ ] `07.4` Validar Portão A & B (`visual_audit.gd` em `Z04_Catacumbas.tscn`) + Commit & Push (`v1.07.0`)

### Sprint 08 — `Z05_UsinaAtlantica` Real & Bestiário Completo (`sprints/SPRINT-08.MD`)
* [ ] `08.1` Construir `Z05_UsinaAtlantica.tscn` (barragem/turbinas + subníveis *sci-fi*/ditadura com `retro_computer_terminal`, prisões, câmaras de teste e `armored_vault_safe` de Samir)
* [ ] `08.2` Implementar `ThreatDirector.gd` completo + Proibição Nível 9 + `ThreatActorBase` com `.glb` orgânicos animados
* [ ] `08.3` Implementar Bestiário Completo (**Jacarés Mutantes**, **Homens-Anfíbios**, **Lobisomens** + surto Lua Cheia, **Chupa-Cabras**, **Onças/Suçuaranas**, **Vampiro**, **Fantasmas (6 arquétipos)**, **Andarilhos/Ermitões** e Aliados UUH)
* [ ] `08.4` Validar Portão A & B (`visual_audit.gd` em `Z05_UsinaAtlantica.tscn`) + Commit & Push (`v1.08.0`)

### Sprint 09 — Polimento Cartoon Noir, Áudio 3D, HUD & Release `v1.0.0` (`sprints/SPRINT-09.MD`)
* [ ] `09.1` Aplicar acabamento Cartoon Noir (`toon_comic_noir.gdshader` + `outline_inverted_hull.gdshader`) e polir `MainMenu`, HUD minimalista e `PlayerHUD`
* [ ] `09.2` Integrar `AudioDirector.gd` completo com os `22 .ogg` (15 base + 7 cues de trilha do Adendo C09.3) + `OptionsMenuUI` (acessibilidade e resolução Iris Xe)
* [ ] `09.3` Executar regressão total Portão A (100% GUT) + Portão B (`visual_audit.gd` nas 5 zonas) medindo `>= 45 FPS` na Intel Iris Xe
* [ ] `09.4` Limpar temporários, consolidar `PATCH-UPDATE.MD`, Commit Final & Tag `v1.0.0` no GitHub

---

## 2A. LOTE B/C — TRILHAS (TR-01…TR-30) & SISTEMAS V13 (`TRILHAS.MD`, `GDD.MD` §3.3–§7)

> **Documentação concluída (não altera o Sprint ativo da §1):** [x] catálogo TR-01…TR-30 detalhado com 127 sub-tramas · [x] `ADAPTACAO-CASOS.MD` (70 casos, não-implementação) · [x] `GDD.MD` §7 com 156 linhas de troféus · [x] sistemas canônicos (§3.3 ranks/trio, §3.4 matriz 32, §4.4 máscaras, §4.5 humor, §6.1 Lua Cheia/amnésia). A implementação abaixo entra **dentro** dos sprints (adendos C02/C03), sem renumerar 01–09.

> **Mapa espacial revisado (V8, 2026-12-14):** `mapa-level-design-tapera.json` revisto (Passo G) + leitura humana em `MAPA-REVISAO-V8.MD` — redistribuição de POIs (nó NW novo), Ramal espalhado (Casas de Máquinas/núcleos de alojamento), rede viária, hidrografia e grafo subterrâneo. Âncoras TR-01 preservadas (Alojamento nº8 em (41,25), Casa nº7 em 44..49/38..44). Registro: `CEREBRO/UPDATE.MD [UPD-004]`.

### Spikes pré-Sprint 01 — `01.0` em `sprints/SPRINT-01.MD` (executar **antes** de `01.1`)
* [x] `S0.1` PATH do Blender 5.3 (`blender --version` + `godot --version` 4.8 conferidos em ambiente renovado)
* [x] `S0.2` MPFB2 no Blender 5.3: extensão + pack-base CC0 instalados; **Clara vestida gerada headless** (casualsuit/sapatos/cabelo via `add_mhclo_asset`, API com `race` adaptada, GLB exportado e render conferido — pele/rosto pintados ficam no `S0.3`; showcase formal no Godot fica p/ `01.4`) — **revalidada tecnicamente na nova máquina 2026-12-14** (packs CC0/CC-BY instalados, Clara regenerada isolada e renderizada; look candidato não promovido — ver `CEREBRO/UPDATE.MD [UPD-006]`)
* [ ] `S0.3` Pele/rosto — **parcial:** skin GAMEENGINE aplicada e conferida (tom natural) + **cabelo `elvs_that_80s_babe_hair` (CC-BY Elvaerwyn) testado/promovido com tint roxo** + **binding correto via FBX** (GLB deformava — formato canônico de personagens agora é `.fbx`) + **morphs assadas antes do Decimate** (pivôs conferidos por auditoria; `shape_key_clear` aposentado); sobrancelhas/cabelo pós-Decimate, pintura facial sobre o UV espelhado e eixos do `bake_animations` seguem pendentes; **iteração estilo-Clara promovida** (outfit preto + cap procedural + cabelo roxo + flare — ver `[SPIKE-01.0]` em `PATCH-UPDATE.MD`; correções finas entram na geração em batch da `01.3`/animação da Sprint 02)
* [x] `S0.4` Terrain3D **v1.1.0 build Godot 4.8** (AssetLib) + terreno `z01` em `gl_compatibility` com FPS medido — **feito:** addon instalado + plugin habilitado (editor headless exit 0, zero erro de GDExtension); terreno Z01 importado (`assets/terrain/z01_data/`, 9 regiões; altura do centro 5,051 m vs 5,042 m do meta); splat visível; **FPS na Iris Xe 1280×720: 31,9 @100% / 101,7 @85% de escala 3D** (portão ≥45 com a escala sancionada — default candidato no Sprint 04). Ver `[SPIKE-01.0]`/S0.4 em `PATCH-UPDATE.MD`
* [x] `S0.5` GUT no 4.8: smoke test de 2 asserts verde via `gut_cmdln.gd` headless (senão, runner próprio) — **feito:** GUT **v9.7.1** instalado (`addons/gut/`, plugin habilitado); `tests/test_spike_smoke.gd` (2 testes/3 asserts: identidade do projeto + 9 regiões do terreno Z01) **verde headless (exit 0, 2/2, 0,41 s)**; config canônica em `.gutconfig.json` (paths `res://` não vão para argv do PowerShell). Ver `[SPIKE-01.0]`/S0.5 em `PATCH-UPDATE.MD`
* [ ] `S0.6` Áudio: gerar o banco atual em `temp_assets/audio_spike/`, escutar os 3 loops (corte/fadiga) e registrar o gate — desenho final no Adendo C09.6 (Via A procedural; Via B ACE-Step só se passar em tempo/licença/qualidade nesta máquina)

### Implementação — Sprint 02 (Adendo C02 em `sprints/SPRINT-02.MD`)
* [ ] `C02.1` Estender a fisiologia do `Player.gd`: humor (`mood_state`), doença/contaminação, rastro de sangue, mãos ocupadas (bolinha anti-stress) e amuleto pessoal
* [ ] `C02.2` Verbos de investigação no `Player`: cavar/buscar, inspecionar/comparar, ler documento cifrado e escutar — sempre via `EventBus` (`clue_unlocked`/`interaction_triggered`)
* [ ] `C02.3` Portas por habilidade sem trava de trilha: `has_ability(id)` como bônus/rota (nunca pré-requisito do caminho principal)
* [ ] `C02.4` Forma bestial do Dimitri na Lua Cheia (ganchos de sentidos/velocidade, bloqueio de precisão e ataque automático) + gancho `can_record_progress=false` (amnésia)
* [ ] `C02.5` Arquitetura de trio: `CompanionFollower.gd` (IA seguidora) + troca de controle com fisiologia individual preservada; orçamento de performance/FPS
* [ ] `C02.6` Testes do adendo: Portão A (humor, forma bestial, trio) + Portão B (`PlayerPlayground` com trio) antes de fechar o Sprint 02

### Implementação — Sprint 03 (Adendo C03 em `sprints/SPRINT-03.MD`)
* [ ] `C03.1` Recursos: `CharacterProfile.ability_ids`/alinhamentos/amuleto; `ItemData` de máscaras; `TrophyData.stars/trail_id/clue_flag/unlocks_special_id`
* [ ] `C03.2` Catálogos de dados: 32 habilidades (`AbilityCatalog`), alinhamento de máscaras e itens de desbloqueio dos especiais (Raposa/França/bushcraft)
* [ ] `C03.3` `SaveSystem`: estrelas/rank por personagem, trio por personagem, especiais desbloqueados, contatos, `trail_flags`/sub-tramas entregues e `can_record_progress()` (amnésia)
* [ ] `C03.4` Regras: rank a cada 25★ (F→S), trio no Rank E (50★), especial = Rank C em todos os 6 normais + item de lore
* [ ] `C03.5` `ForumSmartphoneUI`: pós-troféu com estrelas, contatos/comentários de outros personagens e frase de GPS com adjetivo do humor
* [ ] `C03.6` `CharacterSelectUI`: travas dos especiais com requisitos visíveis e montagem/edição de trio a partir do Rank E
* [ ] `C03.7` Testes do adendo: fronteiras 24/25★ e 49/50★, duplo requisito dos especiais, amnésia sem persistência, frase de GPS

### Implementação — trilhas por zona (adendos escritos nos Sprints 04–09; `FERRAMENTAS.MD` §10 e `PLANO-DE-TESTE.MD` §5 também concluídos neste lote)
* [ ] `C04.1` Economia do mapa na Z01: 7 `shop_id` (COM_SW_*) c/ catálogos, hospedagens 40/75/90/320/480, itens de humor e Máscara de Anúbis bloqueada por flag
* [ ] `C04.2` POIs de trilha na Z01: Spawn Rodoviária, fofoca do Shopping, Biblioteca, cova 337/mausoléu 09 (portão noturno), Lan House, Escola, Drive-in, Casa Confiscada, Relógio da Matriz, bueiros — renomear o informante “Zé do Beco” p/ Seu Antero
* [ ] `C05.1` Z02: renomear os 3 alvos p/ TR02-01/TR08-02/TR08-03 + lista de compras documental (TR08-01)
* [ ] `C05.2` Z02: quadro em 2 camadas (foto → pergaminho sob luz rasante → fragmento do verso)
* [ ] `C05.3` Z02: porão com porta de ferro (exige a chave TR01-11) → bunker Z −2 → bueiro p/ os esgotos
* [ ] `C06.1` Z03: oficina da Casa de Máq. 7 (bancada→página c/ fantasma martelando) e porão/cofre (senha `serra-337`)
* [ ] `C06.2` Z03: nicho do Alojamento nº 8 (diário + carta), manifesto do Pátio (TR03-02), tags UV da Laura p/ qualquer personagem
* [ ] `C06.3` Z03: galpão do Sindicato + livro-caixa, Torre do Espectro (TR-10), estações seladas (TR-28) e Máscara de Raposa no Alojamento nº 3 (flag de desbloqueio)
* [ ] `C07.1` Z04: bandas de profundidade −1…−5/−6…−10/−11…−13 no `DungeonGraphGenerator`/`CryptChamber`
* [ ] `C07.2` Z04: `GhostActor.gd` com os 6 arquétipos (Visual some sob luz; Sonoro nunca visível; Perigoso/Rancoroso/Inofensivo por regra)
* [ ] `C07.3` Z04: cripta de Joaquim Gonzalez selada pelos 3 selos de TR-02 (dormant sem eles, nunca trava por personagem)
* [ ] `C07.4` Z04: POIs de superfície (Cabana Norte/Bunker NE, Vale da Névoa, Cemitério da Serra, Mirante) + Câmera do Fundo e Cinema Enterrado nas bandas profundas
* [ ] `C08.1` Z05: subsolo em 3 estratos com elevadores-portão (estrato 3 só com os 3 especiais — `can_access_stratum`)
* [ ] `C08.2` Z05: POIs por estrato (escritório comparativo, Sala das Bombas, contenção, Enfermaria TR-30, darkroom TR-21, alcovas do Karim)
* [ ] `C08.3` Z05: `SPAWN_WEIGHTS` do `ThreatDirector` por território (matriz `TRILHAS.MD` §4 em dados) + gatilhos homogêneos do Serial
* [ ] `C09.1` HUD: humor (texto+cor), rank/estrelas e retratos do trio a partir dos sinais existentes
* [ ] `C09.2` Smartphone: aba Diário/Jornal listando TR-01…TR-30 derivada de `trail_flags` (só leitura)
* [ ] `C09.3` Áudio: +7 cues de trilha (banco 22 `.ogg`) e varredura das contagens em ESCOPO/STATUS/Sprints 01–09
* [ ] `C09.5` Regressão: cadeias TR-01/TR-02 ponta a ponta, qualquer-personagem (Clara × Raimundo), cobertura dos 155 troféus e FPS com trio (≥45 Iris Xe)

---

## 3. INVENTÁRIO DE ASSETS (`FERRAMENTAS.MD`)

| Categoria | Gerador | Status | Destino |
| :--- | :--- | :---: | :--- |
| Texturas Noir `512x512` (`10 presets`) | `tools/gen_textures.py` | `[x] Gerado 2026-12-14 (30 PNG; validação visual do Mestre pendente)` | `res://assets/textures/` |
| Terrenos 16-bit + Splat + Meta (`5 zonas`) | `tools/gen_terrain.py` | `[x] Gerado 2026-12-14 (15 arquivos; z01_data do spike preservado)` | `res://assets/terrain/` |
| Flora Mata Atlântica (`Sapling`/Orgânico) | `tools/gen_flora.py` | `[x] Gerado 2026-12-14 (4 GLB; árvores via Sapling real)` | `res://assets/models/flora/` |
| Arquitetura Real (`5 kits` base + módulos de POI do Adendo §10.1) | `tools/gen_architecture.py` | `[x] Gerado 2026-12-14 (29 GLB 5/5/7/5/7)` | `res://assets/models/kits/` |
| Humanos (`MPFB2` `<= 8k`) + Criaturas (`Metaballs`) | `tools/gen_characters.py` | `[ ] Pendente` | `res://assets/models/characters/` |
| Shaders `gl_compatibility` (`4 shaders`) | `FERRAMENTAS.MD` Seção 8 | `[x] Salvos na 01.1 (2026-12-14; probe de carga 4/4 OK)` | `res://assets/shaders/` |
| Trilhas & SFX Matemáticos (`15 .ogg` base + 7 cues de trilha = 22) | `tools/gen_audio.py` (Adendo §10.3 p/ as +7) | `[ ] Pendente` | `res://assets/audio/` |

---

## 4. COMANDOS OFICIAIS DE VALIDAÇÃO (PORTÃO A & B)

* **Portão A (GUT Headless):**
  ```powershell
  godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
  ```
* **Portão B (Auditoria Visual & Gameplay Real — substituir `<cena>` pela cena do Sprint):**
  ```powershell
  godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/hub/Z01_CidadeTapera.tscn
  ```

---

## 5. HISTÓRICO RECENTE DE SESSÕES (MANTER AS 5 ÚLTIMAS)

| Data/Hora | Sprint/Tarefa | Resumo do Que Foi Feito | Próximo Passo Deixado |
| :--- | :--- | :--- | :--- |
| `2026-12-09` | `Setup Inicial UUH-TAPERA` | Novo repositório `UUH-TAPERA` criado com `GEMINI.md`, `SKILL.md`, `LORE.MD`, `GDD.MD`, `FERRAMENTAS.MD` (Cartoon Noir), `PLANO-DE-TESTE.MD`, `ESCOPO-GAME.MD` e `STATUS.MD`. | Executar `Sprint 01 — 01.1` (`sprints/SPRINT-01.MD`). |
| `2026-12-14` | `Sprint 01 — 01.1+01.2 (CG999, nova máquina)` | Ambiente regularizado (Godot 4.8, Blender 5.3 no PATH, uv/Krita/GIMP/Audacity); `01.1` completa (tools/shaders/Input Map/MPFB2+Sapling habilitados); `01.2` completa (30 texturas, 15 terrenos, 4 flora Sapling, 29 kits; GUT smoke 2/2). Detalhe canônico: `CEREBRO/STATUS_SESSAO.md` + `CEREBRO/UPDATE.MD`. | Validação visual do Mestre Éder sobre os artefatos da `01.2`; depois `01.3` (verificar System Assets Pack do MPFB antes do batch). |
| `2026-12-15` | `Sprint 01 — 01.3 parcial (Dimitri) + retomada Caso A (CG999)` | Pull `808833e` sincronizado; ambiente Caso A auditado nesta máquina (fix `cwd` MCP, GUT 2/2); Dimitri gerado das 4 fichas e iterado em 3 ciclos MPFB (pele middleage, cabelo longo c/ volume, tint vinho/preto; `braid01`/colar rejeitados por evidência visual) — **reprovado visualmente pelo Mestre**; FBX+texturas promovidos e commitados p/ retomada noutra máquina. Detalhe: `CEREBRO/UPDATE.MD [UPD-008..010]`. | Decidir o pipeline de personagens (estética MakeHuman vs modelo externo via spike com critérios) **antes** de continuar a `01.3`; refs da Clara já na pasta aguardando adaptação/validação do Mestre. |
| `2026-12-16` | `Direção de arte — pivô oficial (CG999)` | **Decisão do Mestre: personagens deixam o cartoon exagerado e adotam 3D semi-realista Graphic Novel/Noir por aproximação** (referência → dossiê textual → MPFB2 → textura 2D → shader `uuh_noir_*`); `SPECS_ARTE.md` oficializada, GDD/FERRAMENTAS §6/§8.0/SKILL/PLANO/REFERENCIAS atualizados, skills ajustadas (`floss-tech-artist` + cópia canônica `urbex-3d-pipeline`), shaders+helper criados. Batch `01.3` destravado sob a diretriz; spike externo vira opção futura com critérios. | Aplicar Camadas 3/4 (dossiês + textura painterly/ink + `uuh_noir` via helper) em Clara/Dimitri e seguir o batch `01.3`. |
| `2026-12-16` | `Integração entre máquinas (CG999)` | Merge diretriz semi-realista (C:, [UPD-015]) + retomada Caso A D: ([UPD-011]) + Spike A iters 1–3 ([UPD-012..014], MATFIX/targets/skin_paint/learning_anime_hair, 7.761 tris, gate pendente). Teste da Clara (C:) corrigiu o pipeline FBX (exporter em pé/metros + materiais canonizados embutidos 6/6; outline inverted-hull segue blobando em FBX skinnado nas duas máquinas). Dimitri regenerado com exporter corrigido. | Gate visual do Mestre sobre Spike A + Clara/Dimitri sob a diretriz; portar tecnologia aprovada ao `gen_characters.py` e seguir a `01.3` **sem áudio** (API do MECHA em revisão). |