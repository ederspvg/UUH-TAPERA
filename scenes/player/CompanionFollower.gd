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
var _anim_player: AnimationPlayer = null
var _current_anim: StringName = &""


func _ready() -> void:
	_ensure_anim_player()
	if _anim_player != null:
		for anim_name: StringName in _anim_player.get_animation_list():
			var s_name: String = String(anim_name)
			if s_name.contains("Idle") or s_name.contains("Walk") or s_name.contains("Run"):
				var anim: Animation = _anim_player.get_animation(anim_name)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
		_update_anim(0.0)


func _ensure_anim_player() -> void:
	if _anim_player == null:
		_anim_player = find_child("AnimationPlayer", true, false) as AnimationPlayer


func _update_anim(horiz_speed: float) -> void:
	if _anim_player == null:
		_ensure_anim_player()
		if _anim_player == null:
			return
	var target: StringName = &"Idle"
	if horiz_speed > 4.6:
		target = &"Run"
	elif horiz_speed > 0.35:
		target = &"Walk"
	var resolved: StringName = _resolve_anim_name(target)
	if resolved == &"":
		return
	if _current_anim != resolved or not _anim_player.is_playing():
		_current_anim = resolved
		_anim_player.play(resolved, 0.16)


func _resolve_anim_name(base_name: StringName) -> StringName:
	var list: PackedStringArray = _anim_player.get_animation_list()
	if list.has(String(base_name)):
		return base_name
	# UPD-072 prioridade: prefixo (Idle_->Idle_Breathing) antes de sufixo (Crouch_Idle).
	for item: String in list:
		if item.begins_with(String(base_name)):
			return StringName(item)
	for item: String in list:
		if item.ends_with(String(base_name)) or item.contains(String(base_name)):
			return StringName(item)
	return StringName(list[0]) if not list.is_empty() else &""


# UPD-073: correcao runtime de abducao removida — Idle correto vem da fonte (BVH CC0 no Blender).


func set_leader(leader: Node3D) -> void:
	_target = leader


func _physics_process(delta: float) -> void:
	if is_controlled or _target == null:
		_update_anim(0.0)
		return
	_timer += delta
	var to_target: Vector3 = _target.global_position - global_position
	to_target.y = 0.0
	var dist: float = to_target.length()
	# Locomocao proporcional PD (UPD-071): velocidade desejada = velocidade do lider
	# + correcao pela distancia a formacao. Em formacao anda/corre junto com o
	# lider; atras demais acelera ate follow_speed; perto demais recua a lideranca.
	var leader_vel: Vector3 = Vector3.ZERO
	if _target is CharacterBody3D:
		var lv: Vector3 = (_target as CharacterBody3D).velocity
		leader_vel = Vector3(lv.x, 0.0, lv.z)
	var gap: float = dist - follow_distance
	var desired_vel: Vector3 = leader_vel
	if dist > 0.05:
		var correction: float = clampf(gap * 1.5, -2.0, follow_speed)
		desired_vel += to_target.normalized() * correction
	var desired_speed: float = Vector2(desired_vel.x, desired_vel.z).length()
	if desired_speed > follow_speed:
		desired_vel = desired_vel.normalized() * follow_speed
		desired_speed = follow_speed
	if desired_speed > 0.05:
		velocity.x = desired_vel.x
		velocity.z = desired_vel.z
	else:
		velocity.x = 0.0
		velocity.z = 0.0
		if _timer > 2.0:
			_timer = 0.0
			companion_arrived.emit(self)
	velocity.y -= gravity * delta
	move_and_slide()
	_update_anim(Vector2(velocity.x, velocity.z).length())
	rotation.y = lerpf(rotation.y, atan2(-velocity.x, -velocity.z), 8.0 * delta) if velocity.length() > 0.2 else rotation.y
