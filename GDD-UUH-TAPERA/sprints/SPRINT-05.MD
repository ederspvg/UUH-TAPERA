# SPRINT-05.MD — `Z02_CasaraoMorroVelho`: Desafio Inicial, Fotografia, Fogo & Escolhas

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`05.1` $\rightarrow$ `05.2` $\rightarrow$ `05.3` $\rightarrow$ `05.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente os scripts prontos abaixo (as coordenadas internas já estão convertidas do eixo Blender para o eixo Godot `-Z`).

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Sistemas Reutilizáveis (`scripts/` & `scenes/player/`):**
  * `scripts/PhotoTarget.gd` (alvos fotográficos detectáveis pela câmera em 1ª pessoa)
  * `scripts/RottenFloorTrap.gd` (piso podre com rangido, queda e sangramento)
  * `scripts/ElectricalFireHazard.gd` (curto-circuito/incêndio apagável com água/extintor)
  * Adição cirúrgica em `scenes/player/Player.gd`: método `take_photograph()` ligado ao clique esquerdo (`use_tool`) em Modo 1ª Pessoa!
* **NPC Social das Ruínas:**
  * `scenes/npcs/HomelessSquatterNPC.gd` & `scenes/npcs/HomelessSquatterNPC.tscn`
* **Cena da Zona 02:**
  * `scenes/world/zones/Z02_CasaraoMorroVelho.gd` & `scenes/world/zones/Z02_CasaraoMorroVelho.tscn`
* **Testes:**
  * `tests/integration/test_sprint05_z02_casarao.gd` (Portão A)

---

## 1. SUB-TAREFA `05.1` — `PhotoTarget`, FOTOGRAFIA NO `Player.gd` & CENA DO CASARÃO

### Passo 1.1: Criar `res://scripts/PhotoTarget.gd`
```gdscript
class_name PhotoTarget
extends Area3D
## Alvo fotografável pelo jogador em Modo 1a Pessoa (troféus, anomalias, pistas).

signal photographed(target_id: String, reveal_text: String)

@export var target_id: String = "photo_morro_painting"
@export var display_title: String = "Quadro Escondido"
@export_multiline var reveal_text: String = "Foto registrada: atrás das tábuas há um retrato rasgado da família que construiu o Casarão."
@export var unlock_clue_id: String = ""
@export var max_distance: float = 12.0

var already_photographed: bool = false


func _ready() -> void:
	add_to_group(&"photo_target")
	collision_layer = 16
	collision_mask = 0


func register_photo(photographer_id: String = "") -> bool:
	if already_photographed:
		return false
	already_photographed = true
	if unlock_clue_id != "":
		var ss: Node = get_node_or_null("/root/SaveSystem")
		if ss != null and ss.has_method(&"unlock_clue"):
			ss.call(&"unlock_clue", unlock_clue_id)
	# Lucrécia revela texto extra nas fotos
	var extra: String = " [Detalhe Oculto Revelado]" if photographer_id == "lucrecia_vasquez" else ""
	photographed.emit(target_id, reveal_text + extra)
	return true
```

### Passo 1.2: Adicionar Disparo de Câmera/Flash no `res://scenes/player/Player.gd` (Edição Cirúrgica)
Adicione este sinal no topo de `Player.gd` (junto aos outros `signal`):
```gdscript
signal photo_captured(captured_targets: Array[String], messages: Array[String])
```
Em `_unhandled_input(event)` dentro de `Player.gd`, adicione o bloco `elif event.is_action_pressed(&"use_tool"):` antes de `ui_cancel`:
```gdscript
	elif event.is_action_pressed(&"use_tool") and is_first_person:
		take_photograph()
```
E adicione o método `take_photograph() -> Array[String]` ao final de `Player.gd`:
```gdscript
func take_photograph() -> Array[String]:
	var captured_ids: Array[String] = []
	var captured_msgs: Array[String] = []
	_emit_event(&"noise_emitted", [global_position, 14.0, &"camera_flash"])
	_emit_event(&"light_exposure_changed", [global_position, 2.5])

	if camera == null:
		return captured_ids
	var cam_pos: Vector3 = camera.global_position
	var cam_fwd: Vector3 = -camera.global_transform.basis.z

	for node: Node in get_tree().get_nodes_in_group(&"photo_target"):
		if not (node is PhotoTarget):
			continue
		var pt: PhotoTarget = node as PhotoTarget
		var to_target: Vector3 = pt.global_position - cam_pos
		var dist: float = to_target.length()
		if dist > pt.max_distance or dist < 0.1:
			continue
		var dot_val: float = cam_fwd.dot(to_target.normalized())
		if dot_val >= 0.72: # Dentro do visor (~44° do centro da lente)
			if pt.register_photo(active_character_id):
				captured_ids.append(pt.target_id)
				captured_msgs.append(pt.reveal_text)

	photo_captured.emit(captured_ids, captured_msgs)
	return captured_ids
```

