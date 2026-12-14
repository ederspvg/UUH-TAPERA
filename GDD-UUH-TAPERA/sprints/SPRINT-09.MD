# SPRINT-09.MD — Áudio 3D, HUD Noir, Menu Principal, Regressão Total & Release `v1.0.0`

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`09.1` $\rightarrow$ `09.2` $\rightarrow$ `09.3` $\rightarrow$ `09.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente os scripts prontos abaixo. Ao final da `09.3`, rode a regressão completa em **todas as 5 zonas (`Z01`–`Z05`)**.

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Autoload de Áudio:**
  * `scenes/autoloads/AudioDirector.gd` + `tools/register_s09_settings.gd`
* **Interfaces Finais:**
  * `scenes/ui/PlayerHUD.gd` & `PlayerHUD.tscn`
  * `scenes/ui/OptionsMenuUI.gd` & `OptionsMenuUI.tscn`
  * `scenes/ui/MainMenu.gd` & `MainMenu.tscn`
  * Edição cirúrgica em `scenes/player/Player.gd` (instanciar `PlayerHUD`)
* **Testes & Regressão:**
  * `tests/integration/test_sprint09_audio_ui_and_mainmenu.gd` (Portão A)
  * Regressão completa Portão A (todos os testes GUT) + Portão B (`visual_audit.gd` nas 5 zonas + `MainMenu.tscn`)

---

## 1. SUB-TAREFA `09.1` — `AudioDirector.gd` (22 `.OGG`: 15 BASE + 7 CUES DE TRILHA/C09.3 + ÁUDIO 3D ESPACIALIZADO)

### Passo 1.1: Criar `res://scenes/autoloads/AudioDirector.gd`
```gdscript
extends Node
## Gerencia música adaptativa e banco completo de SFX 3D (15 .ogg base + 7 cues C09.3 = 22) via EventBus.

const MUSIC_TRACKS: Dictionary = {
	&"mist": "res://assets/audio/music/music_serra_mist.ogg",
	&"chase": "res://assets/audio/music/music_tension_chase.ogg",
	&"lab": "res://assets/audio/music/music_lab_hum.ogg",
}

const SFX_TRACKS: Dictionary = {
	&"footstep": "res://assets/audio/sfx/sfx_footstep_wood.ogg",
	&"footstep_water": "res://assets/audio/sfx/sfx_footstep_water.ogg",
	&"footstep_gravel": "res://assets/audio/sfx/sfx_footstep_gravel.ogg",
	&"footstep_metal": "res://assets/audio/sfx/sfx_footstep_metal.ogg",
	&"cough": "res://assets/audio/sfx/sfx_cough.ogg",
	&"wood_creak": "res://assets/audio/sfx/sfx_creak_floor.ogg",
	&"fire_crackle": "res://assets/audio/sfx/sfx_fire_crackle.ogg",
	&"camera_flash": "res://assets/audio/sfx/sfx_camera_flash.ogg",
	&"radio_static": "res://assets/audio/sfx/sfx_radio_static.ogg",
	&"forum_ping": "res://assets/audio/sfx/sfx_forum_ping.ogg",
	&"monster_growl": "res://assets/audio/sfx/sfx_monster_growl.ogg",
	&"heartbeat": "res://assets/audio/sfx/sfx_heartbeat.ogg",
}

var _music_streams: Dictionary = {}
var _sfx_streams: Dictionary = {}
var _music_player: AudioStreamPlayer = null
var _ui_sfx_player: AudioStreamPlayer = null
var current_music_key: StringName = &""


func _ready() -> void:
	_preload_all_streams()
	_music_player = AudioStreamPlayer.new()
	add_child(_music_player)
	_ui_sfx_player = AudioStreamPlayer.new()
	add_child(_ui_sfx_player)

	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null:
		if eb.has_signal(&"noise_emitted"):
			eb.connect(&"noise_emitted", _on_noise_emitted)
		if eb.has_signal(&"forum_post_added"):
			eb.connect(&"forum_post_added", func(_id: String) -> void: play_ui_sfx(&"forum_ping"))
		if eb.has_signal(&"clue_unlocked"):
			eb.connect(&"clue_unlocked", func(_id: String) -> void: play_ui_sfx(&"forum_ping"))
		if eb.has_signal(&"player_damaged"):
			eb.connect(&"player_damaged", _on_player_damaged)


func _preload_all_streams() -> void:
	for k: StringName in MUSIC_TRACKS.keys():
		var p: String = String(MUSIC_TRACKS[k])
		if ResourceLoader.exists(p):
			_music_streams[k] = load(p) as AudioStream
	for k: StringName in SFX_TRACKS.keys():
		var p: String = String(SFX_TRACKS[k])
		if ResourceLoader.exists(p):
			_sfx_streams[k] = load(p) as AudioStream


func get_loaded_track_count() -> int:
	return _music_streams.size() + _sfx_streams.size()


func set_music_state(state_key: StringName) -> void:
	if current_music_key == state_key or not _music_streams.has(state_key):
		return
	current_music_key = state_key
	var sm: Node = get_node_or_null("/root/SettingsManager")
	var vol_lin: float = float(sm.get("music_volume")) if (sm != null and "music_volume" in sm) else 0.75
	_music_player.stream = _music_streams[state_key] as AudioStream
	_music_player.volume_db = linear_to_db(maxf(vol_lin, 0.001))
	if not DisplayServer.get_name().to_lower().contains("headless"):
		_music_player.play()


func play_ui_sfx(sfx_key: StringName) -> void:
	if not _sfx_streams.has(sfx_key) or DisplayServer.get_name().to_lower().contains("headless"):
		return
	var sm: Node = get_node_or_null("/root/SettingsManager")
	var vol_lin: float = float(sm.get("sfx_volume")) if (sm != null and "sfx_volume" in sm) else 0.85
	_ui_sfx_player.stream = _sfx_streams[sfx_key] as AudioStream
	_ui_sfx_player.volume_db = linear_to_db(maxf(vol_lin, 0.001))
	_ui_sfx_player.play()


func play_sfx_3d(sfx_key: StringName, world_pos: Vector3) -> void:
	if not _sfx_streams.has(sfx_key) or DisplayServer.get_name().to_lower().contains("headless"):
		return
	if get_tree() == null or get_tree().current_scene == null:
		return
	var player3d: AudioStreamPlayer3D = AudioStreamPlayer3D.new()
	player3d.stream = _sfx_streams[sfx_key] as AudioStream
	player3d.position = world_pos
	player3d.max_distance = 28.0
	var sm: Node = get_node_or_null("/root/SettingsManager")
	var vol_lin: float = float(sm.get("sfx_volume")) if (sm != null and "sfx_volume" in sm) else 0.85
	player3d.volume_db = linear_to_db(maxf(vol_lin, 0.001))
	get_tree().current_scene.add_child(player3d)
	player3d.finished.connect(player3d.queue_free)
	player3d.play()


func _on_noise_emitted(origin: Vector3, _radius: float, source_tag: StringName) -> void:
	if _sfx_streams.has(source_tag):
		play_sfx_3d(source_tag, origin)


func _on_player_damaged(current_hp: float, _max_hp: float) -> void:
	if current_hp <= 40.0 and current_hp > 0.0:
		play_ui_sfx(&"heartbeat")
```

