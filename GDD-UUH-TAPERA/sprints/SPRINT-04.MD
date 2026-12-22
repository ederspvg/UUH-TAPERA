# SPRINT-04.MD — `Z01_CidadeTapera` Real (Osasco Neon, Terreno, RPG Social & Loja)

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`04.1` $\rightarrow$ `04.2` $\rightarrow$ `04.3` $\rightarrow$ `04.4`) atualizando `STATUS.MD` após cada passo.
> * **NÃO** improvise scripts; copie literalmente os scripts completos abaixo (todos com tipagem estrita e compatíveis com `Terrain3D v1.1.0+` e `SaveSystem`).

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Infraestrutura Reutilizável (usada nas Zonas `Z01`–`Z05`):**
  * `scripts/TerrainLoader.gd`
  * `scripts/FloraScatter.gd`
  * `scripts/InteractableTrigger.gd`
  * `scripts/EavesdropZone.gd`
* **NPCs & Interface do Hub:**
  * `scenes/npcs/HubNPC.gd` & `scenes/npcs/HubNPC.tscn`
  * `scenes/ui/HubOverlayUI.gd` & `scenes/ui/HubOverlayUI.tscn`
* **Cena da Cidade Segura (`Z01`):**
  * `scenes/world/hub/Z01_CidadeTapera.gd` & `scenes/world/hub/Z01_CidadeTapera.tscn`
* **Testes:**
  * `tests/integration/test_sprint04_z01_hub_real.gd` (Portão A)

---

## 1. SUB-TAREFA `04.1` — `TerrainLoader.gd`, `FloraScatter.gd` & `InteractableTrigger.gd`

### Passo 1.1: Criar `res://scripts/TerrainLoader.gd`
Importa `*_height16.png` e `*_splat.png` em `Terrain3D` (`FORMAT_RF` + `Terrain3DUtil`), registrando texturas Cartoon Noir `512x512` e ativando colisão física real:

```gdscript
class_name TerrainLoader
extends Node3D
## Carrega heightmap 16-bit e splatmap (RGB) em Terrain3D v1.1.0+ com colisão e texturas 512px.

@export var zone_key: String = "z01_cidade_osasco"
@export var world_size: float = 256.0
@export var max_height: float = 28.0
@export var region_pixels: int = 512

var terrain: Node = null
var _fallback_height_img: Image = null


func build_terrain() -> Node:
	if terrain != null and is_instance_valid(terrain):
		terrain.queue_free()
		terrain = null

	var height_path: String = "res://assets/terrain/%s_height16.png" % zone_key
	var splat_path: String = "res://assets/terrain/%s_splat.png" % zone_key
	var h_src: Image = _load_image_safe(height_path)
	var s_src: Image = _load_image_safe(splat_path)
	if h_src == null:
		push_error("[TerrainLoader] Heightmap ausente: " + height_path)
		return null

	if h_src.get_width() != region_pixels or h_src.get_height() != region_pixels:
		h_src.resize(region_pixels, region_pixels, Image.INTERPOLATE_BILINEAR)
	if s_src != null and (s_src.get_width() != region_pixels or s_src.get_height() != region_pixels):
		s_src.resize(region_pixels, region_pixels, Image.INTERPOLATE_BILINEAR)
	_fallback_height_img = h_src

	if not ClassDB.class_exists(&"Terrain3D"):
		push_error("[TerrainLoader] Terrain3D GDExtension não carregado!")
		return null

	var t3d: Node = ClassDB.instantiate(&"Terrain3D") as Node
	t3d.name = "Terrain3D"
	t3d.set(&"region_size", 512)
	t3d.set(&"vertex_spacing", world_size / float(region_pixels))
	add_child(t3d)
	terrain = t3d

	var rf_height: Image = Image.create(region_pixels, region_pixels, false, Image.FORMAT_RF)
	var rf_control: Image = Image.create(region_pixels, region_pixels, false, Image.FORMAT_RF)
	var has_util: bool = ClassDB.class_exists(&"Terrain3DUtil")

	for y: int in range(region_pixels):
		for x: int in range(region_pixels):
			var h_norm: float = h_src.get_pixel(x, y).r
			rf_height.set_pixel(x, y, Color(h_norm * max_height, 0.0, 0.0, 1.0))

			var ctrl_float: float = 0.0
			if s_src != null and has_util:
				var sp: Color = s_src.get_pixel(x, y)
				var base_id: int = 0
				var over_id: int = 1
				var blend_val: int = clampi(int(round(sp.g * 255.0)), 0, 255)
				if sp.b > sp.g and sp.b > 0.25:
					over_id = 2
					blend_val = clampi(int(round(sp.b * 255.0)), 0, 255)
				var bits: int = Terrain3DUtil.enc_base(base_id) | Terrain3DUtil.enc_overlay(over_id) | Terrain3DUtil.enc_blend(blend_val) | Terrain3DUtil.enc_auto(false)
				ctrl_float = Terrain3DUtil.as_float(bits)
			rf_control.set_pixel(x, y, Color(ctrl_float, 0.0, 0.0, 1.0))

	var data_obj: Object = t3d.get(&"data") as Object
	if data_obj != null and data_obj.has_method(&"import_images"):
		var offset: Vector3 = Vector3(-world_size * 0.5, 0.0, -world_size * 0.5)
		data_obj.call(&"import_images", [rf_height, rf_control, null], offset, 0.0, 1.0)

	_configure_assets(t3d)
	_enable_collision(t3d)
	return t3d


func get_ground_height(world_x: float, world_z: float) -> float:
	if terrain != null:
		var data_obj: Object = terrain.get(&"data") as Object
		if data_obj != null and data_obj.has_method(&"get_height"):
			var h: float = float(data_obj.call(&"get_height", Vector3(world_x, 120.0, world_z)))
			if not is_nan(h) and not is_inf(h):
				return h
	if _fallback_height_img != null:
		var u: float = clampf(world_x / world_size + 0.5, 0.0, 1.0)
		var v: float = clampf(world_z / world_size + 0.5, 0.0, 1.0)
		var px: int = clampi(int(round(u * float(region_pixels - 1))), 0, region_pixels - 1)
		var py: int = clampi(int(round(v * float(region_pixels - 1))), 0, region_pixels - 1)
		return _fallback_height_img.get_pixel(px, py).r * max_height
	return 0.0


func _configure_assets(t3d: Node) -> void:
	if not ClassDB.class_exists(&"Terrain3DAssets") or not ClassDB.class_exists(&"Terrain3DTextureAsset"):
		return
	var assets_obj: Object = ClassDB.instantiate(&"Terrain3DAssets") as Object
	var slots: Array[Array] = [
		["Mata", "res://assets/textures/forest_mud_albedo.png", "res://assets/textures/forest_mud_normal.png", 0.14],
		["Estrada", "res://assets/textures/cobble_road_albedo.png", "res://assets/textures/cobble_road_normal.png", 0.22],
		["Rocha", "res://assets/textures/concrete_mold_albedo.png", "res://assets/textures/concrete_mold_normal.png", 0.18],
	]
	var tex_list: Array = []
	for idx: int in range(slots.size()):
		var entry: Array = slots[idx]
		var ta: Resource = ClassDB.instantiate(&"Terrain3DTextureAsset") as Resource
		if ta == null:
			continue
		ta.set(&"name", entry[0])
		ta.set(&"texture_id", idx)
		ta.set(&"uv_scale", float(entry[3]))
		var alb: Texture2D = load(entry[1]) as Texture2D
		var nrm: Texture2D = load(entry[2]) as Texture2D
		if alb != null:
			ta.set(&"albedo_texture", alb)
		if nrm != null:
			ta.set(&"normal_texture", nrm)
		tex_list.append(ta)

	assets_obj.set(&"texture_list", tex_list)
	t3d.set(&"assets", assets_obj)


func _enable_collision(t3d: Node) -> void:
	var col_obj: Object = t3d.get(&"collision") as Object
	if col_obj != null:
		col_obj.set(&"mode", 1)
	if t3d.has_method(&"update_collision"):
		t3d.call(&"update_collision")


func _load_image_safe(res_path: String) -> Image:
	var abs_path: String = ProjectSettings.globalize_path(res_path)
	if FileAccess.file_exists(abs_path):
		return Image.load_from_file(abs_path)
	var tex: Texture2D = load(res_path) as Texture2D
	return tex.get_image() if tex != null else null
```

