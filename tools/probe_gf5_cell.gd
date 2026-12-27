extends SceneTree
## Probe visual da celula GF5 (UPD-242). Uso COM janela:
##   godot --path . -s res://tools/probe_gf5_cell.gd -- --cell=11,50
## Salva gf5_cell_<cx>_<cy>_0N_*.png em temp_assets/gf5/
## Vistas: 01 obliqua alta, 02 topo (conferir frentes p/ rua), 03 nivel da rua.

var _scene: Node = null
var _cam: Camera3D = null
var _phase := 0
var _waited := 0
var _cx := 11
var _cy := 50
var _center := Vector3.ZERO


func _initialize() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--cell="):
			var p: PackedStringArray = arg.trim_prefix("--cell=").split(",")
			_cx = int(p[0])
			_cy = int(p[1])
	_center = Vector3((float(_cx) + 0.5) * 50.0 - 2500.0, 0.0, (float(_cy) + 0.5) * 50.0 - 2500.0)
	var scene_path := "res://scenes/gf5/cell_%02d_%02d.tscn" % [_cx, _cy]
	var packed := load(scene_path) as PackedScene
	if packed == null:
		printerr("[PROBE GF5 FAIL] cena nao carregou: ", scene_path)
		quit(1)
		return
	_scene = packed.instantiate()
	root.add_child(_scene)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, -35.0, 0.0)
	sun.light_energy = 1.3
	root.add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.62, 0.68, 0.78)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.78, 0.85)
	env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new()
	we.environment = env
	root.add_child(we)
	_cam = Camera3D.new()
	_cam.name = "ProbeCameraGF5"
	_cam.fov = 50.0
	_cam.far = 800.0
	root.add_child(_cam)
	_cam.current = true


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)


func _shot(rel: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[PROBE GF5 SHOT] ", rel)


func _process(_d: float) -> bool:
	_waited += 1
	var nomes := ["01_obliqua.png", "02_topo.png", "03_rua.png"]
	if _phase >= 3:
		print("[PROBE GF5 DONE]")
		quit(0)
		return true
	if _waited == 1:
		match _phase:
			0:
				_aim(_center + Vector3(58, 52, 58), _center)
			1:
				_aim(_center + Vector3(0.1, 130, 0.1), _center)
			2:
				_aim(_center + Vector3(18, 3.0, 42), _center + Vector3(0, 2.5, 0))
	if _waited >= 16:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/gf5"))
		_shot("temp_assets/gf5/cell_%02d_%02d_%s" % [_cx, _cy, nomes[_phase]])
		_phase += 1
		_waited = 0
	return false
