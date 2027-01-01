extends Node3D
## Prova pixel+kit v2 (correcao do picote visto pelo Mestre no print):
## 1) PREENCHIMENTO: runs de asfalto exatamente nos pixels rua+ponte das
##    componentes aceitas (tocadas pelo esqueleto) — garantia pixel=1 coisa.
## 2) RIBBON CONTINUA por aresta do esqueleto ate a divisa da juncao:
##    estacoes a cada 1,5 m, juntas em mitra nas dobras, largura por
##    estacao = 2*EDT da mascara escalando o perfil catalogado (mesmas
##    bandas/materiais/colisao do kit_builder), altura amostrada do mapa.
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua|ne|centro|oeste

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
var _perfis: Dictionary = {}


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


func _h_world(wx: float, wz: float) -> float:
	return _h_at(wx + _margin, wz + _size + _margin)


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
			# subdivide em pedacos de ate 4 m: altura amostrada nos cantos de cada
			# pedaco (run longo furava o terreno no meio da encosta)
			var cc0: int = c0
			while cc0 < c1:
				var cc1: int = mini(c1, cc0 + 4)
				var corners: Array[Vector3] = [
					Vector3(_local_x(float(cc0)), _h_at(float(cc0) + 0.5, float(r) + 0.5) + y_off, _local_z(float(r))),
					Vector3(_local_x(float(cc1)), _h_at(float(cc1) - 0.5, float(r) + 0.5) + y_off, _local_z(float(r))),
					Vector3(_local_x(float(cc0)), _h_at(float(cc0) + 0.5, float(r) + 0.5) + y_off, _local_z(float(r + 1))),
					Vector3(_local_x(float(cc1)), _h_at(float(cc1) - 0.5, float(r) + 0.5) + y_off, _local_z(float(r + 1))),
				]
				for oi: int in [0, 2, 1, 1, 2, 3]:
					tst.set_uv(Vector2(corners[oi].x, corners[oi].z) / 1.6)
					tst.add_vertex(corners[oi])
				runs += 1
				cc0 = cc1
	tst.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = tst.commit()
	mi.custom_aabb = AABB(Vector3(-_margin, -200.0, -(_size + _margin)), Vector3(float(_w), 500.0, float(_w)))
	mi.material_override = mat
	add_child(mi)
	return runs


func _accepted_mask(edges: Array) -> PackedByteArray:
	# componentes 4-conexas da mascara rua+ponte; aceita as tocadas pelo esqueleto
	var n: int = _w * _w
	var comp := PackedInt32Array()
	comp.resize(n)
	comp.fill(-1)
	var comp_size: Array[int] = []
	var stack: PackedInt32Array = PackedInt32Array()
	for start: int in range(n):
		var cid0: int = int(_classes[start])
		if (cid0 != RUA_ID and cid0 != PONTE_ID) or comp[start] >= 0:
			continue
		var id_new: int = comp_size.size()
		var sz: int = 0
		stack.clear()
		stack.append(start)
		comp[start] = id_new
		while not stack.is_empty():
			var cur: int = stack[stack.size() - 1]
			stack.resize(stack.size() - 1)
			sz += 1
			var cc: int = cur % _w
			var rr2: int = cur / _w
			for nb: Array in [[1, 0], [-1, 0], [0, 1], [0, -1]]:
				var nc: int = cc + int(nb[0])
				var nr: int = rr2 + int(nb[1])
				if nc < 0 or nr < 0 or nc >= _w or nr >= _w:
					continue
				var ni: int = _idx(nc, nr)
				if comp[ni] >= 0:
					continue
				var cidn: int = int(_classes[ni])
				if cidn == RUA_ID or cidn == PONTE_ID:
					comp[ni] = id_new
					stack.append(ni)
		comp_size.append(sz)
	var accepted: Dictionary = {}
	for ev: Variant in edges:
		var ed: Dictionary = ev as Dictionary
		for pv: Variant in ed.get("pts", []) as Array:
			var pa: Array = pv as Array
			var cc2: int = clampi(int(round(float(pa[0]) + _margin - 0.5)), 0, _w - 1)
			var rr3: int = clampi(int(round(float(pa[2]) + _size + _margin - 0.5)), 0, _w - 1)
			var ci: int = comp[_idx(cc2, rr3)]
			if ci >= 0:
				accepted[ci] = true
	var out := PackedByteArray()
	out.resize(n)
	var tot_px: int = 0
	var rej_px: int = 0
	for i: int in range(n):
		if comp[i] >= 0 and accepted.has(comp[i]):
			out[i] = 1
			tot_px += 1
		elif comp[i] >= 0:
			rej_px += 1
	print("[PKIT] mascara: componentes=", comp_size.size(), " aceitos_px=", tot_px, " rejeitados_px=", rej_px)
	return out


