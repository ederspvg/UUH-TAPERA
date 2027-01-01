extends Node3D
## Prova pixel+kit v5 (UPD-420 ruas + UPD-421 lotes): SUPERFICIE UNICA da
## mascara + CONSTRUCOES por lote nascidas do pixel.
## - Asfalto: grade de 1 m so nos pixels aceitos, datum de rua suavizado.
## - Calcada/meio-fio/sarjeta: faixas por iso-linhas do EDT exato.
## - Lotes (package.json): pegada so dentro dos pixels do lote (lote_u16),
##   plataforma mediana do lote amarrada a calcada, volume por schema
##   (casa telhado 2 aguas / residencial denso 2-3 pav. laje / comercio
##   marquise+vitrine / unico), variacao deterministica por hash do id.
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua|ne|centro|oeste|lotes|casa|comercio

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
var _lote_id: PackedInt32Array = PackedInt32Array()
var _cam_points: Dictionary = {}
var _lot_face_info: Dictionary = {}
var _lot_plat_by_value: Dictionary = {}
var _lot_px_by_value: Dictionary = {}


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


func _terrain_h_at(colf: float, rowf: float) -> float:
	# terreno visual da prova: campo suavizado (lotes tem patio proprio)
	return _hsoft_at(colf, rowf)


func _nrm_soft_at(wx: float, wz: float) -> Vector3:
	var e: float = 1.5
	var dx: float = (_terrain_h_at(wx + _margin + e, wz + _size + _margin) - _terrain_h_at(wx + _margin - e, wz + _size + _margin)) / (2.0 * e)
	var dz: float = (_terrain_h_at(wx + _margin, wz + _size + _margin + e) - _terrain_h_at(wx + _margin, wz + _size + _margin - e)) / (2.0 * e)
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


