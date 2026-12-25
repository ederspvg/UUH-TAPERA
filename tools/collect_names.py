#!/usr/bin/env python3
"""
tools/collect_names.py — coleta dicionarios de nomes p/ nomeacao deterministica.

Fontes (uma coleta, resultado congelado em tools/names_data.json):
  1) SearXNG local (SEARXNG_URL, padrao http://127.0.0.1:8888) — descoberta via
     /search?format=json quando a instancia responde;
  2) IBGE "Nomes no Brasil" (API oficial de prenomes por frequencia de censo);
  3) Wikipedia PT (API: busca + wikilinks) p/ sobrenomes, arvores, fauna, santos;
  4) listas-semente curtas no codigo (profissoes/acidentes e reserva).
A geracao (citygen.py) usa SO o arquivo congelado — offline e deterministica.
Uso: python tools/collect_names.py [--saida tools/names_data.json]
"""
import argparse
import json
import os
import re
import urllib.parse
import urllib.request

SEARXNG_URL = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8888").rstrip("/")
UA = {"User-Agent": "UUH-TAPERA names collector (local game dev)"}


def _get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def searx_search(query, n=5):
    """Busca no SearXNG local via searxng_client; [] se a instancia nao responder."""
    try:
        import searxng_client as _sx
        return [(it["titulo"], it["url"]) for it in _sx.search_clean(query, max_results=n)]
    except Exception as e:
        print(f"[searxng] indisponivel ({repr(e)[:80]}) — seguindo com fontes diretas")
        return []


def wiki_search_title(query):
    url = ("https://pt.wikipedia.org/w/api.php?action=query&list=search&format=json"
           "&srlimit=5&srsearch=" + urllib.parse.quote(query))
    data = json.loads(_get(url))
    hits = data.get("query", {}).get("search", [])
    return hits[0]["title"] if hits else None


def wiki_links(title, limit=500):
    out = []
    cont = None
    while len(out) < limit:
        url = ("https://pt.wikipedia.org/w/api.php?action=query&prop=wikilinks&format=json"
               "&pllimit=500&titles=" + urllib.parse.quote(title))
        if cont:
            url += "&plcontinue=" + urllib.parse.quote(cont)
        data = json.loads(_get(url))
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            for link in page.get("wikilinks", []):
                out.append(link["title"])
        cont = data.get("continue", {}).get("plcontinue")
        if not cont:
            break
    return out


def clean_names(raw, max_words=3, cap=200, reject_prefixes=()):
    seen, out = set(), []
    for name in raw:
        name = re.sub(r"\s+", " ", str(name)).strip(" -*•")
        name = re.sub(r"\(.*?\)", "", name).strip()
        if not name or len(name) < 3 or len(name) > 34:
            continue
        if len(name.split()) > max_words or any(c.isdigit() for c in name):
            continue
        if any(name.lower().startswith(p) for p in reject_prefixes):
            continue
        if "desambig" in name.lower() or "Lista de" in name:
            continue
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(name)
        if len(out) >= cap:
            break
    return out


def ibge_prenames(cap=200):
    # A API devolve ate ~20 por chamada: varrer varias decadas e unir.
    names = []
    for decada in (2010, 2000, 1990, 1980, 1970, 1960, 1950, 1940, 1930):
        url = (f"https://servicodados.ibge.gov.br/api/v2/censos/nomes/ranking"
               f"?decada={decada}&intervalo=1-40")
        try:
            data = json.loads(_get(url))
        except Exception:
            continue
        for item in data:
            for res in item.get("res", []):
                names.append(res["nome"].title())
    return clean_names(names, max_words=2, cap=cap)


def wiki_category_members(categoria, cap=300):
    url = ("https://pt.wikipedia.org/w/api.php?action=query&generator=categorymembers"
           "&gcmtype=page&gcmlimit=500&format=json&gcmtitle=" + urllib.parse.quote(categoria))
    data = json.loads(_get(url))
    pages = data.get("query", {}).get("pages", {})
    return [p.get("title", "") for p in pages.values()]