> **Checkpoint `09.1`:** Marque `09.1` como `[x]` em `STATUS.MD`.

---

## 2. SUB-TAREFA `09.2` — `PlayerHUD`, `OptionsMenuUI`, `MainMenu` & CONFIG FINAL

### Passo 2.1: Criar `res://scenes/ui/PlayerHUD.gd` & `.tscn`
HUD minimalista estilo Noir acoplada ao `Player`: exibe Saúde, Estamina, Fome/Sede, Bateria, Máscara, Sangramento, Visor da Câmera em 1ª Pessoa e alerta da Lua Cheia para Dimitri:

```gdscript
class_name PlayerHUD
extends CanvasLayer
## HUD Minimalista Noir: fisiologia, visor de câmera 1a pessoa e alerta Lua Cheia.

@onready var stats_label: Label = $BottomLeftPanel/VBox/StatsLabel
@onready var status_alerts: Label = $BottomLeftPanel/VBox/AlertsLabel
@onready var crosshair: Label = $CenterReticle
@onready var camera_frame: ColorRect = $CameraViewfinderBorder
@onready var curse_vignette: ColorRect = $CurseVignette

var _player: Player = null


func bind_player(p: Player) -> void:
	_player = p
	if _player == null:
		return
	_player.health_changed.connect(func(_c: float, _m: float) -> void: refresh())
	_player.stamina_changed.connect(func(_c: float, _m: float) -> void: refresh())
	_player.mask_state_changed.connect(func(_e: bool, _r: float) -> void: refresh())
	_player.first_person_toggled.connect(_on_first_person_toggled)
	_player.flashlight_toggled.connect(func(_e: bool) -> void: refresh())
	_on_first_person_toggled(_player.is_first_person)
	refresh()


func _process(_delta: float) -> void:
	if _player != null:
		refresh()


func refresh() -> void:
	if _player == null:
		return
	stats_label.text = "HP: %d | Estamina: %d | Fome: %d%% | Sede: %d%% | Lanterna: %d%%" % [
		int(_player.health), int(_player.stamina), int(_player.hunger), int(_player.thirst), int(_player.flashlight_battery)
	]
	var alerts: Array[String] = []
	if _player.is_bleeding:
		alerts.append("[SANGRANDO]")
	if _player.has_mask_equipped:
		alerts.append("[MÁSCARA %ds]" % int(_player.mask_filter_seconds))
	if _player.is_in_toxic_zone and not _player.has_mask_equipped:
		alerts.append("[GÁS TÓXICO - TOSSE!]")

	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var cursed: bool = tcm != null and bool(tcm.call(&"is_dimitri_cursed_active", _player.active_character_id))
	if cursed:
		alerts.append("[LUA CHEIA: MALDIÇÃO LUPINA]")
	if curse_vignette != null:
		curse_vignette.visible = cursed
	status_alerts.text = " ".join(alerts)


func _on_first_person_toggled(enabled: bool) -> void:
	if camera_frame != null:
		camera_frame.visible = enabled
	if crosshair != null:
		crosshair.text = "[  +  ]" if enabled else "•"
```

