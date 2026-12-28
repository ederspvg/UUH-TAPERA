extends SceneTree
## Prova visual + travessia do tile piloto 1.14 (UPD-297), COM janela.
##   godot --path . -s res://tools/probe_novo_level_tile.gd
## Monta: GLB do tile + colisao da fonte 1.13 (caixas orientadas do JSON +
## trimesh do terreno do GLB) + cameras de prova + walker de travessia.
## Coordenadas canonicas (x leste, y norte, z altitude) -> Godot (x, z, -y).

var _frames: int = 0
var _shot_idx: int = 0
var _stage: int = 0
var _cam: Camera3D = null
var _walker: CharacterBody3D = null
var _walk_idx: int = 0
var _tile_ref: Node = null
var _bounds_done: bool = false

const OUT_DIR: String = "res://temp_assets/novo_level_tile/shots/"
const CENTRO: Vector3 = Vector3(1575.0, 4225.0, 42.0)  # canonico (x, y, z)


func _g(c: Vector3) -> Vector3:
	return Vector3(c.x, c.z, -c.y)


func _shot(nome: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(OUT_DIR + nome + ".png"))
	print("[TILE14] shot ", nome)


func _cam_at(canon_pos: Vector3, canon_look: Vector3) -> void:
	_cam.global_position = _g(canon_pos)
	_cam.look_at(_g(canon_look), Vector3.UP)
	_cam.current = true


var _shots: Array = [
	# cameras escolhidas com linha de visada livre medida nos footprints/copas
	["01_overview", Vector3(1740, 4060, 165), CENTRO],
	["02_avenida", Vector3(1640, 4175, 44.0), Vector3(1645, 4225, 42.0)],
	["03_juncao", Vector3(1497.2, 4223.6, 44.8), Vector3(1503.3, 4208.8, 41.8)],
	["04_casa7993", Vector3(1575, 4200, 44.5), Vector3(1578, 4226, 43.0)],
	["05_calcada_meiofio", Vector3(1656, 4204, 43.6), Vector3(1647, 4214, 42.1)],
	["06_casa_obliqua", Vector3(1571.9, 4240.8, 46.5), Vector3(1578, 4226, 43.5)],
]


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var root3d: Node3D = Node3D.new()
	root3d.name = "TileProbe14"
	root.add_child(root3d)

	var we: WorldEnvironment = WorldEnvironment.new()
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.62, 0.70, 0.78)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.78, 0.82)
	env.ambient_light_energy = 0.45
	we.environment = env
	root3d.add_child(we)

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, -38, 0)
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	root3d.add_child(sun)

	var ps: PackedScene = load("res://assets/models/novo_level/tile_1450_4100.glb") as PackedScene
	if ps == null:
		push_error("[TILE14] GLB nao carregou")
		quit(1)
		return
	var tile: Node = ps.instantiate()
	tile.name = "Tile1450_4100"
	root3d.add_child(tile)
	# trimesh de colisao SO no terreno (mesma malha 2 m do GLB, grade 1.3)
	for mi in tile.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name).contains("terreno"):
			(mi as MeshInstance3D).create_trimesh_collision()
			print("[TILE14] trimesh terreno em ", mi.name)
	_tile_ref = tile  # bounds conferidos no 1o _process (fora da arvore aqui)

	_build_collision(root3d)

	_cam = Camera3D.new()
	_cam.far = 3000.0
	root3d.add_child(_cam)

	_walker = load("res://tools/novo_level_walker.gd").new() as CharacterBody3D
	var shape_node: CollisionShape3D = CollisionShape3D.new()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.7
	shape_node.shape = cap
	shape_node.position = Vector3(0, 0.85, 0)
	_walker.add_child(shape_node)
	_walker.visible = false
	root3d.add_child(_walker)


