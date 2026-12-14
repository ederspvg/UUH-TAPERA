# SPRINT-01.MD — Fundação `UUH-TAPERA`, Plugins Open-Source & Vitrine Cartoon Noir

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`01.0` spikes $\rightarrow$ `01.1` $\rightarrow$ `01.2` $\rightarrow$ `01.3` $\rightarrow$ `01.4`) atualizando `STATUS.MD` imediatamente após concluir cada uma.
> * **NÃO** reescreva scripts Python de `FERRAMENTAS.MD`; extraia-os literalmente para `tools/`.
> * **NÃO** improvise scripts de cena ou teste; copie literalmente os scripts `.gd` e `.tscn` prontos abaixo.
> * **SEMPRE** passe `--python-exit-code 1` ao rodar Blender headless.

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Criação na Raiz & Config:**
  * `.gitignore`
  * `project.godot`
  * `tools/setup_project_settings.gd` (configura Input Map e `gl_compatibility` nativamente na Godot 4.8)
* **Instalação de Addons:**
  * `addons/gut/` (GUT v9.x para Godot 4 — provar no spike S0.5 antes de escrever testes)
  * `addons/terrain_3d/` (Terrain3D **v1.1.0 build Godot 4.8** MIT — instalar pelo AssetLib do editor, nunca zip de outra série)
* **Pipeline de Produção (`tools/` + `assets/shaders/`):**
  * `tools/gen_textures.py`, `gen_terrain.py`, `gen_flora.py`, `gen_architecture.py`, `gen_characters.py`, `gen_audio.py`, `run_pipeline.py`
  * `assets/shaders/toon_comic_noir.gdshader`, `outline_inverted_hull.gdshader`, `flashlight_cone.gdshader`, `murky_water.gdshader`
* **Provas & Testes (Portão A + Portão B):**
  * `tests/visual_audit.gd` (copiado de `PLANO-DE-TESTE.MD`)
  * `tests/unit/test_sprint01_assets_v2.gd` (Portão A — script pronto abaixo)
  * `scenes/tests/AssetShowcase.gd` & `scenes/tests/AssetShowcase.tscn` (Portão B — script pronto abaixo)

---

## 0A. SUB-TAREFA `01.0` — SPIKES PRÉ-SPRINT (arte vestida, addons 4.8 e escuta de áudio)

> **Ordem obrigatória:** rodar S0.1→S0.6 **antes** de `01.1`. Cada spike termina com print/log salvo e registro em `PATCH-UPDATE.MD` (`[SPIKE-01.0]`). Se um spike reprovar, aplicar o fallback indicado e só seguir com ele — **nunca** seguir com personagem sem roupa/textura na demo (decisão do Mestre).

### `S0.1` — PATH do Blender 5.3
Adicionar `C:\Program Files\Blender Foundation\Blender 5.3` ao PATH de usuário (atrás do shim `C:\Users\eders\bin` do Godot) e reabrir o terminal.
*Aceite:* `blender --version` → `Blender 5.3.0` · `godot --version` → `4.8.stable...`.

### `S0.2` — MPFB2 + roupas: a Clara vestida (spike crítico)
1. No Blender 5.3: Extensions → instalar **MPFB** (extensions.blender.org/add-ons/mpfb) + pack-base *MakeHuman system assets* + 1 pack de roupas e 1 de cabelo (CC0/CC-BY — anotar a licença de cada um em `FERRAMENTAS.MD` §1.1).
2. Probe headless da API atual: `blender -b --python-exit-code 1 --python-expr "import mpfb; print(dir(mpfb))"` e localizar o serviço de humanos/roupas; adaptar `dynamic_import_mpfb`/`try_build_mpfb2_human` do `gen_characters.py` extraído (Passo 1.5) ao que a versão instalada expuser — sem reescrever o resto do script.
3. Gerar **só `clara_lopez`** com roupa+cabelo, decimar ≤8k, exportar `.glb` p/ `temp_assets/spike/` e importar no Godot com `toon_comic_noir`+outline, fotografando a 2–3 m via `visual_audit.gd`.
*Aceite:* silhueta vestida legível + FPS da Showcase ok. *No-go:* árvore da §3 do plano de spikes — **Quaternius CC0** (corpos/animação) ou **builder próprio com conchas de roupa**; documentar a troca em `PATCH-UPDATE.MD` antes de `01.3`.

