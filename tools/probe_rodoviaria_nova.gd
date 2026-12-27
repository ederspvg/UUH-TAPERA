extends SceneTree
## Probe visual da Nova Rodoviaria (UPD-206). Uso COM janela:
##   godot --path . -s res://tools/probe_rodoviaria_nova.gd -- --scene=res://scenes/test_rodoviaria_nova_day.tscn
## Salva rodoviaria_nova_{dia|noite}_0N_*.png em temp_assets/goblin_scene_3d/

var _scene: Node = null
var _cam: Camera3D = null
var _prefix: String = "noite"
var _phase := 0
var _waited := 0

func _initialize() -> void:
	var scene_path := "res://scenes/test_rodoviaria_nova.tscn"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			scene_path = arg.trim_prefix("--scene=")
	if scene_path.contains("day"):
		_prefix = "dia"
	var packed := load(scene_path) as PackedScene
	if packed == null:
		printerr("[PROBE NOVA FAIL] cena nao carregou: ", scene_path)
		quit(1)
		return
	_scene = packed.instantiate()
	root.add_child(_scene)
	_cam = Camera3D.new()
	_cam.name = "ProbeCameraNova"
	_cam.fov = 50.0
	_cam.far = 400.0
	root.add_child(_cam)
	_cam.current = true
	_aim(Vector3(26, 22, 98), Vector3(2, 2, -10))


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)
	print("[PROBE NOVA AIM] phase=", _phase, " pos=", pos)


func _shot(rel: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[PROBE NOVA SHOT] ", rel)


func _process(_d: float) -> bool:
	_waited += 1
	var nomes := ["01_vista_geral.png", "02_plataforma_onibus.png", "03_fachada_guiches.png", "04_sob_cobertura.png", "05_interior_loja.png"]
	if _phase >= 5:
		print("[PROBE NOVA DONE]")
		quit(0)
		return true
	if _waited == 1 and _phase > 0:
		match _phase:
			1:  # frente da plataforma: onibus na baia + coberturas + faixa de seguranca
				_aim(Vector3(26, 3.2, 24), Vector3(12, 2.2, 0))
			2:  # fachada do predio: guiches/turismo/lojas e a placa de setores
				_aim(Vector3(-24, 3.0, 16), Vector3(-26, 2.6, 4))
			3:  # sob a cobertura: bancos/lixeiras entre pilares, poste aceso
				_aim(Vector3(6, 2.1, 10.5), Vector3(17, 1.8, -1))
			4:  # INTERIOR da loja 01: quase de cima p/ medir o piso (ilha/checkout/cooler/gondola ao redor)
				_aim(Vector3(-19.2, 4.6, 3.4), Vector3(-19.4, 0.7, 1.2))
	if _waited >= 16:
		_shot("temp_assets/goblin_scene_3d/rodoviaria_nova_" + _prefix + "_" + nomes[_phase])
		_phase += 1
		_waited = 0
	return false
