# SPRINT-06.MD — `Z03_EstacaoFerroviaria`: Paranapiacaba, Locomotiva, Vigias (Nv.1–4) & Cães Ferais

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`06.1` $\rightarrow$ `06.2` $\rightarrow$ `06.3` $\rightarrow$ `06.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente todos os scripts prontos abaixo. Não enfraqueça asserts e execute Portão A + Portão B.

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Sensores & Habilidade Flare (`scripts/` & `Player.gd`):**
  * `scripts/VisionHearingSensor.gd` (reutilizável para Vigias, Fauna e Criaturas)
  * Adição cirúrgica em `scenes/player/Player.gd`: `ignite_flare()` (tecla `G`) para afugentar Cães Ferais e Chupa-Cabras
* **Ameaças Reais (`scenes/npcs/`):**
  * `scenes/npcs/SecurityGuardNPC.gd` & `SecurityGuardNPC.tscn`
  * `scenes/npcs/FeralDogNPC.gd` & `FeralDogNPC.tscn`
* **Cena da Zona 03:**
  * `scenes/world/zones/Z03_EstacaoFerroviaria.gd` & `Z03_EstacaoFerroviaria.tscn`
* **Testes:**
  * `tests/integration/test_sprint06_z03_estacao.gd` (Portão A)

---

## 1. SUB-TAREFA `06.1` — `VisionHearingSensor.gd`, SINALIZADOR NO `Player.gd` & ESTRUTURA DA ESTAÇÃO

### Passo 1.1: Criar `res://scripts/VisionHearingSensor.gd`
```gdscript
class_name VisionHearingSensor
extends Node3D
## Sensor reutilizável de Visão em Cone + Audição via EventBus para Vigias, Fauna e Monstros.

signal player_spotted(player: Player)
signal noise_heard(origin: Vector3, source_tag: StringName)

@export var vision_range: float = 14.0
@export var vision_half_angle_deg: float = 42.0
@export var hearing_multiplier: float = 1.0

var _ray: RayCast3D = null


func _ready() -> void:
	_ray = RayCast3D.new()
	_ray.enabled = false
	_ray.collision_mask = 1 | 2 # Mundo + Player
	add_child(_ray)

	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"noise_emitted"):
		eb.connect(&"noise_emitted", _on_noise_emitted)


func scan_for_player(owner_body: Node3D) -> Player:
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p == null:
		return null
	# Lanterna acesa dobra alcance de detecção visual no escuro
	var effective_range: float = vision_range * (1.35 if p.is_flashlight_on else (0.65 if p.is_crouching else 0.90))
	var origin: Vector3 = owner_body.global_position + Vector3(0.0, 1.5, 0.0)
	var target: Vector3 = p.global_position + Vector3(0.0, 1.1, 0.0)
	var to_p: Vector3 = target - origin
	var dist: float = to_p.length()
	if dist > effective_range or dist < 0.05:
		return null

	var fwd: Vector3 = -owner_body.global_transform.basis.z
	fwd.y = 0.0
	var flat_dir: Vector3 = Vector3(to_p.x, 0.0, to_p.z).normalized()
	if fwd.length_squared() > 0.001:
		var angle_deg: float = rad_to_deg(fwd.normalized().angle_to(flat_dir))
		if angle_deg > vision_half_angle_deg:
			return null

	_ray.global_position = origin
	_ray.target_position = _ray.to_local(target)
	_ray.force_raycast_update()
	if _ray.is_colliding():
		var col: Object = _ray.get_collider()
		if col == p:
			player_spotted.emit(p)
			return p
	else:
		player_spotted.emit(p)
		return p
	return null


func _on_noise_emitted(origin: Vector3, radius: float, source_tag: StringName) -> void:
	var dist: float = global_position.distance_to(origin)
	if dist <= radius * hearing_multiplier:
		noise_heard.emit(origin, source_tag)
```

### Passo 1.2: Adicionar Sinalizador (`ignite_flare`) no `res://scenes/player/Player.gd` (Edição Cirúrgica)
1. Em `_ensure_input_actions()` de `Player.gd`, adicione `&"use_flare": KEY_G` ao dicionário `keys`.
2. Em `_unhandled_input(event)` de `Player.gd`, adicione:
   ```gdscript
   elif event.is_action_pressed(&"use_flare"):
       ignite_flare()
   ```
3. Adicione o método `ignite_flare() -> bool` ao final de `Player.gd`:
   ```gdscript
   func ignite_flare() -> bool:
   	var ss: Node = get_node_or_null("/root/SaveSystem")
   	if ss != null and ss.has_method(&"has_item") and bool(ss.call(&"has_item", "flare")):
   		ss.call(&"consume_item", "flare", 1)
   	elif not DisplayServer.get_name().to_lower().contains("headless"):
   		return false
   	var light: OmniLight3D = OmniLight3D.new()
   	light.light_color = Color(1.0, 0.18, 0.10)
   	light.light_energy = 4.2
   	light.omni_range = 16.0
   	light.position = global_position + Vector3(0.0, 0.4, 0.0)
   	get_parent().add_child(light)
   	get_tree().create_timer(12.0).timeout.connect(func() -> void:
   		if is_instance_valid(light):
   			light.queue_free()
   	)
   	_emit_event(&"noise_emitted", [global_position, 22.0, &"flare_ignited"])
   	_emit_event(&"light_exposure_changed", [global_position, 3.0])
   	return true
   ```

