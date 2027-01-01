extends RefCounted
## Kit Builder UUH (1R.2, UPD-310) — gerador deterministico de pecas modulares.
## Consome tools/catalogo_pecas_rua.json (1R.1) e monta cada peca como Node3D:
## MeshInstance3D unico multi-superficie (uma superficie por material da peca)
## + StaticBody3D de colisao gerada do mesmo segmento que gera a malha.
## Convencoes locais: origem no centro da peca no nivel do eixo (y=0 no eixo da
## rua), comprimento ao longo de +Z, largura em X, altura em Y (Godot nativo).
## Geometria por perfil extrudado (nunca drape sobre grade bruta): a peca
## resolve o proprio assentamento por z0->z1 com inclinacao limitada.
## Escada e por referencia ao catalogo GF1b (1R.5) e nao e montada aqui.

const CATALOG_PATH := "res://tools/catalogo_pecas_rua.json"
const TEXTURE_ROOT := "res://assets/textures"

var _catalog: Dictionary = {}
var _schemas: Dictionary = {}
var _materials: Dictionary = {}
var _texture_by_name: Dictionary = {}


func _init(catalog_path: String = CATALOG_PATH) -> void:
	_load_catalog(catalog_path)
	_index_textures()


func has_schema(schema_id: String) -> bool:
	return _schemas.has(schema_id)


func schema_ids() -> Array:
	return _schemas.keys()


func build_piece(schema_id: String, class_via: String = "", params: Dictionary = {}) -> Node3D:
	if not _schemas.has(schema_id):
		push_error("[KitBuilder] schema nao catalogado: " + schema_id)
		return null
	var schema: Dictionary = _schemas[schema_id] as Dictionary
	match schema_id:
		"rua_reta":
			return _build_ribbon(schema, class_via, params, false)
		"rua_curva":
			return _build_ribbon(schema, class_via, params, true)
		"rua_juncao":
			return _build_junction(schema, params)
		"rua_canto":
			return _build_corner(schema, params)
		"ponte_simples":
			return _build_bridge(schema, class_via, params)
		"ponte_vao":
			return _build_bridge_module(schema, class_via, params)
		"ponte_apoio":
			return _build_pier(schema, class_via, params)
		"muro_arrimo":
			return _build_wall(schema, params)
		"muro_lote":
			return _build_lot_wall(schema, params)
		"plataforma_quadra":
			return _build_platform(schema, params)
		"escada_externa":
			return _build_stairs(schema, params)
		_:
			push_error("[KitBuilder] schema sem construtor nesta etapa: " + schema_id)
			return null


# --- catalogo e materiais ---------------------------------------------------

func _load_catalog(path: String) -> void:
	var text: String = FileAccess.get_file_as_string(path)
	if text.is_empty():
		push_error("[KitBuilder] catalogo nao encontrado: " + path)
		return
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Dictionary):
		push_error("[KitBuilder] catalogo invalido (JSON nao e objeto): " + path)
		return
	_catalog = parsed as Dictionary
	for s: Variant in _catalog.get("schemas", []):
		var sd: Dictionary = s as Dictionary
		_schemas[sd.get("id", "")] = sd


func _index_textures() -> void:
	var stack: Array[String] = [TEXTURE_ROOT]
	while not stack.is_empty():
		var dir_path: String = stack.pop_back()
		var dir: DirAccess = DirAccess.open(dir_path)
		if dir == null:
			continue
		dir.list_dir_begin()
		var entry: String = dir.get_next()
		while entry != "":
			var full: String = dir_path.path_join(entry)
			if dir.current_is_dir():
				stack.append(full)
			elif not _texture_by_name.has(entry):
				_texture_by_name[entry] = full
			entry = dir.get_next()
		dir.list_dir_end()


func _material_for(mat_id: String) -> Material:
	if _materials.has(mat_id):
		return _materials[mat_id] as Material
	var mats: Dictionary = _catalog.get("materiais", {}) as Dictionary
	var entry: Dictionary = mats.get(mat_id, {}) as Dictionary
	var mat := StandardMaterial3D.new()
	var fname: String = str(entry.get("arquivo_textura", ""))
	if fname != "" and _texture_by_name.has(fname):
		mat.albedo_texture = load(_texture_by_name[fname]) as Texture2D
	elif fname != "":
		push_warning("[KitBuilder] textura nao resolvida para " + mat_id + ": " + fname)
	var fname_n: String = str(entry.get("arquivo_normal", ""))
	if fname_n != "" and _texture_by_name.has(fname_n):
		mat.normal_enabled = true
		mat.normal_texture = load(_texture_by_name[fname_n]) as Texture2D
	var cor_rgb: Array = entry.get("cor_rgb", []) as Array
	if cor_rgb.size() == 3:
		mat.albedo_color = Color(float(cor_rgb[0]), float(cor_rgb[1]), float(cor_rgb[2]))
	var em_rgb: Array = entry.get("emissivo_rgb", []) as Array
	if em_rgb.size() == 3:
		mat.emission_enabled = true
		mat.emission = Color(float(em_rgb[0]), float(em_rgb[1]), float(em_rgb[2]))
		mat.emission_energy_multiplier = float(entry.get("energia_emissiva", 1.0))
	mat.texture_repeat = 1 # TEXTURE_REPEAT_ENABLED (enum sem tipo exposto no GDScript 4.8)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = float(entry.get("roughness", 0.9))
	mat.metallic = float(entry.get("metalness", 0.0))
	_materials[mat_id] = mat
	return mat


func _tile_m(mat_id: String) -> float:
	var mats: Dictionary = _catalog.get("materiais", {}) as Dictionary
	var entry: Dictionary = mats.get(mat_id, {}) as Dictionary
	return maxf(float(entry.get("tile_m", 1.6)), 0.01)


