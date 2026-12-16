# PATCH-UPDATE.MD — Registro de Correções, Refatorações & Lições Aprendidas (*UUH-TAPERA*)

> **PROTOCOLO OBRIGATÓRIO PARA O ANTIGRAVITY:**
> 1. Sempre que um teste de **Portão A (GUT)** ou **Portão B (`tests/visual_audit.gd`)** falhar, um comando de `FERRAMENTAS.MD` quebrar, ou o **Godot MCP / Blender** acusar erro de cena, tipagem, colisão ou performance, **registre a correção aqui antes de avançar no `STATUS.MD`**.
> 2. **NUNCA** apague ou sobrescreva patches anteriores; sempre anexe um novo bloco em ordem crescente (`PATCH-001`, `PATCH-002`, ...).
> 3. Cada entrada deve incluir obrigatoriamente a **Regra Preventiva** para consolidar futuras revisões de `ESCOPO-GAME.MD` e `FERRAMENTAS.MD`.
> 4. **PROIBIDO** alterar ou enfraquecer um teste para esconder um bug real.

---

## 1. LIÇÕES PREVENTIVAS HERDADAS (NÃO REPETIR EM `UUH-TAPERA`)

* **[HERDADA-01] Blender Headless & Datablocks:** Nunca manter referências diretas a `Material`, `Image` ou `Mesh` através de `bpy.ops.wm.read_factory_settings(...)`; sempre usar funções fábrica após `reset_scene()`, guarda `if not mat.use_nodes:`, `"Specular IOR Level"` e `--python-exit-code 1`.
* **[HERDADA-02] DSP com `scipy.signal.butter`:** Passar apenas frequências de corte escalares constantes por estágio IIR; modular LFO por crossfade entre bandas pré-filtradas.
* **[HERDADA-03] Input Event-Driven vs. API Pública:** Toggles/holds com API pública (`set_first_person_mode`, `set_flashlight_enabled`) pertencem ao `_unhandled_input()`, nunca sobrescritos por polling no `_physics_process()`.
* **[HERDADA-04] Prioridade FSM de IA & `RigidBody3D`:** Reações sensoriais secundárias (`_on_flash_detected`, `_on_sound_heard`) nunca interrompem `Chase`, `Flee` ou `Stunned`. Impulsos em `RigidBody3D` exigem `CollisionShape3D`, `sleeping = false` e `await physics_frame` nos testes.
* **[HERDADA-05] Fim do "Teatro do `--headless`":** Nunca aprovar fase apenas por `assert_not_null` em plano vazio ou personagem sem `AnimationPlayer` tocando. Exigir sempre rotação de câmera 360°, captura resiliente de mouse, animação real e cenário 3D real no Portão B (`tests/visual_audit.gd`).

---

## 2. ÍNDICE RÁPIDO DE PATCHES (`UUH-TAPERA`)

| ID | Data | Sprint | Categoria | Resumo do Problema & Correção | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PATCH-000` | `Exemplo` | `Sprint 01` | `Template` | Modelo de referência (não conta como bug real) | `Referência` |

---

## 3. TEMPLATE OFICIAL DE REGISTRO (COPIAR E PREENCHER)

```markdown
### [PATCH-XXX] <Título Curto e Objetivo do Problema>
* **Data/Hora:** YYYY-MM-DD HH:MM
* **Sprint / Sub-tarefa:** Sprint XX — XX.Y
* **Categoria:** `GDScript` | `Cena/MCP` | `Blender/Tools` | `Áudio/Textura` | `Portão A (GUT)` | `Portão B (Visual)` | `Performance/Iris Xe`
* **Commit Relacionado:** `<hash ou pendente até fim do sprint>`

#### 1. Sintoma Observado
* Cole a mensagem exata de erro do console Godot/GUT/Blender/visual_audit.gd ou descreva a falha visual nos screenshots.

