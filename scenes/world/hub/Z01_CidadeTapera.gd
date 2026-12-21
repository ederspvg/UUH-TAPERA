extends Node3D
## Hub Z01: Cidade de Tapera (Osasco Cyberpunk Neon + Terrain3D + Mata MultiMesh + RPG Social).

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null
var _world_env: WorldEnvironment = null
var _sky_light: DirectionalLight3D = null


func _ready() -> void:
	_setup_atmosphere()
	_build_terrain_and_flora()
	_build_city_osasco()
	_spawn_hub_npcs_and_eavesdrop()
	_spawn_player_and_uis()
	_apply_lighting_cycle()

	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null and tcm.has_signal(&"period_changed"):
		pass
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"period_changed"):
		eb.connect(&"period_changed", func(_p: String, _m: bool) -> void: _apply_lighting_cycle())


func _setup_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.14, 0.18, 0.28)
	env.ambient_light_energy = 0.35
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.06, 0.09, 0.16)
	env.fog_density = 0.025

	_world_env = WorldEnvironment.new()
	_world_env.name = "WorldEnvironment"
	_world_env.environment = env
	add_child(_world_env)

	_sky_light = DirectionalLight3D.new()
	_sky_light.name = "MoonLight"
	_sky_light.rotation_degrees = Vector3(-42.0, 30.0, 0.0)
	_sky_light.light_color = Color(0.55, 0.70, 0.94)
	_sky_light.light_energy = 0.62
	_sky_light.shadow_enabled = true
	add_child(_sky_light)


func _build_terrain_and_flora() -> void:
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z01_cidade_osasco"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z01_cidade_osasco_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)


func _build_city_osasco() -> void:
	var root_b: Node3D = Node3D.new()
	root_b.name = "CityBuildings"
	add_child(root_b)

	# Hotel / Hospedagem Cyberpunk Neon à esquerda
	_spawn_building(root_b, "Hotel_Osasco_Neon", "res://assets/models/kits/cidade_osasco/osasco_hotel_neon.glb", -11.5, 1.0, PI * 0.5, Vector3(11.2, 6.4, 8.8))
	# Loja Urbana Neon à direita
	_spawn_building(root_b, "Loja_Urbana_Neon", "res://assets/models/kits/cidade_osasco/osasco_shop_neon.glb", 10.2, -2.0, -PI * 0.5, Vector3(8.2, 4.2, 6.8))
	# Casas periféricas completando a rua de Tapera
	_spawn_building(root_b, "Casa_Tapera_01", "res://assets/models/kits/cidade_osasco/house_paranapiacaba.glb", -10.5, -14.5, PI * 0.5, Vector3(7.4, 4.2, 7.6))
	_spawn_building(root_b, "Casa_Tapera_02", "res://assets/models/kits/cidade_osasco/house_paranapiacaba.glb", 10.5, -16.5, -PI * 0.5, Vector3(7.4, 4.2, 7.6))
	# Terminal PC Público na calçada do Hotel (acesso ao site UUH!)
	_spawn_building(root_b, "PC_Terminal_UUH", "res://assets/models/kits/cidade_osasco/streetlamp_neon.glb" if false else "res://assets/models/kits/usina_atlantica/retro_computer_terminal.glb", -5.8, 3.8, PI * 0.35, Vector3(1.5, 1.4, 1.0))

	# Postes Neon Ciano & Magenta alternados na neblina
	var lamp_colors: Array[Color] = [Color(0.08, 0.92, 0.88), Color(0.92, 0.16, 0.62)]
	var l_idx: int = 0
	for lz: float in [-24.0, -12.0, 0.0, 12.0]:
		var lx: float = -4.2 if l_idx % 2 == 0 else 4.2
		_spawn_neon_lamp(root_b, lx, lz, -PI * 0.5 if lx < 0.0 else PI * 0.5, lamp_colors[l_idx % 2])
		l_idx += 1

	# Cerca ao fundo norte (-Z) separando da Serra
	for fx: float in [-14.0, -10.0, -6.0, 6.0, 10.0, 14.0]:
		_spawn_building(root_b, "Fence_%d" % int(fx), "res://assets/models/kits/cidade_osasco/fence_4m.glb", fx, -30.0, 0.0, Vector3(4.0, 1.6, 0.4))

	# Gatilhos Interativos
	_create_trigger(root_b, "HotelTrigger", Vector3(-6.0, 0.0, 1.0), "[E] Hospedagem Tapera (Alugar / Dormir)", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_lodging_hotel(), Color(0.10, 0.92, 0.88))
	_create_trigger(root_b, "ShopTrigger", Vector3(5.8, 0.0, -2.0), "[E] Loja de Equipamentos & Suprimentos", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_shop(), Color(0.95, 0.18, 0.60))
	_create_trigger(root_b, "PCTerminalTrigger", Vector3(-5.2, 0.0, 4.4), "[E] Acessar Site/Fórum UUH no PC", func(_a: Node, _p: Dictionary) -> void: forum_ui.open_phone(player_node), Color(0.18, 0.95, 0.35))
	_create_trigger(root_b, "ExitToMorroVelho", Vector3(0.0, 0.0, -30.0), "[E] Seguir para o Antigo Casarão do Morro Velho (Z02)", func(_a: Node, _p: Dictionary) -> void: _go_zone("res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn"), Color(0.95, 0.25, 0.18))
	_create_trigger(root_b, "ExitToEstacao", Vector3(16.0, 0.0, -28.0), "[E] Atalho para a Velha Estação de Trem (Z03)", func(_a: Node, _p: Dictionary) -> void: _go_zone("res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn"), Color(0.95, 0.65, 0.20))


