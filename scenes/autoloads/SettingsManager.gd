extends Node
## Gerencia preferências de áudio, acessibilidade e escala de resolução (Intel Iris Xe).

const SETTINGS_PATH: String = "user://uuh_settings.cfg"

var master_volume: float = 0.9
var music_volume: float = 0.75
var sfx_volume: float = 0.85
var mouse_sensitivity: float = 1.0
var invert_y: bool = false
var head_bob_enabled: bool = true
var reduce_flashes: bool = false
var resolution_scale: float = 1.0 # 1.0, 0.85 ou 0.70 para Intel Iris Xe


func _ready() -> void:
	load_settings()
	apply_settings()


func save_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	cfg.set_value("audio", "master_volume", master_volume)
	cfg.set_value("audio", "music_volume", music_volume)
	cfg.set_value("audio", "sfx_volume", sfx_volume)
	cfg.set_value("controls", "mouse_sensitivity", mouse_sensitivity)
	cfg.set_value("controls", "invert_y", invert_y)
	cfg.set_value("accessibility", "head_bob_enabled", head_bob_enabled)
	cfg.set_value("accessibility", "reduce_flashes", reduce_flashes)
	cfg.set_value("graphics", "resolution_scale", resolution_scale)
	cfg.save(SETTINGS_PATH)


func load_settings() -> void:
	var cfg: ConfigFile = ConfigFile.new()
	if cfg.load(SETTINGS_PATH) != OK:
		return
	master_volume = float(cfg.get_value("audio", "master_volume", master_volume))
	music_volume = float(cfg.get_value("audio", "music_volume", music_volume))
	sfx_volume = float(cfg.get_value("audio", "sfx_volume", sfx_volume))
	mouse_sensitivity = float(cfg.get_value("controls", "mouse_sensitivity", mouse_sensitivity))
	invert_y = bool(cfg.get_value("controls", "invert_y", invert_y))
	head_bob_enabled = bool(cfg.get_value("accessibility", "head_bob_enabled", head_bob_enabled))
	reduce_flashes = bool(cfg.get_value("accessibility", "reduce_flashes", reduce_flashes))
	resolution_scale = clampf(float(cfg.get_value("graphics", "resolution_scale", resolution_scale)), 0.5, 1.0)


func apply_settings() -> void:
	if get_viewport() != null:
		get_viewport().scaling_3d_scale = resolution_scale
	var master_idx: int = AudioServer.get_bus_index(&"Master")
	if master_idx >= 0:
		AudioServer.set_bus_volume_db(master_idx, linear_to_db(maxf(master_volume, 0.001)))
