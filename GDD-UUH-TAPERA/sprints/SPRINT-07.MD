# SPRINT-07.MD — `Z04_Catacumbas`: Galerias Fluviais, Túneis Procedurais & Cripta do Vampiro

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`07.1` $\rightarrow$ `07.2` $\rightarrow$ `07.3` $\rightarrow$ `07.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente os scripts prontos abaixo. Não enfraqueça asserts e valide Portão A + Portão B.

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Gerador Procedural & Perigos Subterrâneos:**
  * `scenes/world/generator/DungeonGraphGenerator.gd` (grafo conexo determinístico por *seed* usando peças `4m x 4m`)
  * `scripts/ToxicGasZone.gd` (consumo de filtro da máscara / tosse sonora)
  * `scripts/CryptChamber.gd` (criptas escalonadas em profundidade 1, 2 e 3)
* **Cena da Zona 04:**
  * `scenes/world/zones/Z04_Catacumbas.gd` & `Z04_Catacumbas.tscn`
* **Testes:**
  * `tests/integration/test_sprint07_z04_catacumbas.gd` (Portão A)

---

## 1. SUB-TAREFA `07.1` — `DungeonGraphGenerator.gd` (GRAFO CONEXO MODULAR)

Crie `res://scenes/world/generator/DungeonGraphGenerator.gd`. Ele gera um caminho principal garantido entre `(0, 0)` e `(grid_w - 1, grid_h - 1)` mais ramificações de criptas/salas, instanciando túneis `4m x 4m` com colisão física real e validação BFS:

```gdscript
class_name DungeonGraphGenerator
extends Node3D
## Gerador procedural em grafo determinístico (grid 4x4m) com conectividade garantida via BFS.

@export var grid_width: int = 5
@export var grid_height: int = 5
@export var cell_size: float = 4.0
@export var world_seed: int = 1986

var active_cells: Dictionary = {} # Vector2i -> String ("corridor", "gas", "crypt")
var start_cell: Vector2i = Vector2i(0, 0)
var end_cell: Vector2i = Vector2i(4, 4)


func generate_layout(seed_override: int = -1) -> Dictionary:
	if seed_override >= 0:
		world_seed = seed_override
	active_cells.clear()
	end_cell = Vector2i(grid_width - 1, grid_height - 1)

	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = world_seed

	# 1. Caminho garantido da Entrada (0,0) até a Saída (W-1, H-1)
	var curr: Vector2i = start_cell
	active_cells[curr] = "corridor"
	while curr != end_cell:
		if curr.x < end_cell.x and (curr.y == end_cell.y or rng.randf() < 0.55):
			curr.x += 1
		elif curr.y < end_cell.y:
			curr.y += 1
		active_cells[curr] = "corridor"

	# 2. Ramificações laterais para nichos de catacumba e bolsões de gás
	var base_keys: Array = active_cells.keys().duplicate()
	for cell_var: Variant in base_keys:
		var cell: Vector2i = cell_var as Vector2i
		if cell == start_cell or cell == end_cell:
			continue
		if rng.randf() < 0.45:
			var dirs: Array[Vector2i] = [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]
			var d: Vector2i = dirs[rng.randi_range(0, dirs.size() - 1)]
			var branch: Vector2i = cell + d
			if branch.x >= 0 and branch.x < grid_width and branch.y >= 0 and branch.y < grid_height:
				if not active_cells.has(branch):
					active_cells[branch] = "crypt" if rng.randf() < 0.5 else "gas"

	return active_cells


func is_path_connected() -> bool:
	if not active_cells.has(start_cell) or not active_cells.has(end_cell):
		return false
	var visited: Dictionary = {start_cell: true}
	var queue: Array[Vector2i] = [start_cell]
	while not queue.is_empty():
		var c: Vector2i = queue.pop_front()
		if c == end_cell:
			return true
		for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var nb: Vector2i = c + d
			if active_cells.has(nb) and not visited.has(nb):
				visited[nb] = true
				queue.append(nb)
	return false


func build_geometry(tunnel_glb: String, niche_glb: String) -> void:
	for c: Node in get_children():
		c.queue_free()

	var tunnel_ps: PackedScene = load(tunnel_glb) as PackedScene
	var niche_ps: PackedScene = load(niche_glb) as PackedScene
	var col_body: StaticBody3D = StaticBody3D.new()
	col_body.name = "ProceduralTunnelCollision"
	add_child(col_body)

	for cell_var: Variant in active_cells.keys():
		var cell: Vector2i = cell_var as Vector2i
		var ctype: String = String(active_cells[cell])
		var center: Vector3 = Vector3(float(cell.x) * cell_size, 0.0, float(cell.y) * cell_size)

		if tunnel_ps != null:
			var t_inst: Node3D = tunnel_ps.instantiate() as Node3D
			t_inst.position = center
			add_child(t_inst)

		# Piso e Teto sólidos por célula
		_add_box_col(col_body, center + Vector3(0.0, -0.15, 0.0), Vector3(cell_size, 0.3, cell_size))
		_add_box_col(col_body, center + Vector3(0.0, 3.55, 0.0), Vector3(cell_size, 0.3, cell_size))

		# Paredes fechando lados sem vizinho conectado (deixando aberturas na Entrada/Saída)
		var dirs_rot: Array[Array] = [
			[Vector2i(0, -1), Vector3(0.0, 1.75, -1.9), Vector3(cell_size, 3.5, 0.25), 0.0],
			[Vector2i(0, 1),  Vector3(0.0, 1.75, 1.9),  Vector3(cell_size, 3.5, 0.25), PI],
			[Vector2i(-1, 0), Vector3(-1.9, 1.75, 0.0), Vector3(0.25, 3.5, cell_size), PI * 0.5],
			[Vector2i(1, 0),  Vector3(1.9, 1.75, 0.0),  Vector3(0.25, 3.5, cell_size), -PI * 0.5],
		]
		for entry: Array in dirs_rot:
			var dir: Vector2i = entry[0] as Vector2i
			var nb: Vector2i = cell + dir
			var is_portal: bool = (cell == start_cell and dir == Vector2i(-1, 0)) or (cell == end_cell and dir == Vector2i(1, 0))
			if not active_cells.has(nb) and not is_portal:
				_add_box_col(col_body, center + (entry[1] as Vector3), entry[2] as Vector3)
				if ctype == "crypt" and niche_ps != null:
					var n_inst: Node3D = niche_ps.instantiate() as Node3D
					n_inst.position = center
					n_inst.rotation.y = float(entry[3])
					add_child(n_inst)

		if ctype == "gas":
			var gas: ToxicGasZone = ToxicGasZone.new()
			gas.position = center + Vector3(0.0, 1.2, 0.0)
			add_child(gas)


func _add_box_col(sb: StaticBody3D, pos: Vector3, sz: Vector3) -> void:
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bx: BoxShape3D = BoxShape3D.new()
	bx.size = sz
	cs.shape = bx
	cs.position = pos
	sb.add_child(cs)
```

