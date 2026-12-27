extends SceneTree
## Prova da cena jogavel do SW: carrega test_gf5_sw_jogavel.tscn, confere
## celulas GF5 carregadas + modelo do Player e captura dia/entardecer/
## noite/madrugada. Uso COM janela.
##   godot --path . -s res://tools/probe_gf5_sw.gd

var _phase: int = 0
var _frames: int = 0
var _scene: Node = null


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
		print("[PROBE SW DONE]")
		quit()
	return false
