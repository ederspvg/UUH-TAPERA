class_name ForumSmartphoneUI
extends CanvasLayer
## Smartphone / Terminal do Site UUH: Fórum, Troféus, Monetização e Dossiê do Personagem.

signal closed

@onready var header_label: Label = $PhoneFrame/VBox/HeaderLabel
@onready var feed_text: RichTextLabel = $PhoneFrame/VBox/TabContainer/Forum/FeedText
@onready var trophies_text: RichTextLabel = $PhoneFrame/VBox/TabContainer/Trofeus/TrophiesText
@onready var market_box: VBoxContainer = $PhoneFrame/VBox/TabContainer/Mercado/MarketBox
@onready var status_text: RichTextLabel = $PhoneFrame/VBox/TabContainer/Dossie/StatusText
@onready var post_btn: Button = $PhoneFrame/VBox/TabContainer/Forum/PostUpdateBtn
@onready var close_btn: Button = $PhoneFrame/VBox/CloseBtn

var _linked_player: Player = null


func _ready() -> void:
	visible = false
	close_btn.pressed.connect(close_phone)
	post_btn.pressed.connect(_on_post_field_report)
	refresh_all()


func open_phone(player_ref: Player = null) -> void:
	_linked_player = player_ref
	if _linked_player != null:
		_linked_player.is_ui_blocking = true
	visible = true
	refresh_all()
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


func close_phone() -> void:
	visible = false
	if _linked_player != null:
		_linked_player.is_ui_blocking = false
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	closed.emit()


func refresh_all() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ss == null:
		return
	var prof: CharacterProfile = ss.call(&"get_active_profile") as CharacterProfile
	var codename: String = prof.codename if prof != null else String(ss.get("active_character_id"))
	var moon: String = String(tcm.call(&"get_moon_phase_name")) if tcm != null else "Lua Nova"
	var period: String = String(tcm.call(&"get_period_name")) if tcm != null else "Noite"
	header_label.text = "UUH.NET // %s | R$ %d | %s (%s)" % [codename, int(ss.get("money")), period, moon]

	# Aba 1: Feed Fórum UUH
	var feed_buf: String = ""
	var posts: Array = ss.get("forum_posts") as Array
	for p_var: Variant in posts:
		var p: Dictionary = p_var as Dictionary
		feed_buf += "[b][color=#33e6cc]%s[/color] — %s[/b]\n%s\n\n" % [
			String(p.get("author_name", "Anon")),
			String(p.get("title", "")),
			String(p.get("body", ""))
		]
	feed_text.text = feed_buf

	# Aba 2: Troféus
	var troph_buf: String = "[b]Troféus Conquistados:[/b]\n"
	var unlocked: Array = ss.get("unlocked_trophies") as Array
	if unlocked.is_empty():
		troph_buf += "Nenhum troféu publicado ainda. Explore o Casarão do Morro Velho primeiro!\n"
	else:
		for tid: Variant in unlocked:
			troph_buf += "• [color=#ffcc44]%s[/color]\n" % String(tid)
	if prof != null:
		troph_buf += "\n[b]Foco de Monetização:[/b] %s\n[b]Objetivo Pessoal:[/b] %s" % [prof.monetization_focus, prof.personal_goal]
	trophies_text.text = troph_buf

	# Aba 3: Mercado & Contratos
	for child: Node in market_box.get_children():
		child.queue_free()
	var inv: Dictionary = ss.get("inventory") as Dictionary
	if inv.is_empty():
		var lbl: Label = Label.new()
		lbl.text = "Mochila vazia."
		market_box.add_child(lbl)
	else:
		for item_id: String in inv.keys():
			var qty: int = int(inv[item_id])
			var sell_val: int = _get_sell_value(item_id)
			var btn: Button = Button.new()
			btn.text = "Vender %s (x%d) no Fórum (+R$ %d)" % [item_id, qty, sell_val]
			btn.pressed.connect(func() -> void: sell_item_to_forum(item_id, sell_val))
			market_box.add_child(btn)

	# Aba 4: Dossiê & Ficha Criminal
	var crim: int = int(ps.get("criminal_record_count")) if ps != null else 0
	var warns: int = int(ps.get("level1_warnings")) if ps != null else 0
	var curse_warn: String = ""
	if prof != null and prof.cursed_full_moon and tcm != null and bool(tcm.call(&"is_dimitri_cursed_active", prof.id)):
		curse_warn = "\n[color=#ff4444][ALERTA LUA CHEIA]: Maldição lupina ativa em Dimitri![/color]"
	status_text.text = "Ficha Criminal: %d | Advertências Nv.1: %d/2\nPistas Desbloqueadas: %s%s" % [
		crim, warns, ", ".join(ss.get("unlocked_clues") as Array), curse_warn
	]


func sell_item_to_forum(item_id: String, value: int) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"consume_item", item_id, 1)):
		return false
	ss.call(&"add_money", value)
	refresh_all()
	return true


func _on_post_field_report() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null:
		return
	var prof: CharacterProfile = ss.call(&"get_active_profile") as CharacterProfile
	var author: String = prof.codename if prof != null else "Hunter"
	ss.call(&"add_forum_post", author, "Relato de Campo em Tapera", "Explorando áreas interditadas. Sinais estranhos registrados.")
	ss.call(&"add_money", 40)
	refresh_all()


func _get_sell_value(item_id: String) -> int:
	var p: String = "res://data/items/%s.tres" % item_id
	if ResourceLoader.exists(p):
		var it: ItemData = load(p) as ItemData
		if it != null:
			return it.sell_value
	return 150


# --- Acrescimos C03.5 (UPD-078): post soma estrelas, contato e frase de GPS ---
func build_gps_phrase(location_name: String, mood_adjective: String) -> String:
	return "Estou em %s agora, esse lugar é %s." % [location_name, mood_adjective]


func _on_trophy_post_requested(trophy: TrophyData) -> void:
	if not SaveSystem.record_trophy(trophy):
		# amnesia (Dimitri em Lua Cheia) ou trofeu repetido: avisar sem persistir
		_show_toast("Nada foi registrado no forum desta vez.")
		return
	_forum_add_post_from_trophy(trophy) ## usa o fluxo de post ja existente no Sprint-03
	if trophy.owner_character_id != "" and trophy.owner_character_id not in SaveSystem.contacts:
		SaveSystem.contacts.append(trophy.owner_character_id)


func _show_toast(msg: String) -> void:
	# Shim C03.5: feedback no painel de status (sem no de toast dedicado no literal)
	if status_text != null:
		status_text.text = msg


func _forum_add_post_from_trophy(trophy: TrophyData) -> void:
	# Shim C03.5: posta via fluxo existente do SaveSystem
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null:
		return
	var prof: CharacterProfile = ss.call(&"get_active_profile") as CharacterProfile
	var author: String = prof.codename if prof != null else "Hunter"
	ss.call(&"add_forum_post", author, trophy.title, trophy.description, trophy.clue_flag)
	refresh_all()