> **Checkpoint `07.1`:** Atualize `STATUS.MD` marcando `07.1` como `[x]`.

---

## 2. SUB-TAREFA `07.2` — `ToxicGasZone.gd` & `CryptChamber.gd` (PROFUNDIDADE 1–3)

### Passo 2.1: Criar `res://scripts/ToxicGasZone.gd`
```gdscript
class_name ToxicGasZone
extends Area3D
## Bolsão de mofo/gás subterrâneo: consome filtro com máscara ou dispara tosse sonora sem máscara.

@export var radius: float = 2.0


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = radius
	cs.shape = sph
	add_child(cs)

	# Névoa visual esverdeada de gás tóxico
	var light: OmniLight3D = OmniLight3D.new()
	light.light_color = Color(0.28, 0.85, 0.35)
	light.light_energy = 1.1
	light.omni_range = radius * 2.2
	add_child(light)

	body_entered.connect(_on_entered)
	body_exited.connect(_on_exited)


func _on_entered(body: Node3D) -> void:
	if body is Player:
		(body as Player).is_in_toxic_zone = true


func _on_exited(body: Node3D) -> void:
	if body is Player:
		(body as Player).is_in_toxic_zone = false
```

### Passo 2.2: Criar `res://scripts/CryptChamber.gd`
Controla a escalada por profundidade das Catacumbas (`depth_level = 1, 2, 3`):
* **Nível 1 (Raso):** Registro dos operários emparedados (`clue_catacomb_workers`).
* **Nível 2 (Médio — Telecinético):** Apaga lanterna do jogador + arremessa `RigidBody3D` próximo com `sleeping = false` (`PATCH-004`).
* **Nível 3 (Fundo — Cripta do Vampiro Colonial):** Desperta `ent_vampiro_colonial.glb` e libera pista final para `Z05_UsinaAtlantica`!