> **Checkpoint `05.1`:** Atualize `STATUS.MD` marcando `05.1` como `[x]`.

---

## 2. SUB-TAREFA `05.2` — ARMADILHAS FÍSICAS (`RottenFloorTrap`, `ElectricalFireHazard`) & `HomelessSquatterNPC`

### Passo 2.1: Criar `res://scripts/RottenFloorTrap.gd`
```gdscript
class_name RottenFloorTrap
extends Area3D
## Piso podre: emite rangido de aviso (0.85s) antes de ceder e causar dano + sangramento.

signal creak_warning_started
signal floor_collapsed(victim: Node)

@export var collapse_delay: float = 0.85
@export var fall_damage: float = 20.0

var _is_triggered: bool = false
var _collapsed: bool = false
var _victim_inside: Node = null
var _timer: float = 0.0
var _floor_mesh: MeshInstance3D = null


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	_build_visual()


func _build_visual() -> void:
	_floor_mesh = MeshInstance3D.new()
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3(2.1, 0.08, 2.1)
	_floor_mesh.mesh = box
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_texture = load("res://assets/textures/wood_rotten_albedo.png") as Texture2D
	mat.albedo_color = Color(0.65, 0.50, 0.40) # Levemente mais escuro/carcomido como pista visual
	_floor_mesh.material_override = mat
	add_child(_floor_mesh)


func _process(delta: float) -> void:
	if not _is_triggered or _collapsed:
		return
	_timer += delta
	if _floor_mesh != null:
		_floor_mesh.position.x = sin(_timer * 48.0) * 0.025
	if _timer >= collapse_delay:
		_collapse_now()


func _on_body_entered(body: Node3D) -> void:
	if _collapsed or not body.is_in_group(&"player"):
		return
	_victim_inside = body
	if not _is_triggered:
		_is_triggered = true
		_timer = 0.0
		creak_warning_started.emit()
		var eb: Node = get_node_or_null("/root/EventBus")
		if eb != null and eb.has_signal(&"noise_emitted"):
			eb.emit_signal(&"noise_emitted", global_position, 10.0, &"wood_creak")


func _on_body_exited(body: Node3D) -> void:
	if body == _victim_inside:
		_victim_inside = null


func _collapse_now() -> void:
	_collapsed = true
	if _floor_mesh != null:
		_floor_mesh.visible = false
	if _victim_inside != null and _victim_inside.has_method(&"apply_damage"):
		_victim_inside.call(&"apply_damage", fall_damage, true) # Causa sangramento -> Injured_Limp!
	floor_collapsed.emit(_victim_inside)
```