### Passo 1.2: Criar `res://scripts/FloraScatter.gd`
```gdscript
class_name FloraScatter
extends Node3D
## Instancia Mata Atlântica (árvores e samambaias) via MultiMeshInstance3D sobre o terreno.

@export var meta_json_path: String = "res://assets/terrain/z01_cidade_osasco_meta.json"
@export var max_trees: int = 240
@export var fern_count: int = 140


func scatter_from_meta(terrain_loader: TerrainLoader) -> void:
	for child: Node in get_children():
		child.queue_free()
	if not FileAccess.file_exists(meta_json_path):
		push_warning("[FloraScatter] Meta JSON não encontrado: " + meta_json_path)
		return
	var file: FileAccess = FileAccess.open(meta_json_path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not (parsed is Dictionary):
		return
	var spawns: Array = (parsed as Dictionary).get("tree_spawns", [])
	if spawns.is_empty():
		return

	var tree_paths: Array[String] = [
		"res://assets/models/flora/tree_atlantic_v1.glb",
		"res://assets/models/flora/tree_atlantic_v2.glb",
		"res://assets/models/flora/tree_atlantic_v3.glb",
	]
	var buckets: Array[Array] = [[], [], []]
	for i: int in range(mini(spawns.size(), max_trees)):
		var pt: Dictionary = spawns[i] as Dictionary
		var wx: float = float(pt.get("x", 0.0))
		var wz: float = float(pt.get("z", 0.0))
		var wy: float = terrain_loader.get_ground_height(wx, wz) - 0.15
		var s: float = float(pt.get("scale", 1.0))
		var ry: float = float(pt.get("rot_y", 0.0))
		buckets[i % 3].append(Transform3D(Basis(Vector3.UP, ry).scaled(Vector3(s, s, s)), Vector3(wx, wy, wz)))

	for v_idx: int in range(3):
		_create_multimesh_batch("Trees_V%d" % (v_idx + 1), tree_paths[v_idx], buckets[v_idx], true)

	var fern_xforms: Array = []
	for i: int in range(mini(spawns.size(), fern_count)):
		var pt: Dictionary = spawns[i] as Dictionary
		var wx: float = float(pt.get("x", 0.0)) + sin(float(i)) * 1.6
		var wz: float = float(pt.get("z", 0.0)) + cos(float(i)) * 1.6
		var wy: float = terrain_loader.get_ground_height(wx, wz) - 0.05
		var s: float = 0.75 + float(i % 4) * 0.2
		fern_xforms.append(Transform3D(Basis(Vector3.UP, float(i) * 1.1).scaled(Vector3(s, s, s)), Vector3(wx, wy, wz)))
	_create_multimesh_batch("Ferns", "res://assets/models/flora/fern_atlantic.glb", fern_xforms, false)


func _create_multimesh_batch(node_name: String, glb_path: String, xforms: Array, cast_shadows: bool) -> void:
	if xforms.is_empty() or not ResourceLoader.exists(glb_path):
		return
	var packed: PackedScene = load(glb_path) as PackedScene
	if packed == null:
		return
	var temp: Node = packed.instantiate()
	var meshes: Array[Node] = temp.find_children("*", "MeshInstance3D", true, false)
	for m_idx: int in range(meshes.size()):
		var src_mi: MeshInstance3D = meshes[m_idx] as MeshInstance3D
		if src_mi.mesh == null:
			continue
		var mm: MultiMesh = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = src_mi.mesh
		mm.instance_count = xforms.size()
		for i: int in range(xforms.size()):
			mm.set_instance_transform(i, (xforms[i] as Transform3D) * src_mi.transform)
		var mmi: MultiMeshInstance3D = MultiMeshInstance3D.new()
		mmi.name = "%s_%d" % [node_name, m_idx]
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
	temp.free()
```