```gdscript
class_name CryptChamber
extends Node3D
## Cripta das Catacumbas: quanto maior a profundidade (1..3), maior o horror liberado ao abrir/investigar.

signal crypt_opened(depth_level: int, message: String)
signal vampire_awakened(vampire_node: Node3D)

@export_range(1, 3) var depth_level: int = 1
@export var crypt_title: String = "Nicho dos Operários (1985)"

var is_opened: bool = false
var thrown_prop: RigidBody3D = null
var _vampire_node: Node3D = null


func _ready() -> void:
	_build_chamber_props()
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = "CryptTrigger"
	trig.position = Vector3(0.0, 0.9, 1.4)
	trig.prompt_text = "[E] Abrir / Examinar %s (Profundidade %d)" % [crypt_title, depth_level]
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.4
	cs.shape = sph
	trig.add_child(cs)
	trig.triggered.connect(func(actor: Node, _p: Dictionary) -> void: open_crypt(actor as Player))
	add_child(trig)


func _build_chamber_props() -> void:
	if depth_level == 2:
		# Pedra / Urna física arremessável por telecinese (com CollisionShape3D para física real!)
		thrown_prop = RigidBody3D.new()
		thrown_prop.name = "TelekineticStone"
		thrown_prop.position = Vector3(1.2, 0.8, -0.5)
		var mi: MeshInstance3D = MeshInstance3D.new()
		var bx: BoxMesh = BoxMesh.new()
		bx.size = Vector3(0.45, 0.45, 0.45)
		mi.mesh = bx
		thrown_prop.add_child(mi)
		var rcol: CollisionShape3D = CollisionShape3D.new()
		var rbx: BoxShape3D = BoxShape3D.new()
		rbx.size = Vector3(0.45, 0.45, 0.45)
		rcol.shape = rbx
		thrown_prop.add_child(rcol)
		add_child(thrown_prop)
	elif depth_level == 3:
		var sarc_path: String = "res://assets/models/kits/galeria_catacumba/vampire_sarcophagus.glb"
		if ResourceLoader.exists(sarc_path):
			add_child((load(sarc_path) as PackedScene).instantiate())


func open_crypt(player: Player = null) -> String:
	if is_opened:
		return "Cripta já aberta."
	is_opened = true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var msg: String = ""

	if depth_level == 1:
		if ss != null:
			ss.call(&"unlock_clue", "clue_catacomb_workers")
		msg = "Cripta Rasa: Placas de operários da ferrovia de 1985. 'Não foram soterrados — foram emparedados por saberem da Usina Atlântica.'"
	elif depth_level == 2:
		if ss != null:
			ss.call(&"unlock_clue", "clue_catacomb_mutants")
		if player != null:
			player.set_flashlight_enabled(false) # Entidade apaga lanterna!
		if thrown_prop != null:
			thrown_prop.sleeping = false
			var dir: Vector3 = (player.global_position - thrown_prop.global_position).normalized() if player != null else Vector3.BACK
			thrown_prop.apply_central_impulse(dir * 7.5 + Vector3(0.0, 2.5, 0.0))
		msg = "Cripta Média: Um calafrio telecinético apagou sua lanterna e arremessou uma lápide!"
	else:
		if ss != null:
			ss.call(&"unlock_clue", "clue_usina_tunnel_open")
		_spawn_colonial_vampire()
		msg = "CRIPTA FUNDA (COLONIAL): O sarcófago rangeu e algo ancestral ergueu-se das sombras! Fotografe o sarcófago ou corra para a Usina Atlântica!"

	crypt_opened.emit(depth_level, msg)
	return msg


func _spawn_colonial_vampire() -> void:
	if _vampire_node != null:
		return
	var v_path: String = "res://assets/models/characters/ent_vampiro_colonial.fbx"
	if not ResourceLoader.exists(v_path):
		return
	_vampire_node = (load(v_path) as PackedScene).instantiate() as Node3D
	_vampire_node.name = "VampiroColonial"
	_vampire_node.position = Vector3(0.0, 0.1, -2.0)
	add_child(_vampire_node)
	var ap: AnimationPlayer = _vampire_node.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		for a: StringName in ap.get_animation_list():
			if String(a).contains("Idle"):
				var anim: Animation = ap.get_animation(a)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
				ap.play(a)
				break
	vampire_awakened.emit(_vampire_node)
```

> **Checkpoint `07.2`:** Marque `07.2` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `07.3` — CENA `Z04_Catacumbas` UNIFICADA

Crie `res://scenes/world/zones/Z04_Catacumbas.gd` & `.tscn` (complexo subterrâneo em `Y = -10.0m` abaixo do terreno `z04_mata_catacumbas` na superfície para zero conflito de colisão):