# --- perfil e malha ----------------------------------------------------------

func _profile_full(class_via: String, platform_dz: float) -> Dictionary:
	var perfis: Dictionary = _catalog.get("perfis_classe", {}) as Dictionary
	var prof: Dictionary = perfis.get(class_via, {}) as Dictionary
	var bands: Array = prof.get("bandas_meia_secao", []) as Array
	var half_pts: Array[Vector2] = [Vector2.ZERO]
	var cum: float = 0.0
	for i: int in range(bands.size()):
		var band: Dictionary = bands[i] as Dictionary
		cum += float(band.get("largura_m", 0.0))
		var dz: Variant = band.get("dz_m", 0.0)
		var end_dz: float = platform_dz
		if i == 0 and str(band.get("banda", "")) == "asfalto":
			end_dz = 0.0
		elif dz is float or dz is int:
			end_dz = float(dz)
		half_pts.append(Vector2(cum, end_dz))
	if bands.size() > 0:
		var first_dz: Variant = (bands[0] as Dictionary).get("dz_m", 0.0)
		if first_dz is float or first_dz is int:
			half_pts[0] = Vector2(0.0, float(first_dz))
		else:
			half_pts[0] = Vector2(0.0, platform_dz)
	var points: Array[Vector2] = []
	for i: int in range(half_pts.size() - 1, 0, -1):
		points.append(Vector2(-half_pts[i].x, half_pts[i].y))
	for p: Vector2 in half_pts:
		points.append(p)
	var seg_mats: Array[String] = []
	for i: int in range(bands.size() - 1, -1, -1):
		seg_mats.append(str((bands[i] as Dictionary).get("material_id", "")))
	for i: int in range(bands.size()):
		seg_mats.append(str((bands[i] as Dictionary).get("material_id", "")))
	# saias laterais: a peca tem corpo ate enterrar no terreno/vizinho
	# (sem saia, bordas sobre vizinho mais baixo abrem fresta de grama)
	var edge_l: Vector2 = points[0]
	var edge_r: Vector2 = points[points.size() - 1]
	points.insert(0, Vector2(edge_l.x, edge_l.y - 1.2))
	points.append(Vector2(edge_r.x, edge_r.y - 1.2))
	seg_mats.insert(0, "mat_terra_saia")
	seg_mats.append("mat_terra_saia")
	return {"points": points, "seg_mats": seg_mats}


func _tool_for(tools: Dictionary, mat_id: String) -> SurfaceTool:
	if not tools.has(mat_id):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[mat_id] = st
	return tools[mat_id] as SurfaceTool


func _quad(tools: Dictionary, mat_id: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, u0: float, u1: float, v0: float, v1: float) -> void:
	var st: SurfaceTool = _tool_for(tools, mat_id)
	# a=start/left b=start/right c=end/right d=end/left — normal para cima
	st.set_uv(Vector2(u0, v0))
	st.add_vertex(a)
	st.set_uv(Vector2(u1, v1))
	st.add_vertex(c)
	st.set_uv(Vector2(u1, v0))
	st.add_vertex(b)
	st.set_uv(Vector2(u0, v0))
	st.add_vertex(a)
	st.set_uv(Vector2(u0, v1))
	st.add_vertex(d)
	st.set_uv(Vector2(u1, v1))
	st.add_vertex(c)


func _commit_tools(tools: Dictionary, root: Node3D, body: Node3D) -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	var order: Array = tools.keys()
	for mat_id: String in order:
		var st: SurfaceTool = tools[mat_id] as SurfaceTool
		st.generate_normals()
		st.commit(mesh)
	for s: int in range(mesh.get_surface_count()):
		mesh.surface_set_material(s, _material_for(str(order[s])))
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.name = "Malha"
	root.add_child(mi)
	root.add_child(body)
	return mi


func _add_collision_box(body: StaticBody3D, center: Vector3, size: Vector3, yaw_rad: float) -> void:
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	shape.position = center
	shape.rotation.y = yaw_rad
	body.add_child(shape)


