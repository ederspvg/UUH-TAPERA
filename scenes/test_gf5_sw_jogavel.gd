extends Node3D
## Cena jogavel do quadrante SW (turno noturno): Player (Clara vampira) +
## seguidores Dimitri werewolf e Lucrecia V2 no setor bakeado da GF5 ao
## redor da Rodoviaria, com GF5Streamer, ciclo dia/noite continuo com
## passagem de tempo (1 h de jogo = 60 s reais), ciclo lunar por day_count,
## estrelas do hemisferio sul (Via Lactea + Cruz do Sul), nuvens em
## movimento, chuva com maquina de tempo (limpo/nublado/chuva) e neblina
## do TimeCycleManager reforçada na chuva. Teclas 1-4 saltam de horario,
## V toca a voz da Clara. Shader noir TWAU nos personagens e no cenario
## (converted no pack das celulas, UPD-264).

const SPAWN: Vector3 = Vector3(-865.0, 0.1, 1810.0)  # Rua do Funileiro can. (1635,4310) h=40,3 plano medido, celula (32,86) (UPD-268)
const TIMES: Array = [[10, 0, "DIA"], [17, 1, "ENTARDECER"], [21, 2, "NOITE"], [2, 3, "MADRUGADA"]]
const HOUR_REAL_S: float = 60.0  # 1 hora de jogo por 60 s reais
# UPD-274: pontos de vista (tecla R) — [xz mundo, yaw do Player, nome]
const VIEWPOINTS: Array = [
	[Vector2(-865.0, 1810.0), 0.0, "spawn (Funileiro)"],
	[Vector2(-1047.0, 1743.0), -PI / 4.0, "Rodoviaria lote 7111"],
	[Vector2(-853.0, 1758.0), PI, "predio 8767 (Barqueiro)"],
]

var _hud: Label = null
var _time_idx: int = 0
var _demo_hour: float = 10.0
var _last_hour_int: int = -1
var _hud_timer: float = 0.0
var _amb_player: AudioStreamPlayer = null
var _voice_player: AudioStreamPlayer = null
var _music_player: AudioStreamPlayer = null
var _stars_mat: ShaderMaterial = null
var _cloud_mat: ShaderMaterial = null
var _stars: MeshInstance3D = null
var _clouds: MeshInstance3D = null
var _rain: GPUParticles3D = null
var _player: Node3D = null
var _view_idx: int = 0
var _view_name: String = "spawn (Funileiro)"
var _weather: int = 0  # 0 limpo, 1 nublado, 2 chuva
var _weather_timer: float = 0.0
var _cloud_alpha: float = 0.0


