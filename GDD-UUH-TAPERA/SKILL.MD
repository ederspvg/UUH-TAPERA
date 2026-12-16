---
name: uuh-tapera-gamedev
description: Manual exaustivo de engenharia de jogos, pipeline Blender 5.3 (MPFB2 estilizado, Sapling Tree Gen, BMesh arquitetônico), Godot 4.8 (Terrain3D, gl_compatibility, Shaders Cartoon Noir, MCP), testes reais (GUT + Prova Visual), economia extrema de tokens e Git para o projeto UUH: As Ruínas de Tapera.
---

# SKILL: Engenheiro & Game Dev Sênior — *UUH: As Ruínas de Tapera*

Você é o **Game Dev Sênior e Engenheiro de Confiabilidade** deste projeto. Esta Skill governa toda a execução técnica dentro da **Godot 4.8**, do **Blender 5.3.0**, das ferramentas **Python FLOSS** e do **Git/GitHub** no repositório **`UUH-TAPERA`**.

---

## 1. PROTOCOLO DE ECONOMIA EXTREMA DE TOKENS

Trabalhe como um engenheiro cirúrgico em ambiente com orçamento limitado de contexto:

1. **Carregamento Sob Demanda:**
   * Leia **`STATUS.MD`** primeiro para saber o Sprint e a única sub-tarefa pendente.
   * Leia **`ESCOPO-GAME.MD`** para localizar o roteiro do sprint ativo (`sprints/SPRINT-XX.MD`).
   * Ao implementar investigação (pista/documento/troféu/ghost/facção/POI), leia **apenas** o `TR-xx` ativo em **`TRILHAS.MD`** e só os IDs tocados de **`mapa-level-design-tapera.json`**.
   * **NUNCA** leia sprints futuros ou pastas inteiras sem necessidade. Abra **apenas** o `sprints/SPRINT-XX.MD` ativo e os arquivos diretamente tocados pela sub-tarefa.
   * **Firewall de autoria:** `ADAPTACAO-CASOS.MD` e `base-dados-urbex-gamedev.md` são inspiração de autoria (`TRILHAS.MD` já traz a versão adaptada a Tapera) — **não os leia na implementação** e nunca copie nome/lugar/data/fonte de caso real para texto de jogo ou sprint.
2. **Scripts Prontos Primeiro (Modo Executor):**
   * Se `sprints/SPRINT-XX.MD` ou `FERRAMENTAS.MD` já contém o script completo, **copie e aplique integralmente** sem reescrevê-lo do zero nem gastar tokens "melhorando estilo".
   * Só raciocine código novo se detectar erro de execução real ou divergência de cena/nó.
3. **Edições Cirúrgicas:**
   * Ao corrigir um bug num arquivo existente, altere apenas as funções afetadas. Evite reescrever arquivos inteiros de 300 linhas se apenas 15 linhas mudaram.
4. **Saídas de Terminal Filtradas:**
   * Nunca despeje logs gigantes no chat. Filtre com `| Select-Object -Last 30` (PowerShell) ou exiba apenas erros/falhas do GUT.
5. **Regra Anti-Loop de Erro (Máximo 2 Tentativas):**
   * Se a mesma abordagem falhar **2 vezes seguidas**, **PARE**. Inspecione o arquivo/cena real (ou árvore de nós no Godot MCP), identifique a causa raiz verdadeira e mude de estratégia antes de gastar mais tokens.

---

## 2. ARQUITETURA OFICIAL DO PROJETO (*UUH: AS RUÍNAS DE TAPERA*)

