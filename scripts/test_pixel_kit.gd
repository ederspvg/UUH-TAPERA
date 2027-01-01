extends Node3D
## Prova pixel+kit v4 (UPD-420): SUPERFICIE UNICA nascida da mascara.
## - Asfalto: grade de 1 m so nos pixels aceitos, altura bilinear do mapa.
## - Calcada/meio-fio/sarjeta: faixas entre iso-linhas do campo de distancia
##   exato (marching squares por celula), mesma funcao de altura + dz.
## - Saia externa na divisa; terreno 1 m com vao sob a mascara (sem dentes).
## - Colisao: heightfield do mesmo datum com degrau das faixas.
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua|ne|centro|oeste

const PIXEL_DIR := "res://data/tapera_atual/pixel"
const PROOF_DIR := "res://temp_assets/pixel_proof"
const KIT_PATH := "res://scripts/kit_builder.gd"
const RUA_ID := 3
const PONTE_ID := 4

var _w: int = 0
var _classes: PackedByteArray = PackedByteArray()
var _heights: PackedFloat32Array = PackedFloat32Array()
var _heights_street: PackedFloat32Array = PackedFloat32Array()
var _heights_soft: PackedFloat32Array = PackedFloat32Array()
var _edt: PackedFloat32Array = PackedFloat32Array()
var _margin: float = 25.0
var _size: float = 250.0
var _comp: PackedInt32Array = PackedInt32Array()
var _comp_sw: Dictionary = {}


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


func _bilinear(arr: PackedFloat32Array, colf: float, rowf: float) -> float:
	var fx: float = clampf(colf - 0.5, 0.0, float(_w - 1) - 0.001)
	var fy: float = clampf(rowf - 0.5, 0.0, float(_w - 1) - 0.001)
	var ix: int = int(fx)
	var iy: int = int(fy)
	var tx: float = fx - float(ix)
	var ty: float = fy - float(iy)
	var a: float = arr[_idx(ix, iy)]
	var b: float = arr[_idx(ix + 1, iy)]
	var c: float = arr[_idx(ix, iy + 1)]
	var d: float = arr[_idx(ix + 1, iy + 1)]
	return lerpf(lerpf(a, b, tx), lerpf(c, d, tx), ty)


func _h_at(colf: float, rowf: float) -> float:
	return _bilinear(_heights, colf, rowf)


func _hs_at(colf: float, rowf: float) -> float:
	return _bilinear(_heights_street, colf, rowf)


func _hsoft_at(colf: float, rowf: float) -> float:
	return _bilinear(_heights_soft, colf, rowf)


func _h_world(wx: float, wz: float) -> float:
	return _h_at(wx + _margin, wz + _size + _margin)


func _hs_world(wx: float, wz: float) -> float:
	return _hs_at(wx + _margin, wz + _size + _margin)


func _nrm_at(wx: float, wz: float) -> Vector3:
	var e: float = 0.75
	var dx: float = (_hs_world(wx + e, wz) - _hs_world(wx - e, wz)) / (2.0 * e)
	var dz: float = (_hs_world(wx, wz + e) - _hs_world(wx, wz - e)) / (2.0 * e)
	return Vector3(-dx, 1.0, -dz).normalized()


func _nrm_soft_at(wx: float, wz: float) -> Vector3:
	var e: float = 1.5
	var dx: float = (_hsoft_at(wx + _margin + e, wz + _size + _margin) - _hsoft_at(wx + _margin - e, wz + _size + _margin)) / (2.0 * e)
	var dz: float = (_hsoft_at(wx + _margin, wz + _size + _margin + e) - _hsoft_at(wx + _margin, wz + _size + _margin - e)) / (2.0 * e)
	return Vector3(-dx, 1.0, -dz).normalized()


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


func _band_dz(edt_v: float, sw: float) -> float:
	if edt_v <= sw + 0.25:
		return 0.15
	if edt_v <= sw + 0.75:
		return -0.02
	return 0.0