func _ready() -> void:
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("ensure_world_environment", self)
		# Ciclo lunar real: nasce em lua cheia (day_count 3 -> fase 1,0) e
		# avanca sozinho quando o relogio vira o dia (sem forcar cheia)
		tcm.set("force_full_moon", false)
		tcm.set("day_count", 3)
		tcm.call("set_visual_time", 10, 0, true)
		_last_hour_int = 10

	# Chão: colisão em caixa + visual texturizado preenchendo os vãos entre células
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

	_cria_ceu()
	_cria_chuva()

	var spawn_y: float = _terrain_y_at(Vector2(SPAWN.x, SPAWN.z))
	print("[SW] spawn_y=", spawn_y)
	var spawn_pos: Vector3 = Vector3(SPAWN.x, spawn_y + 0.1, SPAWN.z)
	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	var player_inst: Node3D = ps.instantiate() as Node3D
	player_inst.name = "Player"
	player_inst.set("default_model_path", "res://assets/models/characters/clara_vampire.glb")
	player_inst.position = spawn_pos
	player_inst.rotation.y = 0.0  # UPD-263: -PI/2 entortava WASD/camera (caranguejo)
	add_child(player_inst)
	_player = player_inst

	var fol_a: CompanionFollower = _make_follower("DimitriWolf", "dimitri_guerra",
			"res://assets/models/characters/dimitri_werewolf.glb", spawn_pos + Vector3(2.6, 0.0, 0.8))
	var fol_b: CompanionFollower = _make_follower("LucreciaV2", "lucrecia_vasquez",
			"res://assets/models/characters/lucrecia_vasquez_v2.glb", spawn_pos + Vector3(-2.6, 0.0, 0.8))
	var player_body: Player = player_inst as Player
	if player_body != null:
		player_body.set_trio([fol_a, fol_b])

	var gf5: Node = get_node_or_null("/root/GF5Streamer")
	if gf5 == null:
		var scr: GDScript = load("res://scenes/autoloads/GF5Streamer.gd") as GDScript
		gf5 = scr.new()
		add_child(gf5)
	gf5.set("radius_cells", 2)  # UPD-269: 5x5 — raio 1 mostrava o vazio alem das 9 celulas
	gf5.call("setup", player_inst)
	_cria_rodoviaria()

	# Audio MECHA-ORCHESTRA: trilha por periodo + ambiente por periodo/chuva
	# + fala da Clara (tecla V; toca uma vez na abertura apos 2 s)
	_music_player = AudioStreamPlayer.new()
	_music_player.name = "MusicPlayer"
	_music_player.stream = load("res://assets/audio/sw/music_dia_neural.ogg") as AudioStream
	_music_player.volume_db = -14.0
	add_child(_music_player)
	_music_player.play()
	_amb_player = AudioStreamPlayer.new()
	_amb_player.name = "AmbiencePlayer"
	_amb_player.stream = load("res://assets/audio/sw/sw_cidade_dia.ogg") as AudioStream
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


func _terrain_y_at(world_xz: Vector2) -> float:
	var cx: int = int(floor((world_xz.x + 2500.0) / 50.0))
	var cy: int = int(floor((world_xz.y + 2500.0) / 50.0))
	var path := "res://data/gf5/cell_%02d_%02d/terrain.json" % [cx, cy]
	if not FileAccess.file_exists(path):
		return 0.0
	var parsed: Variant = JSON.parse_string(FileAccess.open(path, FileAccess.READ).get_as_text())
	if not parsed is Dictionary:
		return 0.0
	var td: Dictionary = parsed as Dictionary
	var org: Array = td.get("origem", [0, 0]) as Array
	var passo: float = float(td.get("passo", 2.5))
	var nx: int = int(td.get("nx", 0))
	var ny: int = int(td.get("ny", 0))
	var alt: Array = td.get("alturas", []) as Array
	if nx < 2 or ny < 2 or alt.size() != nx * ny:
		return 0.0
	var gx: float = clampf((world_xz.x + 2500.0 - float(org[0])) / passo, 0.0, float(nx - 1))
	var gy: float = clampf((world_xz.y + 2500.0 - float(org[1])) / passo, 0.0, float(ny - 1))
	var ix: int = mini(int(gx), nx - 2)
	var iy: int = mini(int(gy), ny - 2)
	var fx: float = gx - float(ix)
	var fy: float = gy - float(iy)
	var a: float = float(alt[iy * nx + ix])
	var b: float = float(alt[iy * nx + ix + 1])
	var c: float = float(alt[(iy + 1) * nx + ix])
	var d: float = float(alt[(iy + 1) * nx + ix + 1])
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fy)


func _night_factor(h: float) -> float:
	# 0 de dia (7h-18h), sobe ao entardecer, cheio 21h-5h, desce ate 7h
	if h < 5.0:
		return 1.0
	if h < 7.0:
		return 1.0 - (h - 5.0) / 2.0
	if h < 18.0:
		return 0.0
	if h < 21.0:
		return (h - 18.0) / 3.0
	return 1.0


