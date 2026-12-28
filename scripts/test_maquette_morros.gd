extends Node3D
## Maquete grande de estresse do relevo (UPD-326): planta inspirada no
## exemplo do Mestre — dois morros (NW urbano e NE parque), distritos
## planos/terraços, vale com rio sinuoso + lago no parque e lago sul,
## 3 pontes, casas e prédios de estudo por quadra. Montada SO com pecas
## do kit_builder assentadas pelo plano do terrain_settlement (4
## distritos, grade <=0,20, muros |dh|>0,45 ate 4 m, pads de nivelamento).
## Rode com -- --autocapture p/ temp_assets/maquette_proof/maquette_morros.png.

const KitBuilderScript := "res://scripts/kit_builder.gd"
const SettlementScript := "res://scripts/terrain_settlement.gd"
const STREAM_PTS: Array = [
	Vector2(60, -47), Vector2(48, -41), Vector2(55, -35), Vector2(40, -33),
	Vector2(28, -35), Vector2(18, -31), Vector2(8, -27), Vector2(4, -19),
	Vector2(3, -10), Vector2(6, -1), Vector2(2, 7), Vector2(-1, 15),
	Vector2(3, 24), Vector2(6, 33), Vector2(2, 42), Vector2(6, 52),
]


func _seg_dist2d(a: Vector2, b: Vector2, x: float, z: float) -> float:
	var ab: Vector2 = b - a
	var t: float = clampf((Vector2(x, z) - a).dot(ab) / maxf(ab.length_squared(), 0.0001), 0.0, 1.0)
	return (Vector2(x, z) - (a + ab * t)).length()


func _stream_dist(x: float, z: float) -> float:
	var best: float = 1e9
	for i: int in range(STREAM_PTS.size() - 1):
		best = minf(best, _seg_dist2d(STREAM_PTS[i] as Vector2, STREAM_PTS[i + 1] as Vector2, x, z))
	return best


func _dem(x: float, z: float) -> float:
	var base: float = 1.6 + 0.5 * sin(x * 0.045 + 1.0) * cos(z * 0.05 - 0.5) + 0.35 * sin(x * 0.11 + z * 0.07)
	var hill_ne: float = 8.5 * exp(-((x - 46.0) * (x - 46.0) + (z + 40.0) * (z + 40.0)) / 1800.0)
	var hill_nw: float = 6.0 * exp(-((x + 48.0) * (x + 48.0) + (z + 36.0) * (z + 36.0)) / 968.0)
	var sd: float = _stream_dist(x, z)
	var valley: float = -2.6 * exp(-(sd * sd) / 81.0)
	return maxf(0.35, base + hill_ne + hill_nw + valley)


func _nid(x: int, z: int) -> String:
	return "n_%d_%d" % [x, z]


func _add_node(nodes: Dictionary, x: int, z: int) -> String:
	var id: String = _nid(x, z)
	if not nodes.has(id):
		nodes[id] = Vector3(float(x), _dem(float(x), float(z)), float(z))
	return id


func _add_edge(edges: Array, id: String, a: String, b: String, cls: String, fl: String, fr: String, ua: bool = true, ub: bool = true) -> void:
	edges.append({"id": id, "a": a, "b": b, "class_via": cls, "face_left": fl, "face_right": fr, "urban_a": ua, "urban_b": ub})


func _add_face(faces: Array, id: String, rect: Array, sample_lift: float = 0.0) -> void:
	var x0: float = float(rect[0])
	var z0: float = float(rect[1])
	var x1: float = float(rect[2])
	var z1: float = float(rect[3])
	var samples: Array = []
	for j: int in range(3):
		for i: int in range(3):
			var fx: float = lerpf(x0 + 2.0, x1 - 2.0, float(i) / 2.0)
			var fz: float = lerpf(z0 + 2.0, z1 - 2.0, float(j) / 2.0)
			samples.append(_dem(fx, fz) + sample_lift)
	faces.append({"id": id, "samples_y": samples, "rect": rect})


