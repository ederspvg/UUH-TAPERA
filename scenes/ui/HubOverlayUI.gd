class_name HubOverlayUI
extends CanvasLayer
## UI do Hub Z01 (Vila de Tapera / Osasco): Prompts [E], Loja Completa, Hospedagem e RPG Social.

signal lodging_rented(tier: int)
signal item_purchased(item_id: String, price: int)
signal rest_completed(period_name: String, is_full_moon: bool)

# C04.1 (UPD-081): catalogos por shop_id do mapa (economia_urbana_camada_0, precos do JSON).
# Mascara de Anubis nao tem preco no JSON (vitrine/trilha): R$ 250 definido na implementacao.
const SHOPS: Dictionary = {
	"COM_SW_MERCADO_EMPORIO": {"name": "Mercado & Empório Tapera", "items": [["water_bottle", 8], ["food_ration", 15], ["cafe_termica", 22], ["chiclete_bala", 10], ["flare", 25]]},
	"COM_SW_FERRAGENS_SOBREVIVENCIA": {"name": "Ferragens & Sobrevivência Serra Azul", "items": [["flashlight_tactical", 55], ["battery_pack", 18], ["pocket_knife", 40], ["crowbar", 75], ["rope", 45], ["climbing_hook", 95], ["tent", 140], ["mask_disguise", 85], ["filter_cartridge", 30]]},
	"COM_SW_FARMACIA_CENTRAL": {"name": "Farmácia Central", "items": [["medkit", 35], ["bolinha_antistress", 16], ["remedios", 30], ["antibioticos", 45]]},
	"COM_SW_ELETRONICOS_AUDIO_FOTO": {"name": "Eletrônicos, Áudio & Fotografia", "items": [["camera_dslr", 120], ["fones_ouvido", 30]]},
	"COM_SW_LANHOUSE_CYBERTAPERA": {"name": "Lan House CyberTapera", "items": [["sessao_lanhouse", 12]]},
	"COM_SW_ANTIGUIDADES_PENHORES": {"name": "Loja de Antiguidades & Penhores", "items": [["mascara_anubis", 250]]},
	"COM_SW_BARES_BOTECOS": {"name": "Bares & Botecos Tradicionais", "items": [["rodada_bar", 30]]},
}
# tier -> [nome, preco_brl, dias] (hospedagens_e_alugueis do JSON; 1/2 preservam a semantica da Sprint 04)
const LODGING_TIERS: Dictionary = {
	1: ["Albergue Trilheiros", 40, 1],
	2: ["Suíte Executiva c/ PC", 90, 1],
	3: ["Pousada Estação Velha", 75, 1],
	4: ["Kitnet Apartamento", 320, 7],
	5: ["Casa na Periferia", 480, 7],
	6: ["Ponto de Apoio Norte", 60, 1],
}

@onready var top_label: Label = $TopBarLabel
@onready var prompt_label: Label = $PromptLabel
@onready var modal_panel: PanelContainer = $ModalPanel
@onready var title_label: Label = $ModalPanel/VBox/TitleLabel
@onready var body_text: RichTextLabel = $ModalPanel/VBox/BodyText
@onready var actions_grid: GridContainer = $ModalPanel/VBox/ActionsGrid
@onready var close_btn: Button = $ModalPanel/VBox/CloseBtn

var _pending_rest_days: int = 1 ## C04.1: duracao do descanso pendente (semanal avanca 7 dias)
var _player: Player = null
var _forum_ui: ForumSmartphoneUI = null


func _ready() -> void:
	modal_panel.visible = false
	prompt_label.visible = false
	close_btn.pressed.connect(close_modal)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null:
		if eb.has_signal(&"interaction_prompt_changed"):
			eb.connect(&"interaction_prompt_changed", _on_prompt_changed)
		if eb.has_signal(&"period_changed"):
			eb.connect(&"period_changed", func(_p: String, _m: bool) -> void: _refresh_bar())
	_refresh_bar()