func _build_ribbon(schema: Dictionary, class_via: String, params: Dictionary, curve: bool) -> Node3D:
	var root := Node3D.new()
	root.name = str(schema.get("id", "rua")) + "_" + class_via
	if class_via.is_empty():
		class_via = "Rua"
	var platform_dz: float = float(params.get("platform_dz", 0.15))
	var prof: Dictionary = _profile_full(class_via, platform_dz)
	var points: Array = prof["points"] as Array
	var seg_mats: Array = prof["seg_mats"] as Array
	var z0: float = float(params.get("z0", 0.0))
	var z1: float = float(params.get("z1", z0))
	var uv_off: float = float(params.get("uv_offset_m", 0.0))
	var length: float = float(params.get("length_m", 4.0))
	var angle_deg: float = float(params.get("angle_deg", 60.0))
	var radius: float = float(params.get("radius_m", 15.0))
	var spine_pos: Array[Vector3] = []
	var spine_right: Array[Vector3] = []
	var spine_tan: Array[Vector3] = []
	var cumlen: Array[float] = []
	var nseg: int = 1
	if curve:
		var ang: float = deg_to_rad(angle_deg)
		var arc_len: float = radius * ang
		nseg = maxi(2, int(round(arc_len / 2.0)))
		var mid := Vector3(radius * (1.0 - cos(ang * 0.5)), 0.0, radius * sin(ang * 0.5))
		var acc: float = 0.0
		var prev := Vector3.ZERO
		for i: int in range(nseg + 1):
			var a: float = ang * float(i) / float(nseg)
			var p := Vector3(radius * (1.0 - cos(a)), lerpf(z0, z1, float(i) / float(nseg)), radius * sin(a)) - mid
			p.y = lerpf(z0, z1, float(i) / float(nseg))
			spine_pos.append(p)
			spine_tan.append(Vector3(sin(a), 0.0, cos(a)))
			spine_right.append(Vector3(cos(a), 0.0, -sin(a)))
			if i > 0:
				acc += p.distance_to(prev)
			cumlen.append(acc)
			prev = p
	else:
		nseg = maxi(1, int(round(length / 2.0)))
		for i: int in range(nseg + 1):
			var t: float = float(i) / float(nseg)
			spine_pos.append(Vector3(0.0, lerpf(z0, z1, t), lerpf(-length * 0.5, length * 0.5, t)))
			spine_tan.append(Vector3(0.0, 0.0, 1.0))
			spine_right.append(Vector3(1.0, 0.0, 0.0))
			cumlen.append(length * t)
	# largura acumulada (uv v) a partir da borda esquerda do perfil
	var cumw: Array[float] = [0.0]
	for k: int in range(points.size() - 1):
		cumw.append(cumw[k] + absf((points[k + 1] as Vector2).x - (points[k] as Vector2).x))
	var tools: Dictionary = {}
	for i: int in range(nseg):
		for k: int in range(points.size() - 1):
			var mat_id: String = str(seg_mats[k])
			var tile: float = _tile_m(mat_id)
			var pta: Vector2 = points[k] as Vector2
			var ptb: Vector2 = points[k + 1] as Vector2
			var a3: Vector3 = spine_pos[i] + spine_right[i] * pta.x + Vector3(0.0, pta.y, 0.0)
			var b3: Vector3 = spine_pos[i] + spine_right[i] * ptb.x + Vector3(0.0, ptb.y, 0.0)
			var c3: Vector3 = spine_pos[i + 1] + spine_right[i + 1] * ptb.x + Vector3(0.0, ptb.y, 0.0)
			var d3: Vector3 = spine_pos[i + 1] + spine_right[i + 1] * pta.x + Vector3(0.0, pta.y, 0.0)
			_quad(tools, mat_id, a3, b3, c3, d3, (uv_off + cumlen[i]) / tile, (uv_off + cumlen[i + 1]) / tile, cumw[k] / tile, cumw[k + 1] / tile)
	# tampas das extremidades (fechamento abaixo do eixo; peca interna de
	# cadeia recebe cap_start/cap_end = 0 do plano e nao emenda costura)
	var cap_ends: Array[int] = []
	if float(params.get("cap_start_m", 1.2)) > 0.01:
		cap_ends.append(0)
	if float(params.get("cap_end_m", 1.2)) > 0.01:
		cap_ends.append(nseg)
	for end_i: int in cap_ends:
		var cap_d: float = float(params.get("cap_start_m", 1.2)) if end_i == 0 else float(params.get("cap_end_m", 1.2))
		var cap_pts: Array[Vector3] = []
		for k: int in range(points.size()):
			var pv: Vector2 = points[k] as Vector2
			cap_pts.append(spine_pos[end_i] + spine_right[end_i] * pv.x + Vector3(0.0, pv.y, 0.0))
		var first3: Vector3 = cap_pts[0]
		var last3: Vector3 = cap_pts[cap_pts.size() - 1] + Vector3(0.0, -cap_d, 0.0)
		cap_pts.append(last3)
		cap_pts.append(first3 + Vector3(0.0, -cap_d, 0.0))
		for j: int in range(1, cap_pts.size() - 1):
			var mat_id2: String = str(seg_mats[mini(j - 1, seg_mats.size() - 1)]) if j - 1 < seg_mats.size() else "mat_terra_saia"
			var st: SurfaceTool = _tool_for(tools, mat_id2)
			st.set_uv(Vector2.ZERO)
			st.add_vertex(cap_pts[0])
			st.set_uv(Vector2(1.0, 0.0))
			st.add_vertex(cap_pts[j])
			st.set_uv(Vector2(1.0, 1.0))
			st.add_vertex(cap_pts[j + 1])
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var coll_segs: int = nseg if curve or not is_equal_approx(z0, z1) else 1
	for ci: int in range(coll_segs):
		var i0: int = int(round(float(ci) * float(nseg) / float(coll_segs)))
		var i1: int = int(round(float(ci + 1) * float(nseg) / float(coll_segs)))
		var mid_spine: Vector3 = (spine_pos[i0] + spine_pos[i1]) * 0.5
		var seg_len: float = cumlen[i1] - cumlen[i0]
		var yaw: float = atan2(spine_tan[i0].x, spine_tan[i0].z)
		for k: int in range(points.size() - 1):
			var pa: Vector2 = points[k] as Vector2
			var pb: Vector2 = points[k + 1] as Vector2
			if absf(pb.x - pa.x) < 0.01:
				continue # saia lateral: sem caixa propria
			var center: Vector3 = mid_spine + spine_right[i0] * ((pa.x + pb.x) * 0.5) + Vector3(0.0, (pa.y + pb.y) * 0.5 - 0.15, 0.0)
			_add_collision_box(body, center, Vector3(absf(pb.x - pa.x), 0.3, seg_len), yaw)
	_commit_tools(tools, root, body)
	return root