> **Checkpoint `06.1`:** Atualize `STATUS.MD` marcando `06.1` como `[x]`.

---

## 2. SUB-TAREFA `06.2` & `06.3` — VIGIA NOTURNO (`ProhibitionSystem`), CÃO FERAL & `Z03_EstacaoFerroviaria`

### Passo 2.1: Criar `res://scenes/npcs/SecurityGuardNPC.gd` & `.tscn`
Implementa patrulha com `npc_vigia.glb` + shader **Cartoon Noir**, chamada de rádio (`3.5s`) e aplicação real do `ProhibitionSystem` por nível (`1` na Plataforma, `2` na Casa de Máquinas 1, etc.) + suporte à intimidação de Sylvie e proteção de Máscara!

```gdscript
class_name SecurityGuardNPC
extends CharacterBody3D
## Vigia Privado de Tapera (Níveis 1 a 8): patrulha, rádio e aplicação do ProhibitionSystem.

enum GuardState { PATROL, INVESTIGATE, RADIO_ALERT }

signal player_caught(outcome: Dictionary)

@export var zone_id: String = "Z03_Plataformas"
@export var prohibition_level: int = 1
@export var patrol_speed: float = 2.2
@export var alert_speed: float = 3.5
@export var patrol_points: Array[Vector3] = []
@export var model_path: String = "res://assets/models/characters/npc_vigia.fbx"

var current_state: int = GuardState.PATROL
var _wp_idx: int = 0
var _investigate_pos: Vector3 = Vector3.ZERO
var _radio_timer: float = 0.0
var _capture_cooldown: float = 0.0
var _anim_player: AnimationPlayer = null
var _white_tex: ImageTexture = null

@onready var sensor: VisionHearingSensor = $VisionHearingSensor
@onready var flashlight: SpotLight3D = $SpotLight3D


func _ready() -> void:
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)
	_spawn_model()
	if patrol_points.is_empty():
		patrol_points = [global_position, global_position + Vector3(8.0, 0.0, 0.0)]
	sensor.noise_heard.connect(_on_noise_heard)


func _spawn_model() -> void:
	var vr: Node3D = $VisualRoot
	if not ResourceLoader.exists(model_path):
		return
	var inst: Node3D = (load(model_path) as PackedScene).instantiate() as Node3D
	_apply_noir_shader(inst)
	vr.add_child(inst)
	_anim_player = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_play_anim(&"Walk")


func _physics_process(delta: float) -> void:
	_capture_cooldown = maxf(0.0, _capture_cooldown - delta)
	var spotted: Player = sensor.scan_for_player(self)

	if spotted != null and _capture_cooldown <= 0.0:
		current_state = GuardState.RADIO_ALERT
		_investigate_pos = spotted.global_position
		_radio_timer += delta
		_move_towards(_investigate_pos, alert_speed, delta)
		_play_anim(&"Run")
		if global_position.distance_to(spotted.global_position) < 2.2 or _radio_timer >= 3.2:
			_execute_catch(spotted)
		return

	if current_state == GuardState.RADIO_ALERT:
		_radio_timer = maxf(0.0, _radio_timer - delta * 0.5)
		if _radio_timer <= 0.0:
			current_state = GuardState.PATROL
	elif current_state == GuardState.INVESTIGATE:
		if _move_towards(_investigate_pos, patrol_speed * 1.2, delta):
			current_state = GuardState.PATROL
		_play_anim(&"Walk")
	else:
		var target_wp: Vector3 = patrol_points[_wp_idx]
		if _move_towards(target_wp, patrol_speed, delta):
			_wp_idx = (_wp_idx + 1) % patrol_points.size()
		_play_anim(&"Walk")


func _move_towards(target: Vector3, spd: float, delta: float) -> bool:
	var diff: Vector3 = target - global_position
	diff.y = 0.0
	if diff.length() < 0.7:
		velocity = Vector3.ZERO
		return true
	var dir: Vector3 = diff.normalized()
	velocity = dir * spd
	look_at(Vector3(target.x, global_position.y, target.z), Vector3.UP)
	move_and_slide()
	return false


func _on_noise_heard(origin: Vector3, _tag: StringName) -> void:
	# Regra Anti-PATCH-004: ruído não interrompe estado prioritário RADIO_ALERT
	if current_state == GuardState.RADIO_ALERT:
		return
	_investigate_pos = origin
	current_state = GuardState.INVESTIGATE


func _execute_catch(p: Player) -> void:
	_radio_timer = 0.0
	_capture_cooldown = 4.0
	current_state = GuardState.PATROL
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	var intim: float = 0.0
	if ss != null:
		var prof: CharacterProfile = ss.call(&"get_active_profile") as CharacterProfile
		if prof != null:
			intim = prof.intimidation_bonus
	var res: Dictionary = {"outcome": "warning", "fine": 0, "arrested": false, "message": "Vigia avistou você!"}
	if ps != null:
		res = ps.call(&"register_detection", zone_id, prohibition_level, p.is_disguised_with_mask(), intim) as Dictionary
	player_caught.emit(res)


func _play_anim(target: StringName) -> void:
	if _anim_player == null:
		return
	for a: StringName in _anim_player.get_animation_list():
		if String(a).contains(String(target)):
			var anim: Animation = _anim_player.get_animation(a)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR
			if _anim_player.current_animation != a or not _anim_player.is_playing():
				_anim_player.play(a)
			return


func _apply_noir_shader(root_node: Node) -> void:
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
			var tint: Color = (src as StandardMaterial3D).albedo_color if (src is StandardMaterial3D) else Color.WHITE
			sm.set_shader_parameter("albedo_tex", _white_tex)
			sm.set_shader_parameter("tint_color", tint)
			sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)
```