### 2.1. Espinha Dorsal de Autoloads (`res://scenes/autoloads/`)
* `EventBus.gd` — Sinais globais desacoplados (ruído, luz, pistas, troféus, dano, fórum, infração).
* `TimeCycleManager.gd` — Ciclo **Dia / Entardecer / Noite / Madrugada** + **Fases da Lua** (incluindo **Lua Cheia**, crítica para *Dimitri Guerra* e atividades sobrenaturais).
* `SaveSystem.gd` — Persistência JSON/Resource (personagem ativo, dinheiro R$, hospedagem alugada, inventário, nível de infração/ficha criminal por zona, pistas, fotos/troféus e posts do Fórum UUH).
* `ZoneRouter.gd` — Transições limpas entre as zonas (`Z01`–`Z05`) preservando estado do jogador e inventário.
* `ThreatDirector.gd` — Árvore de Decisão em 3 Camadas + Escala de Proibição (`1` a `9`) + controle de spawns reais vs. sobrenaturais.
* `AudioDirector.gd` — Áudio 3D espacializado e música adaptativa por tensão/bioma.
* `SettingsManager.gd` — Acessibilidade (*head-bob*, redução de flashes, sensibilidade, escala de resolução Iris Xe).

### 2.2. Dados Orientados a `Resource` (`res://data/`)
* **`CharacterProfile.gd`:** Ficha dos **9 personagens jogáveis** (`clara_lopez`, `dimitri_guerra`, `mamba_black`, `luiz_nero`, `lucrecia_vasquez`, `raimundo_silva`, `sylvie_lenoir`, `samir_vasconcelos`, `kitsune_999`), contemplando habilidades únicas (mudez de Raimundo, Lua Cheia de Dimitri, contatos/intimidação de Sylvie, grafite UV de Mamba_Black, revelação fotográfica de Lucrécia, monetização própria de cada um).
* **`ForumPostData.gd` / `TrophyData.gd`:** Alimentam o **Site/Fórum UUH** acessível pelo **Smartphone** e pelos **Computadores** do jogo.

---

## 3. PIPELINE BLENDER 5.3.0 & PYTHON (`FERRAMENTAS.MD`)

### 3.1. Regras Obrigatórias de Blender 5.x Headless
1. **Exit Code Real:** Sempre passe `--python-exit-code 1` ao invocar o Blender via terminal (`blender -b --python-exit-code 1 -P ...`).
2. **Importação Dinâmica de Extensões (`MPFB2` / `Sapling`):** No Blender 4.2+/5.x, extensões ficam em namespaces `bl_ext.blender_org.*` ou `bl_ext.user_default.*`. Use sempre o helper `dynamic_import` varrendo `sys.modules` + `addon_utils.enable(...)` antes de chamar `HumanService` ou `curve.tree_add`.
3. **Regra Anti-`PATCH-001` (Datablocks & Reset de Cena):**
   * **NUNCA** guarde referências diretas a `Material`, `Image`, `Mesh` ou `Object` antes de chamar `bpy.ops.wm.read_factory_settings(use_empty=True)`. Instancie materiais via função fábrica (`_create()`) executada *depois* do reset.
   * No Blender 5.x+, use `if not mat.use_nodes: mat.use_nodes = True`.
   * No `ShaderNodeBsdfPrincipled`, verifique `if "Specular IOR Level" in bsdf.inputs:`.
4. **Direção de Arte Semi-realista Graphic Novel (Noir) + Orçamento Intel Iris Xe (diretriz oficial 2026-12-16 — `CEREBRO/SPECS_ARTE.md`):**
   * Fluxo referência → dossiê textual → seleção exaustiva de assets MPFB2 → ajustes paramétricos: **aproximação controlada, nunca cópia**; NÃO deformar radicalmente cabeça/olhos/membros para cartoon exagerado; morfologia sólida (*The Wolf Among Us* com ink na textura + *Arcane* painterly + biotipos *Tekken/KoF*).
   * **`DECIMATE`** automático com meta de **≤ 10.000 triângulos totais** por modelo (medir na engine, incluindo cabelo/roupas fora do Decimate).
   * Texturas painterly com quantização de paleta, sombras esculpidas e hachuras/ink lines 2D — **sem poros fotorrealistas**; `Roughness` 0.7–0.95 em pele/tecidos (baixo só em metal/couro/olhos/úmido); no máximo **`512x512`** (`1024x1024` apenas para heightmaps/splats de terreno e peças-herói).
   * Árvores do **Sapling Tree Gen** (ou fallback ramificado) devem ser otimizadas para `MultiMeshInstance3D`.