### Passo 2.2: Criar `res://scripts/ElectricalFireHazard.gd`
```gdscript
class_name ElectricalFireHazard
extends StaticBody3D
## Fiação precária gerando incêndio bloqueante; pode ser apagada com water_bottle ou extintor local.

signal fire_extinguished

var is_burning: bool = true
var _fire_light: OmniLight3D = null
var _spark_prop: Node3D = null
var _blocker_col: CollisionShape3D = null
var _hurt_area: Area3D = null
var _trigger: InteractableTrigger = null


func _ready() -> void:
	collision_layer = 1
	collision_mask = 2

	var ps: PackedScene = load("res://assets/models/kits/casarao_morro/mansion_fuse_spark.glb") as PackedScene
	if ps != null:
		_spark_prop = ps.instantiate() as Node3D
		add_child(_spark_prop)

	_blocker_col = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(1.8, 2.2, 1.0)
	_blocker_col.shape = box
	_blocker_col.position = Vector3(0.0, 1.1, 0.0)
	add_child(_blocker_col)

	_fire_light = OmniLight3D.new()
	_fire_light.position = Vector3(0.0, 1.1, 0.3)
	_fire_light.light_color = Color(1.0, 0.42, 0.12)
	_fire_light.light_energy = 3.2
	_fire_light.omni_range = 8.5
	add_child(_fire_light)

	_hurt_area = Area3D.new()
	_hurt_area.collision_layer = 8
	_hurt_area.collision_mask = 2
	var hc: CollisionShape3D = CollisionShape3D.new()
	var hs: SphereShape3D = SphereShape3D.new()
	hs.radius = 1.25
	hc.shape = hs
	hc.position = Vector3(0.0, 1.0, 0.0)
	_hurt_area.add_child(hc)
	_hurt_area.body_entered.connect(_on_touch_fire)
	add_child(_hurt_area)

	_trigger = InteractableTrigger.new()
	_trigger.prompt_text = "[E] Apagar incêndio elétrico (Água / Extintor)"
	var tc: CollisionShape3D = CollisionShape3D.new()
	var ts: SphereShape3D = SphereShape3D.new()
	ts.radius = 2.4
	tc.shape = ts
	tc.position = Vector3(0.0, 1.0, 0.0)
	_trigger.add_child(tc)
	_trigger.triggered.connect(_on_attempt_extinguish)
	add_child(_trigger)


func _process(_delta: float) -> void:
	if is_burning and _fire_light != null:
		_fire_light.light_energy = 2.6 + sin(Time.get_ticks_msec() * 0.025) * 0.8


func _on_touch_fire(body: Node3D) -> void:
	if is_burning and body.is_in_group(&"player") and body.has_method(&"apply_damage"):
		body.call(&"apply_damage", 15.0, false)


func _on_attempt_extinguish(_actor: Node, _payload: Dictionary) -> void:
	try_extinguish()


func try_extinguish() -> bool:
	if not is_burning:
		return true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var used_water: bool = ss != null and bool(ss.call(&"consume_item", "water_bottle", 1))
	var has_ext: bool = ss != null and bool(ss.call(&"has_item", "casarao_extinguisher"))
	if not used_water and not has_ext:
		return false

	is_burning = false
	if _fire_light != null:
		_fire_light.visible = false
	if _blocker_col != null:
		_blocker_col.disabled = true
	if _trigger != null:
		_trigger.monitoring = false
	fire_extinguished.emit()
	return true
```

### Passo 2.3: Criar `res://scenes/npcs/HomelessSquatterNPC.gd` & `.tscn`
NPC humano (usa `npc_ermitao.glb` + shader Cartoon Noir) com **Disposição Social (`HOSTILE` vs `NEUTRAL` vs `ALLY`)** baseada nas escolhas do jogador: apagar a lanterna ou doar alimento/água conquista sua confiança; encandear ou provocar torna-o hostil!

