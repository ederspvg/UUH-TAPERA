# SPRINT-03.MD — Os 9 Perfis UUH, Fórum Smartphone, Proibição 1–9 & Seleção 3D

> **DIRETRIZ DE ECONOMIA DE TOKENS PARA O ANTIGRAVITY:**
> * Execute **uma sub-tarefa por vez** (`03.1` $\rightarrow$ `03.2` $\rightarrow$ `03.3` $\rightarrow$ `03.4`) atualizando `STATUS.MD` após cada passo.
> * Copie literalmente todos os scripts abaixo. Use `tools/gen_uuh_data.gd` via Godot CLI para gerar os `.tres` e `.json` de `res://data/` sem erros manuais.

---

## 0. ARQUIVOS ENVOLVIDOS NESTE SPRINT

* **Resources & Dados:**
  * `scripts/resources/CharacterProfile.gd`, `ItemData.gd`, `LoreDocument.gd`, `TrophyData.gd`, `ForumPostData.gd`
  * `tools/gen_uuh_data.gd` (gera 9 `.tres` em `data/characters/`, 14 `.tres` em `data/items/`, `data/forum/initial_posts.json` e `data/lore/trophies.json`)
* **Autoloads:**
  * `scenes/autoloads/TimeCycleManager.gd`, `SaveSystem.gd`, `ZoneRouter.gd`, `ProhibitionSystem.gd`
  * `tools/register_autoloads_s03.gd`
* **Interfaces UI:**
  * `scenes/ui/ForumSmartphoneUI.gd` & `ForumSmartphoneUI.tscn`
  * `scenes/ui/CharacterSelectUI.gd` & `CharacterSelectUI.tscn`
* **Testes:**
  * `tests/integration/test_sprint03_uuh_core.gd` (Portão A)
  * Pequena extensão em `tests/visual_audit.gd` para suportar `--mode=ui` no Portão B de telas de menu/seleção.

---

## 1. SUB-TAREFA `03.1` — RESOURCES & OS 9 PERFIS OFICIAIS + 14 ITENS BASE (+ CATÁLOGO LOTE C)

### Passo 1.1: Criar os 5 Scripts `Resource` em `res://scripts/resources/`

`res://scripts/resources/CharacterProfile.gd`:
```gdscript
class_name CharacterProfile
extends Resource

@export var id: String = ""
@export var codename: String = ""
@export var full_name: String = ""
@export var origin_tag: String = "SP Local"
@export var archetype: String = ""
@export_multiline var bio: String = ""
@export var model_path: String = ""
@export var starting_money: int = 180
@export var starting_items: Array[String] = []
@export var stamina_mult: float = 1.0
@export var stealth_mult: float = 1.0
@export var intimidation_bonus: float = 0.0
@export var is_mute: bool = false
@export var cursed_full_moon: bool = false
@export var uv_vision: bool = false
@export var has_oni_mask: bool = false
@export var has_climbing_hook: bool = false
@export var monetization_focus: String = ""
@export var personal_goal: String = ""
@export var accent_color: Color = Color(0.15, 0.85, 0.80)
```

`res://scripts/resources/ItemData.gd`:
```gdscript
class_name ItemData
extends Resource

@export var id: String = ""
@export var display_name: String = ""
@export var category: String = "supply" # equipment, supply, relic, clue
@export var price: int = 25
@export var sell_value: int = 40
@export_multiline var description: String = ""
@export var stackable: bool = true
```

`res://scripts/resources/LoreDocument.gd`:
```gdscript
class_name LoreDocument
extends Resource

@export var id: String = ""
@export var title: String = ""
@export var zone_id: String = ""
@export_multiline var body_text: String = ""
@export var clue_flag: String = ""
@export var related_character_id: String = ""
```

`res://scripts/resources/TrophyData.gd`:
```gdscript
class_name TrophyData
extends Resource

@export var id: String = ""
@export var title: String = ""
@export var zone_id: String = ""
@export var reward_money: int = 350
@export_multiline var description: String = ""
@export var owner_character_id: String = ""
```

`res://scripts/resources/ForumPostData.gd`:
```gdscript
class_name ForumPostData
extends Resource

@export var id: String = ""
@export var author_id: String = ""
@export var author_name: String = ""
@export var title: String = ""
@export_multiline var body: String = ""
@export var unlock_clue_id: String = ""
@export var is_contract: bool = false
@export var contract_item_id: String = ""
@export var contract_reward: int = 0
```

### Passo 1.2: Gerar Dados Oficiais de `LORE.MD` via `tools/gen_uuh_data.gd`
Crie `tools/gen_uuh_data.gd` e execute-o com a Godot headless para gravar os 9 `.tres` dos personagens, os 14 `.tres` de itens e os JSONs iniciais do Fórum/Troféus:

```gdscript
extends SceneTree

func _initialize() -> void:
	_gen_characters()
	_gen_items()
	_gen_forum_and_trophies()
	print("[UUH DATA GEN OK]")
	quit(0)


func _gen_characters() -> void:
	var chars: Array[Dictionary] = [
		{
			"id": "clara_lopez", "codename": "DarkCityBR", "full_name": "Clara Lopez",
			"origin": "Arredores de Tapera (SP)", "arch": "Youtuber / Documentarista",
			"bio": "Criadora do canal Dark City Brasil. Obcecada em filmar a lendária cripta de um vampiro colonial nas catacumbas de Tapera.",
			"money": 240, "items": ["camera_dslr", "flashlight_tactical", "battery_pack"],
			"stam": 1.0, "stealth": 0.95, "intim": 0.1, "mute": false, "moon": false, "uv": false, "oni": false, "hook": false,
			"monet": "Monetiza vídeos e gravações de anomalias postados no canal/Fórum UUH (+35% bônus em vídeos).",
			"goal": "Encontrar e filmar a Cripta do Vampiro Colonial no fundo das Catacumbas (Z04).",
			"color": Color(0.85, 0.18, 0.25)
		},
		{
			"id": "dimitri_guerra", "codename": "LoboSolitario", "full_name": "Dimitri Guerra",
			"origin": "Arredores de Tapera (SP)", "arch": "Bushcraft & Caçador",
			"bio": "Mordido há anos nos arredores de Tapera. Suspeita que foi um lobisomem e sofre surtos problemáticos em noites de Lua Cheia.",
			"money": 200, "items": ["pocket_knife", "flashlight_tactical", "tent", "food_ration", "water_bottle"],
			"stam": 1.25, "stealth": 0.90, "intim": 0.35, "mute": false, "moon": true, "uv": false, "oni": false, "hook": false,
			"monet": "Vende amostras raras da mata e relatórios de rastreamento no mercado do Fórum UUH.",
			"goal": "Descobrir a verdade sobre a criatura que o atacou entre a mata e a Usina Atlântica.",
			"color": Color(0.32, 0.58, 0.28)
		},
		{
			"id": "mamba_black", "codename": "Mamba_Black", "full_name": "Mamba_Black",
			"origin": "Arredores de Tapera (SP)", "arch": "Punk & Grafiteiro",
			"bio": "Jovem afro, punk e grafiteiro. Mergulhou no Urbex em busca desesperada de Laura, sua amada exploradora desaparecida.",
			"money": 170, "items": ["crowbar", "flashlight_tactical", "mask_disguise"],
			"stam": 1.12, "stealth": 0.85, "intim": 0.25, "mute": false, "moon": false, "uv": true, "oni": false, "hook": false,
			"monet": "Vende mapas clandestinos grafitados e peças saqueadas de armazéns ferroviários.",
			"goal": "Seguir as tags UV deixadas por Laura até descobrir seu paradeiro.",
			"color": Color(0.90, 0.22, 0.65)
		},
		{
			"id": "luiz_nero", "codename": "ArquivoNero", "full_name": "Luiz Nero",
			"origin": "Arredores de Tapera (SP)", "arch": "Investigador Paranormal",
			"bio": "27 anos, influenciado por Arquivo X e Supernatural. Uma fantasma apareceu para ele e deixou uma pista rumo ao coração sombrio de Tapera.",
			"money": 210, "items": ["flashlight_tactical", "flare", "battery_pack"],
			"stam": 1.0, "stealth": 0.95, "intim": 0.1, "mute": false, "moon": false, "uv": true, "oni": false, "hook": false,
			"monet": "Vende gravações EVP e dossiês paranormais verificados no Fórum UUH.",
			"goal": "Seguir o aviso da fantasma até as criptas médias e arquivos da Usina Atlântica.",
			"color": Color(0.22, 0.55, 0.95)
		},
		{
			"id": "lucrecia_vasquez", "codename": "RetratosSombrios", "full_name": "Lucrécia Vasquez",
			"origin": "Arredores de Tapera (SP)", "arch": "Fotógrafa Clandestina",
			"bio": "Autora do blog RETRATOSDEUMMUNDOSOMBRIO. Uma foto tirada ao acaso revelou uma pista sobre algo que julgava perdido para sempre.",
			"money": 230, "items": ["camera_dslr", "flashlight_tactical", "mask_disguise"],
			"stam": 0.95, "stealth": 0.85, "intim": 0.05, "mute": false, "moon": false, "uv": true, "oni": false, "hook": false,
			"monet": "Vende fotografias artísticas de alta raridade no Fórum UUH (+40% em troféus fotográficos).",
			"goal": "Revelar os vestígios ocultos no Casarão e nas instalações submersas da Usina.",
			"color": Color(0.75, 0.25, 0.52)
		},
		{
			"id": "raimundo_silva", "codename": "SombraSilenciosa", "full_name": "Raimundo Silva",
			"origin": "Arredores de Tapera (SP)", "arch": "Explorador Furtivo (Mudo)",
			"bio": "Adolescente mudo que faz Urbex escondido. Comunica-se por gestos, bloco de notas e mensagens no smartphone, passando sem ser ouvido.",
			"money": 130, "items": ["flashlight_tactical", "pocket_knife", "water_bottle"],
			"stam": 1.15, "stealth": 0.55, "intim": 0.0, "mute": true, "moon": false, "uv": false, "oni": false, "hook": false,
			"monet": "Coleta e vende pequenas relíquias e componentes eletrônicos esquecidos em dutos.",
			"goal": "Mapear rotas ocultas do Casarão até a Usina Atlântica sem nunca ser fichado.",
			"color": Color(0.45, 0.72, 0.90)
		},
		{
			"id": "sylvie_lenoir", "codename": "SceptiqueParis", "full_name": "Sylvie Lenoir",
			"origin": "França (Especial 1)", "arch": "Youtuber Cética & Contatos",
			"bio": "Youtuber francesa cética decidida a provar que a Usina Atlântica não passa de boato. Seus contatos jornalísticos intimidam e burlam vigias.",
			"money": 480, "items": ["camera_dslr", "flashlight_tactical", "medkit", "battery_pack"],
			"stam": 1.0, "stealth": 1.0, "intim": 0.75, "mute": false, "moon": false, "uv": false, "oni": false, "hook": false,
			"monet": "Monetiza séries céticas / desmascaramentos no exterior e reportagens especiais.",
			"goal": "Desmascarar (ou comprovar) o Projeto Militar da Usina Atlântica (Z05).",
			"color": Color(0.18, 0.78, 0.85)
		},
		{
			"id": "samir_vasconcelos", "codename": "Samir_Nocturne", "full_name": "Samir Vasconcelos",
			"origin": "Externo (Especial 2)", "arch": "Sobrevivencialista Contratado",
			"bio": "Filho da cientista Clarice com o ex-agente Karim; criado como cobaia do soro mutagênico na Serra do Mar. Contratado no fórum UUH para o cofre subterrâneo — sem saber que a cobaia nr013 é ele.",
			"money": 320, "items": ["pocket_knife", "flashlight_tactical", "tent", "rope", "filter_cartridge", "medkit"],
			"stam": 1.22, "stealth": 0.80, "intim": 0.45, "mute": false, "moon": false, "uv": false, "oni": false, "hook": true,
			"monet": "Recebe pagamentos pesados de contrato anônimo ao entregar itens/códigos do cofre.",
			"goal": "Reunir as chaves e abrir o Cofre Subterrâneo Selado na Usina Atlântica.",
			"color": Color(0.85, 0.65, 0.25)
		},
		{
			"id": "kitsune_999", "codename": "Kitsune_999", "full_name": "Kitsune_999",
			"origin": "Rede Elite UUH (Especial 3)", "arch": "Caçadora de Troféus / Ninja Streetwear",
			"bio": "Usa máscara de raposa (versões Oni/Hannya), tênis silenciosos e gancho de escalada. Obcecada em completar 100% dos Troféus UUH e saquear tesouros.",
			"money": 350, "items": ["climbing_hook", "rope", "mask_disguise", "crowbar", "flashlight_tactical"],
			"stam": 1.20, "stealth": 0.65, "intim": 0.30, "mute": false, "moon": false, "uv": false, "oni": true, "hook": true,
			"monet": "Vende tesouros antigos saqueados e recebe prêmios máximos por Troféus UUH.",
			"goal": "Conquistar 100% da lista oficial de Troféus das Ruínas de Tapera.",
			"color": Color(0.95, 0.20, 0.35)
		}
	]

	for c: Dictionary in chars:
		var prof: CharacterProfile = CharacterProfile.new()
		prof.id = String(c["id"])
		prof.codename = String(c["codename"])
		prof.full_name = String(c["full_name"])
		prof.origin_tag = String(c["origin"])
		prof.archetype = String(c["arch"])
		prof.bio = String(c["bio"])
		prof.model_path = "res://assets/models/characters/%s.fbx" % prof.id
		prof.starting_money = int(c["money"])
		var items_typed: Array[String] = []
		for it: String in c["items"]:
			items_typed.append(it)
		prof.starting_items = items_typed
		prof.stamina_mult = float(c["stam"])
		prof.stealth_mult = float(c["stealth"])
		prof.intimidation_bonus = float(c["intim"])
		prof.is_mute = bool(c["mute"])
		prof.cursed_full_moon = bool(c["moon"])
		prof.uv_vision = bool(c["uv"])
		prof.has_oni_mask = bool(c["oni"])
		prof.has_climbing_hook = bool(c["hook"])
		prof.monetization_focus = String(c["monet"])
		prof.personal_goal = String(c["goal"])
		prof.accent_color = c["color"] as Color
		ResourceSaver.save(prof, "res://data/characters/%s.tres" % prof.id)


func _gen_items() -> void:
	var items: Array[Array] = [
		["camera_dslr", "Câmera Fotográfica DSLR", "equipment", 180, 90, "Registra fotos de troféus e dispara flash tático."],
		["flashlight_tactical", "Lanterna Tática", "equipment", 70, 35, "Ilumina a neblina e zonas subterrâneas."],
		["pocket_knife", "Canivete / Facão", "equipment", 85, 40, "Corte de cordas, defesa curta e bushcraft."],
		["crowbar", "Pé-de-Cabra", "equipment", 110, 55, "Força portas emperradas e caixotes ferroviários."],
		["climbing_hook", "Gancho de Escalada", "equipment", 220, 110, "Permite atalhos verticais em pontes, poços e muros."],
		["rope", "Corda Reforçada (15m)", "equipment", 95, 45, "Descida segura em galerias e poços profundos."],
		["tent", "Barraca Tática", "equipment", 260, 120, "Permite acampar na mata para recuperar forças (risco noturno)."],
		["mask_disguise", "Máscara de Disfarce & Filtro", "equipment", 140, 60, "Dificulta identificação por vigias e filtra gás tóxico."],
		["filter_cartridge", "Filtro Respiratório Extra", "supply", 45, 20, "Recarrega 90s de proteção contra mofo e gás."],
		["battery_pack", "Bateria / Pilhas", "supply", 30, 12, "Recarrega +50% da lanterna."],
		["medkit", "Kit Médico / Curativo", "supply", 55, 25, "Restaura +50 HP e estanca sangramento."],
		["food_ration", "Ração / Lanche", "supply", 25, 10, "Restaura +45 de Fome."],
		["water_bottle", "Água Mineral (1L)", "supply", 18, 8, "Restaura +50 de Sede e ajuda a apagar pequenos focos de fogo."],
		["flare", "Sinalizador Vermelho", "supply", 60, 25, "Afugenta Chupa-Cabras e animais na escuridão."],
	]
	for row: Array in items:
		var it: ItemData = ItemData.new()
		it.id = String(row[0])
		it.display_name = String(row[1])
		it.category = String(row[2])
		it.price = int(row[3])
		it.sell_value = int(row[4])
		it.description = String(row[5])
		it.stackable = (it.category == "supply")
		ResourceSaver.save(it, "res://data/items/%s.tres" % it.id)


func _gen_forum_and_trophies() -> void:
	var posts: Array[Dictionary] = [
		{
			"id": "post_001", "author_id": "clara_lopez", "author_name": "DarkCityBR (Clara)",
			"title": "Alguém confirmou a cripta colonial abaixo das galerias?",
			"body": "Pessoal do UUH, estou em Vila Nova. Dizem que os túneis da Estação cruzam uma galeria fluvial até uma cripta anterior à ferrovia.",
			"unlock_clue_id": "clue_catacomb_entry", "is_contract": false
		},
		{
			"id": "post_002", "author_id": "mamba_black", "author_name": "Mamba_Black",
			"title": "Aviso: Nível de vigilância na Estação e Casa de Máquinas",
			"body": "Nas plataformas só dão advertência no começo, mas se pegar 3 multas de mil sobe pra 10 mil e prisão! Na Casa de Máquinas já metem multa de R$ 2.500 direto. Usem máscara!",
			"unlock_clue_id": "clue_prohibition_rules", "is_contract": false
		},
		{
			"id": "post_003", "author_id": "samir_vasconcelos", "author_name": "Samir_Nocturne",
			"title": "[CONTRATO] Documentos da Usina Atlântica & Casarão",
			"body": "Compro registros antigos dos anos 70 e chaves de cofre encontradas no Casarão do Morro Velho ou na Usina Atlântica.",
			"unlock_clue_id": "", "is_contract": true, "contract_item_id": "relic_usina_dossier", "contract_reward": 650
		},
		{
			"id": "post_004", "author_id": "sylvie_lenoir", "author_name": "SceptiqueParis (Sylvie)",
			"title": "Usina Atlântica é apenas hidrelétrica falida dos anos 70",
			"body": "Estou indo até Tapera checar esses boatos de 'laboratório militar'. Se alguém tiver o código do portão da Casa de Máquinas, pago pela dica.",
			"unlock_clue_id": "", "is_contract": false
		}
	]
	var f_posts: FileAccess = FileAccess.open("res://data/forum/initial_posts.json", FileAccess.WRITE)
	f_posts.store_string(JSON.stringify(posts, "\t"))
	f_posts.close()

	var trophies: Array[Dictionary] = [
		{"id": "trophy_morro_velho_night", "title": "A Noite no Casarão do Morro Velho", "zone": "Z02_CasaraoMorroVelho", "reward": 450, "desc": "Sobreviveu à noite e fotografou o quadro escondido, o esqueleto e a faca dos anos 70."},
		{"id": "trophy_estacao_locomotiva", "title": "Fantasma nos Trilhos de Tapera", "zone": "Z03_EstacaoFerroviaria", "reward": 600, "desc": "Inspecionou a locomotiva abandonada e os manifestos lacrados sem ser preso."},
		{"id": "trophy_catacumba_vampiro", "title": "O Sangue da Colonização", "zone": "Z04_Catacumbas", "reward": 1200, "desc": "Alcançou e fotografou a Cripta do Vampiro Colonial no fundo das Catacumbas."},
		{"id": "trophy_usina_serra_negra", "title": "Arquivos da Usina Atlântica", "zone": "Z05_UsinaAtlantica", "reward": 2000, "desc": "Acessou os computadores antigos e revelou os segredos do subsolo militar."}
	]
	var f_troph: FileAccess = FileAccess.open("res://data/lore/trophies.json", FileAccess.WRITE)
	f_troph.store_string(JSON.stringify(trophies, "\t"))
	f_troph.close()
```