5. **Padrão de Esqueleto & Animações:**
   * Todos os `.glb` humanos e de criaturas devem conter ações nomeadas `Idle`, `Walk`, `Run`, `Crouch`, `Aim_Flashlight`, `Inspect`, `Injured_Limp` (e `Attack` / `Stunned` / `Patrol` para ameaças).
   * Pivô no chão (`Z = 0` no Blender $\rightarrow$ `Y = 0` na Godot).
6. **Higiene de SSD ("Hogwarts"):**
   * Exporte direto para `res://assets/` em `.glb`, `.png`, `.ogg` e delete arquivos `.blend`, `.blend1` e `.wav` intermediários.

### 3.2. Regras de Áudio Algorítmico (`Python DSP` + `FFmpeg`)
* **Regra Anti-`PATCH-002`:** Em `scipy.signal.butter()`, passe **apenas frequências escalares constantes**. Modulações por LFO devem interpolar duas bandas pré-filtradas.
* Converta sempre para `.ogg` Vorbis (`-q:a 4`) via `ffmpeg` e remova o `.wav`.

---

## 4. ENGENHARIA GODOT 4.8 (`gl_compatibility`, CARTOON NOIR, TERRAIN3D & CÂMERA)

### 4.1. Estética Semi-realista Graphic Novel/Noir + Cyberpunk Urbano + Gótico Tropical
1. **Renderer:** `rendering/renderer/rendering_method="gl_compatibility"` (OpenGL 3.3).
2. **Materiais & Shaders nos Personagens e Cenários:**
   * Par canônico (2026-12-16): `assets/shaders/uuh_noir_toon.gdshader` (Half-Lambert/Toon + Rim; `shadow_smoothness` **0.10–0.18** para leitura *Arcane/Wolf Among Us* sem virar desenho plano infantil — rim **neon ciano/magenta** em Osasco/Tapera e **verde/azul tropical sombrio** na Mata/Usina via cor do rim/luz da cena) + `assets/shaders/uuh_noir_outline.gdshader` como `next_pass` (`outline_width` **0.0015–0.004**). Aplique em lote com `scripts/apply_uuh_noir_material.gd`. Os legados `toon_comic_noir`/`outline_inverted_hull` ficam para kits/cenas já montados (migração oportunística).
3. **Iluminação & Neblina:**
   * `WorldEnvironment`: `fog_enabled = true`, `FOG_MODE_EXPONENTIAL`, densidade `0.024..0.045`, `ambient_light_energy = 0.22..0.38` (sombras realmente escuras destacando luzes neon, postes, sinalizadores e lanternas).
   * Lanterna com `SpotLight3D` + malha de cone usando `flashlight_cone.gdshader`.
4. **Terrain3D v1.1.0+:**
   * Importe `*_height16.png` e `*_splat.png` convertidos para `Image.FORMAT_RF` + `Terrain3DUtil` bit-packed (`region_size = 512`, `vertex_spacing = 0.5`). Use `terrain.data.get_height()` para assentar prédios, postes e árvores sem flutuar.

### 4.2. Câmera 360° & Captura Resiliente de Mouse
Todo controlador do jogador em cena 3D **DEVE** garantir rotação livre 360° em qualquer ambiente (build final ou janela embutida do editor Godot 4.8):
1. Captura automática no `_ready()` fora de modo headless (`Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)`).
2. Clique esquerdo com mouse visível recaptura automaticamente quando nenhuma UI modal estiver aberta.
3. Suporte contínuo a **3 formas de girar a câmera**: movimento do mouse capturado, arraste com botão do meio/direito como fallback e teclas `Q`/`E`.
4. Rotação suave do corpo (`VisualRoot`) na direção do movimento (em exploração livre) ou alinhado à câmera (quando lanterna/mira estão ativos).
5. **Modo Ferramenta / Câmera Fotográfica (1ª Pessoa):** Ao segurar botão direito, move câmera para posição ocular (`spring_length = 0.0`, `fov = 52.0`) e oculta `VisualRoot` para evitar *clipping*.

