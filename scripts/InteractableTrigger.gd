class_name InteractableTrigger
extends Area3D

signal triggered(player: Node, payload: Dictionary)

@export var prompt_text: String = "[E] Interagir"
@export var action_id: StringName = &"generic"
@export var payload: Dictionary = {}

var _player_inside: Node = null


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _unhandled_input(event: InputEvent) -> void:
	if _player_inside != null and event.is_action_pressed(&"interact"):
		trigger_now(_player_inside)


func trigger_now(actor: Node) -> void:
	triggered.emit(actor, payload)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"interaction_triggered"):
		eb.emit_signal(&"interaction_triggered", action_id, payload)


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group(&"player"):
		_player_inside = body
		var eb: Node = get_node_or_null("/root/EventBus")
		if eb != null and eb.has_signal(&"interaction_prompt_changed"):
			eb.emit_signal(&"interaction_prompt_changed", true, prompt_text)


func _on_body_exited(body: Node3D) -> void:
	if body == _player_inside:
		_player_inside = null
		var eb: Node = get_node_or_null("/root/EventBus")
		if eb != null and eb.has_signal(&"interaction_prompt_changed"):
			eb.emit_signal(&"interaction_prompt_changed", false, "")