func _profile_points(class_via: String) -> Dictionary:
	# mesma construcao do kit_builder._profile_full (dz de plataforma 0,15)
	var prof: Dictionary = _perfis.get(class_via, {}) as Dictionary
	var bands: Array = prof.get("bandas_meia_secao", []) as Array
	var half_pts: Array[Vector2] = [Vector2.ZERO]
	var cum: float = 0.0
	for i: int in range(bands.size()):
		var band: Dictionary = bands[i] as Dictionary
		cum += float(band.get("largura_m", 0.0))
		var dz: Variant = band.get("dz_m", 0.0)
		var end_dz: float = 0.15
		if i == 0 and str(band.get("banda", "")) == "asfalto":
			end_dz = 0.0
		elif dz is float or dz is int:
			end_dz = float(dz)
		half_pts.append(Vector2(cum, end_dz))
	if bands.size() > 0:
		var first_dz: Variant = (bands[0] as Dictionary).get("dz_m", 0.0)
		if first_dz is float or first_dz is int:
			half_pts[0] = Vector2(0.0, float(first_dz))
		else:
			half_pts[0] = Vector2(0.0, 0.15)
	var points: Array[Vector2] = []
	for i: int in range(half_pts.size() - 1, 0, -1):
		points.append(Vector2(-half_pts[i].x, half_pts[i].y))
	for p: Vector2 in half_pts:
		points.append(p)
	var seg_mats: Array[String] = []
	for i: int in range(bands.size() - 1, -1, -1):
		seg_mats.append(str((bands[i] as Dictionary).get("material_id", "")))
	for i: int in range(bands.size()):
		seg_mats.append(str((bands[i] as Dictionary).get("material_id", "")))
	var edge_l: Vector2 = points[0]
	var edge_r: Vector2 = points[points.size() - 1]
	points.insert(0, Vector2(edge_l.x, edge_l.y - 1.2))
	points.append(Vector2(edge_r.x, edge_r.y - 1.2))
	seg_mats.insert(0, "mat_terra_saia")
	seg_mats.append("mat_terra_saia")
	var ea_m: float = float((bands[0] as Dictionary).get("largura_m", 3.5)) if bands.size() > 0 else 3.5
	return {"points": points, "seg_mats": seg_mats, "total_m": float(prof.get("total_m", 12.5)), "ea_m": ea_m}


func _tool_for(tools: Dictionary, mat_id: String) -> SurfaceTool:
	if not tools.has(mat_id):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[mat_id] = st
	return tools[mat_id] as SurfaceTool