```gdscript
extends Node3D
## Zona 04: Galerias Fluviais, Túneis Procedurais e Catacumbas (Profundidade 1-3 + Cripta do Vampiro).

const UNDERGROUND_Y: float = -10.0

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var dungeon_gen: DungeonGraphGenerator = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null

var water_mesh: MeshInstance3D = null
var water_area: Area3D = null
var valves_turned: int = 0
var is_drained: bool = false


func _ready() -> void:
	_setup_underground_atmosphere()
	_build_surface_mata()
	_build_fluvial_and_catacomb_complex()
	_spawn_player_and_ui()


func _setup_underground_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.01, 0.015, 0.02)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.08, 0.12, 0.14)
	env.ambient_light_energy = 0.22
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.03, 0.06, 0.07)
	env.fog_density = 0.042

	var we: WorldEnvironment = WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	add_child(we)

	var rim: DirectionalLight3D = DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-55.0, 15.0, 0.0)
	rim.light_color = Color(0.32, 0.45, 0.55)
	rim.light_energy = 0.35
	add_child(rim)


func _build_surface_mata() -> void:
	# Terreno e Mata Atlântica acima (Y ~ +6m) preservando o túnel subterrâneo livre em Y = -10m
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z04_mata_catacumbas"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z04_mata_catacumbas_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)


func _build_fluvial_and_catacomb_complex() -> void:
	var sub_root: Node3D = Node3D.new()
	sub_root.name = "SubterraneanComplex"
	sub_root.position = Vector3(0.0, UNDERGROUND_Y, 0.0)
	add_child(sub_root)

	# 1. Galeria Fluvial (Entrada de Z03 em X=-16 -> X=0)
	var chan_ps: PackedScene = load("res://assets/models/kits/galeria_catacumba/fluvial_channel_4x4.glb") as PackedScene
	var fluvial_col: StaticBody3D = StaticBody3D.new()
	fluvial_col.name = "FluvialCollision"
	sub_root.add_child(fluvial_col)
	for cx: float in [-16.0, -12.0, -8.0, -4.0]:
		if chan_ps != null:
			var ch: Node3D = chan_ps.instantiate() as Node3D
			ch.position = Vector3(cx, 0.0, 0.0)
			ch.rotation.y = PI * 0.5
			sub_root.add_child(ch)
		_add_box_col(fluvial_col, Vector3(cx, -0.55, 0.0), Vector3(4.0, 0.2, 4.0))
		_add_box_col(fluvial_col, Vector3(cx, 1.75, -2.0), Vector3(4.0, 3.5, 0.25))
		_add_box_col(fluvial_col, Vector3(cx, 1.75, 2.0), Vector3(4.0, 3.5, 0.25))

	# Água turva animada (murky_water.gdshader)
	water_mesh = MeshInstance3D.new()
	water_mesh.name = "MurkyWaterPlane"
	var wp: PlaneMesh = PlaneMesh.new()
	wp.size = Vector2(18.0, 3.6)
	water_mesh.mesh = wp
	water_mesh.position = Vector3(-10.0, 0.32, 0.0)
	var wmat: ShaderMaterial = ShaderMaterial.new()
	wmat.shader = load("res://assets/shaders/murky_water.gdshader") as Shader
	water_mesh.material_override = wmat
	sub_root.add_child(water_mesh)

	water_area = Area3D.new()
	water_area.name = "FloodedWaterArea"
	water_area.collision_layer = 8
	water_area.collision_mask = 2
	water_area.position = Vector3(-10.0, 0.4, 0.0)
	var wc: CollisionShape3D = CollisionShape3D.new()
	var wbx: BoxShape3D = BoxShape3D.new()
	wbx.size = Vector3(16.0, 1.2, 3.4)
	wc.shape = wbx
	water_area.add_child(wc)
	water_area.body_entered.connect(func(b: Node3D) -> void:
		if not is_drained and b is Player:
			(b as Player).is_in_water = true
	)
	water_area.body_exited.connect(func(b: Node3D) -> void:
		if b is Player:
			(b as Player).is_in_water = false
	)
	sub_root.add_child(water_area)

	# 2 Válvulas de drenagem na passarela da galeria
	_spawn_valve(sub_root, "Valve_01", Vector3(-14.0, 0.6, -1.3))
	_spawn_valve(sub_root, "Valve_02", Vector3(-6.0, 0.6, 1.3))

	# 2. Labirinto Procedural de Catacumbas & Túneis (X=0..16, Z=0..16)
	dungeon_gen = DungeonGraphGenerator.new()
	dungeon_gen.name = "DungeonGraphGenerator"
	dungeon_gen.position = Vector3(0.0, 0.0, 0.0)
	dungeon_gen.generate_layout(1986)
	dungeon_gen.build_geometry(
		"res://assets/models/kits/galeria_catacumba/tunnel_straight_4x4.glb",
		"res://assets/models/kits/galeria_catacumba/catacomb_niche_wall_4x4.glb"
	)
	sub_root.add_child(dungeon_gen)

	# 3. Criptas Escalonadas (Profundidade 1, 2 e 3: Vampiro Colonial na saída Leste X=20, Z=16)
	var c1: CryptChamber = _spawn_crypt(sub_root, "Crypt_Depth1_Workers", 1, "Nicho dos Operários", Vector3(-2.0, 0.0, 3.0))
	var c2: CryptChamber = _spawn_crypt(sub_root, "Crypt_Depth2_Echo", 2, "Cripta Telecinética", Vector3(8.0, 0.0, 8.0))
	var c3: CryptChamber = _spawn_crypt(sub_root, "Crypt_Depth3_Vampire", 3, "Cripta do Vampiro Colonial", Vector3(20.0, 0.0, 16.0))
	c1.crypt_opened.connect(func(_d: int, m: String) -> void: _notify(m))
	c2.crypt_opened.connect(func(_d: int, m: String) -> void: _notify(m))
	c3.crypt_opened.connect(func(_d: int, m: String) -> void: _notify(m))

	# Alvo Fotográfico do Sarcófago Colonial (Troféu da Clara Lopez!)
	var pt_vamp: PhotoTarget = PhotoTarget.new()
	pt_vamp.target_id = "photo_vampire_crypt"
	pt_vamp.display_title = "Cripta do Vampiro Colonial"
	pt_vamp.unlock_clue_id = "clue_vampire_proven"
	pt_vamp.position = Vector3(0.0, 0.9, 0.0)
	var pvc: CollisionShape3D = CollisionShape3D.new()
	var pvs: SphereShape3D = SphereShape3D.new()
	pvs.radius = 1.4
	pvc.shape = pvs
	pt_vamp.add_child(pvc)
	pt_vamp.photographed.connect(func(_id: String, msg: String) -> void:
		SaveSystem.unlock_trophy("trophy_catacumba_vampiro", 1200)
		_notify(msg + " TROFÉU DESBLOQUEADO: O Sangue da Colonização!")
	)
	c3.add_child(pt_vamp)

	# 4. Saídas: Volta Z03 (Oeste) e Avança para Usina Atlântica Z05 (Leste após cripta)
	_create_exit(sub_root, "ExitToEstacao", Vector3(-17.5, 0.8, 0.0), "[E] Voltar à Velha Estação de Trem (Z03)", "res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn", Color(0.20, 0.85, 0.85))
	_create_exit(sub_root, "ExitToUsina", Vector3(23.0, 0.8, 16.0), "[E] Túnel Profundo -> Usina Atlântica (Z05)", "res://scenes/world/zones/Z05_UsinaAtlantica.tscn", Color(0.95, 0.18, 0.25))


func _spawn_valve(parent: Node3D, vname: String, pos: Vector3) -> void:
	var holder: Node3D = Node3D.new()
	holder.name = vname
	holder.position = pos
	var vp: PackedScene = load("res://assets/models/kits/galeria_catacumba/valve_pillar.glb") as PackedScene
	if vp != null:
		holder.add_child(vp.instantiate())
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.prompt_text = "[E] Girar Válvula de Drenagem"
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.0
	cs.shape = sph
	trig.add_child(cs)
	var turned: bool = false
	trig.triggered.connect(func(_a: Node, _p: Dictionary) -> void:
		if not turned:
			turned = true
			turn_drain_valve()
	)
	holder.add_child(trig)
	parent.add_child(holder)


func turn_drain_valve() -> void:
	if is_drained:
		return
	valves_turned += 1
	if valves_turned >= 2:
		is_drained = true
		if water_mesh != null:
			water_mesh.position.y = -0.35
		if player_node != null:
			player_node.is_in_water = false
		_notify("Galerias fluviais drenadas! A água baixou e você caminha normalmente.")
	else:
		_notify("Válvula girada (%d/2). Procure a segunda válvula para drenar a galeria." % valves_turned)


func _spawn_crypt(parent: Node3D, cname: String, depth: int, title: String, pos: Vector3) -> CryptChamber:
	var cc: CryptChamber = CryptChamber.new()
	cc.name = cname
	cc.depth_level = depth
	cc.crypt_title = title
	cc.position = pos
	parent.add_child(cc)
	return cc


func _create_exit(parent: Node3D, ename: String, pos: Vector3, prompt: String, path: String, col_l: Color) -> void:
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = ename
	trig.position = pos
	trig.prompt_text = prompt
	var cs: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.4
	cs.shape = sph
	trig.add_child(cs)
	trig.triggered.connect(func(_a: Node, _p: Dictionary) -> void:
		if ResourceLoader.exists(path):
			ZoneRouter.change_zone(path)
		else:
			_notify("Usina Atlântica (Z05) será construída na Sprint 08!")
	)
	var ol: OmniLight3D = OmniLight3D.new()
	ol.light_color = col_l
	ol.light_energy = 1.6
	ol.omni_range = 6.0
	trig.add_child(ol)
	parent.add_child(trig)


func _add_box_col(sb: StaticBody3D, pos: Vector3, sz: Vector3) -> void:
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bx: BoxShape3D = BoxShape3D.new()
	bx.size = sz
	cs.shape = bx
	cs.position = pos
	sb.add_child(cs)


func _spawn_player_and_ui() -> void:
	player_node = (load("res://scenes/player/Player.tscn") as PackedScene).instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(-14.5, UNDERGROUND_Y + 0.65, 0.0)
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

`res://scenes/world/zones/Z04_Catacumbas.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/world/zones/Z04_Catacumbas.gd" id="1_z04"]

