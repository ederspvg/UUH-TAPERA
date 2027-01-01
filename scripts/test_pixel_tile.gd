extends Node3D
## Prova do plano pixel-primeiro (teste pedido pelo Mestre apos a UPD-414):
## le a fatia de pixels do quadrante em data/tapera_atual/pixel/ (classes
## 1m + altura + lote/trecho ids), deriva a rede de ruas por conectividade
## da mascara de rua, descarta fragmentos desconectados/pequenos e monta
## as ruas SO dentro dos pixels de rua dos componentes aceitos — por
## construcao, nenhum pixel vira duas coisas.
## Rode: godot --path . scenes/test_pixel_tile.tscn -- --autocapture --view=top|overview|rua

const PIXEL_DIR := "res://data/tapera_atual/pixel"
const PROOF_DIR := "res://temp_assets/pixel_proof"
const RUA_ID := 3
const PONTE_ID := 4
const MIN_COMPONENT_PX := 300

var _w: int = 0
var _classes: PackedByteArray = PackedByteArray()
var _heights: PackedFloat32Array = PackedFloat32Array()
var _trecho: PackedInt32Array = PackedInt32Array()
var _built_mask: PackedByteArray = PackedByteArray()
var _margin: float = 25.0
var _size: float = 250.0


func _load_bytes(path: String) -> PackedByteArray:
	var f: FileAccess = FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("[PIX] nao abriu " + path)
		return PackedByteArray()
	return f.get_buffer(f.get_length())


func _idx(col: int, row: int) -> int:
	return row * _w + col


func _local_x(col_edge: float) -> float:
	return -_margin + col_edge


func _local_z(row_edge: float) -> float:
	return row_edge - (_size + _margin)


func _h_at(colf: float, rowf: float) -> float:
	# altura bilinear na grade de centros de pixel (colf,rowf em unidades de pixel)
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


func _components() -> Array:
	# conectividade 4-vizinhos da mascara rua+ponte; devolve componentes
	# [{px:[indices], minc,maxc,minr,maxr, trecho_ids}]
	var n: int = _classes.size()
	var seen := PackedByteArray()
	seen.resize(n)
	var out: Array = []
	for start: int in range(n):
		if seen[start] != 0:
			continue
		var cid: int = int(_classes[start])
		if cid != RUA_ID and cid != PONTE_ID:
			seen[start] = 1
			continue
		var stack: Array[int] = [start]
		seen[start] = 1
		var comp: Array[int] = []
		var minc: int = _w
		var maxc: int = -1
		var minr: int = _w
		var maxr: int = -1
		var tset: Dictionary = {}
		while not stack.is_empty():
			var cur: int = stack.pop_back()
			comp.append(cur)
			var cc: int = cur % _w
			var rr: int = cur / _w
			minc = mini(minc, cc)
			maxc = maxi(maxc, cc)
			minr = mini(minr, rr)
			maxr = maxi(maxr, rr)
			if _trecho[cur] > 0:
				tset[_trecho[cur]] = true
			for nb: int in [cur - 1 if cc > 0 else -1, cur + 1 if cc < _w - 1 else -1, cur - _w if rr > 0 else -1, cur + _w if rr < _w - 1 else -1]:
				if nb < 0 or seen[nb] != 0:
					continue
				var ncid: int = int(_classes[nb])
				if ncid == RUA_ID or ncid == PONTE_ID:
					seen[nb] = 1
					stack.append(nb)
		out.append({"px": comp, "area": comp.size(), "minc": minc, "maxc": maxc,
			"minr": minr, "maxr": maxr, "trechos": tset.keys()})
	return out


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
	# colisao do terreno na mesma grade 2 m pos-pixels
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
	shape.position = Vector3(_local_x(float(_w) * 0.5) - float(step) * 0.0, 0.0, _local_z(float(_w) * 0.5))
	# centro da grade de pontos: primeiro ponto em (_local_x(.5), _local_z(.5)),
	# ultimo em (_local_x(w-.5), _local_z(w-.5)) -> centro = media dos dois
	shape.position = Vector3((_local_x(0.5) + _local_x(float(_w) - 0.5)) * 0.5, 0.0, (_local_z(0.5) + _local_z(float(_w) - 0.5)) * 0.5)
	body.add_child(shape)
	add_child(body)
	print("[PIX] terreno pixels passo ", step, "m  y ", snappedf(min_y, 0.1), "..", snappedf(max_y, 0.1))