Execute e remova o gerador temporário:
```powershell
godot --headless -s res://tools/gen_uuh_data.gd
Remove-Item tools/gen_uuh_data.gd
```

> **Checkpoint `03.1`:** Confirme os 9 `.tres` em `data/characters/`, 14 `.tres` em `data/items/` e 2 JSONs. Marque `03.1` como `[x]` em `STATUS.MD`.

---

## 2. SUB-TAREFA `03.2` — `TimeCycleManager`, `SaveSystem` & `ZoneRouter`

### Passo 2.1: Criar `res://scenes/autoloads/TimeCycleManager.gd`
Controla turno (`Dia`, `Entardecer`, `Noite`, `Madrugada`), hora do dia (`0..23`), dias decorridos e **Fases da Lua** (incluindo **Lua Cheia** para o arco de *Dimitri Guerra* e caça lupina!):

```gdscript
extends Node
## Controla Ciclo Dia/Noite, Horas (ex: prisão de 2h) e Fases da Lua (Lua Cheia).

enum Period { DIA, ENTARDECER, NOITE, MADRUGADA }

const PERIOD_NAMES: Array[String] = ["Dia", "Entardecer", "Noite", "Madrugada"]
const MOON_PHASES: Array[String] = ["Lua Nova", "Quarto Crescente", "Lua Cheia", "Quarto Minguante"]

var current_period: int = Period.NOITE
var current_hour: int = 21
var day_count: int = 1
var force_full_moon: bool = false


func get_period_name() -> String:
	return PERIOD_NAMES[clampi(current_period, 0, PERIOD_NAMES.size() - 1)]


func get_moon_phase_name() -> String:
	if force_full_moon:
		return "Lua Cheia"
	return MOON_PHASES[(day_count - 1) % MOON_PHASES.size()]


func is_full_moon() -> bool:
	return force_full_moon or (((day_count - 1) % MOON_PHASES.size()) == 2)


func is_night_or_late() -> bool:
	return current_period == Period.NOITE or current_period == Period.MADRUGADA


func is_dimitri_cursed_active(character_id: String) -> bool:
	return character_id == "dimitri_guerra" and is_full_moon() and is_night_or_late()


func advance_period() -> void:
	current_period = (current_period + 1) % 4
	match current_period:
		Period.DIA:
			day_count += 1
			current_hour = 9
		Period.ENTARDECER:
			current_hour = 17
		Period.NOITE:
			current_hour = 21
		Period.MADRUGADA:
			current_hour = 2
	_emit_update()


func advance_hours(hours: int) -> void:
	var total: int = current_hour + hours
	while total >= 24:
		total -= 24
		day_count += 1
	current_hour = total
	if current_hour >= 6 and current_hour < 16:
		current_period = Period.DIA
	elif current_hour >= 16 and current_hour < 19:
		current_period = Period.ENTARDECER
	elif current_hour >= 19 or current_hour < 1:
		current_period = Period.NOITE
	else:
		current_period = Period.MADRUGADA
	_emit_update()


func _emit_update() -> void:
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"period_changed"):
		eb.emit_signal(&"period_changed", get_period_name(), is_full_moon())
```