[node name="Z04_Catacumbas" type="Node3D"]
script = ExtResource("1_z04")
```

> **Checkpoint `07.3`:** Marque `07.3` como `[x]` em `STATUS.MD`.

---

## 4. SUB-TAREFA `07.4` — PORTÃO A (GUT), PORTÃO B (`Z04`) & COMMIT

### Passo 4.1: Criar `res://tests/integration/test_sprint07_z04_catacumbas.gd`
```gdscript
extends GutTest
## Portão A — Sprint 07: Valida DungeonGraphGenerator BFS, drenagem, gás/máscara e Criptas 1-3 + Vampiro.

var _z04: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)

	var ps: PackedScene = load("res://scenes/world/zones/Z04_Catacumbas.tscn") as PackedScene
	_z04 = ps.instantiate() as Node3D
	add_child_autofree(_z04)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_dungeon_graph_generator_bfs_always_connected() -> void:
	var gen: DungeonGraphGenerator = _z04.find_child("DungeonGraphGenerator", true, false) as DungeonGraphGenerator
	assert_not_null(gen)
	for s: int in [1986, 42, 777, 999, 2026]:
		var t0: int = Time.get_ticks_msec()
		gen.generate_layout(s)
		var elapsed: int = Time.get_ticks_msec() - t0
		assert_true(gen.is_path_connected(), "Grafo procedural deve ser conexo na seed %d" % s)
		assert_lt(elapsed, 250, "Geração deve levar menos de 250ms")


func test_fluvial_drainage_toxic_gas_and_crypt_depth_progression() -> void:
	var player: Player = _z04.get_node_or_null("Player") as Player

	# Drenagem pelas 2 válvulas
	assert_false(_z04.is_drained)
	_z04.turn_drain_valve()
	assert_false(_z04.is_drained)
	_z04.turn_drain_valve()
	assert_true(_z04.is_drained)

	# Gás tóxico com máscara consome filtro; sem máscara provoca tosse
	var gas: ToxicGasZone = ToxicGasZone.new()
	_z04.add_child(gas)
	gas._on_entered(player)
	assert_true(player.is_in_toxic_zone)
	player.has_mask_equipped = true
	var f_before: float = player.mask_filter_seconds
	for _i: int in range(5):
		await get_tree().physics_frame
	assert_lt(player.mask_filter_seconds, f_before, "Máscara deve consumir filtro no gás")
	gas._on_exited(player)

	# Criptas Nível 1 -> Nível 2 (telecinese) -> Nível 3 (Vampiro + Troféu Clara)
	var c1: CryptChamber = _z04.find_child("Crypt_Depth1_Workers", true, false) as CryptChamber
	var c2: CryptChamber = _z04.find_child("Crypt_Depth2_Echo", true, false) as CryptChamber
	var c3: CryptChamber = _z04.find_child("Crypt_Depth3_Vampire", true, false) as CryptChamber

	c1.open_crypt(player)
	assert_true(SaveSystem.unlocked_clues.has("clue_catacomb_workers"))

	player.set_flashlight_enabled(true)
	c2.open_crypt(player)
	await get_tree().physics_frame
	assert_false(player.is_flashlight_on, "Cripta média deve apagar lanterna do jogador")
	assert_gt(c2.thrown_prop.linear_velocity.length(), 0.2, "Lápide RigidBody3D deve se mover após physics_frame (PATCH-004)")

	c3.open_crypt(player)
	assert_not_null(c3.find_child("VampiroColonial", true, false), "Vampiro Colonial deve despertar na cripta funda")

	player.set_first_person_mode(true)
	player.global_position = c3.global_position + Vector3(0.0, 0.2, 2.5)
	player.camera.look_at(c3.global_position + Vector3(0.0, 0.9, 0.0), Vector3.UP)
	assert_true(player.take_photograph().has("photo_vampire_crypt"))
	assert_true(SaveSystem.unlocked_trophies.has("trophy_catacumba_vampiro"))
```