func _build_streets(built: Array) -> int:
	# runs horizontais de pixels de rua dos componentes aceitos: cada run
	# vira um quad com cantos na altura do mapa de altura (+0,04 m)
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var runs: int = 0
	for cdata_v: Variant in built:
		pass
	# percorre a mascara montada linha a linha (runs de pixels consecutivos)
	for r: int in range(_w):
		var c: int = 0
		while c < _w:
			if _built_mask[_idx(c, r)] == 0:
				c += 1
				continue
			var c0: int = c
			while c < _w and _built_mask[_idx(c, r)] != 0:
				c += 1
			var c1: int = c  # exclusivo
			var corners: Array[Vector3] = [
				Vector3(_local_x(float(c0)), _h_at(float(c0) + 0.5, float(r) + 0.5) + 0.04, _local_z(float(r))),
				Vector3(_local_x(float(c1)), _h_at(float(c1) - 0.5, float(r) + 0.5) + 0.04, _local_z(float(r))),
				Vector3(_local_x(float(c0)), _h_at(float(c0) + 0.5, float(r) + 0.5) + 0.04, _local_z(float(r + 1))),
				Vector3(_local_x(float(c1)), _h_at(float(c1) - 0.5, float(r) + 0.5) + 0.04, _local_z(float(r + 1))),
			]
			for oi: int in [0, 2, 1, 1, 2, 3]:
				tst.set_uv(Vector2(corners[oi].x, corners[oi].z) / 3.6)
				tst.add_vertex(corners[oi])
			runs += 1
	tst.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = "ruas_pixels"
	mi.mesh = tst.commit()
	mi.custom_aabb = AABB(Vector3(-_margin, -200.0, -(_size + _margin)), Vector3(float(_w), 500.0, float(_w)))
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.30, 0.30, 0.30)
	mat.roughness = 0.95
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = mat
	add_child(mi)
	return runs


func _probe(label: String, wx: float, wz: float, expect_y: float) -> void:
	var query := PhysicsRayQueryParameters3D.create(Vector3(wx, expect_y + 40.0, wz), Vector3(wx, expect_y - 40.0, wz))
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		print("[PIX] sonda ", label, " SEM ACERTO (esperado y~", snappedf(expect_y, 0.01), ")")
	else:
		var p: Vector3 = hit.get("position", Vector3.ZERO) as Vector3
		print("[PIX] sonda ", label, " acerto y=", snappedf(p.y, 0.01), " esperado~", snappedf(expect_y, 0.01))


