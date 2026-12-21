extends SceneTree
## Script de Auditoria Visual Real (Portão B).
## Executar SEM --headless:
##   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/hub/Z01_CidadeTapera.tscn

var _scene_path: String = "res://scenes/tests/AssetShowcase.tscn"
var _frames_waited: int = 0
var _phase: int = 0
var _loaded_scene: Node = null
var _player: Node = null
var _start_pos: Vector3 = Vector3.ZERO
var _start_yaw: float = 0.0
var _errors: Array[String] = []
# Sprint 03 (UPD-075): modo UI (--mode=ui) valida telas Control sem Player/caminhada.
var _mode: String = "world"
var _fps_count: int = 0
var _fps_t0: int = 0


func _init() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			_scene_path = arg.trim_prefix("--scene=")
		elif arg.begins_with("--mode="):
			_mode = arg.trim_prefix("--mode=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets"))


func _initialize() -> void:
	var packed: PackedScene = load(_scene_path) as PackedScene
	if packed == null:
		printerr("[AUDIT FAIL] Não foi possível carregar a cena: ", _scene_path)
		quit(1)
		return
	_loaded_scene = packed.instantiate()
	root.add_child(_loaded_scene)
	_player = _loaded_scene.find_child("Player", true, false)
	print("[AUDIT] Cena carregada: ", _scene_path)


func _process(_delta: float) -> bool:
	_frames_waited += 1
	if _loaded_scene == null:
		return true
	if _mode == "ui":
		return _process_ui()
	# Correção UPD-069: cenas que instanciam o Player no _ready (ex.: PlayerPlayground)
	# ainda não têm o nó em _initialize — buscar de novo a cada frame até achar.
	if _player == null:
		_player = _loaded_scene.find_child("Player", true, false)

	# Fase 0: Estabilização visual (15 frames)
	if _phase == 0 and _frames_waited >= 15:
		_audit_world_geometry()
		if _player != null:
			_start_pos = (_player as Node3D).global_position
			if "camera_yaw" in _player:
				_start_yaw = float(_player.get("camera_yaw"))
		_save_shot("temp_assets/audit_01_inicial.png")
		_phase = 1
		_frames_waited = 0

	# Fase 1: Giro de câmera (~180 graus) — uma única vez (UPD-069: repetir a cada
	# frame por 10 quadros somava ~11,7 rad e a vista voltava quase à original).
	elif _phase == 1:
		if _frames_waited == 1 and _player != null and _player.has_method(&"rotate_camera"):
			var sens: float = 0.0026
			if _player.has_method(&"_get_effective_mouse_sensitivity"):
				sens = float(_player.call(&"_get_effective_mouse_sensitivity"))
			_player.call(&"rotate_camera", Vector2(PI / maxf(sens, 0.0001), 0.0))
		if _frames_waited >= 10:
			if _player != null and "camera_yaw" in _player:
				var new_yaw: float = float(_player.get("camera_yaw"))
				if is_equal_approx(new_yaw, _start_yaw):
					_errors.append("Câmera NÃO girou após rotate_camera()!")
			_save_shot("temp_assets/audit_02_camera_girada.png")
			_phase = 2
			_frames_waited = 0

	# Fase 2: Caminhada na nova direção + auditoria de animação
	elif _phase == 2:
		Input.action_press(&"move_forward")
		if _frames_waited >= 25:
			Input.action_release(&"move_forward")
			_audit_player_movement_and_anim()
			_save_shot("temp_assets/audit_03_movimento_walk.png")
			_finish_audit()
			return true

	return false


func _audit_world_geometry() -> void:
	var meshes: Array[Node] = _loaded_scene.find_children("*", "MeshInstance3D", true, false)
	var multimeshes: Array[Node] = _loaded_scene.find_children("*", "MultiMeshInstance3D", true, false)
	var terrains: Array[Node] = _loaded_scene.find_children("*", "Terrain3D", true, false)
	var envs: Array[Node] = _loaded_scene.find_children("*", "WorldEnvironment", true, false)
	print("[AUDIT] MeshInstance3D: %d | MultiMesh: %d | Terrain3D: %d | WorldEnv: %d" % [
		meshes.size(), multimeshes.size(), terrains.size(), envs.size()
	])
	if meshes.size() < 8 and terrains.is_empty():
		_errors.append("Cenário pobre/estéril: menos de 8 malhas 3D e sem Terrain3D!")
	if envs.is_empty():
		_errors.append("Cena sem WorldEnvironment (neblina/iluminação noir ausentes)!")


func _audit_player_movement_and_anim() -> void:
	if _player == null:
		# Vitrine de Sprint 01 sem Player ainda é válida se explicitamente testada com AssetShowcase
		if not _scene_path.contains("AssetShowcase"):
			_errors.append("Nó Player não encontrado na cena!")
		return
	var moved_dist: float = (_player as Node3D).global_position.distance_to(_start_pos)
	print("[AUDIT] Distância percorrida pelo Player: %.3f m" % moved_dist)
	if moved_dist < 0.2:
		_errors.append("Player não se moveu após input move_forward!")

	var anim: AnimationPlayer = _player.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if anim == null:
		_errors.append("AnimationPlayer não encontrado dentro do Player!")
	else:
		print("[AUDIT] AnimationPlayer anims: %s | playing=%s | current=%s" % [
			str(anim.get_animation_list()), str(anim.is_playing()), str(anim.current_animation)
		])
		if anim.get_animation_list().is_empty():
			_errors.append("AnimationPlayer sem nenhuma animação importada!")
		elif not anim.is_playing():
			_errors.append("AnimationPlayer NÃO está tocando animação durante movimento!")


func _save_shot(rel_path: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel_path))
		print("[AUDIT SHOT] Salvo: ", rel_path)


func _process_ui() -> bool:
	# Modo UI (Sprint 03): raiz Control + controles visiveis + FPS, sem Player.
	if _phase == 0:
		if _frames_waited >= 30:
			if not (_loaded_scene is Control):
				_errors.append("UI: no raiz nao e Control (tipo=%s)" % _loaded_scene.get_class())
			var visibles: int = 0
			for n: Node in _loaded_scene.find_children("*", "Control", true, false):
				if (n as Control).is_visible_in_tree():
					visibles += 1
			print("[AUDIT UI] Controles visiveis: ", visibles)
			if visibles < 3:
				_errors.append("UI: poucos controles visiveis (%d)" % visibles)
			_save_shot("temp_assets/audit_01_inicial.png")
			_phase = 1
			_fps_t0 = Time.get_ticks_msec()
			_fps_count = 0
		return false
	# Fase 1: FPS steady-state por contagem de quadros em 2 s.
	_fps_count += 1
	var elapsed: int = Time.get_ticks_msec() - _fps_t0
	if elapsed >= 2000:
		var fps: float = float(_fps_count) * 1000.0 / float(maxi(elapsed, 1))
		print("[AUDIT UI] FPS steady-state: %.1f" % fps)
		if fps < 45.0:
			_errors.append("UI: FPS %.1f abaixo de 45 nesta maquina" % fps)
		_finish_audit()
		return true
	return false


func _finish_audit() -> void:
	var fps: float = Engine.get_frames_per_second()
	print("[AUDIT] FPS medido: %.1f" % fps)
	if _errors.is_empty():
		print("[AUDIT PASS] Portão B aprovado em ", _scene_path)
		quit(0)
	else:
		for err: String in _errors:
			printerr("[AUDIT FAIL] ", err)
		quit(1)
