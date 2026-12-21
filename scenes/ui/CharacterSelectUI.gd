class_name CharacterSelectUI
extends Control
## Tela de Seleção dos 9 Investigadores UUH com Preview 3D Cartoon Noir em tempo real.

signal character_confirmed(profile: CharacterProfile)

const CHARACTER_ORDER: Array[String] = [
	"clara_lopez", "dimitri_guerra", "mamba_black",
	"luiz_nero", "lucrecia_vasquez", "raimundo_silva",
	"sylvie_lenoir", "samir_vasconcelos", "kitsune_999"
]

@export var next_scene_path: String = "res://scenes/world/hub/Z01_CidadeTapera.tscn"

@onready var roster_grid: GridContainer = $MainHBox/LeftPanel/RosterGrid
@onready var info_label: RichTextLabel = $MainHBox/RightPanel/InfoText
@onready var preview_holder: Node3D = $MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport/PreviewStage/ModelHolder
@onready var start_btn: Button = $MainHBox/RightPanel/StartBtn

var _profiles: Array[CharacterProfile] = []
var _selected_profile: CharacterProfile = null
var _buttons_by_id: Dictionary = {} ## C03.6: id -> botao do elenco
var _trio_button: Button = null ## C03.6: criado em _ready (sem botao dedicado no .tscn literal)
var _white_tex: ImageTexture = null


func _ready() -> void:
	if not DisplayServer.get_name().to_lower().contains("headless"):
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)

	_load_profiles()
	_populate_buttons()
	start_btn.pressed.connect(_on_start_pressed)
	if not _profiles.is_empty():
		select_profile(_profiles[0])
	_setup_trio_button()
	_refresh_lock_states()  # C03.6: estado de travas ao abrir a tela


func _process(delta: float) -> void:
	if preview_holder != null:
		preview_holder.rotation.y += delta * 0.75


func _load_profiles() -> void:
	_profiles.clear()
	for cid: String in CHARACTER_ORDER:
		var p: String = "res://data/characters/%s.tres" % cid
		if ResourceLoader.exists(p):
			var prof: CharacterProfile = load(p) as CharacterProfile
			if prof != null:
				_profiles.append(prof)


func _populate_buttons() -> void:
	for c: Node in roster_grid.get_children():
		c.queue_free()
	for prof: CharacterProfile in _profiles:
		var btn: Button = Button.new()
		btn.text = "%s\n(%s)" % [prof.full_name, prof.origin_tag]
		btn.custom_minimum_size = Vector2(180, 68)
		btn.pressed.connect(func() -> void: select_profile(prof))
		roster_grid.add_child(btn)
		_buttons_by_id[prof.id] = btn


func select_profile(prof: CharacterProfile) -> void:
	_selected_profile = prof
	var traits: Array[String] = []
	if prof.is_mute:
		traits.append("Mudo (Furtividade extrema / Notas)")
	if prof.cursed_full_moon:
		traits.append("Surtos na Lua Cheia")
	if prof.uv_vision:
		traits.append("Percepção UV/Oculta")
	if prof.has_oni_mask:
		traits.append("Máscara Raposa/Oni/Hannya Anti-ID")
	if prof.intimidation_bonus >= 0.7:
		traits.append("Contatos p/ Intimidar Vigias")
	var trait_str: String = ", ".join(traits) if not traits.is_empty() else "Padrão equilibrado"

	info_label.text = "[b][font_size=22]%s[/font_size][/b] ([i]%s[/i])\n%s — %s\n\n%s\n\n[b]Saldo Inicial:[/b] R$ %d\n[b]Equipamentos:[/b] %s\n[b]Traço Único:[/b] %s\n[b]Monetização UUH:[/b] %s\n[b]Meta Pessoal:[/b] %s" % [
		prof.full_name, prof.codename, prof.archetype, prof.origin_tag,
		prof.bio, prof.starting_money, ", ".join(prof.starting_items),
		trait_str, prof.monetization_focus, prof.personal_goal
	]
	_spawn_3d_preview(prof.model_path)


func _spawn_3d_preview(glb_path: String) -> void:
	if preview_holder == null:
		return
	for c: Node in preview_holder.get_children():
		c.queue_free()
	if not ResourceLoader.exists(glb_path):
		return
	var ps: PackedScene = load(glb_path) as PackedScene
	if ps == null:
		return
	var inst: Node3D = ps.instantiate() as Node3D
	inst.rotation.y = 0.0 ## UPD-075: medido — forward do FBX e' +Z em rot=0 (spine_01), camera do preview ao sul ve a frente
	_apply_noir_preview(inst)
	preview_holder.add_child(inst)
	var ap: AnimationPlayer = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		for a: StringName in ap.get_animation_list():
			if String(a).contains("Idle"):
				var anim: Animation = ap.get_animation(a)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
				ap.play(a)
				break