```gdscript
class_name HomelessSquatterNPC
extends CharacterBody3D
## Morador de Rua / Andarilho / Ermitão com escolhas sociais (Pacífico vs Hostil).

enum Disposition { NEUTRAL, ALLY, HOSTILE }

signal disposition_changed(new_disp: int)
signal npc_message(title: String, body: String, show_aid_buttons: bool)

@export var display_name: String = "Morador do Casarão"
@export var model_path: String = "res://assets/models/characters/npc_ermitao.fbx"
@export var move_speed: float = 2.6
@export var reward_clue_id: String = "clue_z03_station_gate"

var disposition: int = Disposition.NEUTRAL
var _anim_player: AnimationPlayer = null
var _player_ref: Player = null
var _attack_cooldown: float = 0.0
var _white_tex: ImageTexture = null


func _ready() -> void:
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)
	_spawn_model()

	var trig: InteractableTrigger = get_node_or_null("InteractableTrigger") as InteractableTrigger
	if trig != null:
		trig.prompt_text = "[E] Aproximar-se do %s" % display_name
		trig.triggered.connect(_on_interacted)


func _spawn_model() -> void:
	var vr: Node3D = get_node_or_null("VisualRoot") as Node3D
	if vr == null or not ResourceLoader.exists(model_path):
		return
	var ps: PackedScene = load(model_path) as PackedScene
	if ps == null:
		return
	var inst: Node3D = ps.instantiate() as Node3D
	_apply_noir_shader(inst)
	vr.add_child(inst)
	_anim_player = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_play_anim(&"Idle")


func _physics_process(delta: float) -> void:
	_attack_cooldown = maxf(0.0, _attack_cooldown - delta)
	if disposition != Disposition.HOSTILE or _player_ref == null:
		velocity = Vector3.ZERO
		_play_anim(&"Idle")
		return

	var to_p: Vector3 = _player_ref.global_position - global_position
	to_p.y = 0.0
	var dist: float = to_p.length()
	if dist > 14.0:
		velocity = Vector3.ZERO
		_play_anim(&"Idle")
		return
	if dist > 1.4:
		var dir: Vector3 = to_p.normalized()
		velocity = dir * move_speed
		look_at(Vector3(_player_ref.global_position.x, global_position.y, _player_ref.global_position.z), Vector3.UP)
		move_and_slide()
		_play_anim(&"Walk")
	else:
		velocity = Vector3.ZERO
		if _attack_cooldown <= 0.0:
			_attack_cooldown = 1.8
			_play_anim(&"Attack")
			_player_ref.apply_damage(12.0, false)


func _on_interacted(actor: Node, _payload: Dictionary) -> void:
	_player_ref = actor as Player
	if disposition == Disposition.ALLY:
		npc_message.emit(display_name, "Fique quieto e olhe atrás das tábuas e no quarto ao lado. A faca dos anos 70 abriu passagem pro velho ramal.", false)
		return
	if _player_ref != null and _player_ref.is_flashlight_on:
		set_disposition(Disposition.HOSTILE)
		npc_message.emit(display_name, "TIRA ESSA LUZ DA MINHA CARA! Sai do meu canto agora!", false)
	else:
		npc_message.emit(display_name, "Quem tá aí no escuro...? Se você não for vigia, tem água ou comida sobrando?", true)


func give_aid_item(item_id: String) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"consume_item", item_id, 1)):
		return false
	set_disposition(Disposition.ALLY)
	if reward_clue_id != "":
		ss.call(&"unlock_clue", reward_clue_id)
	npc_message.emit(display_name, "Valeu... Tome cuidado com o curto-circuito no corredor. Há um extintor velho encostado na parede leste.", false)
	return true


func set_disposition(new_disp: int) -> void:
	disposition = new_disp
	disposition_changed.emit(disposition)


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

`res://scenes/npcs/HomelessSquatterNPC.tscn`:
```ini
[gd_scene load_steps=5 format=3]

[ext_resource type="Script" path="res://scenes/npcs/HomelessSquatterNPC.gd" id="1_sq"]
[ext_resource type="Script" path="res://scripts/InteractableTrigger.gd" id="2_tr"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_sq"]
radius = 0.35
height = 1.72

[sub_resource type="SphereShape3D" id="SphereShape3D_sq_int"]
radius = 2.6

[node name="HomelessSquatterNPC" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_sq")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.86, 0)
shape = SubResource("CapsuleShape3D_sq")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="InteractableTrigger" type="Area3D" parent="."]
script = ExtResource("2_tr")

[node name="CollisionShape3D" type="CollisionShape3D" parent="InteractableTrigger"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.0, 0)
shape = SubResource("SphereShape3D_sq_int")
```

> **Checkpoint `05.2`:** Marque `05.2` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `05.3` — CENA `Z02_CasaraoMorroVelho` & TROFÉU NOTURNO DAS 3 FOTOS

Crie `res://scenes/world/zones/Z02_CasaraoMorroVelho.gd` & `.tscn` montando o Casarão gótico no platô de `z02_morro_velho`, com colisões reais das paredes, os 3 alvos fotográficos (`Quadro`, `Esqueleto`, `Faca dos anos 70`), extintor de emergência, `ElectricalFireHazard`, `RottenFloorTrap`, `HomelessSquatterNPC` e rota de volta para `Z01` / avanço para `Z03`:

```gdscript
extends Node3D
## Zona 02: Antigo Casarão do Morro Velho (Desafio Inicial — 3 Fotos Noturnas, Fogo, Chão Podre e Escolha).

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null
var squatter: HomelessSquatterNPC = null

var _plateau_y: float = 0.0
var _photos_taken: Dictionary = {"photo_morro_painting": false, "photo_morro_skeleton": false, "photo_morro_knife": false}
var _trophy_awarded: bool = false


func _ready() -> void:
	_setup_gothic_atmosphere()
	_build_terrain_and_flora()
	_plateau_y = terrain_loader.get_ground_height(0.0, 0.0)
	_build_mansion_and_hazards()
	_spawn_player_and_ui()


func _setup_gothic_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.015, 0.02, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.10, 0.14, 0.20)
	env.ambient_light_energy = 0.24 # Escuridão tensa exigindo lanterna
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.04, 0.07, 0.10)
	env.fog_density = 0.038

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	add_child(we)

	var moon: DirectionalLight3D = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-45.0, 22.0, 0.0)
	moon.light_color = Color(0.42, 0.56, 0.80)
	moon.light_energy = 0.42
	moon.shadow_enabled = true
	add_child(moon)


func _build_terrain_and_flora() -> void:
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z02_morro_velho"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z02_morro_velho_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)


func _build_mansion_and_hazards() -> void:
	var m_root: Node3D = Node3D.new()
	m_root.name = "CasaraoComplex"
	m_root.position = Vector3(0.0, _plateau_y, 0.0)
	add_child(m_root)

	# Malha principal do Casarão
	var mansion_ps: PackedScene = load("res://assets/models/kits/casarao_morro/mansion_morro_velho.glb") as PackedScene
	if mansion_ps != null:
		m_root.add_child(mansion_ps.instantiate())

	# Colisões precisas respeitando vão da porta frontal (X[-1.1..1.1], Z=+6.0) e divisórias internas
	var wall_body: StaticBody3D = StaticBody3D.new()
	wall_body.name = "MansionWallsCol"
	_add_col_box(wall_body, Vector3(0.0, -0.15, 0.0), Vector3(12.4, 0.3, 12.4))     # Piso
	_add_col_box(wall_body, Vector3(-6.0, 2.2, 0.0), Vector3(0.35, 4.4, 12.0))     # Oeste
	_add_col_box(wall_body, Vector3(6.0, 2.2, 0.0), Vector3(0.35, 4.4, 12.0))      # Leste
	_add_col_box(wall_body, Vector3(0.0, 2.2, -6.0), Vector3(12.4, 4.4, 0.35))     # Norte
	_add_col_box(wall_body, Vector3(-3.6, 2.2, 6.0), Vector3(5.0, 4.4, 0.35))      # Sul-Esq
	_add_col_box(wall_body, Vector3(3.6, 2.2, 6.0), Vector3(5.0, 4.4, 0.35))       # Sul-Dir
	_add_col_box(wall_body, Vector3(-1.8, 2.2, -1.5), Vector3(0.25, 4.4, 8.5))     # Divisória Ala Oeste
	_add_col_box(wall_body, Vector3(2.2, 2.2, -2.2), Vector3(7.6, 4.4, 0.25))      # Divisória Quarto Fundos
	m_root.add_child(wall_body)

	# 1. Armadilha de Piso Podre no corredor de entrada (X=0.0, Z=1.8)
	var trap: RottenFloorTrap = RottenFloorTrap.new()
	trap.name = "RottenFloorTrap"
	trap.position = Vector3(0.0, 0.04, 1.8)
	m_root.add_child(trap)

	# 2. Curto-circuito / Incêndio bloqueando acesso direto ao quarto nordeste (X=-0.8, Z=-2.2)
	var fire: ElectricalFireHazard = ElectricalFireHazard.new()
	fire.name = "ElectricalFireHazard"
	fire.position = Vector3(-0.8, 0.0, -2.2)
	m_root.add_child(fire)

	# 3. Extintor de emergência na parede leste (X=5.2, Z=3.2) para evitar soft-lock sem água
	var ext_trig: InteractableTrigger = InteractableTrigger.new()
	ext_trig.name = "ExtinguisherPickup"
	ext_trig.position = Vector3(5.2, 0.9, 3.2)
	ext_trig.prompt_text = "[E] Pegar Extintor Antigo"
	var ec: CollisionShape3D = CollisionShape3D.new()
	var es: SphereShape3D = SphereShape3D.new()
	es.radius = 2.0
	ec.shape = es
	ext_trig.add_child(ec)
	ext_trig.triggered.connect(func(_a: Node, _p: Dictionary) -> void:
		var ss: Node = get_node_or_null("/root/SaveSystem")
		if ss != null:
			ss.call(&"add_item", "casarao_extinguisher", 1)
		ext_trig.queue_free()
		_notify("Extintor recolhido! Use [E] perto da fiação em chamas.")
	)
	m_root.add_child(ext_trig)

	# 4. Os 3 Alvos Fotográficos do Troféu Noturno do Casarão
	_spawn_photo_item(m_root, "photo_morro_painting", "Quadro Escondido", "res://assets/models/kits/casarao_morro/mansion_hidden_painting.glb", Vector3(-5.7, 1.65, -1.5), PI * 0.5, "clue_morro_family")
	_spawn_photo_item(m_root, "photo_morro_skeleton", "Esqueleto do Antigo Morador", "res://assets/models/kits/casarao_morro/mansion_skeleton_prop.glb", Vector3(3.8, 0.06, -4.4), 0.4, "clue_morro_victim")
	_spawn_photo_item(m_root, "photo_morro_knife", "Faca do Crime (Anos 70)", "res://assets/models/kits/casarao_morro/mansion_crime_knife.glb", Vector3(1.4, 0.75, -4.8), 0.2, "clue_z03_station_gate")

	# 5. Morador de Rua na ala oeste (X=-4.1, Z=-3.8)
	var sq_ps: PackedScene = load("res://scenes/npcs/HomelessSquatterNPC.tscn") as PackedScene
	if sq_ps != null:
		squatter = sq_ps.instantiate() as HomelessSquatterNPC
		squatter.name = "HomelessSquatterNPC"
		squatter.position = Vector3(-4.1, 0.05, -3.8)
		squatter.npc_message.connect(_on_squatter_message)
		m_root.add_child(squatter)

	# 6. Saídas: Retorno para Z01 (Sul) e Trilha para Velha Estação Z03 (Norte)
	_add_zone_exit(m_root, "ExitToCidade", Vector3(0.0, 0.6, 16.0), "[E] Voltar para Cidade de Tapera (Z01)", "res://scenes/world/hub/Z01_CidadeTapera.tscn", Color(0.15, 0.85, 0.80))
	_add_zone_exit(m_root, "ExitToEstacao", Vector3(0.0, 0.6, -15.0), "[E] Descer trilha rumo à Velha Estação de Trem (Z03)", "res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn", Color(0.95, 0.60, 0.18))


func _spawn_photo_item(parent: Node3D, tid: String, title: String, glb_path: String, pos: Vector3, rot_y: float, clue_id: String) -> void:
	var holder: Node3D = Node3D.new()
	holder.name = tid
	holder.position = pos
	holder.rotation.y = rot_y
	if ResourceLoader.exists(glb_path):
		holder.add_child((load(glb_path) as PackedScene).instantiate())

	var pt: PhotoTarget = PhotoTarget.new()
	pt.target_id = tid
	pt.display_title = title
	pt.unlock_clue_id = clue_id
	pt.reveal_text = "Foto registrada: %s." % title
	var col: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 0.8
	col.shape = sph
	pt.add_child(col)
	pt.photographed.connect(_on_item_photographed)
	holder.add_child(pt)
	parent.add_child(holder)


func _on_item_photographed(tid: String, msg: String) -> void:
	if _photos_taken.has(tid):
		_photos_taken[tid] = true
	_notify(msg)
	_check_night_trophy()


func _check_night_trophy() -> void:
	if _trophy_awarded:
		return
	for k: String in _photos_taken.keys():
		if not bool(_photos_taken[k]):
			return
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var is_night: bool = tcm == null or bool(tcm.call(&"is_night_or_late"))
	if not is_night:
		_notify("3 fotos tiradas! Aguarde a noite (ou descanse) para validar o troféu noturno do Casarão.")
		return
	_trophy_awarded = true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null:
		ss.call(&"unlock_trophy", "trophy_morro_velho_night", 450)
		ss.call(&"add_forum_post", "UUH Bot", "Troféu Conquistado: Noite no Casarão!", "3 evidências fotografadas no Morro Velho.", "clue_z03_station_gate")
	_notify("TROFÉU DESBLOQUEADO: A Noite no Casarão do Morro Velho (+R$ 450 base)!")


func _on_squatter_message(title: String, body: String, show_aid: bool) -> void:
	if hub_ui == null:
		return
	hub_ui._open_modal(title, body)
	if show_aid and squatter != null:
		hub_ui._add_btn("Dar Água (water_bottle)", func() -> void: squatter.give_aid_item("water_bottle"); hub_ui.close_modal())
		hub_ui._add_btn("Dar Alimento (food_ration)", func() -> void: squatter.give_aid_item("food_ration"); hub_ui.close_modal())


func _spawn_player_and_ui() -> void:
	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	player_node = ps.instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(0.0, _plateau_y + 0.25, 10.5)
	add_child(player_node)
	var zr: Node = get_node_or_null("/root/ZoneRouter")
	if zr != null:
		zr.call(&"apply_cached_state_to_player", player_node)

	forum_ui = (load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene).instantiate() as ForumSmartphoneUI
	add_child(forum_ui)
	hub_ui = (load("res://scenes/ui/HubOverlayUI.tscn") as PackedScene).instantiate() as HubOverlayUI
	add_child(hub_ui)
	hub_ui.setup_links(player_node, forum_ui)


func _add_col_box(sb: StaticBody3D, pos: Vector3, sz: Vector3) -> void:
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bx: BoxShape3D = BoxShape3D.new()
	bx.size = sz
	cs.shape = bx
	cs.position = pos
	sb.add_child(cs)


func _add_zone_exit(parent: Node3D, tname: String, pos: Vector3, prompt: String, scene_path: String, col_light: Color) -> void:
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = tname
	trig.position = pos
	trig.prompt_text = prompt
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.5
	cs.shape = sph
	trig.add_child(cs)
	trig.triggered.connect(func(_a: Node, _p: Dictionary) -> void:
		if ResourceLoader.exists(scene_path):
			var zr: Node = get_node_or_null("/root/ZoneRouter")
			if zr != null:
				zr.call(&"change_zone", scene_path)
		else:
			_notify("Próxima zona será liberada na Sprint 06!")
	)
	var ol: OmniLight3D = OmniLight3D.new()
	ol.light_color = col_light
	ol.light_energy = 1.5
	ol.omni_range = 6.0
	trig.add_child(ol)
	parent.add_child(trig)


func _notify(msg: String) -> void:
	if hub_ui != null:
		hub_ui.show_overheard_notice(msg)
```

