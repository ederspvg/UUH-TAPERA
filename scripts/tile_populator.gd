extends Node3D
## tile_populator (1R.4) — le o pacote da planta oficial de Tapera
## (tools/gen_tile_package.py: nos/arestas nodeados, lotes=faces com
## amostras de DEM, grade DEM 5 m, spots) e monta o tile SO com pecas
## do kit_builder assentadas pelo plano do terrain_settlement.
## Coordenadas do pacote (locais do tile): X leste, Z = oy - y (norte = -Z);
## tile proprio x 0..250, z -250..0 (margem de 25 m em volta).
## Uso: godot --path . scenes/test_tile_populator.tscn
##   [-- --autocapture --view=overview|top|juncao|rua|lote|borda --flat
##        --package=res://temp_assets/.../package.json]
## --flat: o mesmo tile com altura constante (teste de montagem sem
## relevo, antes do tile com o DEM real).

const KitBuilderScript := "res://scripts/kit_builder.gd"
const SettlementScript := "res://scripts/terrain_settlement.gd"
## Pasta oficial da planta baixa (UPD-412): data/tapera_atual/ — fica
## ZERADA ate o Mestre ordenar a geracao a partir do CityGenMapPlan atual.
const DEFAULT_PACKAGE := "res://data/tapera_atual/package.json"
const PROOF_DIR := "res://temp_assets/novo_level_1r4/proof"

var _plan: Dictionary = {}
var _settle: RefCounted = null
var _pkg: Dictionary = {}
var _grid: Dictionary = {}
var _flat: bool = false
var _flat_y: float = 0.0
var _edge_class: Dictionary = {}


func _user_arg(prefix: String, fallback: String) -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with(prefix):
			return a.trim_prefix(prefix)
	return fallback


func _terrain_base(x: float, z: float) -> float:
	if _flat:
		return _flat_y
	var step: float = float(_grid.get("step", 5.0))
	var nx: int = int(_grid.get("nx", 0))
	if nx < 2:
		return _flat_y
	var x0: float = float(_grid.get("x0", -25.0))
	var z0: float = float(_grid.get("z0", -275.0))
	var fx: float = clampf((x - x0) / step, 0.0, float(nx - 1) - 0.001)
	var fz: float = clampf((z - z0) / step, 0.0, float(nx - 1) - 0.001)
	var ix: int = int(fx)
	var iz: int = int(fz)
	var values: Array = _grid.get("values", []) as Array
	if iz + 1 >= values.size():
		return _flat_y
	var r0: Array = values[iz] as Array
	var r1: Array = values[iz + 1] as Array
	if ix + 1 >= r0.size():
		return _flat_y
	var tx: float = fx - float(ix)
	var tz: float = fz - float(iz)
	return lerpf(lerpf(float(r0[ix]), float(r0[ix + 1]), tx), lerpf(float(r1[ix]), float(r1[ix + 1]), tx), tz)


func _terrain_h(x: float, z: float) -> float:
	var base: float = _terrain_base(x, z)
	if _plan.is_empty() or _settle == null:
		return base
	return float(_settle.call("ground_height_at", _plan, x, z, base))


