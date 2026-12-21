class_name HubNPC
extends CharacterBody3D

signal dialogue_requested(npc: HubNPC)

@export var npc_id: String = "ermitao_osasco"
@export var display_name: String = "Informante do Beco"
@export var model_path: String = "res://assets/models/characters/npc_ermitao.fbx"
@export var hide_if_active_player_id: String = ""
@export var dialogue_lines: Array[String] = ["Se vai subir pro Morro Velho de noite, leve água pra apagar fios em curto."]
@export var secret_clue_id: String = "clue_z02_casarao_fire"
@export var secret_clue_text: String = "O morador escondido no Casarão se acalma se você apagar a lanterna e oferecer comida."
@export var bribe_cost: int = 80
@export var intimidation_difficulty: float = 0.50

var _anim_player: AnimationPlayer = null
var _white_tex: ImageTexture = null
var clue_revealed: bool = false


func _ready() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if hide_if_active_player_id != "" and ss != null and String(ss.get("active_character_id")) == hide_if_active_player_id:
		visible = false
		process_mode = Node.PROCESS_MODE_DISABLED
		return

	var img: Image = Image.create(2, 2, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	_white_tex = ImageTexture.create_from_image(img)
	_spawn_model()

	var trig: InteractableTrigger = get_node_or_null("InteractableTrigger") as InteractableTrigger
	if trig != null:
		trig.prompt_text = "[E] Falar com %s" % display_name
		trig.triggered.connect(_on_interacted)


func _spawn_model() -> void:
	var visual: Node3D = get_node_or_null("VisualRoot") as Node3D
	if visual == null or not ResourceLoader.exists(model_path):
		return
	var ps: PackedScene = load(model_path) as PackedScene
	if ps == null:
		return
	var inst: Node3D = ps.instantiate() as Node3D
	_apply_noir_shader(inst)
	visual.add_child(inst)
	_anim_player = inst.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _anim_player != null:
		# UPD-080: prefere o Idle exato (a lista tem duplicatas Human_rig|Idle do import antigo)
		var idle_name: StringName = &"Idle" if _anim_player.get_animation_list().has("Idle") else &""
		if idle_name == &"":
			for a: StringName in _anim_player.get_animation_list():
				if String(a).contains("Idle") and not String(a).contains("Crouch"):
					idle_name = a
					break
		if idle_name != &"":
			var anim: Animation = _anim_player.get_animation(idle_name)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR
			_anim_player.play(idle_name)


func _apply_noir_shader(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null or out_sh == null:
		return
	var out_mat: ShaderMaterial = ShaderMaterial.new()
	out_mat.shader = out_sh
	# UPD-080: 0.008 vira blob preto nos FBX cm-escala (causa medida UPD-069)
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
			var tex: Texture2D = _white_tex
			if src is StandardMaterial3D and (src as StandardMaterial3D).albedo_texture != null:
				tex = (src as StandardMaterial3D).albedo_texture
			sm.set_shader_parameter("albedo_tex", tex)
			sm.set_shader_parameter("tint_color", tint)
			sm.next_pass = out_mat
			mi.set_surface_override_material(s, sm)


func _on_interacted(player: Node, _payload: Dictionary) -> void:
	if player is Node3D:
		var lp: Vector3 = (player as Node3D).global_position
		lp.y = global_position.y
		look_at(lp, Vector3.UP)
	dialogue_requested.emit(self)


func attempt_bribe() -> Dictionary:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"spend_money", bribe_cost)):
		return {"ok": false, "text": "Dinheiro insuficiente para suborno (custa R$ %d)." % bribe_cost}
	clue_revealed = true
	if secret_clue_id != "":
		ss.call(&"unlock_clue", secret_clue_id)
	return {"ok": true, "text": "[Suborno aceito - R$ %d]: %s" % [bribe_cost, secret_clue_text]}


func attempt_intimidate(player: Player) -> Dictionary:
	if player != null and player.is_mute_character:
		return {"ok": false, "text": "(Raimundo é mudo e não pode intimidar verbalmente — tente subornar ou usar gestos/bloco.)"}
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var prof: CharacterProfile = ss.call(&"get_active_profile") as CharacterProfile if ss != null else null
	var bonus: float = prof.intimidation_bonus if prof != null else 0.0
	if bonus >= intimidation_difficulty:
		clue_revealed = true
		if secret_clue_id != "" and ss != null:
			ss.call(&"unlock_clue", secret_clue_id)
		return {"ok": true, "text": "[Intimidação bem-sucedida]: %s" % secret_clue_text}
	return {"ok": false, "text": "%s não se intimidou com você. Tente subornar ou espionar outros contatos." % display_name}


func get_animation_player() -> AnimationPlayer:
	return _anim_player