func setup_links(p: Player, forum: ForumSmartphoneUI) -> void:
	_player = p
	_forum_ui = forum
	_refresh_bar()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"inventory"):
		if modal_panel.visible:
			close_modal()
		elif _forum_ui != null:
			if _forum_ui.visible:
				_forum_ui.close_phone()
			else:
				_forum_ui.open_phone(_player)


func open_npc_rpg(npc: HubNPC) -> void:
	var note_prefix: String = "[i](Você mostra uma pergunta escrita no bloco de notas)[/i]\n\n" if (_player != null and _player.is_mute_character) else ""
	var intro: String = note_prefix + "\n".join(npc.dialogue_lines)
	_open_modal(npc.display_name, intro)

	if not npc.clue_revealed:
		_add_btn("Subornar (R$ %d)" % npc.bribe_cost, func() -> void:
			var res: Dictionary = npc.attempt_bribe()
			body_text.text = String(res["text"])
			_refresh_bar()
		)
		if _player == null or not _player.is_mute_character:
			_add_btn("Intimidar (Contatos/Porte)", func() -> void:
				var res: Dictionary = npc.attempt_intimidate(_player)
				body_text.text = String(res["text"])
			)


func get_shop_ids() -> Array[String]:
	var out: Array[String] = []
	for k: Variant in SHOPS.keys():
		out.append(String(k))
	return out


func get_shop_items(shop_id: String) -> Array:
	if not SHOPS.has(shop_id):
		return []
	return (SHOPS[shop_id] as Dictionary).get("items", []) as Array


func get_lodging_price(tier: int) -> int:
	if not LODGING_TIERS.has(tier):
		return 0
	return int((LODGING_TIERS[tier] as Array)[1])


func get_lodging_days(tier: int) -> int:
	if not LODGING_TIERS.has(tier):
		return 1
	return int((LODGING_TIERS[tier] as Array)[2])


func open_shop(shop_id: String = "") -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var money_val: int = int(ss.get("money")) if ss != null else 0
	if shop_id != "" and not SHOPS.has(shop_id):
		shop_id = ""
	if shop_id == "":
		_open_modal("Comércios de Tapera (Saldo: R$ %d)" % money_val, "Escolha o comércio (SW):")
		for sid: String in get_shop_ids():
			var nm: String = String((SHOPS[sid] as Dictionary).get("name", sid))
			_add_btn(nm, func() -> void: open_shop(sid))
		return
	_open_modal("%s (Saldo: R$ %d)" % [String((SHOPS[shop_id] as Dictionary).get("name", shop_id)), money_val], "Equipamentos, máscaras e suprimentos:")
	for row: Array in get_shop_items(shop_id):
		var item_id: String = String(row[0])
		var price: int = int(row[1])
		var p: String = "res://data/items/%s.tres" % item_id
		if not ResourceLoader.exists(p):
			continue
		var it: ItemData = load(p) as ItemData
		if it != null:
			_add_btn("%s - R$%d" % [it.display_name, price], func() -> void: buy_item(it.id, price))


func buy_item(item_id: String, price: int) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	# C04.3: vitrine da Anubis so vende a quem tem a Carta da Cicera (TR-01)
	if item_id == "mascara_anubis" and ss != null and not bool(ss.call(&"has_item", "carta_cicera")):
		body_text.text = "[color=#ff6666]Vitrine bloqueada![/color] A Máscara de Anúbis só é vendida a quem trouxer a Carta da Cícera (TR-01)."
		return false
	if ss == null or not bool(ss.call(&"spend_money", price)):
		body_text.text = "[color=#ff6666]Saldo insuficiente![/color] Monetize fotos/itens no Fórum UUH [TAB]."
		return false
	ss.call(&"add_item", item_id, 1)
	if item_id == "mascara_anubis":
		(ss.get("trail_flags") as Dictionary)["tr01_anubis_unlocked"] = true
	if _player != null:
		match item_id:
			"battery_pack": _player.flashlight_battery = minf(100.0, _player.flashlight_battery + 50.0)
			"filter_cartridge": _player.mask_filter_seconds = _player.max_mask_filter_seconds
			"medkit": _player.heal(50.0, true)
			"food_ration": _player.eat_food(45.0)
			"water_bottle": _player.drink_water(50.0)
			"mask_disguise": _player.has_mask_equipped = true
	item_purchased.emit(item_id, price)
	_refresh_bar()
	var rem: int = int(ss.get("money"))
	title_label.text = "Loja Urbana de Tapera (Saldo: R$ %d)" % rem
	body_text.text = "[color=#66ffcc]Comprado: %s![/color] Adicionado à mochila." % item_id
	return true


