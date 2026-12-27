extends SceneTree
## Monta scenes/test_gf5_sw_jogavel.tscn (raiz + script; o resto e runtime).
##   godot --headless --path . -s res://tools/build_gf5_sw_scene.gd

const OUT_PATH: String = "res://scenes/test_gf5_sw_jogavel.tscn"


func _initialize() -> void:
	var root_node: Node3D = Node3D.new()
	root_node.name = "GF5SWJogavel"
	var scr: GDScript = load("res://scenes/test_gf5_sw_jogavel.gd") as GDScript
	root_node.set_script(scr)
	var ps: PackedScene = PackedScene.new()
	var err: int = ps.pack(root_node)
	if err != OK:
		push_error("[BUILD SW] pack falhou: %d" % err)
		quit(1)
		return
	err = ResourceSaver.save(ps, OUT_PATH)
	if err != OK:
		push_error("[BUILD SW] save falhou: %d" % err)
		quit(1)
		return
	print("[BUILD SW] OK ", OUT_PATH)
	quit()