func _process(delta: float) -> void:
	# UPD-269: recuperacao queda_atraves — se a celula ainda nao carregou
	# quando o Player cai, recoloca na superficie amostrada do terreno
	if _player != null:
		var _pp: Vector3 = _player.global_position
		var _ty: float = _terrain_y_at(Vector2(_pp.x, _pp.z))
		if _ty > 1.0 and _pp.y < _ty - 2.0:
			_player.set("velocity", Vector3.ZERO)
			_pp.y = _ty + 0.1
			_player.global_position = _pp
	# Relogio continuo: 1 h de jogo a cada HOUR_REAL_S segundos
	_demo_hour += delta / HOUR_REAL_S
	if _demo_hour >= 24.0:
		_demo_hour -= 24.0
		var tcm0: Node = get_node_or_null("/root/TimeCycleManager")
		if tcm0 != null:
			tcm0.set("day_count", int(tcm0.get("day_count")) + 1)
	var hi: int = int(_demo_hour)
	if hi != _last_hour_int:
		_last_hour_int = hi
		var period: int = 0
		if hi >= 6 and hi < 16:
			period = 0
		elif hi >= 16 and hi < 19:
			period = 1
		elif hi >= 19 or hi < 1:
			period = 2
		else:
			period = 3
		_time_idx = period
		var tcm: Node = get_node_or_null("/root/TimeCycleManager")
		if tcm != null:
			tcm.call("set_visual_time", hi, period, false)
		_troca_audio_periodo()
	# Maquina de tempo: limpo(0) / nublado(1) / chuva(2), transicoes a cada ~4 min
	_weather_timer += delta
	if _weather_timer > 240.0:
		_weather_timer = 0.0
		_weather = randi_range(0, 2) if randf() > 0.35 else 0
		if _rain != null:
			_rain.emitting = _weather == 2
		_troca_audio_periodo()
	var alvo_alpha: float = [0.0, 0.55, 0.85][_weather]
	_cloud_alpha = lerpf(_cloud_alpha, alvo_alpha, clampf(delta * 0.25, 0.0, 1.0))
	# Neblina do TCM multiplicada na chuva (TCM roda antes: autoloads primeiro)
	if _weather > 0:
		var we: WorldEnvironment = get_node_or_null("CycleWorldEnvironment") as WorldEnvironment
		if we != null and we.environment != null:
			we.environment.fog_density = we.environment.fog_density * (1.6 if _weather == 2 else 1.25)
	# Cupulas e chuva acompanham o jogador
	var nf: float = _night_factor(_demo_hour)
	if _stars != null and _player != null:
		_stars.global_position = _player.global_position
		_stars_mat.set_shader_parameter("night_alpha", nf)
		_stars_mat.set_shader_parameter("time_s", Time.get_ticks_msec() / 1000.0)
	if _clouds != null and _player != null:
		_clouds.global_position = _player.global_position
		_cloud_mat.set_shader_parameter("cloud_alpha", _cloud_alpha)
		_cloud_mat.set_shader_parameter("night_factor", nf)
		_cloud_mat.set_shader_parameter("time_s", Time.get_ticks_msec() / 1000.0)
	if _rain != null and _player != null:
		_rain.global_position = _player.global_position + Vector3(0, 12, 0)
	_hud_timer += delta
	if _hud_timer > 0.25:
		_hud_timer = 0.0
		_atualiza_hud()


func _troca_audio_periodo() -> void:
	if _amb_player != null:
		var amb_path: String = "res://assets/audio/sw/sw_chuva.ogg" if _weather == 2 else ("res://assets/audio/sw/sw_cidade_noite.ogg" if _time_idx >= 2 else "res://assets/audio/sw/sw_cidade_dia.ogg")
		var amb_stream: AudioStream = load(amb_path) as AudioStream
		if amb_stream != null and amb_stream != _amb_player.stream:
			_amb_player.stream = amb_stream
			_amb_player.play()
	if _music_player != null:
		var mus_path: String = "res://assets/audio/sw/music_noite_orquestral.ogg" if _time_idx >= 2 else "res://assets/audio/sw/music_dia_neural.ogg"
		var mus_stream: AudioStream = load(mus_path) as AudioStream
		if mus_stream != null and mus_stream != _music_player.stream:
			_music_player.stream = mus_stream
			_music_player.play()


