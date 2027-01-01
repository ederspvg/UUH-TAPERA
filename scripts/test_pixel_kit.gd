extends Node3D
## Prova pixel+kit (passo seguinte ao test_pixel_tile): as ruas nascem do
## ESQUELETO da mascara de rua (skeleton.json do gen_pixel_skeleton.py).
## Trechos retos entre divisa e divisa viram pecas rua_reta do kit_builder
## (classe pela largura da mascara, z0/z1 do mapa de altura); regioes de
## juncao sao montadas como runs dentro dos pixels de rua do disco do no.
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua

const PIXEL_DIR := "res://data/tapera_atual/pixel"
const PROOF_DIR := "res://temp_assets/pixel_proof"
const KIT_PATH := "res://scripts/kit_builder.gd"
const RUA_ID := 3
const PONTE_ID := 4

var _w: int = 0
var _classes: PackedByteArray = PackedByteArray()
var _heights: PackedFloat32Array = PackedFloat32Array()
var _margin: float = 25.0
var _size: float = 250.0


func _load_bytes(path: String) -> PackedByteArray:
	var f: FileAccess = FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("[PKIT] nao abriu " + path)
		return PackedByteArray()
	return f.get_buffer(f.get_length())


func _idx(col: int, row: int) -> int:
	return row * _w + col


func _local_x(col_edge: float) -> float:
		return -_margin + col_edge


func _local_z(row_edge: float) -> float:
	return row_edge - (_size + _margin)


func _h_at(colf: float, rowf: float) -> float:
	var fx: float = clampf(colf - 0.5, 0.0, float(_w - 1) - 0.001)
	var fy: float = clampf(rowf - 0.5, 0.0, float(_w - 1) - 0.001)
	var ix: int = int(fx)
	var iy: int = int(fy)
	var tx: float = fx - float(ix)
	var ty: float = fy - float(iy)
	var a: float = _heights[_idx(ix, iy)]
	var b: float = _heights[_idx(ix + 1, iy)]
	var c: float = _heights[_idx(ix, iy + 1)]
	var d: float = _heights[_idx(ix + 1, iy + 1)]
	return lerpf(lerpf(a, b, tx), lerpf(c, d, tx), ty)


func _class_color(cid: int) -> Color:
	match cid:
		0: return Color(0.15, 0.20, 0.16)
		1: return Color(0.0, 0.45, 0.70)
		2: return Color(0.62, 0.70, 0.54)
		3: return Color(0.40, 0.40, 0.40)
		4: return Color(0.59, 0.41, 0.22)
		5: return Color(0.76, 0.70, 0.88)
		6: return Color(0.96, 0.80, 0.65)
		7: return Color(0.84, 0.27, 0.20)
		8: return Color(0.50, 0.64, 0.78)
		9: return Color(0.77, 0.55, 0.24)
		10: return Color(0.49, 0.31, 0.64)
		11: return Color(0.42, 0.31, 0.23)
		_: return Color(0.85, 0.30, 0.85)


