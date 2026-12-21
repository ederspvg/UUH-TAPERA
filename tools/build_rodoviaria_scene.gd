extends SceneTree
## Builder versionado: monta scenes/test_rodoviaria_tapera.tscn (rodoviaria + baldio + ruina + floresta).
## Uso: godot --headless --path . --script res://tools/build_rodoviaria_scene.gd

const KIT := "res://assets/models/kits/rodoviaria_tapera/"
const FLORA := "res://assets/models/flora/"
const LAMP := "res://assets/models/kits/cidade_osasco/streetlamp_neon.glb"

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
	inst.name = name
	inst.position = pos
	inst.rotation.y = rot_y
	inst.scale = Vector3.ONE * scl
	parent.add_child(inst)
	return _track(inst) as Node3D


func _initialize() -> void:
	var root := Node3D.new()
	root.name = "TestRodoviariaTapera"
	_track(root)

	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.05, 0.08, 0.14)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.35, 0.42, 0.58)
	env.ambient_light_energy = 0.9
	env.fog_enabled = true
	env.fog_light_color = Color(0.10, 0.14, 0.20)
	env.fog_density = 0.006
	we.environment = env
	root.add_child(we)
	_track(we)

	var sun := DirectionalLight3D.new()
	sun.name = "SunDusk"
	sun.rotation_degrees = Vector3(-38.0, -125.0, 0.0)
	sun.light_color = Color(1.0, 0.72, 0.45)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	root.add_child(sun)
	_track(sun)

	# luzes internas de teste (sagao + ruina) — blockout precisa ler o interior
	for spec in [["HallLight", Vector3(-8, 3.2, -18), 2.2], ["RuinLight", Vector3(15, 3.0, -13), 1.4]]:
		var omni := OmniLight3D.new()
		omni.name = spec[0]
		omni.position = spec[1]
		omni.light_color = Color(1.0, 0.85, 0.62)
		omni.light_energy = spec[2]
		omni.omni_range = 16.0
		omni.shadow_enabled = false
		root.add_child(omni)
		_track(omni)

	# ---- solo em camadas (tops em y=0 / 0.02 / 0.03) ----
	_box(root, "GroundDirt", Vector3(0, -0.05, -6), Vector3(110, 0.1, 80), _mat(Color(0.16, 0.14, 0.10)))
	_box(root, "ApronConcrete", Vector3(-8, -0.04, -13), Vector3(36, 0.12, 22), _mat(Color(0.32, 0.32, 0.31)))
	_box(root, "RoadAsphalt", Vector3(0, -0.035, -3.5), Vector3(90, 0.13, 7), _mat(Color(0.09, 0.09, 0.10)))
	_box(root, "Sidewalk", Vector3(0, -0.03, -6.6), Vector3(90, 0.14, 1.6), _mat(Color(0.38, 0.37, 0.35)))
	_box(root, "LotDirt", Vector3(8.5, -0.045, -13), Vector3(17, 0.11, 15), _mat(Color(0.20, 0.16, 0.11)))

	# ---- rodoviaria (centro-esquerda, fundos) ----
	_inst(root, KIT + "rodoviaria_hall.glb", "RodoviariaHall", Vector3(-8, 0.02, -18))
	_inst(root, KIT + "platform_canopy.glb", "PlatformCanopy", Vector3(-8, 0.02, -10.5))
	for i in range(3):
		_inst(root, KIT + "ticket_counter.glb", "TicketCounter%d" % i, Vector3(-13.5 + float(i) * 4.2, 0.17, -20.5))
	for i in range(6):
		var bx := -15.0 + float(i % 3) * 7.0
		var bz := -15.5 - float(i / 3) * 2.2
		_inst(root, KIT + "waiting_bench.glb", "Bench%d" % i, Vector3(bx, 0.17, bz), PI)
	_inst(root, KIT + "sign_pylon.glb", "SignPylon", Vector3(4.5, 0.02, -8.2), 0.3)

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

	# ---- terreno baldio entre terminal e ruina ----
	for i in range(4):
		_inst(root, KIT + "fence_broken_4m.glb", "Fence%d" % i, Vector3(1.5 + float(i) * 4.05, 0.01, -6.2), _randf(-0.06, 0.06))
	for i in range(3):
		_inst(root, KIT + "rubble_pile.glb", "LotRubble%d" % i, Vector3(_randf(2.5, 14.0), 0.01, _randf(-16.0, -9.0)), _randf(0.0, 3.0), _randf(0.8, 1.3))
	for i in range(12):
		_inst(root, FLORA + "fern_atlantic.glb", "LotFern%d" % i, Vector3(_randf(1.0, 17.0), 0.01, _randf(-19.0, -7.0)), _randf(0.0, 6.28), _randf(0.8, 1.6))

	# ---- floresta ao fundo + laterais ----
	var tree_paths := [FLORA + "tree_atlantic_v1.glb", FLORA + "tree_atlantic_v2.glb", FLORA + "tree_atlantic_v3.glb"]
	var ti := 0
	for row in range(3):
		for i in range(7):
			ti += 1
			var tx := -27.0 + float(i) * 9.0 + _randf(-2.0, 2.0)
			var tz := -27.0 - float(row) * 6.0 + _randf(-1.5, 1.5)
			_inst(root, tree_paths[ti % 3], "ForestTree%d" % ti, Vector3(tx, 0, tz), _randf(0.0, 6.28), _randf(0.9, 1.5))
	for i in range(4):
		ti += 1
		_inst(root, tree_paths[ti % 3], "SideTree%d" % ti, Vector3(_randf(-34.0, -30.0), 0, _randf(-14.0, 2.0)), _randf(0.0, 6.28), _randf(0.9, 1.4))
		_inst(root, tree_paths[(ti + 1) % 3], "SideTreeR%d" % ti, Vector3(_randf(30.0, 34.0), 0, _randf(-14.0, 2.0)), _randf(0.0, 6.28), _randf(0.9, 1.4))

	# postes neon ao longo da rua
	for i in range(4):
		_inst(root, LAMP, "StreetLamp%d" % i, Vector3(-24.0 + float(i) * 16.0, 0.03, -6.4), PI)

	# camera padrao (frontal do terminal)
	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.fov = 42.0
	cam.far = 200.0
	root.add_child(cam)
	_track(cam)
	var cam_pos := Vector3(0.0, 3.4, 18.0)
	var cam_tgt := Vector3(0.0, 2.2, -14.0)
	cam.transform = Transform3D(Basis.looking_at((cam_tgt - cam_pos).normalized(), Vector3.UP), cam_pos)
	cam.current = true

	for n in _created:
		if n != root:
			n.owner = root

	var packed_scene := PackedScene.new()
	var err: int = packed_scene.pack(root)
	print("pack err=", err)
	if err == OK:
		var serr: int = ResourceSaver.save(packed_scene, "res://scenes/test_rodoviaria_tapera.tscn")
		print("save err=", serr, " -> res://scenes/test_rodoviaria_tapera.tscn")
	print("BUILD RODOVIARIA DONE")
	quit()
