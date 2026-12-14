# SPRINT-08.MD — `Z05_UsinaAtlantica`, `ThreatDirector` & Bestiário Completo Animado

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`08.1` $\rightarrow$ `08.2` $\rightarrow$ `08.3` $\rightarrow$ `08.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente todos os scripts abaixo (já incluem prevenção do `PATCH-004` para prioridade de estados e `RigidBody3D`).

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Autoload Director & Base de Ameaças:**
  * `scenes/autoloads/ThreatDirector.gd` + `tools/register_autoloads_s08.gd`
  * `scenes/npcs/ThreatActorBase.gd` & `scenes/npcs/ThreatActorBase.tscn`
  * `scenes/npcs/UUCAllyNPC.gd` & `scenes/npcs/UUCAllyNPC.tscn`
* **Cena da Zona 05:**
  * `scenes/world/zones/Z05_UsinaAtlantica.gd` & `Z05_UsinaAtlantica.tscn`
* **Testes:**
  * `tests/integration/test_sprint08_z05_usina_bestiary.gd` (Portão A)

---

## 1. SUB-TAREFA `08.1` — `ThreatDirector.gd`, `ThreatActorBase.gd` & `UUCAllyNPC.gd`

### Passo 1.1: Criar `res://scenes/autoloads/ThreatDirector.gd` & Registrar no `project.godot`
```gdscript
extends Node
## Árvore de Decisão em 3 Camadas: decide ameaças ativas por Zona, Turno, Lua Cheia, Pistas e Fisiologia.

func evaluate_zone_threats(zone_id: String) -> Array[String]:
	var active: Array[String] = []
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var is_night: bool = tcm == null or bool(tcm.call(&"is_night_or_late"))
	var full_moon: bool = tcm != null and bool(tcm.call(&"is_full_moon"))
	var char_id: String = String(ss.get("active_character_id")) if ss != null else ""
	var clues: Array = (ss.get("unlocked_clues") as Array) if ss != null else []

	match zone_id:
		"Z02_CasaraoMorroVelho":
			active.append("homeless_squatter")
		"Z03_EstacaoFerroviaria":
			active.append("vigia_nv1")
			active.append("vigia_nv2")
			active.append("feral_dog")
		"Z04_Catacumbas":
			active.append("telekinetic_ghost")
			if clues.has("clue_usina_tunnel_open") or clues.has("clue_vampire_proven"):
				active.append("vampiro_colonial")
			if is_night:
				active.append("chupacabra")
		"Z05_UsinaAtlantica":
			active.append("vigia_militar_nv9")
			active.append("jacare_mutante")
			active.append("homem_anfibio")
			active.append("chupacabra")
			if is_night:
				active.append("onca_jaguar")
			if is_night or full_moon or clues.has("clue_usina_serra_negra"):
				active.append("lobisomem_alfa")
			if full_moon and char_id == "dimitri_guerra":
				active.append("dimitri_curse_surge")
	return active
```

Crie `tools/register_autoloads_s08.gd`, execute e apague:
```gdscript
extends SceneTree

func _initialize() -> void:
	ProjectSettings.set_setting("autoload/ThreatDirector", "*res://scenes/autoloads/ThreatDirector.gd")
	var err: Error = ProjectSettings.save()
	print("[AUTOLOAD S08] ", error_string(err))
	quit(0 if err == OK else 1)
```
```powershell
godot --headless -s res://tools/register_autoloads_s08.gd
Remove-Item tools/register_autoloads_s08.gd
```

### Passo 1.2: Criar `res://scenes/npcs/ThreatActorBase.gd` & `.tscn`
Unifica com tipagem estrita e shader Cartoon Noir todas as criaturas e seguranças avançados (`lobisomem_alfa`, `chupacabra`, `telekinetic_ghost`, `vampiro_colonial`, `homem_anfibio`, `jacare_mutante`, `onca_jaguar`, `vigia_militar_nv9`), garantindo prioridade estrita de estados (**Regra Anti-`PATCH-004`**):