func _lot_blend_w(cc: int, rr: int, lv: int) -> float:
	# peso da plataforma no vertice: 1 no miolo do lote, 0 fora — transicao
	# em ~2 m (rampa de terraplenagem, sem penhasco triangular na divisa)
	if lv <= 0 or _lote_id.is_empty():
		return 0.0
	var same: int = 0
	var tot: int = 0
	for dr2: int in range(-2, 3):
		for dc2: int in range(-2, 3):
			var nc: int = cc + dc2
			var nr: int = rr + dr2
			if nc < 0 or nr < 0 or nc >= _w or nr >= _w:
				continue
			tot += 1
			if _lote_id[_idx(nc, nr)] == lv:
				same += 1
	if tot == 0:
		return 0.0
	var t: float = clampf((float(same) / float(tot) - 0.25) / 0.55, 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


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
				var cc2: int = clampi(c + int(corner[0]), 0, _w - 1)
				var rr2: int = clampi(r + int(corner[1]), 0, _w - 1)
				var vy: float = _terrain_h_at(cf, rf)
				min_y = minf(min_y, vy)
				max_y = maxf(max_y, vy)
				pts.append(Vector3(_local_x(cf), vy, _local_z(rf)))
				cols.append(_class_color(int(_classes[_idx(cc2, rr2)])))
			if cid == RUA_ID or cid == PONTE_ID:
				continue
			# cantos do terreno sao [NW,NE,SW,SE]: diagonal unica = [0,1,3, 0,3,2]
			for oi: int in [0, 1, 3, 0, 3, 2]:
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
			var lv1: int = _lote_id[ii2] if not _lote_id.is_empty() else 0
			if lv1 > 0 and _lot_plat_by_value.has(lv1):
				yv = float(_lot_plat_by_value[lv1])
			elif cid2 == RUA_ID or cid2 == PONTE_ID:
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


func _hash01(id: String) -> float:
	return float(absi(id.hash()) % 1000) / 1000.0


func _poly_centroid(poly: Array) -> Vector2:
	var acc := Vector2.ZERO
	var cross_sum: float = 0.0
	var nn: int = poly.size()
	for i: int in range(nn):
		var pa: Array = poly[i] as Array
		var pb: Array = poly[(i + 1) % nn] as Array
		var xa: float = float(pa[0])
		var za: float = float(pa[1])
		var xb: float = float(pb[0])
		var zb: float = float(pb[1])
		var cr: float = xa * zb - xb * za
		cross_sum += cr
		acc += Vector2(xa + xb, za + zb) * cr
	if absf(cross_sum) < 1e-6:
		var s2 := Vector2.ZERO
		for pv: Variant in poly:
			var pp: Array = pv as Array
			s2 += Vector2(float(pp[0]), float(pp[1]))
		return s2 / float(maxi(nn, 1))
	return acc / (3.0 * cross_sum)


func _tri_out(tools: Dictionary, mat_id: String, a: Vector3, b: Vector3, c: Vector3, outward: Vector3, tile: float) -> void:
	# winding do Godot e horario visto de fora: cross matematico p/ dentro
	var bb: Vector3 = b
	var cc: Vector3 = c
	if (b - a).cross(c - a).dot(outward) > 0.0:
		bb = c
		cc = b
	var st: SurfaceTool = _tool_for(tools, mat_id)
	for pv: Vector3 in [a, bb, cc]:
		st.set_uv(Vector2(pv.x, pv.z) / tile)
		st.add_vertex(pv)


func _point_in_poly(p: Vector2, poly: Array) -> bool:
	var inside: bool = false
	var nn: int = poly.size()
	for i: int in range(nn):
		var pa: Array = poly[i] as Array
		var pb: Array = poly[(i + 1) % nn] as Array
		var ax: float = float(pa[0])
		var az: float = float(pa[1])
		var bx: float = float(pb[0])
		var bz: float = float(pb[1])
		if (az > p.y) != (bz > p.y):
			var xint: float = ax + (p.y - az) * (bx - ax) / (bz - az)
			if p.x < xint:
				inside = not inside
	return inside


func _lot_kind(face: Dictionary) -> String:
	var schema: String = str(face.get("schema", ""))
	var tipo: String = str(face.get("tipo", ""))
	if schema == "comercial" or tipo == "comercio_pequeno":
		return "comercio"
	if schema == "unico" or tipo == "unico":
		return "unico"
	if schema == "residencial_denso" or schema == "residencial" or tipo == "casa":
		return "casa"
	return ""


func _compute_lot_data(faces: Array) -> void:
	# fonte unica: atribuicao face->componente de pixels + plataforma por lote
	# (mediana das alturas cruas, amarrada a calcada da frente). Usada pelo
	# terreno (achata o lote), pelos predios e pela colisao.
	_lot_face_info.clear()
	_lot_plat_by_value.clear()
	_lot_px_by_value.clear()
	if _lote_id.is_empty():
		return
	var n: int = _w * _w
	var comp_cen_w: Dictionary = {}
	var comp_cnt: Dictionary = {}
	var comp_h: Dictionary = {}
	for i: int in range(n):
		var v: int = _lote_id[i]
		if v <= 0:
			continue
		var cc: int = i % _w
		var rr: int = i / _w
		comp_cen_w[v] = (comp_cen_w.get(v, Vector2.ZERO) as Vector2) + Vector2(_local_x(float(cc) + 0.5), _local_z(float(rr) + 0.5))
		comp_cnt[v] = int(comp_cnt.get(v, 0)) + 1
		if not comp_h.has(v):
			comp_h[v] = []
			_lot_px_by_value[v] = PackedInt32Array()
		(comp_h[v] as Array).append(_heights[i])
		(_lot_px_by_value[v] as PackedInt32Array).append(i)
	var comp_med: Dictionary = {}
	for vk: Variant in comp_h.keys():
		var arr: Array[float] = []
		for hv: Variant in comp_h[vk] as Array:
			arr.append(float(hv))
		arr.sort()
		comp_med[int(vk)] = arr[arr.size() / 2] if arr.size() > 0 else 0.0
	for vk2: Variant in comp_cen_w.keys():
		comp_cen_w[vk2] = (comp_cen_w[vk2] as Vector2) / float(maxi(int(comp_cnt[vk2]), 1))
	for fv: Variant in faces:
		var face: Dictionary = fv as Dictionary
		if _lot_kind(face) == "":
			continue
		var poly: Array = face.get("poly", []) as Array
		var front: Array = face.get("front", []) as Array
		if poly.size() < 3 or front.size() < 2:
			continue
		var cen: Vector2 = _poly_centroid(poly)
		var best_v: int = -1
		var best_d: float = 1e18
		for vk3: Variant in comp_cen_w.keys():
			var dd: float = (comp_cen_w[vk3] as Vector2).distance_squared_to(cen)
			if dd < best_d:
				best_d = dd
				best_v = int(vk3)
		if best_v < 0 or best_d > 36.0:
			best_v = -1
			for vk4: Variant in comp_cen_w.keys():
				if _point_in_poly(comp_cen_w[vk4] as Vector2, poly):
					best_v = int(vk4)
					break
			if best_v < 0:
				continue
		var f0a: Array = front[0] as Array
		var f1a: Array = front[1] as Array
		var midf: Vector2 = (Vector2(float(f0a[0]), float(f0a[1])) + Vector2(float(f1a[0]), float(f1a[1]))) * 0.5
		var plat: float = float(comp_med.get(best_v, _h_world(cen.x, cen.y)))
		var front_h: float = _hs_world(midf.x, midf.y) + 0.15
		plat = clampf(plat, front_h - 0.3, front_h + 2.0)
		_lot_face_info[str(face.get("id", ""))] = {"v": best_v, "plat": plat, "cen": cen, "comp_cen": comp_cen_w.get(best_v, cen)}
		_lot_plat_by_value[best_v] = plat


func _build_lots(builder: RefCounted) -> void:
	var pkg_text: String = FileAccess.get_file_as_string("res://data/tapera_atual/package.json")
	if pkg_text.is_empty():
		print("[PKIT] lotes: package.json ausente, pulando")
		return
	var pkg: Dictionary = JSON.parse_string(pkg_text) as Dictionary
	var faces: Array = pkg.get("faces", []) as Array
	# atribuicao/plataforma vem de _compute_lot_data (fonte unica)
	var tools: Dictionary = {}
	var body := StaticBody3D.new()
	body.name = "ColisaoLotes"
	var counts: Dictionary = {}
	var skipped: int = 0
	var skip_reasons: Dictionary = {}
	var skip_ids: Array[String] = []
	var inside_px_total: int = 0

	for fv: Variant in faces:
		var face: Dictionary = fv as Dictionary
		var schema: String = str(face.get("schema", ""))
		var tipo: String = str(face.get("tipo", ""))
		var kind: String = ""
		if schema == "comercial" or tipo == "comercio_pequeno":
			kind = "comercio"
		elif schema == "unico" or tipo == "unico":
			kind = "unico"
		elif schema == "residencial_denso" or schema == "residencial" or tipo == "casa":
			kind = "casa"
		else:
			continue
		var poly: Array = face.get("poly", []) as Array
		var front: Array = face.get("front", []) as Array
		if poly.size() < 3 or front.size() < 2:
			skipped += 1
			skip_reasons["geometria"] = int(skip_reasons.get("geometria", 0)) + 1
			continue
		var fid: String = str(face.get("id", ""))
		var info: Dictionary = _lot_face_info.get(fid, {}) as Dictionary
		if info.is_empty():
			skipped += 1
			skip_reasons["sem_componente"] = int(skip_reasons.get("sem_componente", 0)) + 1
			skip_ids.append(fid + ":semcomp")
			continue
		var best_v: int = int(info.get("v", -1))
		var cen: Vector2 = info.get("cen", _poly_centroid(poly)) as Vector2
		var comp_cen: Vector2 = info.get("comp_cen", cen) as Vector2
		var f0a: Array = front[0] as Array
		var f1a: Array = front[1] as Array
		var f0 := Vector2(float(f0a[0]), float(f0a[1]))
		var f1 := Vector2(float(f1a[0]), float(f1a[1]))
		var u: Vector2 = f1 - f0
		if u.length() < 0.1:
			skipped += 1
			continue
		u = u.normalized()
		var midf: Vector2 = (f0 + f1) * 0.5
		var nrm2: Vector2 = Vector2(-u.y, u.x)
		if (cen - midf).dot(nrm2) < 0.0:
			nrm2 = -nrm2
		var tmin: float = 1e9
		var tmax: float = -1e9
		var smin: float = 1e9
		var smax: float = -1e9
		for pv: Variant in poly:
			var pp: Array = pv as Array
			var rel: Vector2 = Vector2(float(pp[0]), float(pp[1])) - midf
			tmin = minf(tmin, rel.dot(u))
			tmax = maxf(tmax, rel.dot(u))
			smin = minf(smin, rel.dot(nrm2))
			smax = maxf(smax, rel.dot(nrm2))
		var width_total: float = tmax - tmin
		var depth_total: float = smax - maxf(smin, 0.0)
		if width_total < 5.0 or depth_total < 6.0:
			skipped += 1
			skip_reasons["lote_pequeno"] = int(skip_reasons.get("lote_pequeno", 0)) + 1
			continue
		var h1: float = _hash01(fid)
		var h2: float = _hash01(fid + "#b")
		var floors: int = 1
		var body_h: float = 3.0
		var coverage: float = 0.66
		var setback_f: float = 3.0
		var bdepth: float = 8.0
		var wall_mat: String = "mat_parede_tijolo"
		var roof_flat: bool = false
		if kind == "casa":
			if schema == "residencial_denso":
				floors = 3 if h1 < 0.3 else 2
				coverage = 0.8
				roof_flat = true
				wall_mat = "mat_parede_reboco" if h2 < 0.55 else "mat_concreto_estrutural"
			else:
				floors = 2 if h1 < 0.18 else 1
				wall_mat = "mat_parede_tijolo" if h2 < 0.5 else "mat_parede_reboco"
			body_h = float(floors) * 3.0
			bdepth = clampf(depth_total * 0.62, 5.0, depth_total - setback_f - 1.5)
		elif kind == "comercio":
			floors = 2
			body_h = 6.8
			coverage = 0.88
			setback_f = 2.0
			bdepth = clampf(depth_total * 0.68, 6.0, depth_total - setback_f - 1.5)
			roof_flat = true
		else:
			floors = 2
			body_h = 6.0
			coverage = 0.55
			bdepth = clampf(depth_total * 0.6, 5.0, depth_total - setback_f - 1.5)
			wall_mat = "mat_parede_reboco"
		if bdepth < 4.0:
			skipped += 1
			skip_reasons["profundidade"] = int(skip_reasons.get("profundidade", 0)) + 1
			continue
		var bwidth: float = clampf(width_total * coverage, 5.0, width_total - 2.4)
		# centro inicial = centroide dos PIXELS do lote (dentro da fatia e do
		# lote por construcao); recuo da frente vira clamp por tentativa
		var ct_raw: float = (comp_cen - midf).dot(u)
		var cs_raw: float = (comp_cen - midf).dot(nrm2)
		var center_t: float = ct_raw
		var center_s: float = cs_raw
		# pegada SO dentro dos pixels do lote (shrink ate caber)
		var fits: bool = false
		var in_px: int = 0
		var c2 := Vector2.ZERO
		var corners2: Array[Vector2] = []
		for _attempt: int in range(8):
			var hw_t: float = bwidth * 0.5
			var hd_t: float = bdepth * 0.5
			center_t = clampf(ct_raw, tmin + hw_t, tmax - hw_t) if tmax - tmin > 2.0 * hw_t else (tmin + tmax) * 0.5
			center_s = clampf(cs_raw, setback_f + hd_t, smax - hd_t) if smax - hd_t > setback_f + hd_t else setback_f + hd_t
			c2 = midf + u * center_t + nrm2 * center_s
			corners2.clear()
			for sg: Array in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
				corners2.append(c2 + u * (hw_t * float(sg[0])) + nrm2 * (hd_t * float(sg[1])))
			var minx: float = 1e9
			var maxx: float = -1e9
			var minz: float = 1e9
			var maxz: float = -1e9
			for cp2: Vector2 in corners2:
				minx = minf(minx, cp2.x)
				maxx = maxf(maxx, cp2.x)
				minz = minf(minz, cp2.y)
				maxz = maxf(maxz, cp2.y)
			var col0: int = clampi(int(floor(minx + _margin)), 0, _w - 1)
			var col1: int = clampi(int(floor(maxx + _margin)), 0, _w - 1)
			var row0: int = clampi(int(floor(minz + _size + _margin)), 0, _w - 1)
			var row1: int = clampi(int(floor(maxz + _size + _margin)), 0, _w - 1)
			var out_px: int = 0
			in_px = 0
			for rr5: int in range(row0, row1 + 1):
				for cc5: int in range(col0, col1 + 1):
					var ii5: int = _idx(cc5, rr5)
					var wp := Vector2(_local_x(float(cc5) + 0.5), _local_z(float(rr5) + 0.5))
					var rel5: Vector2 = wp - midf
					if absf(rel5.dot(u) - center_t) <= hw_t and absf(rel5.dot(nrm2) - center_s) <= hd_t:
						in_px += 1
						if _lote_id[ii5] != best_v:
							out_px += 1
			if in_px > 20 and out_px == 0:
				fits = true
				break
			bwidth *= 0.85
			bdepth *= 0.85
			if bwidth < 3.0 or bdepth < 2.5:
				break
		if not fits:
			skipped += 1
			skip_reasons["nao_coube"] = int(skip_reasons.get("nao_coube", 0)) + 1
			skip_ids.append(fid + ":fit")
			continue
		inside_px_total += in_px
		var hw: float = bwidth * 0.5
		var hd: float = bdepth * 0.5
		# plataforma: fonte unica em _compute_lot_data (mesma do terreno)
		var plat: float = float(info.get("plat", _h_world(cen.x, cen.y)))
		var terr_min: float = 1e9
		for cp3: Vector2 in corners2:
			terr_min = minf(terr_min, _h_world(cp3.x, cp3.y))
		var y_low: float = minf(plat - 1.5, terr_min - 0.6)
		# base ortonormal direita: z = x × cima alinhado ao interior (nrm2)
		var u3 := Vector3(u.x, 0.0, u.y)
		var zax2 := Vector2(-u.y, u.x)
		if zax2.dot(nrm2) < 0.0:
			u = -u
			u3 = -u3
			zax2 = -zax2
		var n3 := Vector3(zax2.x, 0.0, zax2.y)
		var basis := Basis(u3, Vector3.UP, n3)
		var c3 := Vector3(c2.x, 0.0, c2.y)
		# laje/plataforma (saia ate o terreno mais baixo dos cantos)
		var slab_top: float = plat + 0.12
		builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(c3.x, (y_low + slab_top) * 0.5, c3.z), Vector3(bwidth + 0.4, slab_top - y_low, bdepth + 0.4), basis)
		# volume principal
		builder.call("_add_box_basis", tools, wall_mat, Vector3(c3.x, plat + body_h * 0.5, c3.z), Vector3(bwidth, body_h, bdepth), basis)
		var top_y: float = plat + body_h
		if roof_flat:
			var tile_r: float = float(builder.call("_tile_m", "mat_telhado_fibro"))
			builder.call("_add_box_basis", tools, "mat_telhado_fibro", Vector3(c3.x, top_y + 0.15, c3.z), Vector3(bwidth + 0.5, 0.3, bdepth + 0.5), basis)
			if h2 < 0.65:
				var off3: Vector3 = u3 * (hw * 0.35) + n3 * (hd * 0.25)
				builder.call("_add_box_basis", tools, wall_mat, Vector3(c3.x + off3.x, top_y + 0.9, c3.z + off3.z), Vector3(bwidth * 0.34, 1.2, bdepth * 0.32), basis)
			if kind == "comercio":
				# marquise sobre a frente + faixa de letreiro
				var mq_c: Vector3 = c3 - n3 * (hd + 0.85) + Vector3(0.0, plat + 3.15, 0.0)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", mq_c, Vector3(bwidth * 0.82, 0.22, 1.9), basis)
				var sg_c: Vector3 = c3 - n3 * (hd + 0.10) + Vector3(0.0, plat + 3.75, 0.0)
				builder.call("_add_box_basis", tools, "mat_vidro", sg_c, Vector3(bwidth * 0.7, 0.95, 0.2), basis)
		else:
			var roof_mat: String = "mat_telhado_barro" if h2 < 0.65 else "mat_telhado_fibro"
			var tile_r2: float = float(builder.call("_tile_m", roof_mat))
			var rh: float = 1.5 + h1 * 0.8
			var ov: float = 0.45
			var rl: Vector3 = c3 - u3 * (hw + ov) + Vector3(0.0, top_y + rh, 0.0)
			var rrr: Vector3 = c3 + u3 * (hw + ov) + Vector3(0.0, top_y + rh, 0.0)
			var efl: Vector3 = c3 - u3 * (hw + ov) - n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var efr: Vector3 = c3 + u3 * (hw + ov) - n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var ebl: Vector3 = c3 - u3 * (hw + ov) + n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var ebr: Vector3 = c3 + u3 * (hw + ov) + n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var out_f: Vector3 = (Vector3.UP - n3 * 0.65).normalized()
			var out_b: Vector3 = (Vector3.UP + n3 * 0.65).normalized()
			_tri_out(tools, roof_mat, efl, rl, rrr, out_f, tile_r2)
			_tri_out(tools, roof_mat, efl, rrr, efr, out_f, tile_r2)
			_tri_out(tools, roof_mat, ebr, rrr, rl, out_b, tile_r2)
			_tri_out(tools, roof_mat, ebr, rl, ebl, out_b, tile_r2)
			var gl_a: Vector3 = c3 - u3 * hw - n3 * hd + Vector3(0.0, top_y, 0.0)
			var gl_b: Vector3 = c3 - u3 * hw + n3 * hd + Vector3(0.0, top_y, 0.0)
			var gl_c: Vector3 = c3 - u3 * hw + Vector3(0.0, top_y + rh, 0.0)
			_tri_out(tools, wall_mat, gl_a, gl_b, gl_c, -u3, tile_r2)
			var gr_a: Vector3 = c3 + u3 * hw + n3 * hd + Vector3(0.0, top_y, 0.0)
			var gr_b: Vector3 = c3 + u3 * hw - n3 * hd + Vector3(0.0, top_y, 0.0)
			var gr_c: Vector3 = c3 + u3 * hw + Vector3(0.0, top_y + rh, 0.0)
			_tri_out(tools, wall_mat, gr_a, gr_b, gr_c, u3, tile_r2)
		# porta + janelas na frente (-z local = calcada)
		var door_x: float = clampf((h2 - 0.5) * bwidth * 0.5, -hw + 1.2, hw - 1.2)
		var door_c: Vector3 = c3 + u3 * door_x - n3 * (hd + 0.04) + Vector3(0.0, plat + 1.15, 0.0)
		builder.call("_add_box_basis", tools, "mat_vidro", door_c, Vector3(1.15, 2.3, 0.14), basis)
		for fl: int in range(floors):
			var wy: float = plat + 1.85 + float(fl) * 3.0
			if kind == "comercio" and fl == 0:
				wy = plat + 1.75
			var wx2: float = -hw + 1.3
			while wx2 <= hw - 0.9:
				if not (fl == 0 and absf(wx2 - door_x) < 1.3):
					var wc: Vector3 = c3 + u3 * wx2 - n3 * (hd + 0.04) + Vector3(0.0, wy, 0.0)
					var wsz: float = 2.6 if (kind == "comercio" and fl == 0) else 1.35
					builder.call("_add_box_basis", tools, "mat_vidro", wc, Vector3(minf(wsz, bwidth * 0.32), 2.1 if kind == "comercio" and fl == 0 else 1.25, 0.14), basis)
				wx2 += 2.4 if kind == "comercio" and fl == 0 else 2.3
		if h2 < 0.7 and floors >= 2:
			for sgn2: float in [1.0, -1.0]:
				var sc2: Vector3 = c3 + u3 * (sgn2 * (hw + 0.04)) + Vector3(0.0, plat + body_h - 1.6, 0.0)
				builder.call("_add_box_basis", tools, "mat_vidro", sc2, Vector3(0.14, 1.25, 1.4), basis)
		# patio plano do lote sobre os pixels dele + saia ate o terreno vizinho
		var tile_pad: float = float(builder.call("_tile_m", "mat_terra_saia"))
		var st_pad: SurfaceTool = _tool_for(tools, "mat_terra_saia")
		var pad_y: float = plat + 0.02
		var px_list: PackedInt32Array = _lot_px_by_value.get(best_v, PackedInt32Array()) as PackedInt32Array
		for ii6: int in px_list:
			var cc6: int = ii6 % _w
			var rr6: int = ii6 / _w
			var x0p: float = _local_x(float(cc6))
			var x1p: float = _local_x(float(cc6 + 1))
			var z0p: float = _local_z(float(rr6))
			var z1p: float = _local_z(float(rr6 + 1))
			var pad_corners: Array[Vector3] = [
				Vector3(x0p, pad_y, z0p),
				Vector3(x1p, pad_y, z0p),
				Vector3(x1p, pad_y, z1p),
				Vector3(x0p, pad_y, z1p),
			]
			for oi6: int in [0, 1, 2, 0, 2, 3]:
				st_pad.set_uv(Vector2(pad_corners[oi6].x, pad_corners[oi6].z) / tile_pad)
				st_pad.add_vertex(pad_corners[oi6])
			var dirs6: Array = [
				[-1, 0, x0p, x0p, z0p, z1p, float(cc6), float(rr6) + 0.5],
				[1, 0, x1p, x1p, z0p, z1p, float(cc6 + 1), float(rr6) + 0.5],
				[0, -1, x0p, x1p, z0p, z0p, float(cc6) + 0.5, float(rr6)],
				[0, 1, x0p, x1p, z1p, z1p, float(cc6) + 0.5, float(rr6 + 1)],
			]
			for dr6: Array in dirs6:
				var nc6: int = cc6 + int(dr6[0])
				var nr6: int = rr6 + int(dr6[1])
				var nv6: int = _lote_id[_idx(clampi(nc6, 0, _w - 1), clampi(nr6, 0, _w - 1))] if nc6 >= 0 and nr6 >= 0 and nc6 < _w and nr6 < _w else -1
				if nv6 == best_v:
					continue
				var y_edge: float = _hsoft_at(float(dr6[6]), float(dr6[7]))
				var out6 := Vector3(float(dr6[0]), 0.0, float(dr6[1]))
				var sa := Vector3(float(dr6[2]), pad_y, float(dr6[4]))
				var sb := Vector3(float(dr6[3]), pad_y, float(dr6[5]))
				var sc2p := Vector3(float(dr6[3]), y_edge, float(dr6[5]))
				var sd2p := Vector3(float(dr6[2]), y_edge, float(dr6[4]))
				if absf(y_edge - pad_y) > 0.05:
					_tri_out(tools, "mat_terra_saia", sa, sb, sc2p, out6, tile_pad)
					_tri_out(tools, "mat_terra_saia", sa, sc2p, sd2p, out6, tile_pad)
		# colisao do volume
		builder.call("_add_collision_box", body, Vector3(c3.x, plat + body_h * 0.5, c3.z), Vector3(bwidth, body_h, bdepth), atan2(n3.x, n3.z))
		counts[kind] = int(counts.get(kind, 0)) + 1
		# pontos de camera p/ conferência das vistas casa/comercio
		var area_f: float = float(face.get("area_m2", 0.0))
		if kind == "casa" and schema == "residencial" and area_f > 450.0 and not _cam_points.has("casa"):
			var tg: Vector3 = Vector3(c3.x, plat + 1.8, c3.z)
			_cam_points["casa"] = [tg, tg - n3 * 20.0 + u3 * 8.0 + Vector3(0.0, 7.0, 0.0)]
		if kind == "comercio" and (fid == "LIQ02469" or not _cam_points.has("comercio")):
			var tg2: Vector3 = Vector3(c3.x, plat + 2.2, c3.z)
			_cam_points["comercio"] = [tg2, tg2 - n3 * 24.0 + u3 * 7.0 + Vector3(0.0, 8.0, 0.0)]

	var root := Node3D.new()
	root.name = "lotes"
	builder.call("_commit_tools", tools, root, body)
	add_child(root)
	print("[PKIT] lotes: ", counts, " pulados=", skipped, " motivos=", skip_reasons, " px_pegada=", inside_px_total)
	print("[PKIT] pulados ids: ", skip_ids.slice(0, 16))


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
	var loteb: PackedByteArray = _load_bytes(PIXEL_DIR + "/lote_u16.bin")
	if loteb.size() == n * 2:
		var sp6 := StreamPeerBuffer.new()
		sp6.set_data_array(loteb)
		_lote_id.resize(n)
		for i6: int in range(n):
			_lote_id[i6] = int(sp6.get_u16())
	else:
		push_warning("[PKIT] lote_u16.bin ausente: lotes nao serao construidos")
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
	var pkg_text_r: String = FileAccess.get_file_as_string("res://data/tapera_atual/package.json")
	if not pkg_text_r.is_empty():
		var pkg_r: Dictionary = JSON.parse_string(pkg_text_r) as Dictionary
		_compute_lot_data(pkg_r.get("faces", []) as Array)
	_build_terrain()
	_build_street_surface(builder, comp_of)
	_build_lots(builder)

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
		"lotes":
			target = Vector3(125.0, _h_world(125.0, -125.0) + 2.0, -125.0)
			cam.position = target + Vector3(105.0, 120.0, 150.0)
		"casa", "comercio":
			var cp: Array = _cam_points.get(view, []) as Array
			if cp.size() == 2:
				target = cp[0] as Vector3
				cam.position = cp[1] as Vector3
			else:
				cam.position = Vector3(125.0, mid_y + 120.0, 40.0)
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