`res://scenes/ui/PlayerHUD.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/ui/PlayerHUD.gd" id="1_phud"]

[node name="PlayerHUD" type="CanvasLayer"]
layer = 2
script = ExtResource("1_phud")

[node name="CurseVignette" type="ColorRect" parent="."]
visible = false
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
mouse_filter = 2
color = Color(0.45, 0.03, 0.06, 0.14)

[node name="CameraViewfinderBorder" type="ColorRect" parent="."]
visible = false
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
mouse_filter = 2
color = Color(0.05, 0.12, 0.10, 0.08)

[node name="CenterReticle" type="Label" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -36.0
offset_top = -14.0
offset_right = 36.0
offset_bottom = 14.0
horizontal_alignment = 1
text = "•"

[node name="BottomLeftPanel" type="PanelContainer" parent="."]
anchors_preset = 2
anchor_top = 1.0
anchor_bottom = 1.0
offset_left = 16.0
offset_top = -72.0
offset_right = 560.0
offset_bottom = -14.0

[node name="VBox" type="VBoxContainer" parent="BottomLeftPanel"]
layout_mode = 2

[node name="StatsLabel" type="Label" parent="BottomLeftPanel/VBox"]
layout_mode = 2
text = "HP: 100 | Estamina: 100"

[node name="AlertsLabel" type="Label" parent="BottomLeftPanel/VBox"]
layout_mode = 2
text = ""
```

### Passo 2.2: Acoplar `PlayerHUD` no `res://scenes/player/Player.gd` (Edição Cirúrgica)
No final do `_ready()` de `Player.gd`, adicione:
```gdscript
	if ResourceLoader.exists("res://scenes/ui/PlayerHUD.tscn"):
		var hud: PlayerHUD = (load("res://scenes/ui/PlayerHUD.tscn") as PackedScene).instantiate() as PlayerHUD
		add_child(hud)
		hud.bind_player(self)
```

