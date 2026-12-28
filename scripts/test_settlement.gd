extends Node3D
## Prova 1R.3 do assentamento (terrain_settlement.gd): grafo sintetico com
## rua em aclive forte entre duas faces em platôs, grade acima do limite no
## catalogo, e uma aresta cruzando agua com urbano dos dois lados.
## Verifica: plataforma global por face (mediana), grade pos-suavizacao
## <= 0,20, muros onde |dh| > 0,45 (nenhum acima do schema 4 m), 1 ponte.
## Rode com -- --autocapture para salvar temp_assets/settlement_proof/settlement.png.

const KitBuilderScript := "res://scripts/kit_builder.gd"
const SettlementScript := "res://scripts/terrain_settlement.gd"


func _synthetic_data() -> Dictionary:
	return {
		"faces": [
			{"id": "F_oeste", "samples_y": [3.2, 3.6, 3.9, 3.4, 6.0]},
			{"id": "F_leste", "samples_y": [4.0, 4.4, 4.1, 4.8, 1.0]},
		],
		"nodes": {
			"N1": Vector3(0.0, 0.0, -24.0),
			"N2": Vector3(0.0, 6.0, 0.0),
			"N3": Vector3(0.0, 7.5, 24.0),
			"B1": Vector3(12.0, 7.5, 20.0),
			"B2": Vector3(36.0, 7.5, 20.0),
		},
		"edges": [
			{"id": "E1", "a": "N1", "b": "N2", "class_via": "Rua", "face_left": "F_oeste", "face_right": "F_leste", "urban_a": true, "urban_b": true},
			{"id": "E2", "a": "N2", "b": "N3", "class_via": "Rua", "face_left": "F_oeste", "face_right": "F_leste", "urban_a": true, "urban_b": true},
			{"id": "E3", "a": "B1", "b": "B2", "class_via": "Rua", "face_left": "", "face_right": "", "urban_a": true, "urban_b": true},
		],
		"water": [[Vector3(24.0, 0.0, 12.0), Vector3(24.0, 0.0, 28.0)]],
	}


