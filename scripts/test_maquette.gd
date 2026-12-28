extends Node3D
## Mini maquete 1R.3-revisao (UPD-314): bairro que significa, montado SO com
## pecas do kit_builder assentadas pelo plano do terrain_settlement.
## Desenho urbano: rua principal N-S ligando a ponte sobre o canal; rua
## transversal E-O com cruzamento; 4 quadras em platos (NW/NE altos, SW/SE
## baixos); muro de arrimo continuo onde a quadra SE alta encontra a rua
## principal baixa; escada publica no recorte da quadra SE ligando a calcada
## da rua principal (+2,0) ao plato (+3,4). Massas de predios/arbores sao
## estudo de maquete (substituidos por 1R.5/spots na producao) — rotulados.
## Rode com -- --autocapture para salvar temp_assets/maquette_proof/maquette.png.

const KitBuilderScript := "res://scripts/kit_builder.gd"
const SettlementScript := "res://scripts/terrain_settlement.gd"
const JUNCTION := Vector3(0.0, 0.0, -2.0)


func _data() -> Dictionary:
	return {
		"faces": [
			{"id": "NW", "samples_y": [3.4, 3.2, 3.6, 3.5], "rect": [-35.5, -32.5, -6.0, -8.0]},
			{"id": "NE", "samples_y": [3.6, 3.8, 3.5], "rect": [6.0, -32.5, 35.5, -8.0]},
			{"id": "SW", "samples_y": [2.0, 1.9, 2.1, 2.0], "rect": [-35.5, 4.0, -6.0, 24.5]},
			{"id": "SE", "samples_y": [3.4, 3.3, 3.5, 3.4], "rect": [6.0, 4.0, 35.5, 24.5]},
		],
		"nodes": {
			"M0": Vector3(0.0, 4.4, -32.0),
			"M1": Vector3(0.0, 2.6, -2.0),
			"M2": Vector3(0.0, 1.5, 14.0),
			"M3": Vector3(0.0, 1.1, 27.0),
			"M4": Vector3(0.0, 0.7, 37.0),
			"M5": Vector3(0.0, 0.7, 46.0),
			"CW": Vector3(-38.0, 2.2, -2.0),
			"CE": Vector3(38.0, 3.0, -2.0),
		},
		"edges": [
			{"id": "MN", "a": "M0", "b": "M1", "class_via": "Rua", "face_left": "NW", "face_right": "NE", "urban_a": true, "urban_b": true},
			{"id": "MS", "a": "M1", "b": "M2", "class_via": "Rua", "face_left": "SW", "face_right": "SE", "urban_a": true, "urban_b": true},
			{"id": "MB", "a": "M2", "b": "M3", "class_via": "Rua", "face_left": "SW", "face_right": "SE", "urban_a": true, "urban_b": true},
			{"id": "BR", "a": "M3", "b": "M4", "class_via": "Rua", "face_left": "", "face_right": "", "urban_a": true, "urban_b": true},
			{"id": "SB", "a": "M4", "b": "M5", "class_via": "Rua", "face_left": "", "face_right": "", "urban_a": true, "urban_b": true},
			{"id": "CO", "a": "CW", "b": "M1", "class_via": "Rua", "face_left": "NW", "face_right": "SW", "urban_a": true, "urban_b": true},
			{"id": "CL", "a": "M1", "b": "CE", "class_via": "Rua", "face_left": "NE", "face_right": "SE", "urban_a": true, "urban_b": true},
		],
		"water": [[Vector3(-55.0, 0.0, 32.0), Vector3(55.0, 0.0, 32.0)]],
		"water_half_width_m": 4.0,
	"districts": [
		{"id": "D_NORTE", "face_ids": ["NW", "NE"], "node_ids": ["M1"], "rect": [-35.5, -32.5, 35.5, -8.0]},
		{"id": "D_SW", "face_ids": ["SW"], "node_ids": ["M2"], "rect": [-35.5, 4.0, -6.0, 24.5]},
		{"id": "D_SE", "face_ids": ["SE"], "node_ids": ["M3", "M4", "B1", "B2"], "rect": [6.0, 4.0, 35.5, 24.5]},
	],
	}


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


