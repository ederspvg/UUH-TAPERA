extends GutTest
## Smoke do Spike S0.5: prova o runner GUT headless no Godot 4.8.


func test_identidade_do_projeto() -> void:
	var nome: String = ProjectSettings.get_setting("application/config/name", "")
	assert_true(nome.begins_with("Urbex"), "application/config/name deveria comecar com Urbex: " + nome)


func test_regioes_do_terreno_z01_presentes() -> void:
	var dir: DirAccess = DirAccess.open("res://assets/terrain/z01_data")
	assert_not_null(dir, "pasta assets/terrain/z01_data acessivel")
	var total: int = 0
	if dir != null:
		dir.list_dir_begin()
		var arquivo: String = dir.get_next()
		while arquivo != "":
			if arquivo.ends_with(".res"):
				total += 1
			arquivo = dir.get_next()
		dir.list_dir_end()
	assert_eq(total, 9, "9 regioes .res do Terrain3D Z01")