func _build_edge_ribbon(builder: RefCounted, ed: Dictionary, node_by_id: Dictionary) -> Node3D:
	var pts_in: Array = ed.get("pts", []) as Array
	var widths_in: Array = ed.get("larguras", []) as Array
	if pts_in.size() < 2 or widths_in.is_empty():
		return null
	# SEM extensao ate o centro do no: a ribbon para na divisa do territorio
	# da juncao e o preenchimento pixel-exato cobre a juncao (sem abas).
	var spine_raw: Array[Vector3] = []
	var w_raw: Array[float] = []
	for pi: int in range(pts_in.size()):
		var pa: Array = pts_in[pi] as Array
		spine_raw.append(Vector3(float(pa[0]), float(pa[1]), float(pa[2])))
		w_raw.append(float(widths_in[mini(pi, widths_in.size() - 1)]))
	# reamostra a cada ~1,5 m interpolando largura
	var acc: Array[float] = [0.0]
	for i: int in range(1, spine_raw.size()):
		acc.append(acc[i - 1] + Vector2(spine_raw[i].x - spine_raw[i - 1].x, spine_raw[i].z - spine_raw[i - 1].z).length())
	var total_len: float = acc[acc.size() - 1]
	if total_len < 0.5:
		return null
	# aresta curta juncao x juncao = miolo de blob de juncao: so preenchimento
	var de_tipo: String = str((node_by_id.get(int(ed.get("de", -1)), {}) as Dictionary).get("tipo", ""))
	var para_tipo: String = str((node_by_id.get(int(ed.get("para", -1)), {}) as Dictionary).get("tipo", ""))
	if de_tipo == "juncao" and para_tipo == "juncao" and total_len < 10.0:
		return null
	var nst: int = maxi(2, int(round(total_len / 1.5)))
	var st_p: Array[Vector3] = []
	var st_w: Array[float] = []
	for k: int in range(nst + 1):
		var d: float = total_len * float(k) / float(nst)
		var j: int = 1
		while j < acc.size() - 1 and acc[j] < d:
			j += 1
		var seg_l: float = maxf(acc[j] - acc[j - 1], 0.001)
		var t: float = (d - acc[j - 1]) / seg_l
		var p: Vector3 = spine_raw[j - 1].lerp(spine_raw[j], t)
		p.y = _h_world(p.x, p.z)
		st_p.append(p)
		st_w.append(lerpf(w_raw[j - 1], w_raw[j], t))
	# suavizacao leve (1 passada, pontas fixas) — sem sair do corredor do esqueleto
	var sm: Array[Vector3] = st_p.duplicate()
	for i: int in range(1, st_p.size() - 1):
		sm[i] = st_p[i] * 0.6 + (st_p[i - 1] + st_p[i + 1]) * 0.2
		sm[i].y = _h_world(sm[i].x, sm[i].z)
	st_p = sm
	# larguras: mediana de 3 (EDT perto de juncao incha e torceria a fita)
	var sw2: Array[float] = st_w.duplicate()
	for i: int in range(1, st_w.size() - 1):
		var trio: Array[float] = [st_w[i - 1], st_w[i], st_w[i + 1]]
		trio.sort()
		sw2[i] = trio[1]
	st_w = sw2
	# classe pelo mediana das larguras da aresta; escala por estacao = w_mascara/total_classe
	var sorted_w: Array[float] = st_w.duplicate()
	sorted_w.sort()
	var med_w: float = sorted_w[sorted_w.size() / 2]
	# aresta juncao x juncao mais curta que 1,5x a largura local = miolo de
	# blob de juncao: sem ribbon (perfil atravessaria a praca de asfalto)
	if de_tipo == "juncao" and para_tipo == "juncao" and total_len < 1.5 * med_w:
		return null
	var class_via: String = "Rua"
	if med_w >= 17.0:
		class_via = "Avenida"
	elif med_w < 9.5:
		class_via = "Travessa"
	var prof: Dictionary = _profile_points(class_via)
	var prof_pts: Array = prof["points"] as Array
	var seg_mats: Array = prof["seg_mats"] as Array
	var class_total: float = float(prof["total_m"])
	# extremos de ponta morta ganham tampa via saia ja no perfil; juncao: sem tampa
	var root := Node3D.new()
	root.name = "ribbon_e" + str(ed.get("de", "?")) + "_" + str(ed.get("para", "?"))
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var tools: Dictionary = {}
	var cumlen: Array[float] = [0.0]
	for i: int in range(1, st_p.size()):
		cumlen.append(cumlen[i - 1] + Vector2(st_p[i].x - st_p[i - 1].x, st_p[i].z - st_p[i - 1].z).length())
	var cumw: Array[float] = [0.0]
	for k: int in range(prof_pts.size() - 1):
		var pk_a: Vector2 = prof_pts[k] as Vector2
		var pk_b: Vector2 = prof_pts[k + 1] as Vector2
		cumw.append(cumw[k] + absf(pk_b.x - pk_a.x))
	for i: int in range(st_p.size()):
		var t_in: Vector2 = Vector2.ZERO
		var t_out: Vector2 = Vector2.ZERO
		if i > 0:
			t_in = Vector2(st_p[i].x - st_p[i - 1].x, st_p[i].z - st_p[i - 1].z).normalized()
		if i < st_p.size() - 1:
			t_out = Vector2(st_p[i + 1].x - st_p[i].x, st_p[i + 1].z - st_p[i].z).normalized()
		var tang: Vector2 = (t_in + t_out)
		if tang.length() < 0.01:
			tang = t_out if t_out.length() > 0.01 else t_in
		tang = tang.normalized()
		var nrm := Vector2(-tang.y, tang.x)
		var cos_half: float = 1.0
		if t_in.length() > 0.01 and t_out.length() > 0.01:
			cos_half = sqrt(maxf((1.0 + t_in.dot(t_out)) * 0.5, 0.05))
		var miter: float = clampf(1.0 / maxf(cos_half, 0.55), 1.0, 1.35)
		var scale_w: float = clampf(st_w[i] / class_total, 0.6, 1.12)
		# afunilamento nas pontas: a 3 m da divisa o perfil vira so asfalto
		var d_end: float = minf(cumlen[i], cumlen[cumlen.size() - 1] - cumlen[i])
		var taper: float = clampf(d_end / 4.0, 0.0, 1.0)
		_stash.append({"n": nrm, "miter": miter, "scale": scale_w, "taper": taper, "ea": float(prof["ea_m"])})
	for i: int in range(st_p.size() - 1):
		var a_info: Dictionary = _stash[i] as Dictionary
		var b_info: Dictionary = _stash[i + 1] as Dictionary
		for k: int in range(prof_pts.size() - 1):
			var mat_id: String = str(seg_mats[k])
			var tile: float = float(builder.call("_tile_m", mat_id))
			var pa2: Vector2 = prof_pts[k] as Vector2
			var pb2: Vector2 = prof_pts[k + 1] as Vector2
			var va: Vector3 = _corner(st_p[i], a_info, pa2)
			var vb: Vector3 = _corner(st_p[i], a_info, pb2)
			var vc: Vector3 = _corner(st_p[i + 1], b_info, pb2)
			var vd: Vector3 = _corner(st_p[i + 1], b_info, pa2)
			var st: SurfaceTool = _tool_for(tools, mat_id)
			var v0: float = cumw[k] / tile
			var v1: float = cumw[k + 1] / tile
			st.set_uv(Vector2(cumlen[i] / tile, v0))
			st.add_vertex(va)
			st.set_uv(Vector2(cumlen[i + 1] / tile, v0))
			st.add_vertex(vc)
			st.set_uv(Vector2(cumlen[i] / tile, v1))
			st.add_vertex(vb)
			st.set_uv(Vector2(cumlen[i] / tile, v0))
			st.add_vertex(va)
			st.set_uv(Vector2(cumlen[i + 1] / tile, v1))
			st.add_vertex(vd)
			st.set_uv(Vector2(cumlen[i + 1] / tile, v0))
			st.add_vertex(vc)
	_stash.clear()
	builder.call("_commit_tools", tools, root, body)
	# colisao: caixa por estacao sobre a faixa de asfalto+calçada (segmento a segmento)
	for i: int in range(st_p.size() - 1):
		var seg_len2: float = cumlen[i + 1] - cumlen[i]
		if seg_len2 < 0.1:
			continue
		var mid2: Vector3 = (st_p[i] + st_p[i + 1]) * 0.5
		var dir2 := Vector2(st_p[i + 1].x - st_p[i].x, st_p[i + 1].z - st_p[i].z)
		var wcol: float = clampf((st_w[i] + st_w[i + 1]) * 0.5, 2.0, class_total)
		builder.call("_add_collision_box", body, Vector3(mid2.x, mid2.y + 0.05, mid2.z), Vector3(wcol, 0.3, seg_len2 + 0.4), atan2(dir2.x, dir2.y))
	return root


