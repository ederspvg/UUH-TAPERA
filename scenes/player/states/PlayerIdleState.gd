extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	p.apply_horizontal_movement(delta, 0.0)
	p.recover_stamina(p.stamina_regen_rate * delta)

	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	if p.get_move_direction_world() != Vector3.ZERO:
		if Input.is_action_pressed(&"sprint") and p.can_sprint():
			state_machine.transition_to(&"Sprint")
		else:
			state_machine.transition_to(&"Walk")
