extends Node3D
## Prova 1R.2 do kit_builder: pecas isoladas por familia em grade + prints.
## Rode com -- --autocapture para salvar temp_assets/kit_proof/pieces_grid.png e sair.

const KitBuilderScript := "res://scripts/kit_builder.gd"


func _ready() -> void:
	var builder_script: GDScript = load(KitBuilderScript) as GDScript
	if builder_script == null or not builder_script.can_instantiate():
		push_error("[KIT] kit_builder.gd nao carregou (parse error?) — encerrando com erro em vez de travar.")
		get_tree().quit(1)
		return
	var builder: RefCounted = builder_script.new() as RefCounted
	var placed: Array = [
		["rua_reta", "Avenida", {"length_m": 8.0}, Vector3(-24.0, 0.0, -16.0), 0.0, 3.0],
		["rua_curva", "Rua", {"radius_m": 15.0, "angle_deg": 60.0}, Vector3(-8.0, 0.0, -18.0), 0.6, 3.0],
		["rua_juncao", "", {"arm_classes": ["Avenida", "Rua", "Travessa"]}, Vector3(9.0, 0.0, -16.0), 0.0, 3.0],
		["rua_canto", "Avenida", {}, Vector3(20.0, 0.0, -16.0), 0.0, 2.6],
		["ponte_simples", "Rua", {"length_m": 24.0, "altura_deck_m": 5.0}, Vector3(0.0, 0.0, 12.0), PI * 0.5, 8.0],
		["muro_arrimo", "", {"length_m": 10.0, "height_m": 1.8}, Vector3(20.0, 0.0, 12.0), PI * 0.5, 3.4],
		["plataforma_quadra", "", {"size_m": [14.0, 10.0], "height_m": 1.2}, Vector3(-20.0, 0.0, 12.0), 0.0, 3.0],
	]
	for entry: Array in placed:
		var piece: Node3D = builder.call("build_piece", entry[0], entry[1], entry[2]) as Node3D
		if piece == null:
			print("[KIT] FALHA ao montar ", entry[0])
			continue
		piece.position = entry[3] as Vector3
		piece.rotation.y = float(entry[4])
		add_child(piece)
		var tris: int = _tri_count(piece)
		var shapes: int = _shape_count(piece)
		print("[KIT] ", entry[0], " tris=", tris, " colisao_shapes=", shapes)
		_add_label(piece, str(entry[0]) + "\n" + str(tris) + " tris", float(entry[5]))

	var note := Label3D.new()
	note.text = "escada_externa\n(referencia GF1b — 1R.5)"
	note.font_size = 96
	note.pixel_size = 0.01
	note.modulate = Color(0.85, 0.85, 0.9)
	note.position = Vector3(20.0, 2.2, 18.0)
	note.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(note)

	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(95.0, 65.0)
	ground.mesh = plane
	ground.position = Vector3(0.0, -0.35, 2.0)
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
	cam.position = Vector3(28.0, 25.0, 34.0)
	add_child(cam)
	cam.look_at(Vector3(0.0, 0.0, 0.0), Vector3.UP)
	cam.make_current()

	if OS.get_cmdline_user_args().has("--autocapture"):
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/kit_proof"))
		var img: Image = get_viewport().get_texture().get_image()
		var err: Error = img.save_png("res://temp_assets/kit_proof/pieces_grid.png")
		print("[KIT] captura err=", err, " size=", img.get_size())
		get_tree().quit(0)


func _add_label(piece: Node3D, text: String, y: float) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 96
	label.pixel_size = 0.008
	label.modulate = Color(0.95, 0.85, 0.55)
	label.position = Vector3(0.0, y, 0.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	piece.add_child(label)


func _tri_count(root: Node) -> int:
	var total: int = 0
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c: Node in n.get_children():
			stack.append(c)
		if n is MeshInstance3D:
			var mi: MeshInstance3D = n as MeshInstance3D
			if mi.mesh == null:
				continue
			for s: int in range(mi.mesh.get_surface_count()):
				var arrays: Array = mi.mesh.surface_get_arrays(s)
				var idx_var: Variant = arrays[Mesh.ARRAY_INDEX]
				var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array
				if idx_var is PackedInt32Array and (idx_var as PackedInt32Array).size() > 0:
					total += (idx_var as PackedInt32Array).size() / 3
				else:
					total += verts.size() / 3
	return total


func _shape_count(root: Node) -> int:
	var total: int = 0
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c: Node in n.get_children():
			stack.append(c)
		if n is CollisionShape3D:
			total += 1
	return total
