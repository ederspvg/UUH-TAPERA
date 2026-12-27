extends SceneTree
## Bake da cena de UMA celula GF5 (UPD-242) — NAO usar em runtime.
## Uso: godot --headless --path . -s res://tools/bake_gf5_cell.gd -- --cell=11,50
## Le data/gf5/cell_<cx>_<cy>/manifesto.json e emite
## scenes/gf5/cell_<cx>_<cy>.tscn com os GLBs dos lotes instanciados na
## posicao/yaw do manifesto (raiz na origem do mundo; instancias absolutas).

const WORLD_HALF := 2500.0
var _mat_asfalto: StandardMaterial3D = null
var _mat_calcada: StandardMaterial3D = null
var _mat_tracejado: StandardMaterial3D = null


func _tex_mat(albedo: String, normal: String, rough: String, tint: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = tint
	m.roughness = 0.95
	m.texture_repeat = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var at: Texture2D = load(albedo) as Texture2D
	if at != null:
		m.albedo_texture = at
	if normal != "" and ResourceLoader.exists(normal):
		m.normal_texture = load(normal) as Texture2D
	if rough != "" and ResourceLoader.exists(rough):
		m.roughness_texture = load(rough) as Texture2D
	return m


func _build_streets(root: Node3D, cx: int, cy: int) -> void:
	# UPD-249: texturas reais em metros (tile asfalto 3,0 m / calcada 2,5 m).
	_mat_asfalto = _tex_mat("res://assets/textures/asphalt_pack_city_albedo.png", "res://assets/textures/asphalt_pack_city_normal.png", "res://assets/textures/asphalt_pack_city_roughness.png", Color(0.92, 0.92, 0.94))
	_mat_calcada = _tex_mat("res://assets/textures/sidewalk_pack_city_albedo.png", "res://assets/textures/sidewalk_pack_city_normal.png", "res://assets/textures/sidewalk_pack_city_roughness.png", Color(0.82, 0.80, 0.75))
	_mat_tracejado = StandardMaterial3D.new()
	_mat_tracejado.albedo_color = Color(0.85, 0.80, 0.55)
	_mat_tracejado.roughness = 0.9
	_mat_tracejado.cull_mode = BaseMaterial3D.CULL_DISABLED
	# UPD-250: superficie recortada pelos lotes (tools/gen_gf5_ruas.py) —
	# triangulos em coords. da cidade; nunca invade lote por construcao.
	var ruas_path := "res://data/gf5/cell_%02d_%02d/ruas.json" % [cx, cy]
	if not FileAccess.file_exists(ruas_path):
		printerr("[GF5 BAKE AVISO] ruas.json ausente (rode gen_gf5_ruas.py): ", ruas_path)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(ruas_path, FileAccess.READ).get_as_text())
	if not parsed is Dictionary:
		printerr("[GF5 BAKE AVISO] ruas.json invalido, sem ruas")
		return
	var holder := Node3D.new()
	holder.name = "Ruas"
	root.add_child(holder)
	holder.owner = root
	var y_jitter: float = float((cx + cy) % 3) * 0.004  # evita coplanar entre celulas vizinhas
	var tipos: Array = [
		["asfalto", _mat_asfalto, 0.04 + y_jitter, 3.0],
		["calcada", _mat_calcada, 0.12 + y_jitter, 2.5],
		["tracejado", _mat_tracejado, 0.048 + y_jitter, 1.0],
	]
	for td in tipos:
		var tris: Array = (parsed as Dictionary).get(td[0], [])
		if tris.is_empty():
			continue
		var y: float = td[2]
		var tile: float = td[3]
		var verts := PackedVector3Array()
		var norms := PackedVector3Array()
		var uvs := PackedVector2Array()
		for tri_v: Variant in tris:
			for p_v: Variant in tri_v:
				var p: Array = p_v as Array
				var px: float = float(p[0])
				var py: float = float(p[1])
				verts.append(Vector3(px - WORLD_HALF, y, py - WORLD_HALF))
				norms.append(Vector3(0, 1, 0))
				uvs.append(Vector2(px / tile, py / tile))
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = norms
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = String(td[0]).capitalize()
		mi.mesh = am
		mi.material_override = td[1]
		holder.add_child(mi)
		mi.owner = root
		print("[GF5 BAKE] ruas ", td[0], " tris=", tris.size())


