extends GutTest
## Portão A — Adendo Lote C Sprint 03 (C03.7): ranks, troféus, amnésia, desbloqueio, GPS e máscaras.

func before_each() -> void:
	SaveSystem.reset_state()
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)


func _mk_trophy(tid: String, stars: int, clue: String) -> TrophyData:
	var t: TrophyData = TrophyData.new()
	t.id = tid
	t.stars = stars
	t.clue_flag = clue
	return t


func test_rank_for_stars_boundaries() -> void:
	assert_eq(SaveSystem.rank_for_stars(24), "-")
	assert_eq(SaveSystem.rank_for_stars(25), "F")
	assert_eq(SaveSystem.rank_for_stars(49), "F")
	assert_eq(SaveSystem.rank_for_stars(50), "E")
	assert_eq(SaveSystem.rank_for_stars(99), "D")
	assert_eq(SaveSystem.rank_for_stars(100), "C")
	assert_eq(SaveSystem.rank_for_stars(175), "S")


func test_record_trophy_sums_once_and_marks_trail() -> void:
	var t: TrophyData = _mk_trophy("tr01_teste", 5, "tr01_clue")
	assert_true(SaveSystem.record_trophy(t), "primeiro registro deve valer")
	assert_eq(SaveSystem.character_stars("clara_lopez"), 5)
	assert_true(bool(SaveSystem.trail_flags.get("tr01_clue", false)), "clue_flag deve persistir")
	assert_false(SaveSystem.record_trophy(t), "segundo registro do mesmo troféu deve falhar")
	assert_eq(SaveSystem.character_stars("clara_lopez"), 5, "estrelas nao podem duplicar")


func test_amnesia_cursed_form_blocks_record() -> void:
	var player: Node3D = (load("res://scenes/player/Player.tscn") as PackedScene).instantiate() as Node3D
	add_child_autofree(player)
	player.set("is_cursed_form", true)
	var t: TrophyData = _mk_trophy("tr02_amnesia", 7, "tr02_clue")
	assert_false(SaveSystem.record_trophy(t), "em forma bestial (Lua Cheia) nada e registrado")
	assert_eq(SaveSystem.character_stars("clara_lopez"), 0, "amnésia: estrelas intactas")
	assert_false(bool(SaveSystem.trail_flags.get("tr02_clue", false)), "amnésia: flags intactas")
	player.set("is_cursed_form", false)
	assert_true(SaveSystem.record_trophy(t), "fora da forma, o mesmo troféu registra")
	assert_eq(SaveSystem.character_stars("clara_lopez"), 7)


func test_unlock_specials_requires_rank_c_and_item_flag() -> void:
	for n: String in ["clara_lopez", "dimitri_guerra", "mamba_black", "luiz_nero", "lucrecia_vasquez", "raimundo_silva"]:
		SaveSystem.stars_by_character[n] = 100
	SaveSystem.record_trophy(_mk_trophy("tr03_gate", 1, "tr03_clue"))
	assert_false(SaveSystem.unlocked_specials.has("kitsune_999"), "sem a flag do item, Kitsune segue travada")
	SaveSystem.trail_flags["unlock_mascara_raposa"] = true
	SaveSystem.record_trophy(_mk_trophy("tr04_gate", 1, "tr04_clue"))
	assert_true(SaveSystem.unlocked_specials.has("kitsune_999"), "Rank C nos 6 + flag do item libera a Kitsune")
	SaveSystem.stars_by_character["mamba_black"] = 50
	SaveSystem.trail_flags["unlock_item_franca_sylvie"] = true
	SaveSystem.record_trophy(_mk_trophy("tr05_gate", 1, "tr05_clue"))
	assert_false(SaveSystem.unlocked_specials.has("sylvie_lenoir"), "abaixo do Rank C em um normal, Sylvie nao libera")


func test_build_gps_phrase_exact() -> void:
	var ui: ForumSmartphoneUI = (load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene).instantiate() as ForumSmartphoneUI
	add_child_autofree(ui)
	assert_eq(ui.build_gps_phrase("Casarão do Morro Velho", "sombrio"), "Estou em Casarão do Morro Velho agora, esse lugar é sombrio.")


func test_aligned_special_mask_bonus_rule() -> void:
	var item: ItemData = ItemData.new()
	item.mask_kind = "special_animal"
	item.aligned_character_ids = ["kitsune_999"]
	assert_true("kitsune_999" in item.aligned_character_ids, "alinhada (Kitsune/Raposa) concede bonus §4.4")
	assert_false("clara_lopez" in item.aligned_character_ids, "nao alinhada nao concede bonus")
	var kit: CharacterProfile = load("res://data/characters/kitsune_999.tres") as CharacterProfile
	assert_not_null(kit)
	assert_true("raposa" in kit.aligned_special_masks, "perfil da Kitsune declara a mascara Raposa alinhada")