func open_lodging_hotel() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var tier: int = int(ss.get("rented_lodging_tier")) if ss != null else 0
	_open_modal("Hospedagem Cyberpunk Tapera (Nível Atual: %d)" % tier, "Alugue para dormir, curar ferimentos, recuperar fome/sede e avançar o ciclo Dia/Noite (semanal avança 7 dias).")
	for t: int in LODGING_TIERS.keys():
		var row: Array = LODGING_TIERS[t] as Array
		var per: String = "semana" if int(row[2]) >= 7 else "noite"
		_add_btn("%s (R$ %d/%s)" % [String(row[0]), int(row[1]), per], func() -> void: rent_lodging(t, int(row[1])))
	if tier > 0:
		_add_btn("Dormir & Avançar Turno (Grátis)", rest_and_advance)


func rent_lodging(tier: int, cost: int) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"spend_money", cost)):
		body_text.text = "[color=#ff6666]Saldo insuficiente para alugar quarto![/color]"
		return false
	ss.set("rented_lodging_tier", maxi(int(ss.get("rented_lodging_tier")), tier))
	_pending_rest_days = get_lodging_days(tier)
	lodging_rented.emit(tier)
	_refresh_bar()
	body_text.text = "[color=#66ffcc]Quarto Nível %d alugado![/color] Agora você pode dormir em segurança." % tier
	_add_btn("Dormir & Avançar Turno", rest_and_advance)
	return true


func rest_and_advance() -> void:
	if _player != null:
		_player.heal(100.0, true)
		_player.eat_food(100.0)
		_player.drink_water(100.0)
		_player.stamina = _player.max_stamina
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var period_txt: String = "Dia"
	var full_moon: bool = false
	if tcm != null:
		if _pending_rest_days > 1:
			tcm.call(&"advance_hours", 24 * _pending_rest_days)
		else:
			tcm.call(&"advance_period")
		_pending_rest_days = 1
		period_txt = String(tcm.call(&"get_period_name"))
		full_moon = bool(tcm.call(&"is_full_moon"))
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null:
		ss.call(&"save_game")
	rest_completed.emit(period_txt, full_moon)
	_refresh_bar()
	body_text.text = "Descanso concluído. Turno atual: [b]%s[/b] (%s)." % [period_txt, "LUA CHEIA!" if full_moon else "Lua Normal"]


func show_overheard_notice(transcript: String) -> void:
	_open_modal("Conversa Espionada!", "[color=#ffcc44]%s[/color]\n\n[Pista registrada automaticamente no Fórum/Diário UUH]" % transcript)


func _open_modal(t: String, b: String) -> void:
	for c: Node in actions_grid.get_children():
		c.queue_free()
	title_label.text = t
	body_text.text = b
	modal_panel.visible = true
	if _player != null:
		_player.is_ui_blocking = true
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)


func close_modal() -> void:
	modal_panel.visible = false
	if _player != null:
		_player.is_ui_blocking = false
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _add_btn(lbl: String, cb: Callable) -> void:
	var btn: Button = Button.new()
	btn.text = lbl
	btn.pressed.connect(cb)
	actions_grid.add_child(btn)


func _on_prompt_changed(vis: bool, txt: String) -> void:
	prompt_label.visible = vis
	prompt_label.text = txt


func _refresh_bar() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var money_val: int = int(ss.get("money")) if ss != null else 0
	var period: String = String(tcm.call(&"get_period_name")) if tcm != null else "Noite"
	var moon: String = String(tcm.call(&"get_moon_phase_name")) if tcm != null else "Lua Nova"
	top_label.text = "Cidade de Tapera (Osasco) | %s (%s) | R$ %d | [TAB] Smartphone UUH" % [period, moon, money_val]
