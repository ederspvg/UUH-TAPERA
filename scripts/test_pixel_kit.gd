extends Node3D
## Prova pixel+kit v7 (UPD-420 ruas + UPD-421/422 lotes + UPD-425 mobiliario detalhado): SUPERFICIE UNICA da
## mascara + CONSTRUCOES por lote nascidas do pixel.
## - Asfalto: grade de 1 m so nos pixels aceitos, datum de rua suavizado.
## - Calcada/meio-fio/sarjeta: faixas por iso-linhas do EDT exato.
## - Lotes (package.json): pegada so dentro dos pixels do lote (lote_u16),
##   plataforma mediana do lote amarrada a calcada, volume por schema
##   (casa telhado 2 aguas / residencial denso 2-3 pav. laje / comercio
##   marquise+vitrine / unico), variacao deterministica por hash do id.
## - MOBILIARIO URBANO (UPD-425): postes/arvores de calcada (GLBs detalhados existentes), tampas de
##   bueiro (disco c/ textura manhole_iron) e vasos c/ arbusto florido — posicionados do
##   esqueleto e VALIDADOS na faixa certa da mascara (EDT), espacamentos
##   fixos, sem candidato fora da banda (auditoria impressa).
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua|ne|centro|oeste|lotes|casa|comercio|mobiliario|bueiro|arvore

const PIXEL_DIR := "res://data/tapera_atual/pixel"
const PROOF_DIR := "res://temp_assets/pixel_proof"
const KIT_PATH := "res://scripts/kit_builder.gd"
const TREE_AVOCADO := "res://assets/models/goblin_scene_3d/uuh_tree_avocado_01.glb"  # 188 pecas/13,9k tris (UPD-190)
const TREE_AVOCADO_ADULT := "res://assets/models/goblin_scene_3d/uuh_tree_avocado_02_adult.glb"  # 237 pecas (UPD-191)
const TREE_PAINEIRA := "res://assets/models/goblin_scene_3d/uuh_tree_paineira_01.glb"  # 232 pecas florida (UPD-197)
const TREE_IPE := "res://assets/models/goblin_scene_3d/uuh_tree_ipe_rosa_01.glb"  # NOVO UPD-425: 188 pecas, flor paineira reusada
const TREE_FIGUEIRA := "res://assets/models/goblin_scene_3d/uuh_tree_figueira_01.glb"  # NOVO UPD-425: 182 pecas, densa baixa
const TREE_PAUFERRO := "res://assets/models/goblin_scene_3d/uuh_tree_pau_ferro_01.glb"  # NOVO UPD-425: 276 pecas, copa achatada
const TREE_PALM := "res://assets/models/goblin_scene_3d/uuh_palm_organic_01.glb"  # palmeira organica detalhada 141 pecas/12,8k tris, 10,54 m (UPD-183)
const PLANTER_ROUND := "res://assets/models/goblin_scene_3d/uuh_planter_low_round_01.glb"  # vaso redondo baixo 0,9x0,64 m (UPD-215)
const ROSES_BUSH := "res://assets/models/goblin_scene_3d/uuh_plant_red_roses_bush_03.glb"  # roseira detalhada 0,96x1,16 m (UPD-217)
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
var _site_grid: Dictionary = {}
var _site_rects: Array = []
var _furniture_pt: Dictionary = {}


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
	# terreno visual: campo suave com terraplenagem das pegadas (mescla 2,5 m)
	var base: float = _hsoft_at(colf, rowf)
	if _site_rects.is_empty():
		return base
	var wx: float = _local_x(colf)
	var wz: float = _local_z(rowf)
	var key: Vector2i = Vector2i(int(floor((wx + _margin) / 10.0)), int(floor((wz + _size + _margin) / 10.0)))
	if not _site_grid.has(key):
		return base
	var best_w: float = 0.0
	var best_p: float = base
	for ridx_v: Variant in _site_grid[key] as Array:
		var r: Dictionary = _site_rects[int(ridx_v)] as Dictionary
		var rel: Vector2 = Vector2(wx, wz) - (r.get("c", Vector2.ZERO) as Vector2)
		var tt: float = rel.dot(r.get("u", Vector2.RIGHT) as Vector2)
		var ss: float = rel.dot(r.get("n", Vector2.DOWN) as Vector2)
		var dxo: float = maxf(absf(tt) - float(r.get("hw", 0.0)), 0.0)
		var dzo: float = maxf(absf(ss) - float(r.get("hd", 0.0)), 0.0)
		var dd: float = sqrt(dxo * dxo + dzo * dzo)
		var ww: float = 1.0 if dd <= 0.001 else clampf(1.0 - dd / 2.5, 0.0, 1.0)
		ww = ww * ww * (3.0 - 2.0 * ww)
		if ww > best_w:
			best_w = ww
			best_p = float(r.get("plat", base))
	return lerpf(base, best_p, best_w)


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
	# FNV-1a proprio: estavel entre versoes da engine (determinismo)
	var h: int = 2166136261
	for i: int in range(id.length()):
		h = int((h ^ id.unicode_at(i)) * 16777619) & 0x7fffffff
	return float(h % 1000) / 1000.0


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


