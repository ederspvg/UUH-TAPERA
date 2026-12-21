extends GutTest
## Portão A — Sprint 04: Valida Z01 Osasco Neon, Terrain3D, MultiMesh, Loja, Hospedagem e RPG Social.

var _z01: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var sylvie: CharacterProfile = load("res://data/characters/sylvie_lenoir.tres") as CharacterProfile
	SaveSystem.start_new_game(sylvie)
	var ps: PackedScene = load("res://scenes/world/hub/Z01_CidadeTapera.tscn") as PackedScene
	_z01 = ps.instantiate() as Node3D
	add_child_autofree(_z01)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_z01_has_real_terrain_forest_and_city_buildings() -> void:
	var tl: TerrainLoader = _z01.get_node_or_null("TerrainLoader") as TerrainLoader
	assert_not_null(tl)
	assert_not_null(tl.terrain)
	assert_gt(absf(tl.get_ground_height(96.0, 96.0) - tl.get_ground_height(0.0, 0.0)), 2.5, "Terreno deve ter morros reais")

	var flora: FloraScatter = _z01.get_node_or_null("FloraScatter") as FloraScatter
	var trees: int = 0
	for n: Node in flora.find_children("*", "MultiMeshInstance3D", true, false):
		trees += (n as MultiMeshInstance3D).multimesh.instance_count
	assert_gte(trees, 120, "Deve haver >= 120 instâncias de Mata Atlântica")

	var buildings: Node = _z01.get_node_or_null("CityBuildings")
	assert_gte(buildings.get_child_count(), 14, "Z01 deve conter hotel neon, loja neon, casas, postes, PC e gatilhos")


func test_shop_lodging_rest_and_social_rpg_mechanics() -> void:
	var hub_ui: HubOverlayUI = _z01.get_node_or_null("HubOverlayUI") as HubOverlayUI
	var player: Player = _z01.get_node_or_null("Player") as Player
	var npc: HubNPC = _z01.get_node_or_null("NPC_Informante") as HubNPC
	var eaves: EavesdropZone = _z01.get_node_or_null("EavesdropCorner") as EavesdropZone

	# Loja: comprar barraca + água + alimento
	assert_true(hub_ui.buy_item("tent", 260))
	assert_true(SaveSystem.has_item("tent"))
	assert_true(hub_ui.buy_item("water_bottle", 18))

	# Hospedagem & Descanso
	assert_true(hub_ui.rent_lodging(2, 90))
	assert_eq(SaveSystem.rented_lodging_tier, 2)
	player.apply_damage(35.0, true)
	var old_period: int = TimeCycleManager.current_period
	hub_ui.rest_and_advance()
	assert_ne(TimeCycleManager.current_period, old_period)
	assert_almost_eq(player.health, 100.0, 0.1)

	# RPG Social: Intimidação com Sylvie (bonus 0.75 >= 0.4) e Espionagem
	var intim_res: Dictionary = npc.attempt_intimidate(player)
	assert_true(bool(intim_res["ok"]), "Sylvie deve conseguir intimidar o informante")
	assert_true(SaveSystem.unlocked_clues.has("clue_z02_casarao_trofeu"))

	eaves.trigger_overhear()
	assert_true(SaveSystem.unlocked_clues.has("clue_casarao_key_location"), "Espionagem deve registrar pista")

	# Mudez de Raimundo impede intimidação verbal
	player.is_mute_character = true
	var mute_res: Dictionary = npc.attempt_intimidate(player)
	assert_false(bool(mute_res["ok"]), "Raimundo mudo não deve intimidar verbalmente")