`res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/world/zones/Z02_CasaraoMorroVelho.gd" id="1_z02"]

[node name="Z02_CasaraoMorroVelho" type="Node3D"]
script = ExtResource("1_z02")
```

> **Checkpoint `05.3`:** Marque `05.3` como `[x]` em `STATUS.MD`.

---

## 4. SUB-TAREFA `05.4` — PORTÃO A (GUT), PORTÃO B (`Z02`) & COMMIT

### Passo 4.1: Criar `res://tests/integration/test_sprint05_z02_casarao.gd`
```gdscript
extends GutTest
## Portão A — Sprint 05: Valida Z02 Casarão do Morro Velho, chão podre, incêndio, morador e 3 fotos noturnas.

var _z02: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)
	TimeCycleManager.current_period = TimeCycleManager.Period.NOITE

	var ps: PackedScene = load("res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn") as PackedScene
	_z02 = ps.instantiate() as Node3D
	add_child_autofree(_z02)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_z02_rotten_floor_fire_and_squatter_choices() -> void:
	var player: Player = _z02.get_node_or_null("Player") as Player
	var fire: ElectricalFireHazard = _z02.find_child("ElectricalFireHazard", true, false) as ElectricalFireHazard
	var trap: RottenFloorTrap = _z02.find_child("RottenFloorTrap", true, false) as RottenFloorTrap
	var sq: HomelessSquatterNPC = _z02.find_child("HomelessSquatterNPC", true, false) as HomelessSquatterNPC

	assert_not_null(fire)
	assert_not_null(trap)
	assert_not_null(sq)

	# Fogo bloqueia até usar água ou extintor
	assert_true(fire.is_burning)
	assert_false(fire.try_extinguish(), "Sem água ou extintor não deve apagar")
	SaveSystem.add_item("water_bottle", 1)
	assert_true(fire.try_extinguish(), "Com água deve apagar o incêndio elétrico")
	assert_false(fire.is_burning)

	# Morador: lanterna acesa -> HOSTILE; apagar lanterna + dar alimento -> ALLY
	player.set_flashlight_enabled(true)
	sq._on_interacted(player, {})
	assert_eq(sq.disposition, HomelessSquatterNPC.Disposition.HOSTILE)
	SaveSystem.add_item("food_ration", 1)
	assert_true(sq.give_aid_item("food_ration"))
	assert_eq(sq.disposition, HomelessSquatterNPC.Disposition.ALLY)

	# Piso podre causa sangramento
	trap._on_body_entered(player)
	trap._collapse_now()
	assert_true(player.is_bleeding, "Colapso de piso podre deve causar sangramento")


func test_night_trophy_unlocks_when_photographing_all_3_items() -> void:
	var player: Player = _z02.get_node_or_null("Player") as Player
	player.set_first_person_mode(true)

	for node_name: String in ["photo_morro_painting", "photo_morro_skeleton", "photo_morro_knife"]:
		var item_node: Node3D = _z02.find_child(node_name, true, false) as Node3D
		assert_not_null(item_node, "Alvo ausente: " + node_name)
		var pt: PhotoTarget = item_node.find_child("*", true, false) as PhotoTarget
		# Posiciona câmera apontada diretamente para o alvo
		player.global_position = item_node.global_position + Vector3(0.0, 0.0, 2.5)
		player.camera.look_at(pt.global_position, Vector3.UP)
		var captured: Array[String] = player.take_photograph()
		assert_true(captured.has(node_name), "Câmera deve capturar: " + node_name)

	assert_true(SaveSystem.unlocked_trophies.has("trophy_morro_velho_night"), "Deve liberar troféu noturno do Casarão!")
	assert_true(SaveSystem.unlocked_clues.has("clue_z03_station_gate"), "Faca dos anos 70 deve liberar pista da Estação!")
```