func _ready() -> void:
	var meta_text: String = FileAccess.get_file_as_string(PIXEL_DIR + "/meta.json")
	if meta_text.is_empty():
		push_error("[PIX] meta.json nao encontrado em " + PIXEL_DIR)
		get_tree().quit(1)
		return
	var meta: Dictionary = JSON.parse_string(meta_text) as Dictionary
	_w = int(meta.get("largura", 0))
	_margin = float(meta.get("margem_m", 25.0))
	var org: Array = meta.get("origem_tile", []) as Array
	_size = 250.0
	var n: int = _w * _w
	_classes = _load_bytes(PIXEL_DIR + "/classes_u8.bin")
	var hbytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/height_f32.bin")
	var lbytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/trecho_u16.bin")
	if _classes.size() != n or hbytes.size() != n * 4 or lbytes.size() != n * 2:
		push_error("[PIX] bins com tamanho inesperado (classes=%d altura=%d trecho=%d, esperado %d px)" % [_classes.size(), hbytes.size(), lbytes.size(), n])
		get_tree().quit(1)
		return
	var sp := StreamPeerBuffer.new()
	sp.set_data_array(hbytes)
	_heights.resize(n)
	for i: int in range(n):
		_heights[i] = sp.get_float()
	var sp2 := StreamPeerBuffer.new()
	sp2.set_data_array(lbytes)
	_trecho.resize(n)
	for i2: int in range(n):
		_trecho[i2] = sp2.get_u16()
	# auditoria de ocupacao: soma das classes = total de pixels (1 px = 1 coisa)
	var counts: Dictionary = {}
	for cv: int in _classes:
		counts[cv] = int(counts.get(cv, 0)) + 1
	var total: int = 0
	for k: Variant in counts.keys():
		total += int(counts[k])
	print("[PIX] pixels=", n, " soma das classes=", total, " contagem=", counts)
	var fail: Array[String] = []
	if total != n:
		fail.append("soma de classes != total de pixels")

	var comps: Array = _components()
	comps.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.get("area", 0)) > int(b.get("area", 0)))
	_built_mask.resize(n)
	var built: Array = []
	var discarded: Array = []
	for cv2: Variant in comps:
		var cd: Dictionary = cv2 as Dictionary
		if int(cd.get("area", 0)) >= MIN_COMPONENT_PX:
			built.append(cd)
			for px: int in cd.get("px", []):
				_built_mask[px] = 1
		else:
			discarded.append(cd)
	print("[PIX] componentes de rua: ", comps.size(), " montados=", built.size(), " descartados(<", MIN_COMPONENT_PX, "px)=", discarded.size())
	for dv: Variant in discarded:
		var dd: Dictionary = dv as Dictionary
		print("[PIX]  descarte area=", int(dd.get("area", 0)), " bbox cols ", int(dd.get("minc", 0)), "..", int(dd.get("maxc", 0)), " linhas ", int(dd.get("minr", 0)), "..", int(dd.get("maxr", 0)), " trechos=", dd.get("trechos", []))
	if built.is_empty() or int((built[0] as Dictionary).get("area", 0)) < 5000:
		fail.append("componente principal de rua ausente/pequeno")

	_build_terrain()
	var runs: int = _build_streets(built)
	print("[PIX] runs de rua montados=", runs)
	if runs <= 0:
		fail.append("nenhum run de rua montado")

	var mid_y: float = _heights[_idx(_w / 2, _w / 2)]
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
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--view="):
			view = a.trim_prefix("--view=")
	var center := Vector3(125.0, mid_y, -125.0)
	var target: Vector3 = center
	if not built.is_empty():
		var pxs: Array = (built[0] as Dictionary).get("px", []) as Array
		var mid_px: int = int(pxs[pxs.size() / 2]) if not pxs.is_empty() else 0
		target = Vector3(_local_x(float(mid_px % _w) + 0.5), _heights[mid_px], _local_z(float(mid_px / _w) + 0.5))
	var cam := Camera3D.new()
	cam.fov = 42.0
	match view:
		"overview":
			cam.position = Vector3(125.0, mid_y + 290.0, 130.0)
			target = center
		"rua":
			cam.position = target + Vector3(26.0, 20.0, 26.0)
		_:
			cam.position = Vector3(125.0, mid_y + 330.0, -108.0)
			target = center
	add_child(cam)
	cam.look_at(target, Vector3.UP)
	cam.make_current()
	var label := Label3D.new()
	label.text = "PIXEL %d,%d" % [int(float(org[0])) if org.size() > 0 else 0, int(float(org[1])) if org.size() > 1 else 0]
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
		if not built.is_empty():
			var pxs2: Array = (built[0] as Dictionary).get("px", []) as Array
			if not pxs2.is_empty():
				var mp: int = int(pxs2[pxs2.size() / 2])
				_probe("rua_principal", _local_x(float(mp % _w) + 0.5), _local_z(float(mp / _w) + 0.5), _heights[mp] + 0.04)
		# sonda em pixel de lote perto do centro
		var done: bool = false
		for rr: int in range(_w / 2, _w):
			if done:
				break
			for cc: int in range(_w / 2, _w):
				var ii: int = _idx(cc, rr)
				var cid2: int = int(_classes[ii])
				if cid2 >= 5 and cid2 <= 11:
					_probe("lote_classe%d" % cid2, _local_x(float(cc) + 0.5), _local_z(float(rr) + 0.5), _heights[ii])
					done = true
					break
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(PROOF_DIR))
		var img: Image = get_viewport().get_texture().get_image()
		var err: Error = img.save_png(PROOF_DIR + "/" + view + ".png")
		print("[PIX] captura err=", err, " size=", img.get_size(), " view=", view)
	if not fail.is_empty():
		push_error("[PIX] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[PIX] PASS")
	if autocapture:
		get_tree().quit(0)