func _cria_ceu() -> void:
	# Estrelas do hemisferio sul: campo procedural + Via Lactea + Cruz do Sul
	var star_shader := Shader.new()
	star_shader.code = """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never;
uniform float night_alpha : hint_range(0.0, 1.0) = 0.0;
uniform float time_s = 0.0;
varying vec3 dir_v;
float hash3(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}
float noise2(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash3(vec3(i, 7.0));
	float b = hash3(vec3(i + vec2(1.0, 0.0), 7.0));
	float c = hash3(vec3(i + vec2(0.0, 1.0), 7.0));
	float d = hash3(vec3(i + vec2(1.0, 1.0), 7.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
void vertex() {
	dir_v = normalize(VERTEX);
}
void fragment() {
	vec3 dir = normalize(dir_v);
	vec3 col = vec3(0.0);
	float alpha_acc = 0.0;
	if (dir.y >= -0.05) {
	vec3 cell = dir * 55.0;
	vec3 id = floor(cell);
	vec3 f = fract(cell) - 0.5;
	float h = hash3(id);
	float star = smoothstep(0.32, 0.0, length(f)) * step(0.992, h);
	star *= 0.75 + 0.25 * sin(time_s * (1.5 + h * 3.0) + h * 40.0);
	// Via Lactea: faixa inclinada com nebulosidade
	vec3 bn = normalize(vec3(0.45, 0.25, 0.86));
	float band = exp(-pow(dot(dir, bn) * 3.2, 2.0));
	float mw = band * (0.35 + 0.65 * noise2(dir.xz * 9.0 + dir.y * 5.0)) * 0.30;
	// Cruz do Sul: 5 estrelas brilhantes perto do polo sul celeste
	vec3 pole = normalize(vec3(0.15, -0.72, -0.67));
	vec3 t1 = normalize(cross(pole, vec3(0.0, 1.0, 0.0)));
	vec3 t2 = normalize(cross(pole, t1));
	vec3 crux = vec3(0.0);
	vec3 offs[5] = vec3[5](
		pole + t1 * 0.16, pole - t1 * 0.13, pole + t2 * 0.15,
		pole - t2 * 0.19, pole + (t1 + t2) * 0.06);
	for (int k = 0; k < 5; k++) {
		float dd = distance(dir, normalize(offs[k]));
		crux += vec3(0.9, 0.95, 1.0) * smoothstep(0.035, 0.0, dd) * 2.2;
	}
	col = vec3(0.85, 0.90, 1.0) * star * 1.4 + vec3(0.55, 0.62, 0.85) * mw + crux;
	alpha_acc = star + mw + crux.r;
	}
	ALBEDO = col;
	ALPHA = clamp(alpha_acc * night_alpha, 0.0, 1.0);
}
"""
	_stars_mat = ShaderMaterial.new()
	_stars_mat.shader = star_shader
	_stars_mat.render_priority = -10
	var ss := SphereMesh.new()
	ss.radius = 700.0
	ss.height = 1400.0
	ss.radial_segments = 32
	ss.rings = 16
	_stars = MeshInstance3D.new()
	_stars.name = "StarDome"
	_stars.mesh = ss
	_stars.material_override = _stars_mat
	_stars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_stars)

	# Nuvens: fbm em plano projetado, deriva com o vento, cobre na chuva
	var cloud_shader := Shader.new()
	cloud_shader.code = """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never;
uniform float cloud_alpha : hint_range(0.0, 1.0) = 0.0;
uniform float night_factor : hint_range(0.0, 1.0) = 0.0;
uniform float time_s = 0.0;
varying vec3 dir_v;
float hash2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x),
		mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.55;
	for (int k = 0; k < 5; k++) {
		v += a * vnoise(p);
		p *= 2.03;
		a *= 0.5;
	}
	return v;
}
void vertex() {
	dir_v = normalize(VERTEX);
}
void fragment() {
	vec3 dir = normalize(dir_v);
	vec3 col = vec3(0.0);
	float alpha_acc = 0.0;
	if (dir.y >= 0.02) {
		vec2 uv = dir.xz / (dir.y + 0.18) * 1.4 + vec2(time_s * 0.008, time_s * 0.003);
		float n = fbm(uv);
		float cov = smoothstep(0.72, 0.95, n + cloud_alpha * 0.35);
		vec3 day_col = mix(vec3(0.62, 0.65, 0.72), vec3(0.92, 0.94, 0.97), n);
		vec3 night_col = mix(vec3(0.05, 0.06, 0.10), vec3(0.13, 0.15, 0.22), n);
		col = mix(day_col, night_col, night_factor);
		alpha_acc = cov * cloud_alpha * smoothstep(0.02, 0.25, dir.y);
	}
	ALBEDO = col;
	ALPHA = alpha_acc;
}
"""
	_cloud_mat = ShaderMaterial.new()
	_cloud_mat.shader = cloud_shader
	_cloud_mat.render_priority = -9
	var cs := SphereMesh.new()
	cs.radius = 650.0
	cs.height = 1300.0
	cs.radial_segments = 32
	cs.rings = 16
	_clouds = MeshInstance3D.new()
	_clouds.name = "CloudDome"
	_clouds.mesh = cs
	_clouds.material_override = _cloud_mat
	_clouds.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_clouds)


