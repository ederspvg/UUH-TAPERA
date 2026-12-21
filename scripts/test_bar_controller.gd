extends Node3D
## Cena de teste do shader UUH Noir (bar-rock underground).
## Controles: arrastar orbita a camera (azimute+altura), roda da zoom ate o rosto,
## T/G movem o alvo da camera, clique duplo reseta a vista, Q/E orbitam as luzes,
## R/F sobem/descem a elevacao delas, 1-5 presets de luz, H tinta/hachura,
## O outline, P salva screenshot em user://.

const SHADER_PATH := "res://assets/shaders/uuh_noir_toon.gdshader"
const OUTLINE_PATH := "res://assets/shaders/uuh_noir_outline.gdshader"
const TARGET := Vector3(0.0, 1.1, 0.0)

var _char_pivot: Node3D
var _dim_pivot: Node3D
var _clara_pivot: Node3D
var _kitsune_pivot: Node3D
var _cam: Camera3D
var _key: SpotLight3D
var _rim: SpotLight3D
var _fill: SpotLight3D
var _env: Environment
var _hud: Label
var _mats: Array[ShaderMaterial] = []
var _outline_mat: ShaderMaterial

var _az: float = 0.7
var _el: float = 0.85
var _dist: float = 5.2
# Camera orbitavel: arrastar orbita (azimute+altura), roda aproxima ate o rosto,
# T/G sobem/descem o alvo da camera, clique duplo reseta a vista.
var _cam_az: float = 0.15
var _cam_el: float = 0.32
var _cam_target: Vector3 = TARGET
var _preset: int = 1
var _ink_on: bool = true
var _outline_on: bool = true

const PRESETS := {
	1: {"name": "Neon Completo", "key": Color(1.0, 0.2, 0.75), "key_e": 3.4, "rim": Color(0.15, 0.85, 1.0), "rim_e": 5.0, "fill": Color(0.25, 0.35, 1.0), "fill_e": 2.2, "amb": Color(0.10, 0.08, 0.22), "amb_e": 0.15, "bg": Color(0.02, 0.01, 0.05)},
	2: {"name": "Magenta Só", "key": Color(1.0, 0.2, 0.75), "key_e": 5.0, "rim": Color(0.15, 0.85, 1.0), "rim_e": 0.0, "fill": Color(0.25, 0.35, 1.0), "fill_e": 0.0, "amb": Color(0.10, 0.08, 0.22), "amb_e": 0.20, "bg": Color(0.02, 0.01, 0.05)},
	3: {"name": "Ciano Só", "key": Color(0.15, 0.85, 1.0), "key_e": 5.0, "rim": Color(1.0, 0.2, 0.75), "rim_e": 0.0, "fill": Color(0.25, 0.35, 1.0), "fill_e": 0.0, "amb": Color(0.05, 0.12, 0.22), "amb_e": 0.20, "bg": Color(0.01, 0.02, 0.05)},
	4: {"name": "Bar Quente", "key": Color(1.0, 0.62, 0.25), "key_e": 3.6, "rim": Color(0.15, 0.85, 1.0), "rim_e": 1.6, "fill": Color(1.0, 0.45, 0.15), "fill_e": 1.4, "amb": Color(0.22, 0.14, 0.08), "amb_e": 0.40, "bg": Color(0.05, 0.03, 0.02)},
	5: {"name": "Neutro (leitura do shader)", "key": Color(1.0, 1.0, 1.0), "key_e": 2.2, "rim": Color(0.95, 0.62, 0.25), "rim_e": 1.1, "fill": Color(0.75, 0.82, 1.0), "fill_e": 1.0, "amb": Color(0.45, 0.48, 0.60), "amb_e": 0.18, "bg": Color(0.05, 0.06, 0.09)},
}