### Passo 2.2: Criar `res://scenes/autoloads/SaveSystem.gd`
```gdscript
extends Node
## Persistência centralizada do progresso UUH, inventário, finanças, pistas, troféus e Fórum.

const SAVE_FILE: String = "user://uuh_tapera_save.json"

var active_character_id: String = "clara_lopez"
var money: int = 240
var rented_lodging_tier: int = 0 # 0=Sem quarto, 1=Quarto simples, 2=Suíte segura com PC
var inventory: Dictionary = {}
var unlocked_clues: Array[String] = []
var unlocked_trophies: Array[String] = []
var forum_posts: Array[Dictionary] = []
var social_dispositions: Dictionary = {}
var world_flags: Dictionary = {}
var current_zone_path: String = "res://scenes/world/hub/Z01_CidadeTapera.tscn"


func _ready() -> void:
	_load_initial_forum_posts()


func reset_state() -> void:
	active_character_id = "clara_lopez"
	money = 240
	rented_lodging_tier = 0
	inventory.clear()
	unlocked_clues.clear()
	unlocked_trophies.clear()
	social_dispositions.clear()
	world_flags.clear()
	_load_initial_forum_posts()
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ps != null and ps.has_method(&"reset_records"):
		ps.call(&"reset_records")


func start_new_game(profile: CharacterProfile) -> void:
	reset_state()
	if profile == null:
		return
	active_character_id = profile.id
	money = profile.starting_money
	for item_id: String in profile.starting_items:
		add_item(item_id, 1)


func get_active_profile() -> CharacterProfile:
	var p: String = "res://data/characters/%s.tres" % active_character_id
	if ResourceLoader.exists(p):
		return load(p) as CharacterProfile
	return null


func add_money(amount: int) -> void:
	money = maxi(0, money + amount)


func spend_money(amount: int) -> bool:
	if money < amount:
		return false
	money -= amount
	return true


func add_item(item_id: String, qty: int = 1) -> void:
	inventory[item_id] = int(inventory.get(item_id, 0)) + qty


func consume_item(item_id: String, qty: int = 1) -> bool:
	var curr: int = int(inventory.get(item_id, 0))
	if curr < qty:
		return false
	curr -= qty
	if curr <= 0:
		inventory.erase(item_id)
	else:
		inventory[item_id] = curr
	return true


func has_item(item_id: String) -> bool:
	return int(inventory.get(item_id, 0)) > 0


func unlock_clue(clue_id: String) -> void:
	if clue_id == "" or unlocked_clues.has(clue_id):
		return
	unlocked_clues.append(clue_id)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"clue_unlocked"):
		eb.emit_signal(&"clue_unlocked", clue_id)


func unlock_trophy(trophy_id: String, base_reward: int = 300) -> bool:
	if trophy_id == "" or unlocked_trophies.has(trophy_id):
		return false
	unlocked_trophies.append(trophy_id)
	var bonus: float = 1.4 if active_character_id == "lucrecia_vasquez" else (1.35 if active_character_id == "clara_lopez" else (1.5 if active_character_id == "kitsune_999" else 1.0))
	var final_reward: int = int(round(float(base_reward) * bonus))
	add_money(final_reward)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"trophy_unlocked"):
		eb.emit_signal(&"trophy_unlocked", trophy_id)
	return true


func add_forum_post(author_name: String, title: String, body: String, clue_id: String = "") -> void:
	var post: Dictionary = {
		"id": "post_%d" % (forum_posts.size() + 1),
		"author_id": active_character_id,
		"author_name": author_name,
		"title": title,
		"body": body,
		"unlock_clue_id": clue_id,
		"is_contract": false
	}
	forum_posts.push_front(post)
	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"forum_post_added"):
		eb.emit_signal(&"forum_post_added", String(post["id"]))


func _load_initial_forum_posts() -> void:
	forum_posts.clear()
	var path: String = "res://data/forum/initial_posts.json"
	if not FileAccess.file_exists(path):
		return
	var f: FileAccess = FileAccess.open(path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if parsed is Array:
		for item: Variant in (parsed as Array):
			if item is Dictionary:
				forum_posts.append(item as Dictionary)


func save_game(custom_path: String = SAVE_FILE) -> Error:
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	var payload: Dictionary = {
		"active_character_id": active_character_id,
		"money": money,
		"rented_lodging_tier": rented_lodging_tier,
		"inventory": inventory,
		"unlocked_clues": unlocked_clues,
		"unlocked_trophies": unlocked_trophies,
		"forum_posts": forum_posts,
		"social_dispositions": social_dispositions,
		"world_flags": world_flags,
		"current_zone_path": current_zone_path,
		"time_day": int(tcm.get("day_count")) if tcm != null else 1,
		"time_period": int(tcm.get("current_period")) if tcm != null else 2,
		"time_hour": int(tcm.get("current_hour")) if tcm != null else 21,
		"prohibition": ps.call(&"export_dict") if (ps != null and ps.has_method(&"export_dict")) else {},
	}
	var file: FileAccess = FileAccess.open(custom_path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify(payload, "\t"))
	file.close()
	return OK


func load_game(custom_path: String = SAVE_FILE) -> bool:
	if not FileAccess.file_exists(custom_path):
		return false
	var file: FileAccess = FileAccess.open(custom_path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not (parsed is Dictionary):
		return false
	var d: Dictionary = parsed as Dictionary
	active_character_id = String(d.get("active_character_id", "clara_lopez"))
	money = int(d.get("money", 240))
	rented_lodging_tier = int(d.get("rented_lodging_tier", 0))
	inventory = (d.get("inventory", {}) as Dictionary).duplicate()

	unlocked_clues.clear()
	for c: Variant in (d.get("unlocked_clues", []) as Array):
		unlocked_clues.append(String(c))
	unlocked_trophies.clear()
	for t: Variant in (d.get("unlocked_trophies", []) as Array):
		unlocked_trophies.append(String(t))

	forum_posts.clear()
	for fp: Variant in (d.get("forum_posts", []) as Array):
		if fp is Dictionary:
			forum_posts.append(fp as Dictionary)

	social_dispositions = (d.get("social_dispositions", {}) as Dictionary).duplicate()
	world_flags = (d.get("world_flags", {}) as Dictionary).duplicate()
	current_zone_path = String(d.get("current_zone_path", current_zone_path))

	var tcm: Node = get_node_or_null("/root/TimeCycleManager")
	if tcm != null:
		tcm.set("day_count", int(d.get("time_day", 1)))
		tcm.set("current_period", int(d.get("time_period", 2)))
		tcm.set("current_hour", int(d.get("time_hour", 21)))
	var ps: Node = get_node_or_null("/root/ProhibitionSystem")
	if ps != null and ps.has_method(&"import_dict"):
		ps.call(&"import_dict", d.get("prohibition", {}))
	return true
```

### Passo 2.3: Criar `res://scenes/autoloads/ZoneRouter.gd`
```gdscript
extends Node
## Roteador de zonas preservando estado fisiológico e tag de spawn entre cenas.

var pending_spawn_tag: String = "DefaultSpawn"
var _cached_player_stats: Dictionary = {}


func capture_player_state(player: Player) -> void:
	if player == null:
		return
	_cached_player_stats = {
		"health": player.health,
		"stamina": player.stamina,
		"hunger": player.hunger,
		"thirst": player.thirst,
		"is_bleeding": player.is_bleeding,
		"has_mask_equipped": player.has_mask_equipped,
		"mask_filter_seconds": player.mask_filter_seconds,
		"flashlight_battery": player.flashlight_battery,
	}


func apply_cached_state_to_player(player: Player) -> void:
	if player == null:
		return
	var save_sys: Node = get_node_or_null("/root/SaveSystem")
	if save_sys != null and save_sys.has_method(&"get_active_profile"):
		var prof: CharacterProfile = save_sys.call(&"get_active_profile") as CharacterProfile
		if prof != null:
			player.swap_character_model(prof.model_path, prof.id)
			player.max_stamina = 100.0 * prof.stamina_mult
			player.stealth_bonus = prof.stealth_mult
			player.is_mute_character = prof.is_mute
			if prof.has_oni_mask:
				player.has_mask_equipped = true

	if _cached_player_stats.is_empty():
		return
	player.health = float(_cached_player_stats.get("health", player.max_health))
	player.stamina = float(_cached_player_stats.get("stamina", player.max_stamina))
	player.hunger = float(_cached_player_stats.get("hunger", 100.0))
	player.thirst = float(_cached_player_stats.get("thirst", 100.0))
	player.is_bleeding = bool(_cached_player_stats.get("is_bleeding", false))
	player.has_mask_equipped = bool(_cached_player_stats.get("has_mask_equipped", player.has_mask_equipped))
	player.mask_filter_seconds = float(_cached_player_stats.get("mask_filter_seconds", 90.0))
	player.flashlight_battery = float(_cached_player_stats.get("flashlight_battery", 100.0))


func change_zone(scene_path: String, spawn_tag: String = "DefaultSpawn") -> void:
	pending_spawn_tag = spawn_tag
	var current_player: Player = get_tree().get_first_node_in_group(&"player") as Player
	if current_player != null:
		capture_player_state(current_player)
	var save_sys: Node = get_node_or_null("/root/SaveSystem")
	if save_sys != null:
		save_sys.set("current_zone_path", scene_path)
	get_tree().change_scene_to_file(scene_path)
```

