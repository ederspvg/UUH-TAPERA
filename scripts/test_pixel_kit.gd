extends Node3D
## Prova pixel+kit v3 (UPD-419): sistema unico de ruas sobre a mascara.
## - Eixo fiel: esqueleto da mascara CRUA (gen_pixel_skeleton sem suavizar).
## - CADEIAS: ruas costuradas atraves das juncoes pela continuacao mais reta.
## - Largura por estacao: raios perpendiculares ate sair da mascara (a borda
##   da fita encosta na divisa pintada); perfil continuo derivado da largura.
## - Datum unico: altura do mapa amostrada na estacao (mediana transversal).
## - Asfalto unico: UV planar mundial em fita, preenchimento e juncoes.
## - Juncao = preenchimento (grade pixel) + pecas rua_canto entre bracos;
##   fita nao entra no territorio da juncao. Colisao das mesmas estacoes.
## Rode: godot --path . scenes/test_pixel_kit.tscn -- --autocapture --view=top|overview|rua|ne|centro|oeste

const PIXEL_DIR := "res://data/tapera_atual/pixel"
const PROOF_DIR := "res://temp_assets/pixel_proof"
const KIT_PATH := "res://scripts/kit_builder.gd"
const RUA_ID := 3
const PONTE_ID := 4
const SEG_MATS: Array[String] = ["mat_terra_saia", "mat_calcada", "mat_guia", "mat_sarjeta", "mat_asfalto", "mat_asfalto", "mat_sarjeta", "mat_guia", "mat_calcada", "mat_terra_saia"]

var _w: int = 0
var _classes: PackedByteArray = PackedByteArray()
var _heights: PackedFloat32Array = PackedFloat32Array()
var _margin: float = 25.0
var _size: float = 250.0
var _territory: PackedInt32Array = PackedInt32Array()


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


func _in_territory(wx: float, wz: float) -> bool:
	if _territory.is_empty():
		return false
	var col: int = int(floor(wx + _margin))
	var row: int = int(floor(wz + _size + _margin))
	if col < 0 or row < 0 or col >= _w or row >= _w:
		return false
	return _territory[_idx(col, row)] > 0


func _mask_at(wx: float, wz: float) -> bool:
	var col: int = int(floor(wx + _margin))
	var row: int = int(floor(wz + _size + _margin))
	if col < 0 or row < 0 or col >= _w or row >= _w:
		return false
	var cid: int = int(_classes[_idx(col, row)])
	return cid == RUA_ID or cid == PONTE_ID


func _width_at(p: Vector3, n: Vector2) -> float:
	var total: float = 0.0
	for sgn: float in [1.0, -1.0]:
		var d: float = 0.0
		while d < 32.0 and _mask_at(p.x + n.x * sgn * (d + 0.5), p.z + n.y * sgn * (d + 0.5)):
			d += 0.5
		total += d + 0.5
	return total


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
			# vao sob a rua: triangulo do terreno cruzando a divisa enterrava a
			# fita nas bordas (defeito oeste). O preenchimento cobre a mascara.
			var cen_c: int = clampi(int((float(i + 0) * float(step) + 0.5 + float(i + 1) * float(step) + 0.5) * 0.5), 0, _w - 1)
			var cen_r: int = clampi(int((float(j + 0) * float(step) + 0.5 + float(j + 1) * float(step) + 0.5) * 0.5), 0, _w - 1)
			var cen_cls: int = int(_classes[_idx(cen_c, cen_r)])
			if cen_cls == RUA_ID or cen_cls == PONTE_ID:
				continue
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


func _quad_runs(mask: PackedByteArray, y_off: float, mat: Material, node_name: String, uv_div: float) -> int:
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
			var cc0: int = c0
			while cc0 < c1:
				var cc1: int = mini(c1, cc0 + 4)
				# alturas nas ARESTAS compartilhadas entre fileiras (sem degrau de 1 m)
				var corners: Array[Vector3] = [
					Vector3(_local_x(float(cc0)), _h_at(float(cc0) + 0.5, float(r)) + y_off, _local_z(float(r))),
					Vector3(_local_x(float(cc1)), _h_at(float(cc1) - 0.5, float(r)) + y_off, _local_z(float(r))),
					Vector3(_local_x(float(cc0)), _h_at(float(cc0) + 0.5, float(r + 1)) + y_off, _local_z(float(r + 1))),
					Vector3(_local_x(float(cc1)), _h_at(float(cc1) - 0.5, float(r + 1)) + y_off, _local_z(float(r + 1))),
				]
				for oi: int in [0, 2, 1, 1, 2, 3]:
					tst.set_uv(Vector2(corners[oi].x, corners[oi].z) / uv_div)
					tst.add_vertex(corners[oi])
				runs += 1
				cc0 = cc1
	tst.index()
	tst.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = tst.commit()
	mi.custom_aabb = AABB(Vector3(-_margin, -200.0, -(_size + _margin)), Vector3(float(_w), 500.0, float(_w)))
	mi.material_override = mat
	add_child(mi)
	return runs


