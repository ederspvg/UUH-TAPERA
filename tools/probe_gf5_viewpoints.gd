extends SceneTree
## Capturas dos pontos de vista R da cena SW (rodoviaria lote 7111, predio 8767).

var _frames: int = 0
var _phase: int = 0
var _scene: Node = null


func _initialize() -> void:
	var ps: PackedScene = load("res://scenes/test_gf5_sw_jogavel.tscn") as PackedScene
	_scene = ps.instantiate()
	root.add_child(_scene)
	var tcm: Node = root.get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("set_visual_time", 10, 0, true)


func _shot(nome: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("res://temp_assets/gf5/" + nome + ".png"))
	print("[VP] shot ", nome)


func _process(_delta: float) -> bool:
	_frames += 1
	if _phase == 0 and _frames >= 320:
		_scene.call("_teleport_view", 1)
		_phase = 1
		_frames = 0
	elif _phase == 1 and _frames >= 300:
		_shot("vp_01_rodoviaria")
		_scene.call("_teleport_view", 2)
		_phase = 2
		_frames = 0
	elif _phase == 2 and _frames >= 300:
		_shot("vp_02_predio8767")
		print("[VP DONE]")
		quit(0)
	return false
