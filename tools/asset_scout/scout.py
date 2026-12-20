#!/usr/bin/env python3
"""Asset Scout v2 — catálogo local de assets MPFB/MakeHuman com busca por referência.

Modos:
  python tools/asset_scout/scout.py [--port 8765] [--root CAMINHO_DATA_MPFB ...]
      Sobe a galeria (assets instalados + catálogo remoto se a base existir).
  python tools/asset_scout/scout.py --build-catalog [--packs a,b,c]
      (Re)constrói a base SQLite local (catalog.db) varrendo as páginas oficiais
      de asset packs do makehumancommunity (nome/tipo/autor/licença/thumb/zip).
      Não baixa malhas — só metadados e URLs; miniaturas entram em cache sob demanda.

Chave Gemini (opcional): variável GOOGLE_API_KEY/GEMINI_API_KEY no ambiente ou no
arquivo .env ao lado deste script (ver .env.example; .env é gitignored).
"""
import argparse
import base64
import hashlib
import io
import json
import os
import re
import sqlite3
import urllib.request
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "catalog.db"
CACHE_DIR = HERE / "cache" / "thumbs"
STATIC_BASE = "https://static.makehumancommunity.org"
PACKS_INDEX = STATIC_BASE + "/assets/assetpacks/index.html"
CATEGORIES = ["hair", "clothes", "eyebrows", "eyelashes", "eyes", "skins", "teeth", "tongue"]
INDEX: list[dict] = []
ROOTS: list[Path] = []


def load_dotenv() -> None:
    env_file = HERE / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def api_key() -> str:
    return os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""


def default_roots() -> list[Path]:
    appdata = os.environ.get("APPDATA", "")
    cand = Path(appdata) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
    roots = [cand] if cand.is_dir() else []
    extra = os.environ.get("ASSET_SCOUT_ROOTS", "")
    for p in extra.split(os.pathsep):
        if p.strip() and Path(p.strip()).is_dir():
            roots.append(Path(p.strip()))
    return roots


def build_local_index(roots: list[Path]) -> list[dict]:
    items: list[dict] = []
    for root in roots:
        for cat in CATEGORIES:
            cdir = root / cat
            if not cdir.is_dir():
                continue
            for child in sorted(cdir.iterdir()):
                if child.is_dir():
                    files = sorted(f.name for f in child.iterdir() if f.is_file())
                    thumb = next((f for f in child.iterdir() if f.is_file() and f.suffix == ".thumb"), None) or \
                            next((f for f in child.iterdir() if f.is_file() and f.suffix.lower() in (".png", ".jpg")), None)
                    items.append({
                        "id": f"{cat}/{child.name}",
                        "category": cat,
                        "name": child.name,
                        "root": root.name,
                        "source": "local",
                        "pack": "",
                        "license": "local",
                        "files": files[:24],
                        "thumb": f"/thumb?path={thumb}" if thumb else "",
                        "_thumb_path": str(thumb) if thumb else "",
                    })
                elif child.suffix.lower() in (".mhclo", ".mhmat"):
                    items.append({
                        "id": f"{cat}/{child.stem}",
                        "category": cat,
                        "name": child.stem,
                        "root": root.name,
                        "source": "local",
                        "pack": "",
                        "license": "local",
                        "files": [child.name],
                        "thumb": "",
                        "_thumb_path": "",
                    })
    return items


# ---------------------------------------------------------------- catálogo remoto
class _PackPageParser(HTMLParser):
    """Extrai linhas da tabela de assets de uma página de pack."""

    def __init__(self):
        super().__init__()
        self.rows: list[list[str]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None
        self._img: str | None = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "tr":
            self._row = []
            self._img = None
        elif tag == "td" and self._row is not None:
            self._cell = []
        elif tag == "img" and self._row is not None and a.get("src"):
            self._img = a["src"]

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data.strip())

    def handle_endtag(self, tag):
        if tag == "td" and self._cell is not None and self._row is not None:
            txt = " ".join(t for t in self._cell if t).strip()
            self._row.append(txt)
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append([self._img or ""] + self._row)
            self._row = None


