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
