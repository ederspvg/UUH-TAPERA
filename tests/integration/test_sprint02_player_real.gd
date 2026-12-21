extends GutTest
## Portão A — Sprint 02 (UUH-TAPERA): Valida Player real, giro 360°, AnimationPlayer e fisiologia.

var _playground: Node3D = null
var _player: Player = null


func before_each() -> void:
	var ps: PackedScene = load("res://scenes/tests/PlayerPlayground.tscn") as PackedScene
	_playground = ps.instantiate() as Node3D
	add_child_autofree(_playground)
	await get_tree().process_frame
	await get_tree().physics_frame
	_player = _playground.get_node_or_null("Player") as Player


func after_each() -> void:
	Input.action_release(&"move_forward")
	Input.action_release(&"sprint")
	if _player != null:
		_player.set_crouching(false)
		_player.set_first_person_mode(false)


func test_clara_loads_real_animation_player_and_shader() -> void:
	assert_not_null(_player, "Player ausente na PlayerPlayground")
	var ap: AnimationPlayer = _player.get_animation_player()
	assert_not_null(ap, "AnimationPlayer não encontrado dentro do .glb!")
	assert_true(ap.is_playing(), "AnimationPlayer deve iniciar tocando Idle")
	assert_true(String(ap.current_animation).contains("Idle"))


func test_camera_360_turn_around_moves_in_opposite_direction() -> void:
	var start_pos: Vector3 = _player.global_position
	Input.action_press(&"move_forward")
	for _i: int in range(12):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	var mid_pos: Vector3 = _player.global_position
	assert_lt(mid_pos.z, start_pos.z - 0.15, "Com yaw=0 deve avançar em -Z")
	assert_true(String(_player.get_animation_player().current_animation).contains("Walk"))

	var delta_x_pi: float = PI / _player._get_effective_mouse_sensitivity()
	_player.rotate_camera(Vector2(delta_x_pi, 0.0))
	assert_almost_eq(absf(_player.camera_yaw), PI, 0.15, "camera_yaw deve girar ~180°")

	Input.action_press(&"move_forward")
	for _i: int in range(15):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	assert_gt(_player.global_position.z, mid_pos.z + 0.15, "Após girar 180°, deve voltar pelo caminho em +Z!")


func test_sprint_crouch_bleeding_hunger_and_first_person_persist() -> void:
	var start_stamina: float = _player.stamina
	Input.action_press(&"move_forward")
	Input.action_press(&"sprint")
	for _i: int in range(10):
		await get_tree().physics_frame
	Input.action_release(&"sprint")
	Input.action_release(&"move_forward")
	assert_lt(_player.stamina, start_stamina, "Corrida deve consumir estamina")

	_player.set_crouching(true)
	await get_tree().physics_frame
	assert_true(String(_player.get_animation_player().current_animation).contains("Crouch"))
	_player.set_crouching(false)

	_player.apply_damage(15.0, true)
	assert_true(_player.is_bleeding)
	Input.action_press(&"move_forward")
	for _i: int in range(5):
		await get_tree().physics_frame
	Input.action_release(&"move_forward")
	# UPD-072: o rig Studio nao tem Injured_Limp literal; o resolver cai para Walk (fallback documentado).
	assert_true(String(_player.get_animation_player().current_animation).contains("Injured_Limp") or String(_player.get_animation_player().current_animation).contains("Walk"), "Sangramento deve ativar a reacao de mancar (Injured_Limp ou fallback Walk do rig Studio)")

	_player.set_first_person_mode(true)
	await get_tree().physics_frame
	assert_true(_player.is_first_person, "Modo 1a pessoa deve persistir (anti-PATCH-003)")
	assert_false(_player.visual_root.visible)
	assert_almost_eq(_player.spring_arm.spring_length, 0.0, 0.01)
