extends RefCounted
## Assentamento no terreno (1R.3, UPD-313) — logica pura e deterministica.
## Dado o grafo de ruas + faces + amostras de terreno (do campo 1.3 como DADO,
## nunca grade bruta drapada), produz o PLANO de assentamento que o
## tile_populator (1R.4) executa com o kit_builder:
##   1. altura GLOBAL de plataforma por face = mediana das amostras da face
##      (funcao pura face->altura: tile vizinho computa o mesmo numero);
##   2. alturas dos nos de rua suavizadas com grade longitudinal limitada
##      (inclinacao_longitudinal_max do catalogo / relaxacao por aresta);
##   3. pecas de rua de 4 m ao longo de cada aresta com z0/z1 resolvidos;
##   4. muro de arrimo onde |altura da face - altura da rua| > limiar
##      (altura minima do schema muro_arrimo no catalogo);
##   5. ponte onde a aresta cruza agua, com urbano dos dois lados, <= 80 m
##      (regra 1.6; deck = maior margem + 0,6 m; comprimento em modulos de 8 m);
##   6. PLATAFORMAS DE NIVELAMENTO (pads) p/ o terreno: corredor de rua no
##      perfil suavizado, DISCO ACHATADO no cruzamento (altura do no), plato
##      de face e leito de canal — nivelar e funcao do assentamento, o DEM e
##      so dado de entrada (ground_height_at); pecas dentro da zona do no
##      tambem sao misturadas para a altura do no (braco encontra o disco
##      plano sem degrau).
## Entrada (dicionario): faces [{id, samples_y}], nodes {id: Vector3} ou
## [{id, pos}], edges [{id, a, b, class_via, face_left, face_right,
## urban_a, urban_b}], water [[Vector3, Vector3], ...] (segmentos).

const MAX_GRADE := 0.20
const WALL_THRESHOLD_M := 0.45
const WALL_MAX_M := 4.0
const PIECE_M := 4.0
const BRIDGE_MODULE_M := 8.0
const BRIDGE_MAX_M := 80.0
const BRIDGE_DECK_LIFT_M := 0.6
const STREET_HALF_WIDTH := {"Avenida": 10.85, "Rua": 6.25, "Travessa": 4.15, "pedestre": 1.25}
const SIDEWALK_WIDTH := {"Avenida": 3.0, "Rua": 2.0, "Travessa": 1.5, "pedestre": 2.5}