func _footprint_params(kind: String, schema: String, h1: float, h2: float, width_total: float, depth_total: float) -> Dictionary:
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
	return {"floors": floors, "body_h": body_h, "coverage": coverage, "setback_f": setback_f, "bdepth": bdepth, "wall_mat": wall_mat, "roof_flat": roof_flat}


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
		var kind_l: String = _lot_kind(face)
		if kind_l == "":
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
		var fid_l: String = str(face.get("id", ""))
		var f0a: Array = front[0] as Array
		var f1a: Array = front[1] as Array
		var f0v := Vector2(float(f0a[0]), float(f0a[1]))
		var f1v := Vector2(float(f1a[0]), float(f1a[1]))
		var midf: Vector2 = (f0v + f1v) * 0.5
		var front_len: float = f0v.distance_to(f1v)
		var u: Vector2 = (f1v - f0v).normalized() if front_len > 0.1 else Vector2.RIGHT
		var comp_cen_v: Vector2 = comp_cen_w.get(best_v, cen) as Vector2
		var axis_kind: String = "frente"
		if front_len < 6.0:
			# testada curta: eixo do lote pelos pixels (PCA), nao pela testada
			var pxs_l: PackedInt32Array = _lot_px_by_value.get(best_v, PackedInt32Array()) as PackedInt32Array
			var sxx: float = 0.0
			var sxz: float = 0.0
			var szz: float = 0.0
			for ii_l: int in pxs_l:
				var wx_l: float = _local_x(float(ii_l % _w) + 0.5) - comp_cen_v.x
				var wz_l: float = _local_z(float(ii_l / _w) + 0.5) - comp_cen_v.y
				sxx += wx_l * wx_l
				sxz += wx_l * wz_l
				szz += wz_l * wz_l
			if pxs_l.size() > 10 and (sxx + szz) > 0.001:
				var theta_l: float = 0.5 * atan2(2.0 * sxz, sxx - szz)
				var pca_u := Vector2(cos(theta_l), sin(theta_l))
				if pca_u.dot(u) < 0.0:
					pca_u = -pca_u
				u = pca_u
				axis_kind = "pca"
		var nrm2: Vector2 = Vector2(-u.y, u.x)
		if (comp_cen_v - midf).dot(nrm2) < 0.0:
			nrm2 = -nrm2
		var tmin: float = 1e9
		var tmax: float = -1e9
		var smin: float = 1e9
		var smax: float = -1e9
		for pv: Variant in poly:
			var pp: Array = pv as Array
			var rel_l: Vector2 = Vector2(float(pp[0]), float(pp[1])) - midf
			tmin = minf(tmin, rel_l.dot(u))
			tmax = maxf(tmax, rel_l.dot(u))
			smin = minf(smin, rel_l.dot(nrm2))
			smax = maxf(smax, rel_l.dot(nrm2))
		var width_total: float = tmax - tmin
		var depth_total: float = smax - maxf(smin, 0.0)
		var plat: float = float(comp_med.get(best_v, _h_world(cen.x, cen.y)))
		var front_h: float = _hs_world(midf.x, midf.y) + 0.15
		plat = clampf(plat, front_h - 0.3, front_h + 2.0)
		var h1_l: float = _hash01(fid_l)
		var h2_l: float = _hash01(fid_l + "#b")
		var params_l: Dictionary = _footprint_params(kind_l, str(face.get("schema", "")), h1_l, h2_l, width_total, depth_total)
		var fit_l: bool = false
		var reason_l: String = ""
		var in_px_l: int = 0
		var rect_l: Dictionary = {}
		var bwidth_l: float = clampf(width_total * float(params_l.get("coverage", 0.66)), 5.0, width_total - 2.4)
		var bdepth_l: float = float(params_l.get("bdepth", 8.0))
		if width_total < 5.0 or depth_total < 6.0:
			reason_l = "lote_pequeno"
		elif bdepth_l < 4.0:
			reason_l = "profundidade"
		else:
			var ct_raw: float = (comp_cen_v - midf).dot(u)
			var cs_raw: float = (comp_cen_v - midf).dot(nrm2)
			var setback_l: float = float(params_l.get("setback_f", 3.0))
			for _attempt_l: int in range(8):
				var hw_t: float = bwidth_l * 0.5
				var hd_t: float = bdepth_l * 0.5
				var center_t: float = clampf(ct_raw, tmin + hw_t, tmax - hw_t) if tmax - tmin > 2.0 * hw_t else (tmin + tmax) * 0.5
				var center_s: float = clampf(cs_raw, setback_l + hd_t, smax - hd_t) if smax - hd_t > setback_l + hd_t else setback_l + hd_t
				var c2_l: Vector2 = midf + u * center_t + nrm2 * center_s
				var corners_l: Array[Vector2] = []
				for sg_l: Array in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
					corners_l.append(c2_l + u * (hw_t * float(sg_l[0])) + nrm2 * (hd_t * float(sg_l[1])))
				var minx_l: float = 1e9
				var maxx_l: float = -1e9
				var minz_l: float = 1e9
				var maxz_l: float = -1e9
				for cp_l: Vector2 in corners_l:
					minx_l = minf(minx_l, cp_l.x)
					maxx_l = maxf(maxx_l, cp_l.x)
					minz_l = minf(minz_l, cp_l.y)
					maxz_l = maxf(maxz_l, cp_l.y)
				var col0_l: int = clampi(int(floor(minx_l + _margin)), 0, _w - 1)
				var col1_l: int = clampi(int(floor(maxx_l + _margin)), 0, _w - 1)
				var row0_l: int = clampi(int(floor(minz_l + _size + _margin)), 0, _w - 1)
				var row1_l: int = clampi(int(floor(maxz_l + _size + _margin)), 0, _w - 1)
				var out_px_l: int = 0
				in_px_l = 0
				for rr_l: int in range(row0_l, row1_l + 1):
					for cc_l: int in range(col0_l, col1_l + 1):
						var wp_l := Vector2(_local_x(float(cc_l) + 0.5), _local_z(float(rr_l) + 0.5))
						var rel5_l: Vector2 = wp_l - midf
						if absf(rel5_l.dot(u) - center_t) <= hw_t and absf(rel5_l.dot(nrm2) - center_s) <= hd_t:
							in_px_l += 1
							if _lote_id[_idx(cc_l, rr_l)] != best_v:
								out_px_l += 1
						if wp_l.x < minx_l or wp_l.x > maxx_l or wp_l.y < minz_l or wp_l.y > maxz_l:
							pass
				# pegada nao pode sair da fatia (predio fatiado na borda)
				var corners_out: bool = false
				for cp_l2: Vector2 in corners_l:
					if cp_l2.x < -_margin + 0.2 or cp_l2.x > float(_w) - _margin - 0.2 or cp_l2.y < -(_size + _margin) + 0.2 or cp_l2.y > _margin - 0.2:
						corners_out = true
				if corners_out:
					out_px_l += 1
				if in_px_l > 20 and out_px_l == 0:
					fit_l = true
					rect_l = {"c": c2_l, "hw": hw_t, "hd": hd_t}
					break
				bwidth_l *= 0.85
				bdepth_l *= 0.85
				if bwidth_l < 3.0 or bdepth_l < 2.5:
					break
			if not fit_l:
				reason_l = "nao_coube"
		_lot_face_info[fid_l] = {"v": best_v, "plat": plat, "cen": cen, "comp_cen": comp_cen_v, "fit": fit_l, "reason": reason_l, "axis": axis_kind, "u": u, "n": nrm2, "midf": midf, "tmin": tmin, "tmax": tmax, "smin": smin, "smax": smax, "params": params_l, "rect": rect_l, "in_px": in_px_l}
		_lot_plat_by_value[best_v] = plat
	# buckets espaciais das pegadas p/ terraplenagem do terreno (celula 10 m)
	_site_rects.clear()
	_site_grid.clear()
	for fidk: Variant in _lot_face_info.keys():
		var inf: Dictionary = _lot_face_info[fidk] as Dictionary
		if not bool(inf.get("fit", false)):
			continue
		var rect_b: Dictionary = inf.get("rect", {}) as Dictionary
		var rb_c: Vector2 = rect_b.get("c", Vector2.ZERO) as Vector2
		var rb_u: Vector2 = inf.get("u", Vector2.RIGHT) as Vector2
		var rb_n: Vector2 = inf.get("n", Vector2.DOWN) as Vector2
		var rb_hw: float = float(rect_b.get("hw", 0.0))
		var rb_hd: float = float(rect_b.get("hd", 0.0))
		var ridx_b: int = _site_rects.size()
		_site_rects.append({"c": rb_c, "u": rb_u, "n": rb_n, "hw": rb_hw, "hd": rb_hd, "plat": float(inf.get("plat", 0.0))})
		var bminx: float = 1e9
		var bmaxx: float = -1e9
		var bminz: float = 1e9
		var bmaxz: float = -1e9
		for sg_b: Array in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
			var cp_b: Vector2 = rb_c + rb_u * (rb_hw * float(sg_b[0])) + rb_n * (rb_hd * float(sg_b[1]))
			bminx = minf(bminx, cp_b.x)
			bmaxx = maxf(bmaxx, cp_b.x)
			bminz = minf(bminz, cp_b.y)
			bmaxz = maxf(bmaxz, cp_b.y)
		var cx0_b: int = int(floor((bminx + _margin - 2.5) / 10.0))
		var cx1_b: int = int(floor((bmaxx + _margin + 2.5) / 10.0))
		var cz0_b: int = int(floor((bminz + _size + _margin - 2.5) / 10.0))
		var cz1_b: int = int(floor((bmaxz + _size + _margin + 2.5) / 10.0))
		for cz_b: int in range(cz0_b, cz1_b + 1):
			for cx_b: int in range(cx0_b, cx1_b + 1):
				var key_b := Vector2i(cx_b, cz_b)
				if not _site_grid.has(key_b):
					_site_grid[key_b] = []
				(_site_grid[key_b] as Array).append(ridx_b)


func _tri_slope(tools: Dictionary, mat_id: String, a: Vector3, b: Vector3, c: Vector3, outward: Vector3, c3: Vector3, u3: Vector3, n3: Vector3, tile: float, hd_ov: float = 0.0, top_y: float = 0.0) -> void:
	# triangulo de telhado com UV nas coordenadas da agua: u ao longo da
	# cumeeira, v = distancia REAL ao longo da inclinacao desde o beiral
	var bb: Vector3 = b
	var cc: Vector3 = c
	if (b - a).cross(c - a).dot(outward) > 0.0:
		bb = c
		cc = b
	var st: SurfaceTool = _tool_for(tools, mat_id)
	for pv: Vector3 in [a, bb, cc]:
		var relp: Vector3 = pv - c3
		var dn: float = relp.dot(n3)
		var vv: float = sqrt(pow(absf(dn) - hd_ov, 2.0) + pow(pv.y - top_y, 2.0)) if hd_ov > 0.0 else absf(dn)
		st.set_uv(Vector2(relp.dot(u3), vv) / tile)
		st.add_vertex(pv)


