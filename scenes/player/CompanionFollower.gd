class_name CompanionFollower
extends CharacterBody3D
## IA seguidora do trio (GDD 3.5): segue, aguarda e interage socialmente; nunca controla camera/input.

signal companion_arrived(companion: CompanionFollower)

@export var follow_distance: float = 2.2
@export var follow_speed: float = 5.4
@export var gravity: float = 18.0

var member_id: String = ""
var is_controlled: bool = false
var hunger: float = 100.0 ## estado individual do membro — a troca de controle (C02.5) preserva a fome de cada um (C02.6)
var ability_ids: Array[String] = [] ## espelho p/ transferencia na troca de controle (C02.5)
var _target: Node3D = null
var _timer: float = 0.0


func set_leader(leader: Node3D) -> void:
	_target = leader


func _physics_process(delta: float) -> void:
	if is_controlled or _target == null:
		return
	_timer += delta
	var to_target: Vector3 = _target.global_position - global_position
	to_target.y = 0.0
	var dist: float = to_target.length()
	if dist > follow_distance:
		var dir: Vector3 = to_target.normalized()
		velocity.x = dir.x * follow_speed
		velocity.z = dir.z * follow_speed
	else:
		velocity.x = 0.0
		velocity.z = 0.0
		if _timer > 2.0:
			_timer = 0.0
			companion_arrived.emit(self)
	velocity.y -= gravity * delta
	move_and_slide()
	rotation.y = lerpf(rotation.y, atan2(-velocity.x, -velocity.z), 8.0 * delta) if velocity.length() > 0.2 else rotation.y
