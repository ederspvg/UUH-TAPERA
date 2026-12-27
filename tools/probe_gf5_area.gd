extends SceneTree
## Probe de AREA GF5 (UPD-252): carrega as cenas de celula de um retangulo e
## captura vista ampla (obliqua + topo) p/ mostrar curvas de rua entre lotes.
## Uso COM janela:
##   godot --path . -s res://tools/probe_gf5_area.gd -- --cells=29,50;31,52
## Salva temp_assets/gf5/area_<tag>_0N_*.png (tag = celula central).

var _cam: Camera3D = null
var _phase := 0
var _waited := 0
var _center := Vector3.ZERO
var _tag := "area"
var _loaded := 0


func _initialize() -> void:
	var x0 := 29
	var y0 := 50
	var x1 := 31
	var y1 := 52
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--cells="):
			var parts: PackedStringArray = arg.trim_prefix("--cells=").split(";")
			var a: PackedStringArray = parts[0].split(",")
			var b: PackedStringArray = parts[1].split(",")
			x0 = int(a[0])
			y0 = int(a[1])
			x1 = int(b[0])
			y1 = int(b[1])
	var ccx: float = ((float(x0) + float(x1) + 1.0) * 0.5) * 50.0 - 2500.0
	var ccy: float = ((float(y0) + float(y1) + 1.0) * 0.5) * 50.0 - 2500.0
	_center = Vector3(ccx, 0, ccy)
	_tag = "%02d_%02d" % [(x0 + x1) / 2, (y0 + y1) / 2]
	for cx in range(x0, x1 + 1):
		for cy in range(y0, y1 + 1):
			var path := "res://scenes/gf5/cell_%02d_%02d.tscn" % [cx, cy]
			if not ResourceLoader.exists(path):
				print("[PROBE AREA] sem cena: ", path)
				continue
			var packed := load(path) as PackedScene
			if packed == null:
				printerr("[PROBE AREA FAIL] nao carregou: ", path)
				quit(1)
				return
			root.add_child(packed.instantiate())
			_loaded += 1
	print("[PROBE AREA] celulas carregadas=", _loaded, " centro=", _center)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_energy = 1.35
	root.add_child(sun)
	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.62, 0.68, 0.78)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.78, 0.85)
	env.ambient_light_energy = 0.55
	we.environment = env
	root.add_child(we)
	_cam = Camera3D.new()
	_cam.fov = 50.0
	_cam.far = 2000.0
	root.add_child(_cam)
	_cam.current = true


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)
	print("[PROBE AREA AIM] pos=", pos, " tgt=", tgt, " cam_global=", _cam.global_position)


func _shot(rel: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[PROBE AREA SHOT] ", rel)


func _process(_d: float) -> bool:
	_waited += 1
	var nomes := ["01_obliqua_ampla.png", "02_topo_amplo.png"]
	if _phase >= 2:
		print("[PROBE AREA DONE]")
		quit(0)
		return true
	if _waited == 2:
		match _phase:
			0:
				_aim(_center + Vector3(95, 130, 150), _center)
			1:
				_aim(_center + Vector3(0.2, 260, 0.2), _center)
	if _waited >= 40:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/gf5"))
		_shot("temp_assets/gf5/area_%s_%s" % [_tag, nomes[_phase]])
		_phase += 1
		_waited = 0
	return false