def fetch_text(url: str, timeout: int = 60) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "asset-scout/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def map_category(type_txt: str, pack: str, name: str) -> str:
    blob = f"{type_txt} {pack} {name}".lower()
    if "eye" in blob:
        return "eyes"
    if "hair" in blob:
        return "hair"
    if "skin" in blob:
        return "skins"
    if "eyebrow" in blob:
        return "eyebrows"
    if "eyelash" in blob or "lash" in blob:
        return "eyelashes"
    if "teeth" in blob or "tooth" in blob:
        return "teeth"
    if "tongue" in blob:
        return "tongue"
    if "pose" in blob:
        return "poses"
    if "target" in blob or "bodypart" in blob or "deform" in blob:
        return "targets"
    if "material" in blob:
        return "materials"
    return "clothes"


def build_catalog(only_packs: list[str] | None = None) -> dict:
    index_html = fetch_text(PACKS_INDEX)
    packs = sorted(set(re.findall(r'href="/assets/assetpacks/([a-z0-9_]+)\.html"', index_html)))
    packs = [p for p in packs if p not in ("index", "faq") and not p.startswith("release_")]
    if only_packs:
        packs = [p for p in packs if p in only_packs]
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE remote_assets (pack TEXT, name TEXT, type TEXT, category TEXT, author TEXT, license TEXT, thumb_url TEXT, page_url TEXT, zip_url TEXT)")
    total = 0
    for pack in packs:
        page_url = f"{STATIC_BASE}/assets/assetpacks/{pack}.html"
        try:
            html = fetch_text(page_url, timeout=90)
        except Exception as e:
            print(f"[catalog] falha {pack}: {e}")
            continue
        zip_m = re.search(r"https?://files2?\.makehumancommunity\.org/asset_packs/" + re.escape(pack) + r"/[^\"'\s]+\.zip", html)
        zip_url = zip_m.group(0) if zip_m else ""
        parser = _PackPageParser()
        try:
            parser.feed(html)
        except Exception:
            pass
        n = 0
        for row in parser.rows:
            # formato: [thumb_src, type, thumbcell, name, author, source, license]
            if len(row) < 4:
                continue
            thumb_src, typ, name = row[0], row[1], row[3] if len(row) > 3 else ""
            if not name or name.lower() in ("asset name", "name"):
                continue
            author = row[4] if len(row) > 4 else ""
            lic = row[6] if len(row) > 6 else (row[5] if len(row) > 5 else "")
            from urllib.parse import urljoin
            thumb_url = thumb_src if thumb_src.startswith("http") else urljoin(page_url, thumb_src)
            con.execute(
                "INSERT INTO remote_assets VALUES (?,?,?,?,?,?,?,?,?)",
                (pack, name, typ, map_category(typ, pack, name), author, lic, thumb_url, page_url, zip_url),
            )
            n += 1
        con.commit()
        total += n
        print(f"[catalog] {pack}: {n} assets")
    con.close()
    return {"packs": len(packs), "assets": total, "db": str(DB_PATH)}


def load_remote_index() -> list[dict]:
    if not DB_PATH.is_file():
        return []
    local_names = {it["name"].lower() for it in INDEX}
    out = []
    try:
        con = sqlite3.connect(DB_PATH)
        for pack, name, typ, cat, author, lic, thumb_url, page_url, zip_url in con.execute(
                "SELECT pack,name,type,category,author,license,thumb_url,page_url,zip_url FROM remote_assets"):
            installed = name.lower() in local_names
            if installed:
                continue
            if thumb_url and not thumb_url.startswith("http"):
                from urllib.parse import urljoin
                thumb_url = urljoin(page_url, thumb_url)
            out.append({
                "id": f"remote/{pack}/{name}",
                "category": cat,
                "name": name,
                "root": pack,
                "source": "local" if installed else "remote",
                "pack": pack,
                "license": lic,
                "type": typ,
                "author": author,
                "page_url": page_url,
                "zip_url": zip_url,
                "files": [],
                "thumb": f"/thumb-remote?url={thumb_url}" if thumb_url else "",
                "_thumb_url": thumb_url,
                "_thumb_path": "",
            })
        con.close()
    except Exception:
        return []
    return out


