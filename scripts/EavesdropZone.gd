class_name EavesdropZone
extends Area3D
## Permite espiar conversas secretas de NPCs próximos para desbloquear pistas sem pagar suborno.

signal conversation_overheard(clue_id: String, transcript: String)

@export var clue_id: String = "clue_casarao_key_location"
@export var transcript: String = "Você escutou dois vigias na esquina: 'A chave do portão da Velha Estação ficou caída no quarto dos fundos do Casarão do Morro Velho...'"

var _heard: bool = false


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if _heard or not body.is_in_group(&"player"):
		return
	trigger_overhear()


func trigger_overhear() -> void:
	if _heard:
		return
	_heard = true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null and ss.has_method(&"unlock_clue"):
		ss.call(&"unlock_clue", clue_id)
	conversation_overheard.emit(clue_id, transcript)