func _data() -> Dictionary:
	var nodes: Dictionary = {}
	var edges: Array = []
	var faces: Array = []
	var slab_faces: Array = []
	var rows_z: Array = [-52, -26, -2, 22, 46]
	var row_int: Array = [[-52, -26], [-26, -2], [-2, 22], [22, 46]]
	# faces oeste (colunas entre V0/V1/V2/amarrar) e leste + parque + vale
	for ri: int in range(4):
		var za: float = float((row_int[ri] as Array)[0])
		var zb: float = float((row_int[ri] as Array)[1])
		_add_face(faces, "W0_%d" % ri, [-68, int(za), -44, int(zb)])
		_add_face(faces, "W1_%d" % ri, [-44, int(za), -20, int(zb)])
		_add_face(faces, "WB_%d" % ri, [-20, int(za), -10, int(zb)])
		slab_faces.append_array(["W0_%d" % ri, "W1_%d" % ri])
	for ri: int in range(1, 4):
		var za2: float = float((row_int[ri] as Array)[0])
		var zb2: float = float((row_int[ri] as Array)[1])
		_add_face(faces, "E0_%d" % ri, [28, int(za2), 52, int(zb2)])
		_add_face(faces, "E1_%d" % ri, [52, int(za2), 70, int(zb2)])
		_add_face(faces, "EB_%d" % ri, [12, int(za2), 28, int(zb2)])
		if ri >= 2:
			slab_faces.append_array(["E0_%d" % ri, "E1_%d" % ri])
	_add_face(faces, "PQ0", [12, -52, 44, -26])
	_add_face(faces, "PQ1", [44, -52, 70, -26])
	_add_face(faces, "VALE_N", [-10, -52, 12, -26])
	_add_face(faces, "VL0", [-10, -26, 12, -2], 1.8)
	_add_face(faces, "VL1", [-10, -2, 12, 22], 1.8)
	_add_face(faces, "VL2", [-10, 22, 12, 46], 1.8)

	# nos da grade urbana (linhas z com a fileira 40 p/ a 3a ponte)
	var all_rows: Array = [-52, -26, -2, 22, 40, 46]
	for gx: int in [-68, -44, -20, 28, 52, 70]:
		for gz: int in all_rows:
			_add_node(nodes, gx, gz)
	for gz2: int in [-26, -2, 22, 40]:
		_add_node(nodes, -10, gz2)
		_add_node(nodes, 12, gz2)
	_add_node(nodes, 12, -52)
	_add_node(nodes, -84, -52)
	_add_node(nodes, 86, -52)
	_add_node(nodes, -84, 46)
	_add_node(nodes, 86, 46)

	# faces laterais por coluna (oeste do trecho / leste do trecho)
	var col_faces: Dictionary = {
		-68: ["", "W0"], -44: ["W0", "W1"], -20: ["W1", "WB"], -10: ["WB", "VL"],
		12: ["VL", "EB"], 28: ["EB", "E0"], 52: ["E0", "E1"], 70: ["E1", ""],
	}
	var vert_x: Array = []
	for gx2: int in [-68, -44, -20, 28, 52, 70]:
		vert_x.append(gx2)
	var eid: int = 0
	for gx3: Variant in vert_x:
		var xi: int = int(gx3)
		var zlist: Array = all_rows if xi == -68 or xi == -44 or xi == -20 or xi == 70 else [-26, -2, 22, 40, 46]
		for zi: int in range(zlist.size() - 1):
			var za3: int = int(zlist[zi])
			var zb3: int = int(zlist[zi + 1])
			var ri3: int = 0
			for rj: int in range(4):
				if za3 >= int((row_int[rj] as Array)[0]) and zb3 <= int((row_int[rj] as Array)[1]):
					ri3 = rj
			var pair: Array = col_faces[xi] as Array
			var fl: String = str(pair[0])
			var fr: String = str(pair[1])
			if fl != "" and not fl.ends_with("_N"):
				fl = fl + "_" + str(ri3) if not ["VL", "PQ0", "PQ1"].has(fl) else fl
			if fr != "" and not fr.ends_with("_N"):
				fr = fr + "_" + str(ri3) if not ["VL", "PQ0", "PQ1"].has(fr) else fr
			if fl.begins_with("VL"):
				fl = "VL" + str(clampi(ri3 - 1, 0, 2))
			if fr.begins_with("VL"):
				fr = "VL" + str(clampi(ri3 - 1, 0, 2))
			if xi == 70 and ri3 == 0:
				fl = "PQ1"
			_add_edge(edges, "V%d" % eid, _nid(xi, za3), _nid(xi, zb3), "Rua" if xi == -68 or xi == 70 else "Travessa", fl, fr)
			eid += 1
	# marginais do vale (A oeste x=-10, B leste x=12)
	for side: Array in [[-10, "WB", "VL"], [12, "VL", "EB"]]:
		var xi2: int = int(side[0])
		var zs: Array = [-26, -2, 22, 40]
		for zi2: int in range(zs.size() - 1):
			var za4: int = int(zs[zi2])
			var zb4: int = int(zs[zi2 + 1])
			var vli: int = clampi(zi2 - 1, 0, 2)
			var fl2: String = str(side[1])
			var fr2: String = str(side[2])
			if fl2 == "WB":
				fl2 = "WB_" + str(zi2 + 1)
			elif fl2 == "VL":
				fl2 = "VL" + str(vli)
			if fr2 == "VL":
				fr2 = "VL" + str(vli)
			elif fr2 == "EB":
				fr2 = "EB_" + str(zi2 + 1)
			_add_edge(edges, "V%d" % eid, _nid(xi2, za4), _nid(xi2, zb4), "Rua", fl2, fr2)
			eid += 1

	# horizontais por fileira (cadeias oeste/vale/leste; A-B so nas pontes)
	var chains: Dictionary = {
		-52: [[-68, -44, -20, 12, 28, 52, 70, 86], "Rua"],
		-26: [[-68, -44, -20, -10], [12, 28, 52, 70]],
		-2: [[-68, -44, -20, -10], [-10, 12], [12, 28, 52, 70]],
		22: [[-68, -44, -20, -10], [-10, 12], [12, 28, 52, 70]],
		40: [[-68, -44, -20, -10], [-10, 12], [12, 28, 52, 70]],
		46: [[-68, -44, -20], [28, 52, 70]],
	}
	for gz3: Variant in chains.keys():
		var zi3: int = int(gz3)
		var spec: Array = chains[gz3] as Array
		var cls3: String = "Travessa" if zi3 == -26 else "Rua"
		var ri4: int = 0
		for rj2: int in range(4):
			if zi3 >= int((row_int[rj2] as Array)[0]) and zi3 <= int((row_int[rj2] as Array)[1]):
				ri4 = rj2
		var seg_list: Array = spec
		if spec.size() == 2 and spec[1] is String:
			seg_list = [spec[0]]
		for seg2: Variant in seg_list:
			var chain: Array = seg2 as Array
			for ci: int in range(chain.size() - 1):
				var xa: int = int(chain[ci])
				var xb: int = int(chain[ci + 1])
				var fl3: String = ""
				var fr3: String = ""
				# face sul (left p/ quem vai p/ leste) / norte (right)
				if ri4 <= 3:
					fl3 = _hface(xa, xb, mini(ri4 + 1, 3), zi3)
					fr3 = _hface(xa, xb, ri4, zi3)
				_add_edge(edges, "H%d" % eid, _nid(xa, zi3), _nid(xb, zi3), cls3, fl3, fr3)
				eid += 1
	# saidas de canto (terminais fora do perimetro)
	_add_edge(edges, "SX1", _nid(-68, -52), _nid(-84, -52), "Rua", "", "")
	_add_edge(edges, "SX2", _nid(-68, 46), _nid(-84, 46), "Rua", "", "")
	_add_edge(edges, "SX3", _nid(70, 46), _nid(86, 46), "Rua", "", "")

	var water: Array = []
	for wi: int in range(STREAM_PTS.size() - 1):
		var pa: Vector2 = STREAM_PTS[wi] as Vector2
		var pb: Vector2 = STREAM_PTS[wi + 1] as Vector2
		water.append([Vector3(pa.x, 0.0, pa.y), Vector3(pb.x, 0.0, pb.y)])

	var nw_nodes: Array = []
	var sw_nodes: Array = []
	var le_nodes: Array = []
	var pq_nodes: Array = []
	for gx4: int in [-68, -44, -20]:
		nw_nodes.append_array([_nid(gx4, -52), _nid(gx4, -26)])
		sw_nodes.append_array([_nid(gx4, -2), _nid(gx4, 22), _nid(gx4, 40), _nid(gx4, 46)])
	for gx5: int in [28, 52, 70]:
		le_nodes.append_array([_nid(gx5, -2), _nid(gx5, 22), _nid(gx5, 40), _nid(gx5, 46)])
		pq_nodes.append_array([_nid(gx5, -52), _nid(gx5, -26)])
	for gz4: int in [-2, 22, 40]:
		sw_nodes.append(_nid(-10, gz4))
		le_nodes.append(_nid(12, gz4))
	return {
		"faces": faces,
		"nodes": nodes,
		"edges": edges,
		"water": water,
		"water_half_width_m": 6.0,
		"slab_faces": slab_faces,
		"districts": [
			{"id": "D_NW_MORRO", "height_m": 8.4, "face_ids": ["W0_0", "W1_0", "WB_0", "W0_1", "W1_1", "WB_1"], "node_ids": nw_nodes},
			{"id": "D_SW_PLANO", "height_m": 4.6, "face_ids": ["W0_2", "W1_2", "WB_2", "W0_3", "W1_3", "WB_3"], "node_ids": sw_nodes},
			{"id": "D_LESTE", "height_m": 5.8, "face_ids": ["E0_2", "E1_2", "EB_2", "E0_3", "E1_3", "EB_3"], "node_ids": le_nodes},
			{"id": "D_PARQUE_NE", "height_m": 8.8, "face_ids": ["PQ0", "PQ1"], "node_ids": pq_nodes},
		],
	}


