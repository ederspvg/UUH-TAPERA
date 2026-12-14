# SPRINT-02.MD — Núcleo Base, `Player.gd` Definitivo, Câmera 360° & Animações Cartoon Noir

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`02.1` $\rightarrow$ `02.2` $\rightarrow$ `02.3` $\rightarrow$ `02.4`) atualizando `STATUS.MD` após cada passo.
> * **NÃO** improvise scripts; copie literalmente todos os scripts `.gd` e `.tscn` prontos abaixo.
> * Só escreva código novo se algum teste do Portão A ou Portão B acusar erro real (e registre em `PATCH-UPDATE.MD`).

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Autoloads & Core FSM:**
  * `scenes/autoloads/EventBus.gd` & `scenes/autoloads/SettingsManager.gd`
  * `tools/register_autoloads_s02.gd` (temporário para registrar autoloads no `project.godot`)
  * `scripts/State.gd` & `scripts/StateMachine.gd`
* **Player & Estados:**
  * `scenes/player/Player.gd` & `scenes/player/Player.tscn`
  * `scenes/player/states/PlayerIdleState.gd`, `PlayerWalkState.gd`, `PlayerSprintState.gd`, `PlayerCrouchState.gd`
* **Arena & Testes (Portão A + Portão B):**
  * `scenes/tests/PlayerPlayground.gd` & `scenes/tests/PlayerPlayground.tscn`
  * `tests/integration/test_sprint02_player_real.gd`

---

## 1. SUB-TAREFA `02.1` — `EventBus`, `SettingsManager`, `StateMachine` & ESTADOS FSM

### Passo 1.1: Criar `res://scenes/autoloads/EventBus.gd`
```gdscript
extends Node
## Barramento Global de Sinais Desacoplados (UUH-TAPERA).

@warning_ignore("unused_signal")
signal noise_emitted(origin: Vector3, radius: float, source_tag: StringName)
@warning_ignore("unused_signal")
signal light_exposure_changed(origin: Vector3, intensity: float)
@warning_ignore("unused_signal")
signal blood_trail_dropped(origin: Vector3)
@warning_ignore("unused_signal")
signal player_damaged(current_hp: float, max_hp: float)
@warning_ignore("unused_signal")
signal player_stats_changed(stats: Dictionary)
@warning_ignore("unused_signal")
signal interaction_prompt_changed(visible_flag: bool, prompt_text: String)
@warning_ignore("unused_signal")
signal interaction_triggered(action_id: StringName, payload: Dictionary)
@warning_ignore("unused_signal")
signal clue_unlocked(clue_id: String)
@warning_ignore("unused_signal")
signal trophy_unlocked(trophy_id: String)
@warning_ignore("unused_signal")
signal forum_post_added(post_id: String)
@warning_ignore("unused_signal")
signal infraction_recorded(zone_id: String, level: int, fine_amount: int, is_arrested: bool)
@warning_ignore("unused_signal")
signal period_changed(period_name: String, is_full_moon: bool)
```

### Passo 1.2: Criar `res://scenes/autoloads/SettingsManager.gd`
```gdscript
extends Node
## Gerencia preferências de áudio, acessibilidade e escala de resolução (Intel Iris Xe).

const SETTINGS_PATH: String = "user://uuh_settings.cfg"

var master_volume: float = 0.9
var music_volume: float = 0.75
var sfx_volume: float = 0.85
var mouse_sensitivity: float = 1.0
var invert_y: bool = false
var head_bob_enabled: bool = true
var reduce_flashes: bool = false
var resolution_scale: float = 1.0 # 1.0, 0.85 ou 0.70 para Intel Iris Xe


func _ready() -> void:
	load_settings()
	apply_settings()


func save_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("audio", "master_volume", master_volume)
	cfg.set_value("audio", "music_volume", music_volume)
	cfg.set_value("audio", "sfx_volume", sfx_volume)
	cfg.set_value("controls", "mouse_sensitivity", mouse_sensitivity)
	cfg.set_value("controls", "invert_y", invert_y)
	cfg.set_value("accessibility", "head_bob_enabled", head_bob_enabled)
	cfg.set_value("accessibility", "reduce_flashes", reduce_flashes)
	cfg.set_value("graphics", "resolution_scale", resolution_scale)
	cfg.save(SETTINGS_PATH)


func load_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	if cfg.load(SETTINGS_PATH) != OK:
		return
	master_volume = float(cfg.get_value("audio", "master_volume", master_volume))
	music_volume = float(cfg.get_value("audio", "music_volume", music_volume))
	sfx_volume = float(cfg.get_value("audio", "sfx_volume", sfx_volume))
	mouse_sensitivity = float(cfg.get_value("controls", "mouse_sensitivity", mouse_sensitivity))
	invert_y = bool(cfg.get_value("controls", "invert_y", invert_y))
	head_bob_enabled = bool(cfg.get_value("accessibility", "head_bob_enabled", head_bob_enabled))
	reduce_flashes = bool(cfg.get_value("accessibility", "reduce_flashes", reduce_flashes))
	resolution_scale = clampf(float(cfg.get_value("graphics", "resolution_scale", resolution_scale)), 0.5, 1.0)


func apply_settings() -> void:
	if get_viewport() != null:
		get_viewport().scaling_3d_scale = resolution_scale
	var master_idx: int = AudioServer.get_bus_index(&"Master")
	if master_idx >= 0:
		AudioServer.set_bus_volume_db(master_idx, linear_to_db(maxf(master_volume, 0.001)))
```

### Passo 1.3: Registrar Autoloads no `project.godot`
Crie `tools/register_autoloads_s02.gd` temporário e execute:
```gdscript
extends SceneTree

func _initialize() -> void:
	ProjectSettings.set_setting("autoload/EventBus", "*res://scenes/autoloads/EventBus.gd")
	ProjectSettings.set_setting("autoload/SettingsManager", "*res://scenes/autoloads/SettingsManager.gd")
	var err: Error = ProjectSettings.save()
	print("[AUTOLOADS S02] ", error_string(err))
	quit(0 if err == OK else 1)
```
```powershell
godot --headless -s res://tools/register_autoloads_s02.gd
Remove-Item tools/register_autoloads_s02.gd
```