func _build_collision(parent: Node3D) -> void:
	var path: String = ProjectSettings.globalize_path(
		"res://temp_assets/novo_level_colisao/tile_1450_4100/colisao_tile.json")
	var f: FileAccess = FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("[TILE14] colisao_tile.json nao abriu: " + path)
		return
	var data: Variant = JSON.parse_string(f.get_as_text())
	var boxes: Array = data.get("caixas", [])
	var body: StaticBody3D = StaticBody3D.new()
	body.name = "ColisaoFonte113"
	parent.add_child(body)
	for bx in boxes:
		var p0: Array = bx["p0"]
		var p1: Array = bx["p1"]
		var mx: float = (float(p0[0]) + float(p1[0])) / 2.0
		var my: float = (float(p0[1]) + float(p1[1])) / 2.0
		var dx: float = float(p1[0]) - float(p0[0])
		var dy: float = float(p1[1]) - float(p0[1])
		var length: float = Vector2(dx, dy).length()
		if length < 0.05:
			continue
		var dir3: Vector3 = Vector3(dx, 0, -dy).normalized()
		var alt: float = float(bx["altura_m"])
		var cs: CollisionShape3D = CollisionShape3D.new()
		var bs: BoxShape3D = BoxShape3D.new()
		bs.size = Vector3(length, alt, float(bx["espessura_m"]))
		cs.shape = bs
		var basis: Basis = Basis(dir3, Vector3.UP, dir3.cross(Vector3.UP).normalized())
		cs.transform = Transform3D(basis, Vector3(mx, float(bx["z_base_m"]) + alt / 2.0, -my))
		body.add_child(cs)
	print("[TILE14] caixas de colisao=", body.get_child_count())


func _setup_walk(idx: int) -> bool:
	_walker.visible = true
	match idx:
		0:  # rua: Av. Santo Ivo, eixo x=1645 p/ norte canonico (+y = -z Godot)
			_walker.global_position = _g(Vector3(1645, 4195, 43.4))
			_walker.call("begin", "rua_avenida_norte", 0, Vector3(0, 0, -1), 150)
		1:  # meio-fio: do eixo da avenida p/ leste (calcada dir x>=1650,3)
			_walker.global_position = _g(Vector3(1645, 4217.6, 43.3))
			_walker.call("begin", "meio_fio_leste", 1, Vector3(1, 0, 0), 120)
		2:  # parede: lote 7993 (malha promovida UPD-298), parede x=1583,29, inicio ~1,7 m fora, anda -x
			_walker.global_position = _g(Vector3(1585.0, 4227.0, 43.2))
			_walker.set("ref_pos", _g(Vector3(1583.29, 4227.0, 41.5 + 3.2)))
			_walker.call("begin", "parede_bloqueia", 2, Vector3(-1, 0, 0), 120)
		3:  # interior: ponto dentro do footprint 7993, anda +x 1 s (livre)
			_walker.global_position = _g(Vector3(1575.7, 4226.0, 43.2))
			_walker.call("begin", "interior_livre", 3, Vector3(1, 0, 0), 60)
		_:
			return false
	return true


func _process(_delta: float) -> bool:
	_frames += 1
	if not _bounds_done and _frames >= 5 and _tile_ref != null:
		_bounds_done = true
		var bounds: AABB = AABB()
		var first: bool = true
		for mi in _tile_ref.find_children("*", "MeshInstance3D", true, false):
			var a: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
			if first:
				bounds = a
				first = false
			else:
				bounds = bounds.merge(a)
		print("[TILE14] bounds Godot pos=", bounds.position, " size=", bounds.size)
	if _stage == 0:
		if _shot_idx < _shots.size():
			if _frames == 1:
				var s: Array = _shots[_shot_idx]
				_cam_at(s[1], s[2])
			elif _frames >= 30:
				_shot(_shots[_shot_idx][0])
				_shot_idx += 1
				_frames = 0
		else:
			_stage = 1
			_frames = 0
	elif _stage == 1:
		if _frames >= 30:
			if _setup_walk(_walk_idx):
				_walk_idx += 1
				_stage = 2
				_frames = 0
			else:
				print("[TILE14 DONE]")
				quit(0)
	elif _stage == 2:
		if bool(_walker.get("done")) and _frames >= 20:
			_stage = 1
			_frames = 0
			_walker.set("active", false)
	return false