func compute_settlement(data: Dictionary, opts: Dictionary = {}) -> Dictionary:
	var max_grade: float = float(opts.get("max_grade", MAX_GRADE))
	var threshold: float = float(opts.get("wall_threshold_m", WALL_THRESHOLD_M))
	var piece_m: float = float(opts.get("piece_m", PIECE_M))
	var faces: Array = data.get("faces", []) as Array
	var edges: Array = data.get("edges", []) as Array
	var water: Array = data.get("water", []) as Array
	var node_pos: Dictionary = _normalize_nodes(data.get("nodes", {}) as Variant)
	var face_heights: Dictionary = compute_face_heights(faces)
	var districts: Array = _compute_districts(data, faces, node_pos, face_heights, opts)
	var pinned: Dictionary = {}
	for dv: Variant in districts:
		var dd: Dictionary = dv as Dictionary
		for fid2: Variant in dd.get("face_ids", []):
			face_heights[str(fid2)] = float(dd.get("height", 0.0))
		for nid2: Variant in dd.get("node_ids", []):
			if not pinned.has(str(nid2)):
				pinned[str(nid2)] = float(dd.get("height", 0.0))
	# nos terminais DENTRO do distrito ficam presos na cota (a rua sai do
	# bairro sobre a plataforma; o pad expandido em _build_level_pads cobre
	# a saida ate a transicao do terreno — soltar o terminal abria trincheira
	# de grama entre passeio e plato na fronteira, UPD-325).
	var node_heights: Dictionary = _smooth_node_heights(node_pos, edges, max_grade, pinned)
	var bridges: Array = _find_bridges(edges, node_pos, node_heights, water)
	var junction_clearance: Dictionary = _junction_clearances(edges)
	var ramp_zones: Array = []
	for bv: Variant in bridges:
		var bd: Dictionary = bv as Dictionary
		ramp_zones.append({"node_id": str(bd.get("a_id", "")), "deck_y": float(bd.get("deck_y", 0.0))})
		ramp_zones.append({"node_id": str(bd.get("b_id", "")), "deck_y": float(bd.get("deck_y", 0.0))})
	var bridge_edges: Dictionary = {}
	var ramp_nodes: Dictionary = {}
	for b: Variant in bridges:
		bridge_edges[str((b as Dictionary).get("edge_id", ""))] = true
		ramp_nodes[str((b as Dictionary).get("a_id", ""))] = true
		ramp_nodes[str((b as Dictionary).get("b_id", ""))] = true
	var pieces: Array = []
	var walls: Array = []
	var max_grade_seen: float = 0.0
	var walls_over_schema: int = 0
	for ev: Variant in edges:
		var edge: Dictionary = ev as Dictionary
		var a_id: String = str(edge.get("a", ""))
		var b_id: String = str(edge.get("b", ""))
		if not node_pos.has(a_id) or not node_pos.has(b_id):
			continue
		var pa: Vector3 = node_pos[a_id] as Vector3
		var pb: Vector3 = node_pos[b_id] as Vector3
		var ha: float = float(node_heights.get(a_id, pa.y))
		var hb: float = float(node_heights.get(b_id, pb.y))
		var dir2: Vector2 = Vector2(pb.x - pa.x, pb.z - pa.z)
		var edge_len: float = dir2.length()
		if edge_len <= 0.001:
			continue
		var dirn: Vector2 = dir2 / edge_len
		var yaw: float = atan2(dirn.x, dirn.y)
		var is_bridge: bool = bridge_edges.has(str(edge.get("id", "")))
		# perto das margens e em rampas/juncoes: pecas finas (1 m) — seccoes
		# coplanares na mesma rampa nao criam linha de sombra entre juntas.
		var eff_piece: float = piece_m
		var edge_grade_est: float = absf(hb - ha) / maxf(edge_len, 0.001)
		if is_bridge or ramp_nodes.has(a_id) or ramp_nodes.has(b_id) or junction_clearance.has(a_id) or junction_clearance.has(b_id) or edge_grade_est > 0.03:
			eff_piece = minf(piece_m, 1.0)
		var n_steps: int = maxi(1, int(ceil(edge_len / eff_piece)))
		# quebras de peca nas fronteiras do design: borda do plato de juncao
		# (flat_r) e intersecao da rampa de ponte com o perfil-base — peca
		# nunca atravessa a fronteira (peca straddling descartada deixava
		# VAO entre juncao e braco: juncao e perfil nao se encontravam).
		var breaks: Array[float] = []
		for bi: int in range(n_steps + 1):
			breaks.append(edge_len * float(bi) / float(n_steps))
		if junction_clearance.has(a_id):
			breaks.append(float(junction_clearance[a_id]) - 0.75)
		if junction_clearance.has(b_id):
			breaks.append(edge_len - (float(junction_clearance[b_id]) - 0.75))
		for rzv2: Variant in ramp_zones:
			var rz2: Dictionary = rzv2 as Dictionary
			var rn2: String = str(rz2.get("node_id", ""))
			if rn2 != a_id and rn2 != b_id:
				continue
			var hn2: float = ha if rn2 == a_id else hb
			var hf2: float = hb if rn2 == a_id else ha
			var dn2: float = max_grade - (hn2 - hf2) / maxf(edge_len, 0.001)
			if dn2 > 0.001:
				var si2: float = (float(rz2.get("deck_y", 0.0)) - hn2) / dn2
				if si2 > 0.0 and si2 < edge_len:
					breaks.append(si2 if rn2 == a_id else edge_len - si2)
		breaks.sort()
		var clean_breaks: Array[float] = []
		for bv2: float in breaks:
			if bv2 < -0.001 or bv2 > edge_len + 0.001:
				continue
			var cv2: float = clampf(bv2, 0.0, edge_len)
			if clean_breaks.is_empty() or cv2 - clean_breaks[clean_breaks.size() - 1] > 0.01:
				clean_breaks.append(cv2)
		if clean_breaks.size() < 2:
			clean_breaks = [0.0, edge_len]
		breaks = clean_breaks
		var n_pieces: int = breaks.size() - 1
		var half_w: float = float(STREET_HALF_WIDTH.get(str(edge.get("class_via", "Rua")), 6.25))
		for i: int in range(n_pieces):
			var t0: float = breaks[i] / edge_len
			var t1: float = breaks[i + 1] / edge_len
			var c0: Vector3 = Vector3(lerpf(pa.x, pb.x, t0), lerpf(ha, hb, t0), lerpf(pa.z, pb.z, t0))
			var c1: Vector3 = Vector3(lerpf(pa.x, pb.x, t1), lerpf(ha, hb, t1), lerpf(pa.z, pb.z, t1))
			# rampa de aproximacao da ponte: perto da margem, a peca sobe ao deck
			# na grade limite (deck_y - s*grade) — sem degrau seco na ponte.
			for rzv: Variant in ramp_zones:
				var rz: Dictionary = rzv as Dictionary
				var rnode: String = str(rz.get("node_id", ""))
				if rnode != a_id and rnode != b_id:
					continue
				var deck_y: float = float(rz.get("deck_y", 0.0))
				var s0: float = t0 * edge_len if rnode == a_id else (1.0 - t0) * edge_len
				var s1: float = t1 * edge_len if rnode == a_id else (1.0 - t1) * edge_len
				# rampa so ate a intersecao com o perfil-base (continua nos dois
				# nos; rampa estendida alem disso degrau no no vizinho)
				var h_near: float = ha if rnode == a_id else hb
				var h_far: float = hb if rnode == a_id else ha
				var denom: float = max_grade - (h_near - h_far) / maxf(edge_len, 0.001)
				var s_int: float = (deck_y - h_near) / denom if denom > 0.001 else 0.0
				if s_int > 0.0:
					if s0 < s_int:
						c0.y = maxf(c0.y, deck_y - s0 * max_grade)
					if s1 < s_int:
						c1.y = maxf(c1.y, deck_y - s1 * max_grade)
			# achata os bracos no cruzamento: platô unico disco+bracos na altura
			# do no ate o raio do disco (flat_r), misturando ao perfil so
			# DEPOIS da borda do disco (transicao de 4 m) — sem degrau visivel.
			var junction_skip: bool = false
			for jn2: Variant in junction_clearance.keys():
				var jnode: String = str(jn2)
				if jnode != a_id and jnode != b_id:
					continue
				var jh2: float = float(node_heights.get(jnode, 0.0))
				var flat_r: float = float(junction_clearance[jn2]) - 0.75
				var sj0: float = t0 * edge_len if jnode == a_id else (1.0 - t0) * edge_len
				var sj1: float = t1 * edge_len if jnode == a_id else (1.0 - t1) * edge_len
				if (sj0 + sj1) * 0.5 < flat_r:
					junction_skip = true
				# perfil limitado por construcao: plano ate flat_r, depois
				# desce na grade maxima ate alcancar o perfil-base (nunca
				# estoura a grade, qualquer que seja o relevo do braco).
				c0.y = _junction_profile(c0.y, jh2, sj0, flat_r, max_grade)
				c1.y = _junction_profile(c1.y, jh2, sj1, flat_r, max_grade)
			var near_junction: bool = false
			for jn: Variant in junction_clearance.keys():
				var clr: float = float(junction_clearance[jn])
				if str(jn) == a_id and t0 * edge_len < clr:
					near_junction = true
				if str(jn) == b_id and (1.0 - t1) * edge_len < clr:
					near_junction = true
			var mid: Vector3 = (c0 + c1) * 0.5
			var plen: float = c0.distance_to(c1)
			var grade: float = absf(c1.y - c0.y) / maxf(plen, 0.001)
			max_grade_seen = maxf(max_grade_seen, grade)
			pieces.append({
				"edge_id": str(edge.get("id", "")), "index": i, "class_via": str(edge.get("class_via", "Rua")),
				"a_id": a_id, "b_id": b_id, "uv_offset_m": t0 * edge_len,
				"cap_start_m": 1.2 if i == 0 else 0.0, "cap_end_m": 1.2 if i == n_pieces - 1 else 0.0,
				"junction_skip": junction_skip,
				"center": mid, "yaw": yaw, "length_m": plen, "z0": c0.y, "z1": c1.y,
				"bridge": is_bridge,
			})
			if is_bridge or near_junction:
				continue
			var right := Vector3(dirn.y, 0.0, -dirn.x)
			for side_data: Array in [["right", str(edge.get("face_right", "")), right], ["left", str(edge.get("face_left", "")), -right]]:
				var face_id: String = side_data[1] as String
				if face_id.is_empty() or not face_heights.has(face_id):
					continue
				var fh: float = float(face_heights[face_id])
				var diff: float = fh - mid.y
				if absf(diff) <= threshold:
					continue
				var sdir: Vector3 = side_data[2] as Vector3
				var hgt: float = absf(diff)
				walls.append({
					"edge_id": str(edge.get("id", "")), "piece_index": i, "side": str(side_data[0]),
					"face_id": face_id, "center": mid + sdir * (half_w + 0.22), "yaw": yaw,
					"length_m": plen, "height_m": hgt, "base_y": minf(fh, mid.y),
					"face_h": fh, "street_y": mid.y,
					"over_schema": hgt > WALL_MAX_M,
				})
	# agrupa muros por trecho continuo (mesma aresta/lado, indices vizinhos,
	# ate 8 m): topo no nivel do lado alto — sem serra de caixas por peca.
	var grouped_walls: Array = []
	var runs_by_key: Dictionary = {}
	for wv: Variant in walls:
		var wd: Dictionary = wv as Dictionary
		var key: String = str(wd.get("edge_id", "")) + "|" + str(wd.get("side", "")) + "|" + str(wd.get("face_id", ""))
		if not runs_by_key.has(key):
			runs_by_key[key] = []
		(runs_by_key[key] as Array).append(wd)
	for key2: Variant in runs_by_key.keys():
		var arr: Array = runs_by_key[key2] as Array
		var run_start: int = 0
		while run_start < arr.size():
			var run_len: float = 0.0
			var run_end: int = run_start
			while run_end < arr.size():
				var wd2: Dictionary = arr[run_end] as Dictionary
				if run_end > run_start and int(wd2.get("piece_index", -1)) != int((arr[run_end - 1] as Dictionary).get("piece_index", -2)) + 1:
					break
				if run_len + float(wd2.get("length_m", 0.0)) > 8.0 and run_end > run_start:
					break
				run_len += float(wd2.get("length_m", 0.0))
				run_end += 1
			var first: Dictionary = arr[run_start] as Dictionary
			var last: Dictionary = arr[run_end - 1] as Dictionary
			var face_h: float = float(first.get("face_h", 0.0))
			var street_avg: float = (float(first.get("street_y", 0.0)) + float(last.get("street_y", 0.0))) * 0.5
			var base_y: float = minf(face_h, street_avg) - 0.3
			var top_y: float = maxf(face_h, street_avg)
			var visible_h: float = absf(face_h - street_avg)
			var fc: Vector3 = first.get("center", Vector3.ZERO) as Vector3
			var lc: Vector3 = last.get("center", Vector3.ZERO) as Vector3
			grouped_walls.append({
				"edge_id": str(first.get("edge_id", "")), "piece_index": int(first.get("piece_index", 0)),
				"side": str(first.get("side", "")), "face_id": str(first.get("face_id", "")),
				"center": (fc + lc) * 0.5, "yaw": float(first.get("yaw", 0.0)),
				"length_m": run_len, "height_m": top_y - base_y, "base_y": base_y,
				"over_schema": visible_h > WALL_MAX_M,
			})
			if visible_h > WALL_MAX_M:
				walls_over_schema += 1
			run_start = run_end
	walls = grouped_walls
	var pads: Array = _build_level_pads(data, faces, edges, node_pos, node_heights, face_heights, junction_clearance, bridge_edges, opts, districts)
	var junctions: Array = []
	for jn4: Variant in junction_clearance.keys():
		var jid2: String = str(jn4)
		if not node_pos.has(jid2):
			continue
		var jcp: Vector3 = node_pos[jid2] as Vector3
		var jarms: Array = []
		var jradius: float = 0.0
		for ev3: Variant in edges:
			var e3: Dictionary = ev3 as Dictionary
			var other: String = ""
			if str(e3.get("a", "")) == jid2:
				other = str(e3.get("b", ""))
			elif str(e3.get("b", "")) == jid2:
				other = str(e3.get("a", ""))
			if other.is_empty() or not node_pos.has(other):
				continue
			var op: Vector3 = node_pos[other] as Vector3
			var dv := Vector2(op.x - jcp.x, op.z - jcp.z)
			if dv.length() < 0.001:
				continue
			dv = dv.normalized()
			jarms.append({"dir": [dv.x, dv.y], "class_via": str(e3.get("class_via", "Rua"))})
			jradius = maxf(jradius, float(STREET_HALF_WIDTH.get(str(e3.get("class_via", "Rua")), 6.25)))
		junctions.append({"node_id": jid2, "center": Vector3(jcp.x, float(node_heights.get(jid2, 0.0)), jcp.z), "height": float(node_heights.get(jid2, 0.0)), "radius": jradius, "arms": jarms})
	return {
		"face_heights": face_heights,
		"node_heights": node_heights,
		"pieces": pieces,
		"walls": walls,
		"bridges": bridges,
		"level_pads": pads,
		"junctions": junctions,
		"districts": districts,
		"metrics": {
			"max_grade": max_grade_seen,
			"grade_ok": max_grade_seen <= max_grade + 0.0001,
			"piece_count": pieces.size(),
			"wall_count": walls.size(),
			"walls_over_schema": walls_over_schema,
			"bridge_count": bridges.size(),
			"district_count": districts.size(),
		},
	}


