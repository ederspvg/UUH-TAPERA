extends SceneTree
## Prova da cena jogavel do SW: carrega test_gf5_sw_jogavel.tscn, confere
## celulas GF5 carregadas + modelo do Player e captura dia/entardecer/
## noite/madrugada. Uso COM janela.
##   godot --path . -s res://tools/probe_gf5_sw.gd

var _phase: int = 0
var _frames: int = 0
var _scene: Node = null
var _p0: Vector3 = Vector3.ZERO


func _initialize() -> void:
	var ps: PackedScene = load("res://scenes/test_gf5_sw_jogavel.tscn") as PackedScene
	if ps == null:
		push_error("[PROBE SW] cena nao carregou")
		quit(1)
		return
	_scene = ps.instantiate()
	root.add_child(_scene)


func _set_time(hour: int, period: int) -> void:
	var tcm: Node = root.get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("set_visual_time", hour, period, true)


func _shot(nome: String) -> void:
	var img: Image = root.get_texture().get_image()
	var path: String = ProjectSettings.globalize_path("res://temp_assets/gf5/" + nome)
	img.save_png(path)
	print("[PROBE SW] shot ", nome)


func _process(_delta: float) -> bool:
	_frames += 1
	if _phase == 0 and _frames >= 150:
		var gf5: Node = root.find_child("GF5Streamer", true, false)
		var player: Node = root.find_child("Player", true, false)
		var ncell: int = int(gf5.call("loaded_count")) if gf5 != null else -1
		var modelo: String = String(player.get("_current_model_path")) if player != null else "?"
		var pos: Vector3 = (player as Node3D).global_position if player != null else Vector3.ZERO
		print("[PROBE SW] celulas=", ncell, " modelo=", modelo, " pos=", pos)
		_shot("sw_dia.png")
		_phase = 1
		_frames = 0
	elif _phase == 1 and _frames >= 90:
		_set_time(17, 1)
		_shot("sw_entardecer.png")
		_phase = 2
		_frames = 0
	elif _phase == 2 and _frames >= 90:
		_set_time(21, 2)
		_shot("sw_noite.png")
		_phase = 3
		_frames = 0
	elif _phase == 3 and _frames >= 90:
		_set_time(2, 3)
		_shot("sw_madrugada.png")
		_phase = 33
		_frames = 0
	elif _phase == 33 and _frames >= 30:
		var sc: Node = root.find_child("GF5SWJogavel", true, false)
		if sc != null:
			sc.set("_weather", 2)
			if sc.get("_rain") != null:
				(sc.get("_rain") as GPUParticles3D).emitting = true
		_phase = 34
		_frames = 0
	elif _phase == 34 and _frames >= 90:
		_shot("sw_chuva.png")
		var nbody: int = root.find_children("*", "StaticBody3D", true, false).size()
		print("[PROBE SW] static bodies (colisao predios+chao)=", nbody)
		_phase = 4
		_frames = 0
	elif _phase == 4:
		# Portao B de movimento: W por 90 frames, mede delta vs frente do corpo
		var player: Node = root.find_child("Player", true, false)
		if _frames == 1:
			_p0 = (player as Node3D).global_position
			Input.action_press("move_forward")
		elif _frames >= 90:
			Input.action_release("move_forward")
			var p1: Vector3 = (player as Node3D).global_position
			var fwd: Vector3 = -(player as Node3D).global_transform.basis.z
			fwd.y = 0.0
			fwd = fwd.normalized()
			var delta: Vector3 = p1 - _p0
			delta.y = 0.0
			print("[PROBE SW] W delta=", delta, " frente=", fwd, " dot=", snappedf(delta.normalized().dot(fwd), 0.01) if delta.length() > 0.05 else -999.0)
			_p0 = p1
			_phase = 5
			_frames = 0
	elif _phase == 5:
		var player: Node = root.find_child("Player", true, false)
		if _frames == 1:
			Input.action_press("move_right")
		elif _frames >= 90:
			Input.action_release("move_right")
			var p1: Vector3 = (player as Node3D).global_position
			var right: Vector3 = (player as Node3D).global_transform.basis.x
			right.y = 0.0
			right = right.normalized()
			var delta: Vector3 = p1 - _p0
			delta.y = 0.0
			print("[PROBE SW] D delta=", delta, " direita=", right, " dot=", snappedf(delta.normalized().dot(right), 0.01) if delta.length() > 0.05 else -999.0)
			print("[PROBE SW DONE]")
			quit()
	return false
