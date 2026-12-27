extends "res://tools/build_rodoviaria_scene.gd"
## UPD-206/208/210: Nova Rodoviaria das pecas do Mestre (01..13) + entorno do mapa gerado.
## Uso: godot --headless --path . --script res://tools/build_rodoviaria_nova_scene.gd [-- --day]
## Saida: scenes/test_rodoviaria_nova.tscn (noite, lua cheia 00h) (+ _day = por do sol 17:50).
## A cena antiga NAO e tocada (validacao do Mestre primeiro).
##
## ENTORNO (desenho do mapa do game, simplificado): Avenida Palmito curva a oeste; Rua Mata Atlantica
## ao norte; Rua do Funileiro ao sul (com a manobra interna ao norte dela); Rua Palmeira a leste do lote;
## Rua do Barqueiro mais a leste cruzando o rio ao norte por ponte; quarteiroes com lotes/casas a leste
## e ao sul (Bar do Seu Ruiz, Mercearia Macedo, Bar da Dona Antonia nos POIs do mapa).
##
## PLANO DE ZONAS (anti "coisa no lugar errado" — ordem do Mestre):
##  * PATIO/BAIAS + RUAS + RIO (proibido mobilia/vegetacao): retangulos em FORBIDDEN abaixo.
##  * PEDESTRE: topo da plataforma e calcadao frontal oeste — so bancos (sob cobertura), guiches dentro
##    das cabines, arquivos encostados nas paredes internas e postes nas bordas das calcadas.
##  * PLANTIO (unico lugar de arvore perto do terminal): plantadores listados + mata alem da Rua Mata
##    Atlantica (z<=-29) + faixa oeste entre a avenida e o lote. NADA de arvore no asfalto/concreto limpo.
## Toda colocacao de vegetacao/mobilia passa por _zone_check() — violacao vira push_error no build.

const TERM := "res://assets/models/goblin_scene_3d/uuh_bus_terminal_"
const BUS := "res://assets/models/goblin_scene_3d/onibus_rodoviario_t2.glb"

# retangulos proibidos p/ vegetacao/mobilia: [x_min, x_max, z_min, z_max]
var FORBIDDEN: Array = [
	[-2.0, 45.0, 9.9, 17.2],     # patio interno de manobra + baias
	[-49.0, 51.0, -16.0, 20.0],  # lote especial da rodoviaria (plataforma/predio/forecourt)
	[-85.0, 85.0, -24.0, -16.0], # Rua Mata Atlantica
	[-85.0, 85.0, 20.0, 28.0],   # Rua do Funileiro
	[48.0, 56.0, -28.0, 30.0],   # Rua Palmeira
	[64.0, 72.0, -53.0, 30.0],   # Rua do Barqueiro (inclusive a ponte)
	[-68.0, -52.0, -26.0, 38.0], # Avenida Palmito (retangulo aprox. da curva)
	[-60.0, 123.0, -44.0, -34.0],# rio ao norte
]
var _zone_errors: int = 0


func _in_forbidden(pos: Vector3) -> bool:
	for r in FORBIDDEN:
		if pos.x >= r[0] and pos.x <= r[1] and pos.z >= r[2] and pos.z <= r[3]:
			return true
	return false


func _zone_check(kind: String, pos: Vector3) -> void:
	## Vegetacao NUNCA em zona proibida; mobilia so fora do patio (o topo da plataforma e tratado
	## pelas posicoes explicitas do layout: bancos sob cobertura, postes nas bordas).
	if kind.begins_with("Tree") and _in_forbidden(pos):
		push_error("ZONA VIOLADA: " + kind + " em " + str(pos) + " (arvore fora de plantio/mata)")
		_zone_errors += 1
	if kind.begins_with("Furniture") and pos.z >= 9.9 and pos.z <= 17.2 and pos.x >= -2.0 and pos.x <= 45.0:
		push_error("ZONA VIOLADA: " + kind + " em " + str(pos) + " (mobilia no patio/baias)")
		_zone_errors += 1


