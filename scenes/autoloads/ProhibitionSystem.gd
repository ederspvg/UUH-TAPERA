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