func _tri_gable(tools: Dictionary, mat_id: String, a: Vector3, b: Vector3, c: Vector3, outward: Vector3, c3: Vector3, n3: Vector3, tile: float) -> void:
	# testeira vertical: UV (profundidade, altura) — sem esticar o planar do chao
	var bb: Vector3 = b
	var cc: Vector3 = c
	if (b - a).cross(c - a).dot(outward) > 0.0:
		bb = c
		cc = b
	var st: SurfaceTool = _tool_for(tools, mat_id)
	for pv: Vector3 in [a, bb, cc]:
		var relp: Vector3 = pv - c3
		st.set_uv(Vector2(relp.dot(n3), pv.y) / tile)
		st.add_vertex(pv)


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

	# ordem deterministica por id (mesmo resultado em qualquer execucao)
	var faces_sorted: Array = faces.duplicate()
	faces_sorted.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a.get("id", "")) < str(b.get("id", "")))
	for fv: Variant in faces_sorted:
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
		# referencial/pegada vem de _compute_lot_data (fonte unica, com fit)
		var u: Vector2 = info.get("u", Vector2.RIGHT) as Vector2
		var nrm2: Vector2 = info.get("n", Vector2.DOWN) as Vector2
		var midf: Vector2 = info.get("midf", cen) as Vector2
		var tmin: float = float(info.get("tmin", 0.0))
		var tmax: float = float(info.get("tmax", 0.0))
		var smin: float = float(info.get("smin", 0.0))
		var smax: float = float(info.get("smax", 0.0))
		var width_total: float = tmax - tmin
		var depth_total: float = smax - maxf(smin, 0.0)
		if not bool(info.get("fit", false)):
			skipped += 1
			var rsn: String = str(info.get("reason", "nao_coube"))
			skip_reasons[rsn] = int(skip_reasons.get(rsn, 0)) + 1
			skip_ids.append(fid + ":" + rsn)
			continue
		var h1: float = _hash01(fid)
		var h2: float = _hash01(fid + "#b")
		var h3: float = _hash01(fid + "#c")
		var prm: Dictionary = info.get("params", {}) as Dictionary
		var floors: int = int(prm.get("floors", 1))
		var body_h: float = float(prm.get("body_h", 3.0))
		var setback_f: float = float(prm.get("setback_f", 3.0))
		var wall_mat: String = str(prm.get("wall_mat", "mat_parede_tijolo"))
		var roof_flat: bool = bool(prm.get("roof_flat", false))
		var rect: Dictionary = info.get("rect", {}) as Dictionary
		var c2: Vector2 = rect.get("c", cen) as Vector2
		var hw: float = float(rect.get("hw", 0.0))
		var hd: float = float(rect.get("hd", 0.0))
		var bwidth: float = hw * 2.0
		var bdepth: float = hd * 2.0
		inside_px_total += int(info.get("in_px", 0))
		var corners2: Array[Vector2] = []
		for sg: Array in [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]:
			corners2.append(c2 + u * (hw * float(sg[0])) + nrm2 * (hd * float(sg[1])))
		# plataforma: fonte unica em _compute_lot_data (mesma do terreno)
		var plat: float = float(info.get("plat", _h_world(cen.x, cen.y)))
		var terr_min: float = 1e9
		for cp3: Vector2 in corners2:
			terr_min = minf(terr_min, _h_world(cp3.x, cp3.y))
		var y_low: float = plat - 0.9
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
		# muros de fundacao por borda, descendo ate o terreno de cada lado
		var edge_defs: Array = [
			{"c": c3 - n3 * hd, "dir": u3, "len": bwidth + 0.4, "axis": "z"},
			{"c": c3 + n3 * hd, "dir": u3, "len": bwidth + 0.4, "axis": "z"},
			{"c": c3 - u3 * hw, "dir": n3, "len": bdepth + 0.4, "axis": "x"},
			{"c": c3 + u3 * hw, "dir": n3, "len": bdepth + 0.4, "axis": "x"},
		]
		for ed: Dictionary in edge_defs:
			var ec: Vector3 = ed.get("c", Vector3.ZERO) as Vector3
			var edir: Vector3 = ed.get("dir", Vector3.RIGHT) as Vector3
			var elen: float = float(ed.get("len", 0.0))
			var yb: float = 1e9
			for tt2: float in [-0.5, 0.0, 0.5]:
				var pp3: Vector3 = ec + edir * (tt2 * elen)
				yb = minf(yb, _h_world(pp3.x, pp3.z))
			yb -= 0.4
			var wh2: float = slab_top - yb
			if wh2 > 1.0:
				var sz2: Vector3 = Vector3(elen, wh2, 0.35) if str(ed.get("axis", "z")) == "z" else Vector3(0.35, wh2, elen)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(ec.x, (slab_top + yb) * 0.5, ec.z), sz2, basis)
		# volume principal
		builder.call("_add_box_basis", tools, wall_mat, Vector3(c3.x, plat + body_h * 0.5, c3.z), Vector3(bwidth, body_h, bdepth), basis)
		var top_y: float = plat + body_h
		if roof_flat:
			builder.call("_add_box_basis", tools, "mat_telhado_fibro", Vector3(c3.x, top_y + 0.15, c3.z), Vector3(bwidth + 0.5, 0.3, bdepth + 0.5), basis)
			# platibanda nos 4 lados
			for sgnp: float in [1.0, -1.0]:
				var pf_c: Vector3 = c3 - n3 * (sgnp * (hd + 0.12)) + Vector3(0.0, top_y + 0.4, 0.0)
				builder.call("_add_box_basis", tools, wall_mat, pf_c, Vector3(bwidth + 0.5, 0.5, 0.25), basis)
				var ps_c: Vector3 = c3 + u3 * (sgnp * (hw + 0.12)) + Vector3(0.0, top_y + 0.4, 0.0)
				builder.call("_add_box_basis", tools, wall_mat, ps_c, Vector3(0.25, 0.5, bdepth + 0.5), basis)
			if h2 < 0.65:
				var off3: Vector3 = u3 * (hw * 0.35) + n3 * (hd * 0.25)
				var rb_c: Vector3 = Vector3(c3.x + off3.x, top_y + 0.9, c3.z + off3.z)
				builder.call("_add_box_basis", tools, wall_mat, rb_c, Vector3(bwidth * 0.34, 1.2, bdepth * 0.32), basis)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(rb_c.x, top_y + 1.58, rb_c.z), Vector3(bwidth * 0.34 + 0.3, 0.16, bdepth * 0.32 + 0.3), basis)
			if kind == "casa" and schema == "residencial_denso" and bwidth > 13.0:
				# torres de escada na frente a cada ~18 m
				for tx2: float in [-hw + 3.2, hw - 3.2]:
					var tw_c: Vector3 = c3 + u3 * tx2 - n3 * (hd + 0.1) + Vector3(0.0, plat + (body_h + 0.5) * 0.5, 0.0)
					builder.call("_add_box_basis", tools, wall_mat, tw_c, Vector3(2.2, body_h + 0.5, 0.7), basis)
			if kind == "comercio":
				# marquise sobre a frente (com pilares) + letreiro segmentado
				var mq_c: Vector3 = c3 - n3 * (hd + 0.85) + Vector3(0.0, plat + 3.15, 0.0)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", mq_c, Vector3(bwidth * 0.82, 0.22, 1.9), basis)
				for px3: float in [-bwidth * 0.38, bwidth * 0.38]:
					var post_c: Vector3 = c3 + u3 * px3 - n3 * (hd + 1.65) + Vector3(0.0, plat + 1.55, 0.0)
					builder.call("_add_box_basis", tools, "mat_concreto_estrutural", post_c, Vector3(0.18, 3.1, 0.18), basis)
				var nseg_s: int = 4
				var segw_s: float = bwidth * 0.7 / float(nseg_s)
				for si_s: int in range(nseg_s):
					var sgm: String = "mat_vidro" if si_s % 2 == 0 else "mat_concreto_estrutural"
					var sg_c2: Vector3 = c3 + u3 * (-bwidth * 0.35 + segw_s * (float(si_s) + 0.5)) - n3 * (hd + 0.10) + Vector3(0.0, plat + 3.75, 0.0)
					builder.call("_add_box_basis", tools, sgm, sg_c2, Vector3(segw_s - 0.08, 0.95, 0.2), basis)
		else:
			var roof_mat: String = "mat_telhado_barro" if h2 < 0.65 else "mat_telhado_fibro"
			var tile_r2: float = float(builder.call("_tile_m", roof_mat))
			var rh: float = clampf(hd * 0.55, 1.2, 3.2) * (0.9 + h1 * 0.3)
			var ov: float = 0.45
			var rl: Vector3 = c3 - u3 * (hw + ov) + Vector3(0.0, top_y + rh, 0.0)
			var rrr: Vector3 = c3 + u3 * (hw + ov) + Vector3(0.0, top_y + rh, 0.0)
			var efl: Vector3 = c3 - u3 * (hw + ov) - n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var efr: Vector3 = c3 + u3 * (hw + ov) - n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var ebl: Vector3 = c3 - u3 * (hw + ov) + n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var ebr: Vector3 = c3 + u3 * (hw + ov) + n3 * (hd + ov) + Vector3(0.0, top_y + 0.04, 0.0)
			var out_f: Vector3 = (Vector3.UP - n3 * 0.65).normalized()
			var out_b: Vector3 = (Vector3.UP + n3 * 0.65).normalized()
			_tri_slope(tools, roof_mat, efl, rl, rrr, out_f, c3, u3, n3, tile_r2, hd + ov, top_y)
			_tri_slope(tools, roof_mat, efl, rrr, efr, out_f, c3, u3, n3, tile_r2, hd + ov, top_y)
			_tri_slope(tools, roof_mat, ebr, rrr, rl, out_b, c3, u3, n3, tile_r2, hd + ov, top_y)
			_tri_slope(tools, roof_mat, ebr, rl, ebl, out_b, c3, u3, n3, tile_r2, hd + ov, top_y)
			# cumeeira + fascia nos beirais
			builder.call("_add_box_basis", tools, roof_mat, Vector3(c3.x, top_y + rh + 0.03, c3.z), Vector3(2.0 * (hw + ov), 0.16, 0.34), basis)
			for sgnf: float in [1.0, -1.0]:
				var fa_c: Vector3 = c3 - n3 * (sgnf * (hd + ov)) + Vector3(0.0, top_y + 0.02, 0.0)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", fa_c, Vector3(2.0 * (hw + ov), 0.2, 0.1), basis)
			var gl_a: Vector3 = c3 - u3 * hw - n3 * hd + Vector3(0.0, top_y, 0.0)
			var gl_b: Vector3 = c3 - u3 * hw + n3 * hd + Vector3(0.0, top_y, 0.0)
			var gl_c: Vector3 = c3 - u3 * hw + Vector3(0.0, top_y + rh, 0.0)
			_tri_gable(tools, wall_mat, gl_a, gl_b, gl_c, -u3, c3, n3, tile_r2)
			var gr_a: Vector3 = c3 + u3 * hw + n3 * hd + Vector3(0.0, top_y, 0.0)
			var gr_b: Vector3 = c3 + u3 * hw - n3 * hd + Vector3(0.0, top_y, 0.0)
			var gr_c: Vector3 = c3 + u3 * hw + Vector3(0.0, top_y + rh, 0.0)
			_tri_gable(tools, wall_mat, gr_a, gr_b, gr_c, u3, c3, n3, tile_r2)
			# respiros nas testeiras
			for sgnv: float in [-1.0, 1.0]:
				var gv_c: Vector3 = c3 + u3 * (sgnv * (hw + 0.03)) + Vector3(0.0, top_y + rh * 0.45, 0.0)
				builder.call("_add_box_basis", tools, "mat_vidro", gv_c, Vector3(0.14, 0.7, 0.9), basis)
		# porta com caixilho de madeira + soleira; garagem + entrada de veiculos
		var door_x: float = clampf((h2 - 0.5) * bwidth * 0.5, -hw + 1.2, hw - 1.2)
		var garage_x: float = 0.0
		var has_garage: bool = kind != "comercio" and h3 < 0.75 and bwidth > 9.0
		if has_garage:
			garage_x = -hw + 1.7 if door_x > 0.0 else hw - 1.7
			var gd_c: Vector3 = c3 + u3 * garage_x - n3 * (hd + 0.05) + Vector3(0.0, plat + 1.15, 0.0)
			builder.call("_add_box_basis", tools, "mat_concreto_estrutural", gd_c + Vector3(0.0, 0.06, 0.0), Vector3(2.7, 2.45, 0.10), basis)
			builder.call("_add_box_basis", tools, "mat_porta_madeira", gd_c, Vector3(2.45, 2.2, 0.16), basis)
			if setback_f >= 2.0:
				var dv_c: Vector3 = c3 + u3 * garage_x - n3 * (hd + setback_f * 0.5) + Vector3(0.0, plat + 0.06, 0.0)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", dv_c, Vector3(2.6, 0.1, setback_f + 0.6), basis)
		var door_f_c: Vector3 = c3 + u3 * door_x - n3 * (hd + 0.03) + Vector3(0.0, plat + 1.28, 0.0)
		builder.call("_add_box_basis", tools, "mat_concreto_estrutural", door_f_c, Vector3(1.35, 2.5, 0.10), basis)
		var door_c: Vector3 = c3 + u3 * door_x - n3 * (hd + 0.05) + Vector3(0.0, plat + 1.2, 0.0)
		builder.call("_add_box_basis", tools, "mat_porta_madeira", door_c, Vector3(1.1, 2.3, 0.16), basis)
		var step_c: Vector3 = c3 + u3 * door_x - n3 * (hd + 0.45) + Vector3(0.0, plat + 0.08, 0.0)
		builder.call("_add_box_basis", tools, "mat_concreto_estrutural", step_c, Vector3(1.5, 0.16, 0.8), basis)
		if setback_f >= 2.0:
			var wk_c: Vector3 = c3 + u3 * door_x - n3 * (hd + setback_f * 0.5) + Vector3(0.0, plat + 0.05, 0.0)
			builder.call("_add_box_basis", tools, "mat_concreto_estrutural", wk_c, Vector3(1.2, 0.08, setback_f + 0.4), basis)
		if kind != "comercio" and setback_f >= 2.2 and h3 < 0.6:
			# varanda frontal com pilares sobre a entrada
			var po_c: Vector3 = c3 + u3 * door_x - n3 * (hd + 0.85) + Vector3(0.0, plat + 2.35, 0.0)
			builder.call("_add_box_basis", tools, "mat_concreto_estrutural", po_c, Vector3(3.4, 0.15, 1.8), basis)
			for pox: float in [-1.55, 1.55]:
				var post2_c: Vector3 = c3 + u3 * (door_x + pox) - n3 * (hd + 1.65) + Vector3(0.0, plat + 1.15, 0.0)
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", post2_c, Vector3(0.16, 2.3, 0.16), basis)
		# janelas com caixilho + peitoril na frente (-z local = calcada)
		for fl: int in range(floors):
			var wy: float = plat + 1.85 + float(fl) * 3.0
			if kind == "comercio" and fl == 0:
				wy = plat + 1.75
			var wx2: float = -hw + 1.3
			while wx2 <= hw - 0.9:
				var skip_w: bool = fl == 0 and absf(wx2 - door_x) < 1.3
				if fl == 0 and has_garage and absf(wx2 - garage_x) < 1.7:
					skip_w = true
				if not skip_w:
					var wsz: float = 2.6 if (kind == "comercio" and fl == 0) else 1.35
					var wh2: float = 2.1 if kind == "comercio" and fl == 0 else 1.25
					var wfr_c: Vector3 = c3 + u3 * wx2 - n3 * (hd + 0.03) + Vector3(0.0, wy, 0.0)
					builder.call("_add_box_basis", tools, "mat_concreto_estrutural", wfr_c, Vector3(minf(wsz, bwidth * 0.32) + 0.18, wh2 + 0.18, 0.10), basis)
					var wc: Vector3 = c3 + u3 * wx2 - n3 * (hd + 0.055) + Vector3(0.0, wy, 0.0)
					builder.call("_add_box_basis", tools, "mat_vidro", wc, Vector3(minf(wsz, bwidth * 0.32), wh2, 0.16), basis)
					var sill_c: Vector3 = c3 + u3 * wx2 - n3 * (hd + 0.08) + Vector3(0.0, wy - wh2 * 0.5 - 0.06, 0.0)
					builder.call("_add_box_basis", tools, "mat_concreto_estrutural", sill_c, Vector3(minf(wsz, bwidth * 0.32) + 0.34, 0.12, 0.3), basis)
				wx2 += 2.4 if kind == "comercio" and fl == 0 else 2.3
		if h2 < 0.7 and floors >= 2:
			for sgn2: float in [1.0, -1.0]:
				var sc2: Vector3 = c3 + u3 * (sgn2 * (hw + 0.04)) + Vector3(0.0, plat + body_h - 1.6, 0.0)
				builder.call("_add_box_basis", tools, "mat_vidro", sc2, Vector3(0.14, 1.25, 1.4), basis)
		# patio plano do lote sobre os pixels dele + saia ate o terreno vizinho
		var tile_pad: float = float(builder.call("_tile_m", "mat_terra_saia"))
		var st_pad: SurfaceTool = _tool_for(tools, "mat_terra_saia")
		var pad_y: float = plat + 0.18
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
		# cerca da frente (com vaos na porta e na garagem) + muros de divisa
		var fdir: Vector2 = (f1 - f0)
		if fdir.length() > 0.1:
			fdir = fdir.normalized()
			var flen: float = f0.distance_to(f1)
			var gaps_f: Array = []
			var door_w2: Vector2 = Vector2(c3.x, c3.z) + Vector2(u3.x, u3.z) * door_x - Vector2(n3.x, n3.z) * hd
			var t_door: float = (door_w2 - f0).dot(fdir)
			gaps_f.append([t_door - 0.8, t_door + 0.8])
			if has_garage:
				var gar_w2: Vector2 = Vector2(c3.x, c3.z) + Vector2(u3.x, u3.z) * garage_x - Vector2(n3.x, n3.z) * hd
				var t_gar: float = (gar_w2 - f0).dot(fdir)
				gaps_f.append([t_gar - 1.5, t_gar + 1.5])
			gaps_f.sort_custom(func(a: Array, b: Array) -> bool: return float(a[0]) < float(b[0]))
			var basis_f := Basis(Vector3(fdir.x, 0.0, fdir.y), Vector3.UP, Vector3(-fdir.y, 0.0, fdir.x))
			var cur_t: float = 0.0
			var pieces_f: Array = []
			for gp: Array in gaps_f:
				var g0: float = clampf(float(gp[0]), 0.0, flen)
				var g1: float = clampf(float(gp[1]), 0.0, flen)
				if g0 > cur_t:
					pieces_f.append([cur_t, g0])
				cur_t = maxf(cur_t, g1)
			if cur_t < flen:
				pieces_f.append([cur_t, flen])
			for pc: Array in pieces_f:
				var plen: float = float(pc[1]) - float(pc[0])
				if plen < 0.5:
					continue
				var pmid2: Vector2 = f0 + fdir * (float(pc[0]) + float(pc[1])) * 0.5
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(pmid2.x, plat + 0.47, pmid2.y), Vector3(plen, 1.1, 0.18), basis_f)
		# muros laterais/fundos sobre as arestas do poligono (exceto frente e rua)
		var npoly: int = poly.size()
		for ei3: int in range(npoly):
			var pa3: Array = poly[ei3] as Array
			var pb3: Array = poly[(ei3 + 1) % npoly] as Array
			var va3 := Vector2(float(pa3[0]), float(pa3[1]))
			var vb3 := Vector2(float(pb3[0]), float(pb3[1]))
			var is_front_edge: bool = (va3.distance_to(f0) < 0.4 and vb3.distance_to(f1) < 0.4) or (va3.distance_to(f1) < 0.4 and vb3.distance_to(f0) < 0.4)
			if is_front_edge:
				continue
			var elen3: float = va3.distance_to(vb3)
			if elen3 < 1.0:
				continue
			var mid3: Vector2 = (va3 + vb3) * 0.5
			var outw3: Vector2 = mid3 - cen
			if outw3.length() < 0.01:
				continue
			outw3 = outw3.normalized()
			var samp3: Vector2 = mid3 + outw3 * 1.2
			var scol: int = int(floor(samp3.x + _margin))
			var srow: int = int(floor(samp3.y + _size + _margin))
			if scol >= 0 and srow >= 0 and scol < _w and srow < _w:
				var scls: int = int(_classes[_idx(scol, srow)])
				if scls == RUA_ID or scls == PONTE_ID:
					continue
			var dir3: Vector2 = (vb3 - va3).normalized()
			var basis3 := Basis(Vector3(dir3.x, 0.0, dir3.y), Vector3.UP, Vector3(-dir3.y, 0.0, dir3.x))
			var topw: float = plat + 1.5
			var botw: float = minf(minf(_h_world(va3.x, va3.y), _h_world(vb3.x, vb3.y)), plat - 0.2) - 0.3
			if topw - botw < 0.5:
				continue
			builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(mid3.x, (topw + botw) * 0.5, mid3.y), Vector3(elen3, topw - botw, 0.22), basis3)
		# props determiniscos do lote (arvore ou lixeira, por hash)
		var u2d := Vector2(u3.x, u3.z)
		var n2d := Vector2(n3.x, n3.z)
		if kind != "comercio" and h3 < 0.55:
			var tree_p: Vector2 = midf + u2d * (tmin + 1.8) + n2d * (setback_f * 0.55)
			var tcol: int = int(floor(tree_p.x + _margin))
			var trow: int = int(floor(tree_p.y + _size + _margin))
			var tree_ok: bool = tcol >= 0 and trow >= 0 and tcol < _w and trow < _w and _lote_id[_idx(tcol, trow)] == best_v
			if tree_ok:
				var trel: Vector2 = tree_p - Vector2(c3.x, c3.z)
				if absf(trel.dot(u2d)) > hw + 1.2 or absf(trel.dot(n2d)) > hd + 1.2:
					builder.call("_add_box_basis", tools, "mat_tronco", Vector3(tree_p.x, plat + 1.1, tree_p.y), Vector3(0.28, 2.2, 0.28), basis)
					var basis_can: Basis = Basis(Vector3.UP, h1 * 3.1) * Basis(Vector3.RIGHT, 0.45)
					builder.call("_add_box_basis", tools, "mat_folhagem", Vector3(tree_p.x, plat + 3.1, tree_p.y), Vector3(2.3, 1.7, 2.3), basis_can)
					var basis_can2: Basis = Basis(Vector3.UP, h2 * 3.1 + 0.7) * Basis(Vector3.FORWARD, 0.35)
					builder.call("_add_box_basis", tools, "mat_folhagem", Vector3(tree_p.x + 0.5, plat + 4.1, tree_p.y + 0.3), Vector3(1.6, 1.3, 1.6), basis_can2)
		elif kind != "comercio" and h3 < 0.8:
			var bin_p: Vector2 = midf - u2d * (tmin + 1.2) + n2d * (setback_f * 0.5)
			var bcol: int = int(floor(bin_p.x + _margin))
			var brow: int = int(floor(bin_p.y + _size + _margin))
			if bcol >= 0 and brow >= 0 and bcol < _w and brow < _w and _lote_id[_idx(bcol, brow)] == best_v:
				builder.call("_add_box_basis", tools, "mat_concreto_estrutural", Vector3(bin_p.x, plat + 0.45, bin_p.y), Vector3(0.55, 0.9, 0.55), basis)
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