### `S0.3` — Rosto e roupa pintados (textura 2D sobre o UV)
1. Exportar a Clara do S0.2 com **UV checker**; identificar a ilha do rosto no atlas.
2. Estender `gen_textures.py` com presets `skin_*`/`cloth_*` (reusar `apply_noir_european_ink`) + feições desenhadas por código sobre a ilha do rosto (olhos/sobrancelhas/boca). Krita é opcional p/ retoque manual — não é pré-requisito.
*Aceite:* rosto/roupa pintados legíveis a 2–3 m na foto do S0.2.

### `S0.4` — Terrain3D v1.1.0 (build 4.8) + terreno real
Pelo **AssetLib do editor 4.8**: instalar Terrain3D, ativar o plugin, importar o terreno `z01` gerado, montar cena mínima em `gl_compatibility` a 1280×720.
*Aceite:* sem erro de GDExtension, splat visível, FPS ≥45 (escala 85% se necessário). *Fallback:* `ArrayMesh` de heightmap do mesmo `gen_terrain.py` + shader de splat (registrar a troca).

### `S0.5` — GUT no 4.8 (smoke test eliminatório)
Pelo AssetLib: instalar o GUT mais recente, criar `tests/test_smoke_sprint01.gd` (`extends GutTest`, 2 asserts) e rodar `godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit`.
*Aceite:* suíte verde/exit 0. *No-go:* runner próprio mínimo em GDScript (mesmos asserts, print PASS/FAIL) e o `PLANO-DE-TESTE.MD` §5.4 passa a valer como comando oficial — decidir **antes** de escrever qualquer Portão A.

### `S0.6` — Áudio: escuta do banco atual + gate da Via B (ACE-Step)
1. `python tools/gen_audio.py --all --out temp_assets/audio_spike` e **ouvir** os 3 loops: corte/pulso no loop? cansa em 30 s? (anotar em `PATCH-UPDATE.MD`).
2. **S0.6b (opcional):** 1 geração de teste dark-ambient ~30 s via ACE-Step 1.5/MCP (AceDeck ou SongForge, CPU) nesta máquina — medir tempo e conferir licença do modelo/servidor. Lento demais ou licença incompatível → fica só a Via A procedural (Adendo C09.6).
*Aceite:* checklist de escuta registrado + decisão Via A / A+B anotada.

---

## 1. SUB-TAREFA `01.1` — ESTRUTURA, `.gitignore`, `project.godot`, PLUGINS, `tools/` & SHADERS

### Passo 1.1: Verificar Ferramentas & Criar Pastas Oficiais
Execute na raiz do repositório `UUH-TAPERA`:
```powershell
godot --version
blender --version
python --version
ffmpeg -version | Select-Object -First 2
python -c "import numpy, PIL, scipy; print('PYTHON DEPS OK')"
```
*(Se faltar `numpy`, `pillow` ou `scipy`, rode `pip install numpy pillow scipy`.)*

Crie a árvore oficial de diretórios:
```powershell
$dirs = @(
  "tools", "addons", "sprints",
  "assets/audio/music", "assets/audio/sfx",
  "assets/models/characters", "assets/models/flora",
  "assets/models/kits/cidade_osasco", "assets/models/kits/casarao_morro",
  "assets/models/kits/ferrovia", "assets/models/kits/galeria_catacumba",
  "assets/models/kits/usina_atlantica",
  "assets/shaders", "assets/terrain", "assets/textures",
  "data/characters", "data/forum", "data/items", "data/lore",
  "scenes/autoloads", "scenes/player/states", "scenes/npcs",
  "scenes/world/hub", "scenes/world/zones", "scenes/world/generator",
  "scenes/ui", "scenes/tests",
  "scripts", "tests/unit", "tests/integration", "temp_assets"
)
foreach ($d in $dirs) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
```