func _build_junction(schema: Dictionary, params: Dictionary) -> Node3D:
	# Cruzamento em CRUZ (nao disco/rotatoria): asfalto = uniao das faixas dos
	# bracos (poligono em + triangulado do centro); calcadas = pecas de canto
	# geometricas entre bracos vizinhos. Pinturas (faixa de pedestre etc.) sao
	# camada separada (decal sinalizacao), nunca geometria da peca.
	var root := Node3D.new()
	root.name = "rua_juncao"
	var z: float = float(params.get("z", 0.0))
	var dz_sidewalk: float = float(params.get("calcada_dz", 0.15))
	var arms_in: Array = params.get("arms", []) as Array
	var perfis: Dictionary = _catalog.get("perfis_classe", {}) as Dictionary
	var arm_data: Array = []
	var radius: float = float(params.get("raio_m", 0.0))
	if arms_in.is_empty():
		var classesfb: Array = params.get("arm_classes", ["Rua"]) as Array
		var cif: int = 0
		for dv: Vector2 in [Vector2(0.0, -1.0), Vector2(1.0, 0.0), Vector2(0.0, 1.0), Vector2(-1.0, 0.0)]:
			arms_in.append({"dir": [dv.x, dv.y], "class_via": str(classesfb[cif % classesfb.size()])})
			cif += 1
	for av: Variant in arms_in:
		var ad: Dictionary = av as Dictionary
		var dirv: Variant = ad.get("dir", [0.0, 1.0])
		var u: Vector2
		if dirv is Vector2:
			u = (dirv as Vector2).normalized()
		else:
			var da: Array = dirv as Array
			u = Vector2(float(da[0]), float(da[1])).normalized()
		var cls: String = str(ad.get("class_via", "Rua"))
		var prof: Dictionary = perfis.get(cls, {}) as Dictionary
		var total_half: float = float(prof.get("total_m", 12.5)) * 0.5
		var side_w: float = 0.0
		for bv: Variant in prof.get("bandas_meia_secao", []) as Array:
			var bd: Dictionary = bv as Dictionary
			if str(bd.get("banda", "")) == "calcada":
				side_w = float(bd.get("largura_m", 0.0))
		radius = maxf(radius, total_half)
		arm_data.append({"u": u, "a": total_half - side_w})
	arm_data.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return atan2((x.get("u") as Vector2).x, (x.get("u") as Vector2).y) < atan2((y.get("u") as Vector2).x, (y.get("u") as Vector2).y))
	var tools: Dictionary = {}
	var tile_a: float = _tile_m("mat_asfalto")
	var tile_c: float = _tile_m("mat_calcada")
	var pts: Array[Vector2] = []
	for adv: Variant in arm_data:
		var ad2: Dictionary = adv as Dictionary
		var u2: Vector2 = ad2.get("u") as Vector2
		var p2 := Vector2(-u2.y, u2.x)
		var a2: float = float(ad2.get("a", 0.0))
		pts.append(u2 * radius + p2 * a2)
		pts.append(u2 * radius - p2 * a2)
	for i: int in range(arm_data.size()):
		var ai: Dictionary = arm_data[i] as Dictionary
		var aj: Dictionary = arm_data[(i + 1) % arm_data.size()] as Dictionary
		var ui: Vector2 = ai.get("u") as Vector2
		var uj: Vector2 = aj.get("u") as Vector2
		var pi2 := Vector2(-ui.y, ui.x)
		var pj2 := Vector2(-uj.y, uj.x)
		if pi2.dot(uj) < 0.0:
			pi2 = -pi2
		if pj2.dot(ui) < 0.0:
			pj2 = -pj2
		pts.append(pi2 * float(ai.get("a", 0.0)) + pj2 * float(aj.get("a", 0.0)))
	pts.sort_custom(func(x: Vector2, y: Vector2) -> bool: return atan2(x.x, x.y) < atan2(y.x, y.y))
	var st_a: SurfaceTool = _tool_for(tools, "mat_asfalto")
	for k: int in range(pts.size()):
		var p0: Vector2 = pts[k]
		var p1: Vector2 = pts[(k + 1) % pts.size()]
		st_a.set_uv(Vector2.ZERO)
		st_a.add_vertex(Vector3(0.0, z + 0.06, 0.0))
		st_a.set_uv(Vector2(p1.x, p1.y) / tile_a)
		st_a.add_vertex(Vector3(p1.x, z + 0.06, p1.y))
		st_a.set_uv(Vector2(p0.x, p0.y) / tile_a)
		st_a.add_vertex(Vector3(p0.x, z + 0.06, p0.y))
		# saia do perimetro da cruz (corpo ate enterrar no terreno/vizinho)
		_quad(tools, "mat_concreto_estrutural", Vector3(p0.x, z + 0.06, p0.y), Vector3(p1.x, z + 0.06, p1.y), Vector3(p1.x, z - 0.85, p1.y), Vector3(p0.x, z - 0.85, p0.y), 0.0, 0.0, 0.0, 0.0)
	var body := StaticBody3D.new()
	body.name = "Colisao"
	for k2: int in range(arm_data.size()):
		var ai3: Dictionary = arm_data[k2] as Dictionary
		var aj3: Dictionary = arm_data[(k2 + 1) % arm_data.size()] as Dictionary
		var ui3: Vector2 = ai3.get("u") as Vector2
		var uj3: Vector2 = aj3.get("u") as Vector2
		var pi3 := Vector2(-ui3.y, ui3.x)
		var pj3 := Vector2(-uj3.y, uj3.x)
		if pi3.dot(uj3) < 0.0:
			pi3 = -pi3
		if pj3.dot(ui3) < 0.0:
			pj3 = -pj3
		var ai_h: float = float(ai3.get("a", 0.0))
		var aj_h: float = float(aj3.get("a", 0.0))
		var f_pt: Vector2 = pi3 * ai_h + pj3 * aj_h
		var a_pt: Vector2 = ui3 * radius + pi3 * ai_h
		var b_pt: Vector2 = ui3 * radius + uj3 * radius
		var d_pt: Vector2 = uj3 * radius + pj3 * aj_h
		var zy: float = z + dz_sidewalk
		_quad(tools, "mat_calcada", Vector3(f_pt.x, zy, f_pt.y), Vector3(d_pt.x, zy, d_pt.y), Vector3(b_pt.x, zy, b_pt.y), Vector3(a_pt.x, zy, a_pt.y), f_pt.x / tile_c, d_pt.x / tile_c, f_pt.y / tile_c, a_pt.y / tile_c)
		# saias externas do canto de calcada (a_pt-b_pt e b_pt-d_pt)
		_quad(tools, "mat_concreto_estrutural", Vector3(a_pt.x, zy, a_pt.y), Vector3(b_pt.x, zy, b_pt.y), Vector3(b_pt.x, z - 0.85, b_pt.y), Vector3(a_pt.x, z - 0.85, a_pt.y), 0.0, 0.0, 0.0, 0.0)
		_quad(tools, "mat_concreto_estrutural", Vector3(b_pt.x, zy, b_pt.y), Vector3(d_pt.x, zy, d_pt.y), Vector3(d_pt.x, z - 0.85, d_pt.y), Vector3(b_pt.x, z - 0.85, b_pt.y), 0.0, 0.0, 0.0, 0.0)
		var cx: float = (minf(f_pt.x, b_pt.x) + maxf(f_pt.x, b_pt.x)) * 0.5
		var cz2: float = (minf(f_pt.y, b_pt.y) + maxf(f_pt.y, b_pt.y)) * 0.5
		var sx: float = absf(b_pt.x - f_pt.x)
		var sz3: float = absf(b_pt.y - f_pt.y)
		if sx > 0.05 and sz3 > 0.05:
			_add_collision_box(body, Vector3(cx, zy - 0.15, cz2), Vector3(sx, 0.3, sz3), 0.0)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(radius * 2.0, 0.3, radius * 2.0)
	shape.shape = box
	shape.position = Vector3(0.0, z - 0.09, 0.0)
	body.add_child(shape)
	_commit_tools(tools, root, body)
	return root