func _settlement_data() -> Dictionary:
	var nodes: Dictionary = {}
	var ys: Array[float] = []
	for nid: Variant in (_pkg.get("nodes", {}) as Dictionary).keys():
		var v: Array = (_pkg.get("nodes", {}) as Dictionary)[nid] as Array
		var y: float = float(v[1])
		ys.append(y)
		nodes[str(nid)] = Vector3(float(v[0]), y, float(v[2]))
	ys.sort()
	if not ys.is_empty():
		_flat_y = ys[ys.size() / 2]
	var faces: Array = []
	for fv: Variant in _pkg.get("faces", []):
		var fd: Dictionary = (fv as Dictionary).duplicate()
		# pad de face pelo poligono real do lote (o settlement prefere rect
		# quando existe — bbox de lote diagonal cobria a rua inteira)
		if fd.get("poly", null) is Array and not (fd.get("poly", []) as Array).is_empty():
			fd.erase("rect")
		if _flat:
			var samples: Array = []
			for _i: int in range((fd.get("samples_y", []) as Array).size()):
				samples.append(_flat_y)
			fd["samples_y"] = samples
		faces.append(fd)
	var edges: Array = []
	for ev: Variant in _pkg.get("edges", []):
		var ed: Dictionary = (ev as Dictionary).duplicate()
		_edge_class[str(ed.get("id", ""))] = str(ed.get("class_via", "Rua"))
		edges.append(ed)
	var water: Array = []
	for wv: Variant in _pkg.get("water", []):
		var seg: Array = wv as Array
		if seg.size() >= 2:
			var a: Array = seg[0] as Array
			var b: Array = seg[1] as Array
			water.append([Vector3(float(a[0]), 0.0, float(a[1])), Vector3(float(b[0]), 0.0, float(b[1]))])
	if _flat:
		var fnodes: Dictionary = {}
		for nid2: Variant in nodes.keys():
			var p: Vector3 = nodes[nid2] as Vector3
			fnodes[str(nid2)] = Vector3(p.x, _flat_y, p.z)
		nodes = fnodes
	return {"nodes": nodes, "edges": edges, "faces": faces, "water": water,
		"water_half_width_m": float(_pkg.get("water_half_width_m", 6.0))}


func _mat(color: Color, rough: float = 0.9, tex: Texture2D = null) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	if tex != null:
		m.albedo_texture = tex
		m.texture_repeat = 1
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _box(parent: Node, size: Vector3, pos: Vector3, mat: Material, node_name: String = "box") -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = node_name
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	mi.material_override = mat
	parent.add_child(mi)
	return mi


func _label(parent: Node, text: String, pos: Vector3) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 128
	label.pixel_size = 0.06
	label.modulate = Color(1.0, 0.92, 0.45)
	label.outline_size = 12
	label.outline_modulate = Color(0.08, 0.08, 0.08, 0.9)
	label.position = pos
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)


func _build_terrain() -> MeshInstance3D:
	var terr := MeshInstance3D.new()
	terr.name = "terreno_dem"
	var step: float = float(_grid.get("step", 5.0))
	var nx: int = int(_grid.get("nx", 2))
	var x0: float = float(_grid.get("x0", -25.0))
	var z0: float = float(_grid.get("z0", -275.0))
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var min_y: float = 1e9
	var max_y: float = -1e9
	for j: int in range(nx - 1):
		for i: int in range(nx - 1):
			var pts: Array[Vector3] = []
			for corner: Array in [[0, 0], [1, 0], [0, 1], [1, 1]]:
				var vx: float = x0 + float(i + int(corner[0])) * step
				var vz: float = z0 + float(j + int(corner[1])) * step
				var vy: float = _terrain_h(vx, vz)
				min_y = minf(min_y, vy)
				max_y = maxf(max_y, vy)
				pts.append(Vector3(vx, vy, vz))
			for oi: int in [0, 2, 1, 1, 2, 3]:
				tst.set_uv(Vector2(pts[oi].x, pts[oi].z) * 0.25)
				tst.add_vertex(pts[oi])
	tst.generate_normals()
	terr.mesh = tst.commit()
	terr.custom_aabb = AABB(Vector3(x0, min_y - 3.0, z0), Vector3(step * float(nx), (max_y - min_y) + 6.0, step * float(nx)))
	var tex: Texture2D = load("res://assets/textures/grass_ground_albedo.png") as Texture2D
	terr.material_override = _mat(Color(0.62, 0.82, 0.52), 1.0, tex)
	add_child(terr)
	# colisao do terreno: a mesma grade pos-nivelamento (travessia a pe)
	var body := StaticBody3D.new()
	body.name = "ColisaoTerreno"
	var shape := CollisionShape3D.new()
	var hm := HeightMapShape3D.new()
	hm.map_width = nx
	hm.map_depth = nx
	# HeightMapShape3D nao tem cell_size (so map_width/depth/data): os
	# pontos nascem a 1 m — o passo real vem da escala XZ do no de colisao
	var data := PackedFloat32Array()
	data.resize(nx * nx)
	for j2: int in range(nx):
		for i2: int in range(nx):
			data[j2 * nx + i2] = _terrain_h(x0 + float(i2) * step, z0 + float(j2) * step)
	hm.map_data = data
	shape.shape = hm
	shape.scale = Vector3(step, 1.0, step)
	shape.position = Vector3(x0 + float(nx - 1) * step * 0.5, 0.0, z0 + float(nx - 1) * step * 0.5)
	body.add_child(shape)
	add_child(body)
	print("[POP] terreno ", nx, "x", nx, " passo ", step, "m  y ", snappedf(min_y, 0.1), "..", snappedf(max_y, 0.1))
	return terr