```gdscript
class_name ThreatActorBase
extends CharacterBody3D
## Base FSM para Bestiário & Patrulha Militar (Cartoon Noir + Animação Real + Anti-PATCH-004).

enum ThreatState { PATROL, INVESTIGATE, CHASE, FLEE, STUNNED }

signal player_struck(threat_type: String, damage: float)
signal military_capture(outcome: Dictionary)

@export var threat_type: String = "lobisomem_alfa"
@export var model_path: String = "res://assets/models/characters/ent_lobisomem.fbx"
@export var patrol_speed: float = 2.2
@export var chase_speed: float = 5.4
@export var attack_damage: float = 22.0
@export var causes_bleeding: bool = true
@export var fears_flare: bool = false
@export var stunned_by_flash: bool = false
@export var hunts_blood_and_sound: bool = false
@export var is_military_guard: bool = false
@export var patrol_points: Array[Vector3] = []

var current_state: int = ThreatState.PATROL
var _wp_idx: int = 0
var _target_pos: Vector3 = Vector3.ZERO
var _state_timer: float = 0.0
var _attack_cd: float = 0.0
var _player_ref: Player = null
var _anim_player: AnimationPlayer = null
var _white_tex: ImageTexture = null

@onready var sensor: VisionHearingSensor = $VisionHearingSensor


func _ready() -> void:
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)
	_spawn_model()
	if patrol_points.is_empty():
		patrol_points = [global_position, global_position + Vector3(6.0, 0.0, 0.0)]

	sensor.noise_heard.connect(_on_noise_heard)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null:
		if eb.has_signal(&"light_exposure_changed"):
			eb.connect(&"light_exposure_changed", _on_flash_or_light)
		if eb.has_signal(&"blood_trail_dropped") and hunts_blood_and_sound:
			eb.connect(&"blood_trail_dropped", _on_blood_scent)


func _spawn_model() -> void:
	if not ResourceLoader.exists(model_path):
		return
	var inst: Node3D = (load(model_path) as PackedScene).instantiate() as Node3D
	_apply_noir_shader(inst)
	$VisualRoot.add_child(inst)
	_anim_player = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_play_anim(&"Idle")


func _physics_process(delta: float) -> void:
	_attack_cd = maxf(0.0, _attack_cd - delta)
	if current_state == ThreatState.STUNNED or current_state == ThreatState.FLEE:
		_state_timer -= delta
		if current_state == ThreatState.FLEE:
			var away: Vector3 = (global_position - _target_pos)
			away.y = 0.0
			if away.length_squared() < 0.01:
				away = Vector3.BACK
			velocity = away.normalized() * chase_speed
			move_and_slide()
			_play_anim(&"Run")
		else:
			velocity = Vector3.ZERO
			_play_anim(&"Idle")
		if _state_timer <= 0.0:
			current_state = ThreatState.PATROL
		return

	var spotted: Player = sensor.scan_for_player(self)
	if spotted != null:
		_player_ref = spotted
		current_state = ThreatState.CHASE

	if current_state == ThreatState.CHASE and _player_ref != null:
		var diff: Vector3 = _player_ref.global_position - global_position
		diff.y = 0.0
		if diff.length() > 22.0:
			current_state = ThreatState.PATROL
			return
		if diff.length() > 1.55:
			velocity = diff.normalized() * chase_speed
			look_at(Vector3(_player_ref.global_position.x, global_position.y, _player_ref.global_position.z), Vector3.UP)
			move_and_slide()
			_play_anim(&"Run")
		elif _attack_cd <= 0.0:
			_attack_cd = 1.7
			_play_anim(&"Attack")
			if is_military_guard:
				_trigger_military_capture(_player_ref)
			else:
				_player_ref.apply_damage(attack_damage, causes_bleeding)
				player_struck.emit(threat_type, attack_damage)
	elif current_state == ThreatState.INVESTIGATE:
		if _move_toward(_target_pos, patrol_speed * 1.35, delta):
			current_state = ThreatState.PATROL
		_play_anim(&"Walk")
	else:
		var wp: Vector3 = patrol_points[_wp_idx]
		if _move_toward(wp, patrol_speed, delta):
			_wp_idx = (_wp_idx + 1) % patrol_points.size()
		_play_anim(&"Walk")


func _move_toward(target: Vector3, spd: float, delta: float) -> bool:
	var diff: Vector3 = target - global_position
	diff.y = 0.0
	if diff.length() < 0.8:
		velocity = Vector3.ZERO
		return true
	velocity = diff.normalized() * spd
	look_at(Vector3(target.x, global_position.y, target.z), Vector3.UP)
	move_and_slide()
	return false


func _on_noise_heard(origin: Vector3, tag: StringName) -> void:
	if fears_flare and tag == &"flare_ignited":
		_target_pos = origin
		_state_timer = 5.5
		current_state = ThreatState.FLEE
		return
	if stunned_by_flash and tag == &"camera_flash":
		_state_timer = 3.0
		current_state = ThreatState.STUNNED
		return
	# Regra Anti-PATCH-004: não interrompe estados prioritários
	if current_state in [ThreatState.CHASE, ThreatState.FLEE, ThreatState.STUNNED]:
		return
	if hunts_blood_and_sound and (tag == &"cough" or tag == &"camera_flash" or tag == &"footstep"):
		_player_ref = get_tree().get_first_node_in_group(&"player") as Player
		current_state = ThreatState.CHASE
		return
	_target_pos = origin
	current_state = ThreatState.INVESTIGATE


func _on_flash_or_light(origin: Vector3, intensity: float) -> void:
	if current_state in [ThreatState.CHASE, ThreatState.FLEE, ThreatState.STUNNED]:
		return
	if intensity >= 2.0 and global_position.distance_to(origin) <= 18.0:
		if stunned_by_flash:
			_state_timer = 3.0
			current_state = ThreatState.STUNNED
		else:
			_target_pos = origin
			current_state = ThreatState.INVESTIGATE


func _on_blood_scent(origin: Vector3) -> void:
	if current_state in [ThreatState.FLEE, ThreatState.STUNNED]:
		return
	_player_ref = get_tree().get_first_node_in_group(&"player") as Player
	_target_pos = origin
	current_state = ThreatState.CHASE


func _trigger_military_capture(p: Player) -> void:
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ps != null:
		var res: Dictionary = ps.call(&"register_detection", "Z05_UsinaAtlantica", 9, p.is_disguised_with_mask(), 0.0) as Dictionary
		military_capture.emit(res)
	current_state = ThreatState.PATROL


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

`res://scenes/npcs/ThreatActorBase.tscn`:
```ini
[gd_scene load_steps=4 format=3]

[ext_resource type="Script" path="res://scenes/npcs/ThreatActorBase.gd" id="1_ta"]
[ext_resource type="Script" path="res://scripts/VisionHearingSensor.gd" id="2_vs"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_ta"]
radius = 0.42
height = 1.8

[node name="ThreatActorBase" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_ta")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.9, 0)
shape = SubResource("CapsuleShape3D_ta")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="VisionHearingSensor" type="Node3D" parent="."]
script = ExtResource("2_vs")
```