# --- 1. plataforma global por face --------------------------------------------

func compute_face_heights(faces: Array) -> Dictionary:
	var out: Dictionary = {}
	for fv: Variant in faces:
		var face: Dictionary = fv as Dictionary
		var samples: Array = face.get("samples_y", []) as Array
		if samples.is_empty():
			continue
		var vals: Array[float] = []
		for s: Variant in samples:
			vals.append(float(s))
		vals.sort()
		var n: int = vals.size()
		var med: float = vals[n / 2] if n % 2 == 1 else (vals[n / 2 - 1] + vals[n / 2]) * 0.5
		out[str(face.get("id", ""))] = med
	return out


# --- 1b. distritos de nivelamento (plataforma do bairro/terraço) ----------------
## Distrito = conjunto de faces + nos sobre UMA plataforma de nivelamento
## (kit de fundações do Conan: peças juntadas fazem o piso do bairro inteiro).
## Altura do distrito = maior relevo amostrado/medido dentro do perímetro
## (samples das faces; mediana como piso) — sobe-se a plataforma acima do
## ponto mais alto e o resto acompanha: faces e nos do distrito são presos
## nessa cota (ruas internas planas/alinhadas, cruzamento no mesmo plano),
## e entre distritos a grade limitada desenha as rampas (degraus da colina).
## Entrada: data.districts [{id, face_ids?, node_ids?, rect?|poly?,
## height_m?, samples_y?}] — sem ids, fronteira por centroide/no dentro do
## retângulo/polígono.