func _build_corner(schema: Dictionary, params: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "rua_canto"
	var r_in: float = float(params.get("radius_m", 7.85))
	var width: float = float(params.get("largura_m", 3.25))
	var a0: float = deg_to_rad(float(params.get("angle0_deg", 0.0)))
	var a1: float = deg_to_rad(float(params.get("angle1_deg", 90.0)))
	var z: float = float(params.get("z", 0.15))
	var guida_w: float = 0.25
	var tile_c: float = _tile_m("mat_calcada")
	var tools: Dictionary = {}
	var segs: int = 12
	for i: int in range(segs):
		var t0: float = a0 + (a1 - a0) * float(i) / float(segs)
		var t1: float = a0 + (a1 - a0) * float(i + 1) / float(segs)
		var gi0 := Vector3(cos(t0) * r_in, z, sin(t0) * r_in)
		var gi1 := Vector3(cos(t1) * r_in, z, sin(t1) * r_in)
		var go0 := Vector3(cos(t0) * (r_in + guida_w), z, sin(t0) * (r_in + guida_w))
		var go1 := Vector3(cos(t1) * (r_in + guida_w), z, sin(t1) * (r_in + guida_w))
		var co0 := Vector3(cos(t0) * (r_in + width), z, sin(t0) * (r_in + width))
		var co1 := Vector3(cos(t1) * (r_in + width), z, sin(t1) * (r_in + width))
		_quad(tools, "mat_guia", gi0, gi1, go1, go0, 0.0, 1.0, 0.0, guida_w / tile_c)
		_quad(tools, "mat_calcada", go0, go1, co1, co0, 0.0, 1.0, 0.0, (width - guida_w) / tile_c)
	var body := StaticBody3D.new()
	body.name = "Colisao"
	for i: int in range(4):
		var tm: float = a0 + (a1 - a0) * (float(i) + 0.5) / 4.0
		var rm: float = r_in + width * 0.5
		_add_collision_box(body, Vector3(cos(tm) * rm, z - 0.15, sin(tm) * rm), Vector3(width, 0.3, (a1 - a0) * rm / 4.0), -tm)
	_commit_tools(tools, root, body)
	return root


func _add_box(tools: Dictionary, mat_id: String, center: Vector3, size: Vector3, yaw: float = 0.0) -> void:
	_add_box_basis(tools, mat_id, center, size, Basis(Vector3.UP, yaw))


func _add_box_basis(tools: Dictionary, mat_id: String, center: Vector3, size: Vector3, basis: Basis) -> void:
	var xf := Transform3D(basis, center)
	var cs: Array[Vector3] = []
	for sx: float in [-0.5, 0.5]:
		for sy: float in [-0.5, 0.5]:
			for sz: float in [-0.5, 0.5]:
				cs.append(xf * Vector3(sx * size.x, sy * size.y, sz * size.z))
	# ordem dos cantos: idx = (x>0)*4? construcao por loops x(-,+),y(-,+),z(-,+) ->
	# 0:(-,-,-) 1:(-,-,+) 2:(-,+,-) 3:(-,+,+) 4:(+,-,-) 5:(+,-,+) 6:(+,+,-) 7:(+,+,+)
	var st: SurfaceTool = _tool_for(tools, mat_id)
	var tile: float = _tile_m(mat_id)
	var faces: Array = [
		[2, 3, 7, 6], [0, 4, 5, 1], [1, 5, 7, 3],
		[0, 2, 6, 4], [4, 6, 7, 5], [1, 3, 2, 0],
	]
	var face_uv: Array = [
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
		[Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)],
	]
	# escala por face na direcao de cada aresta do quad (u = aresta 0->1):
	# topo (z,x) | fundo (x,z) | frente (x,y) | tras (y,x) | lados (y,z)
	var scales: Array = [
		Vector2(size.z, size.x), Vector2(size.x, size.z),
		Vector2(size.x, size.y), Vector2(size.y, size.x),
		Vector2(size.y, size.z), Vector2(size.y, size.z),
	]
	for f: int in range(faces.size()):
		var quad: Array = faces[f] as Array
		var uvs: Array = face_uv[f] as Array
		var sc: Vector2 = scales[f] as Vector2
		var ids: Array = [0, 1, 2, 0, 2, 3]
		for vi: int in ids:
			var uv: Vector2 = (uvs[vi] as Vector2)
			st.set_uv(Vector2(uv.x * sc.x / tile, uv.y * sc.y / tile))
			st.add_vertex(cs[int(quad[vi])])


