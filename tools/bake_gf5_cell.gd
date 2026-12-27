extends SceneTree
## Bake da cena de UMA celula GF5 (UPD-242) — NAO usar em runtime.
## Uso: godot --headless --path . -s res://tools/bake_gf5_cell.gd -- --cell=11,50
## Le data/gf5/cell_<cx>_<cy>/manifesto.json e emite
## scenes/gf5/cell_<cx>_<cy>.tscn com os GLBs dos lotes instanciados na
## posicao/yaw do manifesto (raiz na origem do mundo; instancias absolutas).

const WORLD_HALF := 2500.0
var _mat_asfalto: Material = null
var _mat_calcada: Material = null
var _mat_tracejado: Material = null
var _noir_cache: Dictionary = {}
var _noir_shader: Shader = null
var _noir_outline_mat: ShaderMaterial = null
var _flat_white: Texture2D = null
var _ter_ok: bool = false
var _ter_origem: Vector2 = Vector2.ZERO
var _ter_passo: float = 2.5
var _ter_nx: int = 0
var _ter_ny: int = 0
var _ter_alturas: PackedFloat32Array = PackedFloat32Array()
var _ter_plataformas: Dictionary = {}


func _load_terrain(cx: int, cy: int) -> void:
	var path := "res://data/gf5/cell_%02d_%02d/terrain.json" % [cx, cy]
	if not FileAccess.file_exists(path):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(path, FileAccess.READ).get_as_text())
	if not parsed is Dictionary:
		return
	var td: Dictionary = parsed as Dictionary
	var org: Array = td.get("origem", [0, 0]) as Array
	_ter_origem = Vector2(float(org[0]), float(org[1]))
	_ter_passo = float(td.get("passo", 2.5))
	_ter_nx = int(td.get("nx", 0))
	_ter_ny = int(td.get("ny", 0))
	_ter_alturas.clear()
	for v: Variant in (td.get("alturas", []) as Array):
		_ter_alturas.append(float(v))
	_ter_plataformas = td.get("plataformas", {}) as Dictionary
	_ter_ok = _ter_nx > 1 and _ter_ny > 1 and _ter_alturas.size() == _ter_nx * _ter_ny


func _terrain_h(x: float, y: float) -> float:
	if not _ter_ok:
		return 0.0
	var gx: float = clampf((x - _ter_origem.x) / _ter_passo, 0.0, float(_ter_nx - 1))
	var gy: float = clampf((y - _ter_origem.y) / _ter_passo, 0.0, float(_ter_ny - 1))
	var ix: int = mini(int(gx), _ter_nx - 2)
	var iy: int = mini(int(gy), _ter_ny - 2)
	var fx: float = gx - float(ix)
	var fy: float = gy - float(iy)
	var a: float = _ter_alturas[iy * _ter_nx + ix]
	var b: float = _ter_alturas[iy * _ter_nx + ix + 1]
	var c: float = _ter_alturas[(iy + 1) * _ter_nx + ix]
	var d: float = _ter_alturas[(iy + 1) * _ter_nx + ix + 1]
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fy)


