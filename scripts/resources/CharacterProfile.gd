class_name CharacterProfile
extends Resource

@export var id: String = ""
@export var codename: String = ""
@export var full_name: String = ""
@export var origin_tag: String = "SP Local"
@export var archetype: String = ""
@export_multiline var bio: String = ""
@export var model_path: String = ""
@export var starting_money: int = 180
@export var starting_items: Array[String] = []
@export var stamina_mult: float = 1.0
@export var stealth_mult: float = 1.0
@export var intimidation_bonus: float = 0.0
@export var is_mute: bool = false
@export var cursed_full_moon: bool = false
@export var uv_vision: bool = false
@export var has_oni_mask: bool = false
@export var has_climbing_hook: bool = false
@export var monetization_focus: String = ""
@export var personal_goal: String = ""
@export var accent_color: Color = Color(0.15, 0.85, 0.80)
