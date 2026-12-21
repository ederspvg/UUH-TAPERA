class_name FloraScatter
extends Node3D
## Instancia Mata Atlântica (árvores e samambaias) via MultiMeshInstance3D sobre o terreno.

@export var meta_json_path: String = "res://assets/terrain/z01_cidade_osasco_meta.json"
@export var max_trees: int = 240
@export var fern_count: int = 140


func scatter_from_meta(terrain_loader: TerrainLoader) -> void:
	for child: Node in get_children():
		child.queue_free()
	if not FileAccess.file_exists(meta_json_path):
		push_warning("[FloraScatter] Meta JSON não encontrado: " + meta_json_path)
		return
	var file: FileAccess = FileAccess.open(meta_json_path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not (parsed is Dictionary):
		return
	var spawns: Array = (parsed as Dictionary).get("tree_spawns", [])
	if spawns.is_empty():
		return

	var tree_paths: Array[String] = [
		"res://assets/models/flora/tree_atlantic_v1.glb",
		"res://assets/models/flora/tree_atlantic_v2.glb",
		"res://assets/models/flora/tree_atlantic_v3.glb",
	]
	var buckets: Array[Array] = [[], [], []]
	for i: int in range(mini(spawns.size(), max_trees)):
		var pt: Dictionary = spawns[i] as Dictionary
		var wx: float = float(pt.get("x", 0.0))
		var wz: float = float(pt.get("z", 0.0))
		var wy: float = terrain_loader.get_ground_height(wx, wz) - 0.15
		var s: float = float(pt.get("scale", 1.0))
		var ry: float = float(pt.get("rot_y", 0.0))
		buckets[i % 3].append(Transform3D(Basis(Vector3.UP, ry).scaled(Vector3(s, s, s)), Vector3(wx, wy, wz)))

	for v_idx: int in range(3):
		_create_multimesh_batch("Trees_V%d" % (v_idx + 1), tree_paths[v_idx], buckets[v_idx], true)

	var fern_xforms: Array = []
	for i: int in range(mini(spawns.size(), fern_count)):
		var pt: Dictionary = spawns[i] as Dictionary
		var wx: float = float(pt.get("x", 0.0)) + sin(float(i)) * 1.6
		var wz: float = float(pt.get("z", 0.0)) + cos(float(i)) * 1.6
		var wy: float = terrain_loader.get_ground_height(wx, wz) - 0.05
		var s: float = 0.75 + float(i % 4) * 0.2
		fern_xforms.append(Transform3D(Basis(Vector3.UP, float(i) * 1.1).scaled(Vector3(s, s, s)), Vector3(wx, wy, wz)))
	_create_multimesh_batch("Ferns", "res://assets/models/flora/fern_atlantic.glb", fern_xforms, false)


func _create_multimesh_batch(node_name: String, glb_path: String, xforms: Array, cast_shadows: bool) -> void:
	if xforms.is_empty() or not ResourceLoader.exists(glb_path):
		return
	var packed: PackedScene = load(glb_path) as PackedScene
	if packed == null:
		return
	var temp: Node = packed.instantiate()
	var meshes: Array[Node] = temp.find_children("*", "MeshInstance3D", true, false)
	for m_idx: int in range(meshes.size()):
		var src_mi: MeshInstance3D = meshes[m_idx] as MeshInstance3D
		if src_mi.mesh == null:
			continue
		var mm: MultiMesh = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = src_mi.mesh
		mm.instance_count = xforms.size()
		for i: int in range(xforms.size()):
			mm.set_instance_transform(i, (xforms[i] as Transform3D) * src_mi.transform)
		var mmi: MultiMeshInstance3D = MultiMeshInstance3D.new()
		mmi.name = "%s_%d" % [node_name, m_idx]
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
	temp.free()