DEMONIMOS = {
    "nicaraguenses", "libaneses", "costarriquenhos", "iranianos", "japoneses", "palestinos",
    "suíços", "suicos", "nordestina", "nordestinos", "nordestino", "calvinismo", "libras",
    "minas gerais", "português brasileiro", "portuguesa", "portugueses", "brasileiros", "brasileira",
    "alemães", "italianos", "espanhóis", "franceses", "chineses", "coreanos", "europeus",
    "asiáticos", "árabes", "angolanos", "moçambicanos", "peruanos", "argentinos", "uruguaios",
    "paraguaios", "bolivianos", "chilenos", "colombianos", "venezuelanos", "mexicanos", "cubanos",
    "haitianos", "filipinos", "indianos", "paquistaneses", "tailandeses", "vietnamitas",
    "birmaneses", "marroquinos", "argelinos", "tunisianos", "egípcios", "nigerianos", "quenianos",
    "etíopes", "senegaleses", "africanos", "americanos", "canadenses", "australianos",
    "neozelandeses", "rusos", "ucranianos", "poloneses", "tchecos", "eslovacos", "húngaros",
    "romenos", "búlgaros", "sérvios", "croatas", "gregos", "turcos", "israelitas", "judeus",
    "muçulmanos", "budistas", "hinduístas", "ateus", "evangélicos", "católicos", "protestantes",
    "espírito santo", "goiás", "maranhão", "mato grosso", "mato grosso do sul", "pará", "paraíba",
    "paraná", "pernambuco", "piauí", "rio de janeiro", "rio grande do norte", "rio grande do sul",
    "rondônia", "roraima", "santa catarina", "são paulo", "sergipe", "tocantins", "acre", "alagoas",
    "amapá", "amazonas", "bahia", "ceará", "distrito federal",
    # vazados da expansao via rankings/demografia (observados na rodada full):
    "malaios", "indígenas", "indigenas", "minoritárias autóctones", "minoritárias", "ciganos",
    "escoceses", "lituanos", "luxemburgueses", "cristianismo católico", "cristianismo",
    "mormonismo", "hunsriqueano rio-grandense", "hunsriqueano", "hebreus", "sírios", "iraquianos",
    "afegãos", "bangladeshianos", "nepalianos", "cingaleses", "cambojanos", "laosianos",
    "indonésios", "malaios", "timorenses", "sudaneses", "somalis", "eritreus", "congoleses",
    "ruandeses", "burundineses", "ugandenses", "tanzanianos", "moçambicanos", "zimbabuanos",
    "zambianos", "botswanos", "namibianos", "sul-africanos", "malgaxes", "mauritanos",
    "malineses", "burquinabes", "guineenses", "liberianos", "serra-leonenses", "marfinenses",
    "togoleses", "beninenses", "gaboneses", "camuroneses", "centro-africanos", "chadianos",
    "sudaneses do sul", "eritreus", "djibutianos", "comorenses", "mauricianos", "seychelenses",
}


def eh_demonio(nome):
    n = str(nome).strip().lower()
    if n in DEMONIMOS:
        return True
    # sufixos tipicos de demonios no plural (nao confundir com Menezes/Meneses)
    return n.endswith(("ianos", "enses", "enhos"))


ROTULOS_GENERICOS = {
    "reino animal", "cnidários", "cnidarios", "peixes", "invertebrados", "vertebrados",
    "mamíferos", "mamiferos", "aves", "anfíbios", "anfibios", "répteis", "repteis",
    "répteis e anfíbios", "animais onívoros", "animais onivoros", "animais ovíparos",
    "animais vertebrados", "animais invertebrados",
}


def eh_rotulo_generico(nome):
    """Rotulos de categoria vazados da mineracao (ex.: 'Animais Onivoros')."""
    n = str(nome).strip().lower()
    return n in ROTULOS_GENERICOS or n.startswith("animais ") or n == "animais"


SEED_SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Costa", "Rodrigues",
                   "Almeida", "Nascimento", "Ferreira", "Araujo", "Fernandes", "Carvalho", "Gomes",
                   "Martins", "Rocha", "Ribeiro", "Dias", "Teixeira", "Moreira", "Correia", "Cardoso",
                   "Rocha", "Freitas", "Barbosa", "Rosa", "Mendes", "Barros", "Barros", "Cardoso",
                   "Cavalcante", "Dias", "Duarte", "Farias", "Fernandes", "Fontoura", "Freire",
                   "Furtado", "Galvão", "Gonçalves", "Guimarães", "Lacerda", "Leal", "Leite", "Lima",
                   "Macedo", "Machado", "Magalhães", "Maia", "Marques", "Medeiros", "Melo", "Mendes",
                   "Menezes", "Mesquita", "Monteiro", "Moraes", "Moreira", "Mota", "Moura", "Nogueira",
                   "Novais", "Nunes", "Pacheco", "Peixoto", "Pena", "Pereira", "Pinheiro", "Pinto",
                   "Pires", "Prado", "Pretto", "Queiroz", "Rabelo", "Ramalho", "Ramos", "Rangel",
                   "Rêgo", "Resende", "Ribeiro", "Rocha", "Rodrigues", "Rosa", "Rosário", "Ruiz"]