### Passo 1.2: Criar `.gitignore` e `project.godot` Base
Crie `.gitignore` na raiz:
```gitignore
.godot/
*.tmp
*.log
export_presets.cfg
builds/
temp_assets/
*.blend
*.blend1
*.blend2
__pycache__/
*.pyc
.venv/
Thumbs.db
Desktop.ini
```

Crie `project.godot` inicial na raiz (o script `setup_project_settings.gd` no passo seguinte grava o Input Map e renderizador no formato exato da sua versão da Godot 4.8):
```ini
config_version=5

[application]

config/name="UUH - As Ruinas de Tapera"
config/features=PackedStringArray("4.8", "GL Compatibility")

[display]

window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"

[rendering]

renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
textures/vram_compression/import_etc2_astc=true
```

### Passo 1.3: Instalar `GUT` e `Terrain3D` (`addons/`)
1. **Instalar GUT (`addons/gut/`):**
   ```powershell
   git clone --depth 1 https://github.com/bitwes/Gut.git temp_assets/Gut
   Copy-Item -Recurse -Force temp_assets/Gut/addons/gut addons/gut
   Remove-Item -Recurse -Force temp_assets/Gut
   ```
2. **Instalar Terrain3D (`v1.1.0-stable`+ em `addons/terrain_3d/`):**
   * Baixe a release compatível com Godot 4.8 de `https://github.com/TokisanGames/Terrain3D/releases` para `temp_assets/terrain3d.zip`, extraia `addons/terrain_3d/` para `addons/terrain_3d/` e remova `temp_assets/terrain3d.zip`.
   * Caso já exista um pacote local ou `addons/terrain_3d/terrain_3d.gdextension`, apenas valide.

### Passo 1.4: Configurar Input Map & Plugins via CLI Godot (`tools/setup_project_settings.gd`)
Crie `tools/setup_project_settings.gd` temporário e execute-o com a Godot headless para gravar todas as ações de entrada nativamente no `project.godot`:

```gdscript
extends SceneTree

func _initialize() -> void:
	ProjectSettings.set_setting("rendering/renderer/rendering_method", "gl_compatibility")
	ProjectSettings.set_setting("rendering/renderer/rendering_method.mobile", "gl_compatibility")
	ProjectSettings.set_setting("display/window/size/viewport_width", 1280)
	ProjectSettings.set_setting("display/window/size/viewport_height", 720)

	var key_map: Dictionary = {
		"move_forward": KEY_W,
		"move_backward": KEY_S,
		"move_left": KEY_A,
		"move_right": KEY_D,
		"sprint": KEY_SHIFT,
		"crouch": KEY_C,
		"flashlight": KEY_F,
		"interact": KEY_E,
		"use_mask": KEY_M,
		"inventory": KEY_TAB,
		"turn_left": KEY_Q,
		"turn_right": KEY_E,
	}
	# Nota: E interage; use Q e Z ou setas caso queira evitar conflito com E de interagir
	key_map["turn_left"] = KEY_Q
	key_map["turn_right"] = KEY_R

	for act: String in key_map.keys():
		var ev: InputEventKey = InputEventKey.new()
		ev.physical_keycode = int(key_map[act])
		ProjectSettings.set_setting("input/" + act, {"deadzone": 0.2, "events": [ev]})

	var mb_right: InputEventMouseButton = InputEventMouseButton.new()
	mb_right.button_index = MOUSE_BUTTON_RIGHT
	ProjectSettings.set_setting("input/inspect_camera", {"deadzone": 0.2, "events": [mb_right]})

	var mb_left: InputEventMouseButton = InputEventMouseButton.new()
	mb_left.button_index = MOUSE_BUTTON_LEFT
	ProjectSettings.set_setting("input/use_tool", {"deadzone": 0.2, "events": [mb_left]})

	var err: Error = ProjectSettings.save()
	print("[PROJECT SETTINGS SAVE] ", error_string(err))
	quit(0 if err == OK else 1)
```
Execute e depois apague `tools/setup_project_settings.gd`:
```powershell
godot --headless -s res://tools/setup_project_settings.gd
Remove-Item tools/setup_project_settings.gd
```