## Converte StandardMaterial -> par UUH Noir (UPD-264, pedido do Mestre:
## shader TWAU so funcionava nos personagens; cenario GF5 agora recebe o
## mesmo tratamento no pack — vidro/transparente e emissivo ficam intactos).
func _noir_wrap(original: Material, hatch: float, ink: float, rim: float, outline: bool, floor_val: float = 0.18, sat: float = 1.12) -> Material:
	if original == null:
		return original
	if original is ShaderMaterial:
		return original
	if not (original is StandardMaterial3D):
		return original
	var std: StandardMaterial3D = original as StandardMaterial3D
	if std.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
		return original
	if std.emission_enabled:
		return original
	if _noir_shader == null:
		_noir_shader = load("res://assets/shaders/uuh_noir_toon.gdshader") as Shader
		var out_sh: Shader = load("res://assets/shaders/uuh_noir_outline.gdshader") as Shader
		if out_sh != null:
			_noir_outline_mat = ShaderMaterial.new()
			_noir_outline_mat.shader = out_sh
			_noir_outline_mat.set_shader_parameter("outline_width", 0.0025)
		var flat_img := Image.create(4, 4, false, Image.FORMAT_RGB8)
		flat_img.fill(Color(1, 1, 1))
		_flat_white = ImageTexture.create_from_image(flat_img)
	if _noir_shader == null:
		return original
	var key_tex: String = std.albedo_texture.resource_path if std.albedo_texture != null else ""
	var cache_key: String = "%s|%s|%.2f|%.2f|%.2f|%s|%.2f|%.2f" % [key_tex, str(std.albedo_color), hatch, ink, rim, str(outline), floor_val, sat]
	if _noir_cache.has(cache_key):
		return _noir_cache[cache_key] as Material
	var mat := ShaderMaterial.new()
	mat.shader = _noir_shader
	if outline and _noir_outline_mat != null:
		mat.next_pass = _noir_outline_mat
	mat.set_shader_parameter("shadow_smoothness", 0.12)
	mat.set_shader_parameter("shadow_threshold", 0.45)
	mat.set_shader_parameter("rim_intensity", rim)
	mat.set_shader_parameter("hatch_strength", hatch)
	mat.set_shader_parameter("ink_strength", ink)
	mat.set_shader_parameter("shadow_floor", floor_val)
	mat.set_shader_parameter("saturation_boost", sat)
	mat.set_shader_parameter("albedo_texture", std.albedo_texture if std.albedo_texture != null else _flat_white)
	mat.set_shader_parameter("roughness_texture", std.roughness_texture if std.roughness_texture != null else _flat_white)
	if std.normal_texture != null:
		mat.set_shader_parameter("normal_texture", std.normal_texture)
	mat.set_shader_parameter("albedo_tint", std.albedo_color)
	_noir_cache[cache_key] = mat
	return mat


## Transform da peca no espaco do holder do lote (sobe a cadeia ate o holder).
func _lot_local_transform(mi: MeshInstance3D, holder: Node) -> Transform3D:
	var t: Transform3D = mi.transform
	var p: Node = mi.get_parent()
	while p != null and p != holder:
		if p is Node3D:
			t = (p as Node3D).transform * t
		p = p.get_parent()
	return t


## AABB da peca no espaco do holder do lote.
func _lot_local_aabb(mi: MeshInstance3D, holder: Node) -> AABB:
	return _lot_local_transform(mi, holder) * mi.get_aabb()


## Funde caixas sobrepostas (seguidas de uniao gulosa ate o teto) — colisao
## por peca fundida segue as paredes e deixa o interior livre (UPD-266).
func _merge_collision_boxes(boxes: Array, max_n: int = 128) -> Array:
	var sorted_boxes: Array = boxes.duplicate()
	sorted_boxes.sort_custom(func(a: AABB, b: AABB) -> bool: return a.get_volume() > b.get_volume())
	var out: Array = []
	for b_v: Variant in sorted_boxes:
		var b: AABB = b_v as AABB
		var placed: bool = false
		for i: int in range(out.size()):
			var a: AABB = out[i] as AABB
			if a.grow(0.06).intersects(b):
				var m: AABB = a.merge(b)
				# so funde se a uniao nao criar vazio grande (parede em L/perpendicular nao funde)
				if m.get_volume() <= (a.get_volume() + b.get_volume()) * 1.25:
					out[i] = m
					placed = true
					break
		if not placed:
			out.append(b)
	# UPD-271: acima do teto funde primeiro as MENORES caixas — pecas grandes
	# (paredes) ficam exatas no tamanho da peca, sem cubo englobando vizinhos
	while out.size() > max_n:
		var best_i: int = -1
		var best_j: int = -1
		var best_d: float = 1e18
		for i: int in range(out.size()):
			var va: float = (out[i] as AABB).get_volume()
			for j: int in range(i + 1, out.size()):
				var d: float = va + (out[j] as AABB).get_volume()
				if d < best_d:
					best_d = d
					best_i = i
					best_j = j
		if best_i < 0:
			break
		out[best_i] = (out[best_i] as AABB).merge(out[best_j] as AABB)
		out.remove_at(best_j)
	return out


