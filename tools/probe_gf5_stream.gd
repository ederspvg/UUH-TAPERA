extends SceneTree
## Prova do GF5Streamer (UPD-247): jogador falso na celula (31,84) do raio ->
## carrega vizinhas bakeadas; teleporte p/ piloto (11,50) -> descarrega o raio
## e carrega o piloto. Uso COM janela p/ o shot final; headless valida logs.
##   godot --path . -s res://tools/probe_gf5_stream.gd

var _player: Node3D = null
var _streamer: Node = null
var _cam: Camera3D = null
var _phase := 0
var _frames := 0
var _ok := true


func _initialize() -> void:
	_player = Node3D.new()
	_player.name = "FakePlayer"
	_player.position = Vector3(-925, 2, 1725)  # centro da celula (31,84)
	root.add_child(_player)
	var scr: GDScript = load("res://scenes/autoloads/GF5Streamer.gd") as GDScript
	_streamer = scr.new()
	root.add_child(_streamer)
	_streamer.call("setup", _player)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 1.3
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
	_cam.far = 800.0
	root.add_child(_cam)
	_cam.current = true


func _loaded() -> int:
	return int(_streamer.call("loaded_count"))


func _is(key: String) -> bool:
	return bool(_streamer.call("is_cell_loaded", key))


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)


func _process(_d: float) -> bool:
	_frames += 1
	if _phase == 0:
		if _loaded() >= 3 or _frames >= 2400:
			var exp3: bool = _is("31,83") and _is("31,84") and _is("31,85")
			print("[GF5STREAM] fase_raio loaded=", _loaded(), " cell=", _streamer.get("current_cell"), " vizinhas=", exp3)
			_ok = _ok and exp3 and _loaded() == 3
			_aim(Vector3(-925 + 58, 52, 1725 + 58), Vector3(-925, 0, 1725))
			_phase = 1
			_frames = 0
	elif _phase == 1:
		if _frames == 20:
			var img: Image = root.get_texture().get_image()
			if img != null:
				DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets/gf5"))
				img.save_png(ProjectSettings.globalize_path("res://temp_assets/gf5/stream_raio.png"))
				print("[GF5STREAM SHOT] temp_assets/gf5/stream_raio.png")
			_player.global_position = Vector3(-1925, 2, 25)  # piloto (11,50)
			_phase = 2
			_frames = 0
	elif _phase == 2:
		if (_is("11,50") and not _is("31,84")) or _frames >= 2400:
			print("[GF5STREAM] fase_piloto loaded=", _loaded(), " piloto=", _is("11,50"), " raio_livre=", not _is("31,84"))
			_ok = _ok and _is("11,50") and not _is("31,84") and _loaded() == 1
			_aim(Vector3(-1925 + 58, 52, 25 + 58), Vector3(-1925, 0, 25))
			_phase = 3
			_frames = 0
	elif _phase == 3:
		if _frames == 20:
			var img2: Image = root.get_texture().get_image()
			if img2 != null:
				img2.save_png(ProjectSettings.globalize_path("res://temp_assets/gf5/stream_piloto.png"))
				print("[GF5STREAM SHOT] temp_assets/gf5/stream_piloto.png")
			print("[GF5STREAM DONE] ", "PASS" if _ok else "FAIL")
			quit(0 if _ok else 1)
			return true
	return false