func _bridge_deck_segment(tools: Dictionary, width: float, zc: float, seg_len: float, deck_y: float) -> void:
	# Um modulo de vao (lego): viga-caixao + pista + calcadas + guarda-corpo
	# fundido numa malha so por material (montantes so nas extremidades e no
	# meio do modulo — o ritmo visual de cerca vem das travessas continuas).
	var walk_w: float = 1.8
	_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, deck_y - 0.35, zc), Vector3(width, 0.7, seg_len))
	_add_box(tools, "mat_tabuleiro", Vector3(0.0, deck_y + 0.09, zc), Vector3(width - walk_w * 2.0, 0.18, seg_len))
	for side: float in [-1.0, 1.0]:
		_add_box(tools, "mat_calcada", Vector3(side * (width * 0.5 - walk_w * 0.5), deck_y + 0.15, zc), Vector3(walk_w, 0.3, seg_len))
		var gx: float = side * (width * 0.5 - 0.15)
		_add_box(tools, "mat_aco_ponte", Vector3(gx, deck_y + 0.85, zc), Vector3(0.14, 0.14, seg_len))
		_add_box(tools, "mat_aco_ponte", Vector3(gx, deck_y + 0.62, zc), Vector3(0.08, 0.08, seg_len))
		for pz_off: float in [-seg_len * 0.5 + 0.3, 0.0, seg_len * 0.5 - 0.3]:
			_add_box(tools, "mat_aco_ponte", Vector3(gx, deck_y + 0.85, zc + pz_off), Vector3(0.09, 1.1, 0.09))


func _pier_U(tools: Dictionary, width: float, zc: float, deck_y: float) -> float:
	# Apoio como peca unica: poligono em U invertido (pernas levemente conicas
	# unidas pela travessa) extrusado, sobre sapata larga de pedra.
	var col_x: float = width * 0.5 - 1.4
	var beam_top: float = deck_y - 0.7
	var beam_bot: float = beam_top - 0.8
	var base_y: float = -0.5
	_add_box(tools, "mat_pedra_sapata", Vector3(0.0, -1.0, zc), Vector3(col_x * 2.0 + 1.8, 1.0, 2.4))
	var pts: Array[Vector2] = [
		Vector2(-(col_x + 0.55), base_y), Vector2(-(col_x + 0.45), beam_bot),
		Vector2(-(col_x + 0.45), beam_top), Vector2(col_x + 0.45, beam_top),
		Vector2(col_x + 0.45, beam_bot), Vector2(col_x + 0.55, base_y),
		Vector2(col_x - 0.55, base_y), Vector2(col_x - 0.45, beam_bot - 0.15),
		Vector2(-(col_x - 0.45), beam_bot - 0.15), Vector2(-(col_x - 0.55), base_y),
	]
	_extrude_polygon(tools, "mat_concreto_estrutural", pts, zc - 0.7, zc + 0.7)
	return col_x


func _extrude_polygon(tools: Dictionary, mat_id: String, pts: Array, z0: float, z1: float) -> void:
	var tile: float = _tile_m(mat_id)
	var n: int = pts.size()
	for i: int in range(n):
		var a: Vector2 = pts[i] as Vector2
		var b: Vector2 = pts[(i + 1) % n] as Vector2
		var edge_len: float = a.distance_to(b)
		_quad(tools, mat_id, Vector3(a.x, a.y, z0), Vector3(b.x, b.y, z0), Vector3(b.x, b.y, z1), Vector3(a.x, a.y, z1), 0.0, edge_len / tile, 0.0, (z1 - z0) / tile)
	var tris: Array = _triangulate(pts)
	var st: SurfaceTool = _tool_for(tools, mat_id)
	for t: Array in tris:
		for flip: int in range(2):
			var zz: float = z1 if flip == 0 else z0
			var order: Array = t if flip == 0 else [t[0], t[2], t[1]]
			for vi: int in order:
				var p: Vector2 = pts[int(vi)] as Vector2
				st.set_uv(Vector2(p.x, p.y) / tile)
				st.add_vertex(Vector3(p.x, p.y, zz))


func _triangulate(pts: Array) -> Array:
	var n: int = pts.size()
	var idx: Array[int] = []
	for i: int in range(n):
		idx.append(i)
	var area: float = 0.0
	for i: int in range(n):
		var a: Vector2 = pts[i] as Vector2
		var b: Vector2 = pts[(i + 1) % n] as Vector2
		area += a.x * b.y - b.x * a.y
	if area < 0.0:
		idx.reverse()
	var tris: Array = []
	var guard: int = 0
	while idx.size() > 3 and guard < 300:
		guard += 1
		var found: bool = false
		for ii: int in range(idx.size()):
			var i0: int = idx[ii]
			var i1: int = idx[(ii + 1) % idx.size()]
			var i2: int = idx[(ii + 2) % idx.size()]
			var a: Vector2 = pts[i0] as Vector2
			var b: Vector2 = pts[i1] as Vector2
			var c: Vector2 = pts[i2] as Vector2
			if (b - a).cross(c - a) <= 0.0:
				continue
			var inside: bool = false
			for jj: int in idx:
				if jj == i0 or jj == i1 or jj == i2:
					continue
				if _point_in_tri(pts[jj] as Vector2, a, b, c):
					inside = true
					break
			if inside:
				continue
			tris.append([i0, i1, i2])
			idx.remove_at((ii + 1) % idx.size())
			found = true
			break
		if not found:
			break
	if idx.size() == 3:
		tris.append([idx[0], idx[1], idx[2]])
	return tris