### Passo 1.3: Criar `res://scripts/InteractableTrigger.gd` & `res://scripts/EavesdropZone.gd`
`InteractableTrigger.gd`:
```gdscript
class_name InteractableTrigger
extends Area3D

signal triggered(player: Node, payload: Dictionary)

@export var prompt_text: String = "[E] Interagir"
@export var action_id: StringName = &"generic"
@export var payload: Dictionary = {}

var _player_inside: Node = null


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _unhandled_input(event: InputEvent) -> void:
	if _player_inside != null and event.is_action_pressed(&"interact"):
		trigger_now(_player_inside)


func trigger_now(actor: Node) -> void:
	triggered.emit(actor, payload)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"interaction_triggered"):
		eb.emit_signal(&"interaction_triggered", action_id, payload)


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group(&"player"):
		_player_inside = body
		var eb: Node = get_node_or_null("/root/EventBus")
		if eb != null and eb.has_signal(&"interaction_prompt_changed"):
			eb.emit_signal(&"interaction_prompt_changed", true, prompt_text)


func _on_body_exited(body: Node3D) -> void:
	if body == _player_inside:
		_player_inside = null
		var eb: Node = get_node_or_null("/root/EventBus")
		if eb != null and eb.has_signal(&"interaction_prompt_changed"):
			eb.emit_signal(&"interaction_prompt_changed", false, "")
```

`res://scripts/EavesdropZone.gd` (Sistema de **Espionagem de Conversas** de NPCs na cidade):
```gdscript
class_name EavesdropZone
extends Area3D
## Permite espiar conversas secretas de NPCs próximos para desbloquear pistas sem pagar suborno.

signal conversation_overheard(clue_id: String, transcript: String)

@export var clue_id: String = "clue_casarao_key_location"
@export var transcript: String = "Você escutou dois vigias na esquina: 'A chave do portão da Velha Estação ficou caída no quarto dos fundos do Casarão do Morro Velho...'"

var _heard: bool = false


func _ready() -> void:
	collision_layer = 8
	collision_mask = 2
	monitoring = true
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if _heard or not body.is_in_group(&"player"):
		return
	trigger_overhear()


func trigger_overhear() -> void:
	if _heard:
		return
	_heard = true
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss != null and ss.has_method(&"unlock_clue"):
		ss.call(&"unlock_clue", clue_id)
	conversation_overheard.emit(clue_id, transcript)
```

> **Checkpoint `04.1`:** Atualize `STATUS.MD` marcando `04.1` como `[x]`.

---

## 2. SUB-TAREFA `04.2` & `04.3` — `HubNPC`, `HubOverlayUI` (RPG SOCIAL & LOJA) & `Z01_CidadeTapera`

### Passo 2.1: Criar `res://scenes/npcs/HubNPC.gd` & `HubNPC.tscn`
Inclui shader **Cartoon Noir** (`0.008`), animação `Idle`, ocultação automática se for o personagem ativo, modo silencioso para **Raimundo (mudo)** e suporte a **Suborno (`R$`)** e **Intimidação**:

```gdscript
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
		for a: StringName in _anim_player.get_animation_list():
			if String(a).contains("Idle"):
				var anim: Animation = _anim_player.get_animation(a)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
				_anim_player.play(a)
				break


func _apply_noir_shader(root_node: Node) -> void:
	var toon_sh: Shader = load("res://assets/shaders/toon_comic_noir.gdshader") as Shader
	var out_sh: Shader = load("res://assets/shaders/outline_inverted_hull.gdshader") as Shader
	if toon_sh == null or out_sh == null:
		return
	var out_mat: ShaderMaterial = ShaderMaterial.new()
	out_mat.shader = out_sh
	out_mat.set_shader_parameter("outline_width", 0.008)
	for n: Node in root_node.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in range(mi.mesh.get_surface_count()):
			var src: Material = mi.get_active_material(s)
			var sm: ShaderMaterial = ShaderMaterial.new()
			sm.shader = toon_sh
			var tint: Color = (src as StandardMaterial3D).albedo_color if (src is StandardMaterial3D) else Color.WHITE
			sm.set_shader_parameter("albedo_tex", _white_tex)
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
```

`res://scenes/npcs/HubNPC.tscn`:
```ini
[gd_scene load_steps=5 format=3]

[ext_resource type="Script" path="res://scenes/npcs/HubNPC.gd" id="1_npc"]
[ext_resource type="Script" path="res://scripts/InteractableTrigger.gd" id="2_trig"]

[sub_resource type="CapsuleShape3D" id="CapsuleShape3D_npc"]
radius = 0.35
height = 1.72

[sub_resource type="SphereShape3D" id="SphereShape3D_int"]
radius = 2.4

[node name="HubNPC" type="CharacterBody3D"]
collision_layer = 4
collision_mask = 5
script = ExtResource("1_npc")

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0.86, 0)
shape = SubResource("CapsuleShape3D_npc")

[node name="VisualRoot" type="Node3D" parent="."]

[node name="InteractableTrigger" type="Area3D" parent="."]
script = ExtResource("2_trig")

[node name="CollisionShape3D" type="CollisionShape3D" parent="InteractableTrigger"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1.0, 0)
shape = SubResource("SphereShape3D_int")
```

### Passo 2.2: Criar `res://scenes/ui/HubOverlayUI.gd` & `.tscn`
Gerencia **Loja Completa** (catálogos COM_SW_* do mapa — Adendo C04.1; base original de 14 itens), **Aluguel de Hospedagens** (R$40/75/90 por noite; R$320/480 por semana), **Descanso Dia$\leftrightarrow$Noite + Lua Cheia**, **Diálogos RPG (Suborno / Intimidação / Bloco de Notas do Raimundo)** e **Notificações de Espionagem**, além de conectar-se ao `ForumSmartphoneUI` via tecla `TAB`!