### Passo 1.4: Criar `res://scripts/State.gd` & `res://scripts/StateMachine.gd`
`res://scripts/State.gd`:
```gdscript
class_name State
extends Node
## Classe base para estados explícitos da FSM.

var state_machine: StateMachine = null
var actor: Node = null


func enter(_msg: Dictionary = {}) -> void:
	pass


func exit() -> void:
	pass


func handle_input(_event: InputEvent) -> void:
	pass


func update(_delta: float) -> void:
	pass


func physics_update(_delta: float) -> void:
	pass
```

`res://scripts/StateMachine.gd`:
```gdscript
class_name StateMachine
extends Node
## Máquina de Estados Finita explícita e genérica.

signal transitioned(state_name: StringName)

@export var initial_state: State = null

var current_state: State = null
var _states: Dictionary = {}


func init(target_actor: Node) -> void:
	_states.clear()
	for child: Node in get_children():
		if child is State:
			var st: State = child as State
			st.state_machine = self
			st.actor = target_actor
			_states[StringName(st.name)] = st

	if initial_state != null:
		current_state = initial_state
		current_state.enter()
	elif not _states.is_empty():
		var first_key: StringName = _states.keys()[0]
		current_state = _states[first_key] as State
		current_state.enter()


func has_state(state_name: StringName) -> bool:
	return _states.has(state_name)


func get_current_state_name() -> StringName:
	return StringName(current_state.name) if current_state != null else &""


func transition_to(target_state_name: StringName, msg: Dictionary = {}) -> void:
	if not _states.has(target_state_name):
		push_warning("[StateMachine] Estado inexistente: " + String(target_state_name))
		return
	var next_state: State = _states[target_state_name] as State
	if next_state == current_state:
		return
	if current_state != null:
		current_state.exit()
	current_state = next_state
	current_state.enter(msg)
	transitioned.emit(target_state_name)


func physics_update(delta: float) -> void:
	if current_state != null:
		current_state.physics_update(delta)


func update(delta: float) -> void:
	if current_state != null:
		current_state.update(delta)
```

### Passo 1.5: Criar os 4 Estados do Jogador (`res://scenes/player/states/`)
`PlayerIdleState.gd`:
```gdscript
extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	p.apply_horizontal_movement(delta, 0.0)
	p.recover_stamina(p.stamina_regen_rate * delta)

	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	if p.get_move_direction_world() != Vector3.ZERO:
		if Input.is_action_pressed(&"sprint") and p.can_sprint():
			state_machine.transition_to(&"Sprint")
		else:
			state_machine.transition_to(&"Walk")
```

`PlayerWalkState.gd`:
```gdscript
extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	var dir: Vector3 = p.apply_horizontal_movement(delta, p.walk_speed)
	p.recover_stamina(p.stamina_regen_rate * 0.65 * delta)
	if dir == Vector3.ZERO and Vector2(p.velocity.x, p.velocity.z).length() < 0.15:
		state_machine.transition_to(&"Idle")
	elif Input.is_action_pressed(&"sprint") and p.can_sprint() and dir != Vector3.ZERO:
		state_machine.transition_to(&"Sprint")
```

`PlayerSprintState.gd`:
```gdscript
extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	var dir: Vector3 = p.apply_horizontal_movement(delta, p.sprint_speed)
	p.consume_stamina(p.stamina_drain_rate * delta)
	if dir == Vector3.ZERO:
		state_machine.transition_to(&"Idle")
	elif not Input.is_action_pressed(&"sprint") or not p.can_sprint():
		state_machine.transition_to(&"Walk")
```

`PlayerCrouchState.gd`:
```gdscript
extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if not p.is_crouching:
		state_machine.transition_to(&"Idle")
		return
	p.apply_horizontal_movement(delta, p.crouch_speed)
	p.recover_stamina(p.stamina_regen_rate * 0.8 * delta)
```

> **Checkpoint `02.1`:** Atualize `STATUS.MD` marcando `02.1` como `[x]`.

---

## 2. SUB-TAREFA `02.2` & `02.3` — `Player.gd`, `Player.tscn` & CONEXÃO REAL `AnimationPlayer`

### Passo 2.1: Criar `res://scenes/player/Player.gd` (Completo e Tipado)
Este script já integra:
* Câmera 360° resiliente (*Over-the-Shoulder* + captura automática + clique para recapturar + arraste botão meio + `Q`/`R`);
* Giro corporal suave estilo *The Wolf Among Us* / *Alan Wake 1*;
* Modo Ferramenta 1ª Pessoa ocultando `VisualRoot`;
* Aplicação automática do shader **Cartoon Noir** + contorno `0.008` ao carregar qualquer um dos 9 personagens;
* Conexão real ao `AnimationPlayer` com `LOOP_LINEAR` forçado em `Idle`, `Walk`, `Run`, `Crouch`, `Injured_Limp` e `Aim_Flashlight`;
* Fisiologia completa: Saúde, Estamina, Fome, Sede, Sangramento (`Injured_Limp`), Máscara (filtro contra gás + disfarce contra Proibição).