> **Checkpoint `03.2`:** Marque `03.2` como `[x]` em `STATUS.MD`.

---

## 3. SUB-TAREFA `03.3` — `ProhibitionSystem` (NÍVEIS 1–9) & `ForumSmartphoneUI`

### Passo 3.1: Criar `res://scenes/autoloads/ProhibitionSystem.gd`
Implementa fielmente a Escala de Proibição 1–9 e proteção de máscara:

```gdscript
extends Node
## Escala de Proibição (Níveis 1 a 9): advertências, multas R$1k / R$10k / R$2.5k, prisão e máscaras.

var level1_warnings: int = 0
var level1_fines_1000: int = 0
var level1_fines_10000: int = 0
var criminal_record_count: int = 0
var masked_unidentified_strikes: int = 0


func reset_records() -> void:
	level1_warnings = 0
	level1_fines_1000 = 0
	level1_fines_10000 = 0
	criminal_record_count = 0
	masked_unidentified_strikes = 0


func register_detection(zone_id: String, prohibition_level: int, is_masked: bool, intimidation_bonus: float = 0.0) -> Dictionary:
	var result: Dictionary = {
		"outcome": "warning",
		"fine": 0,
		"arrested": false,
		"arrest_hours": 0,
		"identified": true,
		"message": ""
	}

	# Sylvie / Intimidação alta nos níveis 1-3 pode burlar abordagem
	if prohibition_level <= 3 and intimidation_bonus >= 0.70:
		result["outcome"] = "bypassed"
		result["identified"] = false
		result["message"] = "Você exibiu credenciais/contatos de imprensa e convenceu o vigia a recuar!"
		return result

	# Máscara impede identificação facial na primeira exposição por ronda
	if is_masked and masked_unidentified_strikes < 1:
		masked_unidentified_strikes += 1
		result["outcome"] = "masked_evasion"
		result["identified"] = false
		result["message"] = "Vigia expulsou você, mas a máscara impediu sua identificação na ficha criminal!"
		return result
	masked_unidentified_strikes = 0

	var save_sys: Node = get_node_or_null("/root/SaveSystem")
	var tcm: Node = get_node_or_null("/root/TimeCycleManager")

	if prohibition_level <= 1:
		if level1_warnings < 2:
			level1_warnings += 1
			result["outcome"] = "warning"
			result["message"] = "Área Proibida Nível 1 (%s): Advertência %d/2. Próxima será multada." % [zone_id, level1_warnings]
		elif level1_fines_1000 < 3:
			level1_fines_1000 += 1
			result["outcome"] = "fine"
			result["fine"] = 1000
			result["message"] = "Multa Nível 1 (%d/3): R$ 1.000,00 por reincidência." % level1_fines_1000
		elif level1_fines_10000 < 3:
			level1_fines_10000 += 1
			result["outcome"] = "fine_heavy"
			result["fine"] = 10000
			result["message"] = "Multa Grave Nível 1 (%d/3): R$ 10.000,00!" % level1_fines_10000
		else:
			criminal_record_count += 1
			result["outcome"] = "arrest"
			result["arrested"] = true
			result["arrest_hours"] = 2
			result["message"] = "PRESO POR 2 HORAS E FICHADO! Excesso de reincidências em área proibida."
	elif prohibition_level == 2:
		result["outcome"] = "fine"
		result["fine"] = 2500
		result["message"] = "Área Proibida Nível 2 (%s): Expulso com multa imediata de R$ 2.500,00!" % zone_id
	elif prohibition_level < 9:
		var fine_val: int = 2500 + (prohibition_level - 2) * 1500
		result["outcome"] = "fine_heavy"
		result["fine"] = fine_val
		result["message"] = "Área Restrita Nível %d: Multa de R$ %d,00 e escolta pela Guarda!" % [prohibition_level, fine_val]
	else:
		# Nível 9: Usina Atlântica / Exército
		criminal_record_count += 1
		result["outcome"] = "military_arrest"
		result["fine"] = 25000
		result["arrested"] = true
		result["arrest_hours"] = 4
		result["message"] = "NÍVEL 9 (ZONA MILITAR): Capturado pela segurança da Usina Atlântica! Multa de R$ 25.000,00 e detenção de 4 horas."

	var fine_amount: int = int(result["fine"])
	if fine_amount > 0 and save_sys != null:
		save_sys.call(&"add_money", -fine_amount) # Debita até zerar
	if bool(result["arrested"]) and tcm != null and tcm.has_method(&"advance_hours"):
		tcm.call(&"advance_hours", int(result["arrest_hours"]))

	var eb: Node = get_node_or_null("/root/EventBus")
	if eb != null and eb.has_signal(&"infraction_recorded"):
		eb.emit_signal(&"infraction_recorded", zone_id, prohibition_level, fine_amount, bool(result["arrested"]))
	return result


func export_dict() -> Dictionary:
	return {
		"w": level1_warnings,
		"f1k": level1_fines_1000,
		"f10k": level1_fines_10000,
		"crim": criminal_record_count,
	}


func import_dict(d: Dictionary) -> void:
	level1_warnings = int(d.get("w", 0))
	level1_fines_1000 = int(d.get("f1k", 0))
	level1_fines_10000 = int(d.get("f10k", 0))
	criminal_record_count = int(d.get("crim", 0))
```

### Passo 3.2: Registrar Autoloads da Sprint 03 (`tools/register_autoloads_s03.gd`)
```gdscript
extends SceneTree

func _initialize() -> void:
	ProjectSettings.set_setting("autoload/TimeCycleManager", "*res://scenes/autoloads/TimeCycleManager.gd")
	ProjectSettings.set_setting("autoload/SaveSystem", "*res://scenes/autoloads/SaveSystem.gd")
	ProjectSettings.set_setting("autoload/ZoneRouter", "*res://scenes/autoloads/ZoneRouter.gd")
	ProjectSettings.set_setting("autoload/ProhibitionSystem", "*res://scenes/autoloads/ProhibitionSystem.gd")
	var err: Error = ProjectSettings.save()
	print("[AUTOLOADS S03] ", error_string(err))
	quit(0 if err == OK else 1)
```
```powershell
godot --headless -s res://tools/register_autoloads_s03.gd
Remove-Item tools/register_autoloads_s03.gd
```

### Passo 3.3: Criar `res://scenes/ui/ForumSmartphoneUI.gd` & `.tscn`
Interface do Smartphone / Computador acessando o **Site UUH (Urbex Underground Hunters)** para ler postagens, vender itens/relíquias e postar troféus monetizando a expedição:

```gdscript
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
```