func _initialize() -> void:
	var cx := 11
	var cy := 50
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--cell="):
			var p: PackedStringArray = arg.trim_prefix("--cell=").split(",")
			cx = int(p[0])
			cy = int(p[1])
	var base := "res://data/gf5/cell_%02d_%02d" % [cx, cy]
	var man_path := base + "/manifesto.json"
	var man: Dictionary = {}
	if not FileAccess.file_exists(man_path):
		printerr("[GF5 BAKE AVISO] manifesto ausente (celula so com ruas): ", man_path)
	else:
		man = JSON.parse_string(FileAccess.open(man_path, FileAccess.READ).get_as_text()) as Dictionary
	var root := Node3D.new()
	root.name = "GF5Cell_%02d_%02d" % [cx, cy]
	# Chao de teste da celula (terreno/ruas reais entram na camada GF5 completa)
	var ground := MeshInstance3D.new()
	ground.name = "GroundTest"
	var bm := BoxMesh.new()
	bm.size = Vector3(50.0, 0.1, 50.0)
	ground.mesh = bm
	var ccx: float = (float(cx) + 0.5) * 50.0 - WORLD_HALF
	var ccz: float = (float(cy) + 0.5) * 50.0 - WORLD_HALF
	ground.position = Vector3(ccx, -0.06, ccz)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.85, 0.88, 0.82)
	gm.roughness = 0.95
	gm.texture_repeat = true
	gm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	gm.uv1_scale = Vector3(10.0, 10.0, 1.0)
	var grass_at: Texture2D = load("res://assets/textures/grass_pack_city_albedo.png") as Texture2D
	if grass_at != null:
		gm.albedo_texture = grass_at
	var grass_nt: Texture2D = load("res://assets/textures/grass_pack_city_normal.png") as Texture2D
	if grass_nt != null:
		gm.normal_texture = grass_nt
		gm.normal_enabled = true
	ground.material_override = gm
	root.add_child(ground)
	ground.owner = root
	var lotes: Array = man.get("lotes", [])
	for item_v: Variant in lotes:
		var item: Dictionary = item_v as Dictionary
		var glb_path: String = base + "/" + String(item.get("glb", ""))
		var packed := load(glb_path) as PackedScene
		if packed == null:
			printerr("[GF5 BAKE FAIL] GLB nao carregou: ", glb_path)
			quit(1)
			return
		var holder := Node3D.new()
		holder.name = "Lote_%d" % int(item.get("lote_id", 0))
		var w: Array = item.get("mundo_godot", [0, 0, 0])
		holder.position = Vector3(float(w[0]), float(w[1]), float(w[2]))
		holder.rotation.y = deg_to_rad(float(item.get("yaw_deg_formula", 0.0)))
		root.add_child(holder)
		holder.owner = root
		var inst: Node = packed.instantiate()
		holder.add_child(inst)
		inst.owner = root  # so a raiz da instancia; filhos seguem da cena GLB (sem embutir)
	_build_streets(root, cx, cy)
	var packed_scene := PackedScene.new()
	var err: int = packed_scene.pack(root)
	if err != OK:
		printerr("[GF5 BAKE FAIL] pack err=", err)
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/gf5"))
	var out_path := "res://scenes/gf5/cell_%02d_%02d.tscn" % [cx, cy]
	var serr: int = ResourceSaver.save(packed_scene, out_path)
	if serr != OK:
		printerr("[GF5 BAKE FAIL] save err=", serr)
		quit(1)
		return
	print("[GF5 BAKE OK] ", out_path, " lotes=", lotes.size())
	quit(0)