func _compute_districts(data: Dictionary, faces: Array, node_pos: Dictionary, face_heights: Dictionary, opts: Dictionary) -> Array:
	var out: Array = []
	var defs: Array = data.get("districts", []) as Array
	var face_by_id: Dictionary = {}
	for fv: Variant in faces:
		var fd: Dictionary = fv as Dictionary
		face_by_id[str(fd.get("id", ""))] = fd
	for dv: Variant in defs:
		var dd: Dictionary = dv as Dictionary
		var face_ids: Array = []
		if dd.has("face_ids"):
			for x: Variant in dd.get("face_ids", []) as Array:
				face_ids.append(str(x))
		else:
			for fv2: Variant in faces:
				var fd2: Dictionary = fv2 as Dictionary
				var c2: Vector2 = _face_centroid2d(fd2)
				if _inside_area(dd, c2.x, c2.y):
					face_ids.append(str(fd2.get("id", "")))
		var node_ids: Array = []
		if dd.has("node_ids"):
			for x2: Variant in dd.get("node_ids", []) as Array:
				node_ids.append(str(x2))
		else:
			for nk: Variant in node_pos.keys():
				var np: Vector3 = node_pos[nk] as Vector3
				if _inside_area(dd, np.x, np.z):
					node_ids.append(str(nk))
		var cand: float = -1e9
		if dd.has("height_m"):
			cand = float(dd.get("height_m"))
		else:
			for sdv: Variant in dd.get("samples_y", []) as Array:
				cand = maxf(cand, float(sdv))
			for fid3: Variant in face_ids:
				cand = maxf(cand, float(face_heights.get(str(fid3), -1e9)))
				var fd3: Dictionary = face_by_id.get(str(fid3), {}) as Dictionary
				for sdv2: Variant in fd3.get("samples_y", []) as Array:
					cand = maxf(cand, float(sdv2))
		if cand < -1e8:
			cand = 0.0
		var rect: Variant = dd.get("rect", null)
		if rect == null:
			rect = _union_face_rects(face_ids, face_by_id)
		var rec: Dictionary = {"id": str(dd.get("id", "")), "height": cand, "face_ids": face_ids, "node_ids": node_ids}
		if rect != null:
			rec["rect"] = rect
		elif dd.has("poly"):
			rec["poly"] = dd.get("poly")
		out.append(rec)
	return out


