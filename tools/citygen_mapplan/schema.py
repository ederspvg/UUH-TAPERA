"""Schema unico de parametros do CityGenMapPlan (agnostico).

E a fonte da verdade consumida por: interface web (abas), CLI, MCP e
preenchimento por IA. Cada campo: chave, aba, rotulo, tipo, padrao,
faixa (min/max quando numerico) e se a IA pode preenche-lo.
"""
import re
import unicodedata

# (chave, aba, rotulo, tipo, padrao, min, max, ajuda, ia?)
FIELDS = [
    ("nome_cidade", "Cidade", "Nome da cidade", "text", "Tapera", None, None,
     "Nome exibido; o slug dos arquivos sai dele (sem acentos).", True),
    ("seed", "Cidade", "Semente (seed)", "int", 20261228, 0, 999999999,
     "Semente unica de toda a geracao (deterministica).", False),
    ("tamanho_m", "Cidade", "Tamanho do mapa (m)", "float", 5000.0, 1000, 20000,
     "Lado do mapa quadrado em metros.", False),
    ("descricao", "Cidade", "Descricao para a IA", "textarea", "", None, None,
     "Texto livre: a IA le e preenche os parametros abaixo.", True),

    ("hidro_forca", "Relevo & Agua", "Forca hidrografica (0-100)", "float", 35.0, 0, 100,
     "0 = deserto arido, 100 = diluvio (esquema interno por valor).", True),
    ("anel_borda_m", "Relevo & Agua", "Anel de borda (m)", "float", 500.0, 0, 1500,
     "Faixa de borda elevada (+230..410 m) nas celulas de montanha.", True),
    ("montanha_min_m", "Relevo & Agua", "Nascentes acima de (m)", "float", 130.0, 0, 400,
     "Altitude minima p/ nascentes (chuva so em terreno montanhoso).", True),
    ("celula_m", "Relevo & Agua", "Celula do DEM (m)", "float", 10.0, 5, 50,
     "Resolucao da grade de relevo das etapas iniciais.", False),

    ("divisoes", "Zona & POIs", "Divisoes da grade urbana", "int", 10, 2, 40,
     "Grade secundaria de quadrantes (NxN) da zona urbana.", False),
    ("linha_ini", "Zona & POIs", "Linha inicial da zona", "int", 2, 1, 40,
     "Primeira linha urbana (1-based).", False),
    ("coluna_ini", "Zona & POIs", "Coluna inicial da zona", "int", 2, 1, 40,
     "Primeira coluna urbana (1-based).", False),
    ("linha_fim", "Zona & POIs", "Linha final da zona", "int", 9, 1, 40,
     "Ultima linha urbana (inclusiva).", False),
    ("coluna_fim", "Zona & POIs", "Coluna final da zona", "int", 4, 1, 40,
     "Ultima coluna urbana (inclusiva).", False),
    ("pois_minimo", "Zona & POIs", "POIs comuns por tipo (min)", "int", 9, 1, 100,
     "Minimo sorteado por tipo neutro T01..T09.", False),
    ("pois_maximo", "Zona & POIs", "POIs comuns por tipo (max)", "int", 16, 1, 200,
     "Maximo sorteado por tipo neutro T01..T09.", False),
    ("especiais_passo_m", "Zona & POIs", "Passo dos Especiais (m)", "float", 75.0, 10, 500,
     "Espacamento da semeadura dos POIs Especiais de Planalto.", False),
    ("especiais_raio_max_m", "Zona & POIs", "Raio max. de semeadura (m)", "float", 350.0, 50, 2000,
     "Distancia maxima do POI Comum de origem.", False),

    ("comuns_ativo", "Formigas", "Formigas Comuns ativas", "bool", True, None, None,
     "Desenham as avenidas principais consumindo a rede de POIs.", False),
    ("comuns_agentes", "Formigas", "Agentes (Comuns)", "int", 30, 1, 500,
     "Quantidade de formigas comuns.", True),
    ("comuns_ciclos", "Formigas", "Ciclos (Comuns)", "int", 7, 1, 30,
     "Ciclos proprios das formigas comuns.", True),
    ("comuns_dest_min", "Formigas", "Destinos min/formiga", "int", 5, 1, 50,
     "Minimo de destinos sorteados por formiga comum.", False),
    ("comuns_dest_max", "Formigas", "Destinos max/formiga", "int", 10, 1, 100,
     "Maximo de destinos sorteados por formiga comum.", False),
    ("comuns_decay", "Formigas", "Decaimento do feromonio", "float", 0.775, 0.1, 0.99,
     "Evaporacao do campo de feromonio por ciclo.", False),
    ("agua_largura_max_m", "Formigas", "Travessia de agua max. (m)", "float", 50.0, 5, 500,
     "Largura maxima de agua margem-a-margem que as formigas cruzam.", True),
    ("especiais_ativo", "Formigas", "Formigas Especiais ativas", "bool", False, None, None,
     "Rede especial sobre os POIs Especiais (estilo de caminhada).", True),
    ("especiais_agentes", "Formigas", "Agentes (Especiais)", "int", 30, 1, 500,
     "Quantidade de formigas especiais.", False),
    ("especiais_ciclos", "Formigas", "Ciclos (Especiais)", "int", 6, 1, 30,
     "Ciclos proprios das formigas especiais.", False),
    ("especiais_estilo", "Formigas", "Estilo de caminhada", "enum:C,D,R", "C", None, None,
     "C = cruz reta H/V; D = diagonal; R = rotativo por perna.", True),
    ("especiais_salto_max_m", "Formigas", "Salto especial max. (m)", "float", 195.0, 50, 2000,
     "Salto maximo entre POIs Especiais fora das avenidas.", False),

    ("modo_lichen", "Lotes & Ruas", "Modo de lotes", "enum:recorte,jardineiro,individual,ambos", "recorte", None, None,
     "recorte = quarteiroes fatiados por ruas internas (padrao atual).", True),
    ("lote_min_m2", "Lotes & Ruas", "Lote minimo (m2)", "float", 187.5, 50, 5000,
     "Area minima de um lote valido.", True),
    ("largura_rua_interna_m", "Lotes & Ruas", "Rua interna (m)", "float", 12.0, 4, 40,
     "Largura das ruas internas do recorte.", False),
    ("declive_max_lote", "Lotes & Ruas", "Declive max. do lote", "float", 0.6, 0.05, 2.0,
     "Declive do centroide acima disto descarta o lote.", False),
    ("equipamento_chance", "Lotes & Ruas", "Chance de equipamento", "float", 0.01, 0.0, 1.0,
     "Probabilidade por bolso elegivel virar lote-equipamento unico.", False),
    ("equipamento_min_m2", "Lotes & Ruas", "Equipamento: bolso min (m2)", "float", 20000.0, 0, 200000,
     "Bolso minimo elegivel a loteria de equipamento.", False),
    ("equipamento_max_m2", "Lotes & Ruas", "Equipamento: bolso max (m2)", "float", 50000.0, 0, 1000000,
     "Bolso acima disto volta ao recorte em quarteiroes.", True),
    ("perimetro", "Lotes & Ruas", "Rua de perimetro (experimento)", "bool", False, None, None,
     "Anel de 12 m na borda urbana. DESLIGADO: experimento da UPD-374 "
     "nunca decidido; servia ~1 lote e cruzava agua larga.", True),

    ("ramal_ativo", "Extras", "Ramal Ferroviario Guiado (9.6)", "bool", True, None, None,
     "Ferrovia autorada a leste da zona urbana + estruturas tipadas.", False),
    ("selvagem_ativo", "Extras", "Areas Selvagens Guiadas (9.7)", "bool", True, None, None,
     "Usina na boca da baia, bunkers, trilhas A*, campings e cabanas.", False),
    ("subsolo_ativo", "Extras", "Subsolo Emergente (11)", "bool", True, None, None,
     "Estratos canonicos representativos com areas proprias por nivel.", False),
    ("pixel_ativo", "Extras", "Mapa de pixels 1 m (10)", "bool", True, None, None,
     "Grade 5000x5000 de classes + altura 16 bits + rasters de identidade.", False),
    ("html_ativo", "Extras", "Mapa Interativo HTML (12)", "bool", True, None, None,
     "Artefato final autonono de conferencia (PC/smartphone).", False),
    ("pois_canonicos", "Extras", "JSON de POIs canonicos (opcional)", "text",
     "GDD-UUH-TAPERA/mapa-level-design-tapera.json", None, None,
     "Adaptador de lugares externos ligados por tipo/tamanho de lote. "
     "Vazio = so nomeacao generica agnostica.", False),
]

