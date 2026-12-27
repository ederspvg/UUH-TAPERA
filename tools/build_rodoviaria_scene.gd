extends SceneTree
## Builder versionado: monta scenes/test_rodoviaria_tapera.tscn (rodoviaria + baldio + ruina + floresta).
## Uso: godot --headless --path . --script res://tools/build_rodoviaria_scene.gd

const KIT := "res://assets/models/kits/rodoviaria_tapera/"
const FLORA := "res://assets/models/flora/"
const LAMP := "res://assets/models/kits/cenji_street/Streetlight_Modern.glb"  # Cenji (uso comercial, ver CENJI_LICENSE.txt)
const CENJI := "res://assets/models/kits/cenji_street/"  # Cenji (uso comercial, ver CENJI_LICENSE.txt)
const VEH := "res://assets/models/kits/reodesuxz_vehicles/"  # reodesuxz (uso comercial, ver REODESUXZ_LICENSE.txt)
const AVOCADO := "res://assets/models/goblin_scene_3d/uuh_tree_avocado_02_adult.glb"  # UPD-194: abacateiro adulto GOBLIN-SCENE-3D
const PAINEIRA := "res://assets/models/goblin_scene_3d/uuh_tree_paineira_01.glb"  # UPD-197: paineira florida GOBLIN-SCENE-3D
const AVOCADO_JOVEM := "res://assets/models/goblin_scene_3d/uuh_tree_avocado_01.glb"  # UPD-198
const PAINEIRA_ADULTA := "res://assets/models/goblin_scene_3d/uuh_tree_paineira_02_adult.glb"  # UPD-198
const PALM := "res://assets/models/goblin_scene_3d/uuh_palm_organic_01.glb"  # UPD-198
const PALM_ADULTA := "res://assets/models/goblin_scene_3d/uuh_palm_organic_02_adult.glb"  # UPD-198

var _created: Array[Node] = []
var _seed: int = 1986


func _randf(a: float, b: float) -> float:
	_seed = (_seed * 1103515245 + 12345) % 2147483648
	return a + (b - a) * (float(_seed % 10000) / 10000.0)


func _mat(color: Color, rough: float = 0.95) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	return m


func _tex_mat(path: String, tint: Color, rough: float = 0.6) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	var tex := load(path) as Texture2D
	if tex != null:
		m.albedo_texture = tex
	m.albedo_color = tint
	m.roughness = rough
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return m


func _track(n: Node) -> Node:
	_created.append(n)
	return n