### Passo 2.3: Criar `res://scenes/ui/OptionsMenuUI.gd` & `.tscn`
```gdscript
class_name OptionsMenuUI
extends Control

signal closed

@onready var master_slider: HSlider = $Panel/VBox/MasterSlider
@onready var music_slider: HSlider = $Panel/VBox/MusicSlider
@onready var sfx_slider: HSlider = $Panel/VBox/SfxSlider
@onready var sens_slider: HSlider = $Panel/VBox/SensSlider
@onready var headbob_chk: CheckBox = $Panel/VBox/HeadBobCheck
@onready var flash_chk: CheckBox = $Panel/VBox/ReduceFlashCheck
@onready var invert_chk: CheckBox = $Panel/VBox/InvertYCheck
@onready var res_btn: OptionButton = $Panel/VBox/ResScaleOption
@onready var save_btn: Button = $Panel/VBox/Buttons/SaveBtn
@onready var back_btn: Button = $Panel/VBox/Buttons/BackBtn


func _ready() -> void:
	res_btn.clear()
	res_btn.add_item("100% (Nativo)", 0)
	res_btn.add_item("85% (Balanceado Iris Xe)", 1)
	res_btn.add_item("70% (Máximo FPS)", 2)
	_sync_from_settings()
	save_btn.pressed.connect(apply_and_save)
	back_btn.pressed.connect(func() -> void: visible = false; closed.emit())


func _sync_from_settings() -> void:
	var sm: Node = get_node_or_null("/root/SettingsManager")
	if sm == null:
		return
	master_slider.value = float(sm.get("master_volume"))
	music_slider.value = float(sm.get("music_volume"))
	sfx_slider.value = float(sm.get("sfx_volume"))
	sens_slider.value = float(sm.get("mouse_sensitivity"))
	headbob_chk.button_pressed = bool(sm.get("head_bob_enabled"))
	flash_chk.button_pressed = bool(sm.get("reduce_flashes"))
	invert_chk.button_pressed = bool(sm.get("invert_y"))
	var sc: float = float(sm.get("resolution_scale"))
	res_btn.selected = 0 if sc >= 0.95 else (1 if sc >= 0.80 else 2)


func apply_and_save() -> void:
	var sm: Node = get_node_or_null("/root/SettingsManager")
	if sm == null:
		return
	sm.set("master_volume", master_slider.value)
	sm.set("music_volume", music_slider.value)
	sm.set("sfx_volume", sfx_slider.value)
	sm.set("mouse_sensitivity", sens_slider.value)
	sm.set("head_bob_enabled", headbob_chk.button_pressed)
	sm.set("reduce_flashes", flash_chk.button_pressed)
	sm.set("invert_y", invert_chk.button_pressed)
	var scale_val: float = [1.0, 0.85, 0.70][clampi(res_btn.selected, 0, 2)]
	sm.set("resolution_scale", scale_val)
	sm.call(&"apply_settings")
	sm.call(&"save_settings")
```

`res://scenes/ui/OptionsMenuUI.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/ui/OptionsMenuUI.gd" id="1_opt"]

[node name="OptionsMenuUI" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
script = ExtResource("1_opt")

[node name="Panel" type="PanelContainer" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -240.0
offset_top = -210.0
offset_right = 240.0
offset_bottom = 210.0

[node name="VBox" type="VBoxContainer" parent="Panel"]
layout_mode = 2

[node name="Title" type="Label" parent="Panel/VBox"]
layout_mode = 2
text = "OPÇÕES & ACESSIBILIDADE (UUH-TAPERA)"

[node name="MasterLbl" type="Label" parent="Panel/VBox"]
layout_mode = 2
text = "Volume Geral"

[node name="MasterSlider" type="HSlider" parent="Panel/VBox"]
layout_mode = 2
max_value = 1.0
step = 0.05
value = 0.9

[node name="MusicLbl" type="Label" parent="Panel/VBox"]
layout_mode = 2
text = "Música"

[node name="MusicSlider" type="HSlider" parent="Panel/VBox"]
layout_mode = 2
max_value = 1.0
step = 0.05
value = 0.75

[node name="SfxLbl" type="Label" parent="Panel/VBox"]
layout_mode = 2
text = "Efeitos Sonoros 3D"

[node name="SfxSlider" type="HSlider" parent="Panel/VBox"]
layout_mode = 2
max_value = 1.0
step = 0.05
value = 0.85

[node name="SensLbl" type="Label" parent="Panel/VBox"]
layout_mode = 2
text = "Sensibilidade do Mouse"

[node name="SensSlider" type="HSlider" parent="Panel/VBox"]
layout_mode = 2
min_value = 0.3
max_value = 2.5
step = 0.1
value = 1.0

[node name="HeadBobCheck" type="CheckBox" parent="Panel/VBox"]
layout_mode = 2
button_pressed = true
text = "Balanço de Câmera (Head-Bob)"

[node name="ReduceFlashCheck" type="CheckBox" parent="Panel/VBox"]
layout_mode = 2
text = "Reduzir Flashes Intensos (Acessibilidade)"

[node name="InvertYCheck" type="CheckBox" parent="Panel/VBox"]
layout_mode = 2
text = "Inverter Eixo Y"

[node name="ResScaleOption" type="OptionButton" parent="Panel/VBox"]
layout_mode = 2

[node name="Buttons" type="HBoxContainer" parent="Panel/VBox"]
layout_mode = 2

[node name="SaveBtn" type="Button" parent="Panel/VBox/Buttons"]
layout_mode = 2
size_flags_horizontal = 3
text = "Aplicar & Salvar"

[node name="BackBtn" type="Button" parent="Panel/VBox/Buttons"]
layout_mode = 2
size_flags_horizontal = 3
text = "Voltar"
```