func _px_of(wx: float, wz: float) -> Vector2i:
	return Vector2i(int(floor(wx + _margin)), int(floor(wz + _size + _margin)))


func _near_any(p: Vector2, pts: Array, min_d: float) -> bool:
	for pv: Variant in pts:
		if p.distance_to(pv as Vector2) < min_d:
			return true
	return false


func _polyline_len(pts: Array) -> float:
	var total: float = 0.0
	var prev := Vector2.ZERO
	var started: bool = false
	for pv: Variant in pts:
		var pa: Array = pv as Array
		var cur := Vector2(float(pa[0]), float(pa[2]))
		if started:
			total += prev.distance_to(cur)
		prev = cur
		started = true
	return total


func _sample_polyline(pts: Array, dist: float) -> Dictionary:
	var acc: float = 0.0
	var prev := Vector2.ZERO
	var started: bool = false
	for pv: Variant in pts:
		var pa: Array = pv as Array
		var cur := Vector2(float(pa[0]), float(pa[2]))
		if not started:
			prev = cur
			started = true
			continue
		var seg_len: float = prev.distance_to(cur)
		if seg_len > 0.001 and dist <= acc + seg_len:
			var t: float = (dist - acc) / seg_len
			return {"p": prev.lerp(cur, t), "dir": (cur - prev).normalized()}
		acc += seg_len
		prev = cur
	var last_pa: Array = pts[pts.size() - 1] as Array
	var lp := Vector2(float(last_pa[0]), float(last_pa[2]))
	return {"p": lp, "dir": Vector2.RIGHT}


