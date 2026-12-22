extends Node3D
## Cena de teste do CityStreamer (UPD-085): chao plano de teste + Player na Rodoviaria,
## streamer carrega as celulas do artefato ao redor; no meio, teleporte de 3 celulas p/ leste.
## Rodar SEM --headless p/ prints; headless valida contagens por log.

var _player: Node3D = null
var _streamer: Node = null
var _phase: int = 0
var _frames: int = 0


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets"))
	# Chao plano de teste (5000x5000, topo em y=0) — terreno real por regioes e passo futuro
	var ground_body: StaticBody3D = StaticBody3D.new()
	ground_body.name = "TestGround"
	var gcol: CollisionShape3D = CollisionShape3D.new()
	var gbox: BoxShape3D = BoxShape3D.new()
	gbox.size = Vector3(5000, 1, 5000)
	gcol.shape = gbox
	gcol.position = Vector3(0, -0.5, 0)
	ground_body.add_child(gcol)
	var gvis: MeshInstance3D = MeshInstance3D.new()
	var gmesh: BoxMesh = BoxMesh.new()
	gmesh.size = Vector3(5000, 0.1, 5000)
	gvis.mesh = gmesh
	gvis.position = Vector3(0, -0.06, 0)
	var gmat: StandardMaterial3D = StandardMaterial3D.new()
	gmat.albedo_color = Color(0.16, 0.22, 0.14)
	gvis.material_override = gmat
	ground_body.add_child(gvis)
	add_child(ground_body)

	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, -35, 0)
	sun.light_energy = 1.6
	sun.shadow_enabled = true
	add_child(sun)

	var we: WorldEnvironment = WorldEnvironment.new()
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.36, 0.42, 0.52)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.45, 0.5, 0.58)
	env.ambient_light_energy = 0.95
	env.fog_enabled = true
	env.fog_density = 0.0035
	we.environment = env
	add_child(we)

	# Player na celula-ancora da Rodoviaria (LOC_SW_RODOVIARIA, celula 11,51 -> mundo -1925, 75)
	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	_player = ps.instantiate() as Node3D
	_player.position = Vector3(-1925, 2, 75)
	add_child(_player)

	_streamer = get_node_or_null("/root/CityStreamer")
	if _streamer != null:
		_streamer.call("setup", _player)
		print("[STREAMTEST] setup ok, player em ", _player.global_position)
	else:
		printerr("[STREAMTEST] CityStreamer ausente!")


func _save(rel: String) -> void:
	if DisplayServer.get_name().to_lower().contains("headless"):
		return
	var img: Image = get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[STREAMTEST] shot: ", rel)


func _loaded_count() -> int:
	return int(_streamer.call("loaded_count")) if _streamer != null else -1


func _process(_delta: float) -> void:
	_frames += 1
	if _phase == 0:
		if _loaded_count() >= 4 or _frames >= 1200:
			print("[STREAM] fase1 loaded=", _loaded_count(), " cell=", _streamer.get("current_cell"))
			var rod: Node = _streamer.get("_loaded").get("11,51") if _streamer != null else null
			print("[STREAM] celula rodoviaria 11,51 carregada=", rod != null)
			_phase = 10 # settle: frames desenhados antes do shot
			_frames = 0
	elif _phase == 10:
		if _frames >= 40:
			_save("temp_assets/stream_fase1.png")
			if _player != null:
				_player.global_position += Vector3(150, 0, 0)
				_player.set("velocity", Vector3.ZERO)
			_phase = 1
			_frames = 0
	elif _phase == 1:
		if _frames >= 600:
			print("[STREAM] fase2 loaded=", _loaded_count(), " cell=", _streamer.get("current_cell"))
			print("[STREAM] celula 11,51 ainda carregada=", bool(_streamer.call("is_cell_loaded", "11,51")))
			print("[STREAM] celula 14,51 carregada=", bool(_streamer.call("is_cell_loaded", "14,51")))
			_save("temp_assets/stream_fase2.png")
			# Fase densa: celula 8,50 (8 lotes no indice) p/ prova visual do massing
			if _player != null:
				_player.global_position = Vector3(-2075, 2, 25)
				_player.set("velocity", Vector3.ZERO)
			_phase = 3
			_frames = 0
	elif _phase == 3:
		if _frames >= 300:
			print("[STREAM] fase_densa loaded=", _loaded_count(), " cell=", _streamer.get("current_cell"))
			_save("temp_assets/stream_dense.png")
			_phase = 4
	elif _phase >= 4:
		print("[STREAMTEST DONE]")
		get_tree().quit()
