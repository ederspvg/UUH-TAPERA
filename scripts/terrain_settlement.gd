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
##      (regra 1.6; deck = maior margem + 0,6 m; comprimento em modulos de 8 m).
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


func compute_settlement(data: Dictionary, opts: Dictionary = {}) -> Dictionary:
	var max_grade: float = float(opts.get("max_grade", MAX_GRADE))
	var threshold: float = float(opts.get("wall_threshold_m", WALL_THRESHOLD_M))
	var piece_m: float = float(opts.get("piece_m", PIECE_M))
	var faces: Array = data.get("faces", []) as Array
	var edges: Array = data.get("edges", []) as Array
	var water: Array = data.get("water", []) as Array
	var node_pos: Dictionary = _normalize_nodes(data.get("nodes", {}) as Variant)
	var face_heights: Dictionary = compute_face_heights(faces)
	var node_heights: Dictionary = _smooth_node_heights(node_pos, edges, max_grade)
	var bridges: Array = _find_bridges(edges, node_pos, node_heights, water)
	var bridge_edges: Dictionary = {}
	for b: Variant in bridges:
		bridge_edges[str((b as Dictionary).get("edge_id", ""))] = true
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
		var n_pieces: int = maxi(1, int(ceil(edge_len / piece_m)))
		var half_w: float = float(STREET_HALF_WIDTH.get(str(edge.get("class_via", "Rua")), 6.25))
		for i: int in range(n_pieces):
			var t0: float = float(i) / float(n_pieces)
			var t1: float = float(i + 1) / float(n_pieces)
			var c0: Vector3 = Vector3(lerpf(pa.x, pb.x, t0), lerpf(ha, hb, t0), lerpf(pa.z, pb.z, t0))
			var c1: Vector3 = Vector3(lerpf(pa.x, pb.x, t1), lerpf(ha, hb, t1), lerpf(pa.z, pb.z, t1))
			var mid: Vector3 = (c0 + c1) * 0.5
			var plen: float = c0.distance_to(c1)
			var grade: float = absf(c1.y - c0.y) / maxf(plen, 0.001)
			max_grade_seen = maxf(max_grade_seen, grade)
			pieces.append({
				"edge_id": str(edge.get("id", "")), "index": i, "class_via": str(edge.get("class_via", "Rua")),
				"center": mid, "yaw": yaw, "length_m": plen, "z0": c0.y, "z1": c1.y,
				"bridge": is_bridge,
			})
			if is_bridge:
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
				if hgt > WALL_MAX_M:
					walls_over_schema += 1
				walls.append({
					"edge_id": str(edge.get("id", "")), "piece_index": i, "side": str(side_data[0]),
					"face_id": face_id, "center": mid + sdir * (half_w + 0.22), "yaw": yaw,
					"length_m": plen, "height_m": hgt, "base_y": minf(fh, mid.y),
					"over_schema": hgt > WALL_MAX_M,
				})
	return {
		"face_heights": face_heights,
		"node_heights": node_heights,
		"pieces": pieces,
		"walls": walls,
		"bridges": bridges,
		"metrics": {
			"max_grade": max_grade_seen,
			"grade_ok": max_grade_seen <= max_grade + 0.0001,
			"piece_count": pieces.size(),
			"wall_count": walls.size(),
			"walls_over_schema": walls_over_schema,
			"bridge_count": bridges.size(),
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


# --- 2. nos de rua com grade limitada ------------------------------------------

func _smooth_node_heights(node_pos: Dictionary, edges: Array, max_grade: float) -> Dictionary:
	var h: Dictionary = {}
	for id: Variant in node_pos.keys():
		h[id] = (node_pos[id] as Vector3).y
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
				var excess: float = (absf(dz) - limit) * 0.5 * signf(dz)
				h[a_id] = float(h[a_id]) + excess
				h[b_id] = float(h[b_id]) - excess
				changed = true
		if not changed:
			break
	return h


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
			"length_m": float(mods) * BRIDGE_MODULE_M,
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