```gdscript
class_name Player
extends CharacterBody3D
## Controlador Principal 3a Pessoa Over-the-Shoulder + Modo 1a Pessoa + Shader Cartoon Noir (UUH-TAPERA).

signal first_person_toggled(enabled: bool)
signal flashlight_toggled(enabled: bool)
signal stamina_changed(current: float, maximum: float)
signal health_changed(current: float, maximum: float)
signal mask_state_changed(equipped: bool, filter_ratio: float)

@export_group("Movimento & Fisiologia")
@export var walk_speed: float = 3.6
@export var sprint_speed: float = 6.2
@export var crouch_speed: float = 2.0
@export var gravity: float = 18.0
@export var max_health: float = 100.0
@export var max_stamina: float = 100.0
@export var stamina_drain_rate: float = 24.0
@export var stamina_regen_rate: float = 16.0
@export var body_turn_speed: float = 10.0

@export_group("Camera 360 & Modo Ferramenta")
@export var mouse_sensitivity: float = 0.0026
@export var key_turn_speed: float = 2.2
@export var min_pitch_deg: float = -55.0
@export var max_pitch_deg: float = 65.0
@export var ots_spring_length: float = 2.25
@export var ots_shoulder_offset: Vector3 = Vector3(0.58, 1.52, 0.0)
@export var first_person_offset: Vector3 = Vector3(0.0, 1.56, -0.10)
@export var ots_fov: float = 70.0
@export var tool_fov: float = 52.0

@export_group("Modelo & Equipamentos")
@export var default_model_path: String = "res://assets/models/characters/clara_lopez.fbx"
@export var battery_drain_rate: float = 0.65

# Câmera e Input
var camera_yaw: float = 0.0
var camera_pitch: float = -0.10
var is_first_person: bool = false
var is_flashlight_on: bool = true
var is_crouching: bool = false
var is_ui_blocking: bool = false
var _is_middle_dragging: bool = false

# Fisiologia UUH
var active_character_id: String = "clara_lopez"
var health: float = 100.0
var stamina: float = 100.0
var hunger: float = 100.0
var thirst: float = 100.0
var _sprint_exhausted: bool = false
var is_bleeding: bool = false
var is_in_toxic_zone: bool = false
var is_in_water: bool = false
var has_mask_equipped: bool = false
var mask_filter_seconds: float = 90.0
var max_mask_filter_seconds: float = 90.0
var flashlight_battery: float = 100.0
var stealth_bonus: float = 1.0
var is_mute_character: bool = false

var _step_timer: float = 0.0
var _cough_timer: float = 0.0
var _blood_timer: float = 0.0
var _bob_phase: float = 0.0
var _white_fallback: ImageTexture = null

@onready var collision_shape: CollisionShape3D = $CollisionShape3D
@onready var visual_root: Node3D = $VisualRoot
@onready var camera_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D
@onready var flashlight_pivot: Node3D = $FlashlightPivot
@onready var flashlight: SpotLight3D = $FlashlightPivot/SpotLight3D
@onready var flashlight_cone: MeshInstance3D = $FlashlightPivot/FlashlightCone
@onready var state_machine: StateMachine = get_node_or_null("StateMachine") as StateMachine

var _model_instance: Node3D = null
var _anim_player: AnimationPlayer = null
var _current_anim: StringName = &""
var _standing_height: float = 1.72
var _crouch_height: float = 1.08


func _ready() -> void:
	add_to_group(&"player")
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_fallback = ImageTexture.create_from_image(img)

	health = max_health
	stamina = max_stamina
	_ensure_input_actions()
	_setup_camera_defaults()
	_load_character_model(default_model_path)
	set_flashlight_enabled(is_flashlight_on)

	if state_machine != null:
		state_machine.init(self)

	if not DisplayServer.get_name().to_lower().contains("headless") and not is_ui_blocking:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _ensure_input_actions() -> void:
	var keys: Dictionary = {
		&"move_forward": KEY_W,
		&"move_backward": KEY_S,
		&"move_left": KEY_A,
		&"move_right": KEY_D,
		&"sprint": KEY_SHIFT,
		&"crouch": KEY_C,
		&"flashlight": KEY_F,
		&"interact": KEY_E,
		&"use_mask": KEY_M,
		&"inventory": KEY_TAB,
		&"turn_left": KEY_Q,
		&"turn_right": KEY_R,
	}
	for act: StringName in keys.keys():
		if not InputMap.has_action(act):
			InputMap.add_action(act)
			var ev: InputEventKey = InputEventKey.new()
			ev.physical_keycode = int(keys[act])
			InputMap.action_add_event(act, ev)
	if not InputMap.has_action(&"inspect_camera"):
		InputMap.add_action(&"inspect_camera")
		var mb: InputEventMouseButton = InputEventMouseButton.new()
		mb.button_index = MOUSE_BUTTON_RIGHT
		InputMap.action_add_event(&"inspect_camera", mb)


func _setup_camera_defaults() -> void:
	if camera_pivot != null:
		camera_pivot.position = ots_shoulder_offset
		camera_pivot.rotation = Vector3(camera_pitch, camera_yaw, 0.0)
	if spring_arm != null:
		spring_arm.spring_length = ots_spring_length
		spring_arm.add_excluded_object(get_rid())
	if camera != null:
		camera.fov = ots_fov
		camera.current = true


func _unhandled_input(event: InputEvent) -> void:
	if is_ui_blocking:
		return

	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
			if Input.get_mouse_mode() != Input.MOUSE_MODE_CAPTURED and not DisplayServer.get_name().to_lower().contains("headless"):
				Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		elif mb.button_index == MOUSE_BUTTON_MIDDLE:
			_is_middle_dragging = mb.pressed

	if event is InputEventMouseMotion:
		var motion: InputEventMouseMotion = event as InputEventMouseMotion
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED or _is_middle_dragging:
			rotate_camera(motion.relative)
	elif event.is_action_pressed(&"inspect_camera"):
		set_first_person_mode(true)
	elif event.is_action_released(&"inspect_camera"):
		set_first_person_mode(false)
	elif event.is_action_pressed(&"flashlight"):
		set_flashlight_enabled(not is_flashlight_on)
	elif event.is_action_pressed(&"use_mask"):
		toggle_mask()
	elif event.is_action_pressed(&"crouch"):
		set_crouching(not is_crouching)
	elif event.is_action_pressed(&"ui_cancel"):
		var next_mode: Input.MouseMode = Input.MOUSE_MODE_VISIBLE if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED else Input.MOUSE_MODE_CAPTURED
		Input.set_mouse_mode(next_mode)


func rotate_camera(relative: Vector2) -> void:
	var sens: float = _get_effective_mouse_sensitivity()
	camera_yaw = wrapf(camera_yaw - relative.x * sens, -PI, PI)
	var invert_y: float = -1.0 if _is_invert_y_enabled() else 1.0
	camera_pitch = clampf(camera_pitch - relative.y * sens * invert_y, deg_to_rad(min_pitch_deg), deg_to_rad(max_pitch_deg))
	_apply_camera_transform()


func _apply_camera_transform() -> void:
	if camera_pivot != null:
		camera_pivot.rotation = Vector3(camera_pitch, camera_yaw, 0.0)
	if flashlight_pivot != null:
		flashlight_pivot.rotation = Vector3(camera_pitch, camera_yaw, 0.0)


func _physics_process(delta: float) -> void:
	var key_turn: float = Input.get_axis(&"turn_right", &"turn_left")
	if absf(key_turn) > 0.01:
		camera_yaw = wrapf(camera_yaw + key_turn * key_turn_speed * delta, -PI, PI)
		_apply_camera_transform()

	if not is_on_floor():
		velocity.y -= gravity * delta
	else:
		velocity.y = maxf(velocity.y, -0.5)

	if state_machine != null:
		state_machine.physics_update(delta)

	move_and_slide()
	_update_physiology(delta)
	_update_flashlight_drain(delta)
	_update_head_bob(delta)
	_update_animations(delta)


func get_move_direction_world() -> Vector3:
	var input_vec: Vector2 = Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_backward")
	if input_vec.length_squared() < 0.001:
		return Vector3.ZERO
	var yaw_basis: Basis = Basis(Vector3.UP, camera_yaw)
	return (yaw_basis * Vector3(input_vec.x, 0.0, input_vec.y)).normalized()


func apply_horizontal_movement(delta: float, target_speed: float) -> Vector3:
	var move_dir: Vector3 = get_move_direction_world()
	var mod: float = (0.75 if is_bleeding else 1.0) * (0.55 if is_in_water else 1.0)
	var effective_speed: float = target_speed * mod
	if move_dir != Vector3.ZERO:
		velocity.x = lerpf(velocity.x, move_dir.x * effective_speed, clampf(12.0 * delta, 0.0, 1.0))
		velocity.z = lerpf(velocity.z, move_dir.z * effective_speed, clampf(12.0 * delta, 0.0, 1.0))
		_rotate_visual_body(move_dir, delta)
	else:
		velocity.x = lerpf(velocity.x, 0.0, clampf(14.0 * delta, 0.0, 1.0))
		velocity.z = lerpf(velocity.z, 0.0, clampf(14.0 * delta, 0.0, 1.0))
		if is_flashlight_on or is_first_person:
			_align_visual_to_camera(delta)
	return move_dir


func _rotate_visual_body(move_dir: Vector3, delta: float) -> void:
	if visual_root == null:
		return
	var target_yaw: float = camera_yaw if (is_first_person or is_flashlight_on) else atan2(-move_dir.x, -move_dir.z)
	visual_root.rotation.y = lerp_angle(visual_root.rotation.y, target_yaw, clampf(body_turn_speed * delta, 0.0, 1.0))


func _align_visual_to_camera(delta: float) -> void:
	if visual_root == null:
		return
	visual_root.rotation.y = lerp_angle(visual_root.rotation.y, camera_yaw, clampf(body_turn_speed * 0.65 * delta, 0.0, 1.0))


func set_first_person_mode(enabled: bool) -> void:
	if is_first_person == enabled:
		return
	is_first_person = enabled
	if spring_arm != null:
		spring_arm.spring_length = 0.0 if enabled else ots_spring_length
	if camera_pivot != null:
		camera_pivot.position = first_person_offset if enabled else ots_shoulder_offset
	if camera != null:
		camera.fov = tool_fov if enabled else ots_fov
	if visual_root != null:
		visual_root.visible = not enabled
	first_person_toggled.emit(enabled)


func set_flashlight_enabled(enabled: bool) -> void:
	if enabled and flashlight_battery <= 0.0:
		enabled = false
	is_flashlight_on = enabled
	if flashlight != null:
		flashlight.visible = enabled
	if flashlight_cone != null:
		flashlight_cone.visible = enabled
	flashlight_toggled.emit(enabled)
	_emit_event(&"light_exposure_changed", [global_position, 1.0 if enabled else 0.15])


func set_crouching(enabled: bool) -> void:
	is_crouching = enabled
	if collision_shape != null and collision_shape.shape is CapsuleShape3D:
		var cap: CapsuleShape3D = collision_shape.shape as CapsuleShape3D
		cap.height = _crouch_height if enabled else _standing_height
		collision_shape.position.y = cap.height * 0.5


func toggle_mask() -> void:
	has_mask_equipped = not has_mask_equipped
	mask_state_changed.emit(has_mask_equipped, mask_filter_seconds / max_mask_filter_seconds)


func is_disguised_with_mask() -> bool:
	return has_mask_equipped or active_character_id == "kitsune_999"


func get_effective_max_stamina() -> float:
	var hunger_cap: float = 0.65 + 0.35 * (hunger / 100.0)
	var thirst_cap: float = 0.65 + 0.35 * (thirst / 100.0)
	return max_stamina * minf(hunger_cap, thirst_cap)


func can_sprint() -> bool:
	if _sprint_exhausted and stamina < 15.0:
		return false
	_sprint_exhausted = false
	return stamina > 1.0


func consume_stamina(amount: float) -> void:
	stamina = maxf(0.0, stamina - amount)
	if stamina <= 0.5:
		_sprint_exhausted = true
	stamina_changed.emit(stamina, max_stamina)


func recover_stamina(amount: float) -> void:
	var cap: float = get_effective_max_stamina()
	if stamina >= cap:
		return
	stamina = minf(cap, stamina + amount)
	stamina_changed.emit(stamina, max_stamina)


func eat_food(amount: float = 40.0) -> void:
	hunger = minf(100.0, hunger + amount)


func drink_water(amount: float = 45.0) -> void:
	thirst = minf(100.0, thirst + amount)


func apply_damage(amount: float, cause_bleeding: bool = false) -> void:
	health = maxf(0.0, health - amount)
	if cause_bleeding:
		is_bleeding = true
	health_changed.emit(health, max_health)
	_emit_event(&"player_damaged", [health, max_health])


func heal(amount: float, stop_bleeding: bool = true) -> void:
	health = minf(max_health, health + amount)
	if stop_bleeding:
		is_bleeding = false
	health_changed.emit(health, max_health)


func _update_physiology(delta: float) -> void:
	hunger = maxf(0.0, hunger - 0.10 * delta)
	thirst = maxf(0.0, thirst - 0.14 * delta)

	var horiz_speed: float = Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and horiz_speed > 0.6:
		var step_interval: float = 0.34 if horiz_speed > 4.8 else (0.62 if is_crouching else 0.48)
		_step_timer += delta
		if _step_timer >= step_interval:
			_step_timer = 0.0
			var base_rad: float = 12.0 if horiz_speed > 4.8 else (3.5 if is_crouching else 7.0)
			var noise_radius: float = base_rad * stealth_bonus * (1.35 if is_in_water else 1.0)
			_emit_event(&"noise_emitted", [global_position, noise_radius, &"footstep_water" if is_in_water else &"footstep"])

	if is_in_toxic_zone:
		if has_mask_equipped and mask_filter_seconds > 0.0:
			mask_filter_seconds = maxf(0.0, mask_filter_seconds - delta)
			mask_state_changed.emit(true, mask_filter_seconds / max_mask_filter_seconds)
		else:
			_cough_timer += delta
			if _cough_timer >= 3.5:
				_cough_timer = 0.0
				apply_damage(4.0, false)
				_emit_event(&"noise_emitted", [global_position, 18.0, &"cough"])

	if is_bleeding:
		_blood_timer += delta
		if _blood_timer >= 4.0:
			_blood_timer = 0.0
			_emit_event(&"blood_trail_dropped", [global_position])


func _update_flashlight_drain(delta: float) -> void:
	if not is_flashlight_on:
		return
	flashlight_battery = maxf(0.0, flashlight_battery - battery_drain_rate * delta)
	if flashlight_battery <= 0.0:
		set_flashlight_enabled(false)


func _update_head_bob(delta: float) -> void:
	if camera == null:
		return
	if not _is_head_bob_enabled() or not is_on_floor():
		camera.position = camera.position.lerp(Vector3.ZERO, clampf(10.0 * delta, 0.0, 1.0))
		return
	var horiz_speed: float = Vector2(velocity.x, velocity.z).length()
	if horiz_speed > 0.5:
		_bob_phase += delta * horiz_speed * 2.1
		camera.position = Vector3(cos(_bob_phase * 0.5) * 0.016, sin(_bob_phase) * 0.030, 0.0)
	else:
		camera.position = camera.position.lerp(Vector3.ZERO, clampf(10.0 * delta, 0.0, 1.0))


func swap_character_model(glb_path: String, char_id: String = "") -> void:
	if char_id != "":
		active_character_id = char_id
	_load_character_model(glb_path)


func _load_character_model(glb_path: String) -> void:
	if visual_root == null:
		return
	for child: Node in visual_root.get_children():
		child.queue_free()
	_model_instance = null
	_anim_player = null
	_current_anim = &""

	if not ResourceLoader.exists(glb_path):
		push_warning("[Player] Modelo não encontrado: " + glb_path)
		return
	var packed: PackedScene = load(glb_path) as PackedScene
	if packed == null:
		return
	_model_instance = packed.instantiate() as Node3D
	if _model_instance == null:
		return
	_model_instance.rotation.y = PI
	_apply_cartoon_noir_shader(_model_instance)
	visual_root.add_child(_model_instance)

	_anim_player = _model_instance.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _anim_player != null:
		for anim_name: StringName in _anim_player.get_animation_list():
			var s_name: String = String(anim_name)
			if s_name.contains("Idle") or s_name.contains("Walk") or s_name.contains("Run") or s_name.contains("Crouch") or s_name.contains("Injured") or s_name.contains("Aim"):
				var anim: Animation = _anim_player.get_animation(anim_name)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
		_play_animation(&"Idle")


func _apply_cartoon_noir_shader(root_node: Node) -> void:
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
			var src: Material = mi.get_active_material(s)
			var sm: ShaderMaterial = ShaderMaterial.new()
			sm.shader = toon_sh
			var tint: Color = Color.WHITE
			var tex: Texture2D = _white_fallback
			if src is StandardMaterial3D:
				var std: StandardMaterial3D = src as StandardMaterial3D
				tint = std.albedo_color
				if std.albedo_texture != null:
					tex = std.albedo_texture
			sm.set_shader_parameter("albedo_tex", tex)
			sm.set_shader_parameter("tint_color", tint)
			sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)


func _update_animations(_delta: float) -> void:
	if _anim_player == null:
		return
	var horiz_speed: float = Vector2(velocity.x, velocity.z).length()
	var target: StringName = &"Idle"
	if is_crouching:
		target = &"Crouch"
	elif horiz_speed > 4.6:
		target = &"Run"
	elif horiz_speed > 0.35:
		target = &"Injured_Limp" if is_bleeding else &"Walk"
	elif is_flashlight_on and is_first_person:
		target = &"Aim_Flashlight"
	_play_animation(target)


func _play_animation(base_name: StringName) -> void:
	if _anim_player == null:
		return
	var resolved: StringName = _resolve_anim_name(base_name)
	if resolved == &"":
		return
	if _current_anim != resolved or not _anim_player.is_playing():
		_current_anim = resolved
		_anim_player.play(resolved, 0.16)


func _resolve_anim_name(base_name: StringName) -> StringName:
	var list: PackedStringArray = _anim_player.get_animation_list()
	if list.has(String(base_name)):
		return base_name
	for item: String in list:
		if item.ends_with(String(base_name)) or item.contains(String(base_name)):
			return StringName(item)
	return StringName(list[0]) if not list.is_empty() else &""


func get_animation_player() -> AnimationPlayer:
	return _anim_player


func _emit_event(sig_name: StringName, args: Array) -> void:
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(sig_name):
		eb.callv(&"emit_signal", [sig_name] + args)


func _get_effective_mouse_sensitivity() -> float:
	var sm: Node = get_node_or_null("/root/SettingsManager")
	if sm != null and "mouse_sensitivity" in sm:
		return clampf(float(sm.get("mouse_sensitivity")) * 0.0026, 0.0005, 0.015)
	return mouse_sensitivity


func _is_invert_y_enabled() -> bool:
	var sm: Node = get_node_or_null("/root/SettingsManager")
	return sm != null and "invert_y" in sm and bool(sm.get("invert_y"))


func _is_head_bob_enabled() -> bool:
	var sm: Node = get_node_or_null("/root/SettingsManager")
	if sm != null and "head_bob_enabled" in sm:
		return bool(sm.get("head_bob_enabled"))
	return true
```

