extends Node3D
class_name GoblinCharacterRigController

@export var default_animation: String = "Idle_Breathing"
@export var active_kit_index: int = 1
@export var active_shader_preset: String = "noir_wolf_among_us"

@onready var anim_player: AnimationPlayer = get_node_or_null("AnimationPlayer")
@onready var skeleton: Skeleton3D = get_node_or_null("Skeleton3D")

func _ready() -> void:
	set_outfit_kit(active_kit_index)
	play_animation(default_animation)

func set_outfit_kit(kit_index: int) -> void:
	active_kit_index = kit_index
	for child in get_children():
		if child.name.begins_with("Kit_"):
			var idx_str := child.name.replace("Kit_", "")
			child.visible = (int(idx_str) == kit_index)

func toggle_accessory(acc_name: String, enabled: bool) -> void:
	if skeleton == null:
		return
	for node in skeleton.get_children():
		if node is BoneAttachment3D:
			var target := node.get_node_or_null(acc_name)
			if target:
				target.visible = enabled

func play_animation(anim_name: String) -> void:
	if anim_player and anim_player.has_animation(anim_name):
		anim_player.play(anim_name)

func set_shader_preset(shader_mat: ShaderMaterial) -> void:
	for mesh in find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = shader_mat