func _point_in_tri(p: Vector2, a: Vector2, b: Vector2, c: Vector2) -> bool:
	var c1: float = (b - a).cross(p - a)
	var c2: float = (c - b).cross(p - b)
	var c3: float = (a - c).cross(p - c)
	return c1 > 0.000001 and c2 > 0.000001 and c3 > 0.000001


func _build_bridge_module(schema: Dictionary, class_via: String, params: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "ponte_vao"
	if class_via.is_empty():
		class_via = "Rua"
	var perfis: Dictionary = _catalog.get("perfis_classe", {}) as Dictionary
	var width: float = float((perfis.get(class_via, {}) as Dictionary).get("total_m", 12.5))
	var length: float = float(params.get("length_m", 8.0))
	var deck_y: float = float(params.get("altura_deck_m", 5.0))
	var tools: Dictionary = {}
	_bridge_deck_segment(tools, width, 0.0, length, deck_y)
	var body := StaticBody3D.new()
	body.name = "Colisao"
	_add_collision_box(body, Vector3(0.0, deck_y - 0.35, 0.0), Vector3(width, 0.7, length), 0.0)
	_commit_tools(tools, root, body)
	return root


func _build_pier(schema: Dictionary, class_via: String, params: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "ponte_apoio"
	if class_via.is_empty():
		class_via = "Rua"
	var perfis: Dictionary = _catalog.get("perfis_classe", {}) as Dictionary
	var width: float = float((perfis.get(class_via, {}) as Dictionary).get("total_m", 12.5))
	var deck_y: float = float(params.get("altura_deck_m", 5.0))
	var tools: Dictionary = {}
	var col_x: float = _pier_U(tools, width, 0.0, deck_y)
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var beam_bot: float = deck_y - 1.5
	for side: float in [-1.0, 1.0]:
		_add_collision_box(body, Vector3(side * col_x, (beam_bot - 0.5) * 0.5 + 0.25, 0.0), Vector3(1.1, beam_bot + 0.5, 1.4), 0.0)
	_commit_tools(tools, root, body)
	return root


func _build_bridge(schema: Dictionary, class_via: String, params: Dictionary) -> Node3D:
	# Composicao lego: N modulos de vao de 8 m encadeados + apoios em U nos
	# tercos e recuados 2 m das extremidades (deck em balanco alem do ultimo
	# apoio, sem muros de encontro).
	var root := Node3D.new()
	root.name = "ponte_simples"
	if class_via.is_empty():
		class_via = "Rua"
	var perfis: Dictionary = _catalog.get("perfis_classe", {}) as Dictionary
	var width: float = float((perfis.get(class_via, {}) as Dictionary).get("total_m", 12.5))
	var length: float = float(params.get("length_m", 32.0))
	var deck_y: float = float(params.get("altura_deck_m", 5.0))
	var mods: int = maxi(1, int(round(length / 8.0)))
	var seg_len: float = length / float(mods)
	var tools: Dictionary = {}
	for m: int in range(mods):
		_bridge_deck_segment(tools, width, -length * 0.5 + seg_len * (float(m) + 0.5), seg_len, deck_y)
	var pier_zs: Array[float] = [-length * 0.5 + 2.0, -length / 6.0, length / 6.0, length * 0.5 - 2.0]
	var col_x: float = 0.0
	for pz: float in pier_zs:
		col_x = _pier_U(tools, width, pz, deck_y)
	# encontros (asas de concreto) nas duas extremidades do deck
	for end_sign: float in [-1.0, 1.0]:
		for side_ab: float in [-1.0, 1.0]:
			var ab_c := Vector3(side_ab * (width * 0.5 + 0.2), deck_y - 0.85, end_sign * (length * 0.5 - 0.6))
			_add_box_basis(tools, "mat_concreto_estrutural", ab_c, Vector3(1.1, 1.7, 3.2), Basis(Vector3.UP, end_sign * side_ab * 0.5))
	var body := StaticBody3D.new()
	body.name = "Colisao"
	_add_collision_box(body, Vector3(0.0, deck_y - 0.35, 0.0), Vector3(width, 0.7, length), 0.0)
	for end_sign2: float in [-1.0, 1.0]:
		for side_ab2: float in [-1.0, 1.0]:
			_add_collision_box(body, Vector3(side_ab2 * (width * 0.5 + 0.2), deck_y - 0.85, end_sign2 * (length * 0.5 - 0.6)), Vector3(1.1, 1.7, 3.2), end_sign2 * side_ab2 * 0.5)
	var beam_bot: float = deck_y - 1.5
	for pz2: float in pier_zs:
		for side: float in [-1.0, 1.0]:
			_add_collision_box(body, Vector3(side * col_x, (beam_bot - 0.5) * 0.5 + 0.25, pz2), Vector3(1.1, beam_bot + 0.5, 1.4), 0.0)
	_commit_tools(tools, root, body)
	return root


func _build_stairs(schema: Dictionary, params: Dictionary) -> Node3D:
	# Degraus solidos (perfil de escada extrusado em caixas por degrau) com
	# espelho de calcada no topo de cada piso e longarinas laterais inclinadas.
	var root := Node3D.new()
	root.name = "escada_externa"
	var height: float = float(params.get("height_m", 2.4))
	var width: float = float(params.get("largura_m", 1.6))
	var tread: float = float(params.get("piso_m", 0.28))
	var n: int = maxi(2, int(ceil(height / float(params.get("espelho_m", 0.17)))))
	var riser: float = height / float(n)
	var run: float = tread * float(n)
	var tools: Dictionary = {}
	for i: int in range(n):
		var top_y: float = float(i + 1) * riser
		var cz: float = -run * 0.5 + tread * (float(i) + 0.5)
		_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, (top_y - 0.3) * 0.5, cz), Vector3(width, top_y + 0.3, tread))
		_add_box(tools, "mat_calcada", Vector3(0.0, top_y + 0.025, cz), Vector3(width, 0.05, tread))
	var pitch: float = atan2(height, run)
	var hyp: float = sqrt(run * run + height * height)
	for side: float in [-1.0, 1.0]:
		_add_box_basis(tools, "mat_aco_ponte", Vector3(side * (width * 0.5 + 0.06), height * 0.5 - 0.12, 0.0), Vector3(0.12, 0.3, hyp), Basis(Vector3.RIGHT, -pitch))
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var shape := CollisionShape3D.new()
	var ramp := BoxShape3D.new()
	ramp.size = Vector3(width, 0.3, hyp)
	shape.shape = ramp
	shape.position = Vector3(0.0, height * 0.5 - 0.15, 0.0)
	shape.rotation.x = -pitch
	body.add_child(shape)
	_commit_tools(tools, root, body)
	return root