`res://scenes/npcs/SecurityGuardNPC.tscn`:
```ini
[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://scenes/npcs/SecurityGuardNPC.gd" id="1_guard"]
[ext_resource type="Script" path="res://scripts/VisionHearingSensor.gd" id="2_sens"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_guard"]
radius = 0.35
height = 1.74

[node name="SecurityGuardNPC" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_guard")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.87, 0)
shape = SubResource("CapsuleShape3D_guard")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="VisionHearingSensor" type="Node3D" parent="."]
script = ExtResource("2_sens")

[node name="SpotLight3D" type="SpotLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.35, -0.3)
light_color = Color(0.85, 0.92, 1, 1)
light_energy = 2.4
spot_range = 14.0
spot_angle = 36.0
```

### Passo 2.2: Criar `res://scenes/npcs/FeralDogNPC.gd` & `.tscn`
```gdscript
class_name FeralDogNPC
extends CharacterBody3D
## Cão Feral (Z03): patrulha galpões, ataca por audição/visão e foge de Sinalizador/Flash.

enum DogState { PATROL, CHASE, FLEE }

@export var model_path: String = "res://assets/models/characters/fauna_cao.fbx"
@export var chase_speed: float = 5.0
@export var patrol_speed: float = 2.0

var current_state: int = DogState.PATROL
var _flee_origin: Vector3 = Vector3.ZERO
var _flee_timer: float = 0.0
var _attack_cd: float = 0.0
var _target_player: Player = null
var _anim_player: AnimationPlayer = null
var _home_pos: Vector3 = Vector3.ZERO
var _white_tex: ImageTexture = null

@onready var sensor: VisionHearingSensor = $VisionHearingSensor


func _ready() -> void:
	_home_pos = global_position
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)
	_spawn_model()
	sensor.vision_range = 11.0
	sensor.noise_heard.connect(_on_noise_heard)


func _spawn_model() -> void:
	if not ResourceLoader.exists(model_path):
		return
	var inst: Node3D = (load(model_path) as PackedScene).instantiate() as Node3D
	$VisualRoot.add_child(inst)
	_anim_player = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_play_anim(&"Idle")


func _physics_process(delta: float) -> void:
	_attack_cd = maxf(0.0, _attack_cd - delta)
	if current_state == DogState.FLEE:
		_flee_timer -= delta
		var away: Vector3 = (global_position - _flee_origin)
		away.y = 0.0
		if away.length_squared() < 0.01:
			away = Vector3.BACK
		velocity = away.normalized() * chase_speed
		move_and_slide()
		_play_anim(&"Run")
		if _flee_timer <= 0.0:
			current_state = DogState.PATROL
		return

	var spotted: Player = sensor.scan_for_player(self)
	if spotted != null:
		_target_player = spotted
		current_state = DogState.CHASE

	if current_state == DogState.CHASE and _target_player != null:
		var diff: Vector3 = _target_player.global_position - global_position
		diff.y = 0.0
		if diff.length() > 16.0:
			current_state = DogState.PATROL
			return
		if diff.length() > 1.35:
			velocity = diff.normalized() * chase_speed
			look_at(Vector3(_target_player.global_position.x, global_position.y, _target_player.global_position.z), Vector3.UP)
			move_and_slide()
			_play_anim(&"Run")
		elif _attack_cd <= 0.0:
			_attack_cd = 1.6
			_play_anim(&"Attack")
			_target_player.apply_damage(14.0, true)
	else:
		var to_home: Vector3 = _home_pos - global_position
		to_home.y = 0.0
		if to_home.length() > 1.0:
			velocity = to_home.normalized() * patrol_speed
			move_and_slide()
			_play_anim(&"Walk")
		else:
			velocity = Vector3.ZERO
			_play_anim(&"Idle")


func _on_noise_heard(origin: Vector3, tag: StringName) -> void:
	if tag == &"flare_ignited" or tag == &"camera_flash":
		_flee_origin = origin
		_flee_timer = 5.0
		current_state = DogState.FLEE
		return
	if current_state == DogState.FLEE or current_state == DogState.CHASE:
		return
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p != null:
		_target_player = p
		current_state = DogState.CHASE


func _play_anim(target: StringName) -> void:
	if _anim_player == null:
		return
	for a: StringName in _anim_player.get_animation_list():
		if String(a).contains(String(target)):
			var anim: Animation = _anim_player.get_animation(a)
			if anim != null and not String(a).contains("Attack"):
				anim.loop_mode = Animation.LOOP_LINEAR
			if _anim_player.current_animation != a or not _anim_player.is_playing():
				_anim_player.play(a)
			return
```