func _spawn_building(parent: Node3D, bname: String, path: String, x: float, z: float, rot_y: float, col_size: Vector3) -> void:
	if not ResourceLoader.exists(path):
		return
	var ps: PackedScene = load(path) as PackedScene
	var body: StaticBody3D = StaticBody3D.new()
	body.name = bname
	body.position = Vector3(x, terrain_loader.get_ground_height(x, z), z)
	body.rotation.y = rot_y
	body.add_child(ps.instantiate())
	var col: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = col_size
	col.shape = box
	col.position = Vector3(0.0, col_size.y * 0.5, 0.0)
	body.add_child(col)
	parent.add_child(body)


func _spawn_neon_lamp(parent: Node3D, x: float, z: float, rot_y: float, glow_col: Color) -> void:
	var ps: PackedScene = load("res://assets/models/kits/cidade_osasco/streetlamp_neon.glb") as PackedScene
	if ps == null:
		return
	var holder: Node3D = Node3D.new()
	holder.position = Vector3(x, terrain_loader.get_ground_height(x, z), z)
	holder.rotation.y = rot_y
	holder.add_child(ps.instantiate())
	var light: OmniLight3D = OmniLight3D.new()
	light.position = Vector3(0.0, 4.2, 0.9)
	light.light_color = glow_col
	light.light_energy = 2.6
	light.omni_range = 15.0
	holder.add_child(light)
	parent.add_child(holder)


func _create_trigger(parent: Node3D, tname: String, xz_pos: Vector3, prompt: String, cb: Callable, beacon_col: Color) -> void:
	var y: float = terrain_loader.get_ground_height(xz_pos.x, xz_pos.z)
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = tname
	trig.position = Vector3(xz_pos.x, y + 0.8, xz_pos.z)
	trig.prompt_text = prompt
	var col: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.5
	col.shape = sph
	trig.add_child(col)
	trig.triggered.connect(cb)

	var l: OmniLight3D = OmniLight3D.new()
	l.position = Vector3(0.0, 1.2, 0.0)
	l.light_color = beacon_col
	l.light_energy = 1.6
	l.omni_range = 6.0
	trig.add_child(l)
	parent.add_child(trig)