func _building(parent: Node, pos: Vector3, size: Vector3, wall_color: Color, roof_color: Color) -> void:
	var root := Node3D.new()
	root.position = pos
	parent.add_child(root)
	_box(root, size, Vector3(0.0, size.y * 0.5, 0.0), _mat(wall_color), "predio")
	# laje de cobertura plana (massa de estudo, como os blocos do exemplo)
	_box(root, Vector3(size.x + 0.4, 0.18, size.z + 0.4), Vector3(0.0, size.y + 0.09, 0.0), _mat(roof_color), "laje")


func _tree(parent: Node, pos: Vector3) -> void:
	var root := Node3D.new()
	root.position = pos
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


func _label(parent: Node, text: String, pos: Vector3) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 128
	label.pixel_size = 0.028
	label.modulate = Color(1.0, 0.92, 0.45)
	label.outline_size = 12
	label.outline_modulate = Color(0.08, 0.08, 0.08, 0.9)
	label.position = pos
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)


var _plan: Dictionary = {}
var _settle: RefCounted = null


func _terrain_h(x: float, z: float) -> float:
	# DEM de estudo (senos) achatado pelos pads do settlement — o nivelamento
	# e do gerador; aqui entra so a altura-base como DADO (como o DEM real).
	var base: float = 0.25 + 0.85 * sin(x * 0.11 + 0.7) * cos(z * 0.13 - 0.4) + 0.55 * sin(x * 0.021 + 1.7) * sin(z * 0.033 + 0.5) + 0.18 * sin(x * 0.85 + z * 0.6)
	if _plan.is_empty() or _settle == null:
		return base
	return float(_settle.call("ground_height_at", _plan, x, z, base))

func _lot_wall(builder: RefCounted, pos: Vector3, yaw: float, length: float, gate_w: float, gate_from: float, wall_name: String) -> Node3D:
	var piece: Node3D = builder.call("build_piece", "muro_lote", "", {"length_m": length, "height_m": 1.8, "portao_largura_m": gate_w, "portao_desde_m": gate_from}) as Node3D
	piece.position = pos
	piece.rotation.y = yaw
	piece.name = wall_name
	add_child(piece)
	return piece


