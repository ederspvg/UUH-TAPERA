extends State

func physics_update(delta: float) -> void:
	var p: Player = actor as Player
	if p == null:
		return
	if not p.is_crouching:
		state_machine.transition_to(&"Idle")
		return
	p.apply_horizontal_movement(delta, p.crouch_speed)
	p.recover_stamina(p.stamina_regen_rate * 0.8 * delta)