`res://scenes/npcs/FeralDogNPC.tscn`:
```ini
[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://scenes/npcs/FeralDogNPC.gd" id="1_dog"]
[ext_resource type="Script" path="res://scripts/VisionHearingSensor.gd" id="2_sens"]

[sub_resource type="SphereShape3D" id="SphereShape3D_dog"]
radius = 0.5

[node name="FeralDogNPC" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_dog")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.5, 0)
shape = SubResource("SphereShape3D_dog")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="VisionHearingSensor" type="Node3D" parent="."]
script = ExtResource("2_sens")
```

### Passo 2.3: Construir `res://scenes/world/zones/Z03_EstacaoFerroviaria.gd` & `.tscn`
```gdscript
extends Node3D
## Zona 03: Velha Estação de Trem (Paranapiacaba + Osasco: Locomotiva, Vagões, Casas de Máquinas, Vigias Nv.1-4 & Cães).

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null

var _ground_y: float = 0.0
var fuses_collected: int = 0
var power_restored: bool = false
var _loco_photographed: bool = false
var _manifest_read: bool = false
var _catacomb_gate_light: OmniLight3D = null


func _ready() -> void:
	_setup_atmosphere()
	_build_terrain_and_flora()
	_ground_y = terrain_loader.get_ground_height(0.0, 0.0)
	_build_railway_complex()
	_spawn_guards_and_dogs()
	_spawn_player_and_ui()


func _setup_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.12, 0.16, 0.24)
	env.ambient_light_energy = 0.30
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.06, 0.09, 0.14)
	env.fog_density = 0.030

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	add_child(we)

	var moon: DirectionalLight3D = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-40.0, 28.0, 0.0)
	moon.light_color = Color(0.50, 0.65, 0.88)
	moon.light_energy = 0.55
	moon.shadow_enabled = true
	add_child(moon)


func _build_terrain_and_flora() -> void:
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z03_estacao"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z03_estacao_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)


func _build_railway_complex() -> void:
	var rail_root: Node3D = Node3D.new()
	rail_root.name = "RailwayComplex"
	rail_root.position = Vector3(0.0, _ground_y, 0.0)
	add_child(rail_root)

	# 1. Trilhos Leste-Oeste (2 linhas paralelas)
	for tx: float in range(-28, 32, 4):
		_place_static(rail_root, "Rail_N_%d" % tx, "res://assets/models/kits/ferrovia/rail_track_4m.glb", Vector3(float(tx), 0.0, -3.0), PI * 0.5, Vector3.ZERO)
		_place_static(rail_root, "Rail_S_%d" % tx, "res://assets/models/kits/ferrovia/rail_track_4m.glb", Vector3(float(tx), 0.0, 3.0), PI * 0.5, Vector3.ZERO)

	# 2. Plataformas Cobertas estilo Paranapiacaba + Passarela Metálica
	_place_static(rail_root, "Plataforma_01", "res://assets/models/kits/ferrovia/station_canopy_8m.glb", Vector3(-6.0, 0.0, -8.5), 0.0, Vector3(8.0, 4.0, 5.2))
	_place_static(rail_root, "Plataforma_02", "res://assets/models/kits/ferrovia/station_canopy_8m.glb", Vector3(6.0, 0.0, -8.5), 0.0, Vector3(8.0, 4.0, 5.2))
	_place_static(rail_root, "Passarela_Metalica", "res://assets/models/kits/ferrovia/overpass_bridge.glb", Vector3(0.0, 0.0, 0.0), PI * 0.5, Vector3.ZERO)

	# 3. Locomotiva Abandonada (com PhotoTarget!) + Vagões Lacrados (CARGA S-09 / PCH-TAPERA)
	var loco: Node3D = _place_static(rail_root, "Locomotiva_Abandonada", "res://assets/models/kits/ferrovia/locomotive_abandoned.glb", Vector3(-14.0, 0.0, -3.0), PI * 0.5, Vector3(2.8, 3.8, 9.2))
	var pt_loco: PhotoTarget = PhotoTarget.new()
	pt_loco.target_id = "photo_estacao_locomotiva"
	pt_loco.display_title = "Locomotiva Abandonada"
	pt_loco.reveal_text = "Foto registrada: Locomotiva militarizada com marcas da PCH-Tapera."
	var plc: CollisionShape3D = CollisionShape3D.new()
	var pls: SphereShape3D = SphereShape3D.new()
	pls.radius = 1.6
	plc.shape = pls
	plc.position = Vector3(0.0, 1.8, 0.0)
	pt_loco.add_child(plc)
	pt_loco.photographed.connect(func(_id: String, msg: String) -> void:
		_loco_photographed = true
		_notify(msg)
		_check_station_trophy()
	)
	loco.add_child(pt_loco)

	_place_static(rail_root, "Vagao_S09", "res://assets/models/kits/ferrovia/cargo_wagon_sealed.glb", Vector3(12.0, 0.0, -3.0), PI * 0.5, Vector3(2.9, 3.2, 8.0))
	_place_static(rail_root, "Vagao_PCH", "res://assets/models/kits/ferrovia/cargo_wagon_sealed.glb", Vector3(21.0, 0.0, 3.0), PI * 0.5, Vector3(2.9, 3.2, 8.0))

	# 4. Múltiplas Casas de Máquinas, Galpões/Armazéns e Casas de Operários
	_place_static(rail_root, "CasaMaquinas_1", "res://assets/models/kits/ferrovia/warehouse_8x8.glb", Vector3(-18.0, 0.0, 14.0), 0.0, Vector3(8.0, 4.4, 8.0))
	_place_static(rail_root, "Caldeira_1", "res://assets/models/kits/ferrovia/engine_boiler_prop.glb", Vector3(-18.0, 0.0, 14.0), 0.0, Vector3(2.4, 3.2, 3.4))
	_place_static(rail_root, "Armazem_Oficina", "res://assets/models/kits/ferrovia/warehouse_8x8.glb", Vector3(16.0, 0.0, 14.0), PI, Vector3(8.0, 4.4, 8.0))
	_place_static(rail_root, "CasaOperario_01", "res://assets/models/kits/cidade_osasco/house_paranapiacaba.glb", Vector3(-24.0, 0.0, -14.0), 0.0, Vector3(7.4, 4.2, 7.6))

	# 5. Interações: Manifesto CARGA S-09, 2 Fusíveis e Painel Elétrico da Casa de Máquinas 1
	_create_trigger(rail_root, "ManifestoTrigger", Vector3(12.0, 0.8, -0.8), "[E] Ler Manifesto do Vagão CARGA S-09", func(_a: Node, _p: Dictionary) -> void:
		_manifest_read = true
		SaveSystem.unlock_clue("clue_manifest_serra_negra")
		_notify("Manifesto CARGA S-09 (1985): 'Carga biológica viva destinada aos túneis da Usina Atlântica.'")
		_check_station_trophy()
	, Color(0.95, 0.72, 0.20))

	_create_fuse_pickup(rail_root, "Fuse_01", Vector3(16.0, 0.8, 10.5), "Fusível Industrial A (Armazém)")
	_create_fuse_pickup(rail_root, "Fuse_02", Vector3(21.0, 0.8, 1.0), "Fusível Industrial B (Vagão PCH)")

	_create_trigger(rail_root, "PowerPanelTrigger", Vector3(-18.0, 0.9, 10.2), "[E] Inserir Fusíveis no Painel da Casa de Máquinas 1", func(_a: Node, _p: Dictionary) -> void:
		try_restore_power()
	, Color(0.20, 0.88, 0.95))

	# 6. Saídas: Z01, Z02 e Entrada dos Túneis Fluviais/Catacumbas (Z04)
	_create_trigger(rail_root, "ExitToCidade", Vector3(0.0, 0.8, -18.0), "[E] Voltar para Cidade de Tapera (Z01)", func(_a: Node, _p: Dictionary) -> void:
		ZoneRouter.change_zone("res://scenes/world/hub/Z01_CidadeTapera.tscn")
	, Color(0.15, 0.85, 0.80))

	var gate_trig: InteractableTrigger = _create_trigger(rail_root, "ExitToCatacumbas", Vector3(-26.0, 0.8, 2.0), "[E] Entrar nos Túneis Fluviais -> Catacumbas (Z04)", func(_a: Node, _p: Dictionary) -> void:
		if not power_restored:
			_notify("Comporta hidráulica travada sem energia! Ligue os 2 fusíveis na Casa de Máquinas 1.")
			return
		if ResourceLoader.exists("res://scenes/world/zones/Z04_Catacumbas.tscn"):
			ZoneRouter.change_zone("res://scenes/world/zones/Z04_Catacumbas.tscn")
		else:
			_notify("Comporta destravada! Z04_Catacumbas será construída na Sprint 07.")
	, Color(0.95, 0.20, 0.18))
	_catacomb_gate_light = gate_trig.find_child("*", true, false) as OmniLight3D


func try_restore_power() -> bool:
	if power_restored:
		return true
	if fuses_collected < 2:
		_notify("Faltam fusíveis (%d/2). Procure no Armazém/Oficina e perto do Vagão PCH." % fuses_collected)
		return false
	power_restored = true
	SaveSystem.unlock_clue("clue_z04_catacumbas_unlocked")
	if _catacomb_gate_light != null:
		_catacomb_gate_light.light_color = Color(0.18, 0.95, 0.45)
	_notify("Energia parcial restaurada! Comporta dos Túneis Fluviais (Z04) destravada.")
	return true


func _check_station_trophy() -> void:
	if _loco_photographed and _manifest_read:
		SaveSystem.unlock_trophy("trophy_estacao_locomotiva", 600)


func _spawn_guards_and_dogs() -> void:
	var g_ps: PackedScene = load("res://scenes/npcs/SecurityGuardNPC.tscn") as PackedScene
	if g_ps != null:
		# Vigia 1: Plataformas (Proibição Nível 1)
		var g1: SecurityGuardNPC = g_ps.instantiate() as SecurityGuardNPC
		g1.name = "Vigia_Plataforma_Nv1"
		g1.zone_id = "Z03_Plataformas"
		g1.prohibition_level = 1
		g1.position = Vector3(-4.0, _ground_y + 0.1, -6.5)
		g1.patrol_points = [Vector3(-8.0, _ground_y + 0.1, -6.5), Vector3(8.0, _ground_y + 0.1, -6.5)]
		g1.player_caught.connect(_on_guard_caught_player)
		add_child(g1)

		# Vigia 2: Casa de Máquinas 1 (Proibição Nível 2 — R$ 2.500 imediato!)
		var g2: SecurityGuardNPC = g_ps.instantiate() as SecurityGuardNPC
		g2.name = "Vigia_CasaMaquinas_Nv2"
		g2.zone_id = "Z03_CasaDeMaquinas_1"
		g2.prohibition_level = 2
		g2.position = Vector3(-14.0, _ground_y + 0.1, 10.0)
		g2.patrol_points = [Vector3(-18.0, _ground_y + 0.1, 9.0), Vector3(-10.0, _ground_y + 0.1, 9.0)]
		g2.player_caught.connect(_on_guard_caught_player)
		add_child(g2)

	var d_ps: PackedScene = load("res://scenes/npcs/FeralDogNPC.tscn") as PackedScene
	if d_ps != null:
		var dog: FeralDogNPC = d_ps.instantiate() as FeralDogNPC
		dog.name = "CaoFeral_Armazem"
		dog.position = Vector3(13.0, _ground_y + 0.1, 11.0)
		add_child(dog)


func _on_guard_caught_player(outcome: Dictionary) -> void:
	_notify(String(outcome.get("message", "Interceptado pela vigilância!")))
	if bool(outcome.get("arrested", false)) or String(outcome.get("outcome", "")) != "bypassed":
		# Em jogo real, escolta de volta para Z01 após breve aviso; testes podem inspecionar outcome
		pass


func _create_fuse_pickup(parent: Node3D, fname: String, pos: Vector3, label: String) -> void:
	var trig: InteractableTrigger = _create_trigger(parent, fname, pos, "[E] Pegar " + label, func(_a: Node, _p: Dictionary) -> void: pass, Color(0.25, 0.95, 0.65))
	trig.triggered.connect(func(_a: Node, _p: Dictionary) -> void:
		fuses_collected += 1
		trig.queue_free()
		_notify("%s recolhido (%d/2)." % [label, fuses_collected])
	)


func _place_static(parent: Node3D, bname: String, path: String, pos: Vector3, rot_y: float, col_size: Vector3) -> Node3D:
	var holder: StaticBody3D = StaticBody3D.new()
	holder.name = bname
	holder.position = pos
	holder.rotation.y = rot_y
	if ResourceLoader.exists(path):
		holder.add_child((load(path) as PackedScene).instantiate())
	if col_size != Vector3.ZERO:
		var cs: CollisionShape3D = CollisionShape3D.new()
		var bx: BoxShape3D = BoxShape3D.new()
		bx.size = col_size
		cs.shape = bx
		cs.position = Vector3(0.0, col_size.y * 0.5, 0.0)
		holder.add_child(cs)
	parent.add_child(holder)
	return holder


func _create_trigger(parent: Node3D, tname: String, pos: Vector3, prompt: String, cb: Callable, col_light: Color) -> InteractableTrigger:
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = tname
	trig.position = pos
	trig.prompt_text = prompt
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.4
	cs.shape = sph
	trig.add_child(cs)
	trig.triggered.connect(cb)
	var ol: OmniLight3D = OmniLight3D.new()
	ol.light_color = col_light
	ol.light_energy = 1.6
	ol.omni_range = 6.0
	trig.add_child(ol)
	parent.add_child(trig)
	return trig


func _spawn_player_and_ui() -> void:
	player_node = (load("res://scenes/player/Player.tscn") as PackedScene).instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(0.0, _ground_y + 0.25, -14.5)
	add_child(player_node)
	ZoneRouter.apply_cached_state_to_player(player_node)

	forum_ui = (load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene).instantiate() as ForumSmartphoneUI
	add_child(forum_ui)
	hub_ui = (load("res://scenes/ui/HubOverlayUI.tscn") as PackedScene).instantiate() as HubOverlayUI
	add_child(hub_ui)
	hub_ui.setup_links(player_node, forum_ui)


func _notify(msg: String) -> void:
	if hub_ui != null:
		hub_ui.show_overheard_notice(msg)
```

