extends Node
## Roteador de zonas preservando estado fisiológico e tag de spawn entre cenas.

var pending_spawn_tag: String = "DefaultSpawn"
var _cached_player_stats: Dictionary = {}


func capture_player_state(player: Player) -> void:
	if player == null:
		return
	_cached_player_stats = {
		"health": player.health,
		"stamina": player.stamina,
		"hunger": player.hunger,
		"thirst": player.thirst,
		"is_bleeding": player.is_bleeding,
		"has_mask_equipped": player.has_mask_equipped,
		"mask_filter_seconds": player.mask_filter_seconds,
		"flashlight_battery": player.flashlight_battery,
	}


func apply_cached_state_to_player(player: Player) -> void:
	if player == null:
		return
	var save_sys: Node = get_node_or_null("/root/SaveSystem")
	if save_sys != null and save_sys.has_method(&"get_active_profile"):
		var prof: CharacterProfile = save_sys.call(&"get_active_profile") as CharacterProfile
		if prof != null:
			player.swap_character_model(prof.model_path, prof.id)
			player.max_stamina = 100.0 * prof.stamina_mult
			player.stealth_bonus = prof.stealth_mult
			player.is_mute_character = prof.is_mute
			if prof.has_oni_mask:
				player.has_mask_equipped = true

	if _cached_player_stats.is_empty():
		return
	player.health = float(_cached_player_stats.get("health", player.max_health))
	player.stamina = float(_cached_player_stats.get("stamina", player.max_stamina))
	player.hunger = float(_cached_player_stats.get("hunger", 100.0))
	player.thirst = float(_cached_player_stats.get("thirst", 100.0))
	player.is_bleeding = bool(_cached_player_stats.get("is_bleeding", false))
	player.has_mask_equipped = bool(_cached_player_stats.get("has_mask_equipped", player.has_mask_equipped))
	player.mask_filter_seconds = float(_cached_player_stats.get("mask_filter_seconds", 90.0))
	player.flashlight_battery = float(_cached_player_stats.get("flashlight_battery", 100.0))


func change_zone(scene_path: String, spawn_tag: String = "DefaultSpawn") -> void:
	pending_spawn_tag = spawn_tag
	var current_player: Player = get_tree().get_first_node_in_group(&"player") as Player
	if current_player != null:
		capture_player_state(current_player)
	var save_sys: Node = get_node_or_null("/root/SaveSystem")
	if save_sys != null:
		save_sys.set("current_zone_path", scene_path)
	get_tree().change_scene_to_file(scene_path)
