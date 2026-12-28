extends CharacterBody3D
## Corpo de prova da travessia 1.14 do tile piloto: anda na direcao dada por
## N frames de fisica e imprime o veredito (probe_novo_level_tile.gd dirige).

var dir: Vector3 = Vector3.ZERO
var speed: float = 3.0
var active: bool = false
var frames_left: int = 0
var done: bool = true
var kind: int = 0  # 0 rua, 1 meio-fio, 2 parede, 3 interior
var test_name: String = ""
var ref_pos: Vector3 = Vector3.ZERO
var _start: Vector3 = Vector3.ZERO
var _vy: float = 0.0


func begin(p_test_name: String, p_kind: int, p_dir: Vector3, p_frames: int, p_speed: float = 3.0) -> void:
	test_name = p_test_name
	kind = p_kind
	dir = p_dir
	frames_left = p_frames
	speed = p_speed
	_start = global_position
	_vy = 0.0
	done = false
	active = true


func _physics_process(delta: float) -> void:
	if not active:
		return
	if is_on_floor():
		_vy = -1.0
	else:
		_vy -= 20.0 * delta
	velocity = Vector3(dir.x * speed, _vy, dir.z * speed)
	move_and_slide()
	frames_left -= 1
	if frames_left <= 0:
		active = false
		done = true
		var delta_pos: Vector3 = global_position - _start
		var dx_can: float = delta_pos.x
		var dy_can: float = -delta_pos.z
		var horiz: float = Vector2(dx_can, dy_can).length()
		var along: float = Vector2(dx_can, dy_can).dot(Vector2(dir.x, -dir.z))
		var ok: bool = false
		match kind:
			0:
				ok = horiz > 4.0 and along > 0.9 * horiz
			1:
				ok = global_position.x >= 1650.3
			2:  # bloqueou SE parou antes de atravessar o plano da parede
				# (+raio 0,35 + meia-espessura 0,15 = 0,50 m do plano)
				ok = along < 2.2 and global_position.x > ref_pos.x + 0.3
			3:
				ok = horiz > 1.5
		print("[TILE14-WALK] ", test_name, " ok=", ok,
			" delta_canonico=(%.2f,%.2f) dy=%.2f pos=(%.1f,%.1f,%.2f)" % [
				dx_can, dy_can, delta_pos.y,
				global_position.x, -global_position.z, global_position.y])
