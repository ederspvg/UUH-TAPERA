extends Node
## Persistência centralizada do progresso UUH, inventário, finanças, pistas, troféus e Fórum.

const SAVE_FILE: String = "user://uuh_tapera_save.json"

var active_character_id: String = "clara_lopez"
var money: int = 240
var rented_lodging_tier: int = 0 # 0=Sem quarto, 1=Quarto simples, 2=Suíte segura com PC
var inventory: Dictionary = {}
var unlocked_clues: Array[String] = []
var unlocked_trophies: Array[String] = []
var forum_posts: Array[Dictionary] = []
var social_dispositions: Dictionary = {}
var world_flags: Dictionary = {}
var current_zone_path: String = "res://scenes/world/hub/Z01_CidadeTapera.tscn"


func _ready() -> void:
	_load_initial_forum_posts()


func reset_state() -> void:
	active_character_id = "clara_lopez"
	money = 240
	rented_lodging_tier = 0
	inventory.clear()
	unlocked_clues.clear()
	unlocked_trophies.clear()
	social_dispositions.clear()
	world_flags.clear()
	_load_initial_forum_posts()
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ps != null and ps.has_method(&"reset_records"):
		ps.call(&"reset_records")


func start_new_game(profile: CharacterProfile) -> void:
	reset_state()
	if profile == null:
		return
	active_character_id = profile.id
	money = profile.starting_money
	for item_id: String in profile.starting_items:
		add_item(item_id, 1)


func get_active_profile() -> CharacterProfile:
	var p: String = "res://data/characters/%s.tres" % active_character_id
	if ResourceLoader.exists(p):
		return load(p) as CharacterProfile
	return null


func add_money(amount: int) -> void:
	money = maxi(0, money + amount)


func spend_money(amount: int) -> bool:
	if money < amount:
		return false
	money -= amount
	return true


func add_item(item_id: String, qty: int = 1) -> void:
	inventory[item_id] = int(inventory.get(item_id, 0)) + qty


func consume_item(item_id: String, qty: int = 1) -> bool:
	var curr: int = int(inventory.get(item_id, 0))
	if curr < qty:
		return false
	curr -= qty
	if curr <= 0:
		inventory.erase(item_id)
	else:
		inventory[item_id] = curr
	return true


func has_item(item_id: String) -> bool:
	return int(inventory.get(item_id, 0)) > 0


func unlock_clue(clue_id: String) -> void:
	if clue_id == "" or unlocked_clues.has(clue_id):
		return
	unlocked_clues.append(clue_id)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"clue_unlocked"):
		eb.emit_signal(&"clue_unlocked", clue_id)


func unlock_trophy(trophy_id: String, base_reward: int = 300) -> bool:
	if trophy_id == "" or unlocked_trophies.has(trophy_id):
		return false
	unlocked_trophies.append(trophy_id)
	var bonus: float = 1.4 if active_character_id == "lucrecia_vasquez" else (1.35 if active_character_id == "clara_lopez" else (1.5 if active_character_id == "kitsune_999" else 1.0))
	var final_reward: int = int(round(float(base_reward) * bonus))
	add_money(final_reward)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"trophy_unlocked"):
		eb.emit_signal(&"trophy_unlocked", trophy_id)
	return true


func add_forum_post(author_name: String, title: String, body: String, clue_id: String = "") -> void:
	var post: Dictionary = {
		"id": "post_%d" % (forum_posts.size() + 1),
		"author_id": active_character_id,
		"author_name": author_name,
		"title": title,
		"body": body,
		"unlock_clue_id": clue_id,
		"is_contract": false
	}
	forum_posts.push_front(post)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"forum_post_added"):
		eb.emit_signal(&"forum_post_added", String(post["id"]))


func _load_initial_forum_posts() -> void:
	forum_posts.clear()
	var path: String = "res://data/forum/initial_posts.json"
	if not FileAccess.file_exists(path):
		return
	var f: FileAccess = FileAccess.open(path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if parsed is Array:
		for item: Variant in (parsed as Array):
			if item is Dictionary:
				forum_posts.append(item as Dictionary)


func save_game(custom_path: String = SAVE_FILE) -> Error:
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	var payload: Dictionary = {
		"active_character_id": active_character_id,
		"money": money,
		"rented_lodging_tier": rented_lodging_tier,
		"inventory": inventory,
		"unlocked_clues": unlocked_clues,
		"unlocked_trophies": unlocked_trophies,
		"forum_posts": forum_posts,
		"social_dispositions": social_dispositions,
		"world_flags": world_flags,
		"current_zone_path": current_zone_path,
		"time_day": int(tcm.get("day_count")) if tcm != null else 1,
		"time_period": int(tcm.get("current_period")) if tcm != null else 2,
		"time_hour": int(tcm.get("current_hour")) if tcm != null else 21,
		"prohibition": ps.call(&"export_dict") if (ps != null and ps.has_method(&"export_dict")) else {},
	}
	var file: FileAccess = FileAccess.open(custom_path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(payload, "\t"))
	file.close()
	return OK


func load_game(custom_path: String = SAVE_FILE) -> bool:
	if not FileAccess.file_exists(custom_path):
		return false
	var file: FileAccess = FileAccess.open(custom_path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not (parsed is Dictionary):
		return false
	var d: Dictionary = parsed as Dictionary
	active_character_id = String(d.get("active_character_id", "clara_lopez"))
	money = int(d.get("money", 240))
	rented_lodging_tier = int(d.get("rented_lodging_tier", 0))
	inventory = (d.get("inventory", {}) as Dictionary).duplicate()

	unlocked_clues.clear()
	for c: Variant in (d.get("unlocked_clues", []) as Array):
		unlocked_clues.append(String(c))
	unlocked_trophies.clear()
	for t: Variant in (d.get("unlocked_trophies", []) as Array):
		unlocked_trophies.append(String(t))

	forum_posts.clear()
	for fp: Variant in (d.get("forum_posts", []) as Array):
		if fp is Dictionary:
			forum_posts.append(fp as Dictionary)

	social_dispositions = (d.get("social_dispositions", {}) as Dictionary).duplicate()
	world_flags = (d.get("world_flags", {}) as Dictionary).duplicate()
	current_zone_path = String(d.get("current_zone_path", current_zone_path))

	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.set("day_count", int(d.get("time_day", 1)))
		tcm.set("current_period", int(d.get("time_period", 2)))
		tcm.set("current_hour", int(d.get("time_hour", 21)))
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ps != null and ps.has_method(&"import_dict"):
		ps.call(&"import_dict", d.get("prohibition", {}))
	return true