### Passo 1.5: Validar Extensões no Blender 5.3.0 & Extrair `tools/*.py` + Shaders
1. Verifique extensões no Blender:
   ```powershell
   blender -b --python-exit-code 1 --python-expr "import addon_utils; mods=[m.__name__ for m in addon_utils.modules() if 'mpfb' in m.__name__.lower() or 'sapling' in m.__name__.lower()]; print('BLENDER EXTS:', mods)"
   ```
   *(Se `mpfb` não estiver instalado ainda, avise o Mestre Éder ou use fallback orgânico enquanto não baixa a extensão pelo menu Extensions do Blender.)*
2. Extraia **literalmente** todos os scripts Python de **`FERRAMENTAS.MD`** para `tools/`:
   * `tools/gen_textures.py` (`FERRAMENTAS.MD` Seção 2)
   * `tools/gen_terrain.py` (`FERRAMENTAS.MD` Seção 3)
   * `tools/gen_flora.py` (`FERRAMENTAS.MD` Seção 4)
   * `tools/gen_architecture.py` (`FERRAMENTAS.MD` Seção 5)
   * `tools/gen_characters.py` (`FERRAMENTAS.MD` Seção 6)
   * `tools/gen_audio.py` (`FERRAMENTAS.MD` Seção 7 — garantindo `args = parser.parse_args()` e `args.out`)
   * `tools/run_pipeline.py` (`FERRAMENTAS.MD` Seção 9)
3. Salve literalmente os 4 shaders da Seção 8 de `FERRAMENTAS.MD` em `assets/shaders/`:
   * `assets/shaders/toon_comic_noir.gdshader`
   * `assets/shaders/outline_inverted_hull.gdshader`
   * `assets/shaders/flashlight_cone.gdshader`
   * `assets/shaders/murky_water.gdshader`

> **Checkpoint `01.1`:** Atualize `STATUS.MD` marcando `01.1` como `[x]`.

---

## 2. SUB-TAREFA `01.2` — GERAR TEXTURAS NOIR, TERRENOS, FLORA & ARQUITETURA REAL

Execute em sequência (usando `--python-exit-code 1` no Blender):
```powershell
python tools/gen_textures.py --all --out assets/textures --size 512
python tools/gen_terrain.py --all --out assets/terrain --size 513
blender -b --python-exit-code 1 -P tools/gen_flora.py -- --out assets/models/flora --tex assets/textures
blender -b --python-exit-code 1 -P tools/gen_architecture.py -- --kit all --out assets/models/kits --tex assets/textures
```

**Conferência Obrigatória:**
* `assets/textures/`: `30` PNGs (`10` presets x `_albedo`, `_normal`, `_roughness`).
* `assets/terrain/`: `15` arquivos (`5` zonas x `_height16.png`, `_splat.png`, `_meta.json`).
* `assets/models/flora/`: `4` `.glb` (`tree_atlantic_v1..3`, `fern_atlantic`).
* `assets/models/kits/`: `29` `.glb` distribuídos nos 5 kits (`cidade_osasco`: 5, `casarao_morro`: 5, `ferrovia`: 7, `galeria_catacumba`: 5, `usina_atlantica`: 7).

> **Checkpoint `01.2`:** Se qualquer erro surgir, registre em `PATCH-UPDATE.MD` e corrija. Ao passar, marque `01.2` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `01.3` — GERAR 12 HUMANOS (MPFB2), 8 CRIATURAS & 15 ÁUDIOS `.OGG` BASE

Execute:
```powershell
blender -b --python-exit-code 1 -P tools/gen_characters.py -- --preset all --out assets/models/characters
python tools/gen_audio.py --all --out assets/audio
godot --headless --import --quit
```

**Conferência Obrigatória:**
* `assets/models/characters/`: `20` `.fbx` (personagens/criaturas exportam em FBX — o GLB deste rig sai deformado, ver `PATCH-UPDATE [SPIKE-01.0]`; kits de cenário continuam `.glb`) (`12` humanos vestidos incl. `kitsune_999` com máscara Raposa/Oni/Hannya + `8` criaturas orgânicas). Variantes de facção/máscaras: Adendo `FERRAMENTAS.MD` §10.2 (não aumentam a contagem-base).
* `assets/audio/`: `15` `.ogg` base (`3` em `music/` + `12` em `sfx/`). +7 cues de trilha entram no Adendo C09.3 (total final 22).
* Confira que não restaram `.blend`, `.blend1` ou `.wav` soltos em `assets/`.