func _build_terrain() -> void:
	# malha 1 m (alinhada ao pixel: vao sob a rua sem dentes); colisao no
	# mesmo datum com o degrau das faixas somado nos pixels de rua
	var terr := MeshInstance3D.new()
	terr.name = "terreno_pixels"
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var gn: int = _w + 1
	var min_y: float = 1e9
	var max_y: float = -1e9
	for r: int in range(_w):
		for c: int in range(_w):
			var cid: int = int(_classes[_idx(c, r)])
			var corners_e: Array = [[0, 0], [1, 0], [0, 1], [1, 1]]
			var pts: Array[Vector3] = []
			var cols: Array[Color] = []
			for corner: Array in corners_e:
				var cf: float = float(c + int(corner[0]))
				var rf: float = float(r + int(corner[1]))
				var vy: float = _hsoft_at(cf, rf)
				min_y = minf(min_y, vy)
				max_y = maxf(max_y, vy)
				pts.append(Vector3(_local_x(cf), vy, _local_z(rf)))
				var cc2: int = clampi(c + int(corner[0]), 0, _w - 1)
				var rr2: int = clampi(r + int(corner[1]), 0, _w - 1)
				cols.append(_class_color(int(_classes[_idx(cc2, rr2)])))
			if cid == RUA_ID or cid == PONTE_ID:
				continue
			for oi: int in [0, 1, 2, 0, 2, 3]:
				tst.set_color(cols[oi])
				tst.set_uv(Vector2(pts[oi].x, pts[oi].z) * 0.25)
				tst.set_normal(_nrm_soft_at(pts[oi].x, pts[oi].z))
				tst.add_vertex(pts[oi])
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
			var cf2: float = clampf(float(i2), 0.5, float(_w) - 0.5)
			var rf2: float = clampf(float(j2), 0.5, float(_w) - 0.5)
			var yv: float = _h_at(cf2, rf2)
			var ci2: int = clampi(i2, 0, _w - 1)
			var ri2: int = clampi(j2, 0, _w - 1)
			var ii2: int = _idx(ci2, ri2)
			var cid2: int = int(_classes[ii2])
			if cid2 == RUA_ID or cid2 == PONTE_ID:
				var sw_c: float = float(_comp_sw.get(_comp[ii2], 2.0))
				yv = _hs_at(cf2, rf2) + _band_dz(_edt[ii2], sw_c)
			data[j2 * gn + i2] = yv
	hm.map_data = data
	shape.shape = hm
	shape.position = Vector3((_local_x(0.5) + _local_x(float(_w) - 0.5)) * 0.5, 0.0, (_local_z(0.5) + _local_z(float(_w) - 0.5)) * 0.5)
	body.add_child(shape)
	add_child(body)
	print("[PKIT] terreno 1m y ", snappedf(min_y, 0.1), "..", snappedf(max_y, 0.1))


func _accepted(edges: Array) -> PackedInt32Array:
	# componentes 4-conexas tocadas pelo esqueleto + largura de calcada por comp
	var n: int = _w * _w
	_comp.resize(n)
	_comp.fill(-1)
	var stack: PackedInt32Array = PackedInt32Array()
	var ncomp: int = 0
	for start: int in range(n):
		var cid0: int = int(_classes[start])
		if (cid0 != RUA_ID and cid0 != PONTE_ID) or _comp[start] >= 0:
			continue
		stack.clear()
		stack.append(start)
		_comp[start] = ncomp
		while not stack.is_empty():
			var cur: int = stack[stack.size() - 1]
			stack.resize(stack.size() - 1)
			var cc: int = cur % _w
			var rr2: int = cur / _w
			for nb: Array in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var nc: int = cc + int(nb[0])
				var nr: int = rr2 + int(nb[1])
				if nc < 0 or nr < 0 or nc >= _w or nr >= _w:
					continue
				var ni: int = _idx(nc, nr)
				if _comp[ni] >= 0:
					continue
				var cidn: int = int(_classes[ni])
				if cidn == RUA_ID or cidn == PONTE_ID:
					_comp[ni] = ncomp
					stack.append(ni)
		ncomp += 1
	var accepted: Dictionary = {}
	for ev: Variant in edges:
		var ed: Dictionary = ev as Dictionary
		for pv: Variant in ed.get("pts", []) as Array:
			var pa: Array = pv as Array
			var cc2: int = clampi(int(round(float(pa[0]) + _margin - 0.5)), 0, _w - 1)
			var rr3: int = clampi(int(round(float(pa[2]) + _size + _margin - 0.5)), 0, _w - 1)
			var ci: int = _comp[_idx(cc2, rr3)]
			if ci >= 0:
				accepted[ci] = true
	var out := PackedInt32Array()
	out.resize(n)
	out.fill(-1)
	var max_edt: Dictionary = {}
	var tot_px: int = 0
	var rej_px: int = 0
	for i: int in range(n):
		if _comp[i] >= 0 and accepted.has(_comp[i]):
			out[i] = _comp[i]
			tot_px += 1
			max_edt[_comp[i]] = maxf(float(max_edt.get(_comp[i], 0.0)), _edt[i])
		elif _comp[i] >= 0:
			rej_px += 1
	for ci2: Variant in accepted.keys():
		_comp_sw[int(ci2)] = clampf(float(max_edt.get(int(ci2), 4.0)) * 0.22, 1.2, 3.0)
	print("[PKIT] mascara: componentes=", ncomp, " aceitos_px=", tot_px, " rejeitados_px=", rej_px, " sw=", _comp_sw)
	return out


