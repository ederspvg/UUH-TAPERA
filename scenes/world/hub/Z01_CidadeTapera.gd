extends Node3D
## Hub Z01: Cidade de Tapera (Osasco Cyberpunk Neon + Terrain3D + Mata MultiMesh + RPG Social).

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null
var _world_env: WorldEnvironment = null
var _sky_light: DirectionalLight3D = null
var cityplan: Dictionary = {} ## UPD-082: planta baixa (assets/terrain/z01_cityplan.json)


func _ready() -> void:
	_load_cityplan()
	_setup_atmosphere()
	_build_terrain_and_flora()
	_build_city_osasco()
	_add_trail_pois()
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


func _load_cityplan() -> void:
	# UPD-082: planta baixa da cidade (vias/lotes/cemiterio) — fonte unica de posicionamento.
	var path: String = "res://assets/terrain/z01_cityplan.json"
	if not FileAccess.file_exists(path):
		push_warning("[Z01] cityplan ausente: " + path)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(path, FileAccess.READ).get_as_text())
	if parsed is Dictionary:
		cityplan = parsed as Dictionary


func _spawn_building_on_lot(parent: Node3D, lot_name: String) -> void:
	# Centro do lote = testada (nosse da calcada) - frente * recuo; rotacao da planta.
	var lots: Dictionary = cityplan.get("lots", {}) as Dictionary
	if not lots.has(lot_name):
		push_warning("[Z01] lote ausente na planta: " + lot_name)
		return
	var lot: Dictionary = lots[lot_name] as Dictionary
	var testada: Array = lot.get("testada", [0.0, 0.0]) as Array
	var frente: Array = lot.get("frente", [1.0, 0.0]) as Array
	var recuo: float = float(lot.get("recuo_m", 0.0))
	var cx: float = float(testada[0]) - float(frente[0]) * recuo
	var cz: float = float(testada[1]) - float(frente[1]) * recuo
	var col: Array = lot.get("colisao", [4.0, 4.0, 4.0]) as Array
	_spawn_building(parent, lot_name, String(lot.get("glb", "")), cx, cz, deg_to_rad(float(lot.get("rot_y_deg", 0.0))), Vector3(float(col[0]), float(col[1]), float(col[2])))


# UPD-085 (correcao do Mestre): terminal PC NAO fica na calcada — PCs publicos so em
# interiores (Lan House/biblioteca/cafes), que ainda nao foram construidos. O prop e o
# gatilho de calcada foram removidos; o acesso ao forum segue pelo smartphone [TAB] e o
# servico sessao_lanhouse permanece no catalogo. Retorna quando houver interior de Lan House.


func _manhole_lid(parent: Node3D, mat: Material) -> void:
	# UPD-087: tampa rasa de ferro texturizada (o disco chapado de pedra lia como puck artificial)
	var hole: MeshInstance3D = MeshInstance3D.new()
	hole.name = "Boca"
	var hm: CylinderMesh = CylinderMesh.new()
	hm.top_radius = 0.45
	hm.bottom_radius = 0.45
	hm.height = 0.05
	hole.mesh = hm
	hole.position = Vector3(0.0, 0.03, 0.0)
	hole.material_override = mat
	parent.add_child(hole)


