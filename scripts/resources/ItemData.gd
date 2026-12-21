class_name ItemData
extends Resource

@export var id: String = ""
@export var display_name: String = ""
@export var category: String = "supply" # equipment, supply, relic, clue
@export var mask_kind: String = "none" # none | common | special_animal
@export var aligned_character_ids: Array[String] = [] ## bonus psicologico so p/ estes ids (GDD 4.4)
@export var mood_effect: String = "" ## ex.: "focado", "acalma_nervosismo" (itens de humor, GDD 4.5)
@export var price: int = 25
@export var sell_value: int = 40
@export_multiline var description: String = ""
@export var stackable: bool = true