func _cria_chuva() -> void:
	_rain = GPUParticles3D.new()
	_rain.name = "Rain"
	_rain.amount = 700
	_rain.lifetime = 0.9
	_rain.emitting = false
	_rain.visibility_aabb = AABB(Vector3(-25, -15, -25), Vector3(50, 30, 50))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(18, 2, 18)
	pm.direction = Vector3(0.12, -1.0, 0.03)
	pm.spread = 3.0
	pm.initial_velocity_min = 11.0
	pm.initial_velocity_max = 14.0
	pm.gravity = Vector3.ZERO
	_rain.process_material = pm
	var quad := QuadMesh.new()
	quad.size = Vector2(0.02, 0.55)
	var qm := StandardMaterial3D.new()
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.albedo_color = Color(0.75, 0.82, 0.95, 0.35)
	qm.no_depth_test = false
	quad.material = qm
	_rain.draw_pass_1 = quad
	add_child(_rain)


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
	if _hud == null:
		return
	var hh: int = int(_demo_hour)
	var mm: int = int((_demo_hour - float(hh)) * 60.0)
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var fase: float = float(tcm.call("get_moon_phase_strength")) if tcm != null else 0.0
	var fase_nome: String = "nova"
	if fase > 0.8:
		fase_nome = "cheia"
	elif fase > 0.3:
		fase_nome = "quarto"
	var clima: String = ["limpo", "nublado", "CHUVA"][_weather]
	_hud.text = "SW jogavel (GF5) — WASD mover · mouse camera · V voz da Clara · P clima · R ponto: %s · 1 DIA · 2 ENTARDECER · 3 NOITE · 4 MADRUGADA\n%02d:%02d · lua %s · %s" % [_view_name, hh, mm, fase_nome, clima]


## UPD-274: nucleo do complexo da Rodoviaria (pecas do Mestre, mesmas posicoes
## do builder oficial) sobre o lote canonico 7111 (centroide can. 1480,9/4215,3
## -> mundo -1019,1/1715,3; plataforma nivelada 43,9 m), eixo longo alinhado ao
## eixo NE da pegada (rotacao -45 graus). So o nucleo do terminal — o entorno
## completo da cena de teste nao e instanciado aqui (duplicaria ruas/casas GF5).
func _rod_inst(parent: Node3D, path: String, nome: String, pos: Vector3, rot_y: float = 0.0) -> void:
	var ps: PackedScene = load(path) as PackedScene
	if ps == null:
		push_warning("[SW] rodoviaria peca nao carregou: " + path)
		return
	var inst: Node3D = ps.instantiate() as Node3D
	inst.name = nome
	inst.position = pos
	inst.rotation.y = rot_y
	parent.add_child(inst)