func _sidewalk_search(axis: Vector2, normal: Vector2, side: float, comp_of: PackedInt32Array, sw: float, target_edt: float) -> Vector2:
	# desloca do eixo ate a faixa de calcada (EDT perto do alvo); sentinela longe se nao achar
	var best := Vector2(99999.0, 99999.0)
	var best_score: float = 1e9
	var d: float = 0.5
	while d <= 14.0:
		var cand: Vector2 = axis + normal * side * d
		var pc: Vector2i = _px_of(cand.x, cand.y)
		if pc.x >= 1 and pc.y >= 1 and pc.x < _w - 1 and pc.y < _w - 1 and comp_of[_idx(pc.x, pc.y)] >= 0:
			var ev: float = _edt[_idx(pc.x, pc.y)]
			if ev >= 0.55 and ev <= sw - 0.15:
				var sc: float = absf(ev - target_edt)
				if sc < best_score:
					best_score = sc
					best = cand
		d += 0.25
	return best


func _place_lamp(builder: RefCounted, tools: Dictionary, body: StaticBody3D, p: Vector2, to_street: Vector2) -> void:
	var y0: float = _hs_world(p.x, p.y) + 0.20
	var yaw: float = atan2(to_street.x, to_street.y)
	builder.call("_add_box", tools, "mat_concreto_estrutural", Vector3(p.x, y0 + 0.25, p.y), Vector3(0.55, 0.5, 0.55), yaw)
	builder.call("_add_box", tools, "mat_poste_aco", Vector3(p.x, y0 + 2.95, p.y), Vector3(0.14, 5.5, 0.14), yaw)
	var arm_c: Vector2 = p + to_street * 1.0
	builder.call("_add_box", tools, "mat_poste_aco", Vector3(arm_c.x, y0 + 5.62, arm_c.y), Vector3(0.12, 0.12, 2.2), yaw)
	var head_c: Vector2 = p + to_street * 2.05
	builder.call("_add_box", tools, "mat_luz_poste", Vector3(head_c.x, y0 + 5.50, head_c.y), Vector3(0.34, 0.16, 0.72), yaw)
	builder.call("_add_collision_box", body, Vector3(p.x, y0 + 2.75, p.y), Vector3(0.22, 5.5, 0.22), 0.0)