```gdscript
class_name HubOverlayUI
extends CanvasLayer
## UI do Hub Z01 (Vila de Tapera / Osasco): Prompts [E], Loja Completa, Hospedagem e RPG Social.

signal lodging_rented(tier: int)
signal item_purchased(item_id: String, price: int)
signal rest_completed(period_name: String, is_full_moon: bool)

const SHOP_ITEMS: Array[String] = [
	"camera_dslr", "flashlight_tactical", "pocket_knife", "crowbar",
	"climbing_hook", "rope", "tent", "mask_disguise",
	"filter_cartridge", "battery_pack", "medkit", "food_ration", "water_bottle", "flare"
]

@onready var top_label: Label = $TopBarLabel
@onready var prompt_label: Label = $PromptLabel
@onready var modal_panel: PanelContainer = $ModalPanel
@onready var title_label: Label = $ModalPanel/VBox/TitleLabel
@onready var body_text: RichTextLabel = $ModalPanel/VBox/BodyText
@onready var actions_grid: GridContainer = $ModalPanel/VBox/ActionsGrid
@onready var close_btn: Button = $ModalPanel/VBox/CloseBtn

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


func open_shop() -> void:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	var money_val: int = int(ss.get("money")) if ss != null else 0
	_open_modal("Loja Urbana de Tapera (Saldo: R$ %d)" % money_val, "Equipamentos de Urbex, máscaras e suprimentos de sobrevivência:")
	for item_id: String in SHOP_ITEMS:
		var p: String = "res://data/items/%s.tres" % item_id
		if not ResourceLoader.exists(p):
			continue
		var it: ItemData = load(p) as ItemData
		if it != null:
			_add_btn("%s - R$%d" % [it.display_name, it.price], func() -> void: buy_item(it.id, it.price))


func buy_item(item_id: String, price: int) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"spend_money", price)):
		body_text.text = "[color=#ff6666]Saldo insuficiente![/color] Monetize fotos/itens no Fórum UUH [TAB]."
		return false
	ss.call(&"add_item", item_id, 1)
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
	_open_modal("Hospedagem Cyberpunk Tapera (Nível Atual: %d)" % tier, "Alugue um quarto para dormir, curar ferimentos, recuperar fome/sede e avançar o ciclo Dia/Noite.")
	_add_btn("Alugar Quarto Simples (R$ 40)", func() -> void: rent_lodging(1, 40))
	_add_btn("Alugar Suíte Segura c/ PC (R$ 90)", func() -> void: rent_lodging(2, 90))
	if tier > 0:
		_add_btn("Dormir & Avançar Turno (Grátis)", rest_and_advance)


func rent_lodging(tier: int, cost: int) -> bool:
	var ss: Node = get_node_or_null("/root/SaveSystem")
	if ss == null or not bool(ss.call(&"spend_money", cost)):
		body_text.text = "[color=#ff6666]Saldo insuficiente para alugar quarto![/color]"
		return false
	ss.set("rented_lodging_tier", maxi(int(ss.get("rented_lodging_tier")), tier))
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
		tcm.call(&"advance_period")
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
```

`res://scenes/ui/HubOverlayUI.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/ui/HubOverlayUI.gd" id="1_hubui"]

[node name="HubOverlayUI" type="CanvasLayer"]
script = ExtResource("1_hubui")

[node name="TopBarLabel" type="Label" parent="."]
offset_left = 18.0
offset_top = 12.0
offset_right = 780.0
offset_bottom = 42.0
text = "Cidade de Tapera"

[node name="PromptLabel" type="Label" parent="."]
anchors_preset = 7
anchor_left = 0.5
anchor_top = 1.0
anchor_right = 0.5
anchor_bottom = 1.0
offset_left = -240.0
offset_top = -78.0
offset_right = 240.0
offset_bottom = -42.0
horizontal_alignment = 1
text = "[E] Interagir"

[node name="ModalPanel" type="PanelContainer" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -350.0
offset_top = -220.0
offset_right = 350.0
offset_bottom = 220.0

[node name="VBox" type="VBoxContainer" parent="ModalPanel"]
layout_mode = 2

[node name="TitleLabel" type="Label" parent="ModalPanel/VBox"]
layout_mode = 2
text = "Tapera"

[node name="BodyText" type="RichTextLabel" parent="ModalPanel/VBox"]
custom_minimum_size = Vector2(0, 170)
layout_mode = 2
size_flags_vertical = 3
bbcode_enabled = true

[node name="ActionsGrid" type="GridContainer" parent="ModalPanel/VBox"]
layout_mode = 2
columns = 2

[node name="CloseBtn" type="Button" parent="ModalPanel/VBox"]
layout_mode = 2
text = "Fechar [TAB / ESC]"
```

