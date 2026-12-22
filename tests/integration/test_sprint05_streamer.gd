extends GutTest
## Portao A — CityStreamer (UPD-085): indice da planta, matematica de celula e cena bakeada.

func test_cityplan_index_loads_full_grid() -> void:
	var path: String = "res://data/cityplan/index.json"
	assert_true(FileAccess.file_exists(path), "index da planta deve existir")
	var idx: Dictionary = JSON.parse_string(FileAccess.open(path, FileAccess.READ).get_as_text()) as Dictionary
	var grade: Dictionary = idx.get("grade", {}) as Dictionary
	assert_eq(int(grade.get("celulas_x", 0)), 100)
	assert_eq(int(grade.get("celulas_y", 0)), 100)
	assert_almost_eq(float(grade.get("celula_m", 0.0)), 50.0, 0.001)
	var cells: Dictionary = idx.get("celulas", {}) as Dictionary
	assert_true(cells.has("11,51"), "celula-ancora da Rodoviaria deve estar no indice")
	var rod: Dictionary = cells.get("11,51", {}) as Dictionary
	assert_true("LOC_SW_RODOVIARIA" in (rod.get("pois", []) as Array), "ancora LOC_SW_RODOVIARIA presente")


func test_streamer_cell_math() -> void:
	var cs: Node = (load("res://scenes/autoloads/CityStreamer.gd") as GDScript).new()
	assert_not_null(cs)
	assert_eq(cs.call("cell_from_world", Vector3(-1925, 0, 75)), Vector2i(11, 51))
	assert_eq(cs.call("cell_from_world", Vector3(-2500, 0, -2500)), Vector2i(0, 0))
	assert_eq(cs.call("cell_from_world", Vector3(2499, 0, 2499)), Vector2i(99, 99))
	assert_eq(cs.call("cell_from_world", Vector3(99999, 0, -99999)), Vector2i(99, 0))
	assert_eq(String(cs.call("cell_scene_path", "11,51")), "res://scenes/city/cell_11_51.tscn")
	cs.free()


func test_baked_cell_scene_exists_with_content() -> void:
	# 11,51 e so ancora (0 ruas/lotes): cena vazia e correta. Conteudo provado na celula densa 8,50.
	assert_true(ResourceLoader.exists("res://scenes/city/cell_11_51.tscn"), "cena bakeada da Rodoviaria existe (tools/bake_city_cells.gd)")
	var ps: PackedScene = load("res://scenes/city/cell_08_50.tscn") as PackedScene
	assert_not_null(ps)
	var inst: Node = ps.instantiate()
	add_child_autofree(inst)
	assert_gt(inst.get_child_count(), 3, "celula densa bakeada deve ter ruas/lotes como filhos")
