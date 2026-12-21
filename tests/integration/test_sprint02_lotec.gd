extends GutTest
## Portão A — Adendo Lote C Sprint 02 (C02.6): humor, habilidades, forma bestial, trio e verbos de investigação.

var _playground: Node3D = null
var _player: Player = null
var _follower_a: CompanionFollower = null
var _follower_b: CompanionFollower = null


func before_each() -> void:
	var ps: PackedScene = load("res://scenes/tests/PlayerPlayground.tscn") as PackedScene
	_playground = ps.instantiate() as Node3D
	add_child_autofree(_playground)
	await get_tree().process_frame
	await get_tree().physics_frame
	_player = _playground.get_node_or_null("Player") as Player
	_follower_a = _playground.get_node_or_null("FollowerA") as CompanionFollower
	_follower_b = _playground.get_node_or_null("FollowerB") as CompanionFollower


func after_each() -> void:
	Input.action_release(&"move_forward")
	Input.action_release(&"sprint")
	if _player != null:
		_player.set_crouching(false)
		_player.set_first_person_mode(false)
		_player.set_cursed_form(false)
		_player.set_mood("calmo")


func test_has_ability_true_and_false() -> void:
	assert_not_null(_player, "Player ausente na PlayerPlayground")
	assert_false(_player.has_ability("parkour"), "sem a habilidade no perfil deve ser falso")
	_player.ability_ids.append("parkour")
	assert_true(_player.has_ability("parkour"), "com a habilidade no perfil deve ser verdadeiro")


func test_can_do_precision_action_blocked_in_cursed_form_and_fear() -> void:
	_player.set_cursed_form(true)
	assert_false(_player.can_do_precision_action(), "forma bestial bloqueia ação de precisão")
	_player.set_cursed_form(false)
	_player.set_mood("medo")
	assert_false(_player.can_do_precision_action(), "humor medo bloqueia ação de precisão")
	_player.set_mood("calmo")
	assert_true(_player.can_do_precision_action(), "calmo e sem forma bestial deve liberar")


func test_set_mood_emits_player_stats_changed() -> void:
	var got: Array = []
	var eb: Node = get_node("/root/EventBus")
	eb.connect("player_stats_changed", func(d: Dictionary) -> void: got.append(d))
	_player.set_mood("focado")
	assert_eq(got.size(), 1, "set_mood deve emitir player_stats_changed uma vez")
	if got.size() == 1:
		assert_eq(String(got[0].get("mood", "")), "focado", "payload deve carregar o novo humor")
	assert_eq(_player.mood_state, "focado")
	assert_eq(_player.mood_adjective, "focado")


func test_breathe_action_zeroes_movement() -> void:
	_player.breathe_action()
	assert_gt(_player.get("_breathe_timer"), 0.0, "breathe_action deve abrir a janela de respiração")
	var start_pos: Vector3 = _player.global_position
	Input.action_press(&"move_forward")
	for _i: int in range(12):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	var moved: float = _player.global_position.distance_to(start_pos)
	assert_lt(moved, 0.05, "enquanto respira o Player não deve se deslocar (moved=%.3f)" % moved)


func test_hands_occupied_turns_off_hand_flashlight() -> void:
	_player.set_flashlight_enabled(true)
	assert_true(_player.is_flashlight_on, "pré-condição: lanterna acesa")
	_player.set_hands_occupied(true)
	assert_true(_player.hands_occupied)
	assert_false(_player.is_flashlight_on, "mãos ocupadas devem desligar a lanterna de mão")


func test_set_cursed_form_changes_speed_mult_and_emits_no_clue() -> void:
	var clue_count: Array = [0]
	var eb: Node = get_node("/root/EventBus")
	eb.connect("clue_unlocked", func(_id: String) -> void: clue_count[0] = int(clue_count[0]) + 1)
	_player.set_cursed_form(true)
	assert_true(_player.is_cursed_form)
	assert_almost_eq(_player.speed_mult, 1.45, 0.001, "forma bestial multiplica a velocidade")
	assert_eq(int(clue_count[0]), 0, "forma bestial não deve emitir clue_unlocked")
	_player.set_cursed_form(false)
	assert_almost_eq(_player.speed_mult, 1.0, 0.001, "ao sair da forma o multiplicador volta a 1.0")