### Passo 2.4: Criar `res://scenes/ui/MainMenu.gd` & `.tscn` (Cena Inicial Oficial)
```gdscript
class_name MainMenu
extends Control
## Menu Principal UUH: As Ruínas de Tapera (Cartoon Noir + Neon Urbano + Gótico Tropical).

@onready var new_game_btn: Button = $CenterPanel/VBox/NewGameBtn
@onready var continue_btn: Button = $CenterPanel/VBox/ContinueBtn
@onready var options_btn: Button = $CenterPanel/VBox/OptionsBtn
@onready var quit_btn: Button = $CenterPanel/VBox/QuitBtn
@onready var options_ui: OptionsMenuUI = $OptionsMenuUI


func _ready() -> void:
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	options_ui.visible = false
	continue_btn.disabled = not FileAccess.file_exists(SaveSystem.SAVE_FILE)
	new_game_btn.pressed.connect(on_new_game_pressed)
	continue_btn.pressed.connect(on_continue_pressed)
	options_btn.pressed.connect(func() -> void: options_ui.visible = true)
	quit_btn.pressed.connect(func() -> void: get_tree().quit())

	var ad: Node = get_node_or_null("/root/AudioDirector")
	if ad != null and ad.has_method(&"set_music_state"):
		ad.call(&"set_music_state", &"mist")


func on_new_game_pressed() -> void:
	get_tree().change_scene_to_file("res://scenes/ui/CharacterSelectUI.tscn")


func on_continue_pressed() -> void:
	if SaveSystem.load_game():
		ZoneRouter.change_zone(SaveSystem.current_zone_path)
```

`res://scenes/ui/MainMenu.tscn`:
```ini
[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://scenes/ui/MainMenu.gd" id="1_mm"]
[ext_resource type="PackedScene" path="res://scenes/ui/OptionsMenuUI.tscn" id="2_opt"]

[node name="MainMenu" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
script = ExtResource("1_mm")

[node name="Backdrop" type="ColorRect" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
color = Color(0.015, 0.02, 0.035, 1)

[node name="CenterPanel" type="PanelContainer" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -220.0
offset_top = -170.0
offset_right = 220.0
offset_bottom = 170.0

[node name="VBox" type="VBoxContainer" parent="CenterPanel"]
layout_mode = 2
theme_override_constants/separation = 12

[node name="Title" type="Label" parent="CenterPanel/VBox"]
layout_mode = 2
horizontal_alignment = 1
text = "URBEX UNDERGROUND HUNTERS\nAS RUÍNAS DE TAPERA"

[node name="NewGameBtn" type="Button" parent="CenterPanel/VBox"]
custom_minimum_size = Vector2(0, 44)
layout_mode = 2
text = "Novo Jogo (9 Exploradores UUH)"

[node name="ContinueBtn" type="Button" parent="CenterPanel/VBox"]
custom_minimum_size = Vector2(0, 44)
layout_mode = 2
text = "Continuar Expedição"

[node name="OptionsBtn" type="Button" parent="CenterPanel/VBox"]
custom_minimum_size = Vector2(0, 44)
layout_mode = 2
text = "Opções & Acessibilidade"

[node name="QuitBtn" type="Button" parent="CenterPanel/VBox"]
custom_minimum_size = Vector2(0, 44)
layout_mode = 2
text = "Sair"

[node name="OptionsMenuUI" parent="." instance=ExtResource("2_opt")]
visible = false
layout_mode = 1
```

### Passo 2.5: Registrar `AudioDirector` & `MainMenu.tscn` no `project.godot`
Crie `tools/register_s09_settings.gd`, execute e apague:
```gdscript
extends SceneTree

func _initialize() -> void:
	ProjectSettings.set_setting("autoload/AudioDirector", "*res://scenes/autoloads/AudioDirector.gd")
	ProjectSettings.set_setting("application/run/main_scene", "res://scenes/ui/MainMenu.tscn")
	var err: Error = ProjectSettings.save()
	print("[S09 SETTINGS] ", error_string(err))
	quit(0 if err == OK else 1)
```
```powershell
godot --headless -s res://tools/register_s09_settings.gd
Remove-Item tools/register_s09_settings.gd
```