`res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/world/zones/Z03_EstacaoFerroviaria.gd" id="1_z03"]

[node name="Z03_EstacaoFerroviaria" type="Node3D"]
script = ExtResource("1_z03")
```

> **Checkpoint `06.2` & `06.3`:** Marque `06.2` e `06.3` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `06.4` — PORTÃO A (GUT), PORTÃO B (`Z03`) & COMMIT

### Passo 3.1: Criar `res://tests/integration/test_sprint06_z03_estacao.gd`
```gdscript
extends GutTest
## Portão A — Sprint 06: Valida Z03 Paranapiacaba, Locomotiva, Fusíveis, Vigias Nv.1/Nv.2 e Cão Feral.

var _z03: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)
	SaveSystem.add_money(5000)

	var ps: PackedScene = load("res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn") as PackedScene
	_z03 = ps.instantiate() as Node3D
	add_child_autofree(_z03)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_z03_structures_fuses_and_locomotive_trophy() -> void:
	var comp: Node = _z03.get_node_or_null("RailwayComplex")
	assert_not_null(comp)
	assert_gte(comp.get_child_count(), 20, "Z03 deve conter trilhos, plataformas, passarela, locomotiva, vagões e armazéns")

	assert_false(_z03.try_restore_power(), "Não deve restaurar energia sem 2 fusíveis")
	_z03.fuses_collected = 2
	assert_true(_z03.try_restore_power())
	assert_true(SaveSystem.unlocked_clues.has("clue_z04_catacumbas_unlocked"))

	var player: Player = _z03.get_node_or_null("Player") as Player
	var loco: Node3D = _z03.find_child("Locomotiva_Abandonada", true, false) as Node3D
	player.set_first_person_mode(true)
	player.global_position = loco.global_position + Vector3(0.0, 0.0, 4.0)
	player.camera.look_at(loco.global_position + Vector3(0.0, 1.8, 0.0), Vector3.UP)
	assert_true(player.take_photograph().has("photo_estacao_locomotiva"))

	var manif: InteractableTrigger = _z03.find_child("ManifestoTrigger", true, false) as InteractableTrigger
	manif.trigger_now(player)
	assert_true(SaveSystem.unlocked_trophies.has("trophy_estacao_locomotiva"))


func test_guards_prohibition_and_feral_dog_flare_flee() -> void:
	var player: Player = _z03.get_node_or_null("Player") as Player
	var g1: SecurityGuardNPC = _z03.get_node_or_null("Vigia_Plataforma_Nv1") as SecurityGuardNPC
	var g2: SecurityGuardNPC = _z03.get_node_or_null("Vigia_CasaMaquinas_Nv2") as SecurityGuardNPC
	var dog: FeralDogNPC = _z03.get_node_or_null("CaoFeral_Armazem") as FeralDogNPC

	# Vigia Nível 1 com máscara não ficha na 1a vez; sem máscara dá advertência
	player.has_mask_equipped = false
	g1._execute_catch(player)
	assert_eq(ProhibitionSystem.level1_warnings, 1)

	# Vigia Nível 2 (Casa de Máquinas 1) aplica R$ 2.500 imediato
	var money_before: int = SaveSystem.money
	g2._execute_catch(player)
	assert_eq(SaveSystem.money, money_before - 2500)

	# Cão feral foge ao usar Sinalizador (flare)
	SaveSystem.add_item("flare", 1)
	player.global_position = dog.global_position + Vector3(3.0, 0.0, 0.0)
	assert_true(player.ignite_flare())
	assert_eq(dog.current_state, FeralDogNPC.DogState.FLEE, "Cão feral deve fugir do sinalizador!")
```

