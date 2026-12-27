extends SceneTree
## Bake da cena de UMA celula GF5 (UPD-242) — NAO usar em runtime.
## Uso: godot --headless --path . -s res://tools/bake_gf5_cell.gd -- --cell=11,50
## Le data/gf5/cell_<cx>_<cy>/manifesto.json e emite
## scenes/gf5/cell_<cx>_<cy>.tscn com os GLBs dos lotes instanciados na
## posicao/yaw do manifesto (raiz na origem do mundo; instancias absolutas).

const WORLD_HALF := 2500.0
const CANON_PATH := "res://GDD-UUH-TAPERA/mapa-level-design-tapera.json"

var _mat_asfalto: StandardMaterial3D = null
var _mat_calcada: StandardMaterial3D = null


func _clip_seg(p0: Vector2, p1: Vector2, rect: Rect2) -> Array:
	# Liang-Barsky: corta o segmento no retangulo da celula (coords. da cidade).
	var d: Vector2 = p1 - p0
	var t0 := 0.0
	var t1 := 1.0
	var checks: Array = [[-d.x, p0.x - rect.position.x], [d.x, rect.end.x - p0.x], [-d.y, p0.y - rect.position.y], [d.y, rect.end.y - p0.y]]
	for c in checks:
		var p: float = c[0]
		var q: float = c[1]
		if abs(p) < 1e-9:
			if q < 0.0:
				return []
		else:
			var r: float = q / p
			if p < 0.0:
				t0 = max(t0, r)
			else:
				t1 = min(t1, r)
			if t0 > t1:
				return []
	return [p0 + d * t0, p0 + d * t1]


func _ribbon(parent: Node3D, root: Node, a: Vector2, b: Vector2, width: float, y: float, thick: float, mat: Material, nm: String) -> void:
	var mid: Vector2 = (a + b) * 0.5
	var dir: Vector2 = b - a
	var length: float = dir.length()
	if length < 0.05:
		return
	var mi := MeshInstance3D.new()
	mi.name = nm
	var bm := BoxMesh.new()
	bm.size = Vector3(length, thick, width)
	mi.mesh = bm
	mi.material_override = mat
	mi.position = Vector3(mid.x - WORLD_HALF, y, mid.y - WORLD_HALF)
	mi.rotation.y = -atan2(dir.y, dir.x)
	parent.add_child(mi)
	mi.owner = root


func _build_streets(root: Node3D, cx: int, cy: int) -> void:
	_mat_asfalto = StandardMaterial3D.new()
	_mat_asfalto.albedo_color = Color(0.23, 0.23, 0.25)
	_mat_asfalto.roughness = 0.95
	_mat_calcada = StandardMaterial3D.new()
	_mat_calcada.albedo_color = Color(0.60, 0.58, 0.53)
	_mat_calcada.roughness = 0.9
	if not FileAccess.file_exists(CANON_PATH):
		printerr("[GF5 BAKE AVISO] canonico ausente, sem ruas: ", CANON_PATH)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(CANON_PATH, FileAccess.READ).get_as_text())
	if not parsed is Dictionary:
		printerr("[GF5 BAKE AVISO] canonico invalido, sem ruas")
		return
	var ruas: Array = (parsed as Dictionary).get("malha_urbana_citygen", {}).get("ruas", [])
	var rect := Rect2(cx * 50.0, cy * 50.0, 62.0, 62.0)  # +6 m de respiro nas bordas
	rect.position -= Vector2(6, 6)
	var holder := Node3D.new()
	holder.name = "Ruas"
	root.add_child(holder)
	holder.owner = root
	var y_jitter: float = float((cx + cy) % 3) * 0.004  # evita coplanar entre celulas vizinhas
	var n_seg := 0
	for rua_v: Variant in ruas:
		var rua: Dictionary = rua_v as Dictionary
		var nome: String = String(rua.get("nome", ""))
		var larg: float = 9.0
		if nome.begins_with("Avenida") or nome.begins_with("Av."):
			larg = 14.0
		elif nome.begins_with("Estrada"):
			larg = 10.0
		for tr_v: Variant in rua.get("trechos", []):
			var tr: Array = tr_v as Array
			if tr.size() < 2:
				continue
			var p0cat: Array = tr[0] as Array
			var p1cat: Array = tr[1] as Array
			var seg: Array = _clip_seg(Vector2(float(p0cat[0]), float(p0cat[1])), Vector2(float(p1cat[0]), float(p1cat[1])), rect)
			if seg.size() < 2:
				continue
			var a: Vector2 = seg[0]
			var b: Vector2 = seg[1]
			var dirn: Vector2 = (b - a).normalized()
			var perp: Vector2 = Vector2(-dirn.y, dirn.x)
			# calcadas dos dois lados (faixas de 2 m encostadas no asfalto)
			_ribbon(holder, root, a + perp * (larg / 2.0 + 1.0), b + perp * (larg / 2.0 + 1.0), 2.0, 0.06 + y_jitter, 0.12, _mat_calcada, "Calcada")
			_ribbon(holder, root, a - perp * (larg / 2.0 + 1.0), b - perp * (larg / 2.0 + 1.0), 2.0, 0.06 + y_jitter, 0.12, _mat_calcada, "Calcada")
			_ribbon(holder, root, a, b, larg, 0.02 + y_jitter, 0.04, _mat_asfalto, "Asfalto")
			n_seg += 1
	print("[GF5 BAKE] ruas trechos na celula=", n_seg)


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