> **Checkpoint `09.2`:** Marque `09.2` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `09.3` — REGRESSÃO TOTAL PORTÃO A + PORTÃO B NAS 5 ZONAS & `v1.0.0`

### Passo 3.1: Criar `res://tests/integration/test_sprint09_audio_ui_and_mainmenu.gd`
```gdscript
extends GutTest
## Portão A — Sprint 09: Valida AudioDirector (22 .ogg), PlayerHUD, OptionsMenuUI e MainMenu.

func test_audio_director_loads_all_15_tracks() -> void:
	assert_eq(AudioDirector.get_loaded_track_count(), 15, "AudioDirector deve carregar 3 músicas + 12 SFX (.ogg)")
	AudioDirector.set_music_state(&"mist")
	assert_eq(AudioDirector.current_music_key, &"mist")
	AudioDirector.set_music_state(&"chase")
	assert_eq(AudioDirector.current_music_key, &"chase")


func test_options_menu_persists_accessibility_and_iris_xe_scale() -> void:
	var opt: OptionsMenuUI = (load("res://scenes/ui/OptionsMenuUI.tscn") as PackedScene).instantiate() as OptionsMenuUI
	add_child_autofree(opt)
	await get_tree().process_frame
	opt.headbob_chk.button_pressed = false
	opt.flash_chk.button_pressed = true
	opt.res_btn.selected = 1 # 85% Iris Xe
	opt.apply_and_save()

	SettingsManager.head_bob_enabled = true
	SettingsManager.load_settings()
	assert_false(SettingsManager.head_bob_enabled)
	assert_true(SettingsManager.reduce_flashes)
	assert_almost_eq(SettingsManager.resolution_scale, 0.85, 0.01)


func test_main_menu_configured_and_player_hud_attached() -> void:
	assert_eq(String(ProjectSettings.get_setting("application/run/main_scene")), "res://scenes/ui/MainMenu.tscn")
	var mm: MainMenu = (load("res://scenes/ui/MainMenu.tscn") as PackedScene).instantiate() as MainMenu
	add_child_autofree(mm)
	await get_tree().process_frame
	assert_not_null(mm.new_game_btn)

	var p: Player = (load("res://scenes/player/Player.tscn") as PackedScene).instantiate() as Player
	add_child_autofree(p)
	await get_tree().process_frame
	var hud: PlayerHUD = p.find_child("PlayerHUD", true, false) as PlayerHUD
	assert_not_null(hud, "Player deve possuir PlayerHUD acoplada")
```