### Passo 2.3: Construir `res://scenes/world/hub/Z01_CidadeTapera.gd` & `.tscn`
```gdscript
extends Node3D
## Hub Z01: Cidade de Tapera (Osasco Cyberpunk Neon + Terrain3D + Mata MultiMesh + RPG Social).

var terrain_loader: TerrainLoader = null
var flora_scatter: FloraScatter = null
var player_node: Player = null
var hub_ui: HubOverlayUI = null
var forum_ui: ForumSmartphoneUI = null
var _world_env: WorldEnvironment = null
var _sky_light: DirectionalLight3D = null


func _ready() -> void:
	_setup_atmosphere()
	_build_terrain_and_flora()
	_build_city_osasco()
	_spawn_hub_npcs_and_eavesdrop()
	_spawn_player_and_uis()
	_apply_lighting_cycle()

	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null and tcm.has_signal(&"period_changed"):
		pass
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"period_changed"):
		eb.connect(&"period_changed", func(_p: String, _m: bool) -> void: _apply_lighting_cycle())


func _setup_atmosphere() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.02, 0.03, 0.05)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.14, 0.18, 0.28)
	env.ambient_light_energy = 0.35
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = Color(0.06, 0.09, 0.16)
	env.fog_density = 0.025

	_world_env = WorldEnvironment.new()
	_world_env.name = "WorldEnvironment"
	_world_env.environment = env
	add_child(_world_env)

	_sky_light = DirectionalLight3D.new()
	_sky_light.name = "MoonLight"
	_sky_light.rotation_degrees = Vector3(-42.0, 30.0, 0.0)
	_sky_light.light_color = Color(0.55, 0.70, 0.94)
	_sky_light.light_energy = 0.62
	_sky_light.shadow_enabled = true
	add_child(_sky_light)


func _build_terrain_and_flora() -> void:
	terrain_loader = TerrainLoader.new()
	terrain_loader.name = "TerrainLoader"
	terrain_loader.zone_key = "z01_cidade_osasco"
	add_child(terrain_loader)
	terrain_loader.build_terrain()

	flora_scatter = FloraScatter.new()
	flora_scatter.name = "FloraScatter"
	flora_scatter.meta_json_path = "res://assets/terrain/z01_cidade_osasco_meta.json"
	add_child(flora_scatter)
	flora_scatter.scatter_from_meta(terrain_loader)


func _build_city_osasco() -> void:
	var root_b: Node3D = Node3D.new()
	root_b.name = "CityBuildings"
	add_child(root_b)

	# Hotel / Hospedagem Cyberpunk Neon à esquerda
	_spawn_building(root_b, "Hotel_Osasco_Neon", "res://assets/models/kits/cidade_osasco/osasco_hotel_neon.glb", -11.5, 1.0, PI * 0.5, Vector3(11.2, 6.4, 8.8))
	# Loja Urbana Neon à direita
	_spawn_building(root_b, "Loja_Urbana_Neon", "res://assets/models/kits/cidade_osasco/osasco_shop_neon.glb", 10.2, -2.0, -PI * 0.5, Vector3(8.2, 4.2, 6.8))
	# Casas periféricas completando a rua de Tapera
	_spawn_building(root_b, "Casa_Tapera_01", "res://assets/models/kits/cidade_osasco/house_paranapiacaba.glb", -10.5, -14.5, PI * 0.5, Vector3(7.4, 4.2, 7.6))
	_spawn_building(root_b, "Casa_Tapera_02", "res://assets/models/kits/cidade_osasco/house_paranapiacaba.glb", 10.5, -16.5, -PI * 0.5, Vector3(7.4, 4.2, 7.6))
	# Terminal PC Público na calçada do Hotel (acesso ao site UUH!)
	_spawn_building(root_b, "PC_Terminal_UUH", "res://assets/models/kits/cidade_osasco/streetlamp_neon.glb" if false else "res://assets/models/kits/usina_atlantica/retro_computer_terminal.glb", -5.8, 3.8, PI * 0.35, Vector3(1.5, 1.4, 1.0))

	# Postes Neon Ciano & Magenta alternados na neblina
	var lamp_colors: Array[Color] = [Color(0.08, 0.92, 0.88), Color(0.92, 0.16, 0.62)]
	var l_idx: int = 0
	for lz: float in [-24.0, -12.0, 0.0, 12.0]:
		var lx: float = -4.2 if l_idx % 2 == 0 else 4.2
		_spawn_neon_lamp(root_b, lx, lz, -PI * 0.5 if lx < 0.0 else PI * 0.5, lamp_colors[l_idx % 2])
		l_idx += 1

	# Cerca ao fundo norte (-Z) separando da Serra
	for fx: float in [-14.0, -10.0, -6.0, 6.0, 10.0, 14.0]:
		_spawn_building(root_b, "Fence_%d" % int(fx), "res://assets/models/kits/cidade_osasco/fence_4m.glb", fx, -30.0, 0.0, Vector3(4.0, 1.6, 0.4))

	# Gatilhos Interativos
	_create_trigger(root_b, "HotelTrigger", Vector3(-6.0, 0.0, 1.0), "[E] Hospedagem Tapera (Alugar / Dormir)", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_lodging_hotel(), Color(0.10, 0.92, 0.88))
	_create_trigger(root_b, "ShopTrigger", Vector3(5.8, 0.0, -2.0), "[E] Loja de Equipamentos & Suprimentos", func(_a: Node, _p: Dictionary) -> void: hub_ui.open_shop(), Color(0.95, 0.18, 0.60))
	_create_trigger(root_b, "PCTerminalTrigger", Vector3(-5.2, 0.0, 4.4), "[E] Acessar Site/Fórum UUH no PC", func(_a: Node, _p: Dictionary) -> void: forum_ui.open_phone(player_node), Color(0.18, 0.95, 0.35))
	_create_trigger(root_b, "ExitToMorroVelho", Vector3(0.0, 0.0, -30.0), "[E] Seguir para o Antigo Casarão do Morro Velho (Z02)", func(_a: Node, _p: Dictionary) -> void: _go_zone("res://scenes/world/zones/Z02_CasaraoMorroVelho.tscn"), Color(0.95, 0.25, 0.18))
	_create_trigger(root_b, "ExitToEstacao", Vector3(16.0, 0.0, -28.0), "[E] Atalho para a Velha Estação de Trem (Z03)", func(_a: Node, _p: Dictionary) -> void: _go_zone("res://scenes/world/zones/Z03_EstacaoFerroviaria.tscn"), Color(0.95, 0.65, 0.20))


func _spawn_building(parent: Node3D, bname: String, path: String, x: float, z: float, rot_y: float, col_size: Vector3) -> void:
	if not ResourceLoader.exists(path):
		return
	var ps: PackedScene = load(path) as PackedScene
	var body: StaticBody3D = StaticBody3D.new()
	body.name = bname
	body.position = Vector3(x, terrain_loader.get_ground_height(x, z), z)
	body.rotation.y = rot_y
	body.add_child(ps.instantiate())
	var col: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = col_size
	col.shape = box
	col.position = Vector3(0.0, col_size.y * 0.5, 0.0)
	body.add_child(col)
	parent.add_child(body)


func _spawn_neon_lamp(parent: Node3D, x: float, z: float, rot_y: float, glow_col: Color) -> void:
	var ps: PackedScene = load("res://assets/models/kits/cidade_osasco/streetlamp_neon.glb") as PackedScene
	if ps == null:
		return
	var holder: Node3D = Node3D.new()
	holder.position = Vector3(x, terrain_loader.get_ground_height(x, z), z)
	holder.rotation.y = rot_y
	holder.add_child(ps.instantiate())
	var light: OmniLight3D = OmniLight3D.new()
	light.position = Vector3(0.0, 4.2, 0.9)
	light.light_color = glow_col
	light.light_energy = 2.6
	light.omni_range = 15.0
	holder.add_child(light)
	parent.add_child(holder)


func _create_trigger(parent: Node3D, tname: String, xz_pos: Vector3, prompt: String, cb: Callable, beacon_col: Color) -> void:
	var y: float = terrain_loader.get_ground_height(xz_pos.x, xz_pos.z)
	var trig: InteractableTrigger = InteractableTrigger.new()
	trig.name = tname
	trig.position = Vector3(xz_pos.x, y + 0.8, xz_pos.z)
	trig.prompt_text = prompt
	var col: CollisionShape3D = CollisionShape3D.new()
	var sph: SphereShape3D = SphereShape3D.new()
	sph.radius = 2.5
	col.shape = sph
	trig.add_child(col)
	trig.triggered.connect(cb)

	var l: OmniLight3D = OmniLight3D.new()
	l.position = Vector3(0.0, 1.2, 0.0)
	l.light_color = beacon_col
	l.light_energy = 1.6
	l.omni_range = 6.0
	trig.add_child(l)
	parent.add_child(trig)


func _spawn_hub_npcs_and_eavesdrop() -> void:
	var npc_ps: PackedScene = load("res://scenes/npcs/HubNPC.tscn") as PackedScene
	if npc_ps == null:
		return

	var specs: Array[Dictionary] = [
		{
			"name": "NPC_Informante", "id": "npc_ermitao", "display": "Seu Antero (Informante)",
			"model": "res://assets/models/characters/npc_ermitao.fbx", "pos": Vector2(-4.8, -8.0),
			"clue": "clue_z02_casarao_trofeu", "bribe": 60, "intim": 0.4,
			"clue_txt": "No Casarão do Morro Velho existem 3 registros: o quadro atrás das tábuas, o esqueleto no quarto dos fundos e a faca dos anos 70.",
			"lines": ["Os moleques do UUH vivem subindo o Morro Velho.", "Quer saber o que os velhos escondem lá em cima?"]
		},
		{
			"name": "NPC_Dimitri", "id": "dimitri_guerra", "display": "Dimitri Guerra",
			"model": "res://assets/models/characters/dimitri_guerra.fbx", "pos": Vector2(4.6, 5.2),
			"clue": "clue_usina_wolf", "bribe": 120, "intim": 0.8,
			"clue_txt": "Em noite de Lua Cheia, o cheiro de sangue atrai os lobisomens direto da Usina Atlântica.",
			"lines": ["Cuidado na mata depois da meia-noite.", "Se estiver sangrando, use um kit médico imediatamente."]
		},
		{
			"name": "NPC_Sylvie", "id": "sylvie_lenoir", "display": "Sylvie Lenoir",
			"model": "res://assets/models/characters/sylvie_lenoir.fbx", "pos": Vector2(-5.4, -17.0),
			"clue": "clue_estacao_proibicao", "bribe": 150, "intim": 0.9,
			"clue_txt": "Na Estação, as plataformas são Nível 1. As Casas de Máquinas já multam R$ 2.500 na hora!",
			"lines": ["Estou investigando essa 'Usina Atlântica'.", "Esses vigias privados acham que podem barrar jornalistas..."]
		}
	]
	for sp: Dictionary in specs:
		var npc: HubNPC = npc_ps.instantiate() as HubNPC
		npc.name = String(sp["name"])
		npc.npc_id = String(sp["id"])
		npc.display_name = String(sp["display"])
		npc.model_path = String(sp["model"])
		npc.hide_if_active_player_id = String(sp["id"])
		npc.secret_clue_id = String(sp["clue"])
		npc.secret_clue_text = String(sp["clue_txt"])
		npc.bribe_cost = int(sp["bribe"])
		npc.intimidation_difficulty = float(sp["intim"])
		var lines_t: Array[String] = []
		for l: String in sp["lines"]:
			lines_t.append(l)
		npc.dialogue_lines = lines_t
		var p2: Vector2 = sp["pos"] as Vector2
		npc.position = Vector3(p2.x, terrain_loader.get_ground_height(p2.x, p2.y), p2.y)
		npc.dialogue_requested.connect(func(target_npc: HubNPC) -> void: hub_ui.open_npc_rpg(target_npc))
		add_child(npc)

	# Zona de Espionagem próxima à esquina das casas (-6, -15)
	var eaves: EavesdropZone = EavesdropZone.new()
	eaves.name = "EavesdropCorner"
	eaves.position = Vector3(-3.5, terrain_loader.get_ground_height(-3.5, -15.0) + 1.0, -15.0)
	var ec: CollisionShape3D = CollisionShape3D.new()
	var es: SphereShape3D = SphereShape3D.new()
	es.radius = 3.2
	ec.shape = es
	eaves.add_child(ec)
	eaves.conversation_overheard.connect(func(_cid: String, txt: String) -> void: hub_ui.show_overheard_notice(txt))
	add_child(eaves)


func _spawn_player_and_uis() -> void:
	var player_ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	player_node = player_ps.instantiate() as Player
	player_node.name = "Player"
	player_node.position = Vector3(0.0, terrain_loader.get_ground_height(0.0, 12.0) + 0.2, 12.0)
	add_child(player_node)

	var zr: Node = get_node_or_null("/root/ZoneRouter")
	if zr != null and zr.has_method(&"apply_cached_state_to_player"):
		zr.call(&"apply_cached_state_to_player", player_node)

	forum_ui = (load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene).instantiate() as ForumSmartphoneUI
	forum_ui.name = "ForumSmartphoneUI"
	add_child(forum_ui)

	hub_ui = (load("res://scenes/ui/HubOverlayUI.tscn") as PackedScene).instantiate() as HubOverlayUI
	hub_ui.name = "HubOverlayUI"
	add_child(hub_ui)
	hub_ui.setup_links(player_node, forum_ui)


func _apply_lighting_cycle() -> void:
	if _world_env == null or _sky_light == null:
		return
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var is_night: bool = tcm == null or bool(tcm.call(&"is_night_or_late"))
	var env: Environment = _world_env.environment
	if is_night:
		env.background_color = Color(0.02, 0.03, 0.05)
		env.fog_light_color = Color(0.06, 0.09, 0.16)
		env.fog_density = 0.026
		env.ambient_light_energy = 0.34
		_sky_light.light_color = Color(0.55, 0.70, 0.94)
		_sky_light.light_energy = 0.62
	else:
		env.background_color = Color(0.22, 0.28, 0.35)
		env.fog_light_color = Color(0.30, 0.36, 0.42)
		env.fog_density = 0.016
		env.ambient_light_energy = 0.72
		_sky_light.light_color = Color(0.96, 0.92, 0.84)
		_sky_light.light_energy = 1.25


func _go_zone(path: String) -> void:
	if not ResourceLoader.exists(path):
		hub_ui.show_overheard_notice("Rota para %s será liberada no próximo Sprint!" % path.get_file())
		return
	var zr: Node = get_node_or_null("/root/ZoneRouter")
	if zr != null:
		zr.call(&"change_zone", path)
```