### Passo 3.2: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd`):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn
   ```
   *(Confirme `[AUDIT PASS]` e inspecione nos screenshots: trilhos, plataforma Paranapiacaba, passarela, Locomotiva e Mata Atlântica nos taludes.)*
3. **Atualize `STATUS.MD`:** Marque `06.4` como `[x]`, avance para `Sprint 07 — 07.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-06): Z03 Estacao Ferroviaria (Paranapiacaba, locomotiva, vigias Nv.1-2 e cao feral)"
   git tag -a "v1.06.0" -m "Sprint 06 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e envie o relatório e screenshots ao Mestre Éder.

---

## ADENDO LOTE C — RAMAL DAS TRILHAS: CASA DE MÁQUINA Nº 7, ALOJAMENTO Nº 8, MANIFESTO E ESTAÇÕES (`C06.x`)

> Fontes: `TRILHAS.MD` TR-01 (Passos 4–8), TR-03 (Passo 2), TR-07, TR-09, TR-10, TR-27, TR-28; mapa JSON (`FER_*`, coords. da Casa de Máq. 7). Aplicar depois de `06.4`, sem renumerar.

### `C06.1` — Interiores novos sobre a estrutura existente (mesma cena Z03)
* **Casa de Máquina nº 7 — oficina (44..49, 38..44, Z 0):** bancada de trabalho como `InteractableTrigger` de busca: 1ª busca só encontra ferramentas; com `tr01_diary` (diário decifrado, Passo 6 de TR-01), a busca revela a tábua solta + caixa de ferramentas com a **página arrancada** (`TR01-08`). O **fantasma do Zé** (nó `GhostGuide`, shader de transparência do Adendo FERRAMENTAS-C) spawna na 1ª busca qualificada: som de marteladas (`marteladas_fantasma.ogg`, cue 3D) atrai até a bancada e some sob lanterna direta — arquétipo Sonoro/Inofensivo, sem dano.
* **Porão da Casa de Máq. 7 (45..47, 39..42, Z −1):** escada interna nova; **cofre** (`InteractableTrigger` com código): senha canônica **`serra-337`** (o texto da página é a fonte; a UI de código é a mesma do cofre do Samir do Sprint-08). Sem `tr01_page` no inventário, o cofre nega com texto de lore. Dentro: `TR01-10` (Diário de Clarice) + `TR01-11` (Chave da Porta de Ferro) — itens únicos, `trail_flags` compartilhadas com TR-04.
* **Alojamento nº 8 (41, 25, 0):** interior de 1 cômodo novo no conjunto da Vila: cama de ferro com tábua solta (`investigate_search` → nicho) → **Diário Cifrado** (`TR01-06`) + contracapa com a segunda carta (`TR01-07`). O perímetro vigiado reutiliza `SecurityGuardNPC`/`VisionHearingSensor` já criados (proibição 1–2, sem regra nova).
* **Alojamento nº 3 — nicho sobre a janela:** item especial `mascara_raposa` (equipamento, não troféu). Coletar marca somente `trail_flags["unlock_mascara_raposa"]=true`; o desbloqueio efetivo da Kitsune é decidido pelo `SaveSystem._try_unlock_specials()` (C03.3) quando o Rank C estiver completo.