### Passo 4.2: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd`):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/zones/Z04_Catacumbas.tscn
   ```
   *(Confirme `[AUDIT PASS]` e inspecione os screenshots: canal fluvial com água turva, túneis nervurados do `DungeonGraphGenerator` e lanterna cortando a escuridão.)*
3. **Atualize `STATUS.MD`:** Marque `07.4` como `[x]`, avance para `Sprint 08 — 08.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-07): Z04 Catacumbas, DungeonGraphGenerator, drenagem, gas e Cripta do Vampiro"
   git tag -a "v1.07.0" -m "Sprint 07 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e apresente o relatório ao Mestre Éder.

---

## ADENDO LOTE C — ESTRATOS, FANTASMAS-ARQUÉTIPO, POIS DE SUPERFÍCIE E TRILHAS PROFUNDAS (`C07.x`)

> Fontes: `TRILHAS.MD` TR-02/TR-04/TR-05/TR-12/TR-15/TR-16/TR-26/TR-29 e matriz §4; mapa JSON (Catacumbas X 70..79, Y 05..14, Z −1…−13; Serra Norte). Aplicar depois de `07.4`, sem renumerar.

### `C07.1` — Mapear a profundidade atual nos estratos do mapa
O `CryptChamber.depth` (1–3) existente passa a significar **banda**: profundidade 1 = Z −1…−5 (superiores) · 2 = Z −6…−10 (médios labirínticos) · 3 = Z −11…−13 (profundos). Só trocar a tabela de conteúdo por banda (nomes/props já existem):
* Banda 1: nichos coloniais com marcações dos **Filhos do Velho Mundo** (`tr02_filhos_symbol` mora aqui — TR02-08), ossários, acesso secundário pela fenda (77,12).
* Banda 2: salas alagadas (nível de água do `murky_water` sobe com chuva/`TimeCycleManager`), câmara ritual da **Sub-trama 4 de TR-02** (observar sem intervir), sinais do Povo-Anfíbio (TR-05).
* Banda 3: santuários de pedra antiga; **cripta de Joaquim Gonzalez** (C07.3) e a câmara do **Cinema Enterrado** (TR-16) ligados por galeria selada.
O `DungeonGraphGenerator` não muda de algoritmo: ele só recebe `depth_band` como parâmetro de geração (mesma semente determinística por banda).