func _face_centroid2d(face: Dictionary) -> Vector2:
	if face.has("rect"):
		var r: Array = face.get("rect", []) as Array
		if r.size() >= 4:
			return Vector2((float(r[0]) + float(r[2])) * 0.5, (float(r[1]) + float(r[3])) * 0.5)
	if face.has("poly"):
		var pts: Array = face.get("poly", []) as Array
		var acc := Vector2.ZERO
		for pv: Variant in pts:
			var pa: Array = pv as Array
			if pa.size() >= 2:
				acc += Vector2(float(pa[0]), float(pa[1]))
		if not pts.is_empty():
			return acc / float(pts.size())
	if face.has("center"):
		var cv: Variant = face.get("center")
		var c3: Vector3 = _vec(cv)
		return Vector2(c3.x, c3.z)
	return Vector2.ZERO


func _inside_area(area: Dictionary, x: float, z: float) -> bool:
	if area.has("rect"):
		var r: Array = area.get("rect", []) as Array
		if r.size() >= 4:
			return _rect_dist2d(x, z, float(r[0]), float(r[1]), float(r[2]), float(r[3])) <= 0.001
	if area.has("poly"):
		return _poly_dist2d(area.get("poly", []) as Array, x, z) <= 0.001
	return false


func _union_face_rects(face_ids: Array, face_by_id: Dictionary) -> Variant:
	var x0: float = 1e9
	var z0: float = 1e9
	var x1: float = -1e9
	var z1: float = -1e9
	var found: bool = false
	for fid4: Variant in face_ids:
		var fd4: Dictionary = face_by_id.get(str(fid4), {}) as Dictionary
		if not fd4.has("rect"):
			continue
		var r2: Array = fd4.get("rect", []) as Array
		if r2.size() < 4:
			continue
		found = true
		x0 = minf(x0, float(r2[0]))
		z0 = minf(z0, float(r2[1]))
		x1 = maxf(x1, float(r2[2]))
		z1 = maxf(z1, float(r2[3]))
	if not found:
		return null
	return [x0, z0, x1, z1]


# --- 2. nos de rua com grade limitada ------------------------------------------

func _smooth_node_heights(node_pos: Dictionary, edges: Array, max_grade: float, pinned: Dictionary = {}) -> Dictionary:
	var h: Dictionary = {}
	for id: Variant in node_pos.keys():
		h[id] = float(pinned.get(str(id), (node_pos[id] as Vector3).y))
	for _pass: int in range(200):
		var changed: bool = false
		for ev: Variant in edges:
			var edge: Dictionary = ev as Dictionary
			var a_id: String = str(edge.get("a", ""))
			var b_id: String = str(edge.get("b", ""))
			if not h.has(a_id) or not h.has(b_id):
				continue
			var pa: Vector3 = node_pos[a_id] as Vector3
			var pb: Vector3 = node_pos[b_id] as Vector3
			var dist: float = Vector2(pb.x - pa.x, pb.z - pa.z).length()
			var limit: float = max_grade * dist
			var dz: float = float(h[b_id]) - float(h[a_id])
			if absf(dz) > limit:
				if pinned.has(a_id) and pinned.has(b_id):
					continue # degrau entre distritos: rampa nas pecas, nos ficam
				elif pinned.has(a_id):
					h[b_id] = float(h[a_id]) + signf(dz) * limit
				elif pinned.has(b_id):
					h[a_id] = float(h[b_id]) - signf(dz) * limit
				else:
					var excess: float = (absf(dz) - limit) * 0.5 * signf(dz)
					h[a_id] = float(h[a_id]) + excess
					h[b_id] = float(h[b_id]) - excess
				changed = true
		if not changed:
			break
	return h