func _box(parent: Node, name: String, pos: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	if mat != null:
		mi.material_override = mat
	parent.add_child(mi)
	return _track(mi) as MeshInstance3D


func _inst(parent: Node, path: String, name: String, pos: Vector3, rot_y: float = 0.0, scl: float = 1.0) -> Node3D:
	var packed := load(path) as PackedScene
	if packed == null:
		push_error("GLB nao carregou: " + path)
		return null
	var inst := packed.instantiate() as Node3D
	var has_skel: bool = not inst.find_children("*", "Skeleton3D", true, false).is_empty()
	if has_skel:
		inst.name = name
		inst.position = pos
		inst.rotation.y = rot_y
		inst.scale = Vector3.ONE * scl
		parent.add_child(inst)
		return _track(inst) as Node3D
	# Assa GLB estatico em nos PROPRIOS: overrides de material em filhos de instancia
	# externa NAO sao salvos pelo PackedScene.pack() (causa raiz medida no .tscn).
	var holder := Node3D.new()
	holder.name = name
	holder.position = pos
	holder.rotation.y = rot_y
	holder.scale = Vector3.ONE * scl
	parent.add_child(holder)
	_track(holder)
	for mi_node in inst.find_children("*", "MeshInstance3D", true, false):
		var src := mi_node as MeshInstance3D
		if src.mesh == null:
			continue
		var combined: Transform3D = src.transform
		var anc: Node = src.get_parent()
		while anc != null and anc != inst:
			combined = (anc as Node3D).transform * combined
			anc = anc.get_parent()
		var copy := MeshInstance3D.new()
		copy.name = src.name
		copy.mesh = src.mesh
		copy.transform = combined
		holder.add_child(copy)
		_track(copy)
	inst.free()
	return holder


func _apply_noir_vegetation(root: Node) -> void:
	## Aplica o par uuh_noir (mesmo dos personagens) SOMENTE na vegetacao geometrica opaca.
	## Samambaias (alpha) ficam com o material original — o noir e opaco e viraria quadros pretos.
	var toon: Shader = load("res://assets/shaders/uuh_noir_toon.gdshader") as Shader
	var outline: Shader = load("res://assets/shaders/uuh_noir_outline.gdshader") as Shader
	if toon == null:
		push_error("uuh_noir_toon nao carregou")
		return
	var outline_mat := ShaderMaterial.new()
	outline_mat.shader = outline
	outline_mat.set_shader_parameter("outline_width", 0.0015)
	var flat_img := Image.create(4, 4, false, Image.FORMAT_RGB8)
	flat_img.fill(Color(1, 1, 1))
	var flat_white: Texture2D = ImageTexture.create_from_image(flat_img)
	var prefixes: Array[String] = ["ForestTree", "ForestAvocado", "ForestPaineira", "SideTree", "SideAvocado", "PlanterPalm", "PlanterShrub", "Banana", "Ivy", "CrackTuft", "StreetLamp", "Bench", "TrashBin", "Cone", "Vehicle"]
	var targets: Array = []
	for node in root.find_children("*", "Node3D", true, false):
		for p in prefixes:
			if node.name.begins_with(p):
				targets.append(node)
				break
	var applied: int = 0
	var rough_cache: Dictionary = {}
	for tnode in targets:
		for node in (tnode as Node).find_children("*", "MeshInstance3D", true, false):
			var mi := node as MeshInstance3D
			if mi == null or mi.mesh == null:
				continue
			for s in range(mi.mesh.get_surface_count()):
				var original: Material = mi.mesh.surface_get_material(s)
				# Vidro/farois ficam com o material original: o noir (opaco, rough ~1)
				# mataria o especular/reflexo — causa raiz do "vidro sem efeito".
				var rname: String = original.resource_name.to_lower() if original != null else ""
				# UPD-182: vidro/decal/emissivo do onibus GOBLIN-SCENE-3D ficam com o material
				# original (o noir e opaco: mataria a transparencia do vidro e dos decals)
				if rname.contains("glass") or rname.contains("vidro") or rname.contains("headlight") or rname.contains("farol") or rname.contains("taillight") or rname.contains("lanterna") or rname.contains("letreiro") or rname.begins_with("decal_"):
					continue
				if original is StandardMaterial3D:
					var _std := original as StandardMaterial3D
					if _std.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or _std.albedo_color.a < 0.99:
						continue
				var mat := ShaderMaterial.new()
				mat.shader = toon
				mat.next_pass = outline_mat
				mat.set_shader_parameter("rim_color", Color(0.95, 0.62, 0.25, 1.0))
				mat.set_shader_parameter("rim_intensity", 1.3)
				mat.set_shader_parameter("shadow_threshold", 0.34)
				mat.set_shader_parameter("shadow_smoothness", 0.05)
				mat.set_shader_parameter("hatch_strength", 0.85)
				mat.set_shader_parameter("hatch_scale", 1.0)
				mat.set_shader_parameter("hatch_width", 0.20)
				mat.set_shader_parameter("ink_strength", 0.55)
				mat.set_shader_parameter("eye_readability", 0.0)
				var albedo_tex: Texture2D = flat_white
				var rough_tex: Texture2D = flat_white
				var tint := Color(1, 1, 1, 1)
				if original is StandardMaterial3D:
					var std := original as StandardMaterial3D
					if std.albedo_texture != null:
						albedo_tex = std.albedo_texture
					if std.roughness_texture != null:
						rough_tex = std.roughness_texture
					else:
						# textura cinza chapada com o roughness ESCALAR original (paint/vidro nao viram rough=1)
						var rk: String = str(snappedf(std.roughness, 0.05))
						if not rough_cache.has(rk):
							var gimg := Image.create(4, 4, false, Image.FORMAT_RGB8)
							var gv: float = clampf(std.roughness, 0.0, 1.0)
							gimg.fill(Color(gv, gv, gv))
							rough_cache[rk] = ImageTexture.create_from_image(gimg)
						rough_tex = rough_cache[rk]
					if std.normal_texture != null:
						mat.set_shader_parameter("normal_texture", std.normal_texture)
					tint = std.albedo_color
				mat.set_shader_parameter("albedo_texture", albedo_tex)
				mat.set_shader_parameter("roughness_texture", rough_tex)
				mat.set_shader_parameter("albedo_tint", tint)
				mi.set_surface_override_material(s, mat)
				applied += 1
	print("NOIR VEG applied surfaces=", applied, " targets=", targets.size())


func _initialize() -> void:
	# UPD-187: --day gera a variante diurna (test_rodoviaria_tapera_day.tscn) p/ validar shader/modelos de dia
	var day: bool = OS.get_cmdline_user_args().has("--day")
	var root := Node3D.new()
	root.name = "TestRodoviariaTaperaDay" if day else "TestRodoviariaTapera"
	_track(root)

	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	if day:
		sky_mat.sky_top_color = Color(0.20, 0.42, 0.72)
		sky_mat.sky_horizon_color = Color(0.72, 0.83, 0.93)
		sky_mat.ground_bottom_color = Color(0.35, 0.33, 0.28)
		sky_mat.ground_horizon_color = Color(0.62, 0.68, 0.72)
	else:
		sky_mat.sky_top_color = Color(0.01, 0.03, 0.08)
		sky_mat.sky_horizon_color = Color(0.10, 0.16, 0.20)
		sky_mat.ground_bottom_color = Color(0.01, 0.015, 0.02)
		sky_mat.ground_horizon_color = Color(0.06, 0.10, 0.13)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	if day:
		env.ambient_light_color = Color(0.52, 0.62, 0.72)
		env.ambient_light_energy = 0.55  # UPD-195: dia reequilibrado (sol/ambiente lavavam a cena)
	else:
		env.ambient_light_color = Color(0.10, 0.22, 0.26)
		env.ambient_light_energy = 0.5
	env.fog_enabled = not day  # UPD-196: neblina combina com noite/manha/fim de tarde; dia limpo (ordem do Mestre)
	env.fog_light_color = Color(0.62, 0.72, 0.82) if day else Color(0.03, 0.07, 0.09)
	env.fog_density = 0.0028 if day else 0.010
	we.environment = env
	root.add_child(we)
	_track(we)

	var sun := DirectionalLight3D.new()
	sun.name = "SunDay" if day else "SunDusk"
	sun.rotation_degrees = Vector3(-52.0, 35.0, 0.0) if day else Vector3(-48.0, 35.0, 0.0)
	sun.light_color = Color(1.0, 0.95, 0.85) if day else Color(0.55, 0.70, 0.90)
	sun.light_energy = 1.55 if day else 0.75
	sun.shadow_enabled = true
	root.add_child(sun)
	_track(sun)

	# luzes praticas noturnas: sagao ambar, cobertura ciano, letreiro magenta, ruina fria
	for spec in [
		["HallLight", Vector3(-8, 3.2, -18), Color(1.0, 0.82, 0.55), 2.6, 18.0],
		["CanopyLight", Vector3(-8, 2.9, -10.5), Color(0.25, 0.85, 0.95), 1.3, 13.0],
		["SignGlow", Vector3(4.5, 3.4, -8.2), Color(1.0, 0.30, 0.75), 1.1, 9.0],
		["RuinLight", Vector3(15, 3.0, -13), Color(0.65, 0.80, 0.95), 1.0, 12.0],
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

	# probe de reflexao sobre rua/plataforma: da brilho real a pocoes, vidro e paint metalico
	# (sem ele, no gl_compatibility metalico so reflete o ceu escuro e vira mancha preta)
	var probe := ReflectionProbe.new()
	probe.name = "ReflectionProbe"
	probe.position = Vector3(-6, 2.5, -9)
	probe.size = Vector3(20, 5, 12)
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	probe.intensity = 1.0
	probe.max_distance = 60.0
	root.add_child(probe)
	_track(probe)

	# ---- solo em camadas (tops em y=0 / 0.02 / 0.03) ----
	_box(root, "GroundDirt", Vector3(0, -0.05, -6), Vector3(110, 0.1, 80), _mat(Color(0.16, 0.14, 0.10)))
	_box(root, "ApronConcrete", Vector3(-8, -0.04, -13), Vector3(36, 0.12, 22), _mat(Color(0.30, 0.33, 0.34), 0.45))
	_box(root, "RoadAsphalt", Vector3(0, -0.035, -3.5), Vector3(90, 0.13, 7), _mat(Color(0.07, 0.09, 0.10), 0.18))
	_box(root, "Sidewalk", Vector3(0, -0.03, -6.6), Vector3(90, 0.14, 1.6), _mat(Color(0.36, 0.40, 0.40), 0.50))
	_box(root, "TactileStrip", Vector3(0, 0.02, -6.15), Vector3(90, 0.03, 0.4), _mat(Color(0.45, 0.50, 0.10), 0.6))
	for i in range(16):
		_box(root, "RoadDash%d" % i, Vector3(-30.0 + float(i) * 4.0, 0.035, -3.5), Vector3(2.0, 0.015, 0.18), _mat(Color(0.55, 0.56, 0.52), 0.5))
	_box(root, "LotDirt", Vector3(8.5, -0.045, -13), Vector3(17, 0.11, 15), _mat(Color(0.20, 0.16, 0.11)))

	# ---- rodoviaria (centro-esquerda, fundos) ----
	_inst(root, KIT + "rodoviaria_hall.glb", "RodoviariaHall", Vector3(-8, 0.02, -18))
	_inst(root, KIT + "platform_canopy.glb", "PlatformCanopy", Vector3(-8, 0.02, -10.5))
	for i in range(3):
		_inst(root, KIT + "ticket_counter.glb", "TicketCounter%d" % i, Vector3(-13.5 + float(i) * 4.2, 0.17, -20.5))
	for i in range(6):
		var bx := -15.0 + float(i % 3) * 7.0
		var bz := -15.5 - float(i / 3) * 2.2
		_inst(root, CENJI + "Bench_Transit.glb", "Bench%d" % i, Vector3(bx, 0.17, bz), PI)
	_inst(root, KIT + "sign_pylon.glb", "SignPylon", Vector3(4.5, 0.02, -8.2), 0.3)

	# narrativa visual barata: posters na fachada, lixeiras, cones, pocas
	for i in range(3):
		_inst(root, KIT + "poster_panel.glb", "Poster%d" % i, Vector3(-14.5 + float(i) * 6.5, 1.55, -13.02))
	for i in range(2):
		_inst(root, CENJI + "Trash_Bin_Public.glb", "TrashBin%d" % i, Vector3(-15.5 + float(i) * 13.0, 0.02, -8.6), float(i) * 1.2)
	for i in range(4):
		_inst(root, CENJI + "Traffic_Cone_Worn.glb", "Cone%d" % i, Vector3(-16.0 + float(i) * 5.2, 0.03, -7.6), float(i) * 0.8)
	# Poças com reflexo SSR real (raymarch screen/depth, shader CC0 adaptado) —
	# substitui os feixes emissivos falsos removidos a pedido do Mestre.
	var puddle_shader: Shader = load("res://assets/shaders/puddle_ssr.gdshader") as Shader
	var puddle_mat := ShaderMaterial.new()
	puddle_mat.shader = puddle_shader
	puddle_mat.set_shader_parameter("ripple_texture", load("res://assets/textures/puddle_streak_albedo.png") as Texture2D)
	for i in range(6):
		var pud_pos := Vector3(_randf(-18.0, 10.0), 0.034, _randf(-9.0, -1.5))
		var pud_rot: float = _randf(0.0, 6.28)
		var pud := _inst(root, KIT + "puddle.glb", "Puddle%d" % i, pud_pos, pud_rot)
		if pud != null:
			var psx: float = _randf(0.9, 1.8)
			var psz: float = _randf(0.6, 1.1)
			pud.scale = Vector3(psx, 1.0, psz)
			for mi_node in pud.find_children("*", "MeshInstance3D", true, false):
				(mi_node as MeshInstance3D).material_override = puddle_mat

	# veiculos liberados (reodesuxz): onibus na plataforma, sedan/pickup estacionados, moto/scooter
	# UPD-180: onibus GOBLIN-SCENE-3D (schema onibus_rodoviario_t1_v1 + texturas/decals do Mestre) substitui o city_bus
	var bus := _inst(root, "res://assets/models/goblin_scene_3d/onibus_rodoviario_t2.glb", "VehicleBus", Vector3(-13.0, 0.03, -4.6), PI * 0.5) as Node3D
	# UPD-181: farois do onibus com luz real (spots locais; frente local = +Z do holder)
	if bus != null:
		for sx in [-0.88, 0.88]:
			var spot := SpotLight3D.new()
			spot.name = "HeadlightSpot"
			spot.position = Vector3(sx, 1.38, 5.45)
			spot.transform.basis = Basis.looking_at(Vector3(sx * 0.06, -0.20, 1.0).normalized(), Vector3.UP)
			spot.light_color = Color(1.0, 0.93, 0.78)
			spot.light_energy = 3.0
			spot.spot_range = 18.0
			spot.spot_angle = 32.0
			spot.shadow_enabled = false
			bus.add_child(spot)
			_track(spot)
		# UPD-182: luz interna do onibus (salao aceso ve-se atraves do vidro translucido)
		var cabin := OmniLight3D.new()
		cabin.name = "CabinLight"
		cabin.position = Vector3(0, 2.45, -0.3)
		cabin.light_color = Color(1.0, 0.88, 0.68)
		cabin.light_energy = 2.2
		cabin.omni_range = 7.0
		cabin.shadow_enabled = false
		bus.add_child(cabin)
		_track(cabin)
	_inst(root, VEH + "car_sedan.glb", "VehicleSedan", Vector3(9.5, 0.03, -4.9), PI * 0.5 + 0.06)
	_inst(root, VEH + "pickup_truck.glb", "VehiclePickup", Vector3(17.5, 0.03, -5.4), PI * 0.5 - 0.05)
	_inst(root, VEH + "motorbike.glb", "VehicleMotorbike", Vector3(-17.5, 0.02, -8.4), 1.1)
	_inst(root, VEH + "scooter.glb", "VehicleScooter", Vector3(5.8, 0.02, -7.5), 2.2)

	# marcador de escala 1,7 m junto a plataforma
	var cap := MeshInstance3D.new()
	cap.name = "ScaleCapsule1_7m"
	var cm := CapsuleMesh.new()
	cm.radius = 0.18
	cm.height = 1.7
	cm.radial_segments = 12
	cap.mesh = cm
	cap.position = Vector3(-16.5, 0.87, -8.0)
	cap.material_override = _mat(Color(0.10, 0.55, 0.65), 0.6)
	root.add_child(cap)
	_track(cap)

	# ---- predio abandonado (direita, fundos): fachada + miolo + escada ----
	var ruin := Node3D.new()
	ruin.name = "RuinBlock"
	ruin.position = Vector3(15, 0.01, -16)
	root.add_child(ruin)
	_track(ruin)
	_inst(ruin, KIT + "ruin_facade_damaged.glb", "RuinFacade", Vector3(0, 0, 5))
	_box(ruin, "RuinBackWall", Vector3(0, 3.25, -5), Vector3(10, 6.5, 0.35), _mat(Color(0.36, 0.24, 0.19)))
	_box(ruin, "RuinSideL", Vector3(-4.85, 3.25, 0), Vector3(0.35, 6.5, 10.4), _mat(Color(0.36, 0.24, 0.19)))
	_box(ruin, "RuinSideR", Vector3(4.85, 3.25, 0), Vector3(0.35, 6.5, 10.4), _mat(Color(0.33, 0.22, 0.18)))
	_box(ruin, "RuinSlab1", Vector3(0, 3.3, -0.5), Vector3(9.4, 0.25, 7.0), _mat(Color(0.40, 0.38, 0.36)))
	_box(ruin, "RuinSlab2", Vector3(0, 6.55, -0.5), Vector3(9.4, 0.25, 7.0), _mat(Color(0.38, 0.36, 0.34)))
	_inst(ruin, KIT + "ruin_stair.glb", "RuinStair", Vector3(-3.4, 0.0, 1.5), PI * 0.5)
	_inst(ruin, KIT + "rubble_pile.glb", "RuinRubble", Vector3(1.5, 0.0, 2.5), 0.7)
	_inst(ruin, KIT + "graffiti_panel.glb", "RuinGraffiti", Vector3(0.5, 0.35, -4.72))
	_inst(root, KIT + "graffiti_panel.glb", "LotGraffitiWall", Vector3(8.0, 0.01, -19.5), 0.15)

	# ---- terreno baldio entre terminal e ruina ----
	for i in range(4):
		_inst(root, KIT + "fence_broken_4m.glb", "Fence%d" % i, Vector3(1.5 + float(i) * 4.05, 0.01, -6.2), _randf(-0.06, 0.06))
	for i in range(3):
		_inst(root, KIT + "rubble_pile.glb", "LotRubble%d" % i, Vector3(_randf(2.5, 14.0), 0.01, _randf(-16.0, -9.0)), _randf(0.0, 3.0), _randf(0.8, 1.3))
	# samambaias SOMENTE em solo/sombra: base da ruina, lote leste e borda da mata
	for i in range(4):
		_inst(root, FLORA + "fern_atlantic.glb", "RuinFern%d" % i, Vector3(_randf(10.5, 19.5), 0.01, _randf(-11.5, -9.8)), _randf(0.0, 6.28), _randf(0.7, 1.1))
	for i in range(3):
		_inst(root, FLORA + "fern_atlantic.glb", "LotFern%d" % i, Vector3(_randf(12.0, 17.0), 0.01, _randf(-18.0, -11.0)), _randf(0.0, 6.28), _randf(0.8, 1.3))
	for i in range(3):
		_inst(root, FLORA + "fern_atlantic.glb", "EdgeFern%d" % i, Vector3(_randf(-22.0, 22.0), 0.0, _randf(-25.0, -22.5)), _randf(0.0, 6.28), _randf(0.9, 1.4))

	# ---- bananeiras em margens de solo (lote/ruina) ----
	for i in range(4):
		var bx: float = [3.0, 13.5, 19.5, -19.0][i]
		var bz: float = [-17.0, -12.5, -18.5, -12.0][i]
		_inst(root, KIT + "banana_plant.glb", "Banana%d" % i, Vector3(bx, 0.01, bz), _randf(0.0, 6.28), _randf(0.9, 1.3))

	# ---- mata ao fundo + laterais: UPD-198 TODAS as arvores de cenario sao os 6 modelos detalhados
	# (palmeira, abacateiro, paineira x versao normal/adulta), girando por posicao; escalas p/ o porte das vizinhas.
	# Os broadleaf low-poly sairam de cena; palmeiras dos plantadores seguem as organicas (parametro proprio).
	var tree_paths: Array[String] = [PALM, AVOCADO_JOVEM, PAINEIRA, AVOCADO, PALM_ADULTA, PAINEIRA_ADULTA]
	var tree_smin := [1.0, 1.0, 0.68, 0.68, 0.78, 0.52]
	var tree_smax := [1.2, 1.15, 0.82, 0.82, 0.92, 0.65]
	var ti := 0
	for row in range(3):
		for i in range(9):
			ti += 1
			var tx := -34.0 + float(i) * 8.5 + _randf(-2.8, 2.8)
			var tz := -29.0 - float(row) * 7.0 + _randf(-2.0, 2.0)
			var mi := (ti - 1) % 6
			_inst(root, tree_paths[mi], "ForestTree%d" % ti, Vector3(tx, 0, tz), _randf(0.0, 6.28), _randf(tree_smin[mi], tree_smax[mi]))
	for i in range(3):
		ti += 1
		var mil := (ti - 1) % 6
		var mir := ti % 6
		_inst(root, tree_paths[mil], "SideTree%d" % ti, Vector3(_randf(-33.0, -29.0), 0, _randf(-14.0, 2.0)), _randf(0.0, 6.28), _randf(tree_smin[mil], tree_smax[mil]))
		_inst(root, tree_paths[mir], "SideTreeR%d" % ti, Vector3(_randf(29.0, 33.0), 0, _randf(-14.0, 2.0)), _randf(0.0, 6.28), _randf(tree_smin[mir], tree_smax[mir]))

	# ---- fundo distante: predios de cenario detalhados (UPD-204, substituem o skyline chapado) + serra ----
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_tower_01.glb", "SkylineB1", Vector3(-34, 0, -56), 0.15, 0.62)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_gothic_corner_03.glb", "SkylineB2", Vector3(-14, 0, -58), -0.1, 0.72)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_corner_building_02.glb", "SkylineB3", Vector3(4, 0, -55), 0.3, 0.85)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_tower_01.glb", "SkylineB4", Vector3(22, 0, -57), -0.2, 0.5)
	_inst(root, "res://assets/models/goblin_scene_3d/uuh_bg_historic_gothic_corner_03.glb", "SkylineB5", Vector3(38, 0, -52), 0.45, 0.6)
	for i in range(2):
		var ridge := MeshInstance3D.new()
		ridge.name = "Ridge%d" % i
		var cone := CylinderMesh.new()
		cone.top_radius = 0.0
		cone.bottom_radius = 1.0
		cone.height = 1.0
		cone.radial_segments = 7
		ridge.mesh = cone
		ridge.position = Vector3(-20.0 + float(i) * 42.0, 0, -60.0 - float(i) * 6.0)
		ridge.scale = Vector3(30.0, 14.0, 10.0)
		ridge.material_override = _mat(Color(0.03, 0.06, 0.09), 1.0)
		root.add_child(ridge)
		_track(ridge)

	# ---- plantadores da plataforma: palmeiras/arbustos SOMENTE em canteiros ----
	for i in range(3):
		var px := -18.0 + float(i) * 10.0
		_box(root, "Planter%d" % i, Vector3(px, 0.22, -7.7), Vector3(1.7, 0.45, 0.55), _mat(Color(0.16, 0.12, 0.08), 1.0))
	if true:
		# UPD-183: palmeira organica GOBLIN-SCENE-3D (schemas do Mestre validados/completados) substitui palm_tree.glb
		_inst(root, "res://assets/models/goblin_scene_3d/uuh_palm_organic_01.glb", "PlanterPalmL", Vector3(-18.0, 0.52, -7.7), 0.4, 0.62)
		_inst(root, KIT + "flower_shrub.glb", "PlanterShrub", Vector3(-8.0, 0.45, -7.7), 1.2, 0.9)
		_inst(root, "res://assets/models/goblin_scene_3d/uuh_palm_organic_01.glb", "PlanterPalmR", Vector3(2.0, 0.52, -7.7), 2.4, 0.58)

	# ---- hera encostada nas paredes da ruina + tufos em rachaduras/bases ----
	_inst(root, KIT + "ivy_panel.glb", "IvyFacade", Vector3(18.6, 0.01, -10.72))
	_inst(root, KIT + "ivy_panel.glb", "IvySide", Vector3(9.95, 0.01, -16.0), PI * 0.5)
	var tuft_spots := [
		Vector3(-16.5, 0.03, -12.9), Vector3(-9.0, 0.03, -12.9), Vector3(-1.5, 0.03, -12.9), Vector3(6.0, 0.03, -12.9),
		Vector3(3.0, 0.03, -6.05), Vector3(7.0, 0.03, -6.05), Vector3(11.0, 0.03, -6.05), Vector3(15.0, 0.03, -6.05),
		Vector3(11.5, 0.02, -10.6), Vector3(19.0, 0.02, -10.6), Vector3(13.0, 0.04, -8.2), Vector3(17.0, 0.04, -7.4),
	]
	for i in range(tuft_spots.size()):
		_inst(root, KIT + "crack_tuft.glb", "CrackTuft%d" % i, tuft_spots[i], _randf(0.0, 6.28), _randf(0.8, 1.25))

	# ---- paralelepipedos diante da ruina (lenguagem Paranapiacaba) ----
	var cobble_mat := _tex_mat("res://assets/textures/cobble_road_albedo.png", Color(0.75, 0.78, 0.80), 0.55)
	cobble_mat.uv1_scale = Vector3(9.0, 3.0, 1.0)
	_box(root, "CobblePatch", Vector3(15, 0.005, -8.4), Vector3(13, 0.05, 4.2), cobble_mat)

	# postes neon ao longo da rua + cabos aereos simples entre eles
	for i in range(4):
		_inst(root, LAMP, "StreetLamp%d" % i, Vector3(-24.0 + float(i) * 16.0, 0.03, -6.4), PI)
	for i in range(3):
		var cx0 := -16.0 + float(i) * 16.0
		var seg_a := _box(root, "CableA%d" % i, Vector3(cx0, 4.35, -6.4), Vector3(8.2, 0.035, 0.035), _mat(Color(0.02, 0.02, 0.02), 0.8))
		seg_a.rotation.z = 0.045
		var seg_b := _box(root, "CableB%d" % i, Vector3(cx0 + 8.0, 4.35, -6.4), Vector3(8.2, 0.035, 0.035), _mat(Color(0.02, 0.02, 0.02), 0.8))
		seg_b.rotation.z = -0.045

	# camera padrao: vista de chegada diagonal (hero, refe. noturnas)
	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.fov = 42.0
	cam.far = 200.0
	root.add_child(cam)
	_track(cam)
	var cam_pos := Vector3(7.5, 2.1, 3.0)
	var cam_tgt := Vector3(-7.0, 2.3, -15.0)
	cam.transform = Transform3D(Basis.looking_at((cam_tgt - cam_pos).normalized(), Vector3.UP), cam_pos)
	cam.current = true

	_apply_noir_vegetation(root)

	for n in _created:
		if n != root:
			n.owner = root

	var packed_scene := PackedScene.new()
	var err: int = packed_scene.pack(root)
	print("pack err=", err)
	if err == OK:
		var out_path: String = "res://scenes/test_rodoviaria_tapera_day.tscn" if day else "res://scenes/test_rodoviaria_tapera.tscn"
		var serr: int = ResourceSaver.save(packed_scene, out_path)
		print("save err=", serr, " -> ", out_path)
	print("BUILD RODOVIARIA DONE")
	quit()