`res://scenes/world/hub/Z01_CidadeTapera.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/world/hub/Z01_CidadeTapera.gd" id="1_z01"]

[node name="Z01_CidadeTapera" type="Node3D"]
script = ExtResource("1_z01")
```

> **Checkpoint `04.2` & `04.3`:** Marque `04.2` e `04.3` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `04.4` — PORTÃO A (GUT), PORTÃO B (`Z01_CidadeTapera`) & COMMIT

### Passo 3.1: Criar Teste GUT Portão A (`res://tests/integration/test_sprint04_z01_hub_real.gd`)
```gdscript
extends GutTest
## Portão A — Sprint 04: Valida Z01 Osasco Neon, Terrain3D, MultiMesh, Loja, Hospedagem e RPG Social.

var _z01: Node3D = null


func before_each() -> void:
	SaveSystem.reset_state()
	var sylvie: CharacterProfile = load("res://data/characters/sylvie_lenoir.tres") as CharacterProfile
	SaveSystem.start_new_game(sylvie)
	var ps: PackedScene = load("res://scenes/world/hub/Z01_CidadeTapera.tscn") as PackedScene
	_z01 = ps.instantiate() as Node3D
	add_child_autofree(_z01)
	await get_tree().process_frame
	await get_tree().physics_frame


func test_z01_has_real_terrain_forest_and_city_buildings() -> void:
	var tl: TerrainLoader = _z01.get_node_or_null("TerrainLoader") as TerrainLoader
	assert_not_null(tl)
	assert_not_null(tl.terrain)
	assert_gt(absf(tl.get_ground_height(96.0, 96.0) - tl.get_ground_height(0.0, 0.0)), 2.5, "Terreno deve ter morros reais")

	var flora: FloraScatter = _z01.get_node_or_null("FloraScatter") as FloraScatter
	var trees: int = 0
	for n: Node in flora.find_children("*", "MultiMeshInstance3D", true, false):
		trees += (n as MultiMeshInstance3D).multimesh.instance_count
	assert_gte(trees, 120, "Deve haver >= 120 instâncias de Mata Atlântica")

	var buildings: Node = _z01.get_node_or_null("CityBuildings")
	assert_gte(buildings.get_child_count(), 14, "Z01 deve conter hotel neon, loja neon, casas, postes, PC e gatilhos")


func test_shop_lodging_rest_and_social_rpg_mechanics() -> void:
	var hub_ui: HubOverlayUI = _z01.get_node_or_null("HubOverlayUI") as HubOverlayUI
	var player: Player = _z01.get_node_or_null("Player") as Player
	var npc: HubNPC = _z01.get_node_or_null("NPC_Informante") as HubNPC
	var eaves: EavesdropZone = _z01.get_node_or_null("EavesdropCorner") as EavesdropZone

	# Loja: comprar barraca + água + alimento
	assert_true(hub_ui.buy_item("tent", 260))
	assert_true(SaveSystem.has_item("tent"))
	assert_true(hub_ui.buy_item("water_bottle", 18))

	# Hospedagem & Descanso
	assert_true(hub_ui.rent_lodging(2, 90))
	assert_eq(SaveSystem.rented_lodging_tier, 2)
	player.apply_damage(35.0, true)
	var old_period: int = TimeCycleManager.current_period
	hub_ui.rest_and_advance()
	assert_ne(TimeCycleManager.current_period, old_period)
	assert_almost_eq(player.health, 100.0, 0.1)

	# RPG Social: Intimidação com Sylvie (bonus 0.75 >= 0.4) e Espionagem
	var intim_res: Dictionary = npc.attempt_intimidate(player)
	assert_true(bool(intim_res["ok"]), "Sylvie deve conseguir intimidar o informante")
	assert_true(SaveSystem.unlocked_clues.has("clue_z02_casarao_trofeu"))

	eaves.trigger_overhear()
	assert_true(SaveSystem.unlocked_clues.has("clue_casarao_key_location"), "Espionagem deve registrar pista")

	# Mudez de Raimundo impede intimidação verbal
	player.is_mute_character = true
	var mute_res: Dictionary = npc.attempt_intimidate(player)
	assert_false(bool(mute_res["ok"]), "Raimundo mudo não deve intimidar verbalmente")
```