### Passo 2.2: Criar `res://scenes/player/Player.tscn`
```ini
[gd_scene load_steps=11 format=3]

[ext_resource type="Script" path="res://scenes/player/Player.gd" id="1_player"]
[ext_resource type="Script" path="res://scripts/StateMachine.gd" id="2_fsm"]
[ext_resource type="Script" path="res://scenes/player/states/PlayerIdleState.gd" id="3_idle"]
[ext_resource type="Script" path="res://scenes/player/states/PlayerWalkState.gd" id="4_walk"]
[ext_resource type="Script" path="res://scenes/player/states/PlayerSprintState.gd" id="5_sprint"]
[ext_resource type="Script" path="res://scenes/player/states/PlayerCrouchState.gd" id="6_crouch"]
[ext_resource type="Shader" path="res://assets/shaders/flashlight_cone.gdshader" id="7_cone_shader"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_player"]
radius = 0.34
height = 1.72

[sub_resource type="CylinderMesh" id="CylinderMesh_cone"]
top_radius = 0.05
bottom_radius = 1.65
height = 8.5
radial_segments = 16
rings = 1
cap_top = false
cap_bottom = false

[sub_resource type="ShaderMaterial" id="ShaderMaterial_cone"]
render_priority = 0
shader = ExtResource("7_cone_shader")
shader_parameter/beam_color = Color(1, 0.92, 0.78, 0.14)
shader_parameter/fade_power = 1.8

[node name="Player" type="CharacterBody3D"]
collision_layer = 2
collision_mask = 5
script = ExtResource("1_player")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.86, 0)
shape = SubResource("CapsuleShape3D_player")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="CameraPivot" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.58, 1.52, 0)

[node name="SpringArm3D" type="SpringArm3D" parent="CameraPivot"]
spring_length = 2.25
margin = 0.2

[node name="Camera3D" type="Camera3D" parent="CameraPivot/SpringArm3D"]
current = true
fov = 70.0
far = 140.0

[node name="FlashlightPivot" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0.24, 1.32, -0.15)

[node name="SpotLight3D" type="SpotLight3D" parent="FlashlightPivot"]
light_color = Color(1, 0.93, 0.8, 1)
light_energy = 3.2
shadow_enabled = true
spot_range = 34.0
spot_angle = 32.0

[node name="FlashlightCone" type="MeshInstance3D" parent="FlashlightPivot"]
transform = Transform3D(1, 0, 0, 0, 0, 1, 0, -1, 0, 0, 0, -4.35)
cast_shadow = 0
mesh = SubResource("CylinderMesh_cone")
surface_material_override/0 = SubResource("ShaderMaterial_cone")

[node name="StateMachine" type="Node" parent="." node_paths=PackedStringArray("initial_state")]
script = ExtResource("2_fsm")
initial_state = NodePath("Idle")

[node name="Idle" type="Node" parent="StateMachine"]
script = ExtResource("3_idle")

[node name="Walk" type="Node" parent="StateMachine"]
script = ExtResource("4_walk")

[node name="Sprint" type="Node" parent="StateMachine"]
script = ExtResource("5_sprint")

[node name="Crouch" type="Node" parent="StateMachine"]
script = ExtResource("6_crouch")
```