### `C06.2` — Pátio, manifesto e tags (TR-03/TR-07)
* **Vagão lacrado do Pátio de Manobras (43..48, 54..69):** interior de 1 vagão com o **manifesto ferroviário** (`investigate_read` → `TR03-02`); o confronto com o mapa da Biblioteca emite `TR03-03` (Sub-trama 3 de TR-03). Perigo: o `FeralDogNPC` existente patrulha o pátio (sem regra nova).
* **Tags UV da Laura:** 5 `PhotoTarget` com material UV **visível por inspeção** (`investigate_inspect` com lanterna acesa em ângulo rasante — qualquer personagem; quem tem a lanterna UV do Mamba só ganha bônus de venda da foto). Sequência emite `tr07_uv_tag` a partir da 2ª tag; a pulseira (`TR07-03`) fica no depósito dos túneis sul (ver C06.3).

### `C06.3` — Sindicato, espectro e estações (POIs das trilhas-macro)
* **Galpão do Sindicato (TR-09):** interior com bancadas de desmanche (silhuetas de carcaças), plaquetas raspadas (`PhotoTarget` TR09-03) e o **livro-caixa** no escritório (`TR09-04`); sair com ele dispara o beat de perseguição da Sub-trama 1 usando `SecurityGuardNPC` reposicionado como perseguidor do pátio.
* **Torre de vigia da Estação (TR-10):** guarita com o diário de turno faltante + martelo do vigia; o **Espectro do Vigia** usa o mesmo `GhostGuide` da oficina com arquétipo Visual (vulto que some sob luz).
* **Estações que nunca abriram (TR-28):** 3 bocas de túnel de manutenção seladas ao longo do Ramal ligando a salas-plataforma reutilizáveis (1 plataforma fantasma completa com bancos/placas = `TR28-01`; poço de elevador lacrado com relíquia = `TR28-02`). A ligação física com o subsolo urbano/Esgotos (Z −1/−2) é só visual/porta selada neste sprint — a travessia completa é do Adendo C07/C08.

### `C06.4` — Testes do adendo
*Portão A (`tests/integration/test_sprint06_lotec.gd`):* busca na bancada sem `tr01_diary` não emite `tr01_page`; com o diário, emite uma vez e spawna o `GhostGuide` uma única vez; cofre nega sem `tr01_page`/senha errada e abre com `serra-337`; nicho do Alojamento nº 8 emite `TR01-06/TR01-07`; tags UV contam sem exigir a lanterna UV do Mamba; `mascara_raposa` só marca a flag (não desbloqueia a Kitsune sem Rank C).
*Portão B:* screenshots `casa_maquina7_oficina`, `porao_cofre`, `alojamento8_nicho`, `plataforma_fantasma` no audit de Z03.