SEED_PROFISSOES = ["Ferreiro", "Tecelão", "Pescador", "Carpinteiro", "Ferroviário", "Operário",
                   "Mercado", "Feira", "Quitandeiro", "Botequeiro", "Marceneiro", "Serralheiro",
                   "Alfaiate", "Sapateiro", "Barbeiro", "Padeiro", "Açougueiro", "Peixeiro",
                   "Verdureiro", "Fruteiro", "Livrador", "Relojoeiro", "Ourives", "Funileiro",
                   "Vidraceiro", "Encanador", "Eletricista", "Pedreiro", "Pintor", "Jardineiro",
                   "Lenhador", "Carvoeiro", "Tropeiro", "Barqueiro", "Carroceiro", "Posteiro",
                   "Vigília", "Sentinela", "Sineiro", "Sacristão", "Coveiro", "Meirinho"]
SEED_NATUREZA = ["Serra Azul", "Vale Verde", "Corrego Fundo", "Alto da Serra", "Mirante",
                 "Espigão", "Banhado", "Enseada Verde", "Praia do Rio", "Margem do Lago",
                 "Porto Velho", "Ponte Velha", "Largo da Matriz", "Vista Alegre", "Cachoeira",
                 "Nascente", "Despenhadeiro", "Grotão", "Brejo", "Varzea"]
SEED_PLANTAS = ["Samambaia", "Bromélia", "Orquídea", "Hortência", "Camélia", "Jasmim", "Alecrim",
                "Pitanga", "Jabuticaba"]
SEED_ARVORES = ["Jatobá", "Ipê-Amarelo", "Ipê-Roxo", "Cedro", "Figueira", "Jequitibá", "Palmeira",
                "Araucária", "Pau-Brasil", "Jacarandá", "Aroeira", "Manacá", "Pinheiro", "Eucalipto",
                "Sibipiruna", "Tipuana", "Flamboyant", "Oitizeiro", "Abacateiro", "Mangueira",
                "Jambo", "Ingá", "Embaúba", "Jaquitiba", "Cabiúna", "Peroba", "Jacaré",
                "Guapuruvu", "Canafístula", "Paineira", "Mulungu", "Suinã", "Angico", "Barbatimão",
                "Pau-Ferro", "Xaxim", "Samambaiaçu", "Jerivá", "Butiá", "Palmito"]
SEED_FAUNA = ["Beija-Flor", "Bem-te-vi", "Sabiá", "Tucano", "Preguiça", "Tatu", "Quati", "Sagui",
              "Macaco-Prego", "Bugio", "Paca", "Cutia", "Capivara", "Onça", "Jaguatirica",
              "Arara", "Tucano-de-Bico-Verde", "Saíra", "Tangará", "Coruja", "Gavião",
              "Urubu", "Carcará", "Anu", "João-de-Barro", "Bicho-Preguiça", "Mico-Leão",
              "Veado", "Queixada", "Lontra", "Ariranha"]
