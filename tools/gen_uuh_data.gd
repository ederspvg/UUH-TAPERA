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

	# C03.2 (UPD-078): matriz 32 (GDD 3.4), mascaras alinhadas (4.4), amuletos (4.5), desbloqueios (3.3)
	var abilities_by_id: Dictionary = {
		"clara_lopez": ["equip_digital", "pistas", "armadilhas_detec", "contorcionismo", "furtividade", "ouvir_fantasmas", "socorros", "cond_terrestre"],
		"dimitri_guerra": ["fogo", "brancas", "rastrear", "cacar", "barraca", "cozinhar", "forca_arrombar", "sentir_presenca", "cond_terrestre"],
		"mamba_black": ["parkour", "escalada", "furtividade", "luta", "brancas", "lockpick", "consertar", "imitar_fauna"],
		"luiz_nero": ["ver_fantasmas", "ouvir_fantasmas", "sentir_presenca", "pistas", "equip_digital", "consertar", "foto_armadilha", "cond_terrestre"],
		"lucrecia_vasquez": ["foto_armadilha", "equip_digital", "pistas", "armadilhas_detec", "furtividade", "equilibrio", "socorros"],
		"raimundo_silva": ["parkour", "escalada", "contorcionismo", "equilibrio", "furtividade", "natacao", "lockpick", "imitar_fauna"],
	}
	var exclude_by_id: Dictionary = {
		"sylvie_lenoir": ["ver_fantasmas", "ouvir_fantasmas", "sentir_presenca", "cacar", "cozinhar", "imitar_fauna", "forca_levantar", "demolicao"],
		"samir_vasconcelos": ["ver_fantasmas", "ouvir_fantasmas", "hacking", "equip_digital", "parkour", "contorcionismo", "foto_armadilha", "cond_nautica"],
		"kitsune_999": ["forca_levantar", "forca_arrombar", "fogo", "cond_terrestre", "cond_nautica", "cozinhar", "cacar", "intimidacao"],
	}
	var masks_by_id: Dictionary = {
		"clara_lopez": ["morcego", "teatro_gotico"],
		"dimitri_guerra": ["lobo", "ovelha"],
		"mamba_black": ["pantera_negra", "farao"],
		"luiz_nero": ["caveira_hiena", "abobora"],
		"lucrecia_vasquez": ["coruja", "corvo"],
		"raimundo_silva": ["polvo", "canguru", "lebre"],
		"sylvie_lenoir": ["gato_branco", "gato_preto", "mascara_ferro"],
		"samir_vasconcelos": ["anubis", "leao"],
		"kitsune_999": ["raposa", "oni", "hannya"],
	}
	var amulet_by_id: Dictionary = {
		"clara_lopez": "amuleto_camera_antiga",
		"dimitri_guerra": "amuleto_dente_lobo",
		"mamba_black": "amuleto_foto_laura",
		"luiz_nero": "amuleto_chave_antiga",
		"lucrecia_vasquez": "amuleto_relogio_familia",
		"raimundo_silva": "amuleto_caderno_raimundo",
		"sylvie_lenoir": "amuleto_mapa_franca",
		"samir_vasconcelos": "amuleto_bussola_deserto",
		"kitsune_999": "amuleto_sino_raposa",
	}
	var unlock_by_id: Dictionary = {
		"sylvie_lenoir": "item_franca_sylvie",
		"samir_vasconcelos": "item_bushcraft_samir",
		"kitsune_999": "mascara_raposa",
	}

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
		# C03.2: campos do Lote C
		if abilities_by_id.has(prof.id):
			var ab: Array[String] = []
			for a: String in abilities_by_id[prof.id]:
				ab.append(a)
			prof.ability_ids = ab
		if exclude_by_id.has(prof.id):
			var ex: Array[String] = []
			for a2: String in exclude_by_id[prof.id]:
				ex.append(a2)
			prof.is_special = true
			prof.ability_ids = AbilityCatalog.without(ex)
		if masks_by_id.has(prof.id):
			var mk: Array[String] = []
			for a3: String in masks_by_id[prof.id]:
				mk.append(a3)
			prof.aligned_special_masks = mk
		if amulet_by_id.has(prof.id):
			prof.amulet_id = String(amulet_by_id[prof.id])
		if unlock_by_id.has(prof.id):
			prof.unlock_item_id = String(unlock_by_id[prof.id])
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
		# C04.1 (UPD-081): itens de humor/servico dos catalogos do mapa + vitrine Anubis + carta da trilha
		["cafe_termica", "Garrafa Térmica (Café/Chá)", "supply", 22, 10, "Café auxilia o foco (risco de ansiedade); chá calmante reduz nervosismo."],
		["chiclete_bala", "Chicletes/Balas Calmantes", "supply", 10, 5, "Aliviam nervosismo discretamente (humor)."],
		["bolinha_antistress", "Bolinha Anti-Stress", "supply", 16, 8, "Contém a ansiedade; ocupa uma mão enquanto empunhada."],
		["remedios", "Remédios (genéricos)", "supply", 30, 12, "Tratam sintomas leves e ajudam no humor."],
		["antibioticos", "Antibióticos", "supply", 45, 18, "Combatem infecção em ferimentos e água parada."],
		["fones_ouvido", "Fones de Ouvido (um lado)", "equipment", 30, 12, "Reduz impacto de sons tensos e sussurros de Paranoia."],
		["mascara_anubis", "Máscara de Anúbis (vitrine)", "relic", 250, 100, "Máscara especial: bônus só p/ alinhados (§4.4); vitrine bloqueada até tr01_cicera_letter."],
		["carta_cicera", "Carta da Cícera", "clue", 0, 0, "Carta que libera a vitrine de antiguidades (TR-01)."],
		["sessao_lanhouse", "Sessão Lan House CyberTapera", "supply", 12, 0, "Uso de PC local p/ acessar o Fórum UUH."],
		["rodada_bar", "Rodada no Bar (consumo/suborno)", "supply", 30, 0, "Fofocas locais e espionagem de conversas (serviço de bar)."],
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
		if it.id == "mascara_anubis":
			it.mask_kind = "special_animal"
			it.aligned_character_ids.assign(["samir_vasconcelos"])
		if it.id == "bolinha_antistress":
			it.mood_effect = "acalma_nervosismo"
		if it.id == "cafe_termica":
			it.mood_effect = "focado"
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
