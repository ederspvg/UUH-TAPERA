extends Node3D

func _ready() -> void:
	# Ceu/sol do TimeCycleManager (UPD-074): 10h diurno fixo p/ legibilidade dos prints.
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.call("ensure_world_environment", self)
		tcm.call("set_visual_time", 10, 0, true)  # Period.DIA

	var body: StaticBody3D = StaticBody3D.new()
	var col: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(60.0, 1.0, 60.0)
	col.shape = box
	col.position = Vector3(0.0, -0.5, 0.0)
	body.add_child(col)

	var mi: MeshInstance3D = MeshInstance3D.new()
	var plane: PlaneMesh = PlaneMesh.new()
	plane.size = Vector2(60.0, 60.0)
	mi.mesh = plane
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_texture = load("res://assets/textures/cobble_road_albedo.png") as Texture2D
	mat.normal_enabled = true
	mat.normal_texture = load("res://assets/textures/cobble_road_normal.png") as Texture2D
	mat.uv1_scale = Vector3(16.0, 16.0, 1.0)
	mi.material_override = mat
	body.add_child(mi)
	add_child(body)

	# Estruturas reais frente e trás para comprovar giro 360° da câmera
	_place("res://assets/models/kits/cidade_osasco/osasco_hotel_neon.glb", Vector3(0.0, 0.0, -13.0), 0.0)
	_place("res://assets/models/kits/ferrovia/locomotive_abandoned.glb", Vector3(0.0, 0.0, 13.0), PI * 0.5)
	_place("res://assets/models/kits/cidade_osasco/streetlamp_neon.glb", Vector3(-3.8, 0.0, -4.5), 0.0)
	_place("res://assets/models/flora/tree_atlantic_v1.glb", Vector3(6.8, 0.0, -6.5), 0.3)
	_place("res://assets/models/flora/tree_atlantic_v2.glb", Vector3(-7.0, 0.0, 5.5), 1.1)

	var neon: OmniLight3D = OmniLight3D.new()
	neon.position = Vector3(-3.8, 4.2, -3.5)
	neon.light_color = Color(0.12, 0.92, 0.86)
	neon.light_energy = 2.4
	neon.omni_range = 15.0
	add_child(neon)

	var ps: PackedScene = load("res://scenes/player/Player.tscn") as PackedScene
	var player_inst: Node3D = ps.instantiate() as Node3D
	player_inst.name = "Player"
	player_inst.position = Vector3(0.0, 0.1, 0.0)
	add_child(player_inst)

	# Trio de teste (C02.5/C02.6): 2 CompanionFollower atras do lider.
	# Corpos reusam a malha/FBX da Clara como placeholder de formacao (elenco real = batch Studio 01.3).
	var fol_a: CompanionFollower = _make_follower("FollowerA", "dimitri_guerra", Vector3(1.6, 0.1, 3.4))
	var fol_b: CompanionFollower = _make_follower("FollowerB", "mamba_black", Vector3(-1.6, 0.1, 4.0))
	var player_body: Player = player_inst as Player
	if player_body != null:
		player_body.set_trio([fol_a, fol_b])


func _make_follower(node_name: String, member_id: String, pos: Vector3) -> CompanionFollower:
	var f: CompanionFollower = CompanionFollower.new()
	f.name = node_name
	f.member_id = member_id
	var col: CollisionShape3D = CollisionShape3D.new()
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.72
	col.shape = cap
	col.position = Vector3(0.0, 0.86, 0.0)
	f.add_child(col)
	var ps2: PackedScene = load("res://assets/models/characters/clara_lopez.fbx") as PackedScene ## UPD-073: mesmo modelo padrao do Player (Idle BVH na fonte)
	if ps2 != null:
		var vis: Node3D = ps2.instantiate() as Node3D
		vis.rotation.y = PI ## GLB Studio nasce virado em +Z, igual ao FBX (UPD-072, medido no audit)
		f.add_child(vis)
		# Orcamento C02.5: seguidores sem sombra propria se o FPS cair (Portao B mede).
		for mi: Node in vis.find_children("*", "MeshInstance3D", true, false):
			(mi as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ap: AnimationPlayer = vis.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap != null and ap.get_animation_list().has("Idle"):
			ap.play("Idle")
	f.position = pos
	add_child(f)
	return f


func _place(path: String, pos: Vector3, rot_y: float) -> void:
	var ps: PackedScene = load(path) as PackedScene
	if ps == null:
		return
	var node: Node3D = ps.instantiate() as Node3D
	node.position = pos
	node.rotation.y = rot_y
	add_child(node)