### Passo 1.3: Criar `res://scenes/npcs/UUCAllyNPC.gd` & `.tscn` (Encontros Cooperativos UUH)
Seleciona automaticamente um dos outros 8 personagens de `LORE.MD` **diferente** do personagem ativo do jogador e entrega ajuda em campo (cura, filtro ou código de cofre):

```gdscript
class_name UUCAllyNPC
extends CharacterBody3D
## Aliado cooperativo do fórum UUH encontrado dentro das ruínas (nunca clona o jogador ativo).

signal ally_assisted(ally_id: String, gift_item: String, tip_text: String)

@export var candidate_ids: Array[String] = ["kitsune_999", "samir_vasconcelos", "luiz_nero", "mamba_black"]
@export var gift_item_id: String = "medkit"
@export var tip_text: String = "Cuidado com as câmaras alagadas abaixo — use os terminais CRT antigos para baixar os arquivos antes de sair."

var chosen_ally_id: String = "kitsune_999"
var _assisted: bool = false


func _ready() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var active_id: String = String(ss.get("active_character_id")) if ss != null else "clara_lopez"
	for cid: String in candidate_ids:
		if cid != active_id:
			chosen_ally_id = cid
			break

	var model_p: String = "res://assets/models/characters/%s.fbx" % chosen_ally_id
	if ResourceLoader.exists(model_p):
		var inst: Node3D = (load(model_p) as PackedScene).instantiate() as Node3D
		$VisualRoot.add_child(inst)
		var ap: AnimationPlayer = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap != null:
			for a: StringName in ap.get_animation_list():
				if String(a).contains("Idle"):
					var anim: Animation = ap.get_animation(a)
					if anim != null:
						anim.loop_mode = Animation.LOOP_LINEAR
					ap.play(a)
					break

	var trig: InteractableTrigger = $InteractableTrigger
	trig.prompt_text = "[E] Falar com aliado UUH (%s)" % chosen_ally_id
	trig.triggered.connect(_on_assist)


func _on_assist(actor: Node, _payload: Dictionary) -> void:
	if _assisted:
		ally_assisted.emit(chosen_ally_id, "", tip_text)
		return
	_assisted = true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null and gift_item_id != "":
		ss.call(&"add_item", gift_item_id, 1)
	if actor is Player:
		(actor as Player).heal(30.0, true)
	ally_assisted.emit(chosen_ally_id, gift_item_id, tip_text)
```

`res://scenes/npcs/UUCAllyNPC.tscn`:
```ini
[gd_scene load_steps=5 format=3]

[ext_resource type="Script" path="res://scenes/npcs/UUCAllyNPC.gd" id="1_al"]
[ext_resource type="Script" path="res://scripts/InteractableTrigger.gd" id="2_tr"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_al"]
radius = 0.35
height = 1.72

[sub_resource type="SphereShape3D" id="SphereShape3D_al_int"]
radius = 2.5

[node name="UUCAllyNPC" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_al")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.86, 0)
shape = SubResource("CapsuleShape3D_al")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="InteractableTrigger" type="Area3D" parent="."]
script = ExtResource("2_tr")

[node name="CollisionShape3D" type="CollisionShape3D" parent="InteractableTrigger"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.0, 0)
shape = SubResource("SphereShape3D_al_int")
```

> **Checkpoint `08.1`:** Atualize `STATUS.MD` marcando `08.1` como `[x]`.

---

## 2. SUB-TAREFA `08.2` & `08.3` — CENA `Z05_UsinaAtlantica` (FACHADA + SUBSOLO SCI-FI + BESTIÁRIO)

Crie `res://scenes/world/zones/Z05_UsinaAtlantica.gd` & `.tscn`. Na superfície (`Y = terrain`): barragem, duas turbinas `hydro_turbine_prop.glb`, cerca militar, elevador de carga funcional, **Vigia Militar Nível 9** e **Onça** na mata; no subsolo (`Y = -14.0m`): corredores *sci-fi*, celas `prison_cell_door.glb`, jaulas rompidas, tanques emissivos, **`retro_computer_terminal.glb`** (abre Fórum UUH / arquivos *Projeto Serra Negra*), **`armored_vault_safe.glb`** (cofre do Samir), setor alagado com **Jacaré Mutante** e **Homem-Anfíbio**, **Chupa-Cabra**, **Lobisomem Alfa**, **Aliado UUH** e ponto de extração!