### Passo 3.2: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`visual_audit.gd` em janela gráfica real):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/hub/Z01_CidadeTapera.tscn
   ```
   *(Inspecione os 3 screenshots: `audit_01_inicial.png` [rua com neon ciano/magenta, hotel, loja e morros atrás], `audit_02_camera_girada.png` e `audit_03_movimento_walk.png` + FPS >= 45!)*
3. **Atualize `STATUS.MD`:** Marque `04.4` como `[x]`, avance para `Sprint 05 — 05.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-04): Z01 Cidade de Tapera real (Osasco Neon, Terrain3D, MultiMesh, Loja e RPG Social)"
   git tag -a "v1.04.0" -m "Sprint 04 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e envie os screenshots da Cidade de Tapera e o relatório ao Mestre Éder!

---

## ADENDO LOTE C — POIS DE TRILHA DA CIDADE, ECONOMIA DO MAPA E PORTÕES (`C04.x`)

> Fontes: `TRILHAS.MD` (TR-01/02/03/04/08/11/13/20/22/23/24), `mapa-level-design-tapera.json` (IDs `COM_SW_*`, `HSP_*`, `LOC_*`), `GDD.MD` §7. Aplique **depois** de `04.4`, sem renumerar o sprint.

### `C04.1` — Economia e hospedagem a partir do mapa (substituir a fonte dos dados da loja)
A loja genérica de 14 itens e os 2 tiers passam a ser **visões** dos catálogos do JSON. No `HubOverlayUI.gd`, trocar a tabela fixa por nós de loja com `shop_id` do mapa:
Mercado & Empório (5 itens) · Ferragens & Sobrevivência Serra Azul (8) · Farmácia Central (2: remédios/antibióticos) · Eletrônicos, Áudio & Fotografia (2) · Lan House CyberTapera (serviço de fórum, não item) · Loja de Antiguidades & Penhores (vitrine comum + **Máscara de Anúbis** bloqueada até `tr01_cicera_letter` no inventário — TR-01 Sub-trama 1) · Bares (serviço de fofoca/espiar, sem catálogo).
Hospedagens (preços do JSON): Albergue Trilheiros R$ 40/noite (Tier 1 atual) · **Pousada Estação Velha R$ 75/noite (novo Tier 1.5)** · Suíte com PC R$ 90/noite (Tier 2 atual) · Kitnet R$ 320/semana · Casa na Periferia R$ 480/semana (ambos = ponto seguro longo, avançam lua igual). O Ponto de Apoio Norte (`HSP_NW_APOIO_NORTE`, sem preço no JSON) entra como hospedagem de passagem sem reserva até o mapa fechar o preço — não inventar valor.
Itens de humor (`GDD.MD` §4.5) entram nos catálogos existentes: isotônicos/água/alimento (Mercado), café/chá/chiclete/bala e bolinha anti-stress (Mercado/Farmácia), remédios/antibióticos (Farmácia), fones de ouvido (Eletrônicos), pilhas/baterias (Eletrônicos/Ferragens). Máscaras comuns (qualquer loja de equipamento) × especiais (só vitrine bloqueada por flag, §4.4).