func _tool_for(tools: Dictionary, mat_id: String) -> SurfaceTool:
	if not tools.has(mat_id):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[mat_id] = st
	return tools[mat_id] as SurfaceTool


func _clip_half(poly: Array, vals: Array, t: float, keep_ge: bool) -> Array:
	var out_p: Array = []
	var out_v: Array = []
	var nn: int = poly.size()
	if nn == 0:
		return [out_p, out_v]
	for i: int in range(nn):
		var cur_p: Vector2 = poly[i] as Vector2
		var cur_v: float = float(vals[i])
		var prev_p: Vector2 = poly[(i + nn - 1) % nn] as Vector2
		var prev_v: float = float(vals[(i + nn - 1) % nn])
		var cur_in: bool = cur_v >= t if keep_ge else cur_v < t
		var prev_in: bool = prev_v >= t if keep_ge else prev_v < t
		if cur_in != prev_in:
			var tt: float = 0.0
			if absf(cur_v - prev_v) > 1e-9:
				tt = (t - prev_v) / (cur_v - prev_v)
			out_p.append(prev_p.lerp(cur_p, tt))
			out_v.append(t)
		if cur_in:
			out_p.append(cur_p)
			out_v.append(cur_v)
	return [out_p, out_v]


func _build_street_surface(builder: RefCounted, comp_of: PackedInt32Array) -> void:
	var n: int = _w * _w
	# --- asfalto: grade 1 m nos pixels aceitos (datum bilinear + 0,02)
	# (textura catalogada e mosaico rachado de alto contraste: em UV planar
	# vira losangos; prova usa a desgastada sutil, tile 6,4 m, aniso)
	var tile_a: float = 6.4
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var asph_px: int = 0
	for r: int in range(_w):
		for c: int in range(_w):
			if comp_of[_idx(c, r)] < 0:
				continue
			asph_px += 1
			var corners: Array[Vector3] = [
				Vector3(_local_x(float(c)), _hs_at(float(c), float(r)) + 0.02, _local_z(float(r))),
				Vector3(_local_x(float(c + 1)), _hs_at(float(c + 1), float(r)) + 0.02, _local_z(float(r))),
				Vector3(_local_x(float(c + 1)), _hs_at(float(c + 1), float(r + 1)) + 0.02, _local_z(float(r + 1))),
				Vector3(_local_x(float(c)), _hs_at(float(c), float(r + 1)) + 0.02, _local_z(float(r + 1))),
			]
			# winding classico da Godot [0,1,2, 0,2,3] (mesma diagonal);
			# diagonais cruzadas = buracos em losango (causa-raiz do padrao)
			for oi: int in [0, 1, 2, 0, 2, 3]:
				tst.set_uv(Vector2(corners[oi].x, corners[oi].z) / tile_a)
				tst.set_normal(_nrm_at(corners[oi].x, corners[oi].z))
				tst.add_vertex(corners[oi])
	var mi := MeshInstance3D.new()
	mi.name = "asfalto_mascara"
	mi.mesh = tst.commit()
	mi.custom_aabb = AABB(Vector3(-_margin, -200.0, -(_size + _margin)), Vector3(float(_w), 500.0, float(_w)))
	var am := StandardMaterial3D.new()
	am.albedo_texture = load("res://assets/textures/asphalt_worn_seamless_albedo.png") as Texture2D
	am.texture_repeat = 1
	am.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	am.roughness = 0.95
	am.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = am
	add_child(mi)
	print("[PKIT] asfalto px=", asph_px)

	# --- faixas por iso-linhas do EDT (marching squares por celula) + saia
	var tools: Dictionary = {}
	var bands_def: Array = [
		{"mat": "mat_calcada", "ho": 0.5, "dz": 0.15},
		{"mat": "mat_guia", "ho": 0.25, "dz": 0.15},
		{"mat": "mat_sarjeta", "ho": 0.5, "dz": -0.02},
	]
	var band_px: int = 0
	for r: int in range(_w - 1):
		for c: int in range(_w - 1):
			var corners_idx: Array[int] = [_idx(c, r), _idx(c + 1, r), _idx(c + 1, r + 1), _idx(c, r + 1)]
			var comp_c: int = -1
			for ci3: int in corners_idx:
				if comp_of[ci3] >= 0:
					comp_c = comp_of[ci3]
					break
			if comp_c < 0:
				continue
			var sw: float = float(_comp_sw.get(comp_c, 2.0))
			var cell_poly: Array[Vector2] = []
			var cell_vals: Array[float] = []
			var xs: Array[float] = [float(c), float(c + 1), float(c + 1), float(c)]
			var zs: Array[float] = [float(r), float(r), float(r + 1), float(r + 1)]
			for k4: int in range(4):
				cell_poly.append(Vector2(_local_x(xs[k4] + 0.5), _local_z(zs[k4] + 0.5)))
				cell_vals.append(_edt[corners_idx[k4]])
			# calcada: [0.5, sw] | guia: [sw, sw+0.25] | sarjeta: [+0.25, +0.75]
			var band_ranges: Array = [
				[0.5, sw, 0.15, "mat_calcada"],
				[sw, sw + 0.25, 0.15, "mat_guia"],
				[sw + 0.25, sw + 0.75, -0.02, "mat_sarjeta"],
			]
			for br: Array in band_ranges:
				var lo: float = float(br[0])
				var hi: float = float(br[1])
				var dzz: float = float(br[2])
				var mat_id: String = str(br[3])
				var step1: Array = _clip_half(cell_poly, cell_vals, lo, true)
				var step2: Array = _clip_half(step1[0] as Array, step1[1] as Array, hi, false)
				var poly2: Array = step2[0] as Array
				if poly2.size() < 3:
					continue
				band_px += 1
				var tile_b: float = float(builder.call("_tile_m", mat_id))
				var st: SurfaceTool = _tool_for(tools, mat_id)
				for fi: int in range(1, poly2.size() - 1):
					var tri_idx: Array[int] = [0, fi + 1, fi]
					for vi: int in tri_idx:
						var pp: Vector2 = poly2[vi] as Vector2
						var vv: Vector3 = Vector3(pp.x, _hs_world(pp.x, pp.y) + dzz + 0.05, pp.y)
						st.set_uv(Vector2(pp.x, pp.y) / tile_b)
						st.add_vertex(vv)
			# saia: faixa [0, 0.5] — borda interna no datum+calçada, externa enterrada
			var s1: Array = _clip_half(cell_poly, cell_vals, 0.0, true)
			var s2: Array = _clip_half(s1[0] as Array, s1[1] as Array, 0.5, false)
			var spoly: Array = s2[0] as Array
			var svals: Array = s2[1] as Array
			if spoly.size() >= 3:
				var st_s: SurfaceTool = _tool_for(tools, "mat_terra_saia")
				var tile_s: float = float(builder.call("_tile_m", "mat_terra_saia"))
				for fi2: int in range(1, spoly.size() - 1):
					var tri2: Array[int] = [0, fi2 + 1, fi2]
					for vi2: int in tri2:
						var pp2: Vector2 = spoly[vi2] as Vector2
						var ev: float = float(svals[vi2])
						var base_y: float = _hs_world(pp2.x, pp2.y)
						var yy: float = base_y + 0.20 if ev >= 0.45 else base_y - 0.8
						st_s.set_uv(Vector2(pp2.x, pp2.y) / tile_s)
						st_s.add_vertex(Vector3(pp2.x, yy, pp2.y))
	for tv: Variant in tools.values():
		(tv as SurfaceTool).index()
	var root := Node3D.new()
	root.name = "faixas_iso"
	var body := StaticBody3D.new()
	body.name = "ColisaoFaixas"
	builder.call("_commit_tools", tools, root, body)
	add_child(root)
	print("[PKIT] faixas: celulas com banda=", band_px)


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
	var hsbytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/height_street_f32.bin")
	var ebytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/edt_f32.bin")
	var softbytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/height_soft_f32.bin")
	if _classes.size() != n or hbytes.size() != n * 4 or hsbytes.size() != n * 4 or ebytes.size() != n * 4 or softbytes.size() != n * 4:
		push_error("[PKIT] bins com tamanho inesperado (classes/altura/altura_rua/edt)")
		get_tree().quit(1)
		return
	var sp := StreamPeerBuffer.new()
	sp.set_data_array(hbytes)
	_heights.resize(n)
	for i: int in range(n):
		_heights[i] = sp.get_float()
	var sp4 := StreamPeerBuffer.new()
	sp4.set_data_array(hsbytes)
	_heights_street.resize(n)
	for i4: int in range(n):
		_heights_street[i4] = sp4.get_float()
	var sp5 := StreamPeerBuffer.new()
	sp5.set_data_array(softbytes)
	_heights_soft.resize(n)
	for i5: int in range(n):
		_heights_soft[i5] = sp5.get_float()
	var sp3 := StreamPeerBuffer.new()
	sp3.set_data_array(ebytes)
	_edt.resize(n)
	for i3: int in range(n):
		_edt[i3] = sp3.get_float()
	var kit_script: GDScript = load(KIT_PATH) as GDScript
	if kit_script == null or not kit_script.can_instantiate():
		push_error("[PKIT] kit_builder nao carregou")
		get_tree().quit(1)
		return
	var builder: RefCounted = kit_script.new() as RefCounted
	var edges: Array = skel.get("arestas", []) as Array
	var fail: Array[String] = []
	if edges.is_empty():
		fail.append("sem arestas no esqueleto")

	var comp_of: PackedInt32Array = _accepted(edges)
	_build_terrain()
	_build_street_surface(builder, comp_of)

	# sonda: primeiro pixel de rua aceito varrendo do centro
	var probe_pt := Vector3.ZERO
	var probe_y: float = 0.0
	for rr_p: int in range(_w / 2, _w):
		if probe_pt != Vector3.ZERO:
			break
		for cc_p: int in range(_w / 2, _w):
			var ii_p: int = _idx(cc_p, rr_p)
			if comp_of[ii_p] >= 0:
				probe_pt = Vector3(_local_x(float(cc_p) + 0.5), 0.0, _local_z(float(rr_p) + 0.5))
				probe_y = _heights_street[ii_p]
				break
	# centroide da mascara p/ vista rua
	var cen_acc := Vector2.ZERO
	var cen_cnt: int = 0
	for ii_c: int in range(n):
		if comp_of[ii_c] >= 0:
			cen_acc += Vector2(float(ii_c % _w), float(ii_c / _w))
			cen_cnt += 1
	var mask_center := Vector3(125.0, 0.0, -125.0)
	if cen_cnt > 0:
		mask_center = Vector3(_local_x(cen_acc.x / float(cen_cnt) + 0.5), 0.0, _local_z(cen_acc.y / float(cen_cnt) + 0.5))
		mask_center.y = _h_world(mask_center.x, mask_center.z)

	var mid_y: float = _heights[_idx(_w / 2, _w / 2)]
	var org: Array = meta.get("origem_tile", []) as Array
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.90, 0.74)
	sun.light_energy = 1.1
	sun.rotation_degrees = Vector3(-42.0, -24.0, 0.0)
	sun.shadow_enabled = true
	sun.shadow_bias = 0.1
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
	var zoom_targets: Dictionary = {
		"ne": Vector3(204.5, 0.0, -211.5),
		"centro": Vector3(205.5, 0.0, -140.0),
		"oeste": Vector3(77.5, 0.0, -128.5),
	}
	match view:
		"overview":
			cam.position = Vector3(125.0, mid_y + 290.0, 130.0)
		"rua":
			target = mask_center
			cam.position = target + Vector3(34.0, 26.0, 34.0)
		"ne", "centro", "oeste":
			target = zoom_targets[view] as Vector3
			target.y = _h_world(target.x, target.z)
			cam.position = target + Vector3(6.0, 62.0, 34.0)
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
	label.visible = view == "top" or view == "overview"
	add_child(label)

	var autocapture: bool = OS.get_cmdline_user_args().has("--autocapture")
	if autocapture:
		await get_tree().physics_frame
		await get_tree().process_frame
		await get_tree().process_frame
		if probe_pt != Vector3.ZERO:
			_probe("rua_centro", probe_pt.x, probe_pt.z, probe_y)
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