```gdscript
extends Node3D
## Zona 05: Usina Atlântica (Fachada Hidrelétrica + Subsolo Sci-Fi Militar + Bestiário Completo).

const BIO_LAB_Y: float = -14.0

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null

var _surface_y: float = 0.0
var _vault_opened: bool = false
var _files_hacked: bool = false


func _ready() -> void:
	_setup_tropical_gothic_atmosphere()
	_build_surface_hydro_facade()
	_build_biolab_sublevel()
	_spawn_bestiary_and_allies()
	_spawn_player_and_ui()


func _setup_tropical_gothic_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.015, 0.03, 0.03)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.08, 0.16, 0.14) # Gótico Tropical sombrio
	env.ambient_light_energy = 0.30
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.04, 0.10, 0.09)
	env.fog_density = 0.032

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	add_child(we)

	var moon: DirectionalLight3D = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-42.0, 20.0, 0.0)
	moon.light_color = Color(0.45, 0.72, 0.68)
	moon.light_energy = 0.58
	moon.shadow_enabled = true
	add_child(moon)


func _build_surface_hydro_facade() -> void:
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z05_usina_atlantica"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z05_usina_atlantica_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)

	_surface_y = terrain_loader.get_ground_height(0.0, 0.0)
	var fac: Node3D = Node3D.new()
	fac.name = "HydroFacade"
	fac.position = Vector3(0.0, _surface_y, 0.0)
	add_child(fac)

	_place_static(fac, "Usina_Galpao", "res://assets/models/kits/ferrovia/warehouse_8x8.glb", Vector3(0.0, 0.0, -8.0), 0.0, Vector3(8.0, 4.4, 8.0))
	_place_static(fac, "Turbina_01", "res://assets/models/kits/usina_atlantica/hydro_turbine_prop.glb", Vector3(-6.0, 0.0, -4.0), 0.0, Vector3(3.4, 3.0, 3.4))
	_place_static(fac, "Turbina_02", "res://assets/models/kits/usina_atlantica/hydro_turbine_prop.glb", Vector3(6.0, 0.0, -4.0), 0.0, Vector3(3.4, 3.0, 3.4))

	# Elevador de carga para o subsolo Sci-Fi
	_create_trigger(fac, "ElevatorDownTrigger", Vector3(0.0, 0.9, -2.5), "[E] Descer no Elevador de Carga -> Subsolo Bio-Lab", func(_a: Node, _p: Dictionary) -> void:
		use_cargo_elevator(true)
	, Color(0.10, 0.95, 0.72))

	_create_trigger(fac, "ExitToCatacumbas", Vector3(-12.0, 0.9, 10.0), "[E] Voltar para Catacumbas (Z04)", func(_a: Node, _p: Dictionary) -> void:
		ZoneRouter.change_zone("res://scenes/world/zones/Z04_Catacumbas.tscn")
	, Color(0.20, 0.80, 0.95))


func _build_biolab_sublevel() -> void:
	var lab: Node3D = Node3D.new()
	lab.name = "BioLabSublevel"
	lab.position = Vector3(0.0, BIO_LAB_Y, 0.0)
	add_child(lab)

	var col_body: StaticBody3D = StaticBody3D.new()
	col_body.name = "LabCollision"
	lab.add_child(col_body)
	# Piso principal do subsolo (40x40m) + teto fechado
	_add_col_box(col_body, Vector3(0.0, -0.15, 0.0), Vector3(44.0, 0.3, 44.0))

	for lz: float in [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0]:
		_place_static(lab, "LabCorr_%d" % int(lz), "res://assets/models/kits/usina_atlantica/lab_corridor_4x4.glb", Vector3(0.0, 0.0, lz), 0.0, Vector3.ZERO)

	# Ala de Jaulas, Tanques e Prisões/Câmaras de Teste
	_place_static(lab, "Jaula_Alfa", "res://assets/models/kits/usina_atlantica/bio_cage_broken.glb", Vector3(-5.0, 0.0, -4.0), 0.0, Vector3(2.4, 2.4, 2.4))
	_place_static(lab, "Tanque_01", "res://assets/models/kits/usina_atlantica/containment_tank.glb", Vector3(5.0, 0.0, -4.0), 0.0, Vector3(1.3, 2.6, 1.3))
	_place_static(lab, "Tanque_02", "res://assets/models/kits/usina_atlantica/containment_tank.glb", Vector3(5.0, 0.0, -7.5), 0.0, Vector3(1.3, 2.6, 1.3))
	_place_static(lab, "Cela_Prisao_01", "res://assets/models/kits/usina_atlantica/prison_cell_door.glb", Vector3(-4.0, 0.0, 2.0), PI * 0.5, Vector3(2.2, 2.4, 0.2))

	# Setor Alagado (Jacarés Mutantes & Homens-Anfíbios)
	var water_mi: MeshInstance3D = MeshInstance3D.new()
	water_mi.name = "LabFloodedSector"
	var wp: PlaneMesh = PlaneMesh.new()
	wp.size = Vector2(18.0, 14.0)
	water_mi.mesh = wp
	water_mi.position = Vector3(8.0, 0.28, -10.0)
	var wmat: ShaderMaterial = ShaderMaterial.new()
	wmat.shader = load("res://assets/shaders/murky_water.gdshader") as Shader
	water_mi.material_override = wmat
	lab.add_child(water_mi)

	# Computador Antigo CRT (Dossiê Projeto Serra Negra + Fórum UUH)
	_place_static(lab, "RetroComputerCRT", "res://assets/models/kits/usina_atlantica/retro_computer_terminal.glb", Vector3(-1.5, 0.0, -10.0), 0.0, Vector3(1.4, 1.3, 0.8))
	_create_trigger(lab, "ComputerTrigger", Vector3(-1.5, 0.9, -8.8), "[E] Acessar Computador Antigo (Arquivos Serra Negra / Fórum UUH)", func(_a: Node, _p: Dictionary) -> void:
		access_military_computer()
	, Color(0.15, 0.95, 0.35))

	# Cofre Selado (Alvo de Samir Vasconcelos)
	_place_static(lab, "ArmoredVaultSafe", "res://assets/models/kits/usina_atlantica/armored_vault_safe.glb", Vector3(2.8, 0.0, -11.5), 0.0, Vector3(1.8, 2.3, 1.5))
	_create_trigger(lab, "VaultTrigger", Vector3(2.8, 0.9, -10.0), "[E] Abrir Cofre Subterrâneo Selado", func(_a: Node, _p: Dictionary) -> void:
		open_secret_vault()
	, Color(0.95, 0.72, 0.22))

	# Elevador de volta e Extração Final
	_create_trigger(lab, "ElevatorUpTrigger", Vector3(0.0, 0.9, 8.0), "[E] Subir no Elevador de Carga -> Superfície", func(_a: Node, _p: Dictionary) -> void:
		use_cargo_elevator(false)
	, Color(0.15, 0.88, 0.85))

	_create_trigger(lab, "ExtractionPoint", Vector3(-8.0, 0.9, -12.0), "[E] Extração de Emergência para Cidade Segura (Z01)", func(_a: Node, _p: Dictionary) -> void:
		ZoneRouter.change_zone("res://scenes/world/hub/Z01_CidadeTapera.tscn")
	, Color(0.95, 0.25, 0.25))


func use_cargo_elevator(go_down: bool) -> void:
	if player_node == null:
		return
	if go_down:
		player_node.global_position = Vector3(0.0, BIO_LAB_Y + 0.35, 6.0)
	else:
		player_node.global_position = Vector3(0.0, _surface_y + 0.35, -0.5)


func access_military_computer() -> void:
	_files_hacked = true
	SaveSystem.unlock_clue("clue_usina_serra_negra")
	SaveSystem.unlock_trophy("trophy_usina_serra_negra", 2000)
	SaveSystem.add_forum_post("UUH Arquivo", "VAZAMENTO: Projeto Serra Negra (1969-1986)", "Arquivos da Usina Atlântica publicados no fórum UUH!")
	_notify("ARQUIVOS BAIXADOS! Troféu 'Arquivos da Usina Atlântica' desbloqueado (+R$ 2.000 base)!")


func open_secret_vault() -> bool:
	if _vault_opened:
		return true
	_vault_opened = true
	SaveSystem.add_item("relic_usina_dossier", 1)
	SaveSystem.add_money(500)
	_notify("Cofre Subterrâneo aberto! Você coletou 'relic_usina_dossier' (valioso no contrato do Fórum UUH) e R$ 500!")
	return true


func _spawn_bestiary_and_allies() -> void:
	var ta_ps: PackedScene = load("res://scenes/npcs/ThreatActorBase.tscn") as PackedScene
	if ta_ps != null:
		var specs: Array[Dictionary] = [
			{"name": "VigiaMilitar_Nv9", "type": "vigia_militar_nv9", "model": "res://assets/models/characters/npc_guarda.fbx", "pos": Vector3(6.5, _surface_y + 0.1, 2.0), "mil": true, "flare": false, "stun": false, "blood": false, "dmg": 0.0},
			{"name": "Onca_Mata", "type": "onca_jaguar", "model": "res://assets/models/characters/fauna_onca.fbx", "pos": Vector3(-14.0, _surface_y + 0.1, -6.0), "mil": false, "flare": true, "stun": false, "blood": true, "dmg": 20.0},
			{"name": "Lobisomem_Alfa", "type": "lobisomem_alfa", "model": "res://assets/models/characters/ent_lobisomem.fbx", "pos": Vector3(-5.0, BIO_LAB_Y + 0.1, -4.0), "mil": false, "flare": false, "stun": true, "blood": true, "dmg": 28.0},
			{"name": "Chupacabra_Lab", "type": "chupacabra", "model": "res://assets/models/characters/ent_chupacabra.fbx", "pos": Vector3(3.5, BIO_LAB_Y + 0.1, -2.0), "mil": false, "flare": true, "stun": false, "blood": false, "dmg": 16.0},
			{"name": "Jacare_Mutante", "type": "jacare_mutante", "model": "res://assets/models/characters/fauna_jacare_mutante.fbx", "pos": Vector3(8.0, BIO_LAB_Y + 0.1, -9.0), "mil": false, "flare": false, "stun": false, "blood": true, "dmg": 25.0},
			{"name": "Homem_Anfibio", "type": "homem_anfibio", "model": "res://assets/models/characters/ent_homem_anfibio.fbx", "pos": Vector3(11.0, BIO_LAB_Y + 0.1, -11.0), "mil": false, "flare": false, "stun": true, "blood": false, "dmg": 24.0},
			{"name": "Fantasma_Lab", "type": "telekinetic_ghost", "model": "res://assets/models/characters/ent_fantasma.fbx", "pos": Vector3(-2.0, BIO_LAB_Y + 0.1, 1.0), "mil": false, "flare": false, "stun": true, "blood": false, "dmg": 15.0},
		]
		for sp: Dictionary in specs:
			var act: ThreatActorBase = ta_ps.instantiate() as ThreatActorBase
			act.name = String(sp["name"])
			act.threat_type = String(sp["type"])
			act.model_path = String(sp["model"])
			act.position = sp["pos"] as Vector3
			act.is_military_guard = bool(sp["mil"])
			act.fears_flare = bool(sp["flare"])
			act.stunned_by_flash = bool(sp["stun"])
			act.hunts_blood_and_sound = bool(sp["blood"])
			act.attack_damage = float(sp["dmg"])
			add_child(act)

	# Encontro Cooperativo Aliado UUH no corredor do subsolo
	var ally_ps: PackedScene = load("res://scenes/npcs/UUCAllyNPC.tscn") as PackedScene
	if ally_ps != null:
		var ally: UUCAllyNPC = ally_ps.instantiate() as UUCAllyNPC
		ally.name = "UUCAllyNPC"
		ally.position = Vector3(-2.2, BIO_LAB_Y + 0.1, 4.5)
		ally.ally_assisted.connect(func(aid: String, gift: String, tip: String) -> void:
			_notify("%s ajudou você (%s): %s" % [aid, gift if gift != "" else "Dica", tip])
		)
		add_child(ally)


func _place_static(parent: Node3D, bname: String, path: String, pos: Vector3, rot_y: float, col_size: Vector3) -> void:
	var holder: StaticBody3D = StaticBody3D.new()
	holder.name = bname
	holder.position = pos
	holder.rotation.y = rot_y
	if ResourceLoader.exists(path):
		holder.add_child((load(path) as PackedScene).instantiate())
	if col_size != Vector3.ZERO:
		_add_col_box(holder, Vector3(0.0, col_size.y * 0.5, 0.0), col_size)
	parent.add_child(holder)


func _add_col_box(sb: StaticBody3D, pos: Vector3, sz: Vector3) -> void:
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bx: BoxShape3D = BoxShape3D.new()
	bx.size = sz
	cs.shape = bx
	cs.position = pos
	sb.add_child(cs)


func _create_trigger(parent: Node3D, tname: String, pos: Vector3, prompt: String, cb: Callable, col_l: Color) -> void:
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
	ol.light_color = col_l
	ol.light_energy = 1.6
	ol.omni_range = 6.0
	trig.add_child(ol)
	parent.add_child(trig)


func _spawn_player_and_ui() -> void:
	player_node = (load("res://scenes/player/Player.tscn") as PackedScene).instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(0.0, _surface_y + 0.3, 8.0)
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

`res://scenes/world/zones/Z05_UsinaAtlantica.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/world/zones/Z05_UsinaAtlantica.gd" id="1_z05"]