> **Checkpoint `01.3`:** Marque `01.3` como `[x]` em `STATUS.MD`.

---

## 4. SUB-TAREFA `01.4` — PORTÃO A (GUT), PORTÃO B (`AssetShowcase`) & COMMIT INICIAL

### Passo 4.1: Instalar `res://tests/visual_audit.gd`
Copie integralmente o script `tests/visual_audit.gd` da **Seção 2 de `PLANO-DE-TESTE.MD`** para `res://tests/visual_audit.gd`.

### Passo 4.2: Criar Teste GUT Portão A (`res://tests/unit/test_sprint01_assets_v2.gd`)
```gdscript
extends GutTest
## Portão A — Sprint 01 (UUH-TAPERA): Valida todos os assets Cartoon Noir, animações e orçamento Intel Iris Xe.

const MAX_HUMAN_TRIS: int = 10000

const EXPECTED_TEXTURES: Array[String] = [
	"concrete_mold", "osasco_neon_wall", "gothic_plaster", "brick_railway",
	"rusted_iron", "wood_rotten", "forest_mud", "foliage_atlantic",
	"lab_tile", "cobble_road"
]

const EXPECTED_TERRAINS: Array[String] = [
	"z01_cidade_osasco", "z02_morro_velho", "z03_estacao",
	"z04_mata_catacumbas", "z05_usina_atlantica"
]

const EXPECTED_KITS: Array[String] = [
	"cidade_osasco/osasco_hotel_neon.glb", "cidade_osasco/osasco_shop_neon.glb",
	"cidade_osasco/house_paranapiacaba.glb", "cidade_osasco/streetlamp_neon.glb",
	"cidade_osasco/fence_4m.glb",
	"casarao_morro/mansion_morro_velho.glb", "casarao_morro/mansion_hidden_painting.glb",
	"casarao_morro/mansion_crime_knife.glb", "casarao_morro/mansion_skeleton_prop.glb",
	"casarao_morro/mansion_fuse_spark.glb",
	"ferrovia/station_canopy_8m.glb", "ferrovia/overpass_bridge.glb",
	"ferrovia/rail_track_4m.glb", "ferrovia/cargo_wagon_sealed.glb",
	"ferrovia/locomotive_abandoned.glb", "ferrovia/engine_boiler_prop.glb",
	"ferrovia/warehouse_8x8.glb",
	"galeria_catacumba/tunnel_straight_4x4.glb", "galeria_catacumba/fluvial_channel_4x4.glb",
	"galeria_catacumba/valve_pillar.glb", "galeria_catacumba/catacomb_niche_wall_4x4.glb",
	"galeria_catacumba/vampire_sarcophagus.glb",
	"usina_atlantica/lab_corridor_4x4.glb", "usina_atlantica/bio_cage_broken.glb",
	"usina_atlantica/containment_tank.glb", "usina_atlantica/hydro_turbine_prop.glb",
	"usina_atlantica/retro_computer_terminal.glb", "usina_atlantica/armored_vault_safe.glb",
	"usina_atlantica/prison_cell_door.glb"
]

const EXPECTED_CHARACTERS: Array[String] = [
	"clara_lopez", "dimitri_guerra", "mamba_black", "luiz_nero",
	"lucrecia_vasquez", "raimundo_silva", "sylvie_lenoir", "samir_vasconcelos",
	"kitsune_999", "npc_vigia", "npc_guarda", "npc_ermitao",
	"ent_vampiro_colonial", "ent_lobisomem", "ent_chupacabra", "ent_fantasma",
	"ent_homem_anfibio", "fauna_jacare_mutante", "fauna_onca", "fauna_cao"
]

const EXPECTED_AUDIO: Array[String] = [
	"music/music_serra_mist.ogg", "music/music_tension_chase.ogg", "music/music_lab_hum.ogg",
	"sfx/sfx_footstep_wood.ogg", "sfx/sfx_footstep_water.ogg", "sfx/sfx_footstep_gravel.ogg",
	"sfx/sfx_footstep_metal.ogg", "sfx/sfx_cough.ogg", "sfx/sfx_creak_floor.ogg",
	"sfx/sfx_fire_crackle.ogg", "sfx/sfx_camera_flash.ogg", "sfx/sfx_radio_static.ogg",
	"sfx/sfx_forum_ping.ogg", "sfx/sfx_monster_growl.ogg", "sfx/sfx_heartbeat.ogg"
]


func test_terrain3d_and_shaders_loaded() -> void:
	assert_true(ClassDB.class_exists(&"Terrain3D"), "Terrain3D deve estar ativo em addons/terrain_3d/")
	for sh: String in [
		"res://assets/shaders/toon_comic_noir.gdshader",
		"res://assets/shaders/outline_inverted_hull.gdshader",
		"res://assets/shaders/flashlight_cone.gdshader",
		"res://assets/shaders/murky_water.gdshader"
	]:
		assert_true(ResourceLoader.exists(sh), "Shader ausente: " + sh)
		assert_not_null(load(sh) as Shader, "Erro ao compilar shader: " + sh)


func test_textures_and_terrains_exist() -> void:
	for preset: String in EXPECTED_TEXTURES:
		for suf: String in ["_albedo.png", "_normal.png", "_roughness.png"]:
			assert_true(FileAccess.file_exists("res://assets/textures/%s%s" % [preset, suf]), "Falta textura: " + preset + suf)
	for zone: String in EXPECTED_TERRAINS:
		assert_true(FileAccess.file_exists("res://assets/terrain/%s_height16.png" % zone))
		assert_true(FileAccess.file_exists("res://assets/terrain/%s_splat.png" % zone))
		assert_true(FileAccess.file_exists("res://assets/terrain/%s_meta.json" % zone))


func test_flora_and_29_architecture_glbs_valid() -> void:
	for f: String in ["tree_atlantic_v1.glb", "tree_atlantic_v2.glb", "tree_atlantic_v3.glb", "fern_atlantic.glb"]:
		var ps: PackedScene = load("res://assets/models/flora/" + f) as PackedScene
		assert_not_null(ps, "Falha flora: " + f)
		var inst: Node = ps.instantiate()
		assert_false(inst.find_children("*", "MeshInstance3D", true, false).is_empty())
		inst.free()

	for rel: String in EXPECTED_KITS:
		var ps_k: PackedScene = load("res://assets/models/kits/" + rel) as PackedScene
		assert_not_null(ps_k, "Falha módulo: " + rel)
		var inst_k: Node = ps_k.instantiate()
		assert_false(inst_k.find_children("*", "MeshInstance3D", true, false).is_empty(), "Módulo vazio: " + rel)
		inst_k.free()


func test_20_characters_and_creatures_have_animations_and_budget() -> void:
	for cid: String in EXPECTED_CHARACTERS:
		var ps: PackedScene = load("res://assets/models/characters/%s.fbx" % cid) as PackedScene
		assert_not_null(ps, "Falha personagem/criatura: " + cid)
		var inst: Node = ps.instantiate()

		var ap: AnimationPlayer = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
		assert_not_null(ap, "Sem AnimationPlayer em: " + cid)
		if ap != null:
			var joined: String = ",".join(ap.get_animation_list())
			assert_gte(ap.get_animation_list().size(), 6, "Poucas animações em: " + cid)
			assert_true(joined.contains("Idle"), "Sem Idle em: " + cid)
			assert_true(joined.contains("Walk"), "Sem Walk em: " + cid)
			assert_true(joined.contains("Run"), "Sem Run em: " + cid)

		var tris: int = _count_triangles(inst)
		assert_gt(tris, 60, "Malha suspeita (<60 tris) em: " + cid)
		assert_lte(tris, MAX_HUMAN_TRIS, "Estouro Iris Xe (%d tris) em: %s" % [tris, cid])
		inst.free()


func test_15_audio_files_load_cleanly() -> void:
	for rel: String in EXPECTED_AUDIO:
		var stream: AudioStream = load("res://assets/audio/" + rel) as AudioStream
		assert_not_null(stream, "Falha áudio: " + rel)


func _count_triangles(root_node: Node) -> int:
	var total: int = 0
	for n: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in range(mi.mesh.get_surface_count()):
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			total += (idx.size() / 3) if not idx.is_empty() else ((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3)
	return total
```