func _junction_profile(base_y: float, node_h: float, s: float, flat_r: float, grade: float) -> float:
	if s <= flat_r:
		return node_h
	var reach: float = (s - flat_r) * grade
	return node_h + clampf(base_y - node_h, -reach, reach)


func _junction_clearances(edges: Array) -> Dictionary:
	# nos com 3+ bracos sao cruzamentos: muro nao entra na zona do disco
	# (folga = maior meia-largura incidente + 0,75 m de passeio de esquina).
	var degree: Dictionary = {}
	var clearance: Dictionary = {}
	for ev: Variant in edges:
		var edge: Dictionary = ev as Dictionary
		var hw: float = float(STREET_HALF_WIDTH.get(str(edge.get("class_via", "Rua")), 6.25))
		for nid: String in [str(edge.get("a", "")), str(edge.get("b", ""))]:
			degree[nid] = int(degree.get(nid, 0)) + 1
			clearance[nid] = maxf(float(clearance.get(nid, 0.0)), hw + 0.75)
	var out: Dictionary = {}
	for nid2: Variant in degree.keys():
		if int(degree[nid2]) >= 3:
			out[str(nid2)] = float(clearance[nid2])
	return out


# --- 6. plataformas de nivelamento (terreno) ------------------------------------

func _build_level_pads(data: Dictionary, faces: Array, edges: Array, node_pos: Dictionary, node_heights: Dictionary, face_heights: Dictionary, junction_clearance: Dictionary, bridge_edges: Dictionary, opts: Dictionary, districts: Array = []) -> Array:
	# Pads do terreno (ordem = prioridade no empate): agua, DISTRITO (a
	# plataforma do bairro cobre ruas+cruzamento+quarteirões de uma vez),
	# cruzamentos, faces e corredores.
	var pads: Array = []
	var bed_dz: float = float(opts.get("water_bed_dz", -1.8))
	var water_half: float = float(data.get("water_half_width_m", opts.get("water_half_width_m", 4.0)))
	for wv: Variant in data.get("water", []) as Array:
		var seg: Array = wv as Array
		if seg.size() < 2:
			continue
		var wa: Vector3 = _vec(seg[0])
		var wb: Vector3 = _vec(seg[1])
		var bed_ref: float = 1e9
		for ev: Variant in edges:
			var edge: Dictionary = ev as Dictionary
			var ea: String = str(edge.get("a", ""))
			var eb: String = str(edge.get("b", ""))
			if node_pos.has(ea) and node_pos.has(eb) and _segments_cross_2d(node_pos[ea] as Vector3, node_pos[eb] as Vector3, wa, wb):
				bed_ref = minf(bed_ref, minf(float(node_heights.get(ea, 0.0)), float(node_heights.get(eb, 0.0))))
		if bed_ref > 1e8:
			# sem aresta cruzando (lago de parque, trecho entre pontes): leito
			# na cota do no mais proximo do meio do segmento — nunca a minima
			# global, que cavaria garganta no morro (UPD-326).
			var mid_w: Vector3 = (wa + wb) * 0.5
			var best_nd: float = 1e9
			for nk: Variant in node_heights.keys():
				var np3: Vector3 = node_pos.get(str(nk), Vector3.ZERO) as Vector3
				var nd3: float = Vector2(np3.x - mid_w.x, np3.z - mid_w.z).length()
				if nd3 < best_nd:
					best_nd = nd3
					bed_ref = float(node_heights[nk])
		# teto do leito: nunca acima do piso da face que contem o meio do
		# segmento (no de distrito alto sobre o vale faria a agua flutuar
		# em folha sobre a margem — lago sul UPD-327).
		var mid_w2: Vector3 = (wa + wb) * 0.5
		for fv9: Variant in faces:
			var fd9: Dictionary = fv9 as Dictionary
			var fid9: String = str(fd9.get("id", ""))
			if not fd9.has("rect") or not face_heights.has(fid9):
				continue
			var rr9: Array = fd9.get("rect", []) as Array
			if rr9.size() >= 4 and mid_w2.x >= float(rr9[0]) and mid_w2.x <= float(rr9[2]) and mid_w2.z >= float(rr9[1]) and mid_w2.z <= float(rr9[3]):
				bed_ref = minf(bed_ref, float(face_heights[fid9]) + 0.5)
		pads.append({"kind": "water", "a": wa, "b": wb, "half_width": water_half, "height": bed_ref + bed_dz})
	# plataforma do distrito (bairro/terraço inteiro numa cota so), com o
	# retangulo EXPANDIDO p/ cobrir as saidas terminais ate a transicao.
	var dex: float = float(opts.get("district_pad_expand_m", 8.0))
	for dv2: Variant in districts:
		var dd2: Dictionary = dv2 as Dictionary
		if dd2.has("rect"):
			var rr2: Array = dd2.get("rect", []) as Array
			if rr2.size() >= 4:
				var er: Array = [float(rr2[0]) - dex, float(rr2[1]) - dex, float(rr2[2]) + dex, float(rr2[3]) + dex]
				pads.append({"kind": "rect", "rect": er, "height": float(dd2.get("height", 0.0)) + float(opts.get("pad_district_dz", -0.35))})
		elif dd2.has("poly"):
			pads.append({"kind": "poly", "points": dd2.get("poly"), "height": float(dd2.get("height", 0.0)) + float(opts.get("pad_district_dz", -0.35))})
	# cruzamento como platô unico (disco + bocas dos bracos + quinas):
	# vence empate contra corredor/face dentro do raio + 2 m.
	for jn3: Variant in junction_clearance.keys():
		var jid: String = str(jn3)
		if node_pos.has(jid):
			var jc_pad: Vector3 = node_pos[jid] as Vector3
			var jr_pad: float = float(junction_clearance[jn3])
			pads.append({"kind": "rect", "rect": [jc_pad.x - jr_pad, jc_pad.z - jr_pad, jc_pad.x + jr_pad, jc_pad.z + jr_pad], "height": float(node_heights.get(jid, 0.0)) + float(opts.get("pad_junction_dz", -0.35))})
	for fv: Variant in faces:
		var face: Dictionary = fv as Dictionary
		var fid: String = str(face.get("id", ""))
		if not face_heights.has(fid):
			continue
		var face_target: float = float(face_heights[fid]) + float(opts.get("pad_face_dz", -1.0))
		if face.has("rect"):
			pads.append({"kind": "rect", "rect": face.get("rect"), "height": face_target})
		elif face.has("poly"):
			pads.append({"kind": "poly", "points": face.get("poly"), "height": face_target})
	for ev2: Variant in edges:
		var edge2: Dictionary = ev2 as Dictionary
		if bridge_edges.has(str(edge2.get("id", ""))):
			continue
		var ea2: String = str(edge2.get("a", ""))
		var eb2: String = str(edge2.get("b", ""))
		if not node_pos.has(ea2) or not node_pos.has(eb2):
			continue
		var hw2: float = float(STREET_HALF_WIDTH.get(str(edge2.get("class_via", "Rua")), 6.25)) + 1.5
		pads.append({"kind": "street", "a": node_pos[ea2], "b": node_pos[eb2], "half_width": hw2,
			"ha": float(node_heights.get(ea2, 0.0)), "hb": float(node_heights.get(eb2, 0.0))})
	return pads


