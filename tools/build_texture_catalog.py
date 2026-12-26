#!/usr/bin/env python3
"""Catalogo de texturas do projeto -> SQLite + galeria HTML5 (UPD-222, Fase F1).

Escaneia assets/textures/**, infere elemento/tags pelo nome+caminho e pelos
metadados do goblin_texture_catalog.CATALOG, e grava:
  tools/texture_catalog/texturas.db   (SQLite; derivado, ignorado no git)
  tools/texture_catalog/catalogo.json (espelho legivel)
  tools/texture_catalog/galeria.html  (busca/filtro; servida por arquivo local)

Uso: python tools/build_texture_catalog.py [--root .] [--out tools/texture_catalog]
"""
import argparse, html, json, os, sqlite3, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
try:
    from goblin_texture_catalog import CATALOG
except Exception:
    CATALOG = {}

IMG_EXT = (".png", ".jpg", ".jpeg")
# elemento por palavra-chave no nome/caminho (ordem importa: mais especifico primeiro)
ELEMENT_RULES = [
    ("vidro", ["vidro", "glass", "fume"]),
    ("telhado", ["telha", "roof", "zinco", "fibrocimento", "barro", "solar"]),
    ("piso", ["piso", "floor", "ceramica", "madeira_piso", "calcada", "slab"]),
    ("parede", ["parede", "wall", "tijolo", "brick", "reboco", "plaster", "concreto", "concrete", "pedra"]),
    ("asfalto", ["asfalto", "asphalt"]),
    ("grama_chão", ["grama", "grass", "terra", "chao", "ground"]),
    ("folhagem", ["folha", "foliage", "leaf", "canopy", "frond", "palmeira", "grama"]),
    ("casca", ["casca", "bark", "tronco"]),
    ("decal", ["decal", "placa", "letreiro", "logo", "adesivo"]),
    ("agua", ["agua", "water", "pool", "piscina", "rio"]),
    ("metal", ["metal", "zinco", "ferro", "ferragem"]),
]
STYLE_WORDS = ["periferia", "centro", "moderno", "antigo", "vintage", "abandonado", "abandonada",
               "colonial", "industrial", "rustico", "gotico", "neon", "noir", "contemporaneo", "favela"]
# wishlist: o que o gerador vai precisar e (provavelmente) ainda nao existe
WISHLIST = [
    ("parede", "tijolo aparente pintado descascado periferia", "casa periferia/favela (cenario)"),
    ("parede", "reboco manchado umidade periferia abandonado", "fachadas periferia/abandonado"),
    ("parede", "concreto branco sujo moderno", "predio contemporaneo"),
    ("piso", "ceramica banheiro azulejo gasto", "interior heroi (banho/cozinha)"),
    ("telhado", "fibrocimento ondulado sujo", "galpao/casa periferia"),
    ("telhado", "zinco enferrujado", "galpao abandonado"),
    ("parede", "cobogo concreto vazado", "fachada ventilada"),
    ("parede", "pedra portuguesa calcada mosaico", "calcada centro historico"),
    ("vidro", "vidro fumê esverdeado", "predio cenario (sem ver vazio)"),
    ("metal", "grade ferro forjado enferrujada", "sacada/janela periferia"),
    ("parede", "azulejo fachada comercio antigo", "comercio_pequeno centro"),
    ("telhado", "telha barro capa-canal envelhecida", "casa colonial/vintage"),
]


def infer_element(name_lower):
    for el, keys in ELEMENT_RULES:
        if any(k in name_lower for k in keys):
            return el
    return "outro"


def image_size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return im.size
    except Exception:
        return (None, None)


