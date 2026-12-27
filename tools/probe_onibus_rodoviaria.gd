extends SceneTree
## Probe visual do onibus GOBLIN-SCENE-3D na Rodoviaria (UPD-180).
## Uso (COM janela, nao-headless): godot --path . -s res://tools/probe_onibus_rodoviaria.gd
## Salva prints em temp_assets/goblin_scene_3d/rodoviaria_onibus_*.png

var _scene: Node = null
var _cam: Camera3D = null
var _bus: Node3D = null
var _center := Vector3.ZERO
var _front := Vector3(-1, 0, 0)
var _shots: Array = []
var _phase := 0
var _waited := 0


func _initialize() -> void:
	var scene_path := "res://scenes/test_rodoviaria_tapera.tscn"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			scene_path = arg.trim_prefix("--scene=")
	var packed := load(scene_path) as PackedScene
	if packed == null:
		printerr("[PROBE FAIL] cena nao carregou")
		quit(1)
		return
	_scene = packed.instantiate()
	root.add_child(_scene)
	_bus = _scene.find_child("VehicleBus", true, false) as Node3D
	if _bus == null:
		printerr("[PROBE FAIL] VehicleBus nao achado")
		quit(1)
		return
	_cam = Camera3D.new()
	_cam.name = "ProbeCamera"
	_cam.fov = 42.0
	_cam.far = 200.0
	root.add_child(_cam)
	_cam.current = true


func _measure() -> void:
	# centro + frente reais a partir das pecas nomeadas (parabrisa x vidro_traseiro)
	var aabb := AABB()
	var first := true
	for mi in _bus.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var ga: AABB = m.global_transform * m.get_aabb()
		if first:
			aabb = ga
			first = false
		else:
			aabb = aabb.merge(ga)
	_center = aabb.get_center()
	var parab: Node3D = _bus.find_child("parabrisa", true, false) as Node3D
	var tras: Node3D = _bus.find_child("vidro_traseiro", true, false) as Node3D
	if parab != null and tras != null:
		var d: Vector3 = parab.global_position - tras.global_position
		d.y = 0.0
		_front = d.normalized()
	print("[PROBE] onibus centro=", _center, " frente=", _front, " aabb=", aabb.size, " pos=", _bus.global_position)
	_aim(Vector3(7.5, 2.1, 3.0), Vector3(-7.0, 2.3, -15.0))


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)
	print("[PROBE AIM] phase=", _phase, " pos=", pos)


func _shot(rel: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[PROBE SHOT] ", rel)


func _process(_d: float) -> bool:
	_waited += 1
	if _phase == 0 and _center == Vector3.ZERO:
		if _waited >= 5:
			_measure()
		return false
	var right: Vector3 = _front.cross(Vector3.UP).normalized()
	var tgt := _center + Vector3(0, 0.2, 0)
	var nomes := ["rodoviaria_onibus_01_hero.png", "rodoviaria_onibus_02_frente.png",
		"rodoviaria_onibus_03_lateral_portas.png", "rodoviaria_onibus_04_lateral_oposta.png",
		"rodoviaria_onibus_05_traseira.png", "rodoviaria_onibus_06_interior_frente.png",
		"rodoviaria_onibus_07_interior_traseira.png"]
	if _phase >= 7:
		print("[PROBE DONE]")
		quit(0)
		return true
	if _waited == 1 and _phase > 0:
		match _phase:
			1:
				_aim(_center + _front * 10.0 + right * 7.0 + Vector3(0, 3.2, 0), tgt)
			2:  # lado das portas (norte, p/ a plataforma): cam sob a marquise, baixa
				_aim(_center + _front * 2.5 - right * 7.2 + Vector3(0, 0.9, 0), tgt + _front * 1.5)
			3:  # lateral oposta (sul, rua)
				_aim(_center + right * 13.0 + Vector3(0, 2.4, 0), tgt)
			4:  # traseira baixa pelo oeste, fora da marquise
				_aim(_center - _front * 10.0 + right * 2.0 + Vector3(0, 1.3, 0), tgt)
			5:  # INTERIOR: do fundo do corredor olhando p/ frente (bancos, motorista, volante)
				_aim(Vector3(-17.0, 2.30, -4.67), Vector3(-8.5, 1.85, -4.67))
			6:  # INTERIOR: da cabine olhando p/ tras (fileiras)
				_aim(Vector3(-9.3, 2.35, -4.67), Vector3(-20.0, 1.80, -4.67))
	if _waited >= 14:
		_shot("temp_assets/goblin_scene_3d/" + nomes[_phase])
		_phase += 1
		_waited = 0
	return false
