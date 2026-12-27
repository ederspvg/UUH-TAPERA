extends Node
## GF5Streamer (UPD-247): carrega/liberacao das celulas DETALHADAS da GF5 ao
## redor do jogador (mesma grade de 50 m e mesmo deslocamento de mundo do
## CityStreamer; artefato data/gf5/index_gf5.json + cenas em scenes/gf5/).
## Separado do CityStreamer de proposito: o hub Z01/planta nao e tocado.
## Carregamento assincrono via ResourceLoader.load_threaded_request; raio 3x3.

signal cell_loaded(key: String)
signal cell_unloaded(key: String)

const CELL_M: float = 50.0
const WORLD_HALF: float = 2500.0
const GRID_N: int = 100
const INDEX_PATH: String = "res://data/gf5/index_gf5.json"
const REFRESH_S: float = 0.25

var radius_cells: int = 1
var current_cell: Vector2i = Vector2i(-999, -999)

var _player: Node3D = null
var _index_ready: bool = false
var _index_cells: Dictionary = {}
var _loaded: Dictionary = {}
var _pending: Dictionary = {}
var _timer: float = 0.0


func _ready() -> void:
	_load_index()


func _load_index() -> void:
	if not FileAccess.file_exists(INDEX_PATH):
		push_warning("[GF5Streamer] index GF5 ausente: " + INDEX_PATH)
		return
	var parsed: Variant = JSON.parse_string(FileAccess.open(INDEX_PATH, FileAccess.READ).get_as_text())
	if parsed is Dictionary:
		_index_cells = (parsed as Dictionary).get("celulas", {}) as Dictionary
	_index_ready = true


func setup(player: Node3D) -> void:
	_player = player
	_refresh(true)


func cell_from_world(pos: Vector3) -> Vector2i:
	var cx: int = clampi(int(floor((pos.x + WORLD_HALF) / CELL_M)), 0, GRID_N - 1)
	var cy: int = clampi(int(floor((pos.z + WORLD_HALF) / CELL_M)), 0, GRID_N - 1)
	return Vector2i(cx, cy)


func cell_key(cell: Vector2i) -> String:
	return "%d,%d" % [cell.x, cell.y]


func loaded_count() -> int:
	return _loaded.size()


func is_cell_loaded(key: String) -> bool:
	return _loaded.has(key)


func _process(delta: float) -> void:
	_timer -= delta
	if _timer <= 0.0:
		_timer = REFRESH_S
		_refresh(false)
	_poll_pending()


func _refresh(force: bool) -> void:
	if not _index_ready:
		_load_index()
		force = true
	if _player == null or not is_instance_valid(_player):
		return
	var ppos: Vector3 = _player.global_position if _player.is_inside_tree() else _player.position
	var cc: Vector2i = cell_from_world(ppos)
	if cc == current_cell and not force:
		return
	current_cell = cc
	var needed: Dictionary = {}
	for dx: int in range(-radius_cells, radius_cells + 1):
		for dy: int in range(-radius_cells, radius_cells + 1):
			var c: Vector2i = Vector2i(cc.x + dx, cc.y + dy)
			if c.x < 0 or c.y < 0 or c.x >= GRID_N or c.y >= GRID_N:
				continue
			var key: String = cell_key(c)
			if not _index_cells.has(key):
				continue
			needed[key] = true
			var path: String = String((_index_cells[key] as Dictionary).get("cena", ""))
			if path != "" and not _loaded.has(key) and not _pending.has(key) and ResourceLoader.exists(path):
				_pending[key] = true
				ResourceLoader.load_threaded_request(path)
	for key_v: Variant in _loaded.keys():
		var k: String = String(key_v)
		if not needed.has(k):
			(_loaded[k] as Node).queue_free()
			_loaded.erase(k)
			cell_unloaded.emit(k)


func _poll_pending() -> void:
	if _pending.is_empty():
		return
	for key_v: Variant in _pending.keys():
		var k: String = String(key_v)
		var path: String = String((_index_cells.get(k, {}) as Dictionary).get("cena", ""))
		if path == "":
			_pending.erase(k)
			continue
		var status: int = ResourceLoader.load_threaded_get_status(path)
		if status == ResourceLoader.THREAD_LOAD_LOADED:
			var res: Resource = ResourceLoader.load_threaded_get(path)
			_pending.erase(k)
			if res is PackedScene:
				var inst: Node = (res as PackedScene).instantiate()
				add_child(inst)
				_loaded[k] = inst
				cell_loaded.emit(k)
		elif status == ResourceLoader.THREAD_LOAD_FAILED or status == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			_pending.erase(k)
			push_warning("[GF5Streamer] falha ao carregar celula " + k + ": " + path)
