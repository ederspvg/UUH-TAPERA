class_name TerrainLoader
extends Node3D
## Carrega heightmap 16-bit e splatmap (RGB) em Terrain3D v1.1.0+ com colisão e texturas 512px.

@export var zone_key: String = "z01_cidade_osasco"
@export var world_size: float = 256.0
@export var max_height: float = 28.0
@export var region_pixels: int = 512

var terrain: Node = null
var _fallback_height_img: Image = null
static var _shared_assets: Object = null  # UPD-081: re-registrar assets a cada build gera colisao de IDs


func build_terrain() -> Node:
	if terrain != null and is_instance_valid(terrain):
		terrain.queue_free()
		terrain = null

	var height_path: String = "res://assets/terrain/%s_height16.png" % zone_key
	var splat_path: String = "res://assets/terrain/%s_splat.png" % zone_key
	var h_src: Image = _load_image_safe(height_path)
	var s_src: Image = _load_image_safe(splat_path)
	if h_src == null:
		push_error("[TerrainLoader] Heightmap ausente: " + height_path)
		return null

	if h_src.get_width() != region_pixels or h_src.get_height() != region_pixels:
		h_src.resize(region_pixels, region_pixels, Image.INTERPOLATE_BILINEAR)
	if s_src != null and (s_src.get_width() != region_pixels or s_src.get_height() != region_pixels):
		s_src.resize(region_pixels, region_pixels, Image.INTERPOLATE_BILINEAR)
	_fallback_height_img = h_src

	if not ClassDB.class_exists(&"Terrain3D"):
		push_error("[TerrainLoader] Terrain3D GDExtension não carregado!")
		return null

	var t3d: Node = ClassDB.instantiate(&"Terrain3D") as Node
	t3d.name = "Terrain3D"
	t3d.set(&"region_size", 512)
	t3d.set(&"vertex_spacing", world_size / float(region_pixels))
	add_child(t3d)
	terrain = t3d

	var rf_height: Image = Image.create(region_pixels, region_pixels, false, Image.FORMAT_RF)
	var rf_control: Image = Image.create(region_pixels, region_pixels, false, Image.FORMAT_RF)
	var has_util: bool = ClassDB.class_exists(&"Terrain3DUtil")

	for y: int in range(region_pixels):
		for x: int in range(region_pixels):
			var h_norm: float = h_src.get_pixel(x, y).r
			rf_height.set_pixel(x, y, Color(h_norm * max_height, 0.0, 0.0, 1.0))

			var ctrl_float: float = 0.0
			if s_src != null and has_util:
				var sp: Color = s_src.get_pixel(x, y)
				var base_id: int = 0
				var over_id: int = 1
				var blend_val: int = clampi(int(round(sp.g * 255.0)), 0, 255)
				if sp.b > sp.g and sp.b > 0.25:
					over_id = 2
					blend_val = clampi(int(round(sp.b * 255.0)), 0, 255)
				var bits: int = Terrain3DUtil.enc_base(base_id) | Terrain3DUtil.enc_overlay(over_id) | Terrain3DUtil.enc_blend(blend_val) | Terrain3DUtil.enc_auto(false)
				ctrl_float = Terrain3DUtil.as_float(bits)
			rf_control.set_pixel(x, y, Color(ctrl_float, 0.0, 0.0, 1.0))

	var data_obj: Object = t3d.get(&"data") as Object
	if data_obj != null and data_obj.has_method(&"import_images"):
		var offset: Vector3 = Vector3(-world_size * 0.5, 0.0, -world_size * 0.5)
		data_obj.call(&"import_images", [rf_height, rf_control, null], offset, 0.0, 1.0)

	_configure_assets(t3d)
	_enable_collision(t3d)
	return t3d


func get_ground_height(world_x: float, world_z: float) -> float:
	# UPD-079: o get_height nativo do Terrain3D crashou o processo (falha nativa)
	# quando chamado pelo scatter logo apos import_images — medido em sonda.
	# O fallback abaixo amostra o MESMO heightmap 16-bit, entao as alturas coincidem.
	if _fallback_height_img != null:
		var u: float = clampf(world_x / world_size + 0.5, 0.0, 1.0)
		var v: float = clampf(world_z / world_size + 0.5, 0.0, 1.0)
		var px: int = clampi(int(round(u * float(region_pixels - 1))), 0, region_pixels - 1)
		var py: int = clampi(int(round(v * float(region_pixels - 1))), 0, region_pixels - 1)
		return _fallback_height_img.get_pixel(px, py).r * max_height
	return 0.0


func _configure_assets(t3d: Node) -> void:
	if not ClassDB.class_exists(&"Terrain3DAssets") or not ClassDB.class_exists(&"Terrain3DTextureAsset"):
		return
	if _shared_assets != null:
		t3d.set(&"assets", _shared_assets)
		return
	var assets_obj: Object = ClassDB.instantiate(&"Terrain3DAssets") as Object
	var slots: Array[Array] = [
		["Mata", "res://assets/textures/forest_mud_albedo.png", "res://assets/textures/forest_mud_normal.png", 0.14],
		["Estrada", "res://assets/textures/cobble_road_albedo.png", "res://assets/textures/cobble_road_normal.png", 0.22],
		["Rocha", "res://assets/textures/concrete_mold_albedo.png", "res://assets/textures/concrete_mold_normal.png", 0.18],
	]
	var tex_list: Array = []
	for idx: int in range(slots.size()):
		var entry: Array = slots[idx]
		var ta: Resource = ClassDB.instantiate(&"Terrain3DTextureAsset") as Resource
		if ta == null:
			continue
		ta.set(&"name", entry[0])
		# UPD-081: a propriedade real e' "id" (texture_id era no-op silencioso -> colisoes).
		ta.set(&"id", idx)
		ta.set(&"uv_scale", float(entry[3]))
		var alb: Texture2D = load(entry[1]) as Texture2D
		var nrm: Texture2D = load(entry[2]) as Texture2D
		if alb != null:
			ta.set(&"albedo_texture", alb)
		if nrm != null:
			ta.set(&"normal_texture", nrm)
		tex_list.append(ta)

	assets_obj.set(&"texture_list", tex_list)
	_shared_assets = assets_obj
	t3d.set(&"assets", assets_obj)


func _enable_collision(t3d: Node) -> void:
	var col_obj: Object = t3d.get(&"collision") as Object
	if col_obj != null:
		col_obj.set(&"mode", 1)
	if t3d.has_method(&"update_collision"):
		t3d.call(&"update_collision")


func _load_image_safe(res_path: String) -> Image:
	var abs_path: String = ProjectSettings.globalize_path(res_path)
	if FileAccess.file_exists(abs_path):
		return Image.load_from_file(abs_path)
	var tex: Texture2D = load(res_path) as Texture2D
	return tex.get_image() if tex != null else null
