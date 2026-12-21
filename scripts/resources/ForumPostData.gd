class_name ForumPostData
extends Resource

@export var id: String = ""
@export var author_id: String = ""
@export var author_name: String = ""
@export var title: String = ""
@export_multiline var body: String = ""
@export var unlock_clue_id: String = ""
@export var is_contract: bool = false
@export var contract_item_id: String = ""
@export var contract_reward: int = 0
@export var reaction_contact_id: String = "" ## personagem que comenta e vira contato
@export var gps_location: String = "" ## nome do local p/ frase dinamica de ligacao (C03.5)
@export var mood_adjective: String = "" ## adjetivo do humor de quem posta/liga