`res://scenes/ui/ForumSmartphoneUI.tscn`:
```ini
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://scenes/ui/ForumSmartphoneUI.gd" id="1_forum"]

[node name="ForumSmartphoneUI" type="CanvasLayer"]
layer = 10
script = ExtResource("1_forum")

[node name="PhoneFrame" type="PanelContainer" parent="."]
anchors_preset = 8
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -360.0
offset_top = -250.0
offset_right = 360.0
offset_bottom = 250.0

[node name="VBox" type="VBoxContainer" parent="PhoneFrame"]
layout_mode = 2

[node name="HeaderLabel" type="Label" parent="PhoneFrame/VBox"]
layout_mode = 2
text = "UUH.NET"

[node name="TabContainer" type="TabContainer" parent="PhoneFrame/VBox"]
layout_mode = 2
size_flags_vertical = 3

[node name="Forum" type="VBoxContainer" parent="PhoneFrame/VBox/TabContainer"]
layout_mode = 2

[node name="FeedText" type="RichTextLabel" parent="PhoneFrame/VBox/TabContainer/Forum"]
layout_mode = 2
size_flags_vertical = 3
bbcode_enabled = true

[node name="PostUpdateBtn" type="Button" parent="PhoneFrame/VBox/TabContainer/Forum"]
layout_mode = 2
text = "Postar Relato de Campo (+R$ 40)"

[node name="Trofeus" type="VBoxContainer" parent="PhoneFrame/VBox/TabContainer"]
visible = false
layout_mode = 2

[node name="TrophiesText" type="RichTextLabel" parent="PhoneFrame/VBox/TabContainer/Trofeus"]
layout_mode = 2
size_flags_vertical = 3
bbcode_enabled = true

[node name="Mercado" type="ScrollContainer" parent="PhoneFrame/VBox/TabContainer"]
visible = false
layout_mode = 2

[node name="MarketBox" type="VBoxContainer" parent="PhoneFrame/VBox/TabContainer/Mercado"]
layout_mode = 2
size_flags_horizontal = 3

[node name="Dossie" type="VBoxContainer" parent="PhoneFrame/VBox/TabContainer"]
visible = false
layout_mode = 2

[node name="StatusText" type="RichTextLabel" parent="PhoneFrame/VBox/TabContainer/Dossie"]
layout_mode = 2
size_flags_vertical = 3
bbcode_enabled = true

[node name="CloseBtn" type="Button" parent="PhoneFrame/VBox"]
layout_mode = 2
text = "Guardar Smartphone [TAB]"
```

> **Checkpoint `03.3`:** Marque `03.3` como `[x]` em `STATUS.MD`.

---

## 4. SUB-TAREFA `03.4` — `CharacterSelectUI` 3D (9 PERSONAGENS), PORTÃO A & PORTÃO B

### Passo 4.1: Criar `res://scenes/ui/CharacterSelectUI.gd` & `.tscn`
Exibe os **9 personagens oficiais** em grade estilo seleção com **Preview 3D Cartoon Noir girando em tempo real** (`SubViewport`):

```gdscript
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
```

`res://scenes/ui/CharacterSelectUI.tscn`:
```ini
[gd_scene load_steps=3 format=3]

[ext_resource type="Script" path="res://scenes/ui/CharacterSelectUI.gd" id="1_charsel"]

[sub_resource type="Environment" id="Environment_preview"]
background_mode = 1
background_color = Color(0.03, 0.04, 0.07, 1)
ambient_light_source = 2
ambient_light_color = Color(0.25, 0.35, 0.48, 1)
ambient_light_energy = 0.65

[node name="CharacterSelectUI" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
grow_horizontal = 2
grow_vertical = 2
script = ExtResource("1_charsel")

[node name="Background" type="ColorRect" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
color = Color(0.02, 0.03, 0.05, 1)

[node name="MainHBox" type="HBoxContainer" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
offset_left = 24.0
offset_top = 24.0
offset_right = -24.0
offset_bottom = -24.0
theme_override_constants/separation = 24

[node name="LeftPanel" type="VBoxContainer" parent="MainHBox"]
layout_mode = 2
size_flags_horizontal = 3

[node name="Title" type="Label" parent="MainHBox/LeftPanel"]
layout_mode = 2
text = "URBEX UNDERGROUND HUNTERS — ESCOLHA SEU EXPLORADOR (9)"

[node name="RosterGrid" type="GridContainer" parent="MainHBox/LeftPanel"]
layout_mode = 2
size_flags_vertical = 3
columns = 3

[node name="RightPanel" type="VBoxContainer" parent="MainHBox"]
layout_mode = 2
size_flags_horizontal = 3

[node name="PreviewBox" type="PanelContainer" parent="MainHBox/RightPanel"]
custom_minimum_size = Vector2(0, 290)
layout_mode = 2

[node name="SubViewportContainer" type="SubViewportContainer" parent="MainHBox/RightPanel/PreviewBox"]
layout_mode = 2
stretch = true

[node name="SubViewport" type="SubViewport" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer"]
own_world_3d = true
handle_input_locally = false
size = Vector2i(520, 280)
render_target_update_mode = 4

[node name="PreviewStage" type="Node3D" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport"]

[node name="WorldEnvironment" type="WorldEnvironment" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport/PreviewStage"]
environment = SubResource("Environment_preview")

[node name="KeyLight" type="DirectionalLight3D" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport/PreviewStage"]
transform = Transform3D(0.866, -0.25, 0.433, 0, 0.866, 0.5, -0.5, -0.433, 0.75, 2, 3, 2)
light_energy = 1.4

[node name="PreviewCam" type="Camera3D" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport/PreviewStage"]
transform = Transform3D(1, 0, 0, 0, 0.985, 0.174, 0, -0.174, 0.985, 0, 1.35, 2.75)

[node name="ModelHolder" type="Node3D" parent="MainHBox/RightPanel/PreviewBox/SubViewportContainer/SubViewport/PreviewStage"]

[node name="InfoText" type="RichTextLabel" parent="MainHBox/RightPanel"]
layout_mode = 2
size_flags_vertical = 3
bbcode_enabled = true

[node name="StartBtn" type="Button" parent="MainHBox/RightPanel"]
custom_minimum_size = Vector2(0, 48)
layout_mode = 2
text = "Iniciar Expedição em Tapera"
```

### Passo 4.2: Suporte `--mode=ui` em `tests/visual_audit.gd` & Teste Portão A (`test_sprint03_uuh_core.gd`)
Em `res://tests/visual_audit.gd`, adicione `var _mode: String = "world"` lendo `--mode=` nos argumentos de `_init()` e, quando `_mode == "ui"`, valide que o nó raiz é `Control` com nós visíveis e `FPS >= 45` sem exigir `Player` nem caminhada!

