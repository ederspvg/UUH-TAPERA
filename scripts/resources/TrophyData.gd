class_name TrophyData
extends Resource

@export var id: String = ""
@export var title: String = ""
@export var zone_id: String = ""
@export var reward_money: int = 350
@export_multiline var description: String = ""
@export var owner_character_id: String = ""
@export var stars: int = 3 ## 1..5 (GDD §7) — going p/ o rank do personagem que registra
@export var trail_id: String = "" ## TR-01..TR-30
@export var clue_flag: String = "" ## chave persistida (namespace trNN_*)
@export var unlocks_special_id: String = "" ## preenchido so nos itens de desbloqueio (GDD 3.3)