[node name="Z05_UsinaAtlantica" type="Node3D"]
script = ExtResource("1_z05")
```

> **Checkpoint `08.2` & `08.3`:** Marque `08.2` e `08.3` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `08.4` — PORTÃO A (GUT), PORTÃO B (`Z05`) & COMMIT

### Passo 3.1: Criar `res://tests/integration/test_sprint08_z05_usina_bestiary.gd`
```gdscript
extends GutTest
## Portão A — Sprint 08: Valida Z05 Usina Atlântica, ThreatDirector (Lua Cheia Dimitri), Bestiário e Aliados UUH.

var _z05: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var dimitri: CharacterProfile = load("res://data/characters/dimitri_guerra.tres") as CharacterProfile
	SaveSystem.start_new_game(dimitri)
	SaveSystem.add_money(30000)
	TimeCycleManager.force_full_moon = true
	TimeCycleManager.current_period = TimeCycleManager.Period.NOITE

	var ps: PackedScene = load("res://scenes/world/zones/Z05_UsinaAtlantica.tscn") as PackedScene
	_z05 = ps.instantiate() as Node3D
	add_child_autofree(_z05)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_threat_director_dimitri_full_moon_and_usina_objectives() -> void:
	var threats: Array[String] = ThreatDirector.evaluate_zone_threats("Z05_UsinaAtlantica")
	assert_true(threats.has("lobisomem_alfa"))
	assert_true(threats.has("jacare_mutante"))
	assert_true(threats.has("homem_anfibio"))
	assert_true(threats.has("dimitri_curse_surge"), "Lua Cheia + Dimitri deve ativar surto da maldição")

	var player: Player = _z05.get_node_or_null("Player") as Player
	var surf_y: float = player.global_position.y
	_z05.use_cargo_elevator(true)
	assert_lt(player.global_position.y, surf_y - 8.0, "Elevador de carga deve descer para o subsolo Bio-Lab")

	_z05.access_military_computer()
	assert_true(SaveSystem.unlocked_trophies.has("trophy_usina_serra_negra"))
	assert_true(_z05.open_secret_vault())
	assert_true(SaveSystem.has_item("relic_usina_dossier"))


func test_bestiary_fsm_priority_and_uuh_ally_never_clones_player() -> void:
	var player: Player = _z05.get_node_or_null("Player") as Player
	var chupa: ThreatActorBase = _z05.find_child("Chupacabra_Lab", true, false) as ThreatActorBase
	var lobo: ThreatActorBase = _z05.find_child("Lobisomem_Alfa", true, false) as ThreatActorBase
	var ghost: ThreatActorBase = _z05.find_child("Fantasma_Lab", true, false) as ThreatActorBase
	var ally: UUCAllyNPC = _z05.find_child("UUCAllyNPC", true, false) as UUCAllyNPC

	assert_ne(ally.chosen_ally_id, SaveSystem.active_character_id, "Aliado UUH nunca deve clonar o personagem ativo!")

	# Chupacabra foge de flare; reação secundária não sobrescreve FLEE (Anti-PATCH-004)
	SaveSystem.add_item("flare", 1)
	player.global_position = chupa.global_position + Vector3(3.0, 0.0, 0.0)
	assert_true(player.ignite_flare())
	assert_eq(chupa.current_state, ThreatActorBase.ThreatState.FLEE)

	# Lobisomem caça cheiro de sangue
	EventBus.emit_signal(&"blood_trail_dropped", player.global_position)
	assert_eq(lobo.current_state, ThreatActorBase.ThreatState.CHASE)

	# Fantasma fica atordoado com flash da câmera
	player.global_position = ghost.global_position + Vector3(3.0, 0.0, 0.0)
	player.set_first_person_mode(true)
	player.take_photograph()
	assert_eq(ghost.current_state, ThreatActorBase.ThreatState.STUNNED)
```