func _accepted_mask(edges: Array) -> PackedByteArray:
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


func _tool_for(tools: Dictionary, mat_id: String) -> SurfaceTool:
	if not tools.has(mat_id):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[mat_id] = st
	return tools[mat_id] as SurfaceTool


func _node_local(nd: Dictionary) -> Vector3:
	var loc: Array = nd.get("local", []) as Array
	if loc.size() == 3:
		return Vector3(float(loc[0]), float(loc[1]), float(loc[2]))
	return Vector3.ZERO


## pts da aresta orientados a partir do no `from_id` (primeiro pt perto dele)
func _oriented_edge(ed: Dictionary, from_id: int, node_by_id: Dictionary, reverse_out: Array) -> Array:
	var pts: Array = (ed.get("pts", []) as Array).duplicate()
	var widths: Array = (ed.get("larguras", []) as Array).duplicate()
	if pts.size() < 2:
		reverse_out.clear()
		return pts
	var from_pos: Vector3 = _node_local(node_by_id.get(from_id, {}) as Dictionary)
	var p0: Array = pts[0] as Array
	var p1: Array = pts[pts.size() - 1] as Array
	var d0: float = Vector2(float(p0[0]) - from_pos.x, float(p0[2]) - from_pos.z).length()
	var d1: float = Vector2(float(p1[0]) - from_pos.x, float(p1[2]) - from_pos.z).length()
	var rev: bool = d1 < d0
	if rev:
		pts.reverse()
	reverse_out.clear()
	reverse_out.append(rev)
	return pts


