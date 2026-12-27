extends SceneTree
## Bake da cena de UMA celula GF5 (UPD-242) — NAO usar em runtime.
## Uso: godot --headless --path . -s res://tools/bake_gf5_cell.gd -- --cell=11,50
## Le data/gf5/cell_<cx>_<cy>/manifesto.json e emite
## scenes/gf5/cell_<cx>_<cy>.tscn com os GLBs dos lotes instanciados na
## posicao/yaw do manifesto (raiz na origem do mundo; instancias absolutas).

const WORLD_HALF := 2500.0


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
	if not FileAccess.file_exists(man_path):
		printerr("[GF5 BAKE FAIL] manifesto ausente: ", man_path)
		quit(1)
		return
	var man: Dictionary = JSON.parse_string(FileAccess.open(man_path, FileAccess.READ).get_as_text()) as Dictionary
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
	gm.albedo_color = Color(0.42, 0.46, 0.36)
	gm.roughness = 0.95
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
