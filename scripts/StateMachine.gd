class_name StateMachine
extends Node
## Máquina de Estados Finita explícita e genérica.

signal transitioned(state_name: StringName)

@export var initial_state: State = null

var current_state: State = null
var _states: Dictionary = {}


func init(target_actor: Node) -> void:
	_states.clear()
	for child: Node in get_children():
		if child is State:
			var st: State = child as State
			st.state_machine = self
			st.actor = target_actor
			_states[StringName(st.name)] = st

	if initial_state != null:
		current_state = initial_state
		current_state.enter()
	elif not _states.is_empty():
		var first_key: StringName = _states.keys()[0]
		current_state = _states[first_key] as State
		current_state.enter()


func has_state(state_name: StringName) -> bool:
	return _states.has(state_name)


func get_current_state_name() -> StringName:
	return StringName(current_state.name) if current_state != null else &""


func transition_to(target_state_name: StringName, msg: Dictionary = {}) -> void:
	if not _states.has(target_state_name):
		push_warning("[StateMachine] Estado inexistente: " + String(target_state_name))
		return
	var next_state: State = _states[target_state_name] as State
	if next_state == current_state:
		return
	if current_state != null:
		current_state.exit()
	current_state = next_state
	current_state.enter(msg)
	transitioned.emit(target_state_name)


func physics_update(delta: float) -> void:
	if current_state != null:
		current_state.physics_update(delta)


func update(delta: float) -> void:
	if current_state != null:
		current_state.update(delta)