### Passo 4.3: Criar Vitrine Cartoon Noir (`res://scenes/tests/AssetShowcase.gd` & `.tscn`)
Renderiza hotel neon de Osasco, locomotiva abandonada, árvore da Mata Atlântica, Clara Lopez, Kitsune_999 (com máscara Raposa/Oni/Hannya), Mamba_Black, Vampiro Colonial e Lobisomem revestidos com `toon_comic_noir.gdshader` + `outline_inverted_hull.gdshader` (`0.008`):

```gdscript
extends Node3D
## Vitrine Visual Cartoon Noir (Portão B — Sprint 01).

var _white_fallback: ImageTexture = null

func _ready() -> void:
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_fallback = ImageTexture.create_from_image(img)

	_setup_environment()
	_setup_ground()

	# Cenário misto: Osasco Neon + Ferrovia Paranapiacaba + Mata Atlântica
	_spawn_model("res://assets/models/kits/cidade_osasco/osasco_hotel_neon.glb", Vector3(-6.0, 0.0, -9.5), 0.25)
	_spawn_model("res://assets/models/kits/ferrovia/locomotive_abandoned.glb", Vector3(6.8, 0.0, -9.5), -0.45)
	_spawn_model("res://assets/models/kits/cidade_osasco/streetlamp_neon.glb", Vector3(-1.5, 0.0, -4.5), 0.0)
	_spawn_model("res://assets/models/flora/tree_atlantic_v1.glb", Vector3(4.5, 0.0, -4.5), 0.4)

	# Personagens & Criaturas com shader Cartoon Noir (Wolf Among Us / Gotham) + Contorno Fino 0.008
	var clara: Node3D = _spawn_model("res://assets/models/characters/clara_lopez.fbx", Vector3(-2.4, 0.0, 0.2), 0.3, true)
	_play_anim(clara, "Walk")

	var kitsune: Node3D = _spawn_model("res://assets/models/characters/kitsune_999.fbx", Vector3(-0.8, 0.0, -0.3), 0.1, true)
	_play_anim(kitsune, "Idle")

	var mamba: Node3D = _spawn_model("res://assets/models/characters/mamba_black.fbx", Vector3(0.8, 0.0, -0.2), -0.15, true)
	_play_anim(mamba, "Idle")

	var vamp: Node3D = _spawn_model("res://assets/models/characters/ent_vampiro_colonial.fbx", Vector3(2.4, 0.0, -0.8), -0.4, true)
	_play_anim(vamp, "Idle")

	var lobo: Node3D = _spawn_model("res://assets/models/characters/ent_lobisomem.fbx", Vector3(3.9, 0.0, -2.0), -0.6, true)
	_play_anim(lobo, "Walk")

	var neon_light: OmniLight3D = OmniLight3D.new()
	neon_light.position = Vector3(-1.5, 4.2, -3.5)
	neon_light.light_color = Color(0.15, 0.92, 0.88)
	neon_light.light_energy = 2.6
	neon_light.omni_range = 15.0
	add_child(neon_light)

	var warm_light: OmniLight3D = OmniLight3D.new()
	warm_light.position = Vector3(1.5, 2.5, 2.2)
	warm_light.light_color = Color(1.0, 0.72, 0.48)
	warm_light.light_energy = 1.8
	warm_light.omni_range = 12.0
	add_child(warm_light)

	var cam: Camera3D = Camera3D.new()
	cam.position = Vector3(0.2, 1.9, 5.4)
	cam.look_at(Vector3(0.4, 1.2, -2.5), Vector3.UP)
	cam.current = true
	add_child(cam)


func _setup_environment() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.14, 0.18, 0.26)
	env.ambient_light_energy = 0.40
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.06, 0.09, 0.14)
	env.fog_density = 0.032

	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var moon: DirectionalLight3D = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-38.0, 26.0, 0.0)
	moon.light_color = Color(0.65, 0.78, 0.95)
	moon.light_energy = 1.05
	moon.shadow_enabled = true
	add_child(moon)


func _setup_ground() -> void:
	var mi: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(46.0, 46.0)
	mi.mesh = plane
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_texture = load("res://assets/textures/cobble_road_albedo.png") as Texture2D
	mat.normal_enabled = true
	mat.normal_texture = load("res://assets/textures/cobble_road_normal.png") as Texture2D
	mat.uv1_scale = Vector3(14.0, 14.0, 1.0)
	mi.material_override = mat
	add_child(mi)


func _spawn_model(path: String, pos: Vector3, rot_y: float, apply_noir_shader: bool = false) -> Node3D:
	var ps: PackedScene = load(path) as PackedScene
	if ps == null:
		return Node3D.new()
	var inst: Node3D = ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation.y = rot_y
	if apply_noir_shader:
		_apply_cartoon_noir_material(inst)
	add_child(inst)
	return inst


func _apply_cartoon_noir_material(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null or out_sh == null:
		return
	var out_mat: ShaderMaterial = ShaderMaterial.new()
	out_mat.shader = out_sh
	out_mat.set_shader_parameter("outline_width", 0.008)

	for n: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in range(mi.mesh.get_surface_count()):
			var src_mat: Material = mi.get_active_material(s)
			var sm: ShaderMaterial = ShaderMaterial.new()
			sm.shader = toon_sh
			var tint: Color = Color.WHITE
			var tex: Texture2D = _white_fallback
			if src_mat is StandardMaterial3D:
				var std: StandardMaterial3D = src_mat as StandardMaterial3D
				tint = std.albedo_color
				if std.albedo_texture != null:
					tex = std.albedo_texture
			sm.set_shader_parameter("albedo_tex", tex)
			sm.set_shader_parameter("tint_color", tint)
			sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)


func _play_anim(root_node: Node, target: String) -> void:
	var ap: AnimationPlayer = root_node.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap == null:
		return
	for a: StringName in ap.get_animation_list():
		if String(a).contains(target):
			var anim: Animation = ap.get_animation(a)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR
			ap.play(a)
			return
```

