@tool
extends Node3D
## Aplica o par UUH Noir (uuh_noir_toon + uuh_noir_outline via next_pass) em lote
## nos MeshInstance3D da cena editada, sem modificar os recursos originais.
## Uso: anexe a um no da cena, ajuste os exports e clique em "Aplicar UUH Noir"
## no Inspector. Alternativa: EditorScript chamando apply_recursive(root).

@export_range(0.01, 0.5, 0.01) var shadow_smoothness: float = 0.12
@export_range(0.0, 1.0, 0.01) var shadow_threshold: float = 0.45
@export_range(0.0, 5.0, 0.05) var rim_intensity: float = 1.2
@export_range(0.0, 1.0, 0.01) var hatch_strength: float = 0.85
@export_range(0.5, 4.0, 0.05) var hatch_scale: float = 1.0
@export_range(0.02, 0.4, 0.01) var hatch_width: float = 0.20
@export_range(0.0, 1.5, 0.05) var ink_strength: float = 0.55
@export_range(0.0, 0.01, 0.0005) var outline_width: float = 0.0025
@export var apply_on_ready: bool = false

@export_tool_button("Aplicar UUH Noir") var _apply_button: Callable = apply_recursive


func _ready() -> void:
	if apply_on_ready:
		apply_recursive()


func apply_recursive(root: Node = null) -> void:
	var target: Node = root
	if target == null:
		target = get_tree().edited_scene_root if Engine.is_editor_hint() else self
	if target == null:
		push_warning("[UUH Noir] Nenhuma cena para aplicar (abra uma cena no editor).")
		return

	var main_shader: Shader = load("res://assets/shaders/uuh_noir_toon.gdshader") as Shader
	var outline_shader: Shader = load("res://assets/shaders/uuh_noir_outline.gdshader") as Shader
	if main_shader == null or outline_shader == null:
		push_error("[UUH Noir] Shaders uuh_noir_* nao encontrados em res://assets/shaders/.")
		return

	var outline_mat := ShaderMaterial.new()
	outline_mat.shader = outline_shader
	outline_mat.set_shader_parameter("outline_width", outline_width)

	var flat_img := Image.create(4, 4, false, Image.FORMAT_RGB8)
	flat_img.fill(Color(1, 1, 1))
	var flat_white: Texture2D = ImageTexture.create_from_image(flat_img)

	var applied: int = 0
	for node in target.find_children("*", "MeshInstance3D", true, false):
		var mi := node as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		for s in range(mi.mesh.get_surface_count()):
			# Ler sempre o material da malha (nunca o override de uma aplicacao anterior,
			# senao reaplicar perde as texturas originais).
			var original: Material = mi.mesh.surface_get_material(s)
			# UPD-094: superficies alpha (decal/cobogo/guilhotina/fronda em MASK)
			# ficam de fora — o shader noir e opaco e viraria caixa preta.
			if original is StandardMaterial3D and (original as StandardMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var mat := ShaderMaterial.new()
			mat.shader = main_shader
			mat.next_pass = outline_mat
			mat.set_shader_parameter("shadow_smoothness", shadow_smoothness)
			mat.set_shader_parameter("shadow_threshold", shadow_threshold)
			mat.set_shader_parameter("rim_intensity", rim_intensity)
			mat.set_shader_parameter("hatch_strength", hatch_strength)
			mat.set_shader_parameter("hatch_scale", hatch_scale)
			mat.set_shader_parameter("hatch_width", hatch_width)
			mat.set_shader_parameter("ink_strength", ink_strength)
			# Olhos/sobrancelhas/dentes ficam isentos de tinta e hachura (leitura limpa neles).
			var _nm: String = node.name.to_lower()
			if _nm.contains("eyebrow") or _nm.contains("eye") or _nm.contains("teeth") or _nm.contains("eyelash"):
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
			applied += 1
	print("[UUH Noir] superficies com material aplicado: ", applied)