> **Checkpoint `02.2` & `02.3`:** Marque `02.2` e `02.3` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `02.4` — ARENA `PlayerPlayground`, PORTÃO A, PORTÃO B & COMMIT

### Passo 3.1: Criar `res://scenes/tests/PlayerPlayground.gd` & `.tscn`
```gdscript
extends Node3D

func _ready() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.06)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.14, 0.18, 0.28)
	env.ambient_light_energy = 0.36
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.06, 0.09, 0.15)
	env.fog_density = 0.030

	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var moon: DirectionalLight3D = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-40.0, 35.0, 0.0)
	moon.light_color = Color(0.55, 0.70, 0.92)
	moon.light_energy = 0.65
	moon.shadow_enabled = true
	add_child(moon)

	var body: StaticBody3D = StaticBody3D.new()
	var col: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(60.0, 1.0, 60.0)
	col.shape = box
	col.position = Vector3(0.0, -0.5, 0.0)
	body.add_child(col)

	var mi: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(60.0, 60.0)
	mi.mesh = plane
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_texture = load("res://assets/textures/cobble_road_albedo.png") as Texture2D
	mat.normal_enabled = true
	mat.normal_texture = load("res://assets/textures/cobble_road_normal.png") as Texture2D
	mat.uv1_scale = Vector3(16.0, 16.0, 1.0)
	mi.material_override = mat
	body.add_child(mi)
	add_child(body)

	# Estruturas reais frente e trás para comprovar giro 360° da câmera
	_place("res://assets/models/kits/cidade_osasco/osasco_hotel_neon.glb", Vector3(0.0, 0.0, -13.0), 0.0)
	_place("res://assets/models/kits/ferrovia/locomotive_abandoned.glb", Vector3(0.0, 0.0, 13.0), PI * 0.5)
	_place("res://assets/models/kits/cidade_osasco/streetlamp_neon.glb", Vector3(-3.8, 0.0, -4.5), 0.0)
	_place("res://assets/models/flora/tree_atlantic_v1.glb", Vector3(6.8, 0.0, -6.5), 0.3)
	_place("res://assets/models/flora/tree_atlantic_v2.glb", Vector3(-7.0, 0.0, 5.5), 1.1)

	var neon: OmniLight3D = OmniLight3D.new()
	neon.position = Vector3(-3.8, 4.2, -3.5)
	neon.light_color = Color(0.12, 0.92, 0.86)
	neon.light_energy = 2.4
	neon.omni_range = 15.0
	add_child(neon)

	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	var player_inst: Node3D = ps.instantiate() as Node3D
	player_inst.name = "Player"
	player_inst.position = Vector3(0.0, 0.1, 0.0)
	add_child(player_inst)


func _place(path: String, pos: Vector3, rot_y: float) -> void:
	var ps: PackedScene = load(path) as PackedScene
	if ps == null:
		return
	var node: Node3D = ps.instantiate() as Node3D
	node.position = pos
	node.rotation.y = rot_y
	add_child(node)
```