func ground_height_at(plan: Dictionary, x: float, z: float, base_h: float, opts: Dictionary = {}) -> float:
	# Altura do terreno APOS nivelamento: pad mais proximo vence; nucleo
	# achatado (<=0,8 m do pad) no alvo, transicao suave ate o DEM/base.
	var pads: Array = plan.get("level_pads", []) as Array
	if pads.is_empty():
		return base_h
	var trans: float = float(opts.get("pad_transition_m", 6.0))
	var inner: float = float(opts.get("pad_inner_m", 0.8))
	var pad_dz: float = float(opts.get("pad_dz", -0.22))
	var best_d: float = 1e9
	var best_t: float = base_h
	for pv: Variant in pads:
		var pad: Dictionary = pv as Dictionary
		var d: float = 1e9
		var target: float = base_h
		match str(pad.get("kind", "")):
			"rect":
				var r: Array = pad.get("rect", []) as Array
				if r.size() >= 4:
					d = _rect_dist2d(x, z, float(r[0]), float(r[1]), float(r[2]), float(r[3]))
					target = float(pad.get("height", 0.0))
			"poly":
				var pts: Array = pad.get("points", []) as Array
				d = _poly_dist2d(pts, x, z)
				target = float(pad.get("height", 0.0))
			"street":
				var sa: Vector3 = pad.get("a", Vector3.ZERO) as Vector3
				var sb: Vector3 = pad.get("b", Vector3.ZERO) as Vector3
				var res: Array = _seg_dist2d(sa, sb, x, z)
				d = maxf(0.0, float(res[0]) - float(pad.get("half_width", 0.0)))
				target = lerpf(float(pad.get("ha", 0.0)), float(pad.get("hb", 0.0)), float(res[1])) + pad_dz
			"junction":
				var jc: Vector3 = pad.get("center", Vector3.ZERO) as Vector3
				d = maxf(0.0, Vector2(x - jc.x, z - jc.z).length() - float(pad.get("radius", 0.0)))
				target = float(pad.get("height", 0.0))
			"water":
				var wa2: Vector3 = pad.get("a", Vector3.ZERO) as Vector3
				var wb2: Vector3 = pad.get("b", Vector3.ZERO) as Vector3
				var res2: Array = _seg_dist2d(wa2, wb2, x, z)
				d = maxf(0.0, float(res2[0]) - float(pad.get("half_width", 0.0)))
				target = float(pad.get("height", 0.0))
		if d < best_d:
			best_d = d
			best_t = target
	if best_d <= inner:
		return best_t
	return lerpf(best_t, base_h, _smooth01((best_d - inner) / trans))


