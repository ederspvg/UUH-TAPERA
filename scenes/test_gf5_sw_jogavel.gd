extends Node3D
## Cena jogavel do quadrante SW (turno noturno): Player (Clara vampira) +
## seguidores Dimitri werewolf e Lucrecia V2 no setor bakeado da GF5 ao
## redor da Rodoviaria, com GF5Streamer, ciclo dia/noite/neblina do
## TimeCycleManager e shader noir do Player. Teclas 1-4 trocam o horario.

const SPAWN: Vector3 = Vector3(-950.0, 0.1, 1806.0)  # Rua do Funileiro, celula (31,86)
const TIMES: Array = [[10, 0, "DIA 10h"], [17, 1, "ENTARDECER 17h"], [21, 2, "NOITE 21h"], [2, 3, "MADRUGADA 2h"]]

var _hud: Label = null
var _time_idx: int = 0
var _amb_player: AudioStreamPlayer = null
var _voice_player: AudioStreamPlayer = null
var _music_player: AudioStreamPlayer = null


func _ready() -> void:
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("ensure_world_environment", self)
		tcm.set("force_full_moon", true)  # noite legivel p/ conferir shader/neblina
		tcm.call("set_visual_time", 10, 0, true)

	# Chão: colisão plana global + visual preenchendo os vãos entre células
	var body: StaticBody3D = StaticBody3D.new()
	body.name = "GroundCollision"
	var col: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(900.0, 1.0, 900.0)
	col.shape = box
	col.position = Vector3(SPAWN.x, -0.5, SPAWN.z)
	body.add_child(col)
	var mi: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(900.0, 900.0)
	mi.mesh = plane
	mi.position = Vector3(SPAWN.x, -0.03, SPAWN.z)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_color = Color(0.80, 0.84, 0.76)
	mat.roughness = 1.0
	mat.texture_repeat = true
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mat.uv1_scale = Vector3(90.0, 90.0, 1.0)
	var grass_at: Texture2D = load("res://assets/textures/grass_pack_city_albedo.png") as Texture2D
	if grass_at != null:
		mat.albedo_texture = grass_at
	var grass_nt: Texture2D = load("res://assets/textures/grass_pack_city_normal.png") as Texture2D
	if grass_nt != null:
		mat.normal_texture = grass_nt
		mat.normal_enabled = true
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(mi)
	add_child(body)

	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	var player_inst: Node3D = ps.instantiate() as Node3D
	player_inst.name = "Player"
	player_inst.set("default_model_path", "res://assets/models/characters/clara_vampire.glb")
	player_inst.position = SPAWN
	player_inst.rotation.y = 0.0  # UPD-263: -PI/2 entortava WASD/camera (caranguejo)
	add_child(player_inst)

	var fol_a: CompanionFollower = _make_follower("DimitriWolf", "dimitri_guerra",
			"res://assets/models/characters/dimitri_werewolf.glb", SPAWN + Vector3(2.6, 0.0, 0.8))
	var fol_b: CompanionFollower = _make_follower("LucreciaV2", "lucrecia_vasquez",
			"res://assets/models/characters/lucrecia_vasquez_v2.glb", SPAWN + Vector3(-2.6, 0.0, 0.8))
	var player_body: Player = player_inst as Player
	if player_body != null:
		player_body.set_trio([fol_a, fol_b])

	var gf5: Node = get_node_or_null("/root/GF5Streamer")
	if gf5 == null:
		var scr: GDScript = load("res://scenes/autoloads/GF5Streamer.gd") as GDScript
		gf5 = scr.new()
		add_child(gf5)
	gf5.call("setup", player_inst)

	# Audio MECHA-ORCHESTRA (lote noturno): trilha noir em loop + ambiente
	# por periodo + fala da Clara (tecla V; toca uma vez na abertura apos 2 s)
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "MusicPlayer"
	_music_player.stream = load("res://assets/audio/sw/music_dia_neural.ogg") as AudioStream
	_music_player.volume_db = -14.0
	add_child(_music_player)
	_music_player.play()
	_amb_player = AudioStreamPlayer.new()
	_amb_player.name = "AmbiencePlayer"
	_amb_player.stream = load("res://assets/audio/sw/sw_dia.ogg") as AudioStream
	_amb_player.volume_db = -10.0
	add_child(_amb_player)
	_amb_player.play()
	_voice_player = AudioStreamPlayer.new()
	_voice_player.name = "VoicePlayer"
	_voice_player.stream = load("res://assets/audio/sw/clara_sw_intro.ogg") as AudioStream
	_voice_player.volume_db = -4.0
	add_child(_voice_player)
	get_tree().create_timer(2.0).timeout.connect(func() -> void: _voice_player.play())

	var layer: CanvasLayer = CanvasLayer.new()
	_hud = Label.new()
	_hud.position = Vector2(16, 14)
	_hud.add_theme_font_size_override("font_size", 18)
	_hud.modulate = Color(1, 1, 1, 0.92)
	layer.add_child(_hud)
	add_child(layer)
	_atualiza_hud()