Crie `res://tests/integration/test_sprint03_uuh_core.gd`:
```gdscript
extends GutTest
## Portão A — Sprint 03: Valida os 9 perfis UUH, Lua Cheia (Dimitri), Mudez (Raimundo), Proibição 1-9, Fórum e Save.

func before_each() -> void:
	SaveSystem.reset_state()
	TimeCycleManager.day_count = 1
	TimeCycleManager.current_period = TimeCycleManager.Period.NOITE
	TimeCycleManager.force_full_moon = false


func test_all_9_official_uuh_profiles_load_and_have_unique_rules() -> void:
	var ui_ps: PackedScene = load("res://scenes/ui/CharacterSelectUI.tscn") as PackedScene
	var ui: CharacterSelectUI = ui_ps.instantiate() as CharacterSelectUI
	add_child_autofree(ui)
	await get_tree().process_frame
	assert_eq(ui.get_loaded_profile_count(), 9, "Devem carregar todos os 9 personagens UUH")

	var dimitri: CharacterProfile = load("res://data/characters/dimitri_guerra.tres") as CharacterProfile
	assert_true(dimitri.cursed_full_moon)
	TimeCycleManager.force_full_moon = true
	assert_true(TimeCycleManager.is_dimitri_cursed_active(dimitri.id), "Dimitri deve ativar maldição na Lua Cheia noturna")

	var raimundo: CharacterProfile = load("res://data/characters/raimundo_silva.tres") as CharacterProfile
	assert_true(raimundo.is_mute)
	assert_lt(raimundo.stealth_mult, 0.7, "Raimundo deve ter furtividade superior")

	var kitsune: CharacterProfile = load("res://data/characters/kitsune_999.tres") as CharacterProfile
	assert_true(kitsune.has_oni_mask)
	assert_true(kitsune.has_climbing_hook)


func test_prohibition_scale_1_to_9_and_mask_evasion() -> void:
	SaveSystem.add_money(50000)
	# Máscara bloqueia 1a identificação
	var masked_res: Dictionary = ProhibitionSystem.register_detection("Z03_Plataformas", 1, true)
	assert_false(bool(masked_res["identified"]), "Máscara deve impedir identificação inicial")

	# Nível 1: 2 advertências -> 3x R$1.000 -> 3x R$10.000 -> Prisão 2h + Ficha
	assert_eq(ProhibitionSystem.register_detection("Z03_Plat", 1, false)["outcome"], "warning")
	assert_eq(ProhibitionSystem.register_detection("Z03_Plat", 1, false)["outcome"], "warning")
	for _i: int in range(3):
		var f1: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
		assert_eq(int(f1["fine"]), 1000)
	for _j: int in range(3):
		var f10: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
		assert_eq(int(f10["fine"]), 10000)
	var arrest: Dictionary = ProhibitionSystem.register_detection("Z03_Plat", 1, false)
	assert_true(bool(arrest["arrested"]))
	assert_eq(int(arrest["arrest_hours"]), 2)
	assert_eq(ProhibitionSystem.criminal_record_count, 1)

	# Nível 2: Multa imediata R$ 2.500
	var lvl2: Dictionary = ProhibitionSystem.register_detection("Z03_CasaMaq1", 2, false)
	assert_eq(int(lvl2["fine"]), 2500)

	# Nível 9 (Usina Atlântica): Zona Militar
	var lvl9: Dictionary = ProhibitionSystem.register_detection("Z05_Usina", 9, false)
	assert_true(bool(lvl9["arrested"]))
	assert_eq(int(lvl9["fine"]), 25000)


func test_forum_monetization_and_save_roundtrip() -> void:
	var clara: CharacterProfile = load("res://data/characters/clara_lopez.tres") as CharacterProfile
	SaveSystem.start_new_game(clara)
	var start_money: int = SaveSystem.money

	SaveSystem.add_item("camera_dslr", 1)
	var phone_ps: PackedScene = load("res://scenes/ui/ForumSmartphoneUI.tscn") as PackedScene
	var phone: ForumSmartphoneUI = phone_ps.instantiate() as ForumSmartphoneUI
	add_child_autofree(phone)
	await get_tree().process_frame

	assert_true(phone.sell_item_to_forum("camera_dslr", 90))
	assert_eq(SaveSystem.money, start_money + 90)
	assert_true(SaveSystem.unlock_trophy("trophy_morro_velho_night", 450))
	assert_gt(SaveSystem.money, start_money + 450, "Clara deve receber bônus de monetização em troféu")

	var tmp_save: String = "user://test_uuh_save.json"
	assert_eq(SaveSystem.save_game(tmp_save), OK)
	SaveSystem.reset_state()
	assert_true(SaveSystem.load_game(tmp_save))
	assert_eq(SaveSystem.active_character_id, "clara_lopez")
	assert_true(SaveSystem.unlocked_trophies.has("trophy_morro_velho_night"))
```

### Passo 4.3: Executar Portão A + Portão B + Commit & Push
1. **Portão A (GUT):**
   ```powershell
   godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
   ```
2. **Portão B (`CharacterSelectUI.tscn` em janela gráfica):**
   ```powershell
   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/ui/CharacterSelectUI.tscn --mode=ui
   ```
   *(Confirme o screenshot `temp_assets/audit_01_inicial.png` mostrando os 9 botões do elenco UUH + o modelo 3D Cartoon Noir da Clara Lopez rodando no preview!)*
3. **Atualize `STATUS.MD`:** Marque `03.4` como `[x]`, avance para `Sprint 04 — 04.1`.
4. **Commit & Push:**
   ```powershell
   git status
   git add .
   git commit -m "feat(sprint-03): 9 perfis UUH, Forum Smartphone, Proibicao 1-9, Lua Cheia e Selecao 3D"
   git tag -a "v1.03.0" -m "Sprint 03 validada (Portao A + Portao B)"
   git -c http.sslBackend=openssl push origin main --tags
   ```
5. **PARE AQUI** e reporte ao Mestre Éder com o screenshot da tela de seleção dos 9 personagens!

---

## ADENDO LOTE C — RANKS/TRIO, MATRIZ 32, MÁSCARAS, HUMOR NO SAVE, FÓRUM/GPS E TRAVAS (`C03.x`)

> Aplicar **depois** de `03.4` (núcleo validado), sem renumerar `03.1–03.4`. Fontes canônicas: `GDD.MD` §3.3–§3.5, §4.4–§4.5, §6.1, §7 (troféus) e `TRILHAS.MD`. Os acréscimos são cirúrgicos sobre os scripts já definidos neste sprint.

### `C03.1` — Campos novos nos Resources (acréscimo, sem quebrar os `.tres` atuais)
Em `CharacterProfile.gd`, adicionar após `monetization_focus`:
```gdscript
@export_group("Lote C — Matriz 32, Mascaras e Amuleto")
@export var ability_ids: Array[String] = [] ## GDD 3.4 (7-9 normais, 24 especiais)
@export var aligned_special_masks: Array[String] = [] ## GDD 4.4 (ids de mascara especial alinhada)
@export var amulet_id: String = "" ## objeto de apego pessoal (GDD 4.5)
@export var is_special: bool = false ## true p/ Sylvie, Samir e Kitsune_999
@export var unlock_item_id: String = "" ## mascara_raposa | item_franca_sylvie | item_bushcraft_samir
```
Em `ItemData.gd`, adicionar após `category` (sem trocar as categorias existentes):
```gdscript
@export var mask_kind: String = "none" # none | common | special_animal
@export var aligned_character_ids: Array[String] = [] ## bonus psicologico so p/ estes ids (GDD 4.4)
@export var mood_effect: String = "" ## ex.: "focado", "acalma_nervosismo" (itens de humor, GDD 4.5)
```
Em `TrophyData.gd`, adicionar após `owner_character_id`:
```gdscript
@export var stars: int = 3 ## 1..5 (GDD §7) — going p/ o rank do personagem que registra
@export var trail_id: String = "" ## TR-01..TR-30
@export var clue_flag: String = "" ## chave persistida (namespace trNN_*)
@export var unlocks_special_id: String = "" ## preenchido so nos itens de desbloqueio (GDD 3.3)
```
Em `ForumPostData.gd`, adicionar:
```gdscript
@export var reaction_contact_id: String = "" ## personagem que comenta e vira contato
@export var gps_location: String = "" ## nome do local p/ frase dinamica de ligacao (C03.5)
@export var mood_adjective: String = "" ## adjetivo do humor de quem posta/liga
```

### `C03.2` — Catálogos de dados (`gen_uuh_data.gd` estendido)
Criar `res://scripts/resources/AbilityCatalog.gd` (classe utilitária só com constantes — GDScript 4):
```gdscript
class_name AbilityCatalog
## Catalogo canonico das 32 habilidades (GDD 3.4). Ids usados em CharacterProfile.ability_ids.
const ALL: Array[String] = [
	"parkour", "escalada", "contorcionismo", "natacao", "equilibrio", "furtividade",
	"forca_arrombar", "forca_levantar", "luta", "brancas", "fogo", "intimidacao",
	"lockpick", "hacking", "maquinas", "equip_digital", "consertar", "demolicao",
	"socorros", "barraca", "cacar", "cozinhar", "cond_terrestre", "cond_nautica",
	"pistas", "armadilhas_detec", "rastrear", "foto_armadilha",
	"ver_fantasmas", "ouvir_fantasmas", "sentir_presenca", "imitar_fauna",
]

static func without(excluded: Array[String]) -> Array[String]: ## base dos Especiais (24)
	var out: Array[String] = []
	for a: String in ALL:
		if a not in excluded:
			out.append(a)
	return out
```
No `gen_uuh_data.gd` (Passo 1.2), preencher por personagem: normais com as listas do `GDD.MD` §3.4; especiais com `AbilityCatalog.without([...])` usando exatamente os negadores da tabela §3.4; `is_special/unlock_item_id` conforme §3.3 (`mascara_raposa`, `item_franca_sylvie`, `item_bushcraft_samir`); `aligned_special_masks` conforme §4.4; `amulet_id` (ex.: `amuleto_foto_laura` p/ Mamba, `amuleto_caderno_raimundo` p/ Raimundo, demais gerados na mesma leva). Manter `starting_money/starting_items` já existentes (a rodoviária de chegada é do Adendo da Sprint-04).