func _hface(xa: int, xb: int, ri: int, zi: int) -> String:
	# face de um trecho horizontal na fileira zi, banda ri (0..3)
	var mid: float = float(xa + xb) * 0.5
	if zi == -52:
		return "PQ0" if mid < 44.0 else "PQ1"
	if mid < -44.0:
		return "W0_%d" % ri
	if mid < -20.0:
		return "W1_%d" % ri
	if mid < -10.0:
		return "WB_%d" % ri
	if mid < 12.0:
		return "VL" + str(clampi(ri - 1, 0, 2))
	if mid < 28.0:
		return "EB_%d" % ri
	if mid < 52.0:
		return "E0_%d" % ri
	if mid <= 70.0:
		return "E1_%d" % ri
	return ""


func _mat(color: Color, rough: float = 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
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


func _prism(parent: Node, w: float, h: float, d: float, y0: float, mat: Material) -> void:
	# telhado de duas aguas: prisma triangular (cumeeira ao longo de z)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var a := Vector3(-w * 0.5, y0, -d * 0.5)
	var b := Vector3(w * 0.5, y0, -d * 0.5)
	var c := Vector3(0.0, y0 + h, -d * 0.5)
	var a2 := Vector3(-w * 0.5, y0, d * 0.5)
	var b2 := Vector3(w * 0.5, y0, d * 0.5)
	var c2 := Vector3(0.0, y0 + h, d * 0.5)
	for tri: Array in [[a, b, c], [b2, a2, c2], [a, c, c2], [a, c2, a2], [b, b2, c2], [b, c2, c]]:
		for v: Variant in tri:
			st.add_vertex(v as Vector3)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.name = "telhado"
	mi.mesh = st.commit()
	mi.material_override = mat
	parent.add_child(mi)


func _house(parent: Node, pos: Vector3, yaw: float, w: float, depth: float, wall_c: Color, roof_c: Color) -> void:
	var root := Node3D.new()
	root.position = pos
	root.rotation.y = yaw
	parent.add_child(root)
	var h: float = 3.1
	_box(root, Vector3(w, h, depth), Vector3(0.0, h * 0.5, 0.0), _mat(wall_c), "casa")
	_prism(root, w + 0.7, 1.5, depth + 0.7, h, _mat(roof_c))


func _building(parent: Node, pos: Vector3, size: Vector3, wall_c: Color, roof_c: Color) -> void:
	var root := Node3D.new()
	root.position = pos
	parent.add_child(root)
	_box(root, size, Vector3(0.0, size.y * 0.5, 0.0), _mat(wall_c), "predio")
	_box(root, Vector3(size.x + 0.4, 0.18, size.z + 0.4), Vector3(0.0, size.y + 0.09, 0.0), _mat(roof_c), "laje")


func _tree(parent: Node, pos: Vector3, s: float = 1.0) -> void:
	var root := Node3D.new()
	root.position = pos
	root.scale = Vector3.ONE * s
	parent.add_child(root)
	var trunk := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.09
	cyl.bottom_radius = 0.14
	cyl.height = 1.9
	trunk.mesh = cyl
	trunk.position = Vector3(0.0, 0.95, 0.0)
	trunk.material_override = _mat(Color(0.32, 0.22, 0.14))
	root.add_child(trunk)
	var canopy := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 1.35
	sph.height = 2.7
	sph.radial_segments = 10
	sph.rings = 6
	canopy.mesh = sph
	canopy.position = Vector3(0.0, 2.9, 0.0)
	canopy.material_override = _mat(Color(0.22, 0.42, 0.18))
	root.add_child(canopy)


func _label(parent: Node, text: String, pos: Vector3, px: float = 0.028) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 128
	label.pixel_size = px
	label.modulate = Color(1.0, 0.92, 0.45)
	label.outline_size = 12
	label.outline_modulate = Color(0.08, 0.08, 0.08, 0.9)
	label.position = pos
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)