func _build_terrain() -> void:
	var terr := MeshInstance3D.new()
	terr.name = "terreno_pixels"
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var step: int = 2
	var gn: int = int(ceil(float(_w) / float(step))) + 1
	var min_y: float = 1e9
	var max_y: float = -1e9
	for j: int in range(gn - 1):
		for i: int in range(gn - 1):
			var pts: Array[Vector3] = []
			var cols: Array[Color] = []
			for corner: Array in [[0, 0], [1, 0], [0, 1], [1, 1]]:
				var cf: float = clampf(float(i + int(corner[0])) * float(step) + 0.5, 0.5, float(_w) - 0.5)
				var rf: float = clampf(float(j + int(corner[1])) * float(step) + 0.5, 0.5, float(_w) - 0.5)
				var vy: float = _h_at(cf, rf)
				min_y = minf(min_y, vy)
				max_y = maxf(max_y, vy)
				pts.append(Vector3(_local_x(cf), vy, _local_z(rf)))
				cols.append(_class_color(int(_classes[_idx(int(cf), int(rf))])))
			for oi: int in [0, 2, 1, 1, 2, 3]:
				tst.set_color(cols[oi])
				tst.set_uv(Vector2(pts[oi].x, pts[oi].z) * 0.25)
				tst.add_vertex(pts[oi])
	tst.generate_normals()
	terr.mesh = tst.commit()
	terr.custom_aabb = AABB(Vector3(-_margin, min_y - 3.0, -(_size + _margin)), Vector3(float(_w), (max_y - min_y) + 6.0, float(_w)))
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = 1.0
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	terr.material_override = mat
	add_child(terr)
	var body := StaticBody3D.new()
	body.name = "ColisaoTerreno"
	var shape := CollisionShape3D.new()
	var hm := HeightMapShape3D.new()
	hm.map_width = gn
	hm.map_depth = gn
	var data := PackedFloat32Array()
	data.resize(gn * gn)
	for j2: int in range(gn):
		for i2: int in range(gn):
			var cf2: float = clampf(float(i2 * step) + 0.5, 0.5, float(_w) - 0.5)
			var rf2: float = clampf(float(j2 * step) + 0.5, 0.5, float(_w) - 0.5)
			data[j2 * gn + i2] = _h_at(cf2, rf2)
	hm.map_data = data
	shape.shape = hm
	shape.scale = Vector3(float(step), 1.0, float(step))
	shape.position = Vector3((_local_x(0.5) + _local_x(float(_w) - 0.5)) * 0.5, 0.0, (_local_z(0.5) + _local_z(float(_w) - 0.5)) * 0.5)
	body.add_child(shape)
	add_child(body)
	print("[PKIT] terreno passo ", step, "m y ", snappedf(min_y, 0.1), "..", snappedf(max_y, 0.1))


func _quad_runs(mask: PackedByteArray, y_off: float, mat: Material, node_name: String) -> int:
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var runs: int = 0
	for r: int in range(_w):
		var c: int = 0
		while c < _w:
			if mask[_idx(c, r)] == 0:
				c += 1
				continue
			var c0: int = c
			while c < _w and mask[_idx(c, r)] != 0:
				c += 1
			var c1: int = c
			var corners: Array[Vector3] = [
				Vector3(_local_x(float(c0)), _h_at(float(c0) + 0.5, float(r) + 0.5) + y_off, _local_z(float(r))),
				Vector3(_local_x(float(c1)), _h_at(float(c1) - 0.5, float(r) + 0.5) + y_off, _local_z(float(r))),
				Vector3(_local_x(float(c0)), _h_at(float(c0) + 0.5, float(r) + 0.5) + y_off, _local_z(float(r + 1))),
				Vector3(_local_x(float(c1)), _h_at(float(c1) - 0.5, float(r) + 0.5) + y_off, _local_z(float(r + 1))),
			]
			for oi: int in [0, 2, 1, 1, 2, 3]:
				tst.set_uv(Vector2(corners[oi].x, corners[oi].z) / 3.6)
				tst.add_vertex(corners[oi])
			runs += 1
	tst.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = tst.commit()
	mi.custom_aabb = AABB(Vector3(-_margin, -200.0, -(_size + _margin)), Vector3(float(_w), 500.0, float(_w)))
	mi.material_override = mat
	add_child(mi)
	return runs


func _probe(label: String, wx: float, wz: float, expect_y: float) -> void:
	var query := PhysicsRayQueryParameters3D.create(Vector3(wx, expect_y + 40.0, wz), Vector3(wx, expect_y - 40.0, wz))
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		print("[PKIT] sonda ", label, " SEM ACERTO (esperado y~", snappedf(expect_y, 0.01), ")")
	else:
		var p: Vector3 = hit.get("position", Vector3.ZERO) as Vector3
		print("[PKIT] sonda ", label, " acerto y=", snappedf(p.y, 0.01), " esperado~", snappedf(expect_y, 0.01))