func _smooth01(t: float) -> float:
	var c: float = clampf(t, 0.0, 1.0)
	return c * c * (3.0 - 2.0 * c)


func _rect_dist2d(x: float, z: float, x0: float, z0: float, x1: float, z1: float) -> float:
	var dx: float = maxf(maxf(x0 - x, x - x1), 0.0)
	var dz: float = maxf(maxf(z0 - z, z - z1), 0.0)
	return sqrt(dx * dx + dz * dz)


func _seg_dist2d(a: Vector3, b: Vector3, x: float, z: float) -> Array:
	var ab := Vector2(b.x - a.x, b.z - a.z)
	var ap := Vector2(x - a.x, z - a.z)
	var len2: float = ab.length_squared()
	var t: float = clampf(ap.dot(ab) / len2, 0.0, 1.0) if len2 > 0.000001 else 0.0
	var closest := Vector2(a.x, a.z) + ab * t
	return [Vector2(x - closest.x, z - closest.y).length(), t]


func _poly_dist2d(pts: Array, x: float, z: float) -> float:
	if pts.is_empty():
		return 1e9
	var inside: bool = false
	var mind: float = 1e9
	var n: int = pts.size()
	for i: int in range(n):
		var p0: Array = pts[i] as Array
		var p1: Array = pts[(i + 1) % n] as Array
		var ax: float = float(p0[0])
		var az: float = float(p0[1])
		var bx: float = float(p1[0])
		var bz: float = float(p1[1])
		var res: Array = _seg_dist2d(Vector3(ax, 0.0, az), Vector3(bx, 0.0, bz), x, z)
		mind = minf(mind, float(res[0]))
		if (az > z) != (bz > z):
			var xint: float = ax + (z - az) * (bx - ax) / (bz - az)
			if x < xint:
				inside = not inside
	return 0.0 if inside else mind


# --- 5. pontes onde cruza agua --------------------------------------------------

func _find_bridges(edges: Array, node_pos: Dictionary, node_heights: Dictionary, water: Array) -> Array:
	var out: Array = []
	for ev: Variant in edges:
		var edge: Dictionary = ev as Dictionary
		var a_id: String = str(edge.get("a", ""))
		var b_id: String = str(edge.get("b", ""))
		if not node_pos.has(a_id) or not node_pos.has(b_id):
			continue
		if not bool(edge.get("urban_a", true)) or not bool(edge.get("urban_b", true)):
			continue
		var pa: Vector3 = node_pos[a_id] as Vector3
		var pb: Vector3 = node_pos[b_id] as Vector3
		var edge_len: float = Vector2(pb.x - pa.x, pb.z - pa.z).length()
		if edge_len > BRIDGE_MAX_M + 0.001:
			continue
		var crosses: bool = false
		for wv: Variant in water:
			var seg: Array = wv as Array
			if seg.size() < 2:
				continue
			if _segments_cross_2d(pa, pb, _vec(seg[0]), _vec(seg[1])):
				crosses = true
				break
		if not crosses:
			continue
		var mods: int = maxi(1, int(ceil(edge_len / BRIDGE_MODULE_M)))
		var ha: float = float(node_heights.get(a_id, pa.y))
		var hb: float = float(node_heights.get(b_id, pb.y))
		out.append({
			"edge_id": str(edge.get("id", "")),
			"a_id": a_id, "b_id": b_id,
			"modules": mods,
			"length_m": edge_len,
			"deck_y": maxf(ha, hb) + BRIDGE_DECK_LIFT_M,
			"center": Vector3((pa.x + pb.x) * 0.5, 0.0, (pa.z + pb.z) * 0.5),
			"yaw": atan2(pb.x - pa.x, pb.z - pa.z),
		})
	return out


func _segments_cross_2d(p: Vector3, q: Vector3, r: Vector3, s: Vector3) -> bool:
	var rv := Vector2(q.x - p.x, q.z - p.z)
	var sv := Vector2(s.x - r.x, s.z - r.z)
	var denom: float = rv.x * sv.y - rv.y * sv.x
	if absf(denom) < 0.0000001:
		return false
	var qp := Vector2(r.x - p.x, r.z - p.z)
	var t: float = (qp.x * sv.y - qp.y * sv.x) / denom
	var u: float = (qp.x * rv.y - qp.y * rv.x) / denom
	return t >= 0.0 and t <= 1.0 and u >= 0.0 and u <= 1.0


# --- utilidades -----------------------------------------------------------------

func _normalize_nodes(raw: Variant) -> Dictionary:
	var out: Dictionary = {}
	if raw is Dictionary:
		for id: Variant in (raw as Dictionary).keys():
			out[str(id)] = _vec((raw as Dictionary)[id])
	elif raw is Array:
		for nv: Variant in raw as Array:
			var nd: Dictionary = nv as Dictionary
			out[str(nd.get("id", ""))] = _vec(nd.get("pos", [0.0, 0.0, 0.0]))
	return out


func _vec(v: Variant) -> Vector3:
	if v is Vector3:
		return v as Vector3
	if v is Array and (v as Array).size() >= 3:
		var a: Array = v as Array
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return Vector3.ZERO
