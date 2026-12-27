extends SceneTree
## Prova dos modelos novos do Mestre (turno noturno): carrega os 3 GLBs
## adotados, mede AABB (altura/pes) e lista animacoes. Headless.
##   godot --headless --path . -s res://tools/probe_char_models.gd

const MODELS: Array[String] = [
	"res://assets/models/characters/clara_vampire.glb",
	"res://assets/models/characters/dimitri_werewolf.glb",
	"res://assets/models/characters/lucrecia_vasquez_v2.glb",
]


func _initialize() -> void:
	for path in MODELS:
		var ps: Resource = load(path)
		if ps == null:
			print("[CHAR] FALHA load: ", path)
			continue
		var inst: Node = (ps as PackedScene).instantiate()
		root.add_child(inst)
		var mn := Vector3(1e9, 1e9, 1e9)
		var mx := Vector3(-1e9, -1e9, -1e9)
		var nmesh := 0
		var stack: Array = [inst]
		while not stack.is_empty():
			var nd: Node = stack.pop_back()
			if nd is MeshInstance3D:
				var mi := nd as MeshInstance3D
				var a := mi.global_transform * mi.get_aabb()
				mn = mn.min(a.position)
				mx = mx.max(a.position + a.size)
				nmesh += 1
			for ch in nd.get_children():
				stack.append(ch)
		var anims: Array[String] = []
		var stack2: Array = [inst]
		while not stack2.is_empty():
			var nd2: Node = stack2.pop_back()
			if nd2 is AnimationPlayer:
				for lib_name in (nd2 as AnimationPlayer).get_animation_library_list():
					var lib := (nd2 as AnimationPlayer).get_animation_library(lib_name)
					for an in lib.get_animation_list():
						anims.append(an)
			for ch in nd2.get_children():
				stack2.append(ch)
		var sz: Vector3 = mx - mn
		print("[CHAR] ", path.get_file(), " meshes=", nmesh, " altura=", snappedf(sz.y, 0.01),
			" minY=", snappedf(mn.y, 0.01), " footprint=", snappedf(sz.x, 0.01), "x", snappedf(sz.z, 0.01),
			" anims=", anims.size(), " ", anims)
		inst.queue_free()
	quit()