SEED_SANTOS = ["Santa Clara", "São Benedito", "Santa Luzia", "São Jorge", "Santa Bárbara",
               "São Sebastião", "Santa Rita", "São Roque", "São José", "Santa Ana", "São Pedro",
               "Santa Maria", "Santo Antônio", "Santa Teresa", "São Francisco", "Santa Helena",
               "São Miguel", "Santa Isabel", "São Gabriel", "Santa Beatriz", "São Rafael",
               "Santa Cecília", "São Tiago", "Santa Marta", "São Lucas", "Santa Paula", "São Mateus"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "names_data.json"))
    args = ap.parse_args()

    for q in ["nomes sobrenomes mais comuns Brasil IBGE", "arvores mata atlantica lista",
              "fauna mata atlantica especies", "lista de santos catolicos"]:
        hits = searx_search(q, n=3)
        for t, u in hits:
            print(f"[searxng] {q!r} -> {t} <{u}>")

    dados = {"fontes": {}}

    try:
        dados["prenomes"] = ibge_prenames(200)
        dados["fontes"]["prenomes"] = f"IBGE Censo 2010 ranking (n={len(dados['prenomes'])})"
    except Exception as e:
        dados["prenomes"] = []
        dados["fontes"]["prenomes"] = f"erro IBGE: {repr(e)[:80]}"
    print("prenomes:", len(dados["prenomes"]), dados["prenomes"][:8])

    # Sobrenomes: tentativa via Wikipedia (busca + wikilinks), reserva = semente.
    sobrenomes = []
    try:
        titulo = wiki_search_title("sobrenomes mais comuns Brasil lista")
        if titulo:
            sobrenomes = clean_names(wiki_links(titulo), max_words=2, cap=150,
                                     reject_prefixes=())
            sobrenomes = [s for s in sobrenomes if s[:1].isupper()]
    except Exception as e:
        print("[wiki sobrenomes] erro:", repr(e)[:100])
    # UPD-166b: sobrenomes SO da semente curada — a mineracao trazia demonios/
    # estados/religioes mais rapido do que qualquer lista-negra alcancava.
    sobrenomes = [s for s in clean_names(list(SEED_SOBRENOMES), max_words=2, cap=180)
                  if not eh_demonio(s)]
    dados["fontes"]["sobrenomes"] = "semente curada (expansao SearXNG desativada p/ sobrenomes)"
    dados["sobrenomes"] = sobrenomes
    print("sobrenomes:", len(sobrenomes), sobrenomes[:8])

    # Arvores / fauna / santos: semente curada + categorias da Wikipedia.
    for chave, categoria, cap, prefixos, semente in [
            ("arvores", "Categoria:Árvores do Brasil", 90, (), SEED_ARVORES),
            ("fauna", "Categoria:Fauna da Mata Atlântica", 70, (), SEED_FAUNA),
            ("santos", "Categoria:Santos católicos", 60,
             ("santa ", "santo ", "são ", "sao "), SEED_SANTOS)]:
        termos = clean_names(list(semente), max_words=3, cap=cap)
        fonte = "semente"
        try:
            colhidos = clean_names(wiki_category_members(categoria), max_words=3, cap=cap * 2)
            if chave in ("arvores", "fauna"):  # fora nomes cientificos latinos (2a palavra minuscula)
                colhidos = [t for t in colhidos
                            if not any(w.islower() for w in re.split(r"[\s-]+", t) if w)]
            if prefixos:
                colhidos = [t for t in colhidos if t.lower().startswith(prefixos)]
            fundidos = clean_names(termos + colhidos, max_words=3, cap=cap)
            if len(fundidos) > len(termos):
                fonte = f"semente + Wikipedia:{categoria}"
            termos = fundidos
        except Exception as e:
            print(f"[wiki categoria {chave}] erro:", repr(e)[:100])
        dados[chave] = termos
        dados["fontes"][chave] = fonte
        print(chave + ":", len(termos), termos[:8])

    # Expansao via SearXNG (se a instancia estiver no ar): busca paginas de
    # listas por categoria, extrai linhas curtas e mescla termos novos.
    try:
        import searxng_client as _sx
        if _sx.is_healthy():
            for _chave, _consulta in [  # sobrenomes fora: mineracao so trazia demonios/estados
                    ("arvores", "lista de arvores da mata atlantica nomes populares"),
                    ("fauna", "animais da mata atlantica lista de especies nomes"),
                    ("santos", "lista de santos catolicos nomes")]:
                try:
                    _hits = _sx.search_clean(_consulta, max_results=2)
                except Exception:
                    continue
                _novos = []
                for _h in _hits:
                    try:  # so itens de lista (<li>) — minera listas de nomes, nao a pagina toda
                        _txt = _sx.fetch_text(_h["url"], max_chars=20000, min_len=3, items_only=True)
                    except Exception:
                        continue
                    for _lin in _txt.splitlines():
                        _lin = _lin.strip(" -*•")
                        if _lin and _lin[0].isupper() and 3 <= len(_lin) <= 34 \
                                and len(_lin.split()) <= 3 and not any(c.isdigit() for c in _lin) \
                                and not any(_b in _lin.lower() for _b in
                                            ("compartilhe", "publicado", "atualizado", "responder",
                                             "fale agora", "fale conosco", "gerenciar", "ecoloja",
                                             "portal ambiental", "rejeitar", "política", "termos de",
                                             "cookies", "menu principal", "ir para")):
                            _novos.append(_lin)
                _antes = len(dados.get(_chave, []))
                dados[_chave] = clean_names(dados.get(_chave, []) + _novos, max_words=3, cap=250)
                if _chave == "sobrenomes":
                    dados[_chave] = [s for s in dados[_chave] if not eh_demonio(s)]
                if _chave == "fauna":
                    dados[_chave] = [s for s in dados[_chave] if not eh_rotulo_generico(s)]
                if len(dados[_chave]) > _antes:
                    dados["fontes"][_chave] = dados["fontes"].get(_chave, "") + f" + expansao SearXNG (+{len(dados[_chave]) - _antes})"
                print(f"[searxng-expand] {_chave}: {len(dados[_chave])} termos")
    except Exception as e:
        print("[searxng-expand] indisponivel:", repr(e)[:100])

    dados["plantas"] = SEED_PLANTAS
    dados["fontes"]["plantas"] = "semente"
    dados["profissoes"] = clean_names(SEED_PROFISSOES, max_words=2, cap=100)
    dados["fontes"]["profissoes"] = "semente (generica)"
    dados["natureza"] = SEED_NATUREZA
    dados["fontes"]["natureza"] = "semente"

    with open(args.saida, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    print("gravado:", args.saida)
    for k, v in dados["fontes"].items():
        print(f"  {k}: {len(dados.get(k, []))} — {v}")


if __name__ == "__main__":
    main()