### Passo 3.2: Bateria de Regressão Total (Portão A + Portão B em Todas as Zonas!)
1. **Portão A (Suíte Completa GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
   *(Obrigatório: `100%` dos testes verdes e `0` erros!)*

2. **Portão B Completo (Janela Gráfica Real — Menu + Todas as 5 Zonas):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/ui/MainMenu.tscn --mode=ui
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/hub/Z01_CidadeTapera.tscn
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z04_Catacumbas.tscn
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z05_UsinaAtlantica.tscn
   ```
   *(Confirme `[AUDIT PASS]` e FPS `>= 45` em cada uma das 5 zonas!)*

---

## 4. SUB-TAREFA `09.4` — LIMPEZA DE SSD, `STATUS.MD` & RELEASE `v1.0.0`

1. **Auditoria de SSD ("Hogwarts"):**
   * Apague arquivos temporários em `temp_assets/` após confirmar os screenshots finais.
   * Verifique espaço livre restante no disco e tamanho total da pasta `assets/`.
2. **Atualize `STATUS.MD`:**
   * Marque `09.1` a `09.4` como `[x]`.
   * Atualize Seção 1: `Status Geral: RELEASE V1.0.0 CONCLUÍDA — PORTÃO A + PORTÃO B APROVADOS NAS 5 ZONAS`.
3. **Commit Final & Tag `v1.0.0` no GitHub (`UUH-TAPERA`):**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-09): AudioDirector 22 OGG, PlayerHUD, OptionsMenuUI, MainMenu e Release v1.0.0"
   git tag -a "v1.0.0" -m "Release v1.0.0 UUH: As Ruinas de Tapera validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
4. **Entregue ao Mestre Éder o relatório final:** contagem total de testes GUT verdes, FPS medido em cada zona (`Z01`–`Z05`), status do MPFB2, espaço livre no SSD e confirmação do push da tag `v1.0.0`!

---

## ADENDO LOTE C — HUD DE SISTEMAS, ÁUDIO DE TRILHA, MENU COM RANK E REGRESSÃO TOTAL (`C09.x`)

> Fontes: `GDD.MD` §3.3/§4.5/§6.1/§7, `TRILHAS.MD` (127 sub-tramas), Adendo FERRAMENTAS-C. Aplicar **antes** da regressão `09.3`, sem renumerar `09.1–09.4`.

### `C09.1` — `PlayerHUD`: humor, rank e trio (acréscimo ao HUD existente)
Ao `PlayerHUD.gd` atual, adicionar três blocos ligados pelos sinais que já existem (`Player.player_stats_changed`/`EventBus.player_stats_changed`):
```gdscript
## Acrescimos C09.1 no PlayerHUD (nao tocar no layout Noir existente).
@onready var mood_label: Label = $MoodLabel ## estado atual (calmo/focado/.../medo)
@onready var rank_label: Label = $RankLabel ## "Rank E • 62★" do personagem ativo
@onready var trio_row: HBoxContainer = $TrioRow ## retratos/nomes dos 3 membros (so apos Rank E)

func _on_stats_changed(stats: Dictionary) -> void:
	mood_label.text = "Humor: %s" % str(stats.get("mood", "calmo"))
	mood_label.modulate = _mood_color(str(stats.get("mood", "calmo")))

func _refresh_rank_and_trio() -> void:
	var cid: String = SaveSystem.active_character_id
	rank_label.text = "Rank %s • %d★" % [SaveSystem.rank_for_stars(SaveSystem.character_stars(cid)), SaveSystem.character_stars(cid)]
	trio_row.visible = SaveSystem.trio_unlocked_for(cid)
```
Cores do humor: positivo = ciano/verde suave; `ansiedade/nervosismo` = âmbar; `medo/paranoia` = vermelho/violeta; `raiva` = laranja; `solidao` = cinza-azulado. Acessibilidade: indicador **nunca** só por cor (texto sempre visível — já exigido nas `OptionsMenuUI`).

### `C09.2` — Jornal de trilhas no Smartphone (aba nova, sem sistema novo)
Na `ForumSmartphoneUI` (Sprint-03), a aba **Diário** passa a listar as 30 trilhas de `TRILHAS.MD` (título + estado derivado só de `SaveSystem.trail_flags`): não iniciada (sem `trNN_*`), em curso (alguma flag), concluída (todas as flags principais da trilha — lista derivada da §7 do GDD, por prefixo `TRNN-`). Nenhum texto de trilha vive na UI: só título + contagem de troféus da §7 já coletados. É leitura do save, zero regra nova.

### `C09.3` — `AudioDirector`: +7 cues de trilha (banco 15 → 22 `.ogg`)
Gerar/adicionar ao banco (Adendo FERRAMENTAS-C §7): `marteladas_fantasma.ogg` (loop ritmado, TR-01), `respiracao_ansiosa.ogg` (loop no estado `ansiedade`), `batimento_panico.ogg` (loop no `medo`, camada sobre a música), `sino_matriz.ogg` (TR-20/igreja), `sino_escola.ogg` (TR-22), `latidos_gravados.ogg` (alarme do Cinema, TR-16), `chuva_galeria.ogg` (ambiente de enxurrada, TR-05). Registro no `AudioDirector` pelo mesmo padrão dos 15 atuais (bus + volume por camada de perigo já existente — só adicionar as chaves). **Varredura de contagem obrigatória no fechamento do sprint:** atualizar `15 .ogg` → `22 .ogg` em `ESCOPO-GAME.MD`, `STATUS.MD` §3 e cabeçalhos do Sprint-01/09 na mesma mudança.

### `C09.4` — `MainMenu` com progressão (Continuar informativo)
No botão Continuar (já existente), mostrar abaixo do título: personagem ativo + rank/estrelas + (se houver) os 2 companheiros do trio. **Novo Jogo** apaga também os campos do Lote C (`stars_by_character`, `trio_by_character`, `unlocked_specials`, `contacts`, `trail_flags`, `discovered_locations`, `delivered_items`) via `SaveSystem.reset_state()` estendido (C03.3). Nenhuma regra nova no menu.

### `C09.5` — Regressão total do Lote B/C (antes do `09.3`)
Arquivo `tests/integration/test_sprint09_lotec_regressao.gd` (Portão A) com, no mínimo:
1. **Cadeia TR-01 ponta a ponta por flags:** `tr01_rumor → tr01_capsule → tr01_bilhete → tr01_diary → tr01_page → tr01_clarice_diary/iron_key` respeitando cada portão (noite, senha, guardião condicional) — com save semeado em `tests/`.
2. **Cadeia TR-02:** cripta de Joaquim só acorda com `tr02_parchment + tr02_painting_compare + tr02_filhos_symbol`.
3. **Qualquer-personagem:** repetir os checks de interação de TR-01 com o perfil da Clara **e** do Raimundo (troca de `active_character_id` no save de teste) — asserções idênticas de flags.
4. **Cobertura de troféus:** todos os 155 IDs distintos da `GDD.MD` §7 existem como `TrophyData`/entrada de dados gerada (o compartilhado TR01-10/TR04-08 conta uma vez); nenhum ID duplicado.
5. **Amnésia em regressão:** com Dimitri cursed, `record_trophy` de TR-04 não persiste; ao amanhecer (forma off), o mesmo troféu persiste.
*Portão B:* além das 5 zonas, screenshots novos dos POIs dos adendos (`cemiterio_cripta` Z01, `porao_cofre` Z03/Z02, `cabana_norte` Z04, `usina_enfermaria` Z05) e medição de FPS com trio ativo no playground do Sprint-02 (meta ≥45 na Iris Xe mantida).

### `C09.6` — Áudio v2 híbrido: stems, buses/reverb e via opcional ACE-Step (`AudioDirector`)
> Desenho aprovado no Spike S0.6 (ver `FERRAMENTAS.MD` §10.3b). A Via A procedural é o caminho certo; a Via B (ACE-Step/MCP) só entra nas faixas que passarem no gate de tempo/licença/qualidade.

1. **Buses e reverb** (sobre o `AudioDirector` atual, sem trocar a API `set_music_state`/`play_sfx_3d`): criar os buses `Master > Music, SFX, Ambience` (o `AudioStreamPlayer` de música vai p/ `Music`, os 3D p/ `SFX`, os loops de ambiente p/ `Ambience`) e um bus auxiliar `ReverbCave` com `AudioEffectReverb` (decay longo, wet moderado) + `ReverbTech` (decay curto metálico); cada área (cidade/mata = seco, Catacumbas/esgotos = cave, estrato técnico = tech) ajusta o `send` dos players **da área** via um helper `set_area_reverb(kind: String) -> void` chamado pelo `ZoneRouter` na transição.
2. **Música em stems com crossfade:** substituir a troca seca de stream por 3 players (`pad`, `pulse`, `motif`) com volumes por estado; nova API `set_tension_level(level: int) -> void` (0 exploração · 1 cautela · 2 perigo · 3 perseguição — alimentada pelo `ThreatDirector`) que ajusta os ganhos dos stems com `linear_to_db` e crossfade de 1,5 s entre estados. Stems por bioma usam o mesmo formato de nome (`music_{bioma}_{stem}.ogg`): Via A = gerados pelo `gen_audio.py` v2 (pad menor detunado, pulso existente, motivo Karplus-Strong FM/sinos); Via B = WAVs do ACE-Step separados em stems quando disponíveis, tratados no Audacity (loop com crossfade + normalização) e convertidos p/ `assets/audio/music_ai/`.
3. **Loops seamless:** todo loop novo (ambiência e stems) é renderizado com 2× a duração e cruzamento das metades; validar por script simples (diferença RMS entre a última e a primeira janela de 50 ms < limiar) antes de baixar p/ `assets/audio/`.
4. **Pool de SFX 3D:** trocar o `AudioStreamPlayer3D.new()` por chamada por um pool fixo de 8 players reutilizáveis (`_sfx_pool: Array[AudioStreamPlayer3D]`, cada `play_sfx_3d` pega o primeiro livre e devolve no `finished`) — mesmo comportamento externo, sem churn de nós em cenas com muitos gatilhos sonoros.
5. **Masterização:** SFX sempre mono (loudness-alvo por categoria, pico ≈ −1 dBFS); stems de música **estéreo**; nenhum arquivo entra sem passar pelo ffmpeg do `gen_audio.py` (mesmo pipeline de export da §7).
*Testes (somam ao C09.5):* `set_tension_level(3)` eleva `pulse` e baixa `pad` sem trocar de stream à força; `set_area_reverb("cave")` roteia o bus auxiliar; o pool reutiliza players após `finished`; todo loop do banco novo passa no teste de fronteira (RMS). Capas de conteúdo (quais stems/cues por trilha) seguem `TRILHAS.MD` §4 e os cues de C09.3.