`res://scenes/tests/PlayerPlayground.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/tests/PlayerPlayground.gd" id="1_pg"]

[node name="PlayerPlayground" type="Node3D"]
script = ExtResource("1_pg")
```

### Passo 3.2: Criar Teste GUT Portão A (`res://tests/integration/test_sprint02_player_real.gd`)
```gdscript
extends GutTest
## Portão A — Sprint 02 (UUH-TAPERA): Valida Player real, giro 360°, AnimationPlayer e fisiologia.

var _playground: Node3D = null
var _player: Player = null


func before_each() -> void:
	var ps: PackedScene = load("res://scenes/tests/PlayerPlayground.tscn") as PackedScene
	_playground = ps.instantiate() as Node3D
	add_child_autofree(_playground)
	await get_tree().process_frame
	await get_tree().physics_frame
	_player = _playground.get_node_or_null("Player") as Player


func after_each() -> void:
	Input.action_release(&"move_forward")
	Input.action_release(&"sprint")
	if _player != null:
		_player.set_crouching(false)
		_player.set_first_person_mode(false)


func test_clara_loads_real_animation_player_and_shader() -> void:
	assert_not_null(_player, "Player ausente na PlayerPlayground")
	var ap: AnimationPlayer = _player.get_animation_player()
	assert_not_null(ap, "AnimationPlayer não encontrado dentro do .glb!")
	assert_true(ap.is_playing(), "AnimationPlayer deve iniciar tocando Idle")
	assert_true(String(ap.current_animation).contains("Idle"))


func test_camera_360_turn_around_moves_in_opposite_direction() -> void:
	var start_pos: Vector3 = _player.global_position
	Input.action_press(&"move_forward")
	for _i: int in range(12):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	var mid_pos: Vector3 = _player.global_position
	assert_lt(mid_pos.z, start_pos.z - 0.15, "Com yaw=0 deve avançar em -Z")
	assert_true(String(_player.get_animation_player().current_animation).contains("Walk"))

	var delta_x_pi: float = PI / _player._get_effective_mouse_sensitivity()
	_player.rotate_camera(Vector2(delta_x_pi, 0.0))
	assert_almost_eq(absf(_player.camera_yaw), PI, 0.15, "camera_yaw deve girar ~180°")

	Input.action_press(&"move_forward")
	for _i: int in range(15):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	assert_gt(_player.global_position.z, mid_pos.z + 0.15, "Após girar 180°, deve voltar pelo caminho em +Z!")


func test_sprint_crouch_bleeding_hunger_and_first_person_persist() -> void:
	var start_stamina: float = _player.stamina
	Input.action_press(&"move_forward")
	Input.action_press(&"sprint")
	for _i: int in range(10):
		await get_tree().physics_frame
	Input.action_release(&"sprint")
	Input.action_release(&"move_forward")
	assert_lt(_player.stamina, start_stamina, "Corrida deve consumir estamina")

	_player.set_crouching(true)
	await get_tree().physics_frame
	assert_true(String(_player.get_animation_player().current_animation).contains("Crouch"))
	_player.set_crouching(false)

	_player.apply_damage(15.0, true)
	assert_true(_player.is_bleeding)
	Input.action_press(&"move_forward")
	for _i: int in range(5):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	assert_true(String(_player.get_animation_player().current_animation).contains("Injured_Limp"), "Sangramento deve ativar Injured_Limp")

	_player.set_first_person_mode(true)
	await get_tree().physics_frame
	assert_true(_player.is_first_person, "Modo 1a pessoa deve persistir (anti-PATCH-003)")
	assert_false(_player.visual_root.visible)
	assert_almost_eq(_player.spring_arm.spring_length, 0.0, 0.01)
```