func _build_chains(edges: Array, node_by_id: Dictionary) -> Array:
	# adjacencia no -> arestas
	var adj: Dictionary = {}
	for ei: int in range(edges.size()):
		var ed: Dictionary = edges[ei] as Dictionary
		for nid_v: Variant in [int(ed.get("de", -1)), int(ed.get("para", -1))]:
			var nid: int = int(nid_v)
			if not adj.has(nid):
				adj[nid] = []
			(adj[nid] as Array).append(ei)
	var used: Dictionary = {}
	var chains: Array = []

	var starts: Array[int] = []
	for nid_v: Variant in adj.keys():
		var nd: Dictionary = node_by_id.get(int(nid_v), {}) as Dictionary
		if str(nd.get("tipo", "")) == "ponta":
			starts.append(int(nid_v))
	starts.sort()
	# comeca nas pontas; depois qualquer aresta restante (ciclos)
	var start_queue: Array = []
	for s: int in starts:
		start_queue.append(s)
	for nid2: Variant in adj.keys():
		start_queue.append(int(nid2))

	for start_node_v: Variant in start_queue:
		var start_node: int = int(start_node_v)
		for ei0_v: Variant in adj.get(start_node, []) as Array:
			var ei0: int = int(ei0_v)
			if used.has(ei0):
				continue
			# caminha a cadeia a partir deste comeco
			var chain_pts: Array[Vector3] = []
			var chain_fw: Array[float] = []
			var cur_node: int = start_node
			var cur_edge: int = ei0
			var first_edge: int = ei0
			var guard: int = 0
			while cur_edge >= 0 and not used.has(cur_edge) and guard < 200:
				guard += 1
				used[cur_edge] = true
				var ed2: Dictionary = edges[cur_edge] as Dictionary
				var rev_holder: Array = []
				var pts: Array = _oriented_edge(ed2, cur_node, node_by_id, rev_holder)
				if pts.size() < 2:
					break
				var widths: Array = ed2.get("larguras", []) as Array
				var rev: bool = rev_holder.size() > 0 and bool(rev_holder[0])
				var from_i: int = 0
				if not chain_pts.is_empty():
					from_i = 1  # primeiro pt duplica o fim da cadeia
				for pi: int in range(from_i, pts.size()):
					var pa: Array = pts[pi] as Array
					chain_pts.append(Vector3(float(pa[0]), 0.0, float(pa[2])))
					var wi: int = pi if not rev else pts.size() - 1 - pi
					chain_fw.append(float(widths[mini(wi, maxi(widths.size() - 1, 0))]) if widths.size() > 0 else 10.0)
				var de_id: int = int(ed2.get("de", -1))
				var pa_id: int = int(ed2.get("para", -1))
				var next_node: int = pa_id if cur_node == de_id else de_id
				# direcao de chegada
				var dir_in := Vector2.ZERO
				if chain_pts.size() >= 2:
					dir_in = Vector2(chain_pts[chain_pts.size() - 1].x - chain_pts[chain_pts.size() - 2].x, chain_pts[chain_pts.size() - 1].z - chain_pts[chain_pts.size() - 2].z)
					if dir_in.length() < 0.01:
						dir_in = Vector2(1.0, 0.0)
					dir_in = dir_in.normalized()
				var nd_next: Dictionary = node_by_id.get(next_node, {}) as Dictionary
				if str(nd_next.get("tipo", "")) == "ponta":
					cur_node = next_node
					break
				# continua pela aresta nao usada mais reta a partir do no
				var best_e: int = -1
				var best_dot: float = -2.0
				for ei_v: Variant in adj.get(next_node, []) as Array:
					var ei_c: int = int(ei_v)
					if used.has(ei_c):
						continue
					var ed_c: Dictionary = edges[ei_c] as Dictionary
					var rh: Array = []
					var pts_c: Array = _oriented_edge(ed_c, next_node, node_by_id, rh)
					if pts_c.size() < 2:
						continue
					var pa_c: Array = pts_c[0] as Array
					var pb_c: Array = pts_c[mini(1, pts_c.size() - 1)] as Array
					var dir_out := Vector2(float(pb_c[0]) - float(pa_c[0]), float(pb_c[2]) - float(pa_c[2]))
					if dir_out.length() < 0.01:
						continue
					var dot: float = dir_in.dot(dir_out.normalized())
					if dot > best_dot:
						best_dot = dot
						best_e = ei_c
				cur_node = next_node
				cur_edge = best_e
				if cur_edge == first_edge:
					break
			if chain_pts.size() >= 2:
				chains.append({"pts": chain_pts, "fw": chain_fw})
	return chains


func _station_points(width: float) -> Array[Vector2]:
	# perfil continuo: calcada 14,5% (1..3 m), guia 0,25, sarjeta 0,5, resto asfalto
	var sidewalk: float = clampf(width * 0.145, 1.0, 3.0)
	var asph: float = maxf(1.2, width * 0.5 - sidewalk - 0.75)
	var half: Array[Vector2] = [
		Vector2(0.0, 0.06),
		Vector2(asph, 0.0),
		Vector2(asph + 0.5, -0.02),
		Vector2(asph + 0.75, 0.15),
		Vector2(asph + 0.75 + sidewalk, 0.15),
	]
	var points: Array[Vector2] = []
	for i: int in range(half.size() - 1, 0, -1):
		points.append(Vector2(-half[i].x, half[i].y))
	for p: Vector2 in half:
		points.append(p)
	var el: Vector2 = points[0]
	var er: Vector2 = points[points.size() - 1]
	points.insert(0, Vector2(el.x, el.y - 1.2))
	points.append(Vector2(er.x, er.y - 1.2))
	return points