func test_check_ability_gate_paths() -> void:
	_player.ability_ids.append("natacao")
	var with_skill: Dictionary = _player.check_ability_gate("natacao", false)
	assert_true(bool(with_skill.get("allowed", false)))
	assert_true(bool(with_skill.get("bonus", false)), "com habilidade = bônus")
	var main_path: Dictionary = _player.check_ability_gate("escalada", true)
	assert_true(bool(main_path.get("allowed", false)), "caminho principal nunca trava")
	assert_false(bool(main_path.get("bonus", false)))
	var side_path: Dictionary = _player.check_ability_gate("escalada", false)
	assert_false(bool(side_path.get("allowed", true)), "rota lateral sem habilidade é negada")
	assert_eq(String(side_path.get("reason", "")), "faltou_escalada")


func test_investigate_verbs_emit_interaction_triggered() -> void:
	_player.set_flashlight_enabled(true)
	var got: Array = []
	var eb: Node = get_node("/root/EventBus")
	eb.connect("interaction_triggered", func(action_id: StringName, payload: Dictionary) -> void:
		got.append({"action": String(action_id), "payload": payload})
	)
	_player.investigate_search("cova_01")
	_player.investigate_inspect("quadro_01")
	_player.investigate_read("diario_01")
	_player.investigate_listen("npc_01")
	assert_eq(got.size(), 4, "os 4 verbos devem emitir interaction_triggered")
	if got.size() == 4:
		assert_eq(String(got[0].get("action", "")), "search")
		assert_eq(String(got[1].get("action", "")), "inspect_compare")
		assert_true(bool((got[1].get("payload", {}) as Dictionary).get("has_light_angle", false)), "inspect deve carregar has_light_angle com luz acesa")
		assert_eq(String(got[2].get("action", "")), "read_document")
		assert_eq(String(got[3].get("action", "")), "spy_listen")


func test_trio_cycle_preserves_individual_hunger() -> void:
	assert_not_null(_follower_a, "FollowerA ausente no playground")
	assert_not_null(_follower_b, "FollowerB ausente no playground")
	_follower_a.hunger = 50.0
	_follower_b.hunger = 70.0
	_player.hunger = 80.0

	_player.cycle_controlled()
	assert_true(_follower_a.is_controlled, "1º ciclo: FollowerA controlado")
	assert_eq(_player.active_character_id, "dimitri_guerra", "troca transfere o id do membro")
	assert_almost_eq(_player.hunger, 50.0, 0.001, "fome exibida passa a ser a do FollowerA")
	_player.hunger = 30.0 ## simula consumo enquanto A está controlado

	_player.cycle_controlled()
	assert_true(_follower_b.is_controlled, "2º ciclo: FollowerB controlado")
	assert_almost_eq(_player.hunger, 70.0, 0.001, "fome exibida passa a ser a do FollowerB")
	assert_almost_eq(_follower_a.hunger, 30.0, 0.001, "fome individual do A preservada ao sair do controle")

	_player.cycle_controlled()
	assert_false(_follower_a.is_controlled)
	assert_false(_follower_b.is_controlled)
	assert_eq(_player.active_character_id, "clara_lopez", "de volta ao Player, a identidade dele e restaurada")
	assert_almost_eq(_player.hunger, 80.0, 0.001, "de volta ao Player, a fome dele foi preservada")

	_player.cycle_controlled()
	assert_almost_eq(_player.hunger, 30.0, 0.001, "retornando ao A, a fome dele (30) foi preservada")


func test_follower_does_not_move_when_controlled() -> void:
	var fol: CompanionFollower = CompanionFollower.new()
	fol.member_id = "teste_local"
	var col: CollisionShape3D = CollisionShape3D.new()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.72
	col.shape = cap
	col.position = Vector3(0.0, 0.86, 0.0)
	fol.add_child(col)
	fol.position = Vector3(6.0, 0.1, 6.0)
	add_child_autofree(fol)
	fol.set_leader(_player)

	fol.is_controlled = true
	var start_pos: Vector3 = fol.global_position
	for _i: int in range(30):
		await get_tree().physics_frame
	var still_dist: float = fol.global_position.distance_to(start_pos)
	assert_lt(still_dist, 0.02, "controlado não deve se mover (moved=%.3f)" % still_dist)

	fol.is_controlled = false
	for _i: int in range(30):
		await get_tree().physics_frame
	var moved_dist: float = fol.global_position.distance_to(start_pos)
	assert_gt(moved_dist, 0.5, "liberado, o seguidor deve andar atrás do líder (moved=%.3f)" % moved_dist)