func _ready() -> void:
	var meta_text: String = FileAccess.get_file_as_string(PIXEL_DIR + "/meta.json")
	var skel_text: String = FileAccess.get_file_as_string(PIXEL_DIR + "/skeleton.json")
	if meta_text.is_empty() or skel_text.is_empty():
		push_error("[PKIT] meta/skeleton nao encontrados em " + PIXEL_DIR)
		get_tree().quit(1)
		return
	var meta: Dictionary = JSON.parse_string(meta_text) as Dictionary
	var skel: Dictionary = JSON.parse_string(skel_text) as Dictionary
	_w = int(meta.get("largura", 0))
	_margin = float(meta.get("margem_m", 25.0))
	var n: int = _w * _w
	_classes = _load_bytes(PIXEL_DIR + "/classes_u8.bin")
	var hbytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/height_f32.bin")
	if _classes.size() != n or hbytes.size() != n * 4:
		push_error("[PKIT] bins com tamanho inesperado")
		get_tree().quit(1)
		return
	var sp := StreamPeerBuffer.new()
	sp.set_data_array(hbytes)
	_heights.resize(n)
	for i: int in range(n):
		_heights[i] = sp.get_float()
	var kit_script: GDScript = load(KIT_PATH) as GDScript
	if kit_script == null or not kit_script.can_instantiate():
		push_error("[PKIT] kit_builder nao carregou")
		get_tree().quit(1)
		return
	var builder: RefCounted = kit_script.new() as RefCounted
	var nodes: Array = skel.get("nos", []) as Array
	var edges: Array = skel.get("arestas", []) as Array
	print("[PKIT] esqueleto nos=", nodes.size(), " arestas=", edges.size(), " stats=", skel.get("stats", {}))
	var fail: Array[String] = []
	if edges.is_empty():
		fail.append("sem arestas no esqueleto")

	_build_terrain()

	# juncoes: discos de pixels de rua ao redor de cada no juncao
	var jmask := PackedByteArray()
	jmask.resize(n)
	var jun_count: int = 0
	for nv: Variant in nodes:
		var nd: Dictionary = nv as Dictionary
		if str(nd.get("tipo", "")) != "juncao":
			continue
		jun_count += 1
		var cc: float = float(nd.get("col", 0.0))
		var rr: float = float(nd.get("row", 0.0))
		var rad: float = float(nd.get("raio_px", 6.0))
		var c0: int = maxi(0, int(cc - rad) - 1)
		var c1: int = mini(_w - 1, int(cc + rad) + 1)
		var r0: int = maxi(0, int(rr - rad) - 1)
		var r1: int = mini(_w - 1, int(rr + rad) + 1)
		for rj: int in range(r0, r1 + 1):
			for cj: int in range(c0, c1 + 1):
				var cid: int = int(_classes[_idx(cj, rj)])
				if cid == RUA_ID or cid == PONTE_ID:
					if Vector2(float(cj) - cc, float(rj) - rr).length() <= rad:
						jmask[_idx(cj, rj)] = 1
	var jmat := StandardMaterial3D.new()
	jmat.albedo_color = Color(0.30, 0.30, 0.30)
	jmat.roughness = 0.95
	jmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var jruns: int = _quad_runs(jmask, 0.03, jmat, "juncoes_pixels")
	print("[PKIT] juncoes=", jun_count, " runs de juncao=", jruns)

	# trechos: pecas do kit ao longo das arestas do esqueleto
	var node_by_id: Dictionary = {}
	for nv2: Variant in nodes:
		var nd2: Dictionary = nv2 as Dictionary
		node_by_id[int(nd2.get("id", -1))] = nd2
	var built: int = 0
	var skipped: int = 0
	var longest_mid: Vector3 = Vector3.ZERO
	var longest_len: float = -1.0
	var probe_pt: Vector3 = Vector3.ZERO
	var probe_y: float = 0.0
	for ev: Variant in edges:
		var ed: Dictionary = ev as Dictionary
		var pts: Array = ed.get("pts", []) as Array
		var widths: Array = ed.get("larguras", []) as Array
		if pts.size() < 2:
			skipped += 1
			continue
		var elen: float = float(ed.get("comprimento_m", 0.0))
		var cum: float = 0.0
		for si: int in range(pts.size() - 1):
			var a: Array = pts[si] as Array
			var b: Array = pts[si + 1] as Array
			var pa := Vector3(float(a[0]), float(a[1]), float(a[2]))
			var pb := Vector3(float(b[0]), float(b[1]), float(b[2]))
			var dx: float = pb.x - pa.x
			var dz: float = pb.z - pa.z
			var seg_len: float = sqrt(dx * dx + dz * dz)
			if seg_len < 1.5:
				skipped += 1
				continue
			var wavg: float = 12.0
			if si < widths.size() and si + 1 < widths.size():
				wavg = (float(widths[si]) + float(widths[si + 1])) * 0.5
			var cls: String = "Rua"
			if wavg >= 17.0:
				cls = "Avenida"
			elif wavg < 9.5:
				cls = "Travessa"
			var de_tipo: String = str((node_by_id.get(int(ed.get("de", -1)), {}) as Dictionary).get("tipo", ""))
			var para_tipo: String = str((node_by_id.get(int(ed.get("para", -1)), {}) as Dictionary).get("tipo", ""))
			var piece: Node3D = builder.call("build_piece", "rua_reta", cls, {
				"length_m": seg_len, "z0": pa.y, "z1": pb.y,
				"uv_offset_m": cum,
				"cap_start_m": 1.2 if si == 0 and de_tipo == "ponta" else 0.0,
				"cap_end_m": 1.2 if si == pts.size() - 2 and para_tipo == "ponta" else 0.0}) as Node3D
			if piece == null:
				skipped += 1
				continue
			var mid: Vector3 = (pa + pb) * 0.5
			piece.position = Vector3(mid.x, 0.0, mid.z)
			piece.rotation.y = atan2(dx, dz)
			piece.name = "rua_e" + str(ed.get("de", "?")) + "_" + str(ed.get("para", "?")) + "_" + str(si)
			add_child(piece)
			built += 1
			cum += seg_len
			if elen > longest_len and si == 0:
				longest_len = elen
				longest_mid = mid
			if probe_pt == Vector3.ZERO and elen > 60.0:
				probe_pt = mid
				probe_y = (pa.y + pb.y) * 0.5
	print("[PKIT] pecas de kit=", built, " segmentos pulados=", skipped)
	if built <= 0:
		fail.append("nenhuma peca de kit montada")

	var mid_y: float = _heights[_idx(_w / 2, _w / 2)]
	var org: Array = meta.get("origem_tile", []) as Array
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

	var view: String = "top"
	for a2: String in OS.get_cmdline_user_args():
		if a2.begins_with("--view="):
			view = a2.trim_prefix("--view=")
	var center := Vector3(125.0, mid_y, -125.0)
	var target: Vector3 = center
	var cam := Camera3D.new()
	cam.fov = 42.0
	match view:
		"overview":
			cam.position = Vector3(125.0, mid_y + 290.0, 130.0)
		"rua":
			target = longest_mid if longest_mid != Vector3.ZERO else center
			cam.position = target + Vector3(30.0, 22.0, 30.0)
		_:
			cam.position = Vector3(125.0, mid_y + 330.0, -108.0)
	add_child(cam)
	cam.look_at(target, Vector3.UP)
	cam.make_current()
	var label := Label3D.new()
	label.text = "PIXKIT %d,%d" % [int(float(org[0])) if org.size() > 0 else 0, int(float(org[1])) if org.size() > 1 else 0]
	label.font_size = 128
	label.pixel_size = 0.06
	label.modulate = Color(1.0, 0.92, 0.45)
	label.outline_size = 12
	label.outline_modulate = Color(0.08, 0.08, 0.08, 0.9)
	label.position = Vector3(125.0, mid_y + 26.0, -125.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(label)

	var autocapture: bool = OS.get_cmdline_user_args().has("--autocapture")
	if autocapture:
		await get_tree().physics_frame
		await get_tree().process_frame
		await get_tree().process_frame
		if probe_pt != Vector3.ZERO:
			_probe("trecho_longo", probe_pt.x, probe_pt.z, probe_y)
		var done: bool = false
		for rr2: int in range(_w / 2, _w):
			if done:
				break
			for cc2: int in range(_w / 2, _w):
				var ii: int = _idx(cc2, rr2)
				var cid2: int = int(_classes[ii])
				if cid2 >= 5 and cid2 <= 11:
					_probe("lote_classe%d" % cid2, _local_x(float(cc2) + 0.5), _local_z(float(rr2) + 0.5), _heights[ii])
					done = true
					break
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(PROOF_DIR))
		var img: Image = get_viewport().get_texture().get_image()
		var err: Error = img.save_png(PROOF_DIR + "/kit_" + view + ".png")
		print("[PKIT] captura err=", err, " size=", img.get_size(), " view=", view)
	if not fail.is_empty():
		push_error("[PKIT] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[PKIT] PASS")
	if autocapture:
		get_tree().quit(0)
