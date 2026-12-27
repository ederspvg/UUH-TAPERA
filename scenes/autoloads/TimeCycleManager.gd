extends Node
## Controla Ciclo Dia/Noite, Horas (ex: prisão de 2h) e Fases da Lua (Lua Cheia).

enum Period { DIA, ENTARDECER, NOITE, MADRUGADA }

const PERIOD_NAMES: Array[String] = ["Dia", "Entardecer", "Noite", "Madrugada"]
const MOON_PHASES: Array[String] = ["Lua Nova", "Quarto Crescente", "Lua Cheia", "Quarto Minguante"]

var current_period: int = Period.NOITE
var current_hour: int = 21
var day_count: int = 1
var force_full_moon: bool = false


func get_period_name() -> String:
	return PERIOD_NAMES[clampi(current_period, 0, PERIOD_NAMES.size() - 1)]


func get_moon_phase_name() -> String:
	if force_full_moon:
		return "Lua Cheia"
	return MOON_PHASES[(day_count - 1) % MOON_PHASES.size()]


func is_full_moon() -> bool:
	return force_full_moon or (((day_count - 1) % MOON_PHASES.size()) == 2)


func is_night_or_late() -> bool:
	return current_period == Period.NOITE or current_period == Period.MADRUGADA


func is_dimitri_cursed_active(character_id: String) -> bool:
	return character_id == "dimitri_guerra" and is_full_moon() and is_night_or_late()


func advance_period() -> void:
	current_period = (current_period + 1) % 4
	match current_period:
		Period.DIA:
			day_count += 1
			current_hour = 9
		Period.ENTARDECER:
			current_hour = 17
		Period.NOITE:
			current_hour = 21
		Period.MADRUGADA:
			current_hour = 2
	_emit_update()


func advance_hours(hours: int) -> void:
	var total: int = current_hour + hours
	while total >= 24:
		total -= 24
		day_count += 1
	current_hour = total
	if current_hour >= 6 and current_hour < 16:
		current_period = Period.DIA
	elif current_hour >= 16 and current_hour < 19:
		current_period = Period.ENTARDECER
	elif current_hour >= 19 or current_hour < 1:
		current_period = Period.NOITE
	else:
		current_period = Period.MADRUGADA
	_emit_update()


func _emit_update() -> void:
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"period_changed"):
		eb.emit_signal(&"period_changed", get_period_name(), is_full_moon())


# --- Camada visual ceu/sol/lua (UPD-074, pedido do Mestre) ---
# Reutilizavel pelo ciclo dia/noite: sol e lua direcionais + ceu procedural
# dirigidos por current_hour/day_count; energia da lua segue a fase (cheia forte).
# A logica acima (periodos/lua/maldicao) permanece a fonte da verdade.

var _sun: DirectionalLight3D = null
var _moon: DirectionalLight3D = null
var _sky_mat: ProceduralSkyMaterial = null
var _world_env: WorldEnvironment = null
var _visual_hour: float = 21.0


func _ready() -> void:
	_visual_hour = float(current_hour)
	_sun = DirectionalLight3D.new()
	_sun.name = "SunLight"
	_sun.shadow_enabled = true
	add_child(_sun)
	_moon = DirectionalLight3D.new()
	_moon.name = "MoonLight"
	_moon.light_color = Color(0.62, 0.72, 0.95)
	_moon.shadow_enabled = false
	add_child(_moon)
	_apply_visuals()


func _process(delta: float) -> void:
	var diff: float = wrapf(float(current_hour) - _visual_hour, -12.0, 12.0)
	if absf(diff) > 0.01:
		_visual_hour = wrapf(_visual_hour + clampf(diff, -delta * 3.0, delta * 3.0), 0.0, 24.0)
	_apply_visuals()


func get_moon_phase_strength() -> float:
	# 0=Nova (fraca), 1=Quarto Crescente, 2=Cheia (forte), 3=Quarto Minguante
	if force_full_moon:
		return 1.0
	var idx: int = (day_count - 1) % MOON_PHASES.size()
	return [0.08, 0.45, 1.0, 0.45][idx]


func set_visual_time(hour: int, period: int, snap: bool = true) -> void:
	current_hour = hour
	current_period = period
	if snap:
		_visual_hour = float(hour)
	_apply_visuals()
	_emit_update()