### Passo 4.2: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd`):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn
   ```
   *(Inspecione os screenshots `temp_assets/audit_01..03.png`: confirme o Casarão gótico no alto da colina do Morro Velho cercado pela Mata Atlântica e neblina sombria, com Clara caminhando animada.)*
3. **Atualize `STATUS.MD`:** Marque `05.4` como `[x]`, avance para `Sprint 06 — 06.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-05): Z02 Casarao do Morro Velho (fogo apagavel, piso podre, morador e trofeu 3 fotos)"
   git tag -a "v1.05.0" -m "Sprint 05 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e reporte os screenshots e resultados ao Mestre Éder.

---

## ADENDO LOTE C — TRILHAS NO CASARÃO: QUADRO, ITENS DO ASSASSINO E PORÃO/BUNKER (`C05.x`)

> Fontes: `TRILHAS.MD` TR-01 (Passo 9/gancho), TR-02 (Passos 1–2) e TR-08 (Passo 1); troféus `GDD.MD` §7. Aplicar depois de `05.4`, sem renumerar.

### `C05.1` — Renomear os alvos do Troféu Noturno para os IDs canônicos (mesma cena, mesmos nós)
O trio fotográfico atual passa a emitir os troféus da §7 (só trocar `id`/nome dos `PhotoTarget` existentes):
| Nó atual (05.3) | Nome canônico | Troféu §7 |
|---|---|---|
| quadro escondido | `Quadro_MulherVestidoBranco` (atrás de tábuas/cortina) | `TR02-01` (+ pergaminho `TR02-02` no verso, ver C05.2) |
| esqueleto | `Ossada_MoradorAntigo` | `TR08-03` |
| faca dos anos 70 | `Faca_Crime70` | `TR08-02` |
A **lista de compras suspeita** ganha um 4º alvo **documental** (não foto): papel datilografado na cozinha/dispensa, `investigate_read` (C02.2) → item `lista_compras` + `tr08_shopping_list` (TR08-01). Manter a regra “passar a noite no local” como condição do troféu noturno existente; os documentos podem ser coletados a qualquer hora.