func _place_manhole(st: SurfaceTool, p: Vector2, yaw: float) -> void:
	# UPD-425: disco circular flush; topo com UV planar 0..1 da textura
	# manhole_iron (desenho circular do Mestre) — caixa com ferro generico
	# esticava a textura nas faces (critica do Mestre). Lateral curta com
	# UV na borda do circulo (sem esticar o desenho).
	var y0: float = _hs_world(p.x, p.y)
	var r_disc: float = 0.48
	var segs: int = 24
	var rot_basis := Basis(Vector3.UP, yaw)
	var ctr := Vector3(p.x, y0 + 0.055, p.y)
	for i: int in range(segs):
		var a0: float = TAU * float(i) / float(segs)
		var a1: float = TAU * float(i + 1) / float(segs)
		var l0 := Vector3(cos(a0) * r_disc, 0.0, sin(a0) * r_disc)
		var l1 := Vector3(cos(a1) * r_disc, 0.0, sin(a1) * r_disc)
		var w0: Vector3 = rot_basis * l0 + ctr
		var w1: Vector3 = rot_basis * l1 + ctr
		var uv0 := Vector2(l0.x / (2.0 * r_disc) + 0.5, l0.z / (2.0 * r_disc) + 0.5)
		var uv1 := Vector2(l1.x / (2.0 * r_disc) + 0.5, l1.z / (2.0 * r_disc) + 0.5)
		st.set_uv(Vector2(0.5, 0.5))
		st.add_vertex(ctr)
		st.set_uv(uv0)
		st.add_vertex(w0)
		st.set_uv(uv1)
		st.add_vertex(w1)
		var b0 := Vector3(w0.x, y0 - 0.02, w0.z)
		var b1 := Vector3(w1.x, y0 - 0.02, w1.z)
		st.set_uv(uv0)
		st.add_vertex(w0)
		st.set_uv(uv0)
		st.add_vertex(b0)
		st.set_uv(uv1)
		st.add_vertex(b1)
		st.set_uv(uv0)
		st.add_vertex(w0)
		st.set_uv(uv1)
		st.add_vertex(b1)
		st.set_uv(uv1)
		st.add_vertex(w1)


var _tree_species: Dictionary = {}
var _tree_counter: int = 0


func _place_sidewalk_tree(builder: RefCounted, tools: Dictionary, body: StaticBody3D, p: Vector2, h: float, glb_root: Node3D) -> void:
	# UPD-425 (critica do Mestre): usa as arvores DETALHADAS ja criadas p/ o
	# jogo (Goblin Scene 3D: abacateiro 188 pecas, abacateiro adulto 237,
	# paineira florida 232) escaladas p/ porte de calcada e rotacionadas por
	# hash — nunca mais copa de caixa. Decals de solo da paineira escondidos
	# (tapete de petalas nao cabe na faixa de calcada).
	var y0: float = _hs_world(p.x, p.y) + 0.20
	builder.call("_add_box", tools, "mat_concreto_estrutural", Vector3(p.x, y0 + 0.025, p.y), Vector3(1.15, 0.05, 1.15), h * 3.1)
	# UPD-425: rodizio equilibrado das 7 especies detalhadas por hash
	# (abacateiro, abacateiro adulto, paineira, palmeira organica + ipê,
	# figueira e pau-ferro NOVOS derivados; paineira/palmeira adultas
	# monumentais ficam fora — porte de calcada, nao de mata/parque)
	var sp_i: int = _tree_counter % 7
	_tree_counter += 1
	var paths_t: Array[String] = [TREE_AVOCADO, TREE_AVOCADO_ADULT, TREE_PAINEIRA, TREE_PALM, TREE_IPE, TREE_FIGUEIRA, TREE_PAUFERRO]
	var heights_t: Array[float] = [10.04, 16.25, 13.88, 10.54, 11.88, 12.42, 12.67]
	_tree_species[sp_i] = int(_tree_species.get(sp_i, 0)) + 1
	if sp_i == 3 and not _furniture_pt.has("palmeira"):
		_furniture_pt["palmeira"] = p
	var path_tree: String = paths_t[sp_i]
	var natural_h: float = heights_t[sp_i]
	var target_h: float = 3.9 + h * 1.4
	if sp_i == 3:
		target_h = maxf(target_h, 5.2)  # palmeira: copa proporcional so le a partir de ~5 m
	var scl: float = target_h / natural_h
	var packed_tree: PackedScene = load(path_tree) as PackedScene
	if packed_tree != null:
		var inst := packed_tree.instantiate() as Node3D
		inst.position = Vector3(p.x, y0 - 0.03, p.y)
		inst.rotation.y = h * TAU
		inst.scale = Vector3.ONE * scl
		for fn: Node in inst.find_children("*", "MeshInstance3D", true, false):
			if "decal" in fn.name.to_lower():
				(fn as MeshInstance3D).visible = false
		glb_root.add_child(inst)
	builder.call("_add_collision_box", body, Vector3(p.x, y0 + 1.2, p.y), Vector3(0.45, 2.4, 0.45), 0.0)