### `C03.3` — `SaveSystem`: estrelas/ranks, trio, trilhas e amnésia (acréscimos)
Adicionar às variáveis existentes (`active_character_id`, `money`, `inventory`, `unlocked_clues`, `unlocked_trophies`, `world_flags`):
```gdscript
# Lote C — progressao por personagem e trilhas (GDD 3.3/3.5, TRILHAS, GDD 6.1)
var stars_by_character: Dictionary = {} ## id -> int (soma dos trofeus registrados)
var trio_by_character: Dictionary = {} ## id -> Array[String] (ele + 2, so apos Rank E)
var unlocked_specials: Array[String] = [] ## sylvie_lenoir, samir_vasconcelos, kitsune_999
var contacts: Array[String] = [] ## ids trocados apos posts/comentarios do forum (C03.5)
var trail_flags: Dictionary = {} ## clue_flag (trNN_*) -> bool (inclui sub-tramas entregues)
var discovered_locations: Array[String] = [] ## ids do mapa-level-design descobertos
var delivered_items: Dictionary = {} ## item_id -> id do destinatario (ex.: carta -> neta do Ze)
```
Funções novas (adicionar após `add_item/consume_item`, sem tocar nas existentes):
```gdscript
func character_stars(character_id: String) -> int:
	return int(stars_by_character.get(character_id, 0))

func rank_for_stars(stars: int) -> String: ## GDD 3.3: F25 E50 D75 C100 B125 A150 S175+
	if stars >= 175: return "S"
	if stars >= 150: return "A"
	if stars >= 125: return "B"
	if stars >= 100: return "C"
	if stars >= 75: return "D"
	if stars >= 50: return "E"
	if stars >= 25: return "F"
	return "-"

func trio_unlocked_for(character_id: String) -> bool:
	return character_stars(character_id) >= 50

func can_record_progress() -> bool: ## amnesia da Lua Cheia (GDD 6.1)
	var player: Node = get_tree().get_first_node_in_group("player")
	if player != null and bool(player.get("is_cursed_form")):
		return false
	return true

func record_trophy(trophy: TrophyData) -> bool:
	if trophy == null or not can_record_progress():
		return false
	if trophy.id in unlocked_trophies:
		return false
	unlocked_trophies.append(trophy.id)
	stars_by_character[active_character_id] = character_stars(active_character_id) + trophy.stars
	if trophy.clue_flag != "":
		trail_flags[trophy.clue_flag] = true
	_try_unlock_specials()
	return true

func _try_unlock_specials() -> void: ## Rank C nos 6 normais + item de lore (GDD 3.3)
	var normais: Array[String] = ["clara_lopez", "dimitri_guerra", "mamba_black", "luiz_nero", "lucrecia_vasquez", "raimundo_silva"]
	for n: String in normais:
		if character_stars(n) < 100:
			return
	for sid: String in ["sylvie_lenoir", "samir_vasconcelos", "kitsune_999"]:
		if sid in unlocked_specials:
			continue
		var p: CharacterProfile = get_profile_by_id(sid)
		if p != null and p.unlock_item_id != "" and bool(trail_flags.get("unlock_" + p.unlock_item_id, false)):
			unlocked_specials.append(sid)

func get_profile_by_id(character_id: String) -> CharacterProfile:
	var p: String = "res://data/characters/%s.tres" % character_id
	if ResourceLoader.exists(p):
		return load(p) as CharacterProfile
	return null
```
Integrar `reset_state()`/`start_new_game()` aos novos campos (limpar dicionários e recalcular via `_load_initial_forum_posts()` existente) e persistir os campos novos no mesmo JSON (`_save_state/_load_state` já existentes — adicionar as chaves novas sem trocar o formato atual).

### `C03.4` — Regras de rank/trio/desbloqueio (implementadas em C03.3)
As regras do `GDD.MD` §3.3 vivem nas funções de C03.3 — não duplicar lógica na UI: `rank_for_stars` (25★/rank, S em 175★+), `trio_unlocked_for` (≥50★ = Rank E) e `_try_unlock_specials` (Rank C nos 6 normais **e** flag `unlock_<item>`). A UI (C03.5/C03.6) só lê essas funções; nenhum botão decide regra por conta própria.

### `C03.5` — Fórum, contatos e frase de GPS (`ForumSmartphoneUI`)
```gdscript
## Acrescimos na ForumSmartphoneUI (GDD 3.1/3.3): postar trofeu soma estrelas e pode gerar contato.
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
```
A ligação/contato usa a lista pré-definida da V13 (“Preciso de ajuda, consegue me dar uma dica?”, “E aí, como vão as coisas?”) **mais** `build_gps_phrase()` preenchida com o nome do local atual (do `ZoneRouter`/POI do mapa) e o `mood_adjective` do `Player` (C02.1). Nenhuma frase nova entra sem passar por essa função.

### `C03.6` — Seleção com travas e montagem de trio (`CharacterSelectUI`)
```gdscript
## Acrescimo: estado visual por personagem (GDD 3.3/3.5). Chamar _refresh_lock_states() ao abrir a tela.
func _refresh_lock_states() -> void:
	for cid: String in _all_character_ids(): ## ids ja usados pelo botao de selecao do Sprint-03
		var btn: Button = _button_for(cid)
		var profile: CharacterProfile = SaveSystem.get_profile_by_id(cid)
		var is_special: bool = profile != null and profile.is_special
		var unlocked: bool = (not is_special) or (cid in SaveSystem.unlocked_specials)
		btn.disabled = not unlocked
		btn.tooltip_text = _lock_reason_text(cid, is_special) if not unlocked else ""
	# Trio: botao/habilitacao so quando o selecionado tem Rank E (50+ estrelas)
	_trio_button.disabled = not SaveSystem.trio_unlocked_for(SaveSystem.active_character_id)
```
`_lock_reason_text` deve mostrar os dois requisitos que faltam (ex.: “Rank C em todos os normais (faltam X estrelas em …) + item: Máscara de Raposa”). A montagem do trio grava em `SaveSystem.trio_by_character[active_id]` (máx. 2 companheiros) e só é chamável com `trio_unlocked_for == true`.

### `C03.7` — Testes obrigatórios deste adendo
*Novo `tests/unit/test_sprint03_lotec.gd` (Portão A):* `rank_for_stars` nas fronteiras (24→`-`, 25→`F`, 49→`F`, 50→`E`, 99→`D`, 100→`C`, 175→`S`); `record_trophy` soma estrelas uma única vez e marca `trail_flag`; com `is_cursed_form=true`, `record_trophy` retorna `false` e **não** altera estrelas/flags (amnésia); `_try_unlock_specials` só libera com Rank C nos 6 **e** flag do item; `build_gps_phrase("Casarão do Morro Velho", "sombrio")` compõe a frase exata; máscara especial alinhada concede bônus e desalinhada não (regra §4.4 via `aligned_character_ids`).
*Portão B:* screenshot da seleção com um especial bloqueado mostrando os requisitos + botão de trio desabilitado abaixo de 50★; após semear 50★ no save de teste, trio habilitado (persistir o save semeado só em `tests/`, nunca no save do jogador).