`res://scenes/tests/AssetShowcase.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/tests/AssetShowcase.gd" id="1_show"]

[node name="AssetShowcase" type="Node3D"]
script = ExtResource("1_show")
```

### Passo 4.4: Executar Portão A + Portão B + Commit Inicial no GitHub (`UUH-TAPERA`)
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests/unit -gselect=test_sprint01_assets_v2.gd -gexit
   ```
2. **Portão B (Auditoria Visual em Janela Gráfica):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/tests/AssetShowcase.tscn
   ```
   *(Confirme `[AUDIT PASS]` e inspecione `temp_assets/audit_01_inicial.png`: verifique o Hotel Neon de Osasco, a Locomotiva, a Árvore e os personagens estilo Wolf Among Us / Gotham com contorno fino e preto absoluto.)*
3. **Atualize `STATUS.MD`:** Marque `01.4` como `[x]`, atualize Seção 3 (Inventário `[x]`), mude `Sprint Ativo` para `Sprint 02` e `Sub-tarefa Atual` para `02.1`.
4. **Commit Inicial & Push no Novo Repositório:**
   ```powershell
   git init
   git branch -M main
   git remote add origin https://github.com/ederspvg/UUH-TAPERA.git
   git status
   git add .
   git commit -m "feat(sprint-01): fundacao UUH-TAPERA, plugins MPFB2/Sapling/Terrain3D, assets Cartoon Noir e vitrine"
   git tag -a "v1.01.0" -m "Sprint 01 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push -u origin main --tags
   ```
5. **PARE AQUI** e envie ao Mestre Éder o screenshot `temp_assets/audit_01_inicial.png`, o status do MPFB2 vs fallback, a contagem real de triângulos de `clara_lopez` e `kitsune_999`, o FPS medido e o espaço livre no disco.