func _place_pot(builder: RefCounted, tools: Dictionary, body: StaticBody3D, p: Vector2, h: float, glb_root: Node3D) -> void:
	# UPD-425 (critica do Mestre: flor de mentira): vaso+roseira GLB oficiais
	# ja criados p/ o jogo (planter redondo baixo + roseira detalhada da
	# UPD-215/217), tamanhos naturais — nenhuma caixa-flor.
	var y0: float = _hs_world(p.x, p.y) + 0.20
	var yaw: float = h * TAU
	var packed_planter: PackedScene = load(PLANTER_ROUND) as PackedScene
	if packed_planter != null:
		var planter := packed_planter.instantiate() as Node3D
		planter.position = Vector3(p.x, y0, p.y)
		planter.rotation.y = yaw
		glb_root.add_child(planter)
	var packed_roses: PackedScene = load(ROSES_BUSH) as PackedScene
	if packed_roses != null:
		var roses := packed_roses.instantiate() as Node3D
		roses.position = Vector3(p.x, y0 + 0.30, p.y)
		roses.rotation.y = yaw + 0.7
		roses.scale = Vector3.ONE * 0.85
		glb_root.add_child(roses)
	builder.call("_add_collision_box", body, Vector3(p.x, y0 + 0.55, p.y), Vector3(0.7, 1.1, 0.7), yaw)