TABS = []
for _f in FIELDS:
    if _f[1] not in TABS:
        TABS.append(_f[1])

DEFAULTS = {f[0]: f[4] for f in FIELDS}
AI_KEYS = [f[0] for f in FIELDS if f[8]]


def slugify(nome):
    s = unicodedata.normalize("NFKD", str(nome or "cidade"))
    s = s.encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "cidade"


def coerce(field, value):
    _k, _tab, _label, tipo, _pad, lo, hi, _ajuda, _ia = field
    if tipo == "text" or tipo == "textarea":
        return str(value)
    if tipo == "bool":
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in ("1", "true", "sim", "yes", "on")
    if tipo.startswith("enum:"):
        opts = tipo.split(":", 1)[1].split(",")
        v = str(value).strip()
        return v if v in opts else (opts[0] if opts else v)
    try:
        v = int(float(value)) if tipo == "int" else float(value)
    except (TypeError, ValueError):
        return field[4]
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    return v


def validate(cfg):
    """Config completa e coagida (chaves desconhecidas descartadas)."""
    out = {}
    for f in FIELDS:
        out[f[0]] = coerce(f, cfg.get(f[0], f[4])) if isinstance(cfg, dict) else f[4]
    # coerencia minima
    if out["pois_maximo"] < out["pois_minimo"]:
        out["pois_maximo"] = out["pois_minimo"]
    if out["comuns_dest_max"] < out["comuns_dest_min"]:
        out["comuns_dest_max"] = out["comuns_dest_min"]
    out["slug"] = slugify(out["nome_cidade"])
    return out


def schema_publico():
    return {
        "abas": TABS,
        "campos": [
            {"chave": f[0], "aba": f[1], "rotulo": f[2], "tipo": f[3],
             "padrao": f[4], "min": f[5], "max": f[6], "ajuda": f[7],
             "ia": bool(f[8])}
            for f in FIELDS
        ],
        "padroes": dict(DEFAULTS),
    }