### Passo 3.2: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd`):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z05_UsinaAtlantica.tscn
   ```
   *(Confirme `[AUDIT PASS]` e inspecione os screenshots: fachada da Hidrelétrica cercada pela Mata Atlântica sombria, turbinas, Vigia Militar, Onça e Dimitri caminhando animado.)*
3. **Atualize `STATUS.MD`:** Marque `08.4` como `[x]`, avance para `Sprint 09 — 09.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-08): Z05 Usina Atlantica Sci-Fi, ThreatDirector, Bestiario completo e Aliados UUH"
   git tag -a "v1.08.0" -m "Sprint 08 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e apresente o relatório ao Mestre Éder.

---

## ADENDO LOTE C — USINA EM 3 ESTRATOS, PORTÃO DOS ESPECIAIS, POIS DE TRILHA E SPAWN TABLES (`C08.x`)

> Fontes: `TRILHAS.MD` TR-02/03/04/05/06/10/12/14/19/21/24/27/30 e matriz §4; mapa JSON (Usina X 65..89, Y 65..84; estratos −1…−12, −13…−28, −29…−42). Aplicar depois de `08.4`, sem renumerar.

### `C08.1` — Reestruturar o subsolo único nos 3 estratos (elevadores como portões)
O subsolo atual (`Y = −14`) vira **3 andares de cena no mesmo `.tscn`** (Y = −6 / −16 / −30 aproximações visuais — a profundidade canônica é lógica, do mapa), ligados por **elevador de carga** (nó existente) com 3 botões. O botão de cada estrato é um `InteractableTrigger` com portão:
```gdscript
## Portao de estrato da Usina (GDD 6.1/TRILHAS 5.3) — adicionar ao script da cena Z05.
func can_access_stratum(stratum: int) -> bool:
	# 1 = Tecnicos (-1..-12): livre. 2 = Militares/Cientificos (-13..-28): livre na prudencia do jogador.
	# 3 = Profundos (-29..-42): somente apos os 3 especiais liberados (excecao unica a regra "qualquer personagem").
	if stratum < 3:
		return true
	var save: Node = get_node_or_null("/root/SaveSystem")
	if save == null:
		return false
	var unlocked: Array = save.get("unlocked_specials") as Array
	return unlocked.has("sylvie_lenoir") and unlocked.has("samir_vasconcelos") and unlocked.has("kitsune_999")
```
Sem os 3 especiais, o botão do 3º estrato mostra o texto de lore (“selos militares — patrulha de contenção”) e não se move. Os **passos principais** de TR-02/TR-03 terminam nos estratos 1–2; só o fecho de TR-04 (alcovas do Karim) e recompensas raras moram no 3º.