func _build_furniture(builder: RefCounted, comp_of: PackedInt32Array, skel: Dictionary, faces: Array) -> int:
	# MOBILIARIO URBANO (UPD-424): candidatos nascem do esqueleto (eixo) e so
	# sao aceitos se o pixel cair na faixa certa da mascara aceita:
	# calcada = EDT em [0.55, sw-0.15]; bueiro = nucleo asfalto (EDT >= sw+0.75).
	var tools: Dictionary = {}
	var body := StaticBody3D.new()
	body.name = "ColisaoMobiliario"
	var man_st := SurfaceTool.new()
	man_st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var glb_root := Node3D.new()
	glb_root.name = "plantas_glb"
	var nos_junc: Array = []
	for nv: Variant in skel.get("nos", []) as Array:
		var nd: Dictionary = nv as Dictionary
		if str(nd.get("tipo", "")) == "juncao":
			var loc: Array = nd.get("local", []) as Array
			if loc.size() >= 3:
				nos_junc.append(Vector2(float(loc[0]), float(loc[2])))
	var front_mids: Array = []
	var comercio_mids: Array = []
	for fv: Variant in faces:
		var face_f: Dictionary = fv as Dictionary
		var fr: Array = face_f.get("front", []) as Array
		if fr.size() < 2:
			continue
		var f0a: Array = fr[0] as Array
		var f1a: Array = fr[1] as Array
		var fm := Vector2((float(f0a[0]) + float(f1a[0])) * 0.5, (float(f0a[1]) + float(f1a[1])) * 0.5)
		front_mids.append(fm)
		if _lot_kind(face_f) == "comercio":
			comercio_mids.append(fm)
	var lamp_pts: Array = []
	var tree_pts: Array = []
	var pot_pts: Array = []
	var man_pts: Array = []
	var rej: Dictionary = {}
	var edges: Array = (skel.get("arestas", []) as Array).duplicate()
	edges.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a.get("de", 0)) * 1000 + int(a.get("para", 0)) < int(b.get("de", 0)) * 1000 + int(b.get("para", 0)))
	for ev: Variant in edges:
		var ed: Dictionary = ev as Dictionary
		var pts_e: Array = ed.get("pts", []) as Array
		if pts_e.size() < 2:
			continue
		var total_e: float = _polyline_len(pts_e)
		if total_e < 8.0:
			continue
		var ekey: String = "%d-%d" % [int(ed.get("de", 0)), int(ed.get("para", 0))]
		# --- tampas de bueiro no eixo (a cada 30 m, nucleo asfalto)
		var dm: float = 15.0
		while dm < total_e - 3.0:
			var sm: Dictionary = _sample_polyline(pts_e, dm)
			var pm: Vector2 = sm.get("p", Vector2.ZERO) as Vector2
			var dirm: Vector2 = sm.get("dir", Vector2.RIGHT) as Vector2
			var pcm: Vector2i = _px_of(pm.x, pm.y)
			var okm: bool = pcm.x >= 0 and pcm.y >= 0 and pcm.x < _w and pcm.y < _w and comp_of[_idx(pcm.x, pcm.y)] >= 0
			if okm:
				var swm: float = float(_comp_sw.get(comp_of[_idx(pcm.x, pcm.y)], 2.0))
				if _edt[_idx(pcm.x, pcm.y)] < swm + 0.75:
					okm = false
					rej["bueiro_fora_nucleo"] = int(rej.get("bueiro_fora_nucleo", 0)) + 1
			if okm and _near_any(pm, nos_junc, 8.0):
				okm = false
				rej["bueiro_juncao"] = int(rej.get("bueiro_juncao", 0)) + 1
			if okm and _near_any(pm, man_pts, 15.0):
				okm = false
				rej["bueiro_espaco"] = int(rej.get("bueiro_espaco", 0)) + 1
			if okm:
				_place_manhole(man_st, pm, atan2(dirm.x, dirm.y))
				man_pts.append(pm)
				if not _furniture_pt.has("bueiro"):
					_furniture_pt["bueiro"] = pm
			dm += 30.0
		# --- postes de luz na calcada (a cada 20 m, lado alternado)
		var dl: float = 10.0
		var idx_l: int = 0
		while dl < total_e - 4.0:
			var sl: Dictionary = _sample_polyline(pts_e, dl)
			var pa_l: Vector2 = sl.get("p", Vector2.ZERO) as Vector2
			var dir_l: Vector2 = sl.get("dir", Vector2.RIGHT) as Vector2
			var nrm_l := Vector2(-dir_l.y, dir_l.x)
			var pca_l: Vector2i = _px_of(pa_l.x, pa_l.y)
			var side_l: float = 1.0 if (idx_l + int(ed.get("de", 0))) % 2 == 0 else -1.0
			if pca_l.x >= 0 and pca_l.y >= 0 and pca_l.x < _w and pca_l.y < _w and comp_of[_idx(pca_l.x, pca_l.y)] >= 0:
				var swl: float = float(_comp_sw.get(comp_of[_idx(pca_l.x, pca_l.y)], 2.0))
				var cand_l: Vector2 = _sidewalk_search(pa_l, nrm_l, side_l, comp_of, swl, 0.5 + swl * 0.45)
				if cand_l.x > 9000.0:
					rej["poste_sem_banda"] = int(rej.get("poste_sem_banda", 0)) + 1
				elif _near_any(cand_l, nos_junc, 6.0):
					rej["poste_juncao"] = int(rej.get("poste_juncao", 0)) + 1
				elif _near_any(cand_l, lamp_pts, 14.0):
					rej["poste_espaco"] = int(rej.get("poste_espaco", 0)) + 1
				else:
					_place_lamp(builder, tools, body, cand_l, -nrm_l * side_l)
					lamp_pts.append(cand_l)
					if not _furniture_pt.has("lampada"):
						_furniture_pt["lampada"] = cand_l
			else:
				rej["poste_sem_eixo"] = int(rej.get("poste_sem_eixo", 0)) + 1
			idx_l += 1
			dl += 20.0
		# --- arvores de calcada (a cada ~38 m, lado por hash, longe de portas)
		var ht: float = _hash01(ekey + "#arv")
		var dt2: float = 10.0 + ht * 12.0
		while dt2 < total_e - 4.0:
			var st2: Dictionary = _sample_polyline(pts_e, dt2)
			var pa_t: Vector2 = st2.get("p", Vector2.ZERO) as Vector2
			var dir_t: Vector2 = st2.get("dir", Vector2.RIGHT) as Vector2
			var nrm_t := Vector2(-dir_t.y, dir_t.x)
			var pca_t: Vector2i = _px_of(pa_t.x, pa_t.y)
			var side_t: float = 1.0 if ht < 0.5 else -1.0
			if pca_t.x >= 0 and pca_t.y >= 0 and pca_t.x < _w and pca_t.y < _w and comp_of[_idx(pca_t.x, pca_t.y)] >= 0:
				var swt: float = float(_comp_sw.get(comp_of[_idx(pca_t.x, pca_t.y)], 2.0))
				var cand_t: Vector2 = _sidewalk_search(pa_t, nrm_t, side_t, comp_of, swt, maxf(0.75, swt - 0.55))
				if cand_t.x > 9000.0:
					rej["arvore_sem_banda"] = int(rej.get("arvore_sem_banda", 0)) + 1
				elif _near_any(cand_t, nos_junc, 6.0):
					rej["arvore_juncao"] = int(rej.get("arvore_juncao", 0)) + 1
				elif _near_any(cand_t, tree_pts, 18.0) or _near_any(cand_t, lamp_pts, 6.0):
					rej["arvore_espaco"] = int(rej.get("arvore_espaco", 0)) + 1
				elif _near_any(cand_t, front_mids, 2.5) or _near_any(cand_t, comercio_mids, 4.0):
					rej["arvore_porta"] = int(rej.get("arvore_porta", 0)) + 1
				else:
					_place_sidewalk_tree(builder, tools, body, cand_t, _hash01("arv%.1f,%.1f" % [cand_t.x, cand_t.y]), glb_root)
					tree_pts.append(cand_t)
					if not _furniture_pt.has("arvore"):
						_furniture_pt["arvore"] = cand_t
			else:
				rej["arvore_sem_eixo"] = int(rej.get("arvore_sem_eixo", 0)) + 1
			dt2 += 38.0
	# --- vasos nas frentes comerciais (1 por comercio, na calcada)
	for fv2: Variant in faces:
		var face_v: Dictionary = fv2 as Dictionary
		if _lot_kind(face_v) != "comercio":
			continue
		var fid_v: String = str(face_v.get("id", ""))
		var info_v: Dictionary = _lot_face_info.get(fid_v, {}) as Dictionary
		if info_v.is_empty():
			continue
		var n_in_v: Vector2 = info_v.get("n", Vector2.DOWN) as Vector2
		var u_v: Vector2 = info_v.get("u", Vector2.RIGHT) as Vector2
		var mid_v: Vector2 = info_v.get("midf", Vector2.ZERO) as Vector2
		var fw_v: float = float(info_v.get("tmax", 0.0)) - float(info_v.get("tmin", 0.0))
		var placed_v: bool = false
		for frac_v: float in [0.0, -0.28, 0.28, -0.45, 0.45]:
			if placed_v:
				break
			for off_n_v: float in [1.2, 1.7, 2.2, 2.7]:
				var cand_v: Vector2 = mid_v + u_v * (frac_v * fw_v) - n_in_v * off_n_v
				var pc_v: Vector2i = _px_of(cand_v.x, cand_v.y)
				if pc_v.x < 1 or pc_v.y < 1 or pc_v.x >= _w - 1 or pc_v.y >= _w - 1:
					continue
				var comp_v: int = comp_of[_idx(pc_v.x, pc_v.y)]
				if comp_v < 0:
					continue
				var sw_v: float = float(_comp_sw.get(comp_v, 2.0))
				var edt_v: float = _edt[_idx(pc_v.x, pc_v.y)]
				if edt_v < 0.55 or edt_v > sw_v - 0.15:
					continue
				if _near_any(cand_v, nos_junc, 5.0) or _near_any(cand_v, lamp_pts, 4.0) or _near_any(cand_v, tree_pts, 4.0) or _near_any(cand_v, pot_pts, 5.0):
					continue
				_place_pot(builder, tools, body, cand_v, _hash01(fid_v + "#vaso"), glb_root)
				pot_pts.append(cand_v)
				placed_v = true
				break
		if not placed_v:
			rej["vaso_sem_banda"] = int(rej.get("vaso_sem_banda", 0)) + 1
	# auditoria final: todo item recolocado na faixa certa da mascara?
	var viol: int = 0
	for pv3: Variant in lamp_pts + tree_pts + pot_pts:
		var pp3: Vector2 = pv3 as Vector2
		var pc3: Vector2i = _px_of(pp3.x, pp3.y)
		if pc3.x < 0 or pc3.y < 0 or pc3.x >= _w or pc3.y >= _w:
			viol += 1
			continue
		var comp3: int = comp_of[_idx(pc3.x, pc3.y)]
		if comp3 < 0:
			viol += 1
			continue
		var sw3: float = float(_comp_sw.get(comp3, 2.0))
		var edt3: float = _edt[_idx(pc3.x, pc3.y)]
		if edt3 < 0.55 or edt3 > sw3:
			viol += 1
	for pv4: Variant in man_pts:
		var pp4: Vector2 = pv4 as Vector2
		var pc4: Vector2i = _px_of(pp4.x, pp4.y)
		if pc4.x < 0 or pc4.y < 0 or pc4.x >= _w or pc4.y >= _w:
			viol += 1
			continue
		var comp4: int = comp_of[_idx(pc4.x, pc4.y)]
		if comp4 < 0 or _edt[_idx(pc4.x, pc4.y)] < float(_comp_sw.get(comp4, 2.0)) + 0.75:
			viol += 1
	var root := Node3D.new()
	root.name = "mobiliario_urbano"
	builder.call("_commit_tools", tools, root, body)
	if man_pts.size() > 0:
		man_st.generate_normals()
		var man_mi := MeshInstance3D.new()
		man_mi.name = "tampas_bueiro"
		man_mi.mesh = man_st.commit()
		man_mi.material_override = builder.call("_material_for", "mat_tampa_bueiro") as Material
		root.add_child(man_mi)
	root.add_child(glb_root)
	add_child(root)
	print("[PKIT] especies arvore (0=abacateiro 1=abacateiro_adulto 2=paineira 3=palmeira 4=ipe 5=figueira 6=pauferro): ", _tree_species)
	return viol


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
	var faces_r: Array = []
	if not pkg_text_r.is_empty():
		var pkg_r: Dictionary = JSON.parse_string(pkg_text_r) as Dictionary
		faces_r = pkg_r.get("faces", []) as Array
		_compute_lot_data(faces_r)
	_build_terrain()
	_build_street_surface(builder, comp_of)
	_build_lots(builder)
	var mob_viol: int = _build_furniture(builder, comp_of, skel, faces_r)
	if mob_viol > 0:
		fail.append("mobiliario: %d violacoes de faixa" % mob_viol)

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
	fill.light_color = Color(0.72, 0.74, 0.80)
	fill.light_energy = 0.25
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
		"arvore":
			var ap3: Vector2 = _furniture_pt.get("palmeira", Vector2(125.0, -125.0)) as Vector2
			target = Vector3(ap3.x, _hs_world(ap3.x, ap3.y) + 2.0, ap3.y)
			cam.position = target + Vector3(6.5, 3.2, 8.0)
		"bueiro":
			var mp3: Vector2 = _furniture_pt.get("bueiro", Vector2(125.0, -125.0)) as Vector2
			target = Vector3(mp3.x, _hs_world(mp3.x, mp3.y) + 0.1, mp3.y)
			cam.position = target + Vector3(1.8, 1.7, 2.4)
		"mobiliario":
			var fp3: Vector2 = _furniture_pt.get("lampada", Vector2(125.0, -125.0)) as Vector2
			target = Vector3(fp3.x, _hs_world(fp3.x, fp3.y) + 2.2, fp3.y)
			cam.position = target + Vector3(11.0, 4.0, 13.0)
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