func _spawn_hub_npcs_and_eavesdrop() -> void:
	var npc_ps: PackedScene = load("res://scenes/npcs/HubNPC.tscn") as PackedScene
	if npc_ps == null:
		return

	var specs: Array[Dictionary] = [
		{
			"name": "NPC_Informante", "id": "npc_ermitao", "display": "Seu Antero (Informante)",
			"model": "res://assets/models/characters/npc_ermitao.fbx", "pos": Vector2(-4.8, -8.0),
			"clue": "clue_z02_casarao_trofeu", "bribe": 60, "intim": 0.4,
			"clue_txt": "No Casarão do Morro Velho existem 3 registros: o quadro atrás das tábuas, o esqueleto no quarto dos fundos e a faca dos anos 70.",
			"lines": ["Os moleques do UUH vivem subindo o Morro Velho.", "Quer saber o que os velhos escondem lá em cima?"]
		},
		{
			"name": "NPC_Dimitri", "id": "dimitri_guerra", "display": "Dimitri Guerra",
			"model": "res://assets/models/characters/dimitri_guerra.fbx", "pos": Vector2(4.6, 5.2),
			"clue": "clue_usina_wolf", "bribe": 120, "intim": 0.8,
			"clue_txt": "Em noite de Lua Cheia, o cheiro de sangue atrai os lobisomens direto da Usina Atlântica.",
			"lines": ["Cuidado na mata depois da meia-noite.", "Se estiver sangrando, use um kit médico imediatamente."]
		},
		{
			"name": "NPC_Sylvie", "id": "sylvie_lenoir", "display": "Sylvie Lenoir",
			"model": "res://assets/models/characters/sylvie_lenoir.fbx", "pos": Vector2(-5.4, -17.0),
			"clue": "clue_estacao_proibicao", "bribe": 150, "intim": 0.9,
			"clue_txt": "Na Estação, as plataformas são Nível 1. As Casas de Máquinas já multam R$ 2.500 na hora!",
			"lines": ["Estou investigando essa 'Usina Atlântica'.", "Esses vigias privados acham que podem barrar jornalistas..."]
		}
	]
	for sp: Dictionary in specs:
		var npc: HubNPC = npc_ps.instantiate() as HubNPC
		npc.name = String(sp["name"])
		npc.npc_id = String(sp["id"])
		npc.display_name = String(sp["display"])
		npc.model_path = String(sp["model"])
		npc.hide_if_active_player_id = String(sp["id"])
		npc.secret_clue_id = String(sp["clue"])
		npc.secret_clue_text = String(sp["clue_txt"])
		npc.bribe_cost = int(sp["bribe"])
		npc.intimidation_difficulty = float(sp["intim"])
		var lines_t: Array[String] = []
		for l: String in sp["lines"]:
			lines_t.append(l)
		npc.dialogue_lines = lines_t
		var p2: Vector2 = sp["pos"] as Vector2
		npc.position = Vector3(p2.x, terrain_loader.get_ground_height(p2.x, p2.y), p2.y)
		npc.dialogue_requested.connect(func(target_npc: HubNPC) -> void: hub_ui.open_npc_rpg(target_npc))
		add_child(npc)

	# Zona de Espionagem próxima à esquina das casas (-6, -15)
	var eaves: EavesdropZone = EavesdropZone.new()
	eaves.name = "EavesdropCorner"
	eaves.position = Vector3(-3.5, terrain_loader.get_ground_height(-3.5, -15.0) + 1.0, -15.0)
	var ec: CollisionShape3D = CollisionShape3D.new()
	var es: SphereShape3D = SphereShape3D.new()
	es.radius = 3.2
	ec.shape = es
	eaves.add_child(ec)
	eaves.conversation_overheard.connect(func(_cid: String, txt: String) -> void: hub_ui.show_overheard_notice(txt))
	add_child(eaves)


func _spawn_player_and_uis() -> void:
	var player_ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	player_node = player_ps.instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(0.0, terrain_loader.get_ground_height(0.0, 12.0) + 0.2, 12.0)
	add_child(player_node)

	var zr: Node = get_node_or_null("/root/ZoneRouter")
	if zr != null and zr.has_method(&"apply_cached_state_to_player"):
		zr.call(&"apply_cached_state_to_player", player_node)

	forum_ui = (load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene).instantiate() as ForumSmartphoneUI
	forum_ui.name = "ForumSmartphoneUI"
	add_child(forum_ui)

	hub_ui = (load("res://scenes/ui/HubOverlayUI.tscn") as PackedScene).instantiate() as HubOverlayUI
	hub_ui.name = "HubOverlayUI"
	add_child(hub_ui)
	hub_ui.setup_links(player_node, forum_ui)


func _apply_lighting_cycle() -> void:
	if _world_env == null or _sky_light == null:
		return
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var is_night: bool = tcm == null or bool(tcm.call(&"is_night_or_late"))
	var env: Environment = _world_env.environment
	if is_night:
		env.background_color = Color(0.02, 0.03, 0.05)
		env.fog_light_color = Color(0.06, 0.09, 0.16)
		env.fog_density = 0.026
		env.ambient_light_energy = 0.34
		_sky_light.light_color = Color(0.55, 0.70, 0.94)
		_sky_light.light_energy = 0.62
	else:
		env.background_color = Color(0.22, 0.28, 0.35)
		env.fog_light_color = Color(0.30, 0.36, 0.42)
		env.fog_density = 0.016
		env.ambient_light_energy = 0.72
		_sky_light.light_color = Color(0.96, 0.92, 0.84)
		_sky_light.light_energy = 1.25


func _go_zone(path: String) -> void:
	if not ResourceLoader.exists(path):
		hub_ui.show_overheard_notice("Rota para %s será liberada no próximo Sprint!" % path.get_file())
		return
	var zr: Node = get_node_or_null("/root/ZoneRouter")
	if zr != null:
		zr.call(&"change_zone", path)