### `C08.2` — POIs por estrato (nós novos sobre os módulos existentes)
* **Superfície (Z 0):** Barragem/Represa com o sítio do **Acampamento da Represa** (TR-18: barraca rasgada + lanterna na água rasa); **Cabana/Posto Sul (58,73)** e **Bunker da Encosta SE (63,81)** com o livro-caixa (`TR03-04`) e o atalho de drenagem; **Torre de Vigia** com cabine (TR-19: mesa posta, livro de turno, rádio, escotilha + alavanca — a alavanca destrava o atalho vertical permanente).
* **Estrato 1 — Técnicos & Hidráulicos (−1…−12):** Casa de Força com o **escritório do quadro quase idêntico** (`inspect_compare` com a foto de TR02-01 → `TR02-07`; arquivo morto com o inventário `TR02-06`); **Sala das Bombas** (válvula de TR-03 Sub5 + `TR03-06`); **diagrama adulterado** (`TR03-07`) e **registro da Ouroboros** (`TR03-08`) no arquivo técnico; tanques alagados com amostras rompidas (TR-05 Passo 4, selo `TR05-04`).
* **Estrato 2 — Militares & Científicos (−13…−28):** celas e câmara de contenção com a **ficha de espécime** (`TR06-05`) e o selo quebrado (`TR06-06`); parede com o **nome do Prisioneiro** (`TR14-03`, fecho de TR-14); **Enfermaria Vazia** completa (TR-30): quadro de leitos, prontuários expostos (Sub1), sala de amostras com o **frasco sem rótulo** (`TR30-03`), **ala de maternidade** degradada (Sub3, documento — sem corpo), **túnel de serviço** de enfermaria até os labs (`TR30-04`) e a **ala selada** com o prontuário-chave (`TR30-02`); **darkroom** (TR-21) com latas de negativos e a cuba química.
* **Estrato 3 — Profundos & Selados (−29…−42):** alcovas do **Karim mutante** (boss sazonal: dormante salvo em Lua Cheia **e** noite profunda; com `tr04_sample_inventory` lido, o jogador o reconhece antes do encontro — nunca trava por isso), o **registro profundo nr013** (`TR04-07`) e as câmaras de contenção com os mutantes não classificados da matriz §4.