func _build_chain_ribbon(builder: RefCounted, chain: Dictionary, jun_nodes: Array, chain_idx: int) -> Node3D:
	var raw_pts: Array = chain["pts"] as Array
	var raw_fw: Array = chain["fw"] as Array
	if raw_pts.size() < 2:
		return null
	# comprimento total e reamostragem a cada 1,5 m
	var acc: Array[float] = [0.0]
	for i: int in range(1, raw_pts.size()):
		var a: Vector3 = raw_pts[i - 1] as Vector3
		var b: Vector3 = raw_pts[i] as Vector3
		acc.append(acc[i - 1] + Vector2(b.x - a.x, b.z - a.z).length())
	var total_len: float = acc[acc.size() - 1]
	if total_len < 1.0:
		return null
	var nst: int = maxi(2, int(round(total_len / 1.5)))
	var st_p: Array[Vector3] = []
	var st_fw: Array[float] = []
	for k: int in range(nst + 1):
		var d: float = total_len * float(k) / float(nst)
		var j: int = 1
		while j < acc.size() - 1 and acc[j] < d:
			j += 1
		var seg_l: float = maxf(acc[j] - acc[j - 1], 0.001)
		var t: float = (d - acc[j - 1]) / seg_l
		var pa: Vector3 = raw_pts[j - 1] as Vector3
		var pb: Vector3 = raw_pts[j] as Vector3
		st_p.append(pa.lerp(pb, t))
		var fwa: float = float(raw_fw[mini(j - 1, raw_fw.size() - 1)]) if raw_fw.size() > 0 else 10.0
		var fwb: float = float(raw_fw[mini(j, raw_fw.size() - 1)]) if raw_fw.size() > 0 else 10.0
		st_fw.append(lerpf(fwa, fwb, t))
	# suavizacao leve do eixo (pontas fixas)
	var sm: Array[Vector3] = st_p.duplicate()
	for i: int in range(1, st_p.size() - 1):
		sm[i] = st_p[i] * 0.75 + (st_p[i - 1] + st_p[i + 1]) * 0.125
	st_p = sm
	# tangentes, largura por raio na mascara, datum (mediana transversal), dentro-de-juncao
	var st_w: Array[float] = []
	var st_datum: Array[float] = []
	var st_inj: Array[bool] = []
	var st_nrm: Array[Vector2] = []
	for i: int in range(st_p.size()):
		var t_in := Vector2.ZERO
		var t_out := Vector2.ZERO
		if i > 0:
			t_in = Vector2(st_p[i].x - st_p[i - 1].x, st_p[i].z - st_p[i - 1].z)
		if i < st_p.size() - 1:
			t_out = Vector2(st_p[i + 1].x - st_p[i].x, st_p[i + 1].z - st_p[i].z)
		var tang: Vector2 = (t_in + t_out)
		if tang.length() < 0.01:
			tang = t_out if t_out.length() > 0.01 else Vector2(1.0, 0.0)
		tang = tang.normalized()
		var nrm := Vector2(-tang.y, tang.x)
		# mitra: normal bissetriz escalada p/ a quina externa nao abrir vao
		var miter: float = 1.0
		if t_in.length() > 0.01 and t_out.length() > 0.01:
			var cos_half: float = sqrt(maxf((1.0 + t_in.normalized().dot(t_out.normalized())) * 0.5, 0.05))
			miter = clampf(1.0 / maxf(cos_half, 0.55), 1.0, 1.35)
		st_nrm.append(nrm * miter)
		var w_ray: float = _width_at(st_p[i], nrm)
		var w_use: float = w_ray if w_ray >= 2.0 else st_fw[i]
		st_w.append(w_use)
		var off: float = minf(w_use * 0.35, 4.0)
		var hs: Array[float] = [
			_h_world(st_p[i].x - nrm.x * off, st_p[i].z - nrm.y * off),
			_h_world(st_p[i].x, st_p[i].z),
			_h_world(st_p[i].x + nrm.x * off, st_p[i].z + nrm.y * off),
		]
		hs.sort()
		st_datum.append(hs[1])
		var inj: bool = _in_territory(st_p[i].x, st_p[i].z)
		if not inj:
			# alem do territorio:+3 m o esqueleto do braco ainda curva ao redor
			# do aglomerado (gancho) — suprime tambem, o anel cobre a calcada
			for jn_v: Variant in jun_nodes:
				var jn: Dictionary = jn_v as Dictionary
				var jp: Vector3 = _node_local(jn)
				if Vector2(st_p[i].x - jp.x, st_p[i].z - jp.z).length() < float(jn.get("raio_px", 6.0)) + 3.0:
					inj = true
					break
		st_inj.append(inj)
	# larguras: media movel (raio 2) duas passadas — continua ao longo da cadeia
	for _pass: int in range(2):
		var sw2: Array[float] = st_w.duplicate()
		for i: int in range(st_w.size()):
			var ssum: float = 0.0
			var cnt: int = 0
			for k: int in range(maxi(0, i - 2), mini(st_w.size(), i + 3)):
				ssum += st_w[k]
				cnt += 1
			sw2[i] = ssum / float(cnt)
		st_w = sw2
	# perto da juncao a largura afunila para a largura do braco (fw do
	# esqueleto): o raio perpendicular abre no blob e fazia cunha na boca
	var fw_sm: Array[float] = st_fw.duplicate()
	for i: int in range(fw_sm.size()):
		var ssum2: float = 0.0
		var cnt2: int = 0
		for k: int in range(maxi(0, i - 2), mini(fw_sm.size(), i + 3)):
			ssum2 += st_fw[k]
			cnt2 += 1
		fw_sm[i] = ssum2 / float(cnt2)
	for i: int in range(st_p.size()):
		var dmin: float = 1e9
		for jn_v: Variant in jun_nodes:
			var jn: Dictionary = jn_v as Dictionary
			var jp: Vector3 = _node_local(jn)
			var sup_r: float = clampf(float(jn.get("raio_px", 6.0)) * 0.6, 4.0, 12.0)
			var dd: float = Vector2(st_p[i].x - jp.x, st_p[i].z - jp.z).length() - sup_r
			dmin = minf(dmin, dd)
		if dmin < 8.0:
			var tb: float = clampf(dmin / 8.0, 0.0, 1.0)
			st_w[i] = lerpf(fw_sm[i], st_w[i], tb)
	# monta a fita
	var root := Node3D.new()
	root.name = "cadeia_" + str(chain_idx)
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var tools: Dictionary = {}
	var prof_cache: Array = []
	for i: int in range(st_p.size()):
		prof_cache.append(_station_points(st_w[i]))
	for i: int in range(st_p.size() - 1):
		if st_inj[i] or st_inj[i + 1]:
			continue
		var pts_a: Array = prof_cache[i] as Array
		var pts_b: Array = prof_cache[i + 1] as Array
		for k: int in range(pts_a.size() - 1):
			var mat_id: String = SEG_MATS[k]
			var tile: float = float(builder.call("_tile_m", mat_id))
			var va: Vector3 = _corner_pt(st_p[i], st_datum[i], st_nrm[i], pts_a[k] as Vector2)
			var vb: Vector3 = _corner_pt(st_p[i], st_datum[i], st_nrm[i], pts_a[k + 1] as Vector2)
			var vc: Vector3 = _corner_pt(st_p[i + 1], st_datum[i + 1], st_nrm[i + 1], pts_b[k + 1] as Vector2)
			var vd: Vector3 = _corner_pt(st_p[i + 1], st_datum[i + 1], st_nrm[i + 1], pts_b[k] as Vector2)
			var st: SurfaceTool = _tool_for(tools, mat_id)
			st.set_uv(Vector2(va.x, va.z) / tile)
			st.add_vertex(va)
			st.set_uv(Vector2(vc.x, vc.z) / tile)
			st.add_vertex(vc)
			st.set_uv(Vector2(vb.x, vb.z) / tile)
			st.add_vertex(vb)
			st.set_uv(Vector2(va.x, va.z) / tile)
			st.add_vertex(va)
			st.set_uv(Vector2(vd.x, vd.z) / tile)
			st.add_vertex(vd)
			st.set_uv(Vector2(vc.x, vc.z) / tile)
			st.add_vertex(vc)
		# colisao da estacao
		var mid: Vector3 = (st_p[i] + st_p[i + 1]) * 0.5
		var dirv := Vector2(st_p[i + 1].x - st_p[i].x, st_p[i + 1].z - st_p[i].z)
		var seg_len: float = dirv.length()
		if seg_len > 0.05:
			builder.call("_add_collision_box", body, Vector3(mid.x, (st_datum[i] + st_datum[i + 1]) * 0.5 + 0.04, mid.z), Vector3((st_w[i] + st_w[i + 1]) * 0.5, 0.3, seg_len + 0.6), atan2(dirv.x, dirv.y))
	# tampas nas pontas mortas (primeira/ultima estacao fora de juncao)
	for end_i: int in [0, st_p.size() - 1]:
		if st_inj[end_i]:
			continue
		var pts_e: Array = prof_cache[end_i] as Array
		for k: int in range(pts_e.size() - 1):
			var mat_c: String = SEG_MATS[k]
			var tile_c: float = float(builder.call("_tile_m", mat_c))
			var pa2: Vector2 = pts_e[k] as Vector2
			var pb2: Vector2 = pts_e[k + 1] as Vector2
			var va2: Vector3 = _corner_pt(st_p[end_i], st_datum[end_i], st_nrm[end_i], pa2)
			var vb2: Vector3 = _corner_pt(st_p[end_i], st_datum[end_i], st_nrm[end_i], pb2)
			var st2: SurfaceTool = _tool_for(tools, mat_c)
			st2.set_uv(Vector2(va2.x, va2.z) / tile_c)
			st2.add_vertex(va2)
			st2.set_uv(Vector2(vb2.x, vb2.z) / tile_c)
			st2.add_vertex(vb2)
			st2.set_uv(Vector2(vb2.x, vb2.z) / tile_c)
			st2.add_vertex(Vector3(vb2.x, vb2.y - 1.2, vb2.z))
			st2.set_uv(Vector2(va2.x, va2.z) / tile_c)
			st2.add_vertex(va2)
			st2.set_uv(Vector2(vb2.x, vb2.z) / tile_c)
			st2.add_vertex(Vector3(vb2.x, vb2.y - 1.2, vb2.z))
			st2.set_uv(Vector2(va2.x, va2.z) / tile_c)
			st2.add_vertex(Vector3(va2.x, va2.y - 1.2, va2.z))
	for tv: Variant in tools.values():
		(tv as SurfaceTool).index()
	builder.call("_commit_tools", tools, root, body)
	return root


