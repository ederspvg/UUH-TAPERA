extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	var dir: Vector3 = p.apply_horizontal_movement(delta, p.sprint_speed)
	p.consume_stamina(p.stamina_drain_rate * delta)
	if dir == Vector3.ZERO:
		state_machine.transition_to(&"Idle")
	elif not Input.is_action_pressed(&"sprint") or not p.can_sprint():
		state_machine.transition_to(&"Walk")
