extends SceneTree
## Diagnostico multi-angulo (pedido do Mestre apos reprovar a vista unica do spawn).

var _frames: int = 0
var _view: int = 0
var _cam: Camera3D = null
var _scene: Node = null
var _names: Array[String] = [
	"ang_01_aereo_obliquo", "ang_02_rua_para_o_norte", "ang_03_rua_para_o_sul",
	"ang_04_casa_oeste_para_rua", "ang_05_casa_leste_para_rua", "ang_06_topo",
	"ang_07_nivel_do_chao_cruzamento", "ang_08_detalhe_guia_sarjeta",
]
var _poses: Array = [
	[Vector3(-785, 125, 1890), Vector3(-865, 44, 1810)],
	[Vector3(-865, 46.2, 1845), Vector3(-865, 44, 1710)],
	[Vector3(-865, 46.2, 1775), Vector3(-865, 44, 1910)],
	[Vector3(-925, 46.0, 1810), Vector3(-800, 44, 1810)],
	[Vector3(-795, 46.0, 1810), Vector3(-940, 44, 1810)],
	[Vector3(-865, 230, 1810.01), Vector3(-865, 44, 1810)],
	[Vector3(-888, 45.2, 1828), Vector3(-780, 44.5, 1805)],
	[Vector3(-870, 45.6, 1818), Vector3(-855, 44.2, 1802)],
]


func _initialize() -> void:
	var ps: PackedScene = load("res://scenes/test_gf5_sw_jogavel.tscn") as PackedScene
	_scene = ps.instantiate()
	root.add_child(_scene)
	var tcm: Node = root.get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("set_visual_time", 10, 0, true)
	_cam = Camera3D.new()
	_cam.fov = 62.0
	root.add_child(_cam)


func _goto(idx: int) -> void:
	var pose: Array = _poses[idx]
	_cam.position = pose[0] as Vector3
	_cam.look_at(pose[1] as Vector3, Vector3.UP)
	_cam.current = true


func _shot(nome: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("res://temp_assets/gf5/" + nome + ".png"))
	print("[ANG] shot ", nome)


func _process(_delta: float) -> bool:
	_frames += 1
	if _view == 0 and _frames >= 320:
		_goto(0)
		_view = 1
		_frames = 0
	elif _view >= 1 and _view <= 8 and _frames >= 25:
		_shot(_names[_view - 1])
		_view += 1
		_frames = 0
		if _view <= 8:
			_goto(_view - 1)
	elif _view > 8:
		print("[ANG DONE]")
		quit(0)
	return false