def ensure_thumb_file(item: dict) -> str:
    if item.get("_thumb_path") and Path(item["_thumb_path"]).is_file():
        return item["_thumb_path"]
    if item.get("source") == "remote" and item.get("_thumb_url"):
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha1(item["_thumb_url"].encode()).hexdigest()[:20]
        dest = CACHE_DIR / (h + ".png")
        if not dest.is_file():
            try:
                req = urllib.request.Request(item["_thumb_url"], headers={"User-Agent": "asset-scout/2.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    dest.write_bytes(r.read())
            except Exception:
                return ""
        item["_thumb_path"] = str(dest)
        return str(dest)
    return item.get("_thumb_path", "")


def contact_sheets(cands: list[dict], per_sheet: int = 16, cell: int = 160) -> list[bytes]:
    from PIL import Image, ImageDraw

    sheets = []
    for start in range(0, len(cands), per_sheet):
        batch = cands[start:start + per_sheet]
        cols = 4
        rows = (len(batch) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell, rows * (cell + 22)), (24, 24, 28))
        draw = ImageDraw.Draw(sheet)
        for i, c in enumerate(batch):
            x, y = (i % cols) * cell, (i // cols) * (cell + 22)
            draw.rectangle([x, y, x + cell - 1, y + cell + 21], outline=(90, 90, 100))
            draw.text((x + 4, y + cell + 4), f"#{start + i} {c['name']}"[:26], fill=(230, 230, 230))
            tp = ensure_thumb_file(c)
            if tp and Path(tp).is_file():
                try:
                    t = Image.open(tp).convert("RGB")
                    t.thumbnail((cell - 8, cell - 8))
                    sheet.paste(t, (x + 4, y + 4))
                except Exception:
                    pass
        buf = io.BytesIO()
        sheet.save(buf, format="PNG")
        sheets.append(buf.getvalue())
    return sheets


def gemini_call(api_key: str, parts: list[dict]) -> dict:
    body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.2}}
    model = os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key=" + api_key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.load(resp)


def gemini_dossier(api_key: str, ref_b64: str, ref_mime: str) -> dict:
    data = gemini_call(api_key, [
        {"text": (
            "Analise esta folha de referência de personagem e devolva SOMENTE JSON com as categorias de assets "
            "do MakeHuman/MPFB necessárias e palavras-chave visuais curtas por categoria, ex.: "
            "{\"hair\": \"short wavy dark red\", \"clothes\": \"black leather jacket cargo pants boots\", "
            "\"eyes\": \"brown\", \"keywords\": [\"jacket\",\"boots\",\"pixie\"]}"
        )},
        {"inline_data": {"mime_type": ref_mime, "data": ref_b64}},
    ])
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {}


def gemini_rank(api_key: str, ref_b64: str, ref_mime: str, cands: list[dict]) -> list[dict]:
    parts = [
        {"text": (
            "Você é um diretor de arte técnico. A primeira imagem é a folha de referência de um personagem. "
            "As imagens seguintes são montagens de miniaturas de assets rotulados (#número nome). "
            "Para CADA categoria presente nas montagens, ranqueie os 3 assets mais parecidos com a referência "
            "(silhueta, cor, material, comprimento). Responda SOMENTE JSON: "
            "{\"rankings\": [{\"category\": \"...\", \"picks\": [{\"index\": 0, \"why\": \"...\"}]}]}"
        )},
        {"inline_data": {"mime_type": ref_mime, "data": ref_b64}},
    ]
    for png in contact_sheets(cands):
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(png).decode()}})
    data = gemini_call(api_key, parts)
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    m = re.search(r"\{.*\}", text, re.S)
    parsed = json.loads(m.group(0)) if m else {"rankings": []}
    out = []
    for rank in parsed.get("rankings", []):
        picks = []
        for p in rank.get("picks", []):
            idx = int(p.get("index", -1))
            if 0 <= idx < len(cands):
                c = cands[idx]
                picks.append({"asset": c["id"], "source": c.get("source", ""), "pack": c.get("pack", ""), "why": str(p.get("why", ""))[:200]})
        out.append({"category": rank.get("category", ""), "picks": picks})
    return out