func _make_follower(node_name: String, member_id: String, glb_path: String, pos: Vector3) -> CompanionFollower:
	var f: CompanionFollower = CompanionFollower.new()
	f.name = node_name
	f.member_id = member_id
	var col: CollisionShape3D = CollisionShape3D.new()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.72
	col.shape = cap
	col.position = Vector3(0.0, 0.86, 0.0)
	f.add_child(col)
	var ps2: PackedScene = load(glb_path) as PackedScene
	if ps2 != null:
		var vis: Node3D = ps2.instantiate() as Node3D
		vis.rotation.y = PI
		f.add_child(vis)
		_apply_noir_glb(vis)
		for mi: Node in vis.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ap: AnimationPlayer = vis.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap != null:
			var lista := ap.get_animation_list()
			if lista.has("Idle_Breathing"):
				ap.play("Idle_Breathing")
			elif lista.has("Idle"):
				ap.play("Idle")
	f.position = pos
	add_child(f)
	return f


func _apply_noir_glb(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null:
		return
	var out_mat: ShaderMaterial = null
	if out_sh != null:
		out_mat = ShaderMaterial.new()
		out_mat.shader = out_sh
		out_mat.set_shader_parameter("outline_width", 0.008)
	for n: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in range(mi.mesh.get_surface_count()):
			var src: Material = mi.get_active_material(s)
			var sm: ShaderMaterial = ShaderMaterial.new()
			sm.shader = toon_sh
			var tint: Color = Color.WHITE
			var tex: Texture2D = null
			if src is StandardMaterial3D:
				var std: StandardMaterial3D = src as StandardMaterial3D
				tint = std.albedo_color
				tex = std.albedo_texture
			if tex != null:
				sm.set_shader_parameter("albedo_tex", tex)
			sm.set_shader_parameter("tint_color", tint)
			if out_mat != null:
				sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)


func _atualiza_hud() -> void:
	if _hud != null:
		_hud.text = "SW jogavel (GF5) — WASD mover · mouse camera · V voz da Clara · 1 DIA · 2 ENTARDECER · 3 NOITE · 4 MADRUGADA  [%s]" % String(TIMES[_time_idx][2])


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).keycode
		if k == KEY_V and _voice_player != null:
			_voice_player.play()
			return
		var idx: int = -1
		match k:
			KEY_1: idx = 0
			KEY_2: idx = 1
			KEY_3: idx = 2
			KEY_4: idx = 3
		if idx >= 0 and idx != _time_idx:
			_time_idx = idx
			var tcm: Node = get_node_or_null("/root/TimeCycleManager")
			if tcm != null:
				tcm.call("set_visual_time", int(TIMES[idx][0]), int(TIMES[idx][1]), true)
			if _amb_player != null:
				var amb_path: String = "res://assets/audio/sw/sw_noite.ogg" if idx >= 2 else "res://assets/audio/sw/sw_dia.ogg"
				var amb_stream: AudioStream = load(amb_path) as AudioStream
				if amb_stream != null and amb_stream != _amb_player.stream:
					_amb_player.stream = amb_stream
					_amb_player.play()
			if _music_player != null:
				var mus_path: String = "res://assets/audio/sw/music_noite_orquestral.ogg" if idx >= 2 else "res://assets/audio/sw/music_dia_neural.ogg"
				var mus_stream: AudioStream = load(mus_path) as AudioStream
				if mus_stream != null and mus_stream != _music_player.stream:
					_music_player.stream = mus_stream
					_music_player.play()
			_atualiza_hud()