func _build_wall(schema: Dictionary, params: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "muro_arrimo"
	var length: float = float(params.get("length_m", 10.0))
	var height: float = float(params.get("height_m", 1.2))
	var z0: float = float(params.get("z0", 0.0))
	var tools: Dictionary = {}
	_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, z0 + height * 0.5, 0.0), Vector3(0.45, height, length))
	_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, z0 + height + 0.075, 0.0), Vector3(0.75, 0.15, length))
	var body := StaticBody3D.new()
	body.name = "Colisao"
	_add_collision_box(body, Vector3(0.0, z0 + height * 0.5, 0.0), Vector3(0.45, height, length), 0.0)
	_commit_tools(tools, root, body)
	return root


func _build_lot_wall(schema: Dictionary, params: Dictionary) -> Node3D:
	# Muro de divisa de lote (NAO e contencao): frente p/ rua com portao
	# (gate_from_m = centro do portao a partir da extremidade -Z), lateral/
	# fundo cegos. Origem no centro do segmento, base em y=0 (assenta no plato).
	var root := Node3D.new()
	root.name = "muro_lote"
	var length: float = float(params.get("length_m", 10.0))
	var height: float = float(params.get("height_m", 1.8))
	var gate_w: float = float(params.get("portao_largura_m", 0.0))
	var tools: Dictionary = {}
	var body := StaticBody3D.new()
	body.name = "Colisao"
	var segs: Array = [[-length * 0.5, length * 0.5]]
	var gate_c: float = 0.0
	if gate_w > 0.01:
		gate_c = -length * 0.5 + float(params.get("portao_desde_m", length * 0.5))
		segs = [[-length * 0.5, gate_c - gate_w * 0.5], [gate_c + gate_w * 0.5, length * 0.5]]
	for s: Array in segs:
		var z0s: float = float(s[0])
		var z1s: float = float(s[1])
		var seg_len: float = z1s - z0s
		if seg_len < 0.05:
			continue
		var zmid: float = (z0s + z1s) * 0.5
		_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, height * 0.5, zmid), Vector3(0.25, height, seg_len))
		_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, height + 0.06, zmid), Vector3(0.42, 0.12, seg_len))
		_add_collision_box(body, Vector3(0.0, height * 0.5, zmid), Vector3(0.25, height, seg_len), 0.0)
	if gate_w > 0.01:
		for gs: float in [-1.0, 1.0]:
			_add_box(tools, "mat_concreto_estrutural", Vector3(0.0, (height + 0.15) * 0.5, gate_c + gs * gate_w * 0.5), Vector3(0.34, height + 0.15, 0.3))
		_add_box(tools, "mat_aco_ponte", Vector3(0.17, height * 0.42, gate_c), Vector3(0.07, height * 0.78, gate_w * 0.94))
		_add_collision_box(body, Vector3(0.17, height * 0.42, gate_c), Vector3(0.07, height * 0.78, gate_w * 0.94), 0.0)
	_commit_tools(tools, root, body)
	return root


func _build_platform(schema: Dictionary, params: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "plataforma_quadra"
	var size_m: Array = params.get("size_m", [14.0, 10.0]) as Array
	var w: float = float(size_m[0]) if size_m.size() > 0 else 14.0
	var d: float = float(size_m[1]) if size_m.size() > 1 else 10.0
	var height: float = float(params.get("height_m", 1.2))
	var tools: Dictionary = {}
	_add_box(tools, "mat_calcada", Vector3(0.0, height - 0.15, 0.0), Vector3(w, 0.3, d))
	_add_box(tools, "mat_terra_saia", Vector3(0.0, (height - 0.3 - 0.5) * 0.5, 0.0), Vector3(w - 0.12, height - 0.3 + 0.5, d - 0.12))
	var body := StaticBody3D.new()
	body.name = "Colisao"
	_add_collision_box(body, Vector3(0.0, height - 0.15, 0.0), Vector3(w, 0.3, d), 0.0)
	_commit_tools(tools, root, body)
	return root