### Passo 3.3: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd`):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/tests/PlayerPlayground.tscn
   ```
   *(Confirme `[AUDIT PASS]` e inspecione `temp_assets/audit_01_inicial.png` [hotel neon à frente], `audit_02_camera_girada.png` [locomotiva atrás ao girar 180°!] e `audit_03_movimento_walk.png` [Clara andando animada!].)*
3. **Atualize `STATUS.MD`:** Marque `02.4` como `[x]`, avance para `Sprint 03 — 03.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-02): EventBus, SettingsManager, FSM, Player 360 Cartoon Noir e animacoes reais"
   git tag -a "v1.02.0" -m "Sprint 02 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e envie os 3 screenshots e o relatório ao Mestre Éder.

---

## ADENDO LOTE C — INVESTIGAÇÃO, HUMOR, HABILIDADES, LUA CHEIA E TRIO (`C02.x`)

> **Ordem de execução:** aplicar **depois** de `02.4` (Player validado) e **antes** de fechar o Sprint 02 no commit — ou como primeiro commit `feat(sprint-02)` seguinte, sem renumerar `02.1–02.4`. Fontes canônicas: `GDD.MD` §3.3–§3.5, §4.1/§4.4/§4.5, §6.1 e `TRILHAS.MD`. Não reescreva o `Player.gd` inteiro: aplique os acréscimos abaixo nos pontos indicados.

### `C02.1` — Fisiologia estendida no `Player.gd` (cirúrgico)
Adicionar às variáveis de fisiologia existentes (`health`, `stamina`, `hunger`, `thirst`, `is_bleeding`, `is_in_toxic_zone`, `has_mask_equipped`):
```gdscript
# Humor, doenca e maos (GDD 4.5) — adendo C02.1
var mood_state: String = "calmo" ## calmo|focado|confiante|solidao|ansiedade|nervosismo|medo|paranoia|raiva
var mood_adjective: String = "calmo" ## adjetivo logico p/ frase de GPS (C03.5)
var disease_timer: float = 0.0 ## >0 = contaminado (agua parada/mofo/esporos)
var hands_occupied: bool = false ## bolinha anti-stress: bloqueia lanterna de mao/arma 2 maos
var equipped_amulet_id: String = "" ## amuleto pessoal da lore do personagem (1/expedicao)
var ability_ids: Array[String] = [] ## preenchido pelo SaveSystem a partir do CharacterProfile (C03)
var is_cursed_form: bool = false ## Dimitri em Lua Cheia (GDD 6.1)
var speed_mult: float = 1.0 ## forma bestial multiplicaavel sem tocar nos exports
var _breathe_timer: float = 0.0

func has_ability(ability_id: String) -> bool:
	return ability_id in ability_ids

func can_do_precision_action() -> bool: ## lockpick, camera, celular, mira fina
	if is_cursed_form:
		return false
	if mood_state == "medo":
		return false
	return true

func set_mood(next_state: String) -> void:
	if next_state == mood_state:
		return
	mood_state = next_state
	mood_adjective = next_state
	EventBus.player_stats_changed.emit({"mood": mood_state, "hunger": hunger, "thirst": thirst, "health": health})

func breathe_action() -> void: ## respirar 10x: gratis, mas parado/vulneravel (GDD 4.5)
	_breathe_timer = 2.5
	set_mood("calmo")

func set_hands_occupied(occupied: bool) -> void:
	hands_occupied = occupied
	if occupied and is_flashlight_on:
		set_flashlight_enabled(false)
```
Integrar no `_physics_process` existente: (a) drenar `disease_timer` enquanto `is_in_toxic_zone or is_in_water` e degradar humor se `disease_timer > 20.0`; (b) enquanto `is_bleeding`, reaproveitar o timer de sangue existente para emitir `EventBus.blood_trail_dropped(global_position)` (rastro rastreável, GDD §4.5); (c) aplicar `speed_mult` ao vetor final de velocidade (forma bestial, C02.4) sem alterar `walk_speed/sprint_speed` exportados; (d) enquanto `_breathe_timer > 0`, zerar a entrada de movimento.

