extends GutTest
## Portão A — Adendo Lote C Sprint 04 (C04.4): catálogos do mapa, hospedagens, portões e POIs.

var _z01: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)


func _load_hub_ui() -> HubOverlayUI:
	var ui: HubOverlayUI = (load("res://scenes/ui/HubOverlayUI.tscn") as PackedScene).instantiate() as HubOverlayUI
	add_child_autofree(ui)
	await get_tree().process_frame
	return ui


func _load_z01() -> Node3D:
	var ps: PackedScene = load("res://scenes/world/hub/Z01_CidadeTapera.tscn") as PackedScene
	_z01 = ps.instantiate() as Node3D
	add_child_autofree(_z01)
	await get_tree().process_frame
	await get_tree().physics_frame
	return _z01


func test_shop_catalogs_load_seven_map_shops() -> void:
	var ui: HubOverlayUI = await _load_hub_ui()
	var ids: Array[String] = ui.get_shop_ids()
	assert_eq(ids.size(), 7, "devem existir os 7 shop_id do mapa (SW)")
	for expected: String in ["COM_SW_MERCADO_EMPORIO", "COM_SW_FERRAGENS_SOBREVIVENCIA", "COM_SW_FARMACIA_CENTRAL", "COM_SW_ELETRONICOS_AUDIO_FOTO", "COM_SW_LANHOUSE_CYBERTAPERA", "COM_SW_ANTIGUIDADES_PENHORES", "COM_SW_BARES_BOTECOS"]:
		assert_true(expected in ids, "catalogo ausente: " + expected)
	var mercado: Array = ui.get_shop_items("COM_SW_MERCADO_EMPORIO")
	var found_water: bool = false
	for row: Array in mercado:
		if String(row[0]) == "water_bottle" and int(row[1]) == 8:
			found_water = true
	assert_true(found_water, "Mercado deve vender agua a R$ 8 (preco do JSON)")
	var farmacia: Array = ui.get_shop_items("COM_SW_FARMACIA_CENTRAL")
	var found_bolinha: bool = false
	for row2: Array in farmacia:
		if String(row2[0]) == "bolinha_antistress":
			found_bolinha = true
	assert_true(found_bolinha, "Farmacia deve vender a bolinha anti-stress (item de humor)")


func test_lodging_prices_match_map_json() -> void:
	var ui: HubOverlayUI = await _load_hub_ui()
	assert_eq(ui.get_lodging_price(1), 40, "Albergue Trilheiros R$ 40/noite")
	assert_eq(ui.get_lodging_price(3), 75, "Pousada Estacao Velha R$ 75/noite")
	assert_eq(ui.get_lodging_price(2), 90, "Suite Executiva c/ PC R$ 90/noite")
	assert_eq(ui.get_lodging_price(4), 320, "Kitnet R$ 320/semana")
	assert_eq(ui.get_lodging_price(5), 480, "Casa na Periferia R$ 480/semana")
	assert_eq(ui.get_lodging_days(4), 7, "Kitnet avanca 7 dias")
	assert_eq(ui.get_lodging_days(5), 7, "Casa avanca 7 dias")


func test_anubis_buy_denied_without_letter_then_allowed() -> void:
	var ui: HubOverlayUI = await _load_hub_ui()
	SaveSystem.add_money(1000)
	assert_false(ui.buy_item("mascara_anubis", 250), "sem a Carta da Cicera a vitrine nega a venda")
	assert_false(SaveSystem.has_item("mascara_anubis"))
	SaveSystem.add_item("carta_cicera", 1)
	assert_true(ui.buy_item("mascara_anubis", 250), "com a carta, a compra passa")
	assert_true(SaveSystem.has_item("mascara_anubis"))
	assert_true(bool(SaveSystem.trail_flags.get("tr01_anubis_unlocked", false)), "compra marca tr01_anubis_unlocked")


func test_cova337_emits_capsule_once() -> void:
	var z01: Node3D = await _load_z01()
	assert_true(z01.call(&"interact_cova337"), "primeira escavacao entrega a capsula")
	assert_true(bool(SaveSystem.trail_flags.get("tr01_capsule", false)))
	assert_true(SaveSystem.unlocked_clues.has("tr01_capsule"))
	assert_false(z01.call(&"interact_cova337"), "segunda escavacao nao repete a entrega")


func test_mausoleum_day_gate() -> void:
	var z01: Node3D = await _load_z01()
	var tcm: Node = get_node("/root/TimeCycleManager")
	tcm.call(&"set_visual_time", 10, 0, true)  # DIA sem a flag da Sub-trama 3
	assert_false(bool(z01.call(&"mausoleum_is_open")), "de dia e sem flag, mausoleu bloqueado")
	SaveSystem.trail_flags["tr01_mausoleum_day"] = true
	assert_true(bool(z01.call(&"mausoleum_is_open")), "de dia COM a flag, aberto")
	SaveSystem.trail_flags.erase("tr01_mausoleum_day")
	tcm.call(&"set_visual_time", 21, 2, true)  # NOITE: livre
	assert_true(bool(z01.call(&"mausoleum_is_open")), "a noite e livre")