func _tex_mat(albedo: String, normal: String, rough: String, tint: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = tint
	m.roughness = 0.95
	m.texture_repeat = true
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var at: Texture2D = load(albedo) as Texture2D
	if at != null:
		m.albedo_texture = at
	if normal != "" and ResourceLoader.exists(normal):
		m.normal_texture = load(normal) as Texture2D
	if rough != "" and ResourceLoader.exists(rough):
		m.roughness_texture = load(rough) as Texture2D
	return m


func _build_streets(root: Node3D, cx: int, cy: int) -> void:
	# UPD-249: texturas reais em metros (tile asfalto 3,0 m / calcada 2,5 m).
	_mat_asfalto = _noir_wrap(_tex_mat("res://assets/textures/asphalt_pack_city_albedo.png", "res://assets/textures/asphalt_pack_city_normal.png", "res://assets/textures/asphalt_pack_city_roughness.png", Color(1.30, 1.30, 1.32)), 0.30, 0.30, 0.0, false, 0.45, 0.95)
	_mat_calcada = _noir_wrap(_tex_mat("res://assets/textures/sidewalk_pack_city_albedo.png", "res://assets/textures/sidewalk_pack_city_normal.png", "res://assets/textures/sidewalk_pack_city_roughness.png", Color(0.82, 0.80, 0.75)), 0.30, 0.30, 0.0, false, 0.45, 0.95)
	_mat_tracejado = StandardMaterial3D.new()
	_mat_tracejado.albedo_color = Color(0.85, 0.80, 0.55)
	_mat_tracejado.roughness = 0.9
	_mat_tracejado.cull_mode = BaseMaterial3D.CULL_DISABLED
	# UPD-270: guia (meio-fio) elevada — concreto texturizado escurecido, sem cull
	var _mat_guia: Material = _tex_mat("res://assets/textures/sidewalk_pack_city_albedo.png", "res://assets/textures/sidewalk_pack_city_normal.png", "", Color(0.42, 0.40, 0.37))
	var _mat_guia_amarela: Material = _tex_mat("res://assets/textures/sidewalk_pack_city_albedo.png", "res://assets/textures/sidewalk_pack_city_normal.png", "", Color(0.62, 0.44, 0.12))
	# UPD-271: sarjeta (concreto escuro) + placa de piso do terreo por lote (ceramica)
	var _mat_sarjeta: Material = _tex_mat("res://assets/textures/sidewalk_pack_city_albedo.png", "res://assets/textures/sidewalk_pack_city_normal.png", "", Color(0.34, 0.33, 0.30))
	# UPD-273: lote = terra/grama compactada (NAO a textura da calcada, que
	# fundia lote+calcada num mar de pavimento unico)
	var _mat_lote_chao: Material = _tex_mat("res://assets/textures/grass_pack_city_albedo.png", "res://assets/textures/grass_pack_city_normal.png", "", Color(0.62, 0.54, 0.40))
	# UPD-250: superficie recortada pelos lotes (tools/gen_gf5_ruas.py) —
	# triangulos em coords. da cidade; nunca invade lote por construcao.
	var ruas_path := "res://data/gf5/cell_%02d_%02d/ruas.json" % [cx, cy]
	if not FileAccess.file_exists(ruas_path):
		printerr("[GF5 BAKE AVISO] ruas.json ausente (rode gen_gf5_ruas.py): ", ruas_path)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(ruas_path, FileAccess.READ).get_as_text())
	if not parsed is Dictionary:
		printerr("[GF5 BAKE AVISO] ruas.json invalido, sem ruas")
		return
	var holder := Node3D.new()
	holder.name = "Ruas"
	root.add_child(holder)
	holder.owner = root
	var y_jitter: float = float((cx + cy) % 3) * 0.004  # evita coplanar entre celulas vizinhas
	var tipos: Array = [
		["asfalto", _mat_asfalto, 0.04 + y_jitter, 3.0],
		["calcada", _mat_calcada, 0.12 + y_jitter, 1.6],
		["tracejado", _mat_tracejado, 0.048 + y_jitter, 1.0],
		["guia", _mat_guia, 0.0, 1.0],
		["guia_amarela", _mat_guia_amarela, 0.0, 1.0],
		["sarjeta", _mat_sarjeta, 0.0, 1.0],
		["lote_chao", _mat_lote_chao, 0.0, 2.0],
	]
	for td in tipos:
		var tris: Array = (parsed as Dictionary).get(td[0], [])
		if tris.is_empty():
			continue
		var y: float = td[2]
		var tile: float = td[3]
		var verts := PackedVector3Array()
		var norms := PackedVector3Array()
		var uvs := PackedVector2Array()
		for tri_v: Variant in tris:
			for p_v: Variant in tri_v:
				var p: Array = p_v as Array
				var px: float = float(p[0])
				var py: float = float(p[1])
				# guia (UPD-270): [x,y,dy,nx,nup,nz] — dy/normal por vertice da propria faixa
				var _vy: float = float(p[2]) if p.size() >= 3 else y
				verts.append(Vector3(px - WORLD_HALF, _terrain_h(px, py) + _vy, py - WORLD_HALF))
				if p.size() >= 6:
					norms.append(Vector3(float(p[3]), float(p[4]), float(p[5])))
				elif _ter_ok:
					var _hx: float = _terrain_h(px + 1.25, py) - _terrain_h(px - 1.25, py)
					var _hz: float = _terrain_h(px, py + 1.25) - _terrain_h(px, py - 1.25)
					norms.append(Vector3(-_hx / 2.5, 1.0, -_hz / 2.5).normalized())
				else:
					norms.append(Vector3(0, 1, 0))
				uvs.append(Vector2(px / tile, py / tile))
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = norms
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = String(td[0]).capitalize()
		mi.mesh = am
		mi.material_override = td[1]
		# UPD-271: fitas finas do kit nao projetam sombra (acne em triangulos alternados)
		if td[0] in ["sarjeta", "guia", "guia_amarela", "lote_chao"]:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(mi)
		mi.owner = root
		print("[GF5 BAKE] ruas ", td[0], " tris=", tris.size())


