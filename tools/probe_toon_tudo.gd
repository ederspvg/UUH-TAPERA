extends SceneTree
## A/B do shader (UPD-240): aplica o par uuh_noir na cena INTEIRA (o builder so
## aplicava na vegetacao/onibus) e captura vista/plataforma/fachada.
## Uso COM janela:
##   godot --path . -s res://tools/probe_toon_tudo.gd -- --scene=res://scenes/test_rodoviaria_nova_day.tscn
## Salva rodoviaria_toon_{dia|noite}_0N_*.png em temp_assets/goblin_scene_3d/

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
		printerr("[PROBE TOON FAIL] cena nao carregou: ", scene_path)
		quit(1)
		return
	_scene = packed.instantiate()
	root.add_child(_scene)
	# Aplica o noir em tudo (arquitetura inclusa) com preset de predio.
	var helper: Node3D = load("res://scripts/apply_uuh_noir_material.gd").new()
	helper.set("shadow_threshold", 0.38)
	helper.set("shadow_smoothness", 0.07)
	# A/B UPD-240: brilho laranja do telhado persistiu com rim 0.9, 0.35 e 0.0
	# (nao e o rim; suspeito = specular/saturacao do albedo sob luzes praticas).
	# Aplicacao em lote na arquitetura atual NAO aprovada — afinar por superficie.
	helper.set("rim_intensity", 0.35)
	helper.set("hatch_strength", 0.85)
	helper.set("ink_strength", 0.7)
	helper.set("outline_width", 0.01)
	helper.call("apply_recursive", _scene)
	# Rim quente (sol) em vez do ciano de neon dos personagens.
	for node in _scene.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for s in range(mi.mesh.get_surface_count()):
			var m := mi.get_surface_override_material(s) as ShaderMaterial
			if m != null and m.shader != null and m.shader.resource_path.contains("uuh_noir_toon"):
				m.set_shader_parameter("rim_color", Color(0.95, 0.62, 0.25, 1.0))
				m.set_shader_parameter("eye_readability", 0.0)
	_cam = Camera3D.new()
	_cam.name = "ProbeCameraToon"
	_cam.fov = 50.0
	_cam.far = 400.0
	root.add_child(_cam)
	_cam.current = true


func _aim(pos: Vector3, tgt: Vector3) -> void:
	_cam.global_position = pos
	_cam.look_at(tgt, Vector3.UP)
	print("[PROBE TOON AIM] phase=", _phase, " pos=", pos)


func _shot(rel: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel))
		print("[PROBE TOON SHOT] ", rel)


func _process(_d: float) -> bool:
	_waited += 1
	var nomes := ["01_vista_geral.png", "02_plataforma_onibus.png", "03_fachada_guiches.png"]
	if _phase >= 3:
		print("[PROBE TOON DONE]")
		quit(0)
		return true
	if _waited == 1:
		match _phase:
			0:
				_aim(Vector3(26, 22, 98), Vector3(2, 2, -10))
			1:
				_aim(Vector3(26, 3.2, 24), Vector3(12, 2.2, 0))
			2:
				_aim(Vector3(-24, 3.0, 16), Vector3(-26, 2.6, 4))
	if _waited >= 16:
		_shot("temp_assets/goblin_scene_3d/rodoviaria_toon_" + _prefix + "_" + nomes[_phase])
		_phase += 1
		_waited = 0
	return false
