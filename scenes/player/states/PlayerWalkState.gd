extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if p.is_crouching:
		state_machine.transition_to(&"Crouch")
		return
	var dir: Vector3 = p.apply_horizontal_movement(delta, p.walk_speed)
	p.recover_stamina(p.stamina_regen_rate * 0.65 * delta)
	if dir == Vector3.ZERO and Vector2(p.velocity.x, p.velocity.z).length() < 0.15:
		state_machine.transition_to(&"Idle")
	elif Input.is_action_pressed(&"sprint") and p.can_sprint() and dir != Vector3.ZERO:
		state_machine.transition_to(&"Sprint")