func _corner_pt(spine: Vector3, datum: float, nrm: Vector2, prof_pt: Vector2) -> Vector3:
	var wx: float = spine.x + nrm.x * prof_pt.x
	var wz: float = spine.z + nrm.y * prof_pt.x
	return Vector3(wx, datum + prof_pt.y + 0.04, wz)


func _distance_transform() -> PackedFloat32Array:
	# chamfer 2 passadas sobre a mascara rua+ponte (0 fora, distancia em px dentro)
	var n2: int = _w * _w
	var dist := PackedFloat32Array()
	dist.resize(n2)
	for i: int in range(n2):
		var cid: int = int(_classes[i])
		dist[i] = 999.0 if (cid == RUA_ID or cid == PONTE_ID) else 0.0
	var sq2: float = sqrt(2.0)
	for r: int in range(_w):
		for c: int in range(_w):
			var idx: int = _idx(c, r)
			if dist[idx] <= 0.0:
				continue
			var best: float = dist[idx]
			if c > 0:
				best = minf(best, dist[idx - 1] + 1.0)
			if r > 0:
				best = minf(best, dist[idx - _w] + 1.0)
			if c > 0 and r > 0:
				best = minf(best, dist[idx - _w - 1] + sq2)
			if c < _w - 1 and r > 0:
				best = minf(best, dist[idx - _w + 1] + sq2)
			dist[idx] = best
	for r: int in range(_w - 1, -1, -1):
		for c: int in range(_w - 1, -1, -1):
			var idx2: int = _idx(c, r)
			if dist[idx2] <= 0.0:
				continue
			var best2: float = dist[idx2]
			if c < _w - 1:
				best2 = minf(best2, dist[idx2 + 1] + 1.0)
			if r < _w - 1:
				best2 = minf(best2, dist[idx2 + _w] + 1.0)
			if c < _w - 1 and r < _w - 1:
				best2 = minf(best2, dist[idx2 + _w + 1] + sq2)
			if c > 0 and r < _w - 1:
				best2 = minf(best2, dist[idx2 + _w - 1] + sq2)
			dist[idx2] = best2
	return dist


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
	var terr_bytes: PackedByteArray = _load_bytes(PIXEL_DIR + "/territory_u16.bin")
	if terr_bytes.size() == n * 2:
		var sp2 := StreamPeerBuffer.new()
		sp2.set_data_array(terr_bytes)
		_territory.resize(n)
		for i2: int in range(n):
			_territory[i2] = int(sp2.get_u16())
		print("[PKIT] territorios carregados (", n, " px)")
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

	var node_by_id: Dictionary = {}
	var jun_nodes: Array = []
	for nv: Variant in nodes:
		var nd: Dictionary = nv as Dictionary
		node_by_id[int(nd.get("id", -1))] = nd
		if str(nd.get("tipo", "")) == "juncao":
			jun_nodes.append(nd)

	# base: preenchimento pixel-exato (mesmo datum e UV mundial do asfalto)
	var amask: PackedByteArray = _accepted_mask(edges)
	var fill_mat: Material = builder.call("_material_for", "mat_asfalto") as Material
	var fill_tile: float = float(builder.call("_tile_m", "mat_asfalto"))
	var fruns: int = _quad_runs(amask, 0.03, fill_mat, "preenchimento_pixels", fill_tile)
	print("[PKIT] preenchimento runs=", fruns)

	# fita POR ARESTA (pontas nas divisas dos territorios): cadeia atraves da
	# juncao torcia/dobrava dentro do blob (no no NE, cunha no centro) — a
	# continuidade entre bracos vem do anel de territorio, nao da fita.
	var built: int = 0
	var skipped_edge: int = 0
	var longest_mid: Vector3 = Vector3.ZERO
	var longest_len: float = -1.0
	var probe_pt: Vector3 = Vector3.ZERO
	var probe_y: float = 0.0
	for ei_r: int in range(edges.size()):
		var ed_r: Dictionary = edges[ei_r] as Dictionary
		var de_id_r: int = int(ed_r.get("de", -1))
		var rh_r: Array = []
		var pts_r: Array = _oriented_edge(ed_r, de_id_r, node_by_id, rh_r)
		if pts_r.size() < 2:
			skipped_edge += 1
			continue
		var rev_r: bool = rh_r.size() > 0 and bool(rh_r[0])
		var ws_r: Array = (ed_r.get("larguras", []) as Array).duplicate()
		if rev_r:
			ws_r.reverse()
		var epts: Array[Vector3] = []
		var efw: Array[float] = []
		var elen_r: float = 0.0
		for pi_r: int in range(pts_r.size()):
			var pa_r: Array = pts_r[pi_r] as Array
			var pv_r := Vector3(float(pa_r[0]), 0.0, float(pa_r[2]))
			if pi_r > 0:
				elen_r += Vector2(pv_r.x - epts[epts.size() - 1].x, pv_r.z - epts[epts.size() - 1].z).length()
			epts.append(pv_r)
			efw.append(float(ws_r[mini(pi_r, maxi(ws_r.size() - 1, 0))]) if ws_r.size() > 0 else 10.0)
		var de_tipo_r: String = str((node_by_id.get(de_id_r, {}) as Dictionary).get("tipo", ""))
		var pa_tipo_r: String = str((node_by_id.get(int(ed_r.get("para", -1)), {}) as Dictionary).get("tipo", ""))
		var fw_sorted: Array[float] = efw.duplicate()
		fw_sorted.sort()
		var med_fw: float = fw_sorted[fw_sorted.size() / 2] if fw_sorted.size() > 0 else 10.0
		if de_tipo_r == "juncao" and pa_tipo_r == "juncao" and elen_r < maxf(10.0, 1.5 * med_fw):
			skipped_edge += 1
			continue
		var ch_r: Dictionary = {"pts": epts, "fw": efw}
		var ribbon: Node3D = _build_chain_ribbon(builder, ch_r, jun_nodes, ei_r)
		if ribbon == null:
			skipped_edge += 1
			continue
		add_child(ribbon)
		built += 1
		if elen_r > longest_len and epts.size() >= 2:
			longest_len = elen_r
			var mpa: Vector3 = epts[epts.size() / 2]
			longest_mid = Vector3(mpa.x, _h_world(mpa.x, mpa.z), mpa.z)
		if probe_pt == Vector3.ZERO and elen_r > 60.0 and epts.size() >= 2:
			var pm: Vector3 = epts[epts.size() / 2]
			probe_pt = Vector3(pm.x, 0.0, pm.z)
			probe_y = _h_world(pm.x, pm.z)
	print("[PKIT] ribbons(arestas)=", built, " puladas=", skipped_edge)
	if built <= 0:
		fail.append("nenhuma ribbon montada")

	# esquinas das juncoes: ANEL de calcada/guia nascido do campo de distancia
	# da mascara dentro do territorio (mesmas faixas da ribbon, mesmo datum).
	# (peca rua_canto do kit foi testada e REVERTIDA: arco circular nao encontra
	# as pontas da calcada dos bracos — anel flutuante no meio da juncao.)
	var adj: Dictionary = {}
	for ei: int in range(edges.size()):
		var ed: Dictionary = edges[ei] as Dictionary
		for nid_v: Variant in [int(ed.get("de", -1)), int(ed.get("para", -1))]:
			if not adj.has(int(nid_v)):
				adj[int(nid_v)] = []
			(adj[int(nid_v)] as Array).append(ei)
	var edt: PackedFloat32Array = _distance_transform()
	var ring_calc := PackedByteArray()
	var ring_guia := PackedByteArray()
	ring_calc.resize(n)
	ring_guia.resize(n)
	var ring_px: int = 0
	# largura de calcada por no de juncao (media dos bracos)
	var sidew_by_node: Dictionary = {}
	for jn_v: Variant in jun_nodes:
		var jn: Dictionary = jn_v as Dictionary
		var jid: int = int(jn.get("id", -1))
		var w_sum: float = 0.0
		var w_cnt: int = 0
		for ei_v: Variant in adj.get(jid, []) as Array:
			var ed2: Dictionary = edges[int(ei_v)] as Dictionary
			var rh: Array = []
			var pts_r: Array = _oriented_edge(ed2, jid, node_by_id, rh)
			if pts_r.is_empty():
				continue
			var ws: Array = ed2.get("larguras", []) as Array
			if ws.size() > 0:
				var rev2: bool = rh.size() > 0 and bool(rh[0])
				w_sum += float(ws[ws.size() - 1]) if rev2 else float(ws[0])
				w_cnt += 1
		var w_avg: float = w_sum / float(maxi(w_cnt, 1)) if w_cnt > 0 else 12.0
		sidew_by_node[jid] = clampf(w_avg * 0.145, 1.0, 3.0)
	if not _territory.is_empty():
		for ii4: int in range(n):
			if amask[ii4] == 0:
				continue
			var tid: int = _territory[ii4]
			if tid <= 0:
				continue
			var nid: int = tid - 1
			if not sidew_by_node.has(nid):
				continue
			var side_w: float = float(sidew_by_node[nid])
			var d_edge: float = edt[ii4] - 0.5
			if d_edge <= side_w:
				ring_calc[ii4] = 1
				ring_px += 1
			elif d_edge <= side_w + 0.25:
				ring_guia[ii4] = 1
	# faixa alem do territorio (raio+3) onde a fita foi suprimida pelo gancho
	for jn_v: Variant in jun_nodes:
		var jn: Dictionary = jn_v as Dictionary
		var jid2: int = int(jn.get("id", -1))
		if not sidew_by_node.has(jid2):
			continue
		var jp2: Vector3 = _node_local(jn)
		var side_w2: float = float(sidew_by_node[jid2])
		var rr_j: float = float(jn.get("raio_px", 8.0)) + 3.0
		var jc2: float = jp2.x + _margin - 0.5
		var jr2: float = jp2.z + _size + _margin - 0.5
		var c0d: int = maxi(0, int(jc2 - rr_j) - 1)
		var c1d: int = mini(_w - 1, int(jc2 + rr_j) + 1)
		var r0d: int = maxi(0, int(jr2 - rr_j) - 1)
		var r1d: int = mini(_w - 1, int(jr2 + rr_j) + 1)
		for rr5: int in range(r0d, r1d + 1):
			for cc5: int in range(c0d, c1d + 1):
				var ii5: int = _idx(cc5, rr5)
				if amask[ii5] == 0 or ring_calc[ii5] == 1:
					continue
				if Vector2(float(cc5) - jc2, float(rr5) - jr2).length() > rr_j:
					continue
				var d_edge2: float = edt[ii5] - 0.5
				if d_edge2 <= side_w2:
					ring_calc[ii5] = 1
					ring_px += 1
				elif d_edge2 <= side_w2 + 0.25 and ring_guia[ii5] == 0:
					ring_guia[ii5] = 1
	var calc_mat: Material = builder.call("_material_for", "mat_calcada") as Material
	var guia_mat: Material = builder.call("_material_for", "mat_guia") as Material
	var rruns1: int = _quad_runs(ring_calc, 0.19, calc_mat, "aneis_calcada_juncao", float(builder.call("_tile_m", "mat_calcada")))
	var rruns2: int = _quad_runs(ring_guia, 0.19, guia_mat, "aneis_guia_juncao", float(builder.call("_tile_m", "mat_guia")))
	print("[PKIT] aneis de juncao: calcada_px=", ring_px, " runs=", rruns1, "+", rruns2)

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
	label.text = "PIXKIT %d,%d" % [int(float(org[0])) if org.size() > 0 else 0, int(float(org[1])) if org.size() > 0 else 0]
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
			_probe("cadeia_longa", probe_pt.x, probe_pt.z, probe_y)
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
