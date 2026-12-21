extends GutTest
## Portão A — Sprint 03: Valida os 9 perfis UUH, Lua Cheia (Dimitri), Mudez (Raimundo), Proibição 1-9, Fórum e Save.

func before_each() -> void:
	SaveSystem.reset_state()
	TimeCycleManager.day_count = 1
	TimeCycleManager.current_period = TimeCycleManager.Period.NOITE
	TimeCycleManager.force_full_moon = false


func test_all_9_official_uuh_profiles_load_and_have_unique_rules() -> void:
	var ui_ps: PackedScene = load("res://scenes/ui/CharacterSelectUI.tscn") as PackedScene
	var ui: CharacterSelectUI = ui_ps.instantiate() as CharacterSelectUI
	add_child_autofree(ui)
	await get_tree().process_frame
	assert_eq(ui.get_loaded_profile_count(), 9, "Devem carregar todos os 9 personagens UUH")

	var dimitri: CharacterProfile = load("res://data/characters/dimitri_guerra.tres") as CharacterProfile
	assert_true(dimitri.cursed_full_moon)
	TimeCycleManager.force_full_moon = true
	assert_true(TimeCycleManager.is_dimitri_cursed_active(dimitri.id), "Dimitri deve ativar maldição na Lua Cheia noturna")

	var raimundo: CharacterProfile = load("res://data/characters/raimundo_silva.tres") as CharacterProfile
	assert_true(raimundo.is_mute)
	assert_lt(raimundo.stealth_mult, 0.7, "Raimundo deve ter furtividade superior")

	var kitsune: CharacterProfile = load("res://data/characters/kitsune_999.tres") as CharacterProfile
	assert_true(kitsune.has_oni_mask)
	assert_true(kitsune.has_climbing_hook)


func test_prohibition_scale_1_to_9_and_mask_evasion() -> void:
	SaveSystem.add_money(50000)
	# Máscara bloqueia 1a identificação
	var masked_res: Dictionary = ProhibitionSystem.register_detection("Z03_Plataformas", 1, true)
	assert_false(bool(masked_res["identified"]), "Máscara deve impedir identificação inicial")

	# Nível 1: 2 advertências -> 3x R$1.000 -> 3x R$10.000 -> Prisão 2h + Ficha
	assert_eq(ProhibitionSystem.register_detection("Z03_Plat", 1, false)["outcome"], "warning")
	assert_eq(ProhibitionSystem.register_detection("Z03_Plat", 1, false)["outcome"], "warning")
	for _i: int in range(3):
		var f1: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
		assert_eq(int(f1["fine"]), 1000)
	for _j: int in range(3):
		var f10: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
		assert_eq(int(f10["fine"]), 10000)
	var arrest: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
	assert_true(bool(arrest["arrested"]))
	assert_eq(int(arrest["arrest_hours"]), 2)
	assert_eq(ProhibitionSystem.criminal_record_count, 1)

	# Nível 2: Multa imediata R$ 2.500
	var lvl2: Dictionary = ProhibitionSystem.register_detection("Z03_CasaMaq1", 2, false)
	assert_eq(int(lvl2["fine"]), 2500)

	# Nível 9 (Usina Atlântica): Zona Militar
	var lvl9: Dictionary = ProhibitionSystem.register_detection("Z05_Usina", 9, false)
	assert_true(bool(lvl9["arrested"]))
	assert_eq(int(lvl9["fine"]), 25000)


func test_forum_monetization_and_save_roundtrip() -> void:
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)
	var start_money: int = SaveSystem.money

	SaveSystem.add_item("camera_dslr", 1)
	var phone_ps: PackedScene = load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene
	var phone: ForumSmartphoneUI = phone_ps.instantiate() as ForumSmartphoneUI
	add_child_autofree(phone)
	await get_tree().process_frame

	assert_true(phone.sell_item_to_forum("camera_dslr", 90))
	assert_eq(SaveSystem.money, start_money + 90)
	assert_true(SaveSystem.unlock_trophy("trophy_morro_velho_night", 450))
	assert_gt(SaveSystem.money, start_money + 450, "Clara deve receber bônus de monetização em troféu")

	var tmp_save: String = "user://test_uuh_save.json"
	assert_eq(SaveSystem.save_game(tmp_save), OK)
	SaveSystem.reset_state()
	assert_true(SaveSystem.load_game(tmp_save))
	assert_eq(SaveSystem.active_character_id, "clara_lopez")
	assert_true(SaveSystem.unlocked_trophies.has("trophy_morro_velho_night"))