### `C07.2` — `GhostActor.gd`: os 6 arquétipos (novo, reutilizável pelos Sprints 08–09)
Criar `res://scripts/GhostActor.gd` (a partir do padrão do `ThreatActorBase` que o Sprint-08 formaliza — se o Sprint-08 já tiver rodado, estender a base dele em vez de duplicar):
```gdscript
class_name GhostActor
extends CharacterBody3D
## Fantasma-arquetipo (TRILHAS §4): comportamento por tipo, nunca dano fisico bruto direto.

enum Kind { SONORA, VISUAL, TELEKINETIC, PERIGOSO, RANCOROSO, INOFENSIVO }
@export var kind: Kind = Kind.VISUAL
@export var wake_radius: float = 14.0
@export var player_ref: Node3D = null

var _awake: bool = false

func _ready() -> void:
	# Sonoro/Inofensivo comecam inaudiveis-invisiveis; Visual so aparece de longe e some sob luz.
	visible = kind == Kind.VISUAL
	set_physics_process(kind == Kind.TELEKINETIC or kind == Kind.PERIGOSO)

func _process(_delta: float) -> void:
	if player_ref == null:
		return
	var dist: float = global_position.distance_to(player_ref.global_position)
	match kind:
		Kind.VISUAL:
			# vulto breve a media/longa distancia; qualquer fonte de luz o apaga
			visible = dist > 8.0 and dist < 30.0
		Kind.SONORA, Kind.INOFENSIVO:
			visible = false ## so audio/presenca (quem tem ver_fantasmas/ouvir_fantasmas percebe)
		Kind.RANCOROSO:
			if dist < wake_radius and not _awake:
				_awake = true
				EventBus.noise_emitted.emit(global_position, 20.0, &"ghost_lure") ## atrai p/ armadilha/inimigo vivo
```
Regras por arquétipo (bind no `CryptChamber`/spawn do `ThreatDirector`, Sprint-08): **Sonoro** = só áudio (sussurros/gritos que guiam ou enganam); **Visual** = vulto de segundos, some sob qualquer luz, visível mesmo sem `ver_fantasmas`; **Telecinético** = o sistema atual (portas/objetos quando o jogador não olha); **Perigoso** = acorda perto de objeto ligado à sua vida/ossada, segue invisível e materializa breve p/ trancar saída/empurrar; **Rancoroso** = atrai p/ armadilha/inimigo; **Inofensivo** = guia silenciosamente a pistas/saídas (som/marcas, sem susto). Quem tem `ver_fantasmas` vê Sonoro/Inofensivo como forma fraca; `ouvir_fantasmas` ouve o Sonoro ao dobro do raio.