func _build_spot(s: Dictionary) -> void:
	var tipo: String = str(s.get("tipo", ""))
	var x: float = float(s.get("x", 0.0))
	var z: float = float(s.get("z", 0.0))
	var y: float = _terrain_h(x, z)
	var root := Node3D.new()
	root.name = "spot_" + tipo
	root.position = Vector3(x, y, z)
	root.rotation.y = deg_to_rad(float(s.get("yaw_deg", 0.0)))
	add_child(root)
	match tipo:
		"poste_luz", "poste_energia":
			var pole := MeshInstance3D.new()
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.07
			cyl.bottom_radius = 0.10
			cyl.height = 5.5
			pole.mesh = cyl
			pole.position = Vector3(0.0, 2.75, 0.0)
			pole.material_override = _mat(Color(0.16, 0.16, 0.18))
			root.add_child(pole)
			var bulb := MeshInstance3D.new()
			var sph := SphereMesh.new()
			sph.radius = 0.16
			sph.height = 0.32
			bulb.mesh = sph
			bulb.position = Vector3(0.0, 5.5, 0.0)
			var bm := _mat(Color(1.0, 0.85, 0.55))
			bm.emission_enabled = true
			bm.emission = Color(1.0, 0.8, 0.45)
			bulb.material_override = bm
			root.add_child(bulb)
		"arvore_calcada":
			var trunk := MeshInstance3D.new()
			var tc := CylinderMesh.new()
			tc.top_radius = 0.09
			tc.bottom_radius = 0.15
			tc.height = 1.9
			trunk.mesh = tc
			trunk.position = Vector3(0.0, 0.95, 0.0)
			trunk.material_override = _mat(Color(0.32, 0.22, 0.14))
			root.add_child(trunk)
			var canopy := MeshInstance3D.new()
			var sp := SphereMesh.new()
			sp.radius = 1.3
			sp.height = 2.6
			sp.radial_segments = 10
			sp.rings = 6
			canopy.mesh = sp
			canopy.position = Vector3(0.0, 2.9, 0.0)
			canopy.material_override = _mat(Color(0.22, 0.42, 0.18))
			root.add_child(canopy)
		"bueiro":
			_box(root, Vector3(0.7, 0.06, 0.7), Vector3(0.0, 0.03, 0.0), _mat(Color(0.12, 0.12, 0.13)), "bueiro")
		"planter":
			_box(root, Vector3(1.4, 0.45, 0.5), Vector3(0.0, 0.22, 0.0), _mat(Color(0.45, 0.42, 0.38)), "planter")
			_box(root, Vector3(1.3, 0.25, 0.4), Vector3(0.0, 0.55, 0.0), _mat(Color(0.25, 0.45, 0.20)), "planter_verde")
		"banco":
			_box(root, Vector3(1.8, 0.08, 0.45), Vector3(0.0, 0.45, 0.0), _mat(Color(0.35, 0.24, 0.16)), "banco")
			_box(root, Vector3(1.8, 0.5, 0.06), Vector3(0.0, 0.75, -0.22), _mat(Color(0.35, 0.24, 0.16)), "banco_encosto")
			for sx: float in [-0.8, 0.8]:
				_box(root, Vector3(0.08, 0.45, 0.4), Vector3(sx, 0.22, 0.0), _mat(Color(0.15, 0.15, 0.16)), "banco_pe")