func _ready() -> void:
	var fail: Array[String] = []
	var settle_script: GDScript = load(SettlementScript) as GDScript
	var builder_script: GDScript = load(KitBuilderScript) as GDScript
	if settle_script == null or not settle_script.can_instantiate() or builder_script == null or not builder_script.can_instantiate():
		push_error("[MAQ] scripts nao carregaram — encerrando com erro.")
		get_tree().quit(1)
		return
	var settle: RefCounted = settle_script.new() as RefCounted
	var builder: RefCounted = builder_script.new() as RefCounted
	var plan: Dictionary = settle.call("compute_settlement", _data()) as Dictionary
	_settle = settle
	_plan = plan
	var metrics: Dictionary = plan.get("metrics", {}) as Dictionary
	var faces_h: Dictionary = plan.get("face_heights", {}) as Dictionary
	print("[MAQ] faces=", faces_h)
	print("[MAQ] metrics=", metrics)
	var worst_g: float = 0.0
	var worst_txt: String = ""
	for wpv: Variant in plan.get("pieces", []):
		var wp: Dictionary = wpv as Dictionary
		var wdy: float = absf(float(wp.get("z1", 0.0)) - float(wp.get("z0", 0.0)))
		var wlen: float = float(wp.get("length_m", 0.0))
		var wdx: float = sqrt(maxf(wlen * wlen - wdy * wdy, 0.0001))
		if wdy / wdx > worst_g:
			worst_g = wdy / wdx
			worst_txt = str(wp.get("edge_id", "")) + "#" + str(wp.get("index", 0)) + " z0=" + str(snappedf(float(wp.get("z0", 0.0)), 0.01)) + " z1=" + str(snappedf(float(wp.get("z1", 0.0)), 0.01)) + " bridge=" + str(bool(wp.get("bridge", false))) + " jskip=" + str(bool(wp.get("junction_skip", false)))
	print("[MAQ] pior peca grade=", snappedf(worst_g, 0.001), " ", worst_txt)
	if not bool(metrics.get("grade_ok", false)):
		fail.append("grade>0,20")
	if int(metrics.get("bridge_count", 0)) != 1:
		fail.append("ponte != 1")
	if int(metrics.get("wall_count", 0)) < 4:
		fail.append("muro de arrimo ausente")

	# --- quadras (plataformas por face; SE recortada pela escada) ---
	# lajes derivadas dos rects das faces (borda na rua, sem fresta de grama)
	var slabs: Array = [
		# id, centro, tamanho[x,z]
		["NW", Vector3(-20.75, 0.0, -20.25), [29.5, 24.5]],
		["NE", Vector3(20.75, 0.0, -20.25), [29.5, 24.5]],
		["SW", Vector3(-20.75, 0.0, 14.25), [29.5, 20.5]],
		["SE_oeste", Vector3(7.5, 0.0, 14.25), [3.0, 20.5]],
		["SE_norte", Vector3(22.25, 0.0, 6.0), [26.5, 4.0]],
		["SE_patamar", Vector3(12.0, 0.0, 10.0), [6.0, 4.0]],
		["SE_meio", Vector3(25.25, 0.0, 16.25), [20.5, 16.5]],
		["SE_sudoeste", Vector3(12.0, 0.0, 18.25), [6.0, 12.5]],
	]
	for s: Array in slabs:
		var fid: String = str(s[0])
		var h: float = float(faces_h.get("NW" if fid == "NW" else "NE" if fid == "NE" else "SW" if fid == "SW" else "SE", 1.0))
		var plat: Node3D = builder.call("build_piece", "plataforma_quadra", "", {"size_m": s[2], "height_m": h}) as Node3D
		plat.position = s[1] as Vector3
		plat.name = "quadra_" + fid
		add_child(plat)

	# --- ruas por pecas do plano (fora o disco do cruzamento e a ponte) ---
	var built_pieces: int = 0
	for pv: Variant in plan.get("pieces", []):
		var p: Dictionary = pv as Dictionary
		if bool(p.get("bridge", false)):
			continue
		if bool(p.get("junction_skip", false)):
			continue
		var c: Vector3 = p.get("center", Vector3.ZERO) as Vector3
		var piece: Node3D = builder.call("build_piece", "rua_reta", str(p.get("class_via", "Rua")), {"length_m": float(p.get("length_m", 4.0)), "z0": float(p.get("z0", 0.0)), "z1": float(p.get("z1", 0.0)), "uv_offset_m": float(p.get("uv_offset_m", 0.0)), "cap_start_m": float(p.get("cap_start_m", 0.35)), "cap_end_m": float(p.get("cap_end_m", 0.35))}) as Node3D
		piece.position = Vector3(c.x, 0.0, c.z)
		piece.rotation.y = float(p.get("yaw", 0.0))
		piece.name = "rua_" + str(p.get("edge_id", "")) + "_" + str(p.get("index", 0))
		add_child(piece)
		built_pieces += 1
	print("[MAQ] pecas de rua montadas=", built_pieces)
	if built_pieces < 20:
		fail.append("pecas de rua insuficientes")

	# cruzamentos do plano (braços reais derivados pelo settlement)
	for jv: Variant in plan.get("junctions", []):
		var jd: Dictionary = jv as Dictionary
		var jc2: Vector3 = jd.get("center", Vector3.ZERO) as Vector3
		var junc: Node3D = builder.call("build_piece", "rua_juncao", "", {"arms": jd.get("arms", []), "z": float(jd.get("height", 0.0)), "raio_m": float(jd.get("radius", 6.25))}) as Node3D
		junc.position = Vector3(jc2.x, 0.0, jc2.z)
		add_child(junc)

	# muros do plano (menos o trecho da escada na face SE)
	var built_walls: int = 0
	for wv: Variant in plan.get("walls", []):
		var w: Dictionary = wv as Dictionary
		var wc: Vector3 = w.get("center", Vector3.ZERO) as Vector3
		if str(w.get("face_id", "")) == "SE" and wc.z > 7.0 and wc.z < 13.0 and wc.x > 0.0 and wc.x < 10.0:
			continue
		var wall: Node3D = builder.call("build_piece", "muro_arrimo", "", {"length_m": float(w.get("length_m", 4.0)), "height_m": float(w.get("height_m", 1.0)), "z0": float(w.get("base_y", 0.0))}) as Node3D
		wall.position = Vector3(wc.x, 0.0, wc.z)
		wall.rotation.y = float(w.get("yaw", 0.0))
		wall.name = "muro_" + str(w.get("edge_id", "")) + "_" + str(w.get("piece_index", 0))
		add_child(wall)
		built_walls += 1
	print("[MAQ] muros montados=", built_walls)

	# escada: calcada da rua principal (z=10 -> y~2,0) ate o plato SE (3,4)
	var nh: Dictionary = plan.get("node_heights", {}) as Dictionary
	var street_y_10: float = lerpf(float(nh.get("M1", 2.6)), float(nh.get("M2", 1.5)), 12.0 / 16.0)
	var stair_h: float = float(faces_h.get("SE", 3.5)) - street_y_10
	var stair: Node3D = builder.call("build_piece", "escada_externa", "", {"height_m": stair_h, "largura_m": 1.8}) as Node3D
	var n_steps: int = maxi(2, int(ceil(stair_h / 0.17)))
	var run: float = 0.28 * float(n_steps)
	stair.position = Vector3(6.3 + run * 0.5, street_y_10, 10.0)
	stair.rotation.y = PI * 0.5
	stair.name = "escada_quadra_SE"
	add_child(stair)
	print("[MAQ] escada h=", snappedf(stair_h, 0.01), " degraus=", n_steps, " corrida=", snappedf(run, 0.01))

	# muros de lote/divisa: frente p/ rua COM portao (alinhado a casa);
	# lateral/fundo cegos; entre lotes vizinhos uma divisa so (SW1/SW2).
	# SW1/SW2 defronte a rua principal (plato h=2,0; face leste x=-6,5).
	_lot_wall(builder, Vector3(-6.5, 2.1, 9.25), 0.0, 9.5, 1.4, 5.5, "lote_SW1_frente_portao")
	_lot_wall(builder, Vector3(-6.5, 2.1, 19.0), 0.0, 10.0, 1.4, 5.0, "lote_SW2_frente_portao")
	_lot_wall(builder, Vector3(-13.25, 2.1, 14.0), PI * 0.5, 13.5, 0.0, 0.0, "lote_SW_divisa")
	_lot_wall(builder, Vector3(-13.25, 2.1, 4.5), PI * 0.5, 13.5, 0.0, 0.0, "lote_SW1_lateral_sul")
	_lot_wall(builder, Vector3(-13.25, 2.1, 24.0), PI * 0.5, 13.5, 0.0, 0.0, "lote_SW2_lateral_sul")
	_lot_wall(builder, Vector3(-20.0, 2.1, 9.25), 0.0, 9.5, 0.0, 0.0, "lote_SW1_fundo")
	_lot_wall(builder, Vector3(-20.0, 2.1, 19.0), 0.0, 10.0, 0.0, 0.0, "lote_SW2_fundo")
	# NW1 defronte a transversal (plato 3,45; face sul z=-8,5; portao x=-26)
	_lot_wall(builder, Vector3(-24.0, 3.8, -8.5), PI * 0.5, 16.0, 1.4, 6.0, "lote_NW1_frente_portao")
	_lot_wall(builder, Vector3(-32.0, 3.8, -12.25), 0.0, 7.5, 0.0, 0.0, "lote_NW1_lateral_oeste")
	_lot_wall(builder, Vector3(-16.0, 3.8, -12.25), 0.0, 7.5, 0.0, 0.0, "lote_NW1_divisa_leste")
	_lot_wall(builder, Vector3(-24.0, 3.8, -16.0), PI * 0.5, 16.0, 0.0, 0.0, "lote_NW1_fundo")
	print("[MAQ] muros de lote=11 (3 frentes c/ portao)")
	# caminhos portao -> casa
	_box(self, Vector3(2.6, 0.07, 1.6), Vector3(-7.8, 2.14, 10.0), _mat(Color(0.78, 0.76, 0.70)), "caminho_SW1")
	_box(self, Vector3(2.6, 0.07, 1.6), Vector3(-7.8, 2.14, 19.0), _mat(Color(0.78, 0.76, 0.70)), "caminho_SW2")
	_box(self, Vector3(1.6, 0.07, 1.3), Vector3(-26.0, 3.84, -9.15), _mat(Color(0.78, 0.76, 0.70)), "caminho_NW1")

	# ponte sobre o canal
	for bv: Variant in plan.get("bridges", []):
		var b: Dictionary = bv as Dictionary
		var bridge: Node3D = builder.call("build_piece", "ponte_simples", "Rua", {"length_m": float(b.get("length_m", 16.0)), "altura_deck_m": float(b.get("deck_y", 1.7))}) as Node3D
		var bc: Vector3 = b.get("center", Vector3.ZERO) as Vector3
		bridge.position = Vector3(bc.x, 0.0, bc.z)
		bridge.rotation.y = float(b.get("yaw", 0.0))
		bridge.name = "ponte_canal"
		add_child(bridge)

	# (encontros/asas vem da peca ponte_simples do builder — UPD-318)

	# canal + margens
	_box(self, Vector3(112.0, 0.5, 8.0), Vector3(0.0, 0.1, 32.0), _mat(Color(0.16, 0.42, 0.62), 0.25), "canal")
	for sz: float in [27.6, 36.4]:
		_box(self, Vector3(112.0, 0.55, 0.7), Vector3(0.0, 0.28, sz), _mat(Color(0.62, 0.60, 0.55)), "margem_canal")

	# terreno irregular com grama (malha ~1,2 m, facetas de estudo)
	var terr := MeshInstance3D.new()
	terr.name = "terreno_grama"
	var tst := SurfaceTool.new()
	tst.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tnx: int = 100
	var tnz: int = 88
	var tx0: float = -62.0
	var tz0: float = -52.0
	var tdx: float = 124.0 / float(tnx)
	var tdz: float = 124.0 / float(tnz)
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
				var gcol := Color(0.30 * shade, 0.48 * shade, 0.20 * shade)
				if vy < -0.2:
					gcol = gcol.lerp(Color(0.45, 0.38, 0.24), clampf((-vy - 0.2) / 0.8, 0.0, 1.0))
				quad_cols.append(gcol)
			var order: Array = [0, 2, 1, 1, 2, 3]
			for oi: int in order:
				tst.set_color(quad_cols[oi])
				tst.set_uv(Vector2(quad_pts[oi].x, quad_pts[oi].z) * 0.25)
				tst.add_vertex(quad_pts[oi])
	tst.generate_normals()
	terr.mesh = tst.commit()
	terr.custom_aabb = AABB(Vector3(-62.0, -3.0, -52.0), Vector3(124.0, 9.0, 124.0))
	print("[MAQ] terreno aabb=", terr.mesh.get_aabb())
	var tmat := _mat(Color(0.62, 0.82, 0.52))
	tmat.albedo_texture = load("res://assets/textures/grass_ground_albedo.png") as Texture2D
	tmat.texture_repeat = 1
	tmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	tmat.roughness = 1.0
	terr.material_override = tmat
	add_child(terr)

	# miolos verdes das quadras
	var greens: Array = [
		[Vector3(-20.75, 3.84, -20.0), Vector3(11.0, 0.08, 7.0)],
		[Vector3(20.75, 3.84, -20.0), Vector3(11.0, 0.08, 7.0)],
		[Vector3(-15.5, 2.14, 17.0), Vector3(10.0, 0.08, 6.0)],
		[Vector3(20.75, 3.54, 18.0), Vector3(11.0, 0.08, 5.0)],
	]
	for g: Array in greens:
		_box(self, g[1] as Vector3, g[0] as Vector3, _mat(Color(0.34, 0.52, 0.26)), "miolo_verde")

	# massas de predios (estudo — 1R.5 substitui)
	var masses: Array = [
		[Vector3(-28.0, 3.8, -27.0), Vector3(11.0, 5.0, 7.0), Color(0.92, 0.90, 0.84), Color(0.48, 0.30, 0.20)],
		[Vector3(-13.5, 3.8, -25.0), Vector3(7.0, 7.5, 9.0), Color(0.85, 0.82, 0.76), Color(0.35, 0.37, 0.40)],
		[Vector3(-26.0, 3.8, -12.5), Vector3(13.0, 4.0, 5.5), Color(0.90, 0.86, 0.78), Color(0.48, 0.30, 0.20)],
		[Vector3(27.0, 3.8, -27.0), Vector3(10.0, 6.0, 8.0), Color(0.92, 0.90, 0.84), Color(0.38, 0.40, 0.43)],
		[Vector3(14.0, 3.8, -24.0), Vector3(8.0, 5.0, 12.0), Color(0.88, 0.84, 0.78), Color(0.48, 0.30, 0.20)],
		[Vector3(28.0, 3.8, -12.5), Vector3(9.0, 4.5, 6.0), Color(0.92, 0.90, 0.84), Color(0.48, 0.30, 0.20)],
		[Vector3(-27.0, 2.1, 20.0), Vector3(11.0, 4.5, 6.0), Color(0.90, 0.86, 0.78), Color(0.48, 0.30, 0.20)],
		[Vector3(-27.0, 2.1, 10.0), Vector3(8.0, 3.5, 8.0), Color(0.85, 0.82, 0.76), Color(0.35, 0.37, 0.40)],
		[Vector3(28.0, 3.5, 20.0), Vector3(10.0, 5.5, 7.0), Color(0.92, 0.90, 0.84), Color(0.48, 0.30, 0.20)],
		[Vector3(15.0, 3.5, 18.0), Vector3(7.0, 4.0, 5.0), Color(0.88, 0.84, 0.78), Color(0.35, 0.37, 0.40)],
		[Vector3(-13.0, 2.1, 9.5), Vector3(8.0, 3.5, 8.0), Color(0.93, 0.89, 0.80), Color(0.52, 0.34, 0.22)],
		[Vector3(-13.0, 2.1, 19.0), Vector3(8.0, 4.5, 6.0), Color(0.86, 0.83, 0.77), Color(0.38, 0.40, 0.43)],
	]
	for m: Array in masses:
		_building(self, m[0] as Vector3, m[1] as Vector3, m[2] as Color, m[3] as Color)

	# arvores: calcadas e margens do canal
	for tz: float in [-28.0, -16.0, 8.0, 18.0]:
		_tree(self, Vector3(-7.2, _terrain_h(-7.2, tz), tz))
		if tz != 8.0 and tz != 18.0:
			_tree(self, Vector3(7.2, _terrain_h(7.2, tz + 5.0), tz + 5.0))
	for tx: float in [-44.0, -32.0, -20.0, -10.0, 12.0, 24.0, 36.0, 46.0]:
		_tree(self, Vector3(tx, _terrain_h(tx, -7.4), -7.4))
		_tree(self, Vector3(tx + 4.0, _terrain_h(tx + 4.0, 26.2), 26.2))
	_tree(self, Vector3(-18.0, 3.8, -20.0))
	_tree(self, Vector3(23.0, 3.8, -20.0))
	_tree(self, Vector3(-19.0, 2.1, 14.0))
	_tree(self, Vector3(19.0, 3.5, 18.0))

	# rotulos grandes (legiveis em 1920 px; fora do modo detalhe)
	if not OS.get_cmdline_user_args().has("--closeup"):
		_label(self, "QUADRA NW", Vector3(-27.0, 11.5, -26.0))
		_label(self, "QUADRA NE", Vector3(20.75, 12.0, -20.25))
		_label(self, "QUADRA SW", Vector3(-24.0, 8.0, 16.0))
		_label(self, "QUADRA SE ALTA", Vector3(24.0, 11.5, 14.0))
		_label(self, "CRUZAMENTO", Vector3(0.0, 10.0, -13.0))
		_label(self, "PONTE", Vector3(0.0, 7.0, 32.0))
		_label(self, "ESCADA", Vector3(8.5, 8.5, 10.0))
		_label(self, "MURO DE ARRIMO", Vector3(11.0, 5.2, 21.0))

	# luz/ambiente/camera (mesmo padrao das provas)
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
		cam.position = Vector3(-7.0, 7.5, 23.0)
		add_child(cam)
		cam.look_at(Vector3(8.0, 2.2, 10.0), Vector3.UP)
	else:
		cam.position = Vector3(-48.0, 36.0, 68.0)
		add_child(cam)
		cam.look_at(Vector3(4.0, 0.0, 4.0), Vector3.UP)
	cam.make_current()

	if OS.get_cmdline_user_args().has("--autocapture"):
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/maquette_proof"))
		var img: Image = get_viewport().get_texture().get_image()
		var fname: String = "maquette_closeup.png" if closeup else "maquette.png"
		var err: Error = img.save_png("res://temp_assets/maquette_proof/" + fname)
		print("[MAQ] captura err=", err, " size=", img.get_size(), " closeup=", closeup)
	if not fail.is_empty():
		push_error("[MAQ] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[MAQ] PASS")
	if OS.get_cmdline_user_args().has("--autocapture"):
		get_tree().quit(0)
