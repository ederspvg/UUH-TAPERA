class_name ItemData
extends Resource

@export var id: String = ""
@export var display_name: String = ""
@export var category: String = "supply" # equipment, supply, relic, clue
@export var price: int = 25
@export var sell_value: int = 40
@export_multiline var description: String = ""
@export var stackable: bool = true