### `C07.3` — Joaquim Gonzalez: cripta selada por condições (não por força)
A `CryptChamber` funda (banda 3) ganha portão de pedra com **3 selos** (`InteractableTrigger` por selo): cada selo abre com uma `clue_flag` principal de TR-02 (`tr02_parchment`, `tr02_painting_compare`, `tr02_filhos_symbol`). Sem os 3, a cripta mostra só o nicho do pergaminho (lore). Joaquim (nó `VampiroColonialBoss` sobre a base do bestiário) fica **dormant** — estátua/vela sob o sarcófago — até os 3 selos + entrar na câmara; os Filhos guardam a entrada (facção, matriz §4). Nenhum selo exige personagem específico.

### `C07.4` — POIs de superfície da Serra Norte e trilhas profundas (nós na cena Z04)
* **Cabana de Caça Norte (62,19)** — interior novo (1 cômodo + porão): diários de Karim (`TR04-02`), circuito de treino ao redor (Sub-trama 3), marcas antigas do humanoide (Sub-trama 2). O porão contém os **restos algemados** de TR-14 (início da trilha — a cela fica no Sprint-08).
* **Bunker Isolado NE (84,27, Z 0/−1)** — entrada por duto lateral: sala de anotações do soro (`TR04-04`) e armário de amostras (`TR04-05`, divisão de Z −1).
* **Trilha Norte / Vale da Névoa (55..68, 08..26)** — marcos de TR-17 (antologia): placa da trilha antiga, ponto do abandono em treinamento, acampamento do córrego. Sem encontro fixo: o perigo é o combo neblina+fera (matriz §4).
* **Cemitério da Serra (clareira NE)** — TR-29: fileira de sepulturas + morgue de pedra (sala única com afrescos `PhotoTarget`); fantasmas Inofensivo/Sonoro.
* **Mirante & Crista (78..88, 18..42)** — local do ataque de TR-26: sinais da luta + kit do sobrevivente (ferramentas de rastreamento da C02.2).
* **A Câmera do Fundo (TR-15)** — prop `CameraHi8` na banda 2 (galeria sem saída sinalizada), com a fita (`TR15-02`) legível por `investigate_read` em ponto seguro (interação de tela, sem vídeo real).
* **Cinema Enterrado (TR-16)** — câmara na banda 3 ligada à cripta por porta de serviço: energia/luzes cênicas, projetor e assentos (módulos da Adendo FERRAMENTAS), com o alarme de latidos gravados como trigger sonoro.

### `C07.5` — Testes do adendo
*Portão A (`tests/integration/test_sprint07_lotec.gd`):* bandas geradas com conteúdo por profundidade (símbolo só na banda 1, ritual só na banda 2, boss só na banda 3); `GhostActor` VISUAL some com lanterna acesa e SONORA nunca fica `visible`; cripta de Joaquim não acorda sem os 3 selos e acorda com eles; câmera emite `TR15-01` uma vez; diários da Cabana emitem `TR04-02` uma vez (reabrir não duplica).
*Portão B:* screenshots `cabana_norte_interior`, `cemiterio_serra_morgue`, `cripta_joaquim_dormant`, `cinema_enterrado` no audit de Z04.