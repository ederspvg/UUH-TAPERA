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
@export var default_model_path: String = "res://assets/models/characters/clara_lopez_studio.glb" ## UPD-072: GLB Studio (rig completo 53 trilhas); o FBX MPFB tinha clips parciais de 10 trilhas (pose manequim)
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

# Trio (C02.5): indice 0 = Player controlado; 1..N = trio_members[idx-1]. Maximo 2 seguidores.
var trio_members: Array = []
var _controlled_index: int = 0
var _trio_hunger_store: Dictionary = {}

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
		&"cycle_companion": KEY_T, ## C02.5: troca o membro controlado do trio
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
	elif event.is_action_pressed(&"cycle_companion"):
		cycle_controlled()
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
	if _breathe_timer > 0.0: ## C02.1(d): enquanto respira, entrada de movimento zerada
		return Vector3.ZERO
	var input_vec: Vector2 = Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_backward")
	if input_vec.length_squared() < 0.001:
		return Vector3.ZERO
	var yaw_basis: Basis = Basis(Vector3.UP, camera_yaw)
	return (yaw_basis * Vector3(input_vec.x, 0.0, input_vec.y)).normalized()


func apply_horizontal_movement(delta: float, target_speed: float) -> Vector3:
	var move_dir: Vector3 = get_move_direction_world()
	var mod: float = (0.75 if is_bleeding else 1.0) * (0.55 if is_in_water else 1.0)
	var effective_speed: float = target_speed * mod * speed_mult ## C02.1(c)/C02.4: forma bestial sem tocar nos exports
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


# --- Adendo Lote C (C02.1): humor, doenca, maos ---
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


# --- Adendo Lote C (C02.2): verbos de investigacao via EventBus (persistencia = SaveSystem C03) ---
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


# --- Adendo Lote C (C02.3): portas por habilidade (bonus/rota, nunca trava de trilha) ---
## Helper de travessia: retorna {"allowed": bool, "bonus": bool, "reason": String}
func check_ability_gate(required_id: String, main_path: bool = true) -> Dictionary:
	if has_ability(required_id):
		return {"allowed": true, "bonus": true, "reason": "tem_" + required_id}
	if main_path:
		return {"allowed": true, "bonus": false, "reason": "principal_sem_trava"} ## caminho principal nunca trava (TRILHAS regra 3)
	return {"allowed": false, "bonus": false, "reason": "faltou_" + required_id}


# --- Adendo Lote C (C02.4): forma bestial do Dimitri (Lua Cheia, GDD 6.1). Chamado pelo TimeCycleManager (Sprint-03) ---
func set_cursed_form(enabled: bool) -> void:
	is_cursed_form = enabled
	speed_mult = 1.45 if enabled else 1.0
	stealth_bonus = 0.4 if enabled else stealth_bonus
	EventBus.player_stats_changed.emit({"cursed_form": is_cursed_form, "mood": mood_state})


# --- Adendo Lote C (C02.5): gestao do trio (sem tocar na camera) ---
func set_trio(members: Array) -> void:
	trio_members = members.duplicate()
	_controlled_index = 0
	for m: Node in trio_members:
		if m is CompanionFollower:
			var f: CompanionFollower = m as CompanionFollower
			f.is_controlled = false
			f.set_leader(self)


func _trio_current_member() -> CompanionFollower:
	if _controlled_index <= 0 or _controlled_index > trio_members.size():
		return null
	return trio_members[_controlled_index - 1] as CompanionFollower


func _trio_store_current() -> void:
	var cur: CompanionFollower = _trio_current_member()
	if cur != null:
		cur.hunger = hunger
		_trio_hunger_store[String(cur.member_id)] = hunger
	else:
		_trio_hunger_store["__player__"] = hunger
		_trio_hunger_store["__player_id__"] = active_character_id
		_trio_hunger_store["__player_abilities__"] = ability_ids.duplicate()


func cycle_controlled() -> void:
	if trio_members.is_empty():
		return
	_trio_store_current()
	_controlled_index = (_controlled_index + 1) % (trio_members.size() + 1)
	var nxt: CompanionFollower = _trio_current_member()
	if nxt != null:
		if _trio_hunger_store.has(String(nxt.member_id)):
			hunger = float(_trio_hunger_store[String(nxt.member_id)])
		else:
			hunger = nxt.hunger
		if nxt.member_id != "":
			active_character_id = nxt.member_id
		ability_ids.assign(nxt.ability_ids)
	else:
		if _trio_hunger_store.has("__player__"):
			hunger = float(_trio_hunger_store["__player__"])
		if _trio_hunger_store.has("__player_id__"):
			active_character_id = String(_trio_hunger_store["__player_id__"])
		if _trio_hunger_store.has("__player_abilities__"):
			ability_ids.assign(_trio_hunger_store["__player_abilities__"])
	var leader_body: Node3D = self if nxt == null else nxt
	for m: Node in trio_members:
		if m is CompanionFollower:
			var f: CompanionFollower = m as CompanionFollower
			f.is_controlled = f == nxt
			if not f.is_controlled:
				f.set_leader(leader_body)