def pick_candidates(category: str, dossier: dict, pool: list[dict], cap: int = 96) -> list[dict]:
    cands = pool
    if category:
        cands = [c for c in cands if c["category"] == category]
    if not cands:
        cands = pool
    # filtro por palavras do dossiê (nome/categoria/pack), instalados primeiro
    words = []
    for v in dossier.values():
        if isinstance(v, str):
            words += [w for w in re.findall(r"[a-zà-ÿ]{4,}", v.lower())]
    if words:
        def score(c):
            blob = f"{c['name']} {c['category']} {c.get('pack','')}".lower()
            return sum(1 for w in words if w in blob)
        ranked = sorted(cands, key=lambda c: (-score(c), c.get("source") != "local"))
        top = ranked[:cap]
        if any(score(c) > 0 for c in top):
            return top
    return sorted(cands, key=lambda c: (c.get("source") != "local", c["name"]))[:cap]


HTML = """<!doctype html><meta charset=utf-8><title>Asset Scout v2 — UUH-TAPERA</title>
<style>body{font-family:system-ui;background:#111318;color:#e8e8e8;margin:16px}
input,select,button{background:#22262e;color:#eee;border:1px solid #444;border-radius:6px;padding:6px 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-top:12px}
.card{background:#1a1e26;border-radius:8px;padding:6px}.card img{width:100%;height:110px;object-fit:contain;background:#0c0e12}
.card .n{font-size:12px;word-break:break-all}.card .c{font-size:11px;color:#9db4d8}
.badge{display:inline-block;font-size:10px;padding:1px 6px;border-radius:8px;background:#2b4a2b;color:#cfe8cf}
.badge.remote{background:#4a3a1a;color:#ffe1a8}.badge.local{background:#1e3a2b;color:#b8e8c8}
pre{background:#1a1e26;padding:10px;border-radius:8px;overflow:auto}</style>
<h2>Asset Scout v2 — catálogo MakeHuman (local + remoto)</h2>
<div>
 <input id=q placeholder="buscar (nome/categoria/pack)..." size=32>
 <select id=cat><option value="">todas</option></select>
 <button id=go>Buscar</button>
 <span id=count></span>
</div>
<div style="margin-top:10px">
 <label>Referência (folha do personagem): <input type=file id=ref accept="image/*"></label>
 <label>Categoria p/ ranking: <select id=rcat><option value="">(dossiê auto)</option></select></label>
 <button id=rank>Ordenar por referência (Gemini)</button>
 <span id=st></span>
</div>
<pre id=out style="display:none"></pre>
<div class=grid id=grid></div>
<script>
const grid=document.getElementById('grid'),out=document.getElementById('out');
let items=[];
fetch('/api/index').then(r=>r.json()).then(d=>{items=d.items;
 document.getElementById('count').textContent=d.items.length+' assets (local+remoto) · raízes: '+d.roots.join(', ');
 const cats=[...new Set(items.map(i=>i.category))].sort();
 const sel=document.getElementById('cat'),rsel=document.getElementById('rcat');
 cats.forEach(c=>{const o=document.createElement('option');o.value=c;o.textContent=c;sel.appendChild(o);
  const o2=document.createElement('option');o2.value=c;o2.textContent=c;rsel.appendChild(o2);});
 render(items);});
function render(list){grid.innerHTML='';for(const it of list.slice(0,800)){
 const d=document.createElement('div');d.className='card';
 const badge=it.source=='local'?'<span class="badge local">instalado</span>':'<span class="badge remote">remoto:'+(it.pack||'')+'</span>';
 d.innerHTML=(it.thumb?`<img src="${it.thumb}" loading="lazy">`:'<div style="height:110px"></div>')
  +`<div class=n>${it.name}</div><div class=c>${it.category} · ${it.license||''}</div>${badge}`;
 grid.appendChild(d);}}
document.getElementById('go').onclick=()=>{
 const q=document.getElementById('q').value.toLowerCase(),cat=document.getElementById('cat').value;
 render(items.filter(i=>(!cat||i.category==cat)&&(!q||i.id.toLowerCase().includes(q))));};
document.getElementById('rank').onclick=async()=>{
 const f=document.getElementById('ref').files[0],st=document.getElementById('st');
 if(!f){st.textContent='selecione a imagem de referência';return;}
 st.textContent='consultando Gemini (dossiê + ranking)...';
 const buf=new Uint8Array(await f.arrayBuffer());
 let bin='';for(let i=0;i<buf.length;i+=0x8000)bin+=String.fromCharCode.apply(null,buf.subarray(i,i+0x8000));
 const r=await fetch('/api/rank',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({image:btoa(bin),mime:f.type||'image/png',category:document.getElementById('rcat').value})});
 const d=await r.json();st.textContent='';
 out.style.display='block';
 out.textContent=d.error?('Erro: '+d.error):JSON.stringify({dossie:d.dossier,rankings:d.rankings},null,2);};
</script>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/index":
            self._json({"items": [{k: v for k, v in it.items() if not k.startswith("_")} for it in INDEX],
                        "roots": [str(r) for r in ROOTS]})
        elif self.path.startswith("/thumb?path="):
            from urllib.parse import unquote, urlparse, parse_qs
            p = Path(unquote(parse_qs(urlparse(self.path).query).get("path", [""])[0]))
            try:
                data = p.read_bytes()
                mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception:
                self.send_response(404)
                self.end_headers()
        elif self.path.startswith("/thumb-remote?url="):
            from urllib.parse import unquote, urlparse, parse_qs
            url = unquote(parse_qs(urlparse(self.path).query).get("url", [""])[0])
            try:
                CACHE_DIR.mkdir(parents=True, exist_ok=True)
                dest = CACHE_DIR / (hashlib.sha1(url.encode()).hexdigest()[:20] + ".png")
                if not dest.is_file():
                    req = urllib.request.Request(url, headers={"User-Agent": "asset-scout/2.0"})
                    with urllib.request.urlopen(req, timeout=60) as r:
                        dest.write_bytes(r.read())
                data = dest.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/api/rank":
            self._json({"error": "rota desconhecida"}, 404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode() or "{}")
        key = api_key()
        if not key:
            self._json({"error": "sem GOOGLE_API_KEY/GEMINI_API_KEY (ambiente ou tools/asset_scout/.env) — busca textual apenas (campo buscar)."}, 400)
            return
        category = str(payload.get("category", "") or "")
        try:
            dossier = {}
            if not category:
                dossier = gemini_dossier(key, payload.get("image", ""), payload.get("mime", "image/png"))
            pool = [it for it in INDEX if it.get("thumb") or it.get("_thumb_url")]
            cands = pick_candidates(category, dossier, pool, cap=96)
            rankings = gemini_rank(key, payload.get("image", ""), payload.get("mime", "image/png"), cands)
            self._json({"dossier": dossier, "candidates": len(cands), "rankings": rankings})
        except Exception as e:
            self._json({"error": str(e)[:300]}, 500)


def main():
    global INDEX, ROOTS
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--root", action="append", default=[], help="raiz extra de dados (repetível)")
    ap.add_argument("--build-catalog", action="store_true", help="reconstrói a base SQLite do catálogo remoto")
    ap.add_argument("--packs", default="", help="limita o build a estes packs (separados por vírgula)")
    args = ap.parse_args()
    ROOTS = default_roots() + [Path(r) for r in args.root if Path(r).is_dir()]
    INDEX = build_local_index(ROOTS)
    if args.build_catalog:
        only = [p.strip() for p in args.packs.split(",") if p.strip()] or None
        stats = build_catalog(only)
        print("CATALOG:", stats)
        return
    INDEX = INDEX + load_remote_index()
    print(f"Asset Scout v2: {len(INDEX)} assets (local+remoto) de {[str(r) for r in ROOTS]}; chave Gemini: {'sim' if api_key() else 'nao'}")
    print(f"Abra http://127.0.0.1:{args.port}")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