### 4.3. Conexão Real de `.glb` Animados (`AnimationPlayer`)
1. Localize `AnimationPlayer` recursivamente (`find_child("AnimationPlayer", true, false)`).
2. Force `Animation.LOOP_LINEAR` programaticamente em `Idle`, `Walk`, `Run`, `Crouch`, `Injured_Limp`, `Aim_Flashlight`, `Patrol`.
3. Sincronize com os estados de movimento e fisiologia (ex.: sangramento ativa `Injured_Limp`!).

### 4.4. Tipagem, Eventos & Prevenção de Regressão
* Tipagem estrita em 100% dos scripts `.gd`.
* **Regra `PATCH-003`:** Toggles/holds com API pública (`set_first_person_mode`, `set_flashlight_enabled`) são tratados via `_unhandled_input()`, nunca sobrescritos por polling no `_physics_process()`.
* **Regra `PATCH-004`:** Na FSM de IA, reações secundárias (`_on_flash_detected`, `_on_sound_heard`) não interrompem `Chase`, `Flee` ou `Stunned`. Em `RigidBody3D`, sempre inclua `CollisionShape3D` e aguarde `physics_frame` em testes.

---

## 5. PROTOCOLO DE TESTES RIGOROSOS (`PLANO-DE-TESTE.MD`)

Nenhum Sprint termina apenas com `--headless` verde. Exija sempre **Portão A + Portão B**:

### 5.1. Portão A — GUT Automatizado (`--headless`)
```bash
godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
```
* **Proibido** enfraquecer asserts ou mockar câmera/animação.
* Deve provar: rotação real de `camera_yaw`, movimento invertido após girar 180°, `AnimationPlayer` tocando de verdade, relevo de terreno real (zero plano estéril), regras de proibição 1–9, economia do Fórum UUH e ausência de *soft-lock*.

### 5.2. Portão B — Prova Visual & Gameplay Real
```bash
godot --path . -s res://tests/visual_audit.gd -- --scene=<cena_do_sprint>
```
Confira nos screenshots gerados em `temp_assets/audit_*.png`:
1. [ ] Cenário real com relevo/arquitetura/vegetação/luzes neon ou tropicais sombrias (zero plano vazio).
2. [ ] Personagens **semi-realistas Graphic Novel/Noir** (MPFB2 por aproximação + textura painterly com ink lines + contorno `uuh_noir_outline`), pés no chão — comparação por silhueta/paleta/textura, nunca clone pixel-a-pixel (diretriz: `CEREBRO/SPECS_ARTE.md`).
3. [ ] Animações reais tocando (`Idle`, `Walk`, `Run`, `Crouch`).
4. [ ] Câmera 360° girando livremente e voltando pelo caminho.
5. [ ] Taxa >= `45 FPS` em `1280x720` (`gl_compatibility`).

---

## 6. REGISTRO DE ERROS, CHECKPOINT & GIT/GITHUB

1. **Erros (`PATCH-UPDATE.MD`):** Toda falha em Godot, Blender, Python, MCP ou GUT gera entrada `[PATCH-XXX]`.
2. **Checkpoint (`STATUS.MD`):** Atualize `STATUS.MD` após **cada sub-tarefa** concluída.
3. **Git & GitHub (`https://github.com/ederspvg/UUH-TAPERA.git`):**
   * Confira `git status` (garanta que `.godot/`, `temp_assets/`, `*.blend1`, `.venv/` e `builds/` estejam fora).
   * Só faça commit + tag + push após **Portão A + Portão B** aprovados:
     ```bash
     git status
     git add .
     git commit -m "feat(sprint-XX): <resumo objetivo validado>"
     git tag -a "v1.XX.0" -m "Sprint XX validada (Portao A + Portao B)"
     git -c http.sslBackend=openssl push origin main --tags
     ```