def build(root, outdir):
    tex_root = os.path.join(root, "assets", "textures")
    rows = []
    for dirpath, _dirs, files in os.walk(tex_root):
        for fn in sorted(files):
            if not fn.lower().endswith(IMG_EXT):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            low = rel.lower()
            base = fn.lower()
            prefix = base
            for suf in ("_albedo", "_normal", "_roughness", "_metallic", "_ao"):
                if suf in base:
                    prefix = base.split(suf)[0]
                    break
            meta = CATALOG.get(prefix, ([], "", ""))
            elemento = infer_element(low)
            _tagmap = {"wall": "parede", "floor": "piso", "roof": "telhado", "door": "porta",
                       "window": "janela", "ground": "grama_chão", "foliage": "folhagem",
                       "wood": "madeira", "bark": "casca", "palm": "folhagem", "canopy": "folhagem"}
            if elemento == "outro":
                for t in meta[0]:
                    if t in _tagmap:
                        elemento = _tagmap[t]
                        break
            tags = list(meta[0])
            for token in prefix.replace("_", " ").split():
                if token not in tags:
                    tags.append(token)
            w, h = image_size(full)
            rows.append({
                "nome": fn, "caminho_rel": rel, "prefixo": prefix,
                "elemento": elemento,
                "tags": " ".join(tags), "estilo": " ".join(t for t in STYLE_WORDS if t in low),
                "condicao": "abandonado" if "abandonad" in low else ("vintage" if "vintage" in low or "palha" in low else ""),
                "tom": meta[1], "acabamento": meta[2],
                "largura": w, "altura": h, "bytes": os.path.getsize(full),
                "tile_m": None, "origem": "assets/textures", "status": "ok",
            })
    rows.sort(key=lambda r: (r["elemento"], r["nome"].lower()))
    os.makedirs(outdir, exist_ok=True)
    dbp = os.path.join(outdir, "texturas.db")
    if os.path.exists(dbp):
        os.remove(dbp)
    con = sqlite3.connect(dbp)
    con.execute("""CREATE TABLE texturas (id INTEGER PRIMARY KEY, nome TEXT, caminho_rel TEXT,
        prefixo TEXT, elemento TEXT, tags TEXT, estilo TEXT, condicao TEXT, tom TEXT, acabamento TEXT,
        largura INT, altura INT, bytes INT, tile_m REAL, origem TEXT, status TEXT)""")
    con.executemany("INSERT INTO texturas (nome,caminho_rel,prefixo,elemento,tags,estilo,condicao,tom,acabamento,largura,altura,bytes,tile_m,origem,status) "
                    "VALUES (:nome,:caminho_rel,:prefixo,:elemento,:tags,:estilo,:condicao,:tom,:acabamento,:largura,:altura,:bytes,:tile_m,:origem,:status)", rows)
    con.execute("CREATE TABLE faltantes (id INTEGER PRIMARY KEY, elemento TEXT, tags_desejadas TEXT, uso TEXT, status TEXT)")
    con.executemany("INSERT INTO faltantes (elemento,tags_desejadas,uso,status) VALUES (?,?,?,'faltando')", WISHLIST)
    con.commit(); con.close()
    with open(os.path.join(outdir, "catalogo.json"), "w", encoding="utf-8") as f:
        json.dump({"texturas": rows, "faltantes": [{"elemento": e, "tags_desejadas": t, "uso": u, "status": "faltando"} for e, t, u in WISHLIST]}, f, ensure_ascii=False, indent=1)
    write_gallery(os.path.join(outdir, "galeria.html"), rows)
    return rows


def write_gallery(path, rows):
    cards = []
    for r in rows:
        rel2 = "../../" + r["caminho_rel"]
        data_tags = html.escape(f"{r['nome']} {r['elemento']} {r['tags']} {r['estilo']} {r['condicao']}".lower())
        dim = f"{r['largura']}x{r['altura']}" if r["largura"] else "?"
        cards.append(f'<figure class="card" data-tags="{data_tags}"><img loading="lazy" src="{html.escape(rel2)}" alt="">'
                     f'<figcaption><b>{html.escape(r["nome"])}</b><br>{html.escape(r["elemento"])} · {dim}'
                     f'<br><span>{html.escape(r["tags"][:90])}</span></figcaption></figure>')
    falt = "".join(f"<tr><td>{html.escape(e)}</td><td>{html.escape(t)}</td><td>{html.escape(u)}</td></tr>" for e, t, u in WISHLIST)
    page = ("<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Catálogo de Texturas — UUH-TAPERA</title>"
            "<style>body{font-family:sans-serif;background:#181612;color:#eee;margin:16px} .grid{display:flex;flex-wrap:wrap;gap:10px}"
            ".card{width:180px;background:#242019;border-radius:8px;padding:6px} .card img{width:100%;height:120px;object-fit:cover;border-radius:4px}"
            "figcaption{font-size:11px;word-break:break-all} input,select{padding:6px;margin:4px} table{border-collapse:collapse} td,th{border:1px solid #555;padding:4px 8px;font-size:12px}</style></head><body>"
            "<h1>Catálogo de Texturas — UUH-TAPERA</h1>"
            f"<p>{len(rows)} texturas em assets/textures + {len(WISHLIST)} faltantes desejadas.</p>"
            "<input id='q' placeholder='buscar (ex.: tijolo periferia)...' size='40'><select id='el'><option value=''>todos elementos</option>"
            + "".join(f"<option>{html.escape(e)}</option>" for e in sorted({r['elemento'] for r in rows}))
            + "</select><div class='grid'>" + "\n".join(cards) + "</div>"
            "<h2>Faltantes desejadas (fila de geração)</h2><table><tr><th>elemento</th><th>tags desejadas</th><th>uso</th></tr>" + falt + "</table>"
            "<script>const q=document.getElementById('q'),el=document.getElementById('el');function f(){const a=q.value.toLowerCase(),e=el.value;"
            "document.querySelectorAll('.card').forEach(c=>{c.style.display=(!a||c.dataset.tags.includes(a))&&(!e||c.dataset.tags.includes(e))?'':'none'})}"
            "q.addEventListener('input',f);el.addEventListener('change',f);</script></body></html>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(page)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=os.path.join(".", "tools", "texture_catalog"))
    a = ap.parse_args()
    rows = build(a.root, a.out)
    from collections import Counter
    print("texturas catalogadas:", len(rows))
    print("por elemento:", dict(Counter(r["elemento"] for r in rows)))
    print("faltantes desejadas:", len(WISHLIST))