func _build_city_osasco() -> void:
	var root_b: Node3D = Node3D.new()
	root_b.name = "CityBuildings"
	add_child(root_b)

	# UPD-082: predios por LOTE da planta (testada na calcada + recuo + frente p/ a rua)
	_spawn_building_on_lot(root_b, "Hotel_Osasco_Neon")
	_spawn_building_on_lot(root_b, "Loja_Urbana_Neon")
	_spawn_building_on_lot(root_b, "Casa_Tapera_01")
	_spawn_building_on_lot(root_b, "Casa_Tapera_02")
	# (sem PC na calcada — ver nota em _fix_pc_screen removido, UPD-085)

	# Postes no alinhamento da calcada da Avenida (passo da planta, lados alternados)
	var lamp_colors: Array[Color] = [Color(0.08, 0.92, 0.88), Color(0.92, 0.16, 0.62)]
	var lamp_cfg: Dictionary = cityplan.get("lamps", {}) as Dictionary
	var lamp_step: float = float(lamp_cfg.get("passo_m", 12.0))
	var lamp_off: float = 5.5 + float(lamp_cfg.get("recuo_da_borda_m", 1.2))
	var lz: float = float(lamp_cfg.get("z_de", -60.0))
	var l_idx: int = 0
	while lz <= float(lamp_cfg.get("z_ate", 60.0)) + 0.01:
		var lx: float = -lamp_off if l_idx % 2 == 0 else lamp_off
		_spawn_neon_lamp(root_b, lx, lz, -PI * 0.5 if lx < 0.0 else PI * 0.5, lamp_colors[l_idx % 2])
		l_idx += 1
		lz += lamp_step

	# Cerca ao fundo norte (-Z) separando da Serra (atrás da Rua Residencial Norte, vão na avenida)
	for fx: float in [-22.0, -18.0, -14.0, -10.0, 10.0, 14.0, 18.0, 22.0]:
		_spawn_building(root_b, "Fence_%d" % int(fx), "res://assets/models/kits/cidade_osasco/fence_4m.glb", fx, -38.0, 0.0, Vector3(4.0, 1.6, 0.4))

	# Gatilhos Interativos
	_create_trigger(root_b, "HotelTrigger", Vector3(-6.5, 0.0, 1.0), "[E] Hospedagem Tapera (Alugar / Dormir)", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_lodging_hotel(), Color(0.10, 0.92, 0.88))
	_create_trigger(root_b, "ShopTrigger", Vector3(6.5, 0.0, -2.0), "[E] Loja de Equipamentos & Suprimentos", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_shop(), Color(0.95, 0.18, 0.60))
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


# --- Adendo C04.x (UPD-081): POIs de trilha da cidade (sempre com mapa_id no no) ---
func _poi_marker(parent: Node3D, pname: String, mapa_id: String, x: float, z: float) -> Node3D:
	var m: Node3D = Node3D.new()
	m.name = pname
	m.position = Vector3(x, terrain_loader.get_ground_height(x, z), z)
	m.set_meta("mapa_id", mapa_id)
	parent.add_child(m)
	return m


func _box_prop(parent: Node3D, pname: String, size: Vector3, pos: Vector3, mat: Material) -> MeshInstance3D:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = pname
	var bm: BoxMesh = BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	if mat != null:
		mi.material_override = mat
	parent.add_child(mi)
	return mi