var _plan: Dictionary = {}
var _settle: RefCounted = null


func _terrain_h(x: float, z: float) -> float:
	var base: float = _dem(x, z)
	if _plan.is_empty() or _settle == null:
		return base
	return float(_settle.call("ground_height_at", _plan, x, z, base, {"pad_transition_m": 16.0}))


func _ready() -> void:
	var fail: Array[String] = []
	var settle_script: GDScript = load(SettlementScript) as GDScript
	var builder_script: GDScript = load(KitBuilderScript) as GDScript
	if settle_script == null or not settle_script.can_instantiate() or builder_script == null or not builder_script.can_instantiate():
		push_error("[MAQM] scripts nao carregaram — encerrando com erro.")
		get_tree().quit(1)
		return
	var settle: RefCounted = settle_script.new() as RefCounted
	var builder: RefCounted = builder_script.new() as RefCounted
	var data: Dictionary = _data()
	var plan: Dictionary = settle.call("compute_settlement", data) as Dictionary
	var plan2: Dictionary = settle.call("compute_settlement", data) as Dictionary
	_settle = settle
	_plan = plan
	var metrics: Dictionary = plan.get("metrics", {}) as Dictionary
	var faces_h: Dictionary = plan.get("face_heights", {}) as Dictionary
	var deterministic: bool = (plan.get("metrics", {}) as Dictionary) == (plan2.get("metrics", {}) as Dictionary) and (plan.get("face_heights", {}) as Dictionary) == (plan2.get("face_heights", {}) as Dictionary)
	print("[MAQM] faces=", faces_h)
	print("[MAQM] metrics=", metrics)
	print("[MAQM] deterministico=", deterministic)
	var worst_g: float = 0.0
	var worst_txt: String = ""
	for wpv: Variant in plan.get("pieces", []):
		var wp: Dictionary = wpv as Dictionary
		var wdy: float = absf(float(wp.get("z1", 0.0)) - float(wp.get("z0", 0.0)))
		var wlen: float = float(wp.get("length_m", 0.0))
		var wdx: float = sqrt(maxf(wlen * wlen - wdy * wdy, 0.0001))
		if wdy / wdx > worst_g:
			worst_g = wdy / wdx
			worst_txt = str(wp.get("edge_id", "")) + "#" + str(wp.get("index", 0))
	print("[MAQM] pior peca grade=", snappedf(worst_g, 0.001), " ", worst_txt)
	if not bool(metrics.get("grade_ok", false)):
		fail.append("grade>0,20")
	if int(metrics.get("bridge_count", 0)) != 3:
		fail.append("pontes != 3 (veio %d)" % int(metrics.get("bridge_count", 0)))
	if int(metrics.get("district_count", 0)) != 4:
		fail.append("distritos != 4")
	if int(metrics.get("walls_over_schema", 0)) != 0:
		fail.append("muros acima do schema (teto 4 m)")
	if not deterministic:
		fail.append("nao deterministico")

	var face_rect: Dictionary = {}
	for fv: Variant in data.get("faces", []):
		var fd: Dictionary = fv as Dictionary
		face_rect[str(fd.get("id", ""))] = fd.get("rect", []) as Array

	# --- quadras: lajes de estudo derivadas dos rects das faces ---
	for fidv: Variant in data.get("slab_faces", []):
		var fid: String = str(fidv)
		var r: Array = face_rect.get(fid, []) as Array
		if r.size() < 4 or not faces_h.has(fid):
			continue
		var cx: float = (float(r[0]) + float(r[2])) * 0.5
		var cz: float = float(r[1]) + float(r[3]) - (float(r[1]) + float(r[3])) * 0.5
		cz = (float(r[1]) + float(r[3])) * 0.5
		var sw: float = maxf(float(r[2]) - float(r[0]) - 11.0, 3.0)
		var sd: float = maxf(float(r[3]) - float(r[1]) - 11.0, 3.0)
		var fh: float = float(faces_h.get(fid, 4.0))
		var plat: Node3D = builder.call("build_piece", "plataforma_quadra", "", {"size_m": [sw, sd], "height_m": fh}) as Node3D
		plat.position = Vector3(cx, 0.0, cz)
		plat.name = "quadra_" + fid
		add_child(plat)

	# --- ruas / juncoes / muros / pontes do plano ---
	var built_pieces: int = 0
	for pv: Variant in plan.get("pieces", []):
		var p: Dictionary = pv as Dictionary
		if bool(p.get("bridge", false)) or bool(p.get("junction_skip", false)):
			continue
		var c: Vector3 = p.get("center", Vector3.ZERO) as Vector3
		var piece: Node3D = builder.call("build_piece", "rua_reta", str(p.get("class_via", "Rua")), {"length_m": float(p.get("length_m", 4.0)), "z0": float(p.get("z0", 0.0)), "z1": float(p.get("z1", 0.0)), "uv_offset_m": float(p.get("uv_offset_m", 0.0)), "cap_start_m": float(p.get("cap_start_m", 0.35)), "cap_end_m": float(p.get("cap_end_m", 0.35))}) as Node3D
		piece.position = Vector3(c.x, 0.0, c.z)
		piece.rotation.y = float(p.get("yaw", 0.0))
		piece.name = "rua_" + str(p.get("edge_id", "")) + "_" + str(p.get("index", 0))
		add_child(piece)
		built_pieces += 1
	print("[MAQM] pecas de rua montadas=", built_pieces)
	var built_walls: int = 0
	for wv: Variant in plan.get("walls", []):
		var w: Dictionary = wv as Dictionary
		var wc: Vector3 = w.get("center", Vector3.ZERO) as Vector3
		var wall: Node3D = builder.call("build_piece", "muro_arrimo", "", {"length_m": float(w.get("length_m", 4.0)), "height_m": float(w.get("height_m", 1.0)), "z0": float(w.get("base_y", 0.0))}) as Node3D
		wall.position = Vector3(wc.x, 0.0, wc.z)
		wall.rotation.y = float(w.get("yaw", 0.0))
		wall.name = "muro_" + str(w.get("edge_id", "")) + "_" + str(w.get("piece_index", 0))
		add_child(wall)
		built_walls += 1
	print("[MAQM] muros montados=", built_walls)
	for jv: Variant in plan.get("junctions", []):
		var jd: Dictionary = jv as Dictionary
		var jc2: Vector3 = jd.get("center", Vector3.ZERO) as Vector3
		var junc: Node3D = builder.call("build_piece", "rua_juncao", "", {"arms": jd.get("arms", []), "z": float(jd.get("height", 0.0)), "raio_m": float(jd.get("radius", 6.25))}) as Node3D
		junc.position = Vector3(jc2.x, 0.0, jc2.z)
		add_child(junc)
	var built_bridges: int = 0
	for bv: Variant in plan.get("bridges", []):
		var b: Dictionary = bv as Dictionary
		var bridge: Node3D = builder.call("build_piece", "ponte_simples", "Rua", {"length_m": float(b.get("length_m", 16.0)), "altura_deck_m": float(b.get("deck_y", 1.7))}) as Node3D
		var bc: Vector3 = b.get("center", Vector3.ZERO) as Vector3
		bridge.position = Vector3(bc.x, 0.0, bc.z)
		bridge.rotation.y = float(b.get("yaw", 0.0))
		bridge.name = "ponte_" + str(b.get("edge_id", ""))
		add_child(bridge)
		built_bridges += 1
	print("[MAQM] pontes montadas=", built_bridges)

	# --- casas e predios de estudo por quadra (miolo verde no meio) ---
	var n_houses: int = 0
	var n_buildings: int = 0
	var wall_cols: Array = [Color(0.92, 0.89, 0.82), Color(0.87, 0.83, 0.76), Color(0.90, 0.85, 0.78), Color(0.84, 0.80, 0.74)]
	var roof_cols: Array = [Color(0.55, 0.32, 0.20), Color(0.42, 0.30, 0.22), Color(0.38, 0.40, 0.43)]
	var fidx: int = 0
	for fidv2: Variant in data.get("slab_faces", []):
		var fid2: String = str(fidv2)
		var r2: Array = face_rect.get(fid2, []) as Array
		if r2.size() < 4 or not faces_h.has(fid2):
			continue
		var fh2: float = float(faces_h.get(fid2, 4.0))
		# limites DA LAJE (recuo 5,5 das rects): construcao nunca vaza dela
		var x0: float = float(r2[0]) + 5.5
		var x1: float = float(r2[2]) - 5.5
		var z0: float = float(r2[1]) + 5.5
		var z1: float = float(r2[3]) - 5.5
		var slab_w: float = x1 - x0
		var slab_d: float = z1 - z0
		# slots sem sobreposicao (UPD-327): predio reserva o seu retangulo;
		# casas so entram em slot livre, dentro da laje
		var taken: Array = []
		if slab_w >= 10.0 and slab_d >= 5.0:
			var bw: float = minf(9.0, slab_w - 1.0)
			var bd: float = minf(6.5, slab_d - 1.0)
			var bh: float = 5.5 + float(fidx % 3) * 1.5
			var bcx: float = x0 + 0.5 + bw * 0.5
			var bcz: float = z0 + 0.5 + bd * 0.5
			_building(self, Vector3(bcx, fh2, bcz), Vector3(bw, bh, bd), wall_cols[fidx % 4] as Color, roof_cols[fidx % 3] as Color)
			n_buildings += 1
			taken.append([bcx - bw * 0.5 - 1.0, bcz - bd * 0.5 - 1.0, bcx + bw * 0.5 + 1.0, bcz + bd * 0.5 + 1.0])
		# fileira de casas na borda sul (frente p/ a rua de baixo)
		var hw2: float = minf(6.8, maxf(slab_w - 0.8, 2.0))
		var hz2: float = z1 - 2.5
		var slot_xs: Array = []
		var sx: float = x0 + hw2 * 0.5 + 0.4
		while sx + hw2 * 0.5 <= x1 - 0.4:
			slot_xs.append(sx)
			sx += hw2 + 1.2
		var hi: int = 0
		for sxv: Variant in slot_xs:
			var hx2: float = float(sxv)
			var clash: bool = false
			for tr: Variant in taken:
				var ta: Array = tr as Array
				if hx2 + hw2 * 0.5 > float(ta[0]) and hx2 - hw2 * 0.5 < float(ta[2]) and hz2 + 2.1 > float(ta[1]) and hz2 - 2.1 < float(ta[3]):
					clash = true
			if clash:
				continue
			_house(self, Vector3(hx2, fh2, hz2), 0.0, hw2, 4.2, wall_cols[(fidx + hi) % 4] as Color, roof_cols[(fidx + hi) % 3] as Color)
			n_houses += 1
			hi += 1
		# arvores da quadra (sem caixa de miolo: a laje ja e o plato)
		_tree(self, Vector3(x0 + 2.0, fh2, clampf((z0 + z1) * 0.5, z0 + 4.0, z1 - 4.0)), 0.9)
		_tree(self, Vector3(x1 - 2.0, fh2, clampf((z0 + z1) * 0.5 + 4.0, z0 + 4.0, z1 - 4.0)), 1.05)
		fidx += 1
	print("[MAQM] casas=", n_houses, " predios=", n_buildings)

	# --- rio/lago: fita de agua sobre o leito cavado pelos pads ---
	var water_mat := _mat(Color(0.16, 0.48, 0.72), 0.15)
	water_mat.emission_enabled = true
	water_mat.emission = Color(0.10, 0.30, 0.50)
	water_mat.emission_energy_multiplier = 0.5
	for wi2: int in range(STREAM_PTS.size() - 1):
		var pa2: Vector2 = STREAM_PTS[wi2] as Vector2
		var pb2: Vector2 = STREAM_PTS[wi2 + 1] as Vector2
		var mid2: Vector2 = (pa2 + pb2) * 0.5
		var seg_len: float = pa2.distance_to(pb2)
		var width: float = 9.0 if wi2 < 6 else (7.5 if wi2 >= 13 else 6.0)
		var wy: float = _terrain_h(mid2.x, mid2.y) + 0.25
		var seg_box := _box(self, Vector3(width, 0.25, seg_len + 2.5), Vector3(mid2.x, wy, mid2.y), water_mat, "agua_%d" % wi2)
		seg_box.rotation.y = atan2(pb2.x - pa2.x, pb2.y - pa2.y)

	# --- arvores: parque, margens do vale e encostas ---
	var n_trees: int = 0
	var tx: float = -72.0
	while tx <= 74.0:
		var tz: float = -56.0
		while tz <= 50.0:
			var jx: float = tx + 2.2 * sin(tz * 0.37 + tx * 0.11)
			var jz: float = tz + 2.2 * cos(tx * 0.31 - tz * 0.07)
			var in_park: bool = jx > 13.0 and jz < -25.0
			var in_vale: bool = jx > -12.0 and jx < 14.0 and jz > -28.0
			var near_bridge: bool = jx > -13.0 and jx < 15.0 and (absf(jz + 2.0) < 9.0 or absf(jz - 22.0) < 9.0 or absf(jz - 40.0) < 9.0)
			if (in_park or in_vale) and not near_bridge and _stream_dist(jx, jz) > 6.0:
				_tree(self, Vector3(jx, _terrain_h(jx, jz), jz), 0.9 + 0.25 * absf(sin(jx * 0.7 + jz)))
				n_trees += 1
			tz += 8.0
		tx += 9.0
	print("[MAQM] arvores=", n_trees)

	# --- terreno ~1,5 m (DEM de estudo achatado pelos pads) ---
	var terr := MeshInstance3D.new()
	terr.name = "terreno_grama"
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tnx: int = 124
	var tnz: int = 92
	var tx0: float = -92.0
	var tz0: float = -68.0
	var tdx: float = 184.0 / float(tnx)
	var tdz: float = 136.0 / float(tnz)
	for j: int in range(tnz):
		for i: int in range(tnx):
			var quad_pts: Array[Vector3] = []
			var quad_cols: Array[Color] = []
			for corner: Array in [[0, 0], [1, 0], [0, 1], [1, 1]]:
				var vx: float = tx0 + (float(i) + float(corner[0])) * tdx
				var vz: float = tz0 + (float(j) + float(corner[1])) * tdz
				var vy: float = _terrain_h(vx, vz)
				quad_pts.append(Vector3(vx, vy, vz))
				var shade: float = 0.82 + 0.22 * (0.5 + 0.5 * sin(vx * 0.23 + 1.0) * sin(vz * 0.19 - 0.6))
				quad_cols.append(Color(0.30 * shade, 0.48 * shade, 0.20 * shade))
			var order: Array = [0, 2, 1, 1, 2, 3]
			for oi: int in order:
				tst.set_color(quad_cols[oi])
				tst.set_uv(Vector2(quad_pts[oi].x, quad_pts[oi].z) * 0.25)
				tst.add_vertex(quad_pts[oi])
	tst.generate_normals()
	terr.mesh = tst.commit()
	terr.custom_aabb = AABB(Vector3(-92.0, -4.0, -68.0), Vector3(184.0, 20.0, 136.0))
	var tmat := _mat(Color(0.62, 0.82, 0.52))
	tmat.albedo_texture = load("res://assets/textures/grass_ground_albedo.png") as Texture2D
	tmat.texture_repeat = 1
	tmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	tmat.roughness = 1.0
	terr.material_override = tmat
	add_child(terr)
	print("[MAQM] terreno aabb=", terr.mesh.get_aabb())

	# rotulos (fora do closeup)
	if not OS.get_cmdline_user_args().has("--closeup"):
		_label(self, "MORRO NW", Vector3(-76.0, _terrain_h(-76.0, -50.0) + 5.0, -50.0), 0.032)
		_label(self, "PARQUE LAGO NE", Vector3(48.0, _terrain_h(48.0, -44.0) + 6.0, -44.0), 0.032)
		_label(self, "VALE DO RIO", Vector3(-7.0, _terrain_h(-7.0, 16.0) + 6.0, 16.0), 0.032)
		_label(self, "LAGO SUL", Vector3(8.0, _terrain_h(8.0, 44.0) + 5.0, 44.0), 0.03)
		_label(self, "PONTE 1", Vector3(-16.0, _terrain_h(-16.0, -6.0) + 6.0, -6.0), 0.026)
		_label(self, "PONTE 2", Vector3(-16.0, _terrain_h(-16.0, 18.0) + 6.0, 18.0), 0.026)
		_label(self, "PONTE 3", Vector3(-16.0, _terrain_h(-16.0, 36.0) + 6.0, 36.0), 0.026)
		_label(self, "DISTRITO SW PLANO", Vector3(-54.0, _terrain_h(-54.0, 38.0) + 9.0, 38.0), 0.032)
		_label(self, "DISTRITO LESTE", Vector3(58.0, _terrain_h(58.0, 38.0) + 10.0, 38.0), 0.032)

	# luz/ambiente/camera (mesmo padrao das provas; enquadramento amplo)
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
	var closeup: bool = OS.get_cmdline_user_args().has("--closeup")
	var cam: Camera3D = Camera3D.new()
	cam.fov = 42.0
	if closeup:
		cam.position = Vector3(-16.0, 13.0, 30.0)
		add_child(cam)
		cam.look_at(Vector3(2.0, 4.5, 16.0), Vector3.UP)
	else:
		cam.position = Vector3(-70.0, 75.0, 97.0)
		add_child(cam)
		cam.look_at(Vector3(2.0, 3.0, -2.0), Vector3.UP)
	cam.make_current()

	if OS.get_cmdline_user_args().has("--autocapture"):
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/maquette_proof"))
		var img: Image = get_viewport().get_texture().get_image()
		var fname: String = "maquette_morros_closeup.png" if closeup else "maquette_morros.png"
		var err: Error = img.save_png("res://temp_assets/maquette_proof/" + fname)
		print("[MAQM] captura err=", err, " size=", img.get_size(), " closeup=", closeup)
	if not fail.is_empty():
		push_error("[MAQM] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[MAQM] PASS")
	if OS.get_cmdline_user_args().has("--autocapture"):
		get_tree().quit(0)