### `C04.2` — Nós de POI novos na cena `Z01_CidadeTapera` (sempre com `mapa_id` no nó)
| Nó na cena | `mapa_id`/coords | Uso pelas trilhas |
|---|---|---|
| `SpawnRodoviaria` | `LOC_SW_RODOVIARIA` | Ponto de chegada de **todos** os personagens (mochila + `starting_money/items` do perfil) |
| `GossipShopping` | estacionamento `LOC_SW_SHOPPING` | Grupo de idosos — `EavesdropZone` existente emite `tr01_rumor` (TR-01 Passo 1) |
| `Biblioteca` | `LOC_NW_BIBLIOTECA` (15..18, 15..17) | NPC Bibliotecária-Chefe: interagir lê registros (TR-02 Sub1, TR-03 Passo 1, TR-01 Sub5, TR-05…) via `investigate_read` (C02.2) |
| `Cemiterio_Cova337` | `LOC_NW_CEMITERIO`, cova 337 | `investigate_search` → cápsula (prop `CapsulaMetal.glb` do Adendo FERRAMENTAS) → `tr01_capsule` |
| `Mausoleu_Cova09` | cripta sob a Igreja (Z −1 local) | Portão de horário: de dia só com flag da Sub-trama 3 (`tr01_mausoleum_day`); à noite livre. Dentro: bilhete → `tr01_bilhete` |
| `LanHousePC` | **interior** da Lan House CyberTapera `COM_SW_LANHOUSE_CYBERTAPERA` (15,55) | PC(s) **dentro do estabelecimento** (Lan House, biblioteca, cafés — nunca na calçada/via) que abrem o `ForumSmartphoneUI` (TR-04 Passo 1, TR-11) — tarefa `TRM1` do checklist. **Errata (Mestre, UPD-085):** o PC colocado na calçada da Z01 foi um erro de posicionamento meu; terminal público não foi riscado do projeto — fica obrigatório nos interiores corretos |
| `EscolaVazia` | prédio escolar desativado (borda Z01) | TR-22: sala/secretaria/telhado; foto de turma = `PhotoTarget` |
| `DriveInPeriferia` | drive-in desativado (periferia SW) | TR-23: tambor lacrado (não abre — foto) + galpão |
| `CasaConfiscada` | imóvel isolado (periferia) | TR-13: perímetro proibição 2+ com câmeras; interior = 2 cômodos reutilizando o kit `casa_farmp` |
| `RelogioMatriz` | torre sineira da Igreja | TR-20: acesso pelo interior da igreja; cabine do relógio no topo |
| `BueiroEsgoto_A/B` | (13,52,−1) e (25,59,−1) | Descidas locais para as salas de esgoto seco (TR-05 sinais; reutilizar `murky_water` do Sprint-07 só com material, sem trazer o gerador) |

**Renomeação obrigatória:** o NPC atual `NPC_Informante` “Zé do Beco” (`SPRINT-04` Passo 2.1) passa a se chamar **“Seu Antero (Informante)”** no `display` — “Zé do Beco” colide com o Zé Capricho (TR-01) e confundiria o agente/ jogador. Nenhum outro comportamento muda.

### `C04.3` — Portões de horário e de flag (sem travar personagem)
* Mausoléu: `TimeCycleManager` (Sprint-03) define o turno; de dia, o nó só abre com `tr01_mausoleum_day` (Sub-trama 3) — nunca por habilidade/personagem.
* Loja de Antiguidades: item `mascara_anubis` visível mas com compra negada até `SaveSystem.inventory` conter `carta_cicera` (TR01-07); após a compra, `trail_flags[tr01_anubis_unlocked]=true`.
* Casa Confiscada: sensores/câmeras usam o `VisionHearingSensor` do Sprint-06 quando ele for criado — neste sprint, o perímetro usa `InteractableTrigger` simples com proibição 2; a versão com sensor entra no Adendo C06.

### `C04.4` — Testes do adendo
*Portão A (novo `tests/integration/test_sprint04_lotec.gd`):* catálogos carregam os 7 `shop_id` do mapa; preços de hospedagem batem com o JSON (40/75/90/320/480); comprar Anúbis sem a carta é negado e com a carta passa; `cova337` emite `tr01_capsule` uma única vez; mausoléu bloqueia de dia sem a flag e libera à noite.
*Portão B:* screenshots novos do audit — `Rodoviaria` (spawn), `Cemiterio` com mausoléu, `Biblioteca` (interior), `GossipShopping` (grupo de idosos). Se a cena crescer demais p/ FPS, reduzir interiores (Biblioteca/Cripta) para ambientes de 1 cômodo com porta de fade, mantendo os nós de trilha.