func _ground_mat(path: String, rx: float, ry: float, tint: Color, rough: float = 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var tex := load(path) as Texture2D
	if tex != null:
		m.albedo_texture = tex
	m.albedo_color = tint
	m.roughness = rough
	m.uv1_scale = Vector3(rx, ry, 1.0)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m


func _road_seg(parent: Node, a: Vector3, b: Vector3, width: float, nam: String) -> void:
	## Segmento de asfalto entre dois pontos (avenida curva do desenho do mapa).
	var mid := (a + b) * 0.5
	var length := a.distance_to(b)
	var mat := _ground_mat("res://assets/textures/urban/asphalt_urban_albedo.jpg", length / 6.0, width / 6.0, Color(1, 1, 1), 0.85)
	var mi := _box(parent, nam, Vector3(mid.x, 0.0, mid.z), Vector3(length + width * 0.55, 0.1, width), mat)
	mi.rotation.y = -atan2(b.z - a.z, b.x - a.x)


func _lane_dashes(parent: Node, axis_x: bool, fixed: float, a: float, b: float, y: float, nam: String) -> void:
	## UPD-220: faixa central como DECAL plano com textura de tracejado (repeat ao longo do trecho),
	## posicionado exatamente no eixo da rua e cortado nas travessias — nao mais caixinhas soltas.
	var length := b - a
	var mi := MeshInstance3D.new()
	mi.name = nam
	var pm := PlaneMesh.new()
	pm.size = Vector2(length, 0.18)
	mi.mesh = pm
	var m := StandardMaterial3D.new()
	m.albedo_texture = load("res://assets/textures/urban/decal_lane_dash.png") as Texture2D
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.35
	m.albedo_color = Color(1, 1, 1, 1)
	m.roughness = 0.65
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.texture_repeat = true
	m.uv1_scale = Vector3(length / 3.0, 1.0, 1.0)
	mi.material_override = m
	if axis_x:
		mi.position = Vector3((a + b) * 0.5, y, fixed)
	else:
		mi.position = Vector3(fixed, y, (a + b) * 0.5)
		mi.rotation.y = PI * 0.5
	parent.add_child(mi)
	_track(mi)


func _sign_board(parent: Node, nam: String, pos: Vector3, tex: String) -> void:
	var m := _ground_mat(tex, 1.0, 1.0, Color(1, 1, 1), 0.8)
	_box(parent, nam, pos, Vector3(5.4, 0.95, 0.14), m)


func _house(parent: Node, nam: String, pos: Vector3, rot_y: float, wall: Color, roof: Color, w: float = 6.0, d: float = 5.0) -> Node3D:
	## Casa esquematica de quarteirao: paredes + laje de cobertura + porta/janelas escuras (sem textura de janela).
	var holder := Node3D.new()
	holder.name = nam
	holder.position = pos
	holder.rotation.y = rot_y
	parent.add_child(holder)
	_track(holder)
	_box(holder, nam + "Walls", Vector3(0, 1.3, 0), Vector3(w, 2.6, d), _mat(wall, 0.9))
	_box(holder, nam + "Roof", Vector3(0, 2.72, 0), Vector3(w + 0.5, 0.22, d + 0.5), _mat(roof, 0.95))
	_box(holder, nam + "Door", Vector3(-w * 0.22, 1.0, d * 0.5 + 0.03), Vector3(0.95, 2.0, 0.06), _mat(Color(0.16, 0.12, 0.09), 0.9))
	for i in range(2):
		_box(holder, nam + "Win%d" % i, Vector3(w * (0.08 + float(i) * 0.3), 1.55, d * 0.5 + 0.03), Vector3(1.15, 1.0, 0.06), _mat(Color(0.10, 0.14, 0.17), 0.25))
	return holder


func _shop(parent: Node, nam: String, pos: Vector3, rot_y: float, wall: Color, sign_tex: String) -> Node3D:
	## Comercio de POI do mapa (bar/mercearia): volume simples + placa com o nome na fachada.
	var holder := Node3D.new()
	holder.name = nam
	holder.position = pos
	holder.rotation.y = rot_y
	parent.add_child(holder)
	_track(holder)
	_box(holder, nam + "Walls", Vector3(0, 1.6, 0), Vector3(8.0, 3.2, 6.5), _mat(wall, 0.9))
	_box(holder, nam + "Roof", Vector3(0, 3.35, 0), Vector3(8.5, 0.3, 7.0), _mat(Color(0.32, 0.26, 0.22), 0.95))
	_box(holder, nam + "Door", Vector3(-1.8, 1.1, 3.28), Vector3(1.3, 2.2, 0.08), _mat(Color(0.14, 0.13, 0.12), 0.8))
	_box(holder, nam + "Window", Vector3(1.6, 1.6, 3.28), Vector3(3.4, 1.6, 0.08), _mat(Color(0.11, 0.16, 0.19), 0.2))
	_sign_board(holder, nam + "Sign", Vector3(0, 2.75, 3.32), sign_tex)
	return holder


func _plant_combo(parent: Node, planter_kind: String, plant_kind: String, pos: Vector3, rot_y: float) -> void:
	## Vaso + planta do kit UUH_Vasos_e_Plantas (UPD-215). soil_top = altura do substrato de cada vaso;
	## a planta entra com o soquete enterrado ~6cm no substrato.
	var planter_paths := {
		"gregorian": ["res://assets/models/goblin_scene_3d/uuh_planter_large_square_gregorian_03.glb", 1.13],
		"low": ["res://assets/models/goblin_scene_3d/uuh_planter_low_round_01.glb", 0.605],
	}
	var plant_paths := {
		"croton": "res://assets/models/goblin_scene_3d/uuh_plant_croton_variegated_02.glb",
		"fern": "res://assets/models/goblin_scene_3d/uuh_plant_fern_cordyline_01.glb",
		"roses": "res://assets/models/goblin_scene_3d/uuh_plant_red_roses_bush_03.glb",
	}
	_zone_check("FurniturePlant", pos)
	var soil_top: float = planter_paths[planter_kind][1]
	_inst(parent, planter_paths[planter_kind][0], "Planter_" + planter_kind, pos, rot_y)
	_inst(parent, plant_paths[plant_kind], "Plant_" + plant_kind, pos + Vector3(0, soil_top + 0.06, 0), rot_y + 0.4)


func _fix_glb_textures(root: Node) -> void:
	## UPD-218 (doc Godot 4.8): materiais importados dos GLBs com repeticao ligada e filtro
	## anisotropico com mipmaps — sem isso, UV>1 corta na borda e pisos em angulo rasante
	## borram/esticam (a "distorcao" vista pelo Mestre). Decais ficam intocados.
	var fixed: int = 0
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for s in range(mi.mesh.get_surface_count()):
			var original: Material = mi.mesh.surface_get_material(s)
			if not (original is StandardMaterial3D):
				continue
			var std := original as StandardMaterial3D
			if std.albedo_texture == null:
				continue
			var rname: String = original.resource_name.to_lower()
			if rname.begins_with("decal_"):
				continue
			var dup := std.duplicate() as StandardMaterial3D
			dup.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			dup.texture_repeat = true
			mi.set_surface_override_material(s, dup)
			fixed += 1
	print("TEXTURE FIX surfaces=", fixed)


func _initialize() -> void:
	var day: bool = OS.get_cmdline_user_args().has("--day")
	var root := Node3D.new()
	root.name = "TestRodoviariaNovaDay" if day else "TestRodoviariaNova"
	_track(root)

	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	if day:  # UPD-210: cena "dia" = POR DO SOL ~17:50 (ordem do Mestre): ceu ambar, sol baixo a oeste
		sky_mat.sky_top_color = Color(0.14, 0.26, 0.52)
		sky_mat.sky_curve = 0.42
		sky_mat.sky_horizon_color = Color(0.88, 0.52, 0.30)
		sky_mat.ground_bottom_color = Color(0.28, 0.21, 0.16)
		sky_mat.ground_horizon_color = Color(0.78, 0.48, 0.30)
	else:  # noite = MEIA-NOITE com lua cheia (disco do ceu escondido: quem brilha e a esfera MoonDisc)
		sky_mat.sun_angle_max = 0.5
		sky_mat.sky_top_color = Color(0.008, 0.02, 0.06)
		sky_mat.sky_horizon_color = Color(0.07, 0.12, 0.18)
		sky_mat.ground_bottom_color = Color(0.01, 0.012, 0.018)
		sky_mat.ground_horizon_color = Color(0.05, 0.08, 0.11)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	if day:
		env.ambient_light_color = Color(0.52, 0.46, 0.40)
		env.ambient_light_energy = 0.58
	else:  # UPD-211: ambiente noturno um pouco mais aberto p/ a luz da lua ler nas superficies
		env.ambient_light_color = Color(0.13, 0.24, 0.32)
		env.ambient_light_energy = 0.55
	env.fog_enabled = true  # fim de tarde e noite combinam com neblina (politica do Mestre, UPD-196)
	env.fog_light_color = Color(0.80, 0.62, 0.45) if day else Color(0.03, 0.07, 0.09)
	env.fog_density = 0.0008 if day else 0.010
	env.fog_sky_affect = 0.12 if day else 0.35
	we.environment = env
	root.add_child(we)
	_track(we)

	var sun := DirectionalLight3D.new()
	if day:  # sol de 17:50: ~13 graus acima do horizonte a WESTE, quente, sombras longas p/ leste (UPD-211: reforçado)
		sun.name = "SunSet1750"
		sun.rotation_degrees = Vector3(-13.0, -95.0, 0.0)
		sun.light_color = Color(1.0, 0.66, 0.38)
		sun.light_energy = 1.75
	else:  # lua cheia: luz fria alta vinda do nordeste (posicao do disco abaixo), 00h (UPD-211: disco maior/brilhante + luz reforçada)
		sun.name = "MoonFull"
		var moon_pos := Vector3(22, 58, -135)
		sun.transform = Transform3D(Basis.looking_at((Vector3.ZERO - moon_pos).normalized(), Vector3.UP), moon_pos)
		sun.light_color = Color(0.75, 0.85, 1.0)
		sun.light_energy = 0.9
		var moon := MeshInstance3D.new()
		moon.name = "MoonDisc"
		var sm := SphereMesh.new()
		sm.radius = 6.5
		sm.height = 13.0
		sm.radial_segments = 24
		sm.rings = 12
		moon.mesh = sm
		moon.position = moon_pos
		var mm := StandardMaterial3D.new()
		mm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mm.disable_fog = true
		mm.albedo_color = Color(1.0, 1.0, 1.0)
		moon.material_override = mm
		root.add_child(moon)
		_track(moon)
	sun.shadow_enabled = true
	root.add_child(sun)
	_track(sun)

	# luzes praticas acesas nos dois horarios (por do sol 17:50 ja acende; meia-noite tambem)
	for spec in [
		["CanopyLightA", Vector3(10, 4.4, 1.5), Color(0.25, 0.85, 0.95), 1.2, 16.0],
		["CanopyLightB", Vector3(32, 4.4, 1.5), Color(0.25, 0.85, 0.95), 1.2, 16.0],
		["HallLight", Vector3(-22, 3.4, 7.0), Color(1.0, 0.82, 0.55), 2.2, 18.0],
	]:
		var omni := OmniLight3D.new()
		omni.name = spec[0]
		omni.position = spec[1]
		omni.light_color = spec[2]
		omni.light_energy = spec[3]
		omni.omni_range = spec[4]
		omni.shadow_enabled = false
		root.add_child(omni)
		_track(omni)

	# ---- TERRENO (UPD-210): malha de grama+terra do pack da Mansao; lote da rodoviaria em placa de
	# concreto; patio interno de asfalto; ruas do desenho do mapa ao redor (ver cabecalho). ----
	var grass_mat := _ground_mat("res://assets/textures/urban/grass_ground_albedo.jpg", 36.0, 24.0, Color(1, 1, 1), 0.95)
	_box(root, "GroundGrass", Vector3(5, -0.07, -10), Vector3(230, 0.14, 150), grass_mat)
	var parcel_mat := _ground_mat("res://assets/textures/urban/sidewalk_slabs_albedo.jpg", 44.0, 15.0, Color(0.92, 0.90, 0.85), 0.9)
	_box(root, "TerminalParcel", Vector3(-0.5, 0.015, 1), Vector3(97, 0.09, 34), parcel_mat)
	var asphalt_mat := _ground_mat("res://assets/textures/urban/asphalt_urban_albedo.jpg", 18.0, 2.0, Color(1, 1, 1), 0.7)
	_box(root, "ApronAsphalt", Vector3(21.5, 0.045, 13.6), Vector3(47, 0.09, 7.2), asphalt_mat)
	for i in range(7):  # linhas divisoras das baias (pintura, nao mobiliario)
		_box(root, "BayLine%d" % i, Vector3(0.5 + float(i) * 6.67, 0.10, 13.2), Vector3(0.14, 0.015, 6.4), _mat(Color(0.72, 0.72, 0.68), 0.6))
	var street_mat := _ground_mat("res://assets/textures/urban/asphalt_urban_albedo.jpg", 26.0, 2.0, Color(1, 1, 1), 0.75)
	var walk_mat := _ground_mat("res://assets/textures/urban/sidewalk_slabs_albedo.jpg", 68.0, 1.0, Color(1, 1, 1), 0.9)
	var dash_mat := _mat(Color(0.80, 0.78, 0.70), 0.6)
	_box(root, "RuaFunileiro", Vector3(0, 0.0, 24), Vector3(170, 0.1, 8), street_mat)
	_box(root, "RuaMataAtlantica", Vector3(0, 0.0, -20), Vector3(170, 0.1, 8), street_mat)
	_box(root, "RuaPalmeira", Vector3(52, 0.0, 1), Vector3(8, 0.1, 58), street_mat)
	_box(root, "RuaBarqueiroSul", Vector3(68, 0.0, 1), Vector3(8, 0.1, 58), street_mat)
	_box(root, "RuaBarqueiroNorte", Vector3(68, 0.0, -48.5), Vector3(8, 0.1, 9), street_mat)
	# tracejado central como decal (UPD-220): trechos entre travessias, sempre no eixo da rua (z=24/-20, x=52/68)
	for a_b in [[-85.0, 48.0], [56.0, 64.0], [72.0, 85.0]]:
		_lane_dashes(root, true, 24.0, a_b[0], a_b[1], 0.065, "LaneFunileiro")
		_lane_dashes(root, true, -20.0, a_b[0], a_b[1], 0.065, "LaneMata")
	for a_b in [[-28.0, -24.0], [-16.0, 20.0], [28.0, 30.0]]:
		_lane_dashes(root, false, 52.0, a_b[0], a_b[1], 0.065, "LanePalmeira")
		_lane_dashes(root, false, 68.0, a_b[0], a_b[1], 0.065, "LaneBarqueiro")
	_lane_dashes(root, false, 68.0, -53.0, -44.0, 0.065, "LaneBarqueiroNorte")
	_lane_dashes(root, false, 68.0, -44.0, -34.0, 0.615, "LanePonte")
	_box(root, "WalkFunileiroSul", Vector3(0, 0.03, 29), Vector3(170, 0.08, 2), walk_mat)
	_box(root, "WalkMataNorte", Vector3(0, 0.03, -25), Vector3(170, 0.08, 2), walk_mat)
	_box(root, "WalkPalmeiraLeste", Vector3(57, 0.03, 1), Vector3(2, 0.08, 58), walk_mat)
	# Avenida Palmito: curva oeste do desenho (segmentos entre pontos, juntando na Rua Mata Atlantica)
	var av_pts: Array[Vector3] = [Vector3(-64, 0, 38), Vector3(-67, 0, 16), Vector3(-67, 0, -2), Vector3(-62, 0, -16), Vector3(-54, 0, -23), Vector3(-44, 0, -24)]
	for i in range(av_pts.size() - 1):
		_road_seg(root, av_pts[i], av_pts[i + 1], 10.0, "AvPalmito%d" % i)
	# rio ao norte + margens + ponte da Rua do Barqueiro (deck, rampas, pilares e guarda-corpos)
	var water_mat := _ground_mat("res://assets/textures/urban/water_river_albedo.jpg", 26.0, 2.0, Color(0.75, 0.92, 1.0), 0.18)
	_box(root, "River", Vector3(31, -0.03, -39), Vector3(183, 0.08, 10), water_mat)
	_box(root, "RiverBankSul", Vector3(31, 0.01, -33.2), Vector3(183, 0.06, 1.6), _mat(Color(0.42, 0.36, 0.26), 0.95))
	_box(root, "RiverBankNorte", Vector3(31, 0.01, -44.8), Vector3(183, 0.06, 1.6), _mat(Color(0.42, 0.36, 0.26), 0.95))
	var bridge_mat := _ground_mat("res://assets/textures/urban/bridge_concrete_albedo.jpg", 3.0, 1.0, Color(1, 1, 1), 0.9)
	_box(root, "BridgeDeck", Vector3(68, 0.42, -39), Vector3(9, 0.35, 12), street_mat)
	var ramp_s := _box(root, "BridgeRampSul", Vector3(68, 0.26, -31.8), Vector3(9, 0.14, 5.2), street_mat)
	ramp_s.rotation.x = 0.10
	var ramp_n := _box(root, "BridgeRampNorte", Vector3(68, 0.26, -46.2), Vector3(9, 0.14, 5.2), street_mat)
	ramp_n.rotation.x = -0.10
	_box(root, "BridgePierO", Vector3(65, -0.1, -39), Vector3(1.4, 1.3, 3.2), bridge_mat)
	_box(root, "BridgePierL", Vector3(71, -0.1, -39), Vector3(1.4, 1.3, 3.2), bridge_mat)
	_box(root, "BridgeRailO", Vector3(63.9, 0.95, -39), Vector3(0.22, 0.55, 12), _mat(Color(0.30, 0.20, 0.16), 0.8))
	_box(root, "BridgeRailL", Vector3(72.1, 0.95, -39), Vector3(0.22, 0.55, 12), _mat(Color(0.30, 0.20, 0.16), 0.8))
	# quarteiroes vizinhos: lotes (verde/ocre como no mapa) + casas esquematicas + os 3 POIs com placa
	var lot_green := _mat(Color(0.30, 0.40, 0.22), 0.95)
	var lot_tan := _mat(Color(0.60, 0.50, 0.33), 0.95)
	var li := 0
	for gx in [62.0, 76.0, 90.0]:
		for gz in [-12.0, 0.0, 12.0]:
			var lm: Material = lot_green if (li % 2 == 0) else lot_tan
			_box(root, "EastLot%d" % li, Vector3(gx, 0.03, gz), Vector3(11, 0.06, 9), lm)
			li += 1
	for sx in [-44.0, -20.0, 4.0, 28.0, 86.0]:
		_box(root, "SouthLot%d" % int(sx), Vector3(sx, 0.03, 40), Vector3(14, 0.06, 10), lot_tan if int(sx) % 3 == 0 else lot_green)
	# UPD-215: casas do kit do Mestre (UUH_casas) substituem as esquematicas — frentes p/ as ruas laterais
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_house_eclectic_interior_exterior_01.glb", "HouseEclecticE", Vector3(88, 0, -8), PI * 0.5)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_house_villa_camisasca_01.glb", "HouseVillaE", Vector3(88, 0, 11), PI * 0.5)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_house_br_solar_claustro_03.glb", "HouseSolarS", Vector3(86, 0, 44), PI)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_house_villa_camisasca_01.glb", "HouseVillaS", Vector3(-20, 0, 40), PI)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_house_eclectic_interior_exterior_01.glb", "HouseEclecticS", Vector3(28, 0, 40), PI)
	_shop(root, "BarSeuRuiz", Vector3(76, 0, -12), -PI * 0.5, Color(0.62, 0.52, 0.40), "res://assets/textures/urban/sign_bar_ruiz.png")
	_shop(root, "MerceariaMacedo", Vector3(62, 0, 40), PI, Color(0.58, 0.62, 0.54), "res://assets/textures/urban/sign_mercearia.png")
	_shop(root, "BarDonaAntonia", Vector3(-54, 0, 38), PI, Color(0.66, 0.54, 0.44), "res://assets/textures/urban/sign_bar_antonia.png")
	# ---- VASOS + PLANTAS (UPD-215): cantos que NAO atrapalham circulacao (nunca no meio da rua) ----
	_plant_combo(root, "gregorian", "roses", Vector3(-21.8, 0.72, 4.55), 0.3)
	_plant_combo(root, "low", "croton", Vector3(-16.3, 0.72, 4.8), 1.1)
	_plant_combo(root, "low", "fern", Vector3(-24.6, 0.72, 4.7), 2.0)
	_plant_combo(root, "gregorian", "fern", Vector3(-42.2, 0.72, 5.1), 0.8)
	_plant_combo(root, "low", "roses", Vector3(44.3, 0.06, -5.6), 1.7)
	_plant_combo(root, "gregorian", "croton", Vector3(-42.2, 0.42, 11.2), 2.4)
	_plant_combo(root, "low", "fern", Vector3(84.0, 0.0, 2.0), 0.5)
	_plant_combo(root, "low", "fern", Vector3(58.3, 0.0, 35.8), 1.3)
	_plant_combo(root, "gregorian", "croton", Vector3(65.7, 0.0, 35.8), 2.8)

	# ---- TERMINAL NOVO (pecas 01..03): origem = origem do schema da plataforma ----
	# plataforma: laje do predio x[-43,-1] z[-13,6]; plataforma leste x[-2,43] z[-6.75,9.75], topo y=0.42.
	_inst(root, TERM + "platform_02.glb", "TerminalPlatform", Vector3(0, 0, 0))
	# predio principal assenta no topo da laje (y=0.42); frente em z=+5.5, fundos em z=-12.5.
	_inst(root, TERM + "building_01.glb", "TerminalBuilding", Vector3(-22, 0.42, -3.5))
	# coberturas 4x: pilares frontais (z local +3) caem EXATO nas ancoras da plataforma (x 4.5+11k, z 4.5).
	for k in range(4):
		_inst(root, TERM + "canopy_module_03.glb", "Canopy%d" % k, Vector3(4.5 + float(k) * 11.0, 0, 1.5))

	# ---- MOBILIA (pecas 04..08) — so nas zonas permitidas ----
	# bancos duplos com lixeiras sob cada modulo de cobertura (centro do passeio, z=1.5, sobre a plataforma)
	for k in range(4):
		var bp := Vector3(4.5 + float(k) * 11.0, 0.42, 1.5)
		_zone_check("FurnitureBench", bp)
		_inst(root, TERM + "bench_bin_04.glb", "Bench%d" % k, bp)
	# guiches DENTRO das 4 cabines (centros x do predio -19/-16/-13/-10 -> mundo -41/-38/-35/-32)
	for i in range(4):
		var gp := Vector3(-41.0 + float(i) * 3.0, 0.72, 3.9)
		_zone_check("FurnitureCounter", gp)
		_inst(root, TERM + "ticket_counter_06.glb", "TicketCounter%d" % i, gp)
	# arquivos: encostados nas paredes internas (turismo + cabine 01)
	_zone_check("FurnitureCabinet", Vector3(-25.75, 0.72, -1.0))
	_inst(root, TERM + "office_cabinet_file_07.glb", "CabinetFile", Vector3(-25.75, 0.72, -1.0))
	_zone_check("FurnitureCabinet", Vector3(-41.0, 0.72, 0.3))
	_inst(root, TERM + "office_cabinet_3drawer_08.glb", "CabinetDrawers", Vector3(-41.0, 0.72, 0.3))
	# cadeiras de funcionario atras dos guiches das cabines 01-02 (funcionario voltado p/ a fachada)
	for i in range(2):
		var cp := Vector3(-41.0 + float(i) * 3.0, 0.72, 2.55)
		_zone_check("FurnitureChair", cp)
		_inst(root, TERM + "office_chair_09.glb", "OfficeChair%d" % i, cp, _randf(-0.3, 0.3))
	# LOJA 01 (conveniencia) montada com as pecas 10-13: gondola na divisoria oeste, cooler ao lado,
	# ilha no centro, checkout em frente a vitrine e cadeira do operador atras do balcao.
	_zone_check("FurnitureShelf", Vector3(-21.9, 0.72, 2.0))
	_inst(root, TERM + "conv_wall_shelf_11.glb", "ConvShelf", Vector3(-21.9, 0.72, 2.0), PI * 0.5)
	_zone_check("FurnitureCooler", Vector3(-21.9, 0.72, -0.9))
	_inst(root, TERM + "conv_cooler_12.glb", "ConvCooler", Vector3(-21.9, 0.72, -0.9), PI * 0.5)
	_zone_check("FurnitureIsland", Vector3(-19.4, 0.72, 1.1))
	_inst(root, TERM + "conv_island_13.glb", "ConvIsland", Vector3(-19.4, 0.72, 1.1))
	_zone_check("FurnitureCheckout", Vector3(-18.8, 0.72, 3.8))
	_inst(root, TERM + "conv_counter_10.glb", "ConvCounter", Vector3(-18.8, 0.72, 3.8), PI)
	_zone_check("FurnitureChair", Vector3(-18.8, 0.72, 4.65))
	_inst(root, TERM + "office_chair_09.glb", "OfficeChairCheckout", Vector3(-18.8, 0.72, 4.65), PI)
	# postes ornamentais: calcadao frontal oeste (topo y=0.25) + ponta leste da plataforma (y=0.42)
	var lamp_spots: Array[Vector3] = [Vector3(-38, 0.42, 13.2), Vector3(-22, 0.42, 13.2), Vector3(-5, 0.42, 9.3), Vector3(42.8, 0.42, 9.0)]
	for i in range(lamp_spots.size()):
		_zone_check("FurnitureLamp", lamp_spots[i])
		_inst(root, TERM + "lamp_post_05.glb", "LampPost%d" % i, lamp_spots[i], float(i) * 0.7)
		if true:  # 17:50 ja e hora de acender os postes
			var lo := OmniLight3D.new()
			lo.name = "LampLight%d" % i
			lo.position = lamp_spots[i] + Vector3(0, 4.4, 0)
			lo.light_color = Color(1.0, 0.81, 0.44)
			lo.light_energy = 1.6
			lo.omni_range = 14.0
			lo.shadow_enabled = false
			root.add_child(lo)
			_track(lo)

	# ---- PLANTADORES (unica vegetacao perto do terminal): calcadao oeste + ponta leste ----
	var planters: Array = [
		[Vector3(-41.0, 0.645, 12.8), Vector3(1.7, 0.45, 0.55)],
		[Vector3(43.8, 0.65, 9.2), Vector3(0.55, 0.45, 1.7)],
	]
	for i in range(planters.size()):
		_box(root, "Planter%d" % i, planters[i][0], planters[i][1], _mat(Color(0.16, 0.12, 0.08), 1.0))
		var pp: Vector3 = planters[i][0] + Vector3(0, 0.23, 0)
		_inst(root, PALM, "PlanterPalm%d" % i, pp, float(i) * 1.3, 0.6)

	# ---- onibus na baia 03 (numeracao do decal da plataforma): encostado na guia, portas p/ o norte ----
	var bus := _inst(root, BUS, "VehicleBus", Vector3(17.2, 0.09, 11.6), PI * 0.5) as Node3D
	if bus != null:
		var cabin := OmniLight3D.new()
		cabin.name = "CabinLight"
		cabin.position = Vector3(0, 2.45, -0.3)
		cabin.light_color = Color(1.0, 0.88, 0.68)
		cabin.light_energy = 2.2
		cabin.omni_range = 7.0
		cabin.shadow_enabled = false
		bus.add_child(cabin)
		_track(cabin)

	# ---- mata de FUNDO (atras do predio) + laterais: os 6 modelos detalhados, girando por posicao ----
	var tree_paths: Array[String] = [PALM, AVOCADO_JOVEM, PAINEIRA, AVOCADO, PALM_ADULTA, PAINEIRA_ADULTA]
	var tree_smin := [1.0, 1.0, 0.68, 0.68, 0.78, 0.52]
	var tree_smax := [1.2, 1.15, 0.82, 0.82, 0.92, 0.65]
	var ti := 0
	# mata ao norte da Rua Mata Atlantica (z -26..-33, entre a calcada e a margem do rio)
	for i in range(13):
		ti += 1
		var tx := -44.0 + float(i) * 7.3 + _randf(-2.0, 2.0)
		var tz := -29.0 + _randf(-1.2, 1.2)
		var mi := (ti - 1) % 6
		var tp := Vector3(tx, 0, tz)
		_zone_check("TreeForest", tp)
		_inst(root, tree_paths[mi], "ForestTree%d" % ti, tp, _randf(0.0, 6.28), _randf(tree_smin[mi], tree_smax[mi]))
	for i in range(3):
		ti += 1
		var mi2 := (ti - 1) % 6
		var tp2 := Vector3(-44.0 + float(i) * 8.0 + _randf(-1.5, 1.5), 0, -31.8 + _randf(-0.8, 0.8))
		_zone_check("TreeForest", tp2)
		_inst(root, tree_paths[mi2], "ForestTree%d" % ti, tp2, _randf(0.0, 6.28), _randf(tree_smin[mi2], tree_smax[mi2]))
	# faixa oeste entre a Avenida Palmito e o lote (x=-50, fora da avenida e do lote)
	for i in range(4):
		ti += 1
		var mil := (ti - 1) % 6
		var tpl := Vector3(-50.5 + _randf(-1.0, 1.0), 0, -10.0 + float(i) * 7.0 + _randf(-1.5, 1.5))
		_zone_check("TreeSide", tpl)
		_inst(root, tree_paths[mil], "SideTree%d" % ti, tpl, _randf(0.0, 6.28), _randf(tree_smin[mil], tree_smax[mil]))

	# ---- fundo distante: predios de cenario detalhados + serra ----
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_tower_01.glb", "SkylineB1", Vector3(-48, 0, -58), 0.15, 0.62)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_gothic_corner_03.glb", "SkylineB2", Vector3(-24, 0, -60), -0.1, 0.72)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_corner_building_02.glb", "SkylineB3", Vector3(0, 0, -57), 0.3, 0.85)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_tower_01.glb", "SkylineB4", Vector3(24, 0, -59), -0.2, 0.5)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_gothic_corner_03.glb", "SkylineB5", Vector3(46, 0, -55), 0.45, 0.6)
	for i in range(2):
		var ridge := MeshInstance3D.new()
		ridge.name = "Ridge%d" % i
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = 1.0
		cone.height = 1.0
		cone.radial_segments = 7
		ridge.mesh = cone
		ridge.position = Vector3(-24.0 + float(i) * 48.0, 0, -68.0 - float(i) * 6.0)
		ridge.scale = Vector3(34.0, 15.0, 11.0)
		ridge.material_override = _mat(Color(0.03, 0.06, 0.09), 1.0)
		root.add_child(ridge)
		_track(ridge)

	# camera padrao: vista geral do conjunto a partir do sudeste
	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.fov = 50.0
	cam.far = 400.0
	root.add_child(cam)
	_track(cam)
	var cam_pos := Vector3(26, 22, 98)
	var cam_tgt := Vector3(2, 2, -10)
	cam.transform = Transform3D(Basis.looking_at((cam_tgt - cam_pos).normalized(), Vector3.UP), cam_pos)
	cam.current = true

	_fix_glb_textures(root)
	_apply_noir_vegetation(root)

	print("ZONE CHECK errors=", _zone_errors)
	for n in _created:
		if n != root:
			n.owner = root
	var packed_scene := PackedScene.new()
	var err: int = packed_scene.pack(root)
	print("pack err=", err)
	if err == OK:
		var out_path: String = "res://scenes/test_rodoviaria_nova_day.tscn" if day else "res://scenes/test_rodoviaria_nova.tscn"
		var serr: int = ResourceSaver.save(packed_scene, out_path)
		print("save err=", serr, " -> ", out_path)
	print("BUILD RODOVIARIA NOVA DONE")
	quit()