func _cria_rodoviaria() -> void:
	var holder := Node3D.new()
	holder.name = "RodoviariaComplexo"
	holder.position = Vector3(-1019.1, 43.93, 1715.3)
	holder.rotation.y = -PI / 4.0
	add_child(holder)
	var term := "res://assets/models/goblin_scene_3d/uuh_bus_terminal_"
	_rod_inst(holder, term + "platform_02.glb", "TerminalPlatform", Vector3.ZERO)
	_rod_inst(holder, term + "building_01.glb", "TerminalBuilding", Vector3(-22, 0.42, -3.5))
	for k: int in range(4):
		_rod_inst(holder, term + "canopy_module_03.glb", "Canopy%d" % k, Vector3(4.5 + float(k) * 11.0, 0, 1.5))
		_rod_inst(holder, term + "bench_bin_04.glb", "Bench%d" % k, Vector3(4.5 + float(k) * 11.0, 0.42, 1.5))
	var lamp_spots: Array[Vector3] = [Vector3(-38, 0.42, 13.2), Vector3(-22, 0.42, 13.2), Vector3(-5, 0.42, 9.3), Vector3(42.8, 0.42, 9.0)]
	for i: int in range(lamp_spots.size()):
		_rod_inst(holder, term + "lamp_post_05.glb", "LampPost%d" % i, lamp_spots[i], float(i) * 0.7)
	_rod_inst(holder, "res://assets/models/goblin_scene_3d/onibus_rodoviario_t2.glb", "VehicleBus", Vector3(17.2, 0.09, 11.6), PI * 0.5)


func _teleport_view(idx: int) -> void:
	_view_idx = idx
	var vp: Array = VIEWPOINTS[idx]
	var xz: Vector2 = vp[0] as Vector2
	_view_name = String(vp[2])
	if _player == null:
		return
	var ty: float = _terrain_y_at(xz)
	var dest := Vector3(xz.x, ty + 0.1, xz.y)
	_player.set("velocity", Vector3.ZERO)
	_player.global_position = dest
	_player.rotation.y = float(vp[1])
	for fol_name: String in ["DimitriWolf", "LucreciaV2"]:
		var fol: Node = get_node_or_null(fol_name)
		if fol is Node3D:
			(fol as Node3D).global_position = dest + Vector3(2.6 if fol_name == "DimitriWolf" else -2.6, 0.0, 0.8)
	_atualiza_hud()


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k: int = (event as InputEventKey).keycode
		if k == KEY_V and _voice_player != null:
			_voice_player.play()
			return
		if k == KEY_R:
			_teleport_view((_view_idx + 1) % VIEWPOINTS.size())
			return
		if k == KEY_P:
			_weather = (_weather + 1) % 3
			_weather_timer = 0.0
			if _rain != null:
				_rain.emitting = _weather == 2
			_troca_audio_periodo()
			_atualiza_hud()
			return
		var idx: int = -1
		match k:
			KEY_1: idx = 0
			KEY_2: idx = 1
			KEY_3: idx = 2
			KEY_4: idx = 3
		if idx >= 0:
			_time_idx = idx
			_demo_hour = float(TIMES[idx][0])
			_last_hour_int = int(_demo_hour)
			var tcm: Node = get_node_or_null("/root/TimeCycleManager")
			if tcm != null:
				tcm.call("set_visual_time", int(TIMES[idx][0]), int(TIMES[idx][1]), true)
			_troca_audio_periodo()
			_atualiza_hud()