func _add_trail_pois() -> void:
	var root_p: Node3D = Node3D.new()
	root_p.name = "TrailPOIs"
	add_child(root_p)
	var stone: StandardMaterial3D = StandardMaterial3D.new()
	stone.albedo_color = Color(0.32, 0.32, 0.36)
	var dark_stone: StandardMaterial3D = StandardMaterial3D.new()
	dark_stone.albedo_color = Color(0.16, 0.16, 0.19)
	var metal: StandardMaterial3D = StandardMaterial3D.new()
	metal.albedo_color = Color(0.62, 0.62, 0.68)
	metal.metallic = 0.85
	metal.roughness = 0.35

	# SpawnRodoviaria: chegada de todos (o Player ja nasce aqui em _spawn_player_and_uis)
	_poi_marker(root_p, "SpawnRodoviaria", "LOC_SW_RODOVIARIA", 0.0, 12.0)
	# Lan House CyberTapera (TRM1, UPD-086): interior aberto p/ a calcada — terminais PC
	# DENTRO do estabelecimento (nunca na calcada), balcao e gatilho do forum.
	var lh: Node3D = _poi_marker(root_p, "LanHouse_CyberTapera", "COM_SW_LANHOUSE_CYBERTAPERA", 11.2, 9.0)
	_box_prop(lh, "Piso", Vector3(6.8, 0.12, 7.2), Vector3(0.0, 0.06, 0.0), stone)
	_box_prop(lh, "ParedeFundo", Vector3(0.3, 3.2, 7.2), Vector3(3.0, 1.6, 0.0), dark_stone)
	_box_prop(lh, "ParedeNorte", Vector3(6.3, 3.2, 0.3), Vector3(0.0, 1.6, -3.45), dark_stone)
	_box_prop(lh, "ParedeSul", Vector3(6.3, 3.2, 0.3), Vector3(0.0, 1.6, 3.45), dark_stone)
	_box_prop(lh, "Teto", Vector3(6.9, 0.25, 7.5), Vector3(0.0, 3.3, 0.0), dark_stone)
	_box_prop(lh, "VigaFrente", Vector3(0.3, 1.0, 7.2), Vector3(-3.0, 2.7, 0.0), dark_stone)
	var lh_sign_mat: StandardMaterial3D = StandardMaterial3D.new()
	lh_sign_mat.albedo_color = Color(0.05, 0.5, 0.55)
	lh_sign_mat.emission_enabled = true
	lh_sign_mat.emission = Color(0.1, 0.9, 0.95)
	lh_sign_mat.emission_energy_multiplier = 1.2
	_box_prop(lh, "Letreiro", Vector3(0.12, 0.5, 4.6), Vector3(-3.2, 2.7, 0.0), lh_sign_mat)
	_box_prop(lh, "Balcao", Vector3(0.9, 1.0, 4.6), Vector3(1.6, 0.5, 0.0), metal)
	var lh_light: OmniLight3D = OmniLight3D.new()
	lh_light.name = "LuzInterior"
	lh_light.position = Vector3(0.6, 2.6, 0.0)
	lh_light.light_color = Color(0.45, 0.85, 0.85)
	lh_light.light_energy = 1.3
	lh_light.omni_range = 7.0
	lh.add_child(lh_light)
	var lh_col: StaticBody3D = StaticBody3D.new()
	lh_col.name = "LanHouseColisao"
	var lh_walls: Array = [
		[Vector3(0.4, 3.2, 7.4), Vector3(3.0, 1.6, 0.0)],
		[Vector3(6.4, 3.2, 0.4), Vector3(0.0, 1.6, -3.45)],
		[Vector3(6.4, 3.2, 0.4), Vector3(0.0, 1.6, 3.45)],
		[Vector3(0.9, 1.0, 4.6), Vector3(1.6, 0.5, 0.0)],
	]
	for wi: int in range(lh_walls.size()):
		var wc: CollisionShape3D = CollisionShape3D.new()
		var wb: BoxShape3D = BoxShape3D.new()
		wb.size = lh_walls[wi][0] as Vector3
		wc.shape = wb
		wc.position = lh_walls[wi][1] as Vector3
		lh_col.add_child(wc)
	lh.add_child(lh_col)
	for ti: int in range(3):
		var tz: float = 7.5 + float(ti) * 1.5
		_spawn_building(root_p, "LanHousePC_%d" % (ti + 1), "res://assets/models/kits/usina_atlantica/retro_computer_terminal.glb", 13.4, tz, -PI * 0.5, Vector3(1.2, 1.4, 1.0))
	_create_trigger(root_p, "LanHouseTrigger", Vector3(11.0, 0.0, 9.0), "[E] Usar o PC da Lan House (Fórum UUH)", func(_a: Node, _p: Dictionary) -> void: forum_ui.open_phone(player_node), Color(0.18, 0.95, 0.35))

	# GossipShopping: grupo de idosos espionavel no estacionamento
	var gossip: EavesdropZone = EavesdropZone.new()
	gossip.name = "GossipShopping"
	gossip.position = Vector3(8.0, terrain_loader.get_ground_height(8.0, -6.0) + 1.0, -6.0)
	gossip.clue_id = "tr01_rumor"
	gossip.transcript = "As duas senhoras cochicham: '...a carta da Cícera foi parar no Casarão, coitada. E o mausoléu da cova 9 só abre à noite pra quem tem a chave da sub-trama...'"
	var gc: CollisionShape3D = CollisionShape3D.new()
	var gs: SphereShape3D = SphereShape3D.new()
	gs.radius = 3.2
	gc.shape = gs
	gossip.add_child(gc)
	gossip.set_meta("mapa_id", "LOC_SW_SHOPPING")
	gossip.conversation_overheard.connect(func(cid: String, txt: String) -> void:
		hub_ui.show_overheard_notice(txt)
		var ssx: Node = get_node_or_null("/root/SaveSystem")
		if ssx != null:
			ssx.call(&"unlock_clue", cid)
	)
	root_p.add_child(gossip)

	# Biblioteca (UPD-082): lote com testada na Viela Oeste + Bibliotecaria-Chefe (leitura via dialogo do HubNPC)
	_spawn_building_on_lot(root_p, "Biblioteca")
	var bib: Node = get_node_or_null("TrailPOIs/Biblioteca")
	if bib != null:
		bib.set_meta("mapa_id", "LOC_NW_BIBLIOTECA")

	# Cemiterio (UPD-082): fileiras com criterio — caminho central N-S, 4 linhas de covas a
	# passo padrao (1,25 m), lapides voltadas p/ o caminho, jitter minimo deterministico,
	# cerca de pedra com portao sul; cova 337 = linha leste +1,6 em z~14 (capsula ao lado).
	var cem_cfg: Dictionary = cityplan.get("cemetery", {}) as Dictionary
	var eixo_x: float = float(cem_cfg.get("eixo_x", -11.0))
	var cem: Node3D = _poi_marker(root_p, "Cemiterio_Cova337", "LOC_NW_CEMITERIO", eixo_x, 14.0)
	var slab_seq: int = 0
	for off_v: Variant in (cem_cfg.get("fileiras_offset_x", [-2.8, -1.6, 1.6, 2.8]) as Array):
		var ox: float = float(off_v)
		var gz: float = float(cem_cfg.get("z_de", 10.8))
		var gz_end: float = float(cem_cfg.get("z_ate", 18.4))
		while gz <= gz_end + 0.01:
			slab_seq += 1
			var wx2: float = eixo_x + ox + sin(float(slab_seq) * 127.1) * 0.04
			var wz2: float = gz + sin(float(slab_seq) * 311.7) * 0.04
			var slab: MeshInstance3D = _box_prop(root_p, "Lapide_%d" % slab_seq, Vector3(0.55, 0.95, 0.12), Vector3(wx2, terrain_loader.get_ground_height(wx2, wz2) + 0.42, wz2), stone)
			slab.rotation.y = (PI * 0.5 if ox > 0.0 else -PI * 0.5) + sin(float(slab_seq) * 74.7) * 0.03
			gz += float(cem_cfg.get("passo_entre_covas_m", 1.25))
	var cerca: Dictionary = cem_cfg.get("cerca", {}) as Dictionary
	var fx0: float = float(cerca.get("x_de", -15.3))
	var fx1: float = float(cerca.get("x_ate", -6.7))
	var fz0: float = float(cerca.get("z_de", 9.6))
	var fz1: float = float(cerca.get("z_ate", 20.6))
	var portao: Array = cerca.get("portao_x", [-11.9, -10.1]) as Array
	var seg_n: int = 0
	var seg_pos: float = fx0 + 1.5
	while seg_pos < fx1:
		if not (seg_pos > float(portao[0]) - 1.5 and seg_pos < float(portao[1]) + 1.5):
			seg_n += 1
			_box_prop(root_p, "CemCercaS_%d" % seg_n, Vector3(3.0, 0.8, 0.22), Vector3(seg_pos, terrain_loader.get_ground_height(seg_pos, fz0) + 0.4, fz0), dark_stone)
		seg_pos += 3.0
	seg_pos = fx0 + 1.5
	while seg_pos < fx1:
		seg_n += 1
		_box_prop(root_p, "CemCercaN_%d" % seg_n, Vector3(3.0, 0.8, 0.22), Vector3(seg_pos, terrain_loader.get_ground_height(seg_pos, fz1) + 0.4, fz1), dark_stone)
		seg_pos += 3.0
	var seg_z: float = fz0 + 1.5
	while seg_z < fz1:
		seg_n += 1
		var wl: MeshInstance3D = _box_prop(root_p, "CemCercaW_%d" % seg_n, Vector3(3.0, 0.8, 0.22), Vector3(fx0, terrain_loader.get_ground_height(fx0, seg_z) + 0.4, seg_z), dark_stone)
		wl.rotation.y = PI * 0.5
		seg_n += 1
		var we: MeshInstance3D = _box_prop(root_p, "CemCercaE_%d" % seg_n, Vector3(3.0, 0.8, 0.22), Vector3(fx1, terrain_loader.get_ground_height(fx1, seg_z) + 0.4, seg_z), dark_stone)
		we.rotation.y = PI * 0.5
		seg_z += 3.0
	var cova_cfg: Dictionary = cem_cfg.get("cova337", {}) as Dictionary
	var cova_z: float = float(cova_cfg.get("z", 14.0))
	var cap: MeshInstance3D = MeshInstance3D.new()
	cap.name = "CapsulaMetal"
	var cap_mesh: CapsuleMesh = CapsuleMesh.new()
	cap_mesh.radius = 0.09
	cap_mesh.height = 0.34
	cap.mesh = cap_mesh
	var cap_x: float = eixo_x + float(cova_cfg.get("fileira_offset_x", 1.6)) + 0.55
	cap.position = Vector3(cap_x, terrain_loader.get_ground_height(cap_x, cova_z) + 0.12, cova_z)
	cap.rotation_degrees = Vector3(0.0, 0.0, 90.0)
	cap.material_override = metal
	root_p.add_child(cap)
	_create_trigger(root_p, "Cova337Trigger", Vector3(eixo_x + 0.9, 0.0, cova_z + 0.9), "[E] Revistar a cova 337", func(_a: Node, _p: Dictionary) -> void: interact_cova337(), Color(0.55, 0.85, 0.95))

	# Mausoleu_Cova09 (UPD-082): no eixo norte do caminho, abertura voltada p/ o sul (portao de horario, C04.3)
	var mau_cfg: Dictionary = cem_cfg.get("mausoleu", {}) as Dictionary
	var mau: Node3D = _poi_marker(root_p, "Mausoleu_Cova09", String(mau_cfg.get("mapa_id", "LOC_NW_MAUSOLEU_COVA09")), float(mau_cfg.get("x", -11.0)), float(mau_cfg.get("z", 20.8)))
	_box_prop(mau, "CriptaTeto", Vector3(3.2, 0.4, 3.6), Vector3(0.0, 2.4, 0.0), dark_stone)
	_box_prop(mau, "CriptaParedeL", Vector3(0.3, 2.4, 3.6), Vector3(-1.6, 1.2, 0.0), dark_stone)
	_box_prop(mau, "CriptaParedeR", Vector3(0.3, 2.4, 3.6), Vector3(1.6, 1.2, 0.0), dark_stone)
	_box_prop(mau, "CriptaParedeF", Vector3(3.2, 2.4, 0.3), Vector3(0.0, 1.2, 1.8), dark_stone)
	_create_trigger(root_p, "MausoleuTrigger", Vector3(eixo_x, 0.0, float(mau_cfg.get("z", 20.8)) - 2.4), "[E] Entrar no mausoléu (cova 9)", func(_a: Node, _p: Dictionary) -> void: interact_mausoleum(), Color(0.65, 0.55, 0.95))

	# EscolaVazia (TR-22) + PhotoTarget; DriveInPeriferia (TR-23); CasaConfiscada (TR-13, perimetro N2)
	_spawn_building_on_lot(root_p, "EscolaVazia")
	var esc: Node = get_node_or_null("TrailPOIs/EscolaVazia")
	if esc != null:
		esc.set_meta("mapa_id", "LOC_ESCOLA_VAZIA")
	_poi_marker(root_p, "PhotoTarget", "LOC_ESCOLA_VAZIA_SALA", -24.75, 0.5)
	_create_trigger(root_p, "EscolaTrigger", Vector3(-20.8, 0.0, 0.8), "[E] Revistar a escola vazia", func(_a: Node, _p: Dictionary) -> void: hub_ui.show_overheard_notice("Sala de aula empoeirada. Uma foto de turma antiga cai da pasta (TR-22 por registrar)."), Color(0.85, 0.75, 0.40))

	var drv: Node3D = _poi_marker(root_p, "DriveInPeriferia", "LOC_DRIVEIN_PERIFERIA", 20.0, 14.0)
	_box_prop(drv, "Telao", Vector3(6.0, 3.0, 0.25), Vector3(0.0, 2.2, -2.0), dark_stone)
	for i2: int in range(2):
		var drum: MeshInstance3D = MeshInstance3D.new()
		drum.name = "TamborLacrado_%d" % i2
		var dm: CylinderMesh = CylinderMesh.new()
		dm.top_radius = 0.32
		dm.bottom_radius = 0.32
		dm.height = 0.9
		drum.mesh = dm
		drum.position = Vector3(-1.0 + float(i2) * 1.4, 0.45, 0.8)
		drum.material_override = metal
		drv.add_child(drum)
	_create_trigger(root_p, "DriveInTrigger", Vector3(20.0, 0.0, 15.2), "[E] Examinar o tambor lacrado", func(_a: Node, _p: Dictionary) -> void: hub_ui.show_overheard_notice("Tambor lacrado — não abre. Fotografe para o fórum (TR-23)."), Color(0.85, 0.55, 0.30))

	_spawn_building_on_lot(root_p, "CasaConfiscada")
	var casa: Node = get_node_or_null("TrailPOIs/CasaConfiscada")
	if casa != null:
		casa.set_meta("mapa_id", "LOC_CASA_CONFISCADA")
	_create_trigger(root_p, "CasaConfiscadaPerimetro", Vector3(18.0, 0.0, -27.0), "[E] Perímetro da casa confiscada", func(_a: Node, _p: Dictionary) -> void: _casa_perimeter_check(), Color(0.95, 0.30, 0.20))

	# RelogioMatriz: torre sineira entre as casas
	var rel: Node3D = _poi_marker(root_p, "RelogioMatriz", "LOC_RELÓGIO_MATRIZ", -15.8, -10.0)
	_box_prop(rel, "Torre", Vector3(2.2, 9.0, 2.2), Vector3(0.0, 4.5, 0.0), stone)
	var clock: MeshInstance3D = MeshInstance3D.new()
	clock.name = "RelogioFace"
	var cm: CylinderMesh = CylinderMesh.new()
	cm.top_radius = 0.85
	cm.bottom_radius = 0.85
	cm.height = 0.15
	clock.mesh = cm
	clock.position = Vector3(0.0, 7.6, 1.15)
	clock.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	clock.material_override = metal
	rel.add_child(clock)

	# Bueiros (UPD-087): tampa de ferro TEXTURIZADA, sempre CENTRALIZADA no eixo da pista —
	# nunca na calcada. Descidas TR-05 (A/B) no eixo, fora da rede; rede metrica a cada passo_m no eixo.
	var manhole_mat: StandardMaterial3D = StandardMaterial3D.new()
	var manhole_tex: Texture2D = load("res://assets/textures/manhole_iron_albedo.png") as Texture2D
	if manhole_tex != null:
		manhole_mat.albedo_texture = manhole_tex
	var manhole_nrm: Texture2D = load("res://assets/textures/manhole_iron_normal.png") as Texture2D
	if manhole_nrm != null:
		manhole_mat.normal_texture = manhole_nrm
	manhole_mat.roughness = 0.55
	manhole_mat.metallic = 0.75
	manhole_mat.uv1_offset = Vector3(0.28, -0.28, 0) # UPD-088: calota do CylinderMesh desloca ~0,28 UV (medido em close-up)
	var bue_cfg: Dictionary = cityplan.get("bueiros", {}) as Dictionary
	var descidas: Dictionary = bue_cfg.get("descidas", {"BueiroEsgoto_A": [0.0, 8.0], "BueiroEsgoto_B": [0.0, -14.0]}) as Dictionary
	for bname_v: Variant in descidas.keys():
		var bname: String = String(bname_v)
		var bp: Array = descidas[bname_v] as Array
		var bu: Node3D = _poi_marker(root_p, bname, "LOC_" + bname.to_upper(), float(bp[0]), float(bp[1]))
		_manhole_lid(bu, manhole_mat)
	var passo_b: float = float(bue_cfg.get("passo_m", 30.0))
	var desvio_b: float = float(bue_cfg.get("desvio_pista_m", 0.0)) ## UPD-087 errata: centralizado no eixo da pista (desvio 0)
	var gz_b: float = float(bue_cfg.get("z_de", -60.0))
	var gi_b: int = 0
	while gz_b <= float(bue_cfg.get("z_ate", 60.0)) + 0.01:
		var gx_b: float = desvio_b if gi_b % 2 == 0 else -desvio_b
		var clash: bool = false
		for dk_v: Variant in descidas.keys():
			var dp: Array = descidas[dk_v] as Array
			if absf(float(dp[0]) - gx_b) < 7.0 and absf(float(dp[1]) - gz_b) < 7.0:
				clash = true
		if not clash:
			var net: Node3D = _poi_marker(root_p, "BueiroRede_%d" % gi_b, "LOC_BUEIRO_REDE", gx_b, gz_b)
			_manhole_lid(net, manhole_mat)
		gi_b += 1
		gz_b += passo_b

	# NPCs dos POIs (Bibliotecaria + 2 idosos da fofoca) — modelo placeholder por papel
	_add_poi_npc(root_p, "NPC_Bibliotecaria", "bibliotecaria_chefe", "Bibliotecária-Chefe",
		"res://assets/models/characters/lucrecia_vasquez.fbx", Vector2(-15.0, -12.6), # UPD-082: na testada da Biblioteca (calçada da Viela)
		"clue_biblioteca_registros", "Registros da biblioteca: o mausoléu da cova 9 fica no fundo do cemitério; a cova 337 guarda uma cápsula.",
		["Posso te mostrar os registros do cemitério e da vila, se quiser.", "A cova 337... ninguém cavou aquilo direito em anos."])
	_add_poi_npc(root_p, "NPC_DonaCida", "dona_cida", "Dona Cida",
		"res://assets/models/characters/npc_ermitao.fbx", Vector2(6.2, -7.6), # UPD-081 Portao B: (7.2,-5.2) caia dentro da footprint da Loja — movida p/ sul do estacionamento
		"tr01_rumor", "Ouvi dizer que acharam uma cápsula na cova 337 do cemitério novo...",
		["Você viu a fila na Lan House? Um rapaz imprimiu umas fotos estranhas...", "Shh, cuidado com o que fala perto desse estacionamento."])
	_add_poi_npc(root_p, "NPC_SeuOnofre", "seu_onofre", "Seu Onofre",
		"res://assets/models/characters/npc_guarda.fbx", Vector2(8.8, -6.8),
		"tr01_rumor", "...e a carta da Cícera ninguém sabe onde foi parar.",
		["No meu tempo, esse estacionamento era só poeira e carroça.", "Pergunta pra Cida, ela sabe de tudo."])