func _apply_noir_preview(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null or out_sh == null:
		return
	var out_mat: ShaderMaterial = ShaderMaterial.new()
	out_mat.shader = out_sh
	# UPD-075: 0.008 vira blob preto no FBX cm-escala (mesma causa do UPD-069 no Player)
	out_mat.set_shader_parameter("outline_width", 0.00008)
	for n: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in range(mi.mesh.get_surface_count()):
			var src: Material = mi.get_active_material(s)
			var sm: ShaderMaterial = ShaderMaterial.new()
			sm.shader = toon_sh
			var tint: Color = (src as StandardMaterial3D).albedo_color if (src is StandardMaterial3D) else Color.WHITE
			# UPD-075: usar o albedo real da malha (o literal forcava branco e lavava o modelo)
			var tex: Texture2D = _white_tex
			if src is StandardMaterial3D and (src as StandardMaterial3D).albedo_texture != null:
				tex = (src as StandardMaterial3D).albedo_texture
			sm.set_shader_parameter("albedo_tex", tex)
			sm.set_shader_parameter("tint_color", tint)
			sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)


func _on_start_pressed() -> void:
	if _selected_profile == null:
		return
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null and ss.has_method(&"start_new_game"):
		ss.call(&"start_new_game", _selected_profile)
	character_confirmed.emit(_selected_profile)
	if ResourceLoader.exists(next_scene_path):
		var zr: Node = get_node_or_null("/root/ZoneRouter")
		if zr != null and zr.has_method(&"change_zone"):
			zr.call(&"change_zone", next_scene_path)
		else:
			get_tree().change_scene_to_file(next_scene_path)


func get_loaded_profile_count() -> int:
	return _profiles.size()


# --- Adendo C03.6 (UPD-078): estado de travas e montagem de trio ---
func _setup_trio_button() -> void:
	_trio_button = Button.new()
	_trio_button.name = "TrioButton"
	_trio_button.text = "Montar Trio (Rank E+)"
	_trio_button.tooltip_text = "Requer Rank E (50 estrelas) no personagem ativo"
	_trio_button.pressed.connect(_on_trio_pressed)
	var rp: Node = get_node_or_null("MainHBox/RightPanel")
	if rp != null:
		rp.add_child(_trio_button)


func _all_character_ids() -> Array[String]:
	return CHARACTER_ORDER.duplicate()


func _button_for(cid: String) -> Button:
	return _buttons_by_id.get(cid) as Button


func _refresh_lock_states() -> void:
	for cid: String in _all_character_ids(): ## ids ja usados pelo botao de selecao do Sprint-03
		var btn: Button = _button_for(cid)
		if btn == null:
			continue
		var profile: CharacterProfile = SaveSystem.get_profile_by_id(cid)
		var is_special: bool = profile != null and profile.is_special
		var unlocked: bool = (not is_special) or (cid in SaveSystem.unlocked_specials)
		btn.disabled = not unlocked
		btn.tooltip_text = _lock_reason_text(cid, is_special) if not unlocked else ""
	# Trio: botao/habilitacao so quando o selecionado tem Rank E (50+ estrelas)
	if _trio_button != null:
		_trio_button.disabled = not SaveSystem.trio_unlocked_for(SaveSystem.active_character_id)


func _lock_reason_text(cid: String, is_special: bool) -> String:
	# Requisitos que faltam (GDD 3.3): Rank C nos 6 normais + flag do item de lore.
	if not is_special:
		return ""
	var parts: Array[String] = []
	var faltam: Array[String] = []
	for n: String in ["clara_lopez", "dimitri_guerra", "mamba_black", "luiz_nero", "lucrecia_vasquez", "raimundo_silva"]:
		var st: int = SaveSystem.character_stars(n)
		if st < 100:
			faltam.append("%s (%d★ faltando)" % [n, 100 - st])
	if not faltam.is_empty():
		parts.append("Rank C em todos os normais — faltam: " + ", ".join(faltam))
	var prof: CharacterProfile = SaveSystem.get_profile_by_id(cid)
	if prof != null and prof.unlock_item_id != "" and not bool(SaveSystem.trail_flags.get("unlock_" + prof.unlock_item_id, false)):
		var item_name: String = {"mascara_raposa": "Máscara de Raposa", "item_franca_sylvie": "Item da França", "item_bushcraft_samir": "Item Bushcraft"}.get(prof.unlock_item_id, prof.unlock_item_id)
		parts.append("Item: " + item_name)
	return " + ".join(parts)


func _on_trio_pressed() -> void:
	# Montagem minima (C03.6): grava os 2 primeiros companheiros destravados (placeholder ate o seletor dedicado).
	var active_id: String = SaveSystem.active_character_id
	if not SaveSystem.trio_unlocked_for(active_id):
		return
	var comps: Array[String] = []
	for cid: String in CHARACTER_ORDER:
		if cid == active_id or comps.size() >= 2:
			continue
		var p: CharacterProfile = SaveSystem.get_profile_by_id(cid)
		var sp: bool = p != null and p.is_special
		if (not sp) or (cid in SaveSystem.unlocked_specials):
			comps.append(cid)
	SaveSystem.trio_by_character[active_id] = comps
	_refresh_lock_states()