var _stash: Array = []


func _corner(spine: Vector3, info: Dictionary, prof_pt: Vector2) -> Vector3:
	var nrm: Vector2 = info["n"] as Vector2
	var miter: float = float(info["miter"])
	var scale_w: float = float(info["scale"])
	var taper: float = float(info.get("taper", 1.0))
	var ea: float = float(info.get("ea", 3.5))
	var px: float = prof_pt.x
	var py: float = prof_pt.y
	if taper < 1.0 and absf(px) > ea:
		# so a ALTURA afunila (calçada desce ao asfalto); largura fica — sem barbatanas
		py = lerpf(0.03, py, taper)
	var off: Vector2 = nrm * (px * scale_w * miter)
	var wx: float = spine.x + off.x
	var wz: float = spine.z + off.y
	var base_y: float = maxf(spine.y, _h_world(wx, wz))
	return Vector3(wx, base_y + py + 0.05, wz)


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
	var cat_text: String = FileAccess.get_file_as_string("res://tools/catalogo_pecas_rua.json")
	var cat: Dictionary = JSON.parse_string(cat_text) as Dictionary
	_perfis = cat.get("perfis_classe", {}) as Dictionary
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

	# 1) preenchimento pixel-exato por baixo (garantia de cobertura)
	var amask: PackedByteArray = _accepted_mask(edges)
	var fill_mat: Material = builder.call("_material_for", "mat_asfalto") as Material
	var fruns: int = _quad_runs(amask, 0.03, fill_mat, "preenchimento_pixels")
	print("[PKIT] preenchimento runs=", fruns)

	# 2) ribbons continuas do kit ao longo do esqueleto (ate o centro dos nos)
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
		var ribbon: Node3D = _build_edge_ribbon(builder, ed, node_by_id)
		if ribbon == null:
			skipped += 1
			continue
		add_child(ribbon)
		built += 1
		var elen: float = float(ed.get("comprimento_m", 0.0))
		var pts: Array = ed.get("pts", []) as Array
		if pts.size() >= 2:
			var pa: Array = pts[0] as Array
			var pb: Array = pts[pts.size() - 1] as Array
			var mid: Vector3 = Vector3((float(pa[0]) + float(pb[0])) * 0.5, 0.0, (float(pa[2]) + float(pb[2])) * 0.5)
			mid.y = _h_world(mid.x, mid.z)
			if elen > longest_len:
				longest_len = elen
				longest_mid = mid
			if probe_pt == Vector3.ZERO and elen > 60.0:
				probe_pt = mid
				probe_y = mid.y
	print("[PKIT] ribbons=", built, " arestas puladas=", skipped)
	if built <= 0:
		fail.append("nenhuma ribbon montada")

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
	var zoom_targets: Dictionary = {
		"ne": Vector3(204.5, 0.0, -211.5),
		"centro": Vector3(205.5, 0.0, -140.0),
		"oeste": Vector3(77.5, 0.0, -128.5),
	}
	match view:
		"overview":
			cam.position = Vector3(125.0, mid_y + 290.0, 130.0)
		"rua":
			target = longest_mid if longest_mid != Vector3.ZERO else center
			cam.position = target + Vector3(30.0, 22.0, 30.0)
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