### `C02.2` — Verbos de investigação (todos via `EventBus`, sem lógica de save aqui)
```gdscript
## Acréscimos em Player.gd — investigacao (GDD/TRILHAS): quem persiste e o SaveSystem (C03).
func investigate_search(target_id: String) -> void: ## cavar cova, revistar nicho/bancada
	EventBus.interaction_triggered.emit(&"search", {"target_id": target_id, "position": global_position})

func investigate_inspect(target_id: String) -> void: ## comparar quadros, verso de moldura
	var payload: Dictionary = {"target_id": target_id, "position": global_position}
	payload["has_light_angle"] = is_flashlight_on ## luz rasante (TR-02 Sub-trama 3)
	EventBus.interaction_triggered.emit(&"inspect_compare", payload)

func investigate_read(document_id: String) -> void: ## ler diario cifrado/carta (UI fica no Sprint-03)
	EventBus.interaction_triggered.emit(&"read_document", {"document_id": document_id})

func investigate_listen(target_id: String) -> void: ## espiar conversa (E a distancia)
	EventBus.interaction_triggered.emit(&"spy_listen", {"target_id": target_id, "position": global_position})
```
Regras: (`search`/`inspect_compare`/`read_document`/`spy_listen`) são os únicos `action_id` de investigação; quem recebe é o nó da trilha/POI e emite `EventBus.clue_unlocked(clue_id)` **somente** após checar `SaveSystem.can_record_progress()` (C03.3) — fora do Player. Nenhum verbo confere bônus de habilidade aqui; bônus/rota é decidido pelo POI (`has_ability`, C02.3).

### `C02.3` — Portas por habilidade (bônus/rota, nunca trava de trilha)
```gdscript
## Helper de travessia: retorna {"allowed": bool, "bonus": bool, "reason": String}
func check_ability_gate(required_id: String, main_path: bool = true) -> Dictionary:
	if has_ability(required_id):
		return {"allowed": true, "bonus": true, "reason": "tem_" + required_id}
	if main_path:
		return {"allowed": true, "bonus": false, "reason": "principal_sem_trava"} ## caminho principal nunca trava (TRILHAS regra 3)
	return {"allowed": false, "bonus": false, "reason": "faltou_" + required_id}
```
Uso obrigatório: parkour/escalada/natação/equilíbrio viram **modificadores de movimento** (velocidade em vão, tempo de travessia, atalho) via `check_ability_gate`, nunca `return` bloqueante em passo principal. Portas duras só existem nos estratos profundos da Usina (§6.1/`TRILHAS.MD` §5.3), decididas pelo `ZoneRouter`/`SaveSystem`, não pelo Player.

### `C02.4` — Forma bestial do Dimitri (Lua Cheia)
```gdscript
## Acréscimo em Player.gd — forma bestial (GDD 6.1). Chamado pelo TimeCycleManager (Sprint-03).
func set_cursed_form(enabled: bool) -> void:
	is_cursed_form = enabled
	speed_mult = 1.45 if enabled else 1.0
	stealth_bonus = 0.4 if enabled else stealth_bonus
	EventBus.player_stats_changed.emit({"cursed_form": is_cursed_form, "mood": mood_state})
```
Comportamentos obrigatórios enquanto `is_cursed_form`: `can_do_precision_action()==false`; `fogo`/câmera/lockpick recusados com prompt de estado; ataque automático em quem entra num raio curto (via `ThreatActorBase`/interações existentes — nunca mirar sozinho); ao sair da forma, **nenhum** `clue_unlocked/trophy_unlocked` emitido durante o estado é persistido (o SaveSystem suprime, C03.3 — o Player só expõe o estado).

### `C02.5` — Trio: companheiros por IA e troca de controle
Criar `res://scenes/player/CompanionFollower.gd` (corpo simples que segue o líder; sem câmera/input):
```gdscript
class_name CompanionFollower
extends CharacterBody3D
## IA seguidora do trio (GDD 3.5): segue, aguarda e interage socialmente; nunca controla camera/input.

signal companion_arrived(companion: CompanionFollower)

@export var follow_distance: float = 2.2
@export var follow_speed: float = 5.4
@export var gravity: float = 18.0

var member_id: String = ""
var is_controlled: bool = false
var _target: Node3D = null
var _timer: float = 0.0

func set_leader(leader: Node3D) -> void:
	_target = leader

func _physics_process(delta: float) -> void:
	if is_controlled or _target == null:
		return
	_timer += delta
	var to_target: Vector3 = _target.global_position - global_position
	to_target.y = 0.0
	var dist: float = to_target.length()
	if dist > follow_distance:
		var dir: Vector3 = to_target.normalized()
		velocity.x = dir.x * follow_speed
		velocity.z = dir.z * follow_speed
	else:
		velocity.x = 0.0
		velocity.z = 0.0
		if _timer > 2.0:
			_timer = 0.0
			companion_arrived.emit(self)
	velocity.y -= gravity * delta
	move_and_slide()
	rotation.y = lerpf(rotation.y, atan2(-velocity.x, -velocity.z), 8.0 * delta) if velocity.length() > 0.2 else rotation.y
```
No `Player.gd`, adicionar gestão do trio (sem tocar na câmera): `var trio_members: Array = []` (referências aos corpos), `func set_trio(members: Array) -> void`, `func cycle_controlled() -> void` — troca `is_controlled`, transfere `active_character_id`/`ability_ids`/fisiologia exibida ao recém-controlado e chama `set_leader()` nos demais; persistência dos três estados fica no `SaveSystem` (C03.3: `trio_by_character`). Tecla: criar ação de Input Map **`cycle_companion` (tecla T)** no `project.godot` (conferir conflito com `TAB/P`=Smartphone antes de salvar). Orçamento: no máximo **2 seguidores** ativos, animações compartilhadas dos `.glb`, sombras/desligar sombras dos seguidores se o FPS cair (validar no Portão B).

### `C02.6` — Testes obrigatórios deste adendo (Portões A/B)
*Novo `tests/integration/test_sprint02_lotec.gd` (GUT):* `has_ability` verdadeiro/falso; `can_do_precision_action` falso em forma bestial e em `medo`; `set_mood` emite `player_stats_changed` com o novo estado; `breathe_action` zera movimento; `hands_occupied` desliga a lanterna de mão; `set_cursed_form(true)` altera `speed_mult` e **não** emite `clue_unlocked`; troca de trio preserva `hunger` individual de cada membro; seguidor não se move quando `is_controlled`.
*Portão B:* estender o `PlayerPlayground` com 2 `CompanionFollower` de teste — screenshot com trio formado, `visual_audit.gd` em modo de cena do playground: confirmar troca de controle (T), seguidores atrás do líder e **>= 45 FPS** medianos na Iris Xe; registrar os FPS no relatório do sprint.