func _ready() -> void:
	_char_pivot = get_node_or_null("CharPivot") as Node3D
	_dim_pivot = get_node_or_null("DimitriPivot") as Node3D
	_clara_pivot = get_node_or_null("ClaraPivot") as Node3D
	_kitsune_pivot = get_node_or_null("KitsunePivot") as Node3D
	_cam = get_node_or_null("Camera3D") as Camera3D
	_key = get_node_or_null("LightRig/KeyLight") as SpotLight3D
	_rim = get_node_or_null("LightRig/RimLight") as SpotLight3D
	_fill = get_node_or_null("LightRig/FillLight") as SpotLight3D
	var we := get_node_or_null("WorldEnvironment") as WorldEnvironment
	_env = we.environment if we != null else null
	_hud = get_node_or_null("HUDLayer/HUDLabel") as Label
	_apply_shader_to_char()
	_apply_preset(_preset)
	_update_lights()
	_update_cam()
	_refresh_hud()


func _apply_shader_to_char() -> void:
	var roots: Array[Node] = []
	if _char_pivot != null:
		roots.append(_char_pivot)
	if _dim_pivot != null:
		roots.append(_dim_pivot)
	if _clara_pivot != null:
		roots.append(_clara_pivot)
	if _kitsune_pivot != null:
		roots.append(_kitsune_pivot)
	if roots.is_empty():
		return
	var toon: Shader = load(SHADER_PATH) as Shader
	var outline: Shader = load(OUTLINE_PATH) as Shader
	if toon == null:
		push_error("[TestBar] uuh_noir_toon nao carregou")
		return
	_outline_mat = ShaderMaterial.new()
	_outline_mat.shader = outline
	_outline_mat.set_shader_parameter("outline_width", 0.0020)
	var flat_img := Image.create(4, 4, false, Image.FORMAT_RGB8)
	flat_img.fill(Color(1, 1, 1))
	var flat_white: Texture2D = ImageTexture.create_from_image(flat_img)
	var all_nodes: Array = []
	for r in roots:
		all_nodes.append_array(r.find_children("*", "MeshInstance3D", true, false))
	for node in all_nodes:
		var mi := node as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for s in range(mi.mesh.get_surface_count()):
			var original: Material = mi.mesh.surface_get_material(s)
			var mat := ShaderMaterial.new()
			mat.shader = toon
			mat.next_pass = _outline_mat if _outline_on else null
			mat.set_shader_parameter("rim_color", Color(0.95, 0.62, 0.25, 1.0))
			mat.set_shader_parameter("rim_intensity", 1.3)
			mat.set_shader_parameter("shadow_threshold", 0.34)
			mat.set_shader_parameter("shadow_smoothness", 0.05)
			mat.set_shader_parameter("hatch_strength", 0.85)
			mat.set_shader_parameter("hatch_scale", 1.0)
			mat.set_shader_parameter("hatch_width", 0.20)
			mat.set_shader_parameter("ink_strength", 0.55)
			var nm: String = node.name.to_lower()
			if nm.contains("eyebrow") or nm.contains("eye") or nm.contains("teeth") or nm.contains("eyelash"):
				mat.set_shader_parameter("ink_exempt", 1.0)
				mat.set_shader_parameter("hatch_strength", 0.0)
			var albedo_tex: Texture2D = flat_white
			var rough_tex: Texture2D = flat_white
			var tint := Color(1, 1, 1, 1)
			if original is StandardMaterial3D:
				var std := original as StandardMaterial3D
				if std.albedo_texture != null:
					albedo_tex = std.albedo_texture
				if std.roughness_texture != null:
					rough_tex = std.roughness_texture
				if std.normal_texture != null:
					mat.set_shader_parameter("normal_texture", std.normal_texture)
				tint = std.albedo_color
			mat.set_shader_parameter("albedo_texture", albedo_tex)
			mat.set_shader_parameter("roughness_texture", rough_tex)
			mat.set_shader_parameter("albedo_tint", tint)
			mi.set_surface_override_material(s, mat)
			_mats.append(mat)


func _sphere(az: float, el: float, radius: float) -> Vector3:
	return TARGET + Vector3(
		cos(el) * sin(az) * radius,
		sin(el) * radius,
		cos(el) * cos(az) * radius
	)