### `C05.2` — O quadro que abre a TR-02 (interação em duas camadas)
1. `PhotoTarget` (existente) fotografa o retrato → `TR02-01`.
2. Novo `InteractableTrigger` na moldura (`inspect_compare`, C02.2): com a lanterna **acesa em ângulo rasante** (payload `has_light_angle==true`), revela o **pergaminho colonial** enrolado no verso → `TR02-02`; sem luz rasante, só mostra a moldura (dica de texto, nunca trava: o pergaminho também nomeia o nicho).
3. Sub-trama do verso (`tr02_frame_fragment`, TR02-03): segunda inspeção na moldura mostra o fragmento da marca solar/marítima completa. Os três usam o mesmo nó; nenhuma exige Clara (o flash tático dela só acelera a foto com bônus de venda, §3.2).

### `C05.3` — Porão, porta de ferro, bunker e bueiro (novos subníveis da mesma cena)
Abaixo do piso térreo (alavanca de alçapão existente vira descida), construir no mesmo `.tscn` (Y negativo, sem carregar outra cena):
* **Porão (Z −1):** 2 cômodos úmidos com a **porta de ferro trancada** (`InteractableTrigger` com `required_item="chave_porta_ferro"` — TR01-11; sem a chave, a porta só range e mostra o texto de lore, nunca quebra por habilidade). Nichos dos Filhos do Velho Mundo (gancho TR-02, sem ritual completo aqui).
* **Bunker secreto (Z −2):** sala de concreto com arquivo morto (mapas antigos/biblioteca portátil) e o **bueiro** no piso.
* **Bueiro → esgotos:** `ZoneRouter` local para a sala de esgoto do Adendo C04.2 (`BueiroEsgoto_A`) com retorno marcado — é o gancho físico TR-01→TR-05.
O `HomelessSquatterNPC` atual ganha uma fala de lore sobre o porão (“ouvi marteladas lá debaixo”) apenas se `tr01_rumor` estiver ativa — sem bloquear o morador como escolha social.

### `C05.4` — Testes do adendo
*Portão A (`tests/integration/test_sprint05_lotec.gd`):* os 3 `PhotoTarget` emitem `TR02-01/TR08-03/TR08-02`; a lista de compras emite `tr08_shopping_list` uma vez; `inspect_compare` sem luz não emite `tr02_parchment`, com luz emite; porta do porão nega sem `chave_porta_ferro` e abre com ela; bueiro muda de subnível e volta.
*Portão B:* screenshots `porao_porta_ferro` e `bunker_bueiro` no `visual_audit.gd` de Z02 (além dos 3 atuais do sprint).