func _add_poi_npc(parent: Node3D, nname: String, nid: String, display: String, model: String, pos_xy: Vector2, clue: String, clue_txt: String, lines: Array[String]) -> void:
	var npc_ps: PackedScene = load("res://scenes/npcs/HubNPC.tscn") as PackedScene
	if npc_ps == null:
		return
	var npc: HubNPC = npc_ps.instantiate() as HubNPC
	npc.name = nname
	npc.npc_id = nid
	npc.display_name = display
	npc.model_path = model
	npc.secret_clue_id = clue
	npc.secret_clue_text = clue_txt
	npc.dialogue_lines = lines
	npc.position = Vector3(pos_xy.x, terrain_loader.get_ground_height(pos_xy.x, pos_xy.y), pos_xy.y)
	npc.dialogue_requested.connect(func(target_npc: HubNPC) -> void: hub_ui.open_npc_rpg(target_npc))
	parent.add_child(npc)


func interact_cova337() -> bool:
	# C04.2/C04.4: cavar a cova 337 entrega a capsula (tr01_capsule) uma unica vez.
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null:
		return false
	if bool((ss.get("trail_flags") as Dictionary).get("tr01_capsule", false)):
		return false
	(ss.get("trail_flags") as Dictionary)["tr01_capsule"] = true
	ss.call(&"unlock_clue", "tr01_capsule")
	if hub_ui != null:
		hub_ui.show_overheard_notice("Na cova 337: uma cápsula de metal enterrada — tr01_capsule registrada!")
	return true