func _update_lights() -> void:
	if _key != null:
		_key.global_position = _sphere(_az, _el, 4.5)
		_key.look_at(TARGET, Vector3.UP)
	if _rim != null:
		_rim.global_position = _sphere(_az + 2.6, _el * 0.8, 4.5)
		_rim.look_at(TARGET, Vector3.UP)
	if _fill != null:
		_fill.global_position = _sphere(_az - 2.2, 0.25, 4.0)
		_fill.look_at(TARGET, Vector3.UP)


func _update_cam() -> void:
	if _cam == null:
		return
	var offset := Vector3(
		cos(_cam_el) * sin(_cam_az),
		sin(_cam_el),
		cos(_cam_el) * cos(_cam_az)
	) * _dist
	_cam.global_position = _cam_target + offset
	_cam.look_at(_cam_target, Vector3.UP)


func _reset_cam() -> void:
	_cam_az = 0.15
	_cam_el = 0.32
	_dist = 5.2
	_cam_target = TARGET
	_update_cam()


func _apply_preset(idx: int) -> void:
	_preset = idx
	var p: Dictionary = PRESETS[idx]
	if _key != null:
		_key.light_color = p["key"]
		_key.light_energy = p["key_e"]
	if _rim != null:
		_rim.light_color = p["rim"]
		_rim.light_energy = p["rim_e"]
	if _fill != null:
		_fill.light_color = p["fill"]
		_fill.light_energy = p["fill_e"]
	if _env != null:
		_env.ambient_light_color = p["amb"]
		_env.ambient_light_energy = p["amb_e"]
		_env.background_color = p["bg"]


func _toggle_ink() -> void:
	_ink_on = not _ink_on
	for mat in _mats:
		mat.set_shader_parameter("ink_strength", 0.55 if _ink_on else 0.0)
		mat.set_shader_parameter("hatch_strength", 0.85 if _ink_on else 0.0)


func _toggle_outline() -> void:
	_outline_on = not _outline_on
	for mat in _mats:
		mat.next_pass = _outline_mat if _outline_on else null


func _refresh_hud() -> void:
	if _hud == null:
		return
	var pname: String = PRESETS[_preset]["name"]
	_hud.text = "UUH Noir — cena de teste (bar underground)\nPreset luz [%d] %s | tinta %s | outline %s\nArraste: orbita a camera | Roda: zoom (ate o rosto)\nT/G: alvo da camera sobe/desce | Clique duplo: reseta a vista\nQ/E: orbitam as luzes | R/F: altura das luzes\n1-5: presets de luz | H: tinta/hachura | O: outline | P: screenshot" % [
		_preset, pname, "ON" if _ink_on else "OFF", "ON" if _outline_on else "OFF"
	]


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		_cam_az += event.relative.x * 0.01
		_cam_el = clampf(_cam_el - event.relative.y * 0.008, -0.25, 1.45)
		_update_cam()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			_dist = clampf(_dist - 0.25, 0.35, 6.0)
			_update_cam()
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_dist = clampf(_dist + 0.25, 0.35, 6.0)
			_update_cam()
		elif event.button_index == MOUSE_BUTTON_LEFT and event.double_click:
			_reset_cam()
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5:
				_apply_preset(int(event.keycode - KEY_1) + 1)
				_refresh_hud()
			KEY_Q:
				_az -= 0.18
				_update_lights()
			KEY_E:
				_az += 0.18
				_update_lights()
			KEY_R:
				_el = clampf(_el + 0.12, 0.08, 1.35)
				_update_lights()
			KEY_F:
				_el = clampf(_el - 0.12, 0.08, 1.35)
				_update_lights()
			KEY_T:
				_cam_target.y = clampf(_cam_target.y + 0.12, 0.2, 1.85)
				_update_cam()
			KEY_G:
				_cam_target.y = clampf(_cam_target.y - 0.12, 0.2, 1.85)
				_update_cam()
			KEY_H:
				_toggle_ink()
				_refresh_hud()
			KEY_O:
				_toggle_outline()
				_refresh_hud()
			KEY_P:
				var img: Image = get_viewport().get_texture().get_image()
				var path: String = "user://test_shader_bar.png"
				img.save_png(path)
				print("[TestBar] screenshot salvo em ", path)