func _count_tris(node: Node) -> int:
	var total: int = 0
	if node is MeshInstance3D:
		var mi: MeshInstance3D = node as MeshInstance3D
		if mi.mesh != null:
			for si: int in range(mi.mesh.get_surface_count()):
				var arrays: Array = mi.mesh.surface_get_arrays(si)
				if not arrays.is_empty() and arrays[Mesh.ARRAY_VERTEX] is PackedVector3Array:
					total += (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
	for child: Node in node.get_children():
		total += _count_tris(child)
	return total


func _probe(label: String, x: float, z: float, expect_y: float) -> void:
	var from := Vector3(x, expect_y + 40.0, z)
	var query := PhysicsRayQueryParameters3D.create(from, Vector3(x, expect_y - 40.0, z))
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var hit: Dictionary = space.intersect_ray(query)
	if hit.is_empty():
		print("[POP] sonda ", label, " SEM ACERTO (esperado y~", snappedf(expect_y, 0.01), ")")
	else:
		var p: Vector3 = hit.get("position", Vector3.ZERO) as Vector3
		print("[POP] sonda ", label, " acerto y=", snappedf(p.y, 0.01), " esperado~", snappedf(expect_y, 0.01), " collider=", str((hit.get("collider", null) as Object).get_class()) if hit.get("collider", null) != null else "?")


func _ready() -> void:
	_flat = OS.get_cmdline_user_args().has("--flat")
	var package_path: String = _user_arg("--package=", DEFAULT_PACKAGE)
	var text: String = FileAccess.get_file_as_string(package_path)
	if text.is_empty():
		push_error("[POP] pacote nao encontrado: " + package_path)
		get_tree().quit(1)
		return
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Dictionary):
		push_error("[POP] pacote invalido: " + package_path)
		get_tree().quit(1)
		return
	_pkg = parsed as Dictionary
	_grid = _pkg.get("dem_grid", {}) as Dictionary
	var settle_script: GDScript = load(SettlementScript) as GDScript
	var builder_script: GDScript = load(KitBuilderScript) as GDScript
	if settle_script == null or not settle_script.can_instantiate() or builder_script == null or not builder_script.can_instantiate():
		push_error("[POP] scripts kit/settlement nao carregaram.")
		get_tree().quit(1)
		return
	_settle = settle_script.new() as RefCounted
	var builder: RefCounted = builder_script.new() as RefCounted
	var plan: Dictionary = _settle.call("compute_settlement", _settlement_data()) as Dictionary
	_plan = plan
	var metrics: Dictionary = plan.get("metrics", {}) as Dictionary
	var faces_h: Dictionary = plan.get("face_heights", {}) as Dictionary
	print("[POP] pacote=", package_path, " flat=", _flat)
	print("[POP] metrics=", metrics)
	var fail: Array[String] = []
	if not bool(metrics.get("grade_ok", false)):
		fail.append("grade>0,20")
	if int(metrics.get("piece_count", 0)) <= 0:
		fail.append("sem pecas de rua")
	if int(metrics.get("wall_count", 0)) < 0:
		fail.append("muros negativos (impossivel)")
	if int(metrics.get("walls_over_schema", 0)) > 0:
		print("[POP] AVISO muros acima do schema (4 m): ", int(metrics.get("walls_over_schema", 0)))

	_build_terrain()

	# lotes: SEM plataforma por lote (plataforma_quadra e de quadra, nao de
	# lote — o terreno ja vem nivelado pelos pads de face do plano); muro
	# de frente com portao onde a planta tem frente p/ rua
	var built_lot_walls: int = 0
	for fv: Variant in _pkg.get("faces", []):
		var fd: Dictionary = fv as Dictionary
		var fid: String = str(fd.get("id", ""))
		if not faces_h.has(fid):
			continue
		var fh: float = float(faces_h.get(fid, 0.0))
		var front: Variant = fd.get("front", null)
		if front is Array and (front as Array).size() >= 2:
			var fa: Array = (front as Array)[0] as Array
			var fb: Array = (front as Array)[1] as Array
			var a2 := Vector2(float(fa[0]), float(fa[1]))
			var b2 := Vector2(float(fb[0]), float(fb[1]))
			var flen: float = a2.distance_to(b2)
			if flen > 1.5:
				var tipo: String = str(fd.get("tipo", ""))
				var com_portao: bool = tipo in ["casa", "comercio_pequeno", "predio_residencial", "igreja", "galpao_ativo"]
				var yaw_f: float = atan2(b2.x - a2.x, b2.y - a2.y)
				# segmentos de ate 8 m assentados no terreno (frente longa
				# reta sobre o relevo flutuava/enterrada); portao so no
				# segmento central
				var nseg_f: int = maxi(1, int(ceil(flen / 8.0)))
				var seg_len_f: float = flen / float(nseg_f)
				for si: int in range(nseg_f):
					var t0f: float = (float(si) + 0.5) / float(nseg_f)
					var mid: Vector2 = a2.lerp(b2, t0f)
					var tem_portao: bool = com_portao and si == nseg_f / 2
					var wall: Node3D = builder.call("build_piece", "muro_lote", "", {"length_m": seg_len_f, "height_m": 1.8, "portao_largura_m": 1.4 if tem_portao else 0.0, "portao_desde_m": seg_len_f * 0.5}) as Node3D
					if wall != null:
						wall.position = Vector3(mid.x, _terrain_h(mid.x, mid.y) - 0.15, mid.y)
						wall.rotation.y = yaw_f
						wall.name = "muro_frente_" + fid + "_" + str(si)
						add_child(wall)
						built_lot_walls += 1
	print("[POP] muros de frente=", built_lot_walls, " (lotes no terreno nivelado por pads)")

	# ruas por pecas do plano (fora disco de cruzamento e ponte)
	var built_pieces: int = 0
	var first_piece: Dictionary = {}
	var longest_piece: Dictionary = {}
	var longest_len: float = -1.0
	for pv: Variant in plan.get("pieces", []):
		var p: Dictionary = pv as Dictionary
		if float(p.get("length_m", 0.0)) > longest_len:
			longest_len = float(p.get("length_m", 0.0))
			longest_piece = p
		if bool(p.get("bridge", false)) or bool(p.get("junction_skip", false)):
			continue
		var c: Vector3 = p.get("center", Vector3.ZERO) as Vector3
		var piece: Node3D = builder.call("build_piece", "rua_reta", str(p.get("class_via", "Rua")), {"length_m": float(p.get("length_m", 4.0)), "z0": float(p.get("z0", 0.0)), "z1": float(p.get("z1", 0.0)), "uv_offset_m": float(p.get("uv_offset_m", 0.0)), "cap_start_m": float(p.get("cap_start_m", 0.35)), "cap_end_m": float(p.get("cap_end_m", 0.35))}) as Node3D
		if piece == null:
			continue
		piece.position = Vector3(c.x, 0.0, c.z)
		piece.rotation.y = float(p.get("yaw", 0.0))
		piece.name = "rua_" + str(p.get("edge_id", "")) + "_" + str(p.get("index", 0))
		add_child(piece)
		built_pieces += 1
		if first_piece.is_empty():
			first_piece = p
	print("[POP] pecas de rua montadas=", built_pieces)
	if built_pieces <= 0:
		fail.append("nenhuma peca de rua montada")

	# cruzamentos
	var built_junctions: int = 0
	var main_junction: Dictionary = {}
	for jv: Variant in plan.get("junctions", []):
		var jd: Dictionary = jv as Dictionary
		var jc: Vector3 = jd.get("center", Vector3.ZERO) as Vector3
		var junc: Node3D = builder.call("build_piece", "rua_juncao", "", {"arms": jd.get("arms", []), "z": float(jd.get("height", 0.0)), "raio_m": float(jd.get("radius", 6.25))}) as Node3D
		if junc == null:
			continue
		junc.position = Vector3(jc.x, 0.0, jc.z)
		junc.name = "juncao_" + str(jd.get("node_id", ""))
		add_child(junc)
		built_junctions += 1
		if main_junction.is_empty() or (jd.get("arms", []) as Array).size() > (main_junction.get("arms", []) as Array).size():
			if jc.x >= -10.0 and jc.x <= 260.0 and jc.z >= -260.0 and jc.z <= 10.0:
				main_junction = jd
	print("[POP] cruzamentos montados=", built_junctions)

	# pontes
	var built_bridges: int = 0
	for bv: Variant in plan.get("bridges", []):
		var b: Dictionary = bv as Dictionary
		var cls: String = str(_edge_class.get(str(b.get("edge_id", "")), "Rua"))
		var bridge: Node3D = builder.call("build_piece", "ponte_simples", cls, {"length_m": float(b.get("length_m", 16.0)), "altura_deck_m": float(b.get("deck_y", 1.7))}) as Node3D
		if bridge == null:
			continue
		var bc: Vector3 = b.get("center", Vector3.ZERO) as Vector3
		bridge.position = Vector3(bc.x, 0.0, bc.z)
		bridge.rotation.y = float(b.get("yaw", 0.0))
		bridge.name = "ponte_" + str(b.get("edge_id", ""))
		add_child(bridge)
		built_bridges += 1
	print("[POP] pontes montadas=", built_bridges)

	# muros de arrimo do plano
	var built_walls: int = 0
	for wv: Variant in plan.get("walls", []):
		var w: Dictionary = wv as Dictionary
		var wc: Vector3 = w.get("center", Vector3.ZERO) as Vector3
		var wall2: Node3D = builder.call("build_piece", "muro_arrimo", "", {"length_m": float(w.get("length_m", 4.0)), "height_m": float(w.get("height_m", 1.0)), "z0": float(w.get("base_y", 0.0))}) as Node3D
		if wall2 == null:
			continue
		wall2.position = Vector3(wc.x, 0.0, wc.z)
		wall2.rotation.y = float(w.get("yaw", 0.0))
		wall2.name = "muro_arrimo_" + str(w.get("edge_id", "")) + "_" + str(w.get("piece_index", 0))
		add_child(wall2)
		built_walls += 1
	print("[POP] muros de arrimo montados=", built_walls)

	# spots da planta (provas simples; mobiliario final = etapa propria)
	var built_spots: int = 0
	for sv: Variant in _pkg.get("spots", []):
		_build_spot(sv as Dictionary)
		built_spots += 1
	print("[POP] spots montados=", built_spots)
	print("[POP] tris meshes=", _count_tris(self))

	# luz/ambiente/camera
	var mid_y: float = _flat_y if _flat else _terrain_base(125.0, -125.0)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.90, 0.74)
	sun.light_energy = 1.1
	sun.rotation_degrees = Vector3(-42.0, -24.0, 0.0)
	sun.shadow_enabled = true
	add_child(sun)
	var fill: DirectionalLight3D = DirectionalLight3D.new()
	fill.light_color = Color(0.55, 0.68, 0.95)
	fill.light_energy = 0.4
	fill.rotation_degrees = Vector3(-18.0, 150.0, 0.0)
	add_child(fill)
	var we: WorldEnvironment = WorldEnvironment.new()
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.82, 0.84, 0.86)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.64, 0.66)
	env.ambient_light_energy = 0.55
	we.environment = env
	add_child(we)

	var view: String = _user_arg("--view=", "overview")
	var cam := Camera3D.new()
	cam.fov = 42.0
	var target := Vector3(125.0, mid_y, -125.0)
	match view:
		"top":
			cam.position = Vector3(125.0, mid_y + 330.0, -108.0)
			target = Vector3(125.0, mid_y, -132.0)
		"juncao":
			if not main_junction.is_empty():
				target = main_junction.get("center", target) as Vector3
			cam.position = target + Vector3(30.0, 24.0, 30.0)
		"rua":
			if not longest_piece.is_empty():
				target = longest_piece.get("center", target) as Vector3
			cam.position = target + Vector3(14.0, 8.0, 14.0)
		"lote":
			var done: bool = false
			for fv2: Variant in _pkg.get("faces", []):
				var fd2: Dictionary = fv2 as Dictionary
				if fd2.get("front", null) is Array and faces_h.has(str(fd2.get("id", ""))):
					var r2: Array = fd2.get("rect", []) as Array
					if r2.size() >= 4:
						target = Vector3((float(r2[0]) + float(r2[2])) * 0.5, float(faces_h[str(fd2.get("id", ""))]), (float(r2[1]) + float(r2[3])) * 0.5)
						done = true
						break
			cam.position = target + Vector3(16.0, 10.0, 16.0)
		"borda":
			target = Vector3(125.0, mid_y, 0.0)
			cam.position = Vector3(125.0, mid_y + 55.0, 95.0)
		_:
			cam.position = Vector3(125.0, mid_y + 290.0, 130.0)
			target = Vector3(125.0, mid_y, -125.0)
	add_child(cam)
	cam.look_at(target, Vector3.UP)
	cam.make_current()
	if view == "overview" or view == "top":
		var org: Array = (_pkg.get("tile", {}) as Dictionary).get("origem", []) as Array
		var org_txt: String = "%d,%d" % [int(float(org[0])) if org.size() > 0 else 0, int(float(org[1])) if org.size() > 1 else 0]
		_label(self, "TILE " + org_txt, Vector3(125.0, mid_y + 26.0, -125.0))

	var autocapture: bool = OS.get_cmdline_user_args().has("--autocapture")
	if autocapture:
		await get_tree().physics_frame
		await get_tree().process_frame
		await get_tree().process_frame
		# travessia medida: sonda vertical sobre rua, cruzamento e lote
		if not first_piece.is_empty():
			var fc: Vector3 = first_piece.get("center", Vector3.ZERO) as Vector3
			_probe("rua_" + str(first_piece.get("edge_id", "")), fc.x, fc.z, (float(first_piece.get("z0", 0.0)) + float(first_piece.get("z1", 0.0))) * 0.5)
		if not main_junction.is_empty():
			var jc2: Vector3 = main_junction.get("center", Vector3.ZERO) as Vector3
			_probe("juncao_" + str(main_junction.get("node_id", "")), jc2.x, jc2.z, float(main_junction.get("height", 0.0)))
		# sonda no miolo de um lote com frente: valida a colisao do terreno
		for fv3: Variant in _pkg.get("faces", []):
			var fd3: Dictionary = fv3 as Dictionary
			if fd3.get("front", null) is Array:
				var r3: Array = fd3.get("rect", []) as Array
				if r3.size() >= 4:
					var cx3: float = (float(r3[0]) + float(r3[2])) * 0.5
					var cz3: float = (float(r3[1]) + float(r3[3])) * 0.5
					_probe("lote_" + str(fd3.get("id", "")), cx3, cz3, _terrain_h(cx3, cz3))
				break
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(PROOF_DIR))
		var img: Image = get_viewport().get_texture().get_image()
		var suffix: String = "_flat" if _flat else ""
		var err: Error = img.save_png(PROOF_DIR + "/" + view + suffix + ".png")
		print("[POP] captura err=", err, " size=", img.get_size(), " view=", view, " flat=", _flat)
	if not fail.is_empty():
		push_error("[POP] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[POP] PASS")
	if autocapture:
		get_tree().quit(0)