func mausoleum_is_open() -> bool:
	# C04.3: de noite livre; de dia so com a flag da Sub-trama 3 (tr01_mausoleum_day).
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var night: bool = tcm == null or bool(tcm.call(&"is_night_or_late"))
	if night:
		return true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	return ss != null and bool((ss.get("trail_flags") as Dictionary).get("tr01_mausoleum_day", false))


func interact_mausoleum() -> bool:
	if not mausoleum_is_open():
		if hub_ui != null:
			hub_ui.show_overheard_notice("O mausoléu está trancado de dia. A sub-trama da biblioteca pode abrir uma exceção...")
		return false
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null:
		(ss.get("trail_flags") as Dictionary)["tr01_bilhete"] = true
		ss.call(&"unlock_clue", "tr01_bilhete")
		if hub_ui != null:
			hub_ui.show_overheard_notice("No mausoléu: um bilhete escondido na cova 9 — tr01_bilhete registrada!")
	return true


func _casa_perimeter_check() -> void:
	# C04.3: perimetro monitorado (proibicao 2) — sensor fino entra no Sprint-06 (VisionHearingSensor).
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	var masked: bool = player_node != null and player_node.has_mask_equipped
	var msg: String = "Câmeras varrem o perímetro da casa confiscada..."
	if ps != null:
		var res: Dictionary = ps.call(&"register_detection", "casa_confiscada", 2, masked, 0.0) as Dictionary
		msg = String(res.get("message", msg))
	if hub_ui != null:
		hub_ui.show_overheard_notice(msg)