func _initialize() -> void:
	var cx := 11
	var cy := 50
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--cell="):
			var p: PackedStringArray = arg.trim_prefix("--cell=").split(",")
			cx = int(p[0])
			cy = int(p[1])
	var base := "res://data/gf5/cell_%02d_%02d" % [cx, cy]
	var man_path := base + "/manifesto.json"
	var man: Dictionary = {}
	if not FileAccess.file_exists(man_path):
		printerr("[GF5 BAKE AVISO] manifesto ausente (celula so com ruas): ", man_path)
	else:
		man = JSON.parse_string(FileAccess.open(man_path, FileAccess.READ).get_as_text()) as Dictionary
	_load_terrain(cx, cy)
	var root := Node3D.new()
	root.name = "GF5Cell_%02d_%02d" % [cx, cy]
	# UPD-268: terreno real da celula (grade de terrain.json com plataformas
	# por quarteirao + taludes) com colisao concava; sem terrain.json, caixa plana.
	var ground := MeshInstance3D.new()
	ground.name = "GroundTest"
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.85, 0.88, 0.82)
	gm.roughness = 0.95
	gm.texture_repeat = true
	gm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	gm.uv1_scale = Vector3(10.0, 10.0, 1.0)
	var grass_at: Texture2D = load("res://assets/textures/grass_pack_city_albedo.png") as Texture2D
	if grass_at != null:
		gm.albedo_texture = grass_at
	var grass_nt: Texture2D = load("res://assets/textures/grass_pack_city_normal.png") as Texture2D
	if grass_nt != null:
		gm.normal_texture = grass_nt
		gm.normal_enabled = true
	if _ter_ok:
		gm.uv1_scale = Vector3.ONE
		var verts := PackedVector3Array()
		var norms := PackedVector3Array()
		var uvs := PackedVector2Array()
		for j: int in range(_ter_ny - 1):
			for i: int in range(_ter_nx - 1):
				var quad_pts: Array[Vector2] = [
					Vector2(_ter_origem.x + float(i) * _ter_passo, _ter_origem.y + float(j) * _ter_passo),
					Vector2(_ter_origem.x + float(i + 1) * _ter_passo, _ter_origem.y + float(j) * _ter_passo),
					Vector2(_ter_origem.x + float(i) * _ter_passo, _ter_origem.y + float(j + 1) * _ter_passo),
					Vector2(_ter_origem.x + float(i + 1) * _ter_passo, _ter_origem.y + float(j + 1) * _ter_passo),
				]
				# UPD-269: winding invertido (Godot = CW); [0,2,1] era cullado de cima
				var order: Array[int] = [0, 1, 2, 1, 3, 2]
				for oi: int in order:
					var qp: Vector2 = quad_pts[oi]
					verts.append(Vector3(qp.x - WORLD_HALF, _terrain_h(qp.x, qp.y) - 0.05, qp.y - WORLD_HALF))
					var _hx2: float = _terrain_h(qp.x + 1.25, qp.y) - _terrain_h(qp.x - 1.25, qp.y)
					var _hz2: float = _terrain_h(qp.x, qp.y + 1.25) - _terrain_h(qp.x, qp.y - 1.25)
					norms.append(Vector3(-_hx2 / 2.5, 1.0, -_hz2 / 2.5).normalized())
					uvs.append(Vector2(qp.x / 7.0, qp.y / 7.0))
		# UPD-269: SEM saia. Vizinhos usam o mesmo campo de altura (arestas
		# compartilhadas = superficie continua); a saia em toda borda virava
		# paredao exposto onde o vizinho desce (reprovado pelo Mestre).
		var arrays: Array = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = norms
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		ground.mesh = am
		ground.position = Vector3.ZERO
		ground.material_override = _noir_wrap(gm, 0.30, 0.30, 0.0, false, 0.45, 0.95)
		root.add_child(ground)
		ground.owner = root
		var tbody := StaticBody3D.new()
		tbody.name = "TerrainCollision"
		root.add_child(tbody)
		tbody.owner = root
		# HeightMapShape3D a 1 m (51x51 sampleado da grade): superficie
		# continua sem degraus; a versao anterior escalada era ignorada e
		# caixas de 5 m bloqueavam/afundavam em rampa (medido no probe).
		var _tshape := CollisionShape3D.new()
		var _hmap := HeightMapShape3D.new()
		_hmap.map_width = 51
		_hmap.map_depth = 51
		var _hdata := PackedFloat32Array()
		for _gj: int in range(51):
			for _gi: int in range(51):
				_hdata.append(_terrain_h(_ter_origem.x + float(_gi), _ter_origem.y + float(_gj)) - 0.05)
		_hmap.map_data = _hdata
		_tshape.shape = _hmap
		_tshape.position = Vector3(_ter_origem.x + 25.0 - WORLD_HALF, 0.0, _ter_origem.y + 25.0 - WORLD_HALF)
		tbody.add_child(_tshape)
		_tshape.owner = root
		print("[GF5 BAKE] terreno tris=", verts.size() / 3)
	else:
		var bm := BoxMesh.new()
		bm.size = Vector3(50.0, 0.1, 50.0)
		ground.mesh = bm
		var ccx: float = (float(cx) + 0.5) * 50.0 - WORLD_HALF
		var ccz: float = (float(cy) + 0.5) * 50.0 - WORLD_HALF
		ground.position = Vector3(ccx, -0.06, ccz)
		ground.material_override = _noir_wrap(gm, 0.30, 0.30, 0.0, false, 0.45, 0.95)
		root.add_child(ground)
		ground.owner = root
	var lotes: Array = man.get("lotes", [])
	for item_v: Variant in lotes:
		var item: Dictionary = item_v as Dictionary
		var glb_path: String = base + "/" + String(item.get("glb", ""))
		var packed := load(glb_path) as PackedScene
		if packed == null:
			printerr("[GF5 BAKE FAIL] GLB nao carregou: ", glb_path)
			quit(1)
			return
		var holder := Node3D.new()
		holder.name = "Lote_%d" % int(item.get("lote_id", 0))
		var w: Array = item.get("mundo_godot", [0, 0, 0])
		holder.position = Vector3(float(w[0]), float(w[1]), float(w[2]))
		if _ter_plataformas.has(str(int(item.get("lote_id", 0)))):
			holder.position.y = float(_ter_plataformas[str(int(item.get("lote_id", 0)))])
		holder.rotation.y = deg_to_rad(float(item.get("yaw_deg_formula", 0.0)))
		root.add_child(holder)
		holder.owner = root
		var inst: Node = packed.instantiate()
		holder.add_child(inst)
		inst.owner = root  # so a raiz da instancia; filhos seguem da cena GLB (sem embutir)
		# UPD-274: colisao EXATA por peca (pedido do Mestre, doc Godot:
		# ConcavePolygonShape3D e trimesh oca/lenta — p/ pecas convexas usa-se
		# forma convexa). Cada peca vira UMA caixa ORIENTADA pela transformacao
		# exata da peca no lote x AABB local da malha — sem fusao entre pecas:
		# parede = caixa da parede, barra diagonal da grade = caixa diagonal
		# fina (beco entre lote e grade fica livre). Vidro/decal/microdetalhe
		# (<12 cm) e telhado/peca alta (>2,6 m) nao colidem.
		var _cbody := StaticBody3D.new()
		_cbody.name = "CollisionBody"
		holder.add_child(_cbody)
		_cbody.owner = root
		var _npieces: int = 0
		for node_v: Variant in inst.find_children("*", "MeshInstance3D", true, false):
			var mi0: MeshInstance3D = node_v as MeshInstance3D
			if mi0 == null or mi0.mesh == null:
				continue
			var _la: AABB = mi0.get_aabb()
			var _ls: Vector3 = _la.size
			if _ls.x < 0.12 and _ls.y < 0.12 and _ls.z < 0.12:
				continue
			var _a0: AABB = _lot_local_aabb(mi0, holder)
			if _a0.position.y > 2.6 or mi0.name.to_lower().begins_with("telha"):
				continue
			var _glass: bool = false
			for s0_idx: int in range(mi0.mesh.get_surface_count()):
				var _m0: Material = mi0.mesh.surface_get_material(s0_idx)
				if _m0 is StandardMaterial3D and (_m0 as StandardMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
					_glass = true
					break
			if _glass:
				continue
			var _pivot := Node3D.new()
			_pivot.name = "Piece_%s" % mi0.name
			_pivot.transform = _lot_local_transform(mi0, holder)
			_cbody.add_child(_pivot)
			_pivot.owner = root
			var _cshape2 := CollisionShape3D.new()
			var _box2 := BoxShape3D.new()
			_box2.size = Vector3(maxf(_ls.x, 0.05), maxf(_ls.y, 0.05), maxf(_ls.z, 0.05))
			_cshape2.shape = _box2
			_cshape2.position = _la.get_center()
			_pivot.add_child(_cshape2)
			_cshape2.owner = root
			_npieces += 1
		if _npieces == 0:
			_cbody.queue_free()
		# UPD-264: noir TWAU no cenario — converte superficies opacas nao
		# emissivas (vidro BLEND e janela acesa ficam intactos)
		for node_v: Variant in inst.find_children("*", "MeshInstance3D", true, false):
			var mi: MeshInstance3D = node_v as MeshInstance3D
			if mi == null or mi.mesh == null:
				continue
			for s_idx: int in range(mi.mesh.get_surface_count()):
				var orig_m: Material = mi.mesh.surface_get_material(s_idx)
				# UPD-273: poste/luminaria em metal escuro — o mat_esquadria do
				# GLB lia branco no sol+rim (print do Mestre). Lente fica.
				var _nm: String = mi.name.to_lower()
				if (_nm.begins_with("poste_luz") or _nm.begins_with("luminaria") or _nm.begins_with("lampada")) and not _nm.contains("lente"):
					var _dark := StandardMaterial3D.new()
					_dark.albedo_color = Color(0.16, 0.17, 0.19)
					_dark.metallic = 0.55
					_dark.roughness = 0.45
					mi.set_surface_override_material(s_idx, _noir_wrap(_dark, 0.85, 0.55, 1.2, true))
					mi.owner = root  # UPD-274: sem dono o override nao persiste no pack
					continue
				var wrapped_m: Material = _noir_wrap(orig_m, 0.85, 0.55, 1.2, true)
				if wrapped_m != orig_m:
					mi.set_surface_override_material(s_idx, wrapped_m)
	_build_streets(root, cx, cy)
	var packed_scene := PackedScene.new()
	var err: int = packed_scene.pack(root)
	if err != OK:
		printerr("[GF5 BAKE FAIL] pack err=", err)
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://scenes/gf5"))
	var out_path := "res://scenes/gf5/cell_%02d_%02d.tscn" % [cx, cy]
	var serr: int = ResourceSaver.save(packed_scene, out_path)
	if serr != OK:
		printerr("[GF5 BAKE FAIL] save err=", serr)
		quit(1)
		return
	print("[GF5 BAKE OK] ", out_path, " lotes=", lotes.size())
	quit(0)
