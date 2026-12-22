extends SceneTree
## Bake offline das cenas de celula da planta (UPD-085) — NAO usar em runtime.
## Uso: godot --headless --path . -s res://tools/bake_city_cells.gd
## Le data/cityplan/index.json + celulas e emite scenes/city/cell_XX_YY.tscn
## (massing de lotes por uso + ruas como faixas) na janela ao redor da Rodoviaria.

const CELL_M: float = 50.0
const WORLD_HALF: float = 2500.0
const CX_MIN: int = 8
const CX_MAX: int = 17
const CY_MIN: int = 48
const CY_MAX: int = 58
const OUT_DIR: String = "res://scenes/city"

var _mats: Dictionary = {}


func _mat(name: String, col: Color) -> StandardMaterial3D:
	if _mats.has(name):
		return _mats[name] as StandardMaterial3D
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.85
	_mats[name] = m
	return m


func _own(node: Node, root: Node) -> void:
	for c: Node in node.get_children():
		c.owner = root
		_own(c, root)


func _box(parent: Node, bname: String, size: Vector3, pos: Vector3, rot_y: float, mat: Material) -> MeshInstance3D:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = bname
	var bm: BoxMesh = BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	mi.rotation.y = rot_y
	mi.material_override = mat
	parent.add_child(mi)
	return mi


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var idx_path: String = "res://data/cityplan/index.json"
	if not FileAccess.file_exists(idx_path):
		printerr("[BAKE FAIL] index ausente: ", idx_path)
		quit(1)
		return
	var idx: Dictionary = JSON.parse_string(FileAccess.open(idx_path, FileAccess.READ).get_as_text()) as Dictionary
	var cells: Dictionary = idx.get("celulas", {}) as Dictionary
	var uso_cor: Dictionary = {
		"residencial": Color(0.45, 0.38, 0.34), "comercial": Color(0.30, 0.38, 0.45),
		"hospedagem": Color(0.42, 0.34, 0.40), "transporte": Color(0.35, 0.35, 0.38),
		"civico": Color(0.55, 0.50, 0.42)}
	var uso_h: Dictionary = {"residencial": 6.0, "comercial": 9.0, "hospedagem": 12.0, "transporte": 8.0, "civico": 10.0}
	var baked: int = 0
	var total_lots: int = 0
	for cx: int in range(CX_MIN, CX_MAX + 1):
		for cy: int in range(CY_MIN, CY_MAX + 1):
			var key: String = "%d,%d" % [cx, cy]
			if not cells.has(key):
				continue
			var rel: String = String((cells[key] as Dictionary).get("arquivo", ""))
			var cell_path: String = "res://data/cityplan/" + rel
			if not FileAccess.file_exists(cell_path):
				continue
			var data: Dictionary = JSON.parse_string(FileAccess.open(cell_path, FileAccess.READ).get_as_text()) as Dictionary
			var ccx: float = (float(cx) + 0.5) * CELL_M
			var ccz: float = (float(cy) + 0.5) * CELL_M
			var root: Node3D = Node3D.new()
			root.name = "Cell_%02d_%02d" % [cx, cy]
			root.position = Vector3(ccx - WORLD_HALF, 0.0, ccz - WORLD_HALF)
			# Ruas: faixas ao nivel do solo
			var ruas: Array = data.get("ruas", []) as Array
			for ri: int in range(ruas.size()):
				var st: Dictionary = ruas[ri] as Dictionary
				var pts: Array = st.get("pts", []) as Array
				if pts.size() < 2:
					continue
				var a: Array = pts[0] as Array
				var b: Array = pts[1] as Array
				var dx: float = float(b[0]) - float(a[0])
				var dz: float = float(b[1]) - float(a[1])
				var ln: float = sqrt(dx * dx + dz * dz)
				if ln < 0.5:
					continue
				var classe: String = String(st.get("classe", "asfalto_gasto"))
				var mat: Material = _mat(classe, Color(0.16, 0.17, 0.19) if classe == "asfalto_novo" else Color(0.28, 0.28, 0.30))
				var mid := Vector3((float(a[0]) + float(b[0])) * 0.5 - ccx, 0.04, (float(a[1]) + float(b[1])) * 0.5 - ccz)
				_box(root, "Rua_%d" % ri, Vector3(ln + 0.6, 0.08, float(st.get("largura", 8.0))), mid, -atan2(dz, dx), mat)
			# Lotes: massing por uso (altura deterministica do id)
			var lotes: Array = data.get("lotes", []) as Array
			for li: int in range(lotes.size()):
				var lot: Dictionary = lotes[li] as Dictionary
				var poly: Array = lot.get("poligono", []) as Array
				if poly.is_empty():
					continue
				var minx: float = 1e9
				var maxx: float = -1e9
				var minz: float = 1e9
				var maxz: float = -1e9
				for p_v: Variant in poly:
					var p: Array = p_v as Array
					minx = minf(minx, float(p[0]))
					maxx = maxf(maxx, float(p[0]))
					minz = minf(minz, float(p[1]))
					maxz = maxf(maxz, float(p[1]))
				var uso: String = String(lot.get("uso", "residencial"))
				var h: float = float(uso_h.get(uso, 6.0)) + float(int(lot.get("id", 0)) * 37 % 4)
				var col: Color = uso_cor.get(uso, Color(0.4, 0.4, 0.4)) as Color
				var pos := Vector3((minx + maxx) * 0.5 - ccx, h * 0.5, (minz + maxz) * 0.5 - ccz)
				_box(root, "Lote_%d" % int(lot.get("id", li)), Vector3(maxx - minx, h, maxz - minz), pos, 0.0, _mat("uso_" + uso, col))
				total_lots += 1
			_own(root, root)
			var ps: PackedScene = PackedScene.new()
			if ps.pack(root) != OK:
				printerr("[BAKE FAIL] pack ", key)
				continue
			var out_path: String = OUT_DIR + "/cell_%02d_%02d.tscn" % [cx, cy]
			if ResourceSaver.save(ps, out_path) != OK:
				printerr("[BAKE FAIL] save ", out_path)
				continue
			baked += 1
			root.free()
	print("[BAKE OK] celulas_bakeadas=", baked, " lotes=", total_lots)
	quit(0)