func _ready() -> void:
	var fail: Array[String] = []
	var settle_script: GDScript = load(SettlementScript) as GDScript
	var builder_script: GDScript = load(KitBuilderScript) as GDScript
	if settle_script == null or not settle_script.can_instantiate() or builder_script == null or not builder_script.can_instantiate():
		push_error("[SETTLE] scripts nao carregaram — encerrando com erro.")
		get_tree().quit(1)
		return
	var settle: RefCounted = settle_script.new() as RefCounted
	var builder: RefCounted = builder_script.new() as RefCounted
	var data: Dictionary = _synthetic_data()
	var plan: Dictionary = settle.call("compute_settlement", data) as Dictionary
	var plan2: Dictionary = settle.call("compute_settlement", data) as Dictionary
	var metrics: Dictionary = plan.get("metrics", {}) as Dictionary
	var faces_h: Dictionary = plan.get("face_heights", {}) as Dictionary
	print("[SETTLE] faces=", faces_h)
	print("[SETTLE] nodes=", plan.get("node_heights", {}))
	print("[SETTLE] metrics=", metrics)
	print("[SETTLE] deterministico=", (plan.get("face_heights") == plan2.get("face_heights") and plan.get("node_heights") == plan2.get("node_heights")))
	if not bool(metrics.get("grade_ok", false)):
		fail.append("grade acima de 0,20 apos suavizacao")
	if int(metrics.get("bridge_count", 0)) != 1:
		fail.append("esperava 1 ponte")
	if int(metrics.get("wall_count", 0)) < 4:
		fail.append("esperava muros de arrimo dos dois lados")
	if int(metrics.get("walls_over_schema", 0)) != 0:
		fail.append("muro acima do schema (4 m)")
	if plan.get("face_heights") != plan2.get("face_heights") or plan.get("node_heights") != plan2.get("node_heights"):
		fail.append("plano nao deterministico")

	# plataformas das faces (altura global da face)
	var plat_specs: Array = [
		["F_oeste", Vector3(-14.5, 0.0, 0.0)],
		["F_leste", Vector3(14.5, 0.0, 0.0)],
	]
	for spec: Array in plat_specs:
		var fh: float = float(faces_h.get(str(spec[0]), 1.0))
		var plat: Node3D = builder.call("build_piece", "plataforma_quadra", "", {"size_m": [16.0, 48.0], "height_m": fh}) as Node3D
		plat.position = spec[1] as Vector3
		add_child(plat)
		_add_label(plat, str(spec[0]) + " h=" + str(snappedf(fh, 0.01)), 5.2)

	# pecas de rua (ou ponte) e muros a partir do plano
	for pv: Variant in plan.get("pieces", []):
		var p: Dictionary = pv as Dictionary
		if str(p.get("edge_id", "")) == "E3":
			continue # aresta da ponte: montada como ponte_simples abaixo
		var piece: Node3D = builder.call("build_piece", "rua_reta", str(p.get("class_via", "Rua")), {"length_m": float(p.get("length_m", 4.0)), "z0": float(p.get("z0", 0.0)), "z1": float(p.get("z1", 0.0)), "uv_offset_m": float(p.get("uv_offset_m", 0.0)), "cap_start_m": float(p.get("cap_start_m", 0.35)), "cap_end_m": float(p.get("cap_end_m", 0.35))}) as Node3D
		var c: Vector3 = p.get("center", Vector3.ZERO) as Vector3
		piece.position = Vector3(c.x, 0.0, c.z)
		piece.rotation.y = float(p.get("yaw", 0.0))
		piece.name = "peca_" + str(p.get("edge_id", "")) + "_" + str(p.get("index", 0))
		add_child(piece)
	for wv: Variant in plan.get("walls", []):
		var w: Dictionary = wv as Dictionary
		var wall: Node3D = builder.call("build_piece", "muro_arrimo", "", {"length_m": float(w.get("length_m", 4.0)), "height_m": float(w.get("height_m", 1.0)), "z0": float(w.get("base_y", 0.0))}) as Node3D
		var wc: Vector3 = w.get("center", Vector3.ZERO) as Vector3
		wall.position = Vector3(wc.x, 0.0, wc.z)
		wall.rotation.y = float(w.get("yaw", 0.0))
		wall.name = "muro_" + str(w.get("edge_id", "")) + "_" + str(w.get("piece_index", 0)) + "_" + str(w.get("side", ""))
		add_child(wall)
	for bv: Variant in plan.get("bridges", []):
		var b: Dictionary = bv as Dictionary
		var bridge: Node3D = builder.call("build_piece", "ponte_simples", "Rua", {"length_m": float(b.get("length_m", 24.0)), "altura_deck_m": float(b.get("deck_y", 8.0))}) as Node3D
		var bc: Vector3 = b.get("center", Vector3.ZERO) as Vector3
		bridge.position = Vector3(bc.x, 0.0, bc.z)
		bridge.rotation.y = float(b.get("yaw", 0.0))
		bridge.name = "ponte_" + str(b.get("edge_id", ""))
		add_child(bridge)
		_add_label(bridge, "ponte deck_y=" + str(snappedf(float(b.get("deck_y", 0.0)), 0.01)), 10.5)

	# agua sob a ponte (faixa de prova) + chao
	var water_mi := MeshInstance3D.new()
	var wbox := BoxMesh.new()
	wbox.size = Vector3(7.0, 0.3, 22.0)
	water_mi.mesh = wbox
	water_mi.position = Vector3(24.0, 6.9, 20.0)
	var wmat := StandardMaterial3D.new()
	wmat.albedo_color = Color(0.10, 0.35, 0.55)
	wmat.roughness = 0.25
	water_mi.material_override = wmat
	add_child(water_mi)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(100.0, 80.0)
	ground.mesh = plane
	ground.position = Vector3(4.0, -0.45, 0.0)
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color(0.10, 0.12, 0.15)
	gmat.roughness = 1.0
	ground.material_override = gmat
	add_child(ground)

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.88, 0.72)
	sun.light_energy = 1.05
	sun.rotation_degrees = Vector3(-38.0, -18.0, 0.0)
	sun.shadow_enabled = true
	add_child(sun)
	var fill: DirectionalLight3D = DirectionalLight3D.new()
	fill.light_color = Color(0.45, 0.65, 0.95)
	fill.light_energy = 0.45
	fill.rotation_degrees = Vector3(-18.0, 135.0, 0.0)
	add_child(fill)
	var we: WorldEnvironment = WorldEnvironment.new()
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.043, 0.059, 0.078)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.30, 0.36, 0.46)
	env.ambient_light_energy = 0.45
	we.environment = env
	add_child(we)

	var cam: Camera3D = Camera3D.new()
	cam.fov = 45.0
	cam.position = Vector3(36.0, 30.0, -42.0)
	add_child(cam)
	cam.look_at(Vector3(4.0, 2.0, 2.0), Vector3.UP)
	cam.make_current()

	if OS.get_cmdline_user_args().has("--autocapture"):
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/settlement_proof"))
		var img: Image = get_viewport().get_texture().get_image()
		var err: Error = img.save_png("res://temp_assets/settlement_proof/settlement.png")
		print("[SETTLE] captura err=", err, " size=", img.get_size())
	if not fail.is_empty():
		push_error("[SETTLE] FALHOU: " + "; ".join(fail))
		get_tree().quit(1)
		return
	print("[SETTLE] PASS")
	if OS.get_cmdline_user_args().has("--autocapture"):
		get_tree().quit(0)


func _add_label(parent: Node, text: String, y: float) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 96
	label.pixel_size = 0.008
	label.modulate = Color(0.95, 0.85, 0.55)
	label.position = Vector3(0.0, y, 0.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)