### `C08.3` — `ThreatDirector`: spawn tables por estrato/território (matriz §4 em dados)
Adicionar ao `ThreatDirector.gd` do Passo 1.1 uma tabela única consumida por todas as zonas (o Sprint-07 liga os arquétipos; aqui só mudam os pesos):
```gdscript
## Pesos por territorio (TRILHAS §4): 0=ausente, 1=raro, 2=ocasional, 3=frequente, 4=dominante.
const SPAWN_WEIGHTS: Dictionary = {
	"cidade_superficie": {"ghost": 1, "beast": 0, "chupa_lobo": 0, "mutant_aqua": 0, "mutant_other": 0, "vampire": 1, "faction": 3, "serial": 1},
	"cemiterio": {"ghost": 4, "beast": 2, "chupa_lobo": 1, "mutant_aqua": 0, "mutant_other": 0, "vampire": 1, "faction": 2, "serial": 1},
	"ramal": {"ghost": 3, "beast": 3, "chupa_lobo": 3, "mutant_aqua": 2, "mutant_other": 1, "vampire": 1, "faction": 4, "serial": 2},
	"mata": {"ghost": 2, "beast": 4, "chupa_lobo": 3, "mutant_aqua": 2, "mutant_other": 1, "vampire": 0, "faction": 2, "serial": 1},
	"catacumbas": {"ghost": 4, "beast": 0, "chupa_lobo": 0, "mutant_aqua": 3, "mutant_other": 3, "vampire": 3, "faction": 2, "serial": 1},
	"usina_estrato1": {"ghost": 2, "beast": 0, "chupa_lobo": 1, "mutant_aqua": 4, "mutant_other": 2, "vampire": 1, "faction": 4, "serial": 1},
	"usina_estrato2": {"ghost": 2, "beast": 0, "chupa_lobo": 0, "mutant_aqua": 2, "mutant_other": 4, "vampire": 1, "faction": 4, "serial": 1},
	"usina_estrato3": {"ghost": 2, "beast": 0, "chupa_lobo": 0, "mutant_aqua": 3, "mutant_other": 4, "vampire": 1, "faction": 3, "serial": 1},
	"esgotos": {"ghost": 1, "beast": 0, "chupa_lobo": 0, "mutant_aqua": 2, "mutant_other": 1, "vampire": 0, "faction": 1, "serial": 1},
}
```
Regras de liga junto: pesos alimentam o sorteio do `ThreatDirector` por zona/turno/lua já existente; **lobisomem** só sai com peso>0 **e** Lua Cheia; **vampiros** só com peso>0 **e** estrato/banda profundas; o Serial Killer **não** tem peso por território — seu gatilho é o sorteio homogêneo da §4.1 de `TRILHAS.MD` (item postado, meia-noite sozinho, ficha alta), aplicado por cima da tabela.

### `C08.4` — Testes do adendo
*Portão A (`tests/integration/test_sprint08_lotec.gd`):* `can_access_stratum(1/2)` sempre true; `(3)` false sem os 3 especiais e true com os 3; `inspect_compare` do quadro emite `tr02_painting_compare` só com `TR02-01` fotografado antes; Karim dormante fora das condições e ativo em Lua Cheia+noite; spawn table nega lobisomem fora de Lua Cheia e vampiro fora dos estratos profundos (dentro dos pesos).
*Portão B:* screenshots novos `usina_estrato1_escritorio`, `usina_enfermaria`, `usina_alcovas_karim`, `torre_vigia_cabine` no audit de Z05 (manter proibição 9 e FPS ≥45).