#### 2. Causa Raiz
* Explique tecnicamente por que o erro aconteceu.

#### 3. Correção Aplicada (Arquivos & Scripts)
* **Arquivos modificados:**
  * `res://caminho/do/script.gd`
  * `tools/script_afetado.py` (se aplicável)
* **Resumo técnico / Trecho corrigido:**
  ```gdscript
  # Cole aqui apenas a função ou trecho crítico corrigido para rastreabilidade
  ```

#### 4. Validação Pós-Correção (Portão A + Portão B)
* **Comando Portão A:** `godot --headless -s addons/gut/gut_cmdln.gd ...` -> `PASS`
* **Comando Portão B:** `godot --path . -s res://tests/visual_audit.gd ...` -> `PASS`

#### 5. Regra Preventiva
* O que deve ser atualizado em `ESCOPO-GAME.MD`, `FERRAMENTAS.MD` ou `sprints/SPRINT-XX.MD` para que este problema nunca se repita.
```

---

## 4. HISTÓRICO DE PATCHES APLICADOS (`UUH-TAPERA`)

*(Abaixo desta linha o Antigravity deve anexar cronologicamente todos os patches reais encontrados durante o desenvolvimento de `UUH-TAPERA`.)*

### [SPIKE-01.0] S0.1 PATH + S0.2 MPFB2 vestida (Blender 5.3.0 / Godot 4.8)
* **Data/Hora:** 2026-12-13 (sessão de execução dos spikes)
* **Sprint / Sub-tarefa:** Sprint 01 — `01.0` (S0.1 concluído · S0.2 corpo provado, S0.3 pele/rosto pendente)
* **Categoria:** `Blender/Tools`

#### 1. Sintoma Observado
* `blender` fora do PATH (comandos dos sprints falhariam); MPFB2 ausente; 1ª rodada do spike: `KeyError: 'race'` no `create_human`, `find_asset_absolute_path("female_casualsuit01")` = `None`, Decimate recusado (“mesh with shape keys”), engine `"BLENDER_EEVEE_NEXT"` inexistente no 5.3.

#### 2. Causa Raiz
* API atual do MPFB (build 20261010, instalada via CLI `extension install -s -e mpfb` após habilitar `use_online_access`) exige `race` no dict macro; o fragmento de busca de asset precisa do sufixo `.mhclo`; o basemesh carrega shape keys de targets; no Blender 5.3 a engine se chama `BLENDER_EEVEE`.

#### 3. Correção Aplicada (Arquivos & Scripts)
* **Instalado:** MPFB (extensions.blender.org) + pack-base CC0 `makehuman_system_assets_cc0.zip` (280.737.770 bytes, 517 entradas, `testzip=None`) extraído p/ `...\extensions\.user\blender_org\mpfb\data` (licenças CC0 por asset na página do pack).
* **`FERRAMENTAS.MD` §6 (código canônico):** macro via `TargetService.get_default_macro_info_dict()` + `race_dict` por preset (Mamba = african); roupas via `HumanService.add_mhclo_asset(find_asset_absolute_path("<nome>.mhclo"), ..., asset_type=...)` com outfit default por gênero; `shape_key_clear()` antes do Decimate; ratio do corpo 0,28→**0,20** (o spike mediu 10.352 tris no corpo); material de pele do preset substituindo o slot 0 (o default exportava branco/sem material).
* **Ambiente:** PATH de usuário com Blender 5.3 (atrás do shim do Godot 4.8) — `blender --version`/`godot --version` conferidos.
* **Artefato do spike:** `assets/models/characters/clara_lopez.fbx` (14,7 MB com texturas MPFB embutidas; 5 meshes, 8 animações, rig de 53 ossos) + render de conferência em `temp_assets` do spike.

#### 4. Validação Pós-Correção (Portão A + Portão B)
* **Spike Blender:** exit 0 — Clara gerada **vestida** (casualsuit+jeans, sapatos, cabelo `long01`), `bake_animations OK` no 5.3, GLB exportado, render conferido visualmente (silhueta vestida legível; **pele/rosto ainda brancos** → escopo do S0.3).
* **Pendência:** import visual no Godot/Showcase formal fica p/ a `01.4` (o `.glb.import` é gerado na varredura do editor).

#### 5. Regra Preventiva
* Antes de gerar qualquer humano em batch: rodar o probe de API (assinaturas de `create_human`/`add_mhclo_asset`) e conferir a contagem de tris **por mesh** — nunca confiar no ratio fixo antigo. Personagem final sem roupa/textura de pele segue proibido (decisão do Mestre).

#### Atualização S0.3 — pele aplicada; sobrancelha/cabelo pós-Decimate pendentes
* **Aplicado e conferido:** `HumanService.set_character_skin(young_caucasian_female.mhmat, skin_type="GAMEENGINE")` antes das roupas → pele com tom natural nos renders (close-up e corpo inteiro); olhos do MPFB já leem como formas gráficas escuras.
* **Defeito mapeado (2 iterações):** sobrancelhas/cílios adicionados **depois** do Decimate falham (“Cannot refit”); adicionados **antes**, somem sob a superfície decimada. Cabelo `long01`/`bob01`/`short01`: laterais/traz aparecem, o topo do couro cabeludo fica visível (fit sobre o corpo decimado). UV do rosto é **espelhado** (centroides L/R sobrepostos) — pintura procedural de feições exige calibração pela ilha espelhada, não pela projeção frontal.
* **Correção canônica já aplicada na §6:** outfit default inclui `eyebrow005`/`eyelashes01`; malhas de sobrancelha/cílio/cabelo **fora** do Decimate. **Restante p/ fechar o S0.3 na geração em batch (01.3):** deslocar cabelo/sobrancelhas alguns mm para fora após o fit (ou fit pós-decimate sem refit) e aplicar a skin do pack por preset (`skin_mhmat` jovem/middleage por etnia/sexo). GLB S0.3 (17,8 MB) já está em `assets/models/characters/clara_lopez.fbx` por ser o melhor conjunto atual (roupa+pele+malhas presentes), com a pendência visual registrada aqui.

#### Correção FBX (feedback visual do Mestre — viewer online)
* **Sintoma:** no viewer, o GLB (`Aim_Flashlight`) mostra braço esticado e corpo em “vestido”; diagnóstico no Blender confirmou: GLB reimportado em repouso já nasce deformado (plain/decimate/shapeclear/export-copy — **todas** deformam igual), enquanto o **FBX reimporta com proporções corretas**.
* **Causa:** o exporter glTF do Blender quebra o binding deste rig `game_engine` do MPFB (inverse-bind incompatíveis); o FBX (caminho documentado MPFB→Godot) preserva.
* **Correção aplicada:** personagens/criaturas exportam **FBX** (`export_fbx` na §6, com alias `export_glb`); caminhos `assets/models/characters/*.glb`→`*.fbx` nos Sprints 01–08 (cenários/kits estáticos seguem GLB); GLB deformado movido p/ arquivo do spike e `clara_lopez.fbx` (vestida, 4,9 MB) promovido ao projeto. **Lição `.fbm`:** o FBX exportado com `path_mode="COPY"` leva as texturas numa pasta `<nome>.fbm` ao lado — copiar/mover **os dois juntos** p/ `assets/` (FBX sozinho importa sem textura no Godot/Blender).
* **Regra preventiva:** todo modelo skinned novo passa por reimportação de conferência (rest pose) antes de entrar em `assets/`; pose de animação conferida em render — o `bake_animations` procedural atual gira ossos nos eixos locais errados do rig MPFB (braços em Aim/Walk saem diagonais/esticados): animação final de gameplay deve vir de retarget (Mixamo/Quaternius) ou de bake em eixo de mundo **validado por render**, nunca do Euler cru.

#### Atualização estilo — Clara na direção da referência (S0.3 iter. 2)
* **Iteração 1 (elegantsuit):** paleta escura certa, mas o asset é camisa listrada + **saia** — descartado.
* **Iteração 2 (atual, promovida):** `female_casualsuit01` com materiais **recoloridos p/ preto** (some o logo azul), cabelo `long01` recolorido **roxo-escuro**, **cap procedural** (copa+aba em BMesh, grupo `head`) e **flares procedurais** nas canelas (grupo `calf_*`, mantos abertos) — silhueta preta/cap/roxo próxima da folha de referência a distância de gameplay, com pele natural.
* **Iteração final do spike (promovida, hash `B50C4DE3…`):** cap reposicionado (menor/mais alto, aba frontal), mochila **menor e escura** (também aplicada no código canônico da §6), cabelo/sobrancelha **fora do Decimate**. Tentativa de mangas-cone descartada (tábuas flutuantes ao lado dos braços — manga de jaqueta só com modelagem dedicada no batch). **Restam p/ 01.3:** folga ombro/colinho (decimar roupa junto ou fit pós-decimate), hairline frontal do `long01` (assets seguintes: `bob02/ponytail01` ou shell frontal), sobrancelhas enterradas pós-Decimate (deslocar p/ fora após o fit), flare como cunha atrás da canela (mesmo preto da calça + raio maior no pé).
* **Defeitos restantes (batch 01.3):** buraco no colarinho (fit da roupa sobre o corpo decimado abre o decote), cap alto/pequeno no close-up, flare como cunha atrás da canela, sobrancelhas ainda sumidas. Correções de batch já mapeadas: não decimar o corpo antes do fit das roupas (ou refit sem deformar), deslocar cabelo/sobrancelhas para fora após o fit, flare com o mesmo preto da calça e raio maior no pé.
* **Sobre image-to-3D (Meshy):** a folha 4-vistas com câmera na mão foi o motivo do prop fundido/deformações do modelo gerado; sem assinatura não há download do FBX utilizável e não há equivalente opensource viável nesta máquina (TripoSR/Hunyuan3D/TRELLIS pedem GPU/CUDA). O caminho MPFB+customização acima é o funcional e gratuito — a textura 2D das roupas do pack já entrega o read estilizado.
* **Causa-raiz dos pivôs (diagnosticado a pedido do Mestre, print do Blender):** com `detailed_helpers=False`, o `create_human` **exclui os grupos `joint-*`** e as estratégias `CUBE` do rig caem nas `default_position` do JSON (esqueleto a ~0,35× da malha: pelve em z=0,056, ombro em z=0,50) — por isso **toda** rotação esticava e o esqueleto aparecia deslocado no FBX importado. **Correção:** `detailed_helpers=True, extra_vertex_groups=True` (já aplicada na §6); verificado por reimportação FBX — Walk agora anda com passada plausível e sem estiramento. Persistem folgas de ombro/pescoço pós-Decimate (batch 01.3) e o Aim fraco do bake Euler (retarget na Sprint 02).
* **Causa-raiz complementar (auditoria E1/E3):** o `shape_key_clear()` que usávamos para decimar **apagava as morphs do macro** e revertia a malha ao basis genérico — os ossos (ajustados às coordenadas morfadas) ficavam ~12% deslocados da malha final (fator medido ≈0,88 em todas as juntas), o que também alimentava a deformação do GLB. **Correção definitiva:** assar as morphs na base (`meshes.new_from_object(evaluated)`) antes do Decimate — aplicada na §6. Verificação: pivôs conferidos contra os centroides `joint-*` da malha morfada, Walk do FBX reimportado com passada plausível e Clara final (outfit preto + cap medido pela bbox da cabeça + flare ao longo da canela) promovida ao projeto.
* **Iteração cabelo 80s (a pedido do Mestre):** pack `hair02` (68 MB, **CC-BY Elvaerwyn** — crédito registrado na §10.2) instalado; asset `elvs_that_80s_babe_hair.mhclo` aplicado pré-Decimate (fora do Decimate, como sobrancelhas) com **tingimento multiplicativo roxo sobre a textura original** (luzes preservadas; cobertura medida: mediana 1,53 cm / p95 4,08 cm da coleta de vértices do topo-frente ao cabelo). Resultado: topo/laterais cobertos (resolve o “calvo” do `long01`), franja ainda desce sobre um olho no close-up — ajuste fino de batch. FBX final promovido (`clara_lopez.fbx` + pasta `clara_lopez.fbm` juntos, hash `0863D934…`); preset da Clara no código canônico já declara `hair_asset`/`hair_tint`/`skin_mhmat`.

#### Atualização S0.4 — Terrain3D v1.1.0 (build 4.8) + terreno Z01 com FPS medido
* **Sintoma:** sem Terrain3D no projeto; dúvida de compatibilidade da GDExtension 1.1.0 com o editor 4.8 e de performance na Iris Xe (`gl_compatibility`).
* **Instalação:** release oficial `Terrain3D_v1.1.0-stable.zip` (43,5 MB, API do GitHub) → `addons/terrain_3d/` (199 arquivos; bin `libterrain.windows.release.x86_64.dll` presente) e plugin habilitado no `project.godot`. Editor headless (`--editor --quit`) exit 0, **zero erro de GDExtension** (e já importou o `clara_lopez.fbx`).
* **Terreno real:** `gen_terrain.py` (§3) gerou `assets/terrain/z01_*` (513², 256 m, altura máx. 28 m, 383 árvores no meta) — fix Pillow 13 aplicado no canônico (`Image.fromarray(h16)` sem `mode="I;16"`, que quebrava). Import headless via **nó** `Terrain3D` na árvore (`data.import_images` + `data.save_directory` após `DirAccess.make_dir_recursive_absolute`) → `assets/terrain/z01_data/` (9 regiões `.res`, 382 KB). Conferência: `get_height` no centro = **5,051 m vs 5,042 m** do meta.
* **FPS medido (Iris Xe, 1280×720, `gl_compatibility`, cena spike temporária já apagada):** câmera orbitando = 20,1 FPS (rebuild de LOD contínuo — pior caso, não gameplay); estática a 100% = **31,9 FPS**; estática com escala 3D 85% = **101,7 FPS** → portão **≥45 atingido com a escala sancionada no plano** (GPU-bound a 100%). Splat visível no frame capturado (corredor verde sobre o vermelho de debug — texturas finais entram no Sprint 04). Zero erros críticos (só warning benigno `free_editor_textures` em modo jogo).
* **Lições do spike:** (1) `Terrain3DData.new()` solto **não inicializa** (“Data not initialized” / crash no `load_directory`) — importar/salvar sempre via nó `Terrain3D` na árvore, com o diretório de destino criado antes; (2) `PackedScene.pack()` em runtime exige `owner = root` nos filhos, senão salva só a raiz; (3) medir FPS de terreno com câmera estática + warmup fora da janela, separando escala 100%/85%.
* **Regra preventiva:** no Sprint 04 (`TerrainLoader.gd`), adotar `scaling_3d` 0.85 como default candidato na Iris Xe e re-medir com a cena real (zag/folha) antes de fechar o portão de performance.
* **Nota operacional:** o editor GUI fechou durante o reload do plugin novo e a ponte MCP (porta 9080) caiu — o spike foi destravado via headless; editor reaberto ao fim da sessão para restaurar a ponte.

#### Atualização S0.5 — GUT 9.7.1 no Godot 4.8 (smoke headless verde)
* **Sintoma:** sem framework de testes no projeto; dúvida de compatibilidade do GUT com o Godot 4.8.
* **Instalação:** zipball oficial do tag `v9.7.1` (bitwes/Gut, 267 entradas, `testzip=None`) → `addons/gut/` (259 arquivos; licença MIT no cabeçalho) e plugin habilitado no `project.godot`.
* **Smoke (Portão A):** `tests/test_spike_smoke.gd` com 2 testes / 3 asserts reais — identidade do projeto (`application/config/name` começa com “Urbex”) e pasta `assets/terrain/z01_data` acessível com exatamente **9 regiões `.res`** — via `gut_cmdln.gd` headless: **exit 0, “2/2 passed” (0,41 s)**, banner `Godot 4.8.0 / GUT 9.7.1`.
* **Armadilhas encontradas:** (1) `gut_cmdln` exige os `class_name` do addon **importados** — após instalar/atualizar addon com classes globais, rodar `godot --headless --import --path .` uma vez (ou reiniciar o editor), senão “Some GUT class_names have not been imported” e saída em branco; (2) passar `-gdir=res://tests` pelo PowerShell **parte o token no `:`** (`Unknown arguments: ["//tests"]`) — solução canônica: `.gutconfig.json` na raiz (`dirs`, `prefix`, `suffix`, `log_level`, `should_exit`) e CLI só com flags; (3) `String.begins_with` (com “s”) é o nome certo no GDScript 4.8.
* **Comando canônico do Portão A:** `godot --headless --path . --script res://addons/gut/gut_cmdln.gd -- -gexit -glog=2` (lê o `.gutconfig.json`).
* **Regra preventiva:** nunca dependa de `res://` em argv do PowerShell para o GUT — configuração em `.gutconfig.json`; e todo addon novo com `class_name` passa por `--import` headless antes da pipeline de testes.

#### Atualização diretriz estética (2026-12-16) — pivô semi-realista Graphic Novel/Noir por aproximação
* **Sintoma:** Dimitri MPFB reprovado visualmente após 3 ciclos ([UPD-009]/[UPD-010] no CEREBRO): sob a régua cartoon-exagerada, o teto do manequim (rosto liso, olhos no atlas, corpo sob a camisa) parecia fracasso; a busca de likeness geométrico virou custo sem retorno.
* **Correção aplicada (decisão do Mestre):** diretriz oficial em `CEREBRO/SPECS_ARTE.md` — personagens 3D semi-realistas Graphic Novel/Noir (*Wolf Among Us* ink na textura + *Arcane* painterly + biotipos *Tekken/KoF*), fluxo referência → dossiê textual → seleção exaustiva de assets MPFB → ajustes paramétricos → textura 2D (ink/hachura, `Roughness` 0.7–0.95) → shader Godot. **Princípio da aproximação:** modelo é aproximação controlada, nunca cópia; sem deformação cartoon radical e sem pele fotorrealista. Criados o par `assets/shaders/uuh_noir_toon.gdshader` + `uuh_noir_outline.gdshader` (next_pass) e o helper `scripts/apply_uuh_noir_material.gd`; atualizados GDD §1, FERRAMENTAS §6/§8.0, SKILL.MD, PLANO-DE-TESTE (Portão B), REFERENCIAS README, skills do projeto (`floss-tech-artist` + cópia canônica nova `urbex-3d-pipeline` com direção/exagero removidos) e STATUS (§§1/2/5). Formatos reconciliados com a evidência da engine: personagens skinned = **FBX**, props/cenários = GLB.
* **Regra preventiva:** nenhum personagem novo nasce de “clone da imagem” — nasce de dossiê textual + assets do acervo; likeness se cobra em silhueta/paleta/textura no Portão B, e o acabamento liner/painterly é responsabilidade das Camadas 3–4, não da deformação da malha. Modelo externo por imagem-to-3D segue opção futura via spike com critérios (tris pós-decimate, deformação em poses, likeness lado a lado).