func _update_physiology(delta: float) -> void:
	_breathe_timer = maxf(0.0, _breathe_timer - delta) ## C02.1(d): respirar consome a janela

	# C02.1(a): contaminacao sobe em zona toxica/agua parada; humor degrada apos 20 s.
	if is_in_toxic_zone or is_in_water:
		disease_timer += delta
		if disease_timer > 20.0:
			set_mood("nervosismo")
	else:
		disease_timer = maxf(0.0, disease_timer - delta * 2.0)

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

	# C02.1(b): rastro de sangue rastreavel enquanto sangra (GDD 4.5).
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
	# FBX e GLB Studio nascem virados em +Z; PI inverte p/ frente -Z do CharacterBody (UPD-072, medido no audit).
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
		_correct_arm_abduction(_anim_player) ## UPD-072: baixa os bracos do bind p/ hang natural
		_play_animation(&"Idle")


func _apply_cartoon_noir_shader(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null or out_sh == null:
		return
	var out_mat: ShaderMaterial = ShaderMaterial.new()
	out_mat.shader = out_sh
	# Calibração local (UPD-069): no FBX cm-escala da Clara o deslocamento do outline
	# é amplificado ~100x pelas matrizes de skinning — 0,008 virava um blob preto
	# gigante sobre o personagem (provado em captura). 0,00008 ≈ 0,008 m efetivos.
	out_mat.set_shader_parameter("outline_width", 0.00008)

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
		target = &"Crouch_Walk" if horiz_speed > 0.35 else &"Crouch" ## UPD-072: rig Studio separa Crouch_Walk/Crouch_Idle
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
	# UPD-072 prioridade: prefixo (Idle_->Idle_Breathing) antes de sufixo (Crouch_Idle).
	for item: String in list:
		if item.begins_with(String(base_name)):
			return StringName(item)
	for item: String in list:
		if item.ends_with(String(base_name)) or item.contains(String(base_name)):
			return StringName(item)
	# Fallbacks entre rigs (Studio GLB nao tem Injured_Limp/Aim_Flashlight literais).
	var fallbacks: Dictionary = {&"Injured_Limp": &"Walk", &"Aim_Flashlight": &"Flashlight_Search"}
	if fallbacks.has(base_name) and list.has(String(fallbacks[base_name])):
		return StringName(fallbacks[base_name])
	# Ultimo recurso: base sem o ultimo segmento (Crouch_Walk -> Crouch nos rigs antigos).
	var base_str: String = String(base_name)
	var us: int = base_str.rfind("_")
	if us > 0 and list.has(base_str.substr(0, us)):
		return StringName(base_str.substr(0, us))
	return StringName(list[0]) if not list.is_empty() else &""


# UPD-072: os clipes de idle/locomocao dos rigs atuais seguram os upperarms no bind
# (~40 graus de abducao = "pose manequim"). Correcao runtime nas chaves de rotacao:
# premultiplica rotacao em Z que reduz a abducao para ~13 graus, preservando o swing.
# Guarda por meta no recurso (compartilhado entre instancias) evita aplicar duas vezes.
func _correct_arm_abduction(ap: AnimationPlayer) -> void:
	if ap == null:
		return
	for anim_name: StringName in ap.get_animation_list():
		var s_name: String = String(anim_name)
		if not (s_name.contains("Idle") or s_name.contains("Walk") or s_name.contains("Run")):
			continue
		var anim: Animation = ap.get_animation(anim_name)
		if anim == null or anim.has_meta("arm_corrected"):
			continue
		var touched: bool = false
		for t: int in range(anim.get_track_count()):
			if anim.track_get_type(t) != Animation.TYPE_ROTATION_3D:
				continue
			var path_str: String = String(anim.track_get_path(t)).to_lower()
			if not (path_str.contains("upperarm_l") or path_str.contains("upperarm_r") or path_str.contains("leftupperarm") or path_str.contains("rightupperarm")):
				continue
			for k: int in range(anim.track_get_key_count(t)):
				var q: Quaternion = anim.track_get_key_value(t, k)
				if absf(q.z) < 0.05:
					continue
				var corr: Quaternion = Quaternion(Vector3(0.0, 0.0, 1.0), -signf(q.z) * deg_to_rad(27.0))
				anim.track_insert_key(t, anim.track_get_key_time(t, k), corr * q)
				touched = true
		if touched:
			anim.set_meta("arm_corrected", true)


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