func ensure_world_environment(parent: Node) -> WorldEnvironment:
	if _world_env != null and is_instance_valid(_world_env):
		if _world_env.get_parent() != parent:
			_world_env.reparent(parent)
		return _world_env
	if _sky_mat == null:
		_sky_mat = ProceduralSkyMaterial.new()
	var sky: Sky = Sky.new()
	sky.sky_material = _sky_mat
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.65
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	_world_env = WorldEnvironment.new()
	_world_env.name = "CycleWorldEnvironment"
	_world_env.environment = env
	parent.add_child(_world_env)
	_apply_visuals()
	return _world_env


func _apply_visuals() -> void:
	if _sun == null:
		return
	var h: float = _visual_hour
	var sun_t: float = clampf((h - 6.0) / 12.0, 0.0, 1.0)
	var elev: float = sin(sun_t * PI)
	var day_factor: float = clampf(elev * 1.6, 0.0, 1.0)
	var night_factor: float = 1.0 - day_factor
	_sun.rotation_degrees = Vector3(-elev * 75.0 - 5.0, lerpf(-95.0, 95.0, sun_t), 0.0)
	_sun.light_energy = 1.35 * day_factor
	_sun.light_color = Color(1.0, lerpf(0.72, 0.95, day_factor), lerpf(0.55, 0.88, day_factor))
	var moon_t: float = clampf(((h + 6.0) if h < 12.0 else (h - 18.0)) / 12.0, 0.0, 1.0)
	_moon.rotation_degrees = Vector3(-50.0, lerpf(80.0, -80.0, moon_t), 0.0)
	_moon.light_energy = 0.45 * get_moon_phase_strength() * night_factor
	if _sky_mat != null:
		_update_sky_colors(h)


func _update_sky_colors(h: float) -> void:
	# Stops [hora, topo, horizonte, fundo, horizonte_chao, densidade_neblina]
	var stops: Array = [
		[0.0, Color(0.015, 0.03, 0.08), Color(0.05, 0.08, 0.16), Color(0.01, 0.012, 0.02), Color(0.04, 0.05, 0.09), 0.018],
		[6.5, Color(0.10, 0.20, 0.42), Color(0.85, 0.55, 0.35), Color(0.05, 0.04, 0.05), Color(0.35, 0.25, 0.22), 0.006],
		[10.0, Color(0.20, 0.42, 0.78), Color(0.62, 0.76, 0.90), Color(0.10, 0.11, 0.10), Color(0.45, 0.52, 0.55), 0.0015],
		[16.0, Color(0.20, 0.40, 0.74), Color(0.66, 0.74, 0.86), Color(0.10, 0.11, 0.10), Color(0.45, 0.52, 0.55), 0.0018],
		[18.5, Color(0.12, 0.18, 0.38), Color(0.92, 0.50, 0.28), Color(0.04, 0.03, 0.04), Color(0.30, 0.20, 0.18), 0.008],
		[21.0, Color(0.015, 0.03, 0.08), Color(0.05, 0.08, 0.16), Color(0.01, 0.012, 0.02), Color(0.04, 0.05, 0.09), 0.018],
		[24.0, Color(0.015, 0.03, 0.08), Color(0.05, 0.08, 0.16), Color(0.01, 0.012, 0.02), Color(0.04, 0.05, 0.09), 0.018],
	]
	var a: Array = stops[0]
	var b: Array = stops[stops.size() - 1]
	for i: int in range(stops.size() - 1):
		if h >= float(stops[i][0]) and h <= float(stops[i + 1][0]):
			a = stops[i]
			b = stops[i + 1]
			break
	var span: float = maxf(float(b[0]) - float(a[0]), 0.001)
	var t: float = clampf((h - float(a[0])) / span, 0.0, 1.0)
	_sky_mat.sky_top_color = (a[1] as Color).lerp(b[1] as Color, t)
	_sky_mat.sky_horizon_color = (a[2] as Color).lerp(b[2] as Color, t)
	_sky_mat.ground_bottom_color = (a[3] as Color).lerp(b[3] as Color, t)
	_sky_mat.ground_horizon_color = (a[4] as Color).lerp(b[4] as Color, t)
	if _world_env != null and _world_env.environment != null:
		_world_env.environment.fog_density = lerpf(float(a[5]), float(b[5]), t)
		_world_env.environment.fog_light_color = _sky_mat.sky_horizon_color
