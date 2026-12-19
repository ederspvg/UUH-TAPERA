#!/usr/bin/env python3
"""Asset Scout — catálogo local de assets MPFB/MakeHuman com busca por referência.

Uso:
  python tools/asset_scout/scout.py [--port 8765] [--root CAMINHO_DATA_MPFB ...]

Indexa as categorias hair/clothes/eyebrows/eyelashes/eyes/skins/teeth/tongue
da raiz de dados do MPFB (thumbs + .mhclo/.mhmat) e serve uma galeria local.
Com GOOGLE_API_KEY (ou GEMINI_API_KEY) no ambiente, o upload de uma imagem de
referência usa o Gemini Vision para ranquear os assets mais parecidos
(montagens rotuladas das miniaturas). Sem chave: busca textual apenas.
Nada é enviado além das miniaturas dos candidatos e da imagem de referência.
A chave nunca é impressa nem salva em arquivo deste repo (só ambiente).
"""
import argparse
import base64
import io
import json
import os
import re
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CATEGORIES = ["hair", "clothes", "eyebrows", "eyelashes", "eyes", "skins", "teeth", "tongue"]
INDEX: list[dict] = []
ROOTS: list[Path] = []


def default_roots() -> list[Path]:
    appdata = os.environ.get("APPDATA", "")
    cand = Path(appdata) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
    roots = [cand] if cand.is_dir() else []
    extra = os.environ.get("ASSET_SCOUT_ROOTS", "")
    for p in extra.split(os.pathsep):
        if p.strip() and Path(p.strip()).is_dir():
            roots.append(Path(p.strip()))
    return roots


def build_index(roots: list[Path]) -> list[dict]:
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
                        "files": files[:24],
                        "thumb": f"/thumb?path={thumb}" if thumb else "",
                    })
                elif child.suffix.lower() in (".mhclo", ".mhmat"):
                    items.append({
                        "id": f"{cat}/{child.stem}",
                        "category": cat,
                        "name": child.stem,
                        "root": root.name,
                        "files": [child.name],
                        "thumb": "",
                    })
    return items


def contact_sheets(cands: list[dict], per_sheet: int = 16, cell: int = 160) -> list[bytes]:
    """Montagens rotuladas (PNG) das miniaturas p/ o Gemini comparar de uma vez."""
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
            if c.get("thumb_path"):
                try:
                    t = Image.open(c["thumb_path"]).convert("RGB")
                    t.thumbnail((cell - 8, cell - 8))
                    sheet.paste(t, (x + 4, y + 4))
                except Exception:
                    pass
        buf = io.BytesIO()
        sheet.save(buf, format="PNG")
        sheets.append(buf.getvalue())
    return sheets


def gemini_rank(api_key: str, ref_b64: str, ref_mime: str, cands: list[dict]) -> list[dict]:
    # anexa caminho absoluto da miniatura p/ as montagens (o item do catálogo guarda só a URL)
    for c in cands:
        c["thumb_path"] = c.get("_thumb_path", "")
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
    body = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.2}}
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + api_key
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    m = re.search(r"\{.*\}", text, re.S)
    parsed = json.loads(m.group(0)) if m else {"rankings": []}
    out = []
    for rank in parsed.get("rankings", []):
        picks = []
        for p in rank.get("picks", []):
            idx = int(p.get("index", -1))
            if 0 <= idx < len(cands):
                picks.append({"asset": cands[idx]["id"], "why": str(p.get("why", ""))[:200]})
        out.append({"category": rank.get("category", ""), "picks": picks})
    return out


HTML = """<!doctype html><meta charset=utf-8><title>Asset Scout — UUH-TAPERA</title>
<style>body{font-family:system-ui;background:#111318;color:#e8e8e8;margin:16px}
input,select,button{background:#22262e;color:#eee;border:1px solid #444;border-radius:6px;padding:6px 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin-top:12px}
.card{background:#1a1e26;border-radius:8px;padding:6px}.card img{width:100%;height:110px;object-fit:contain;background:#0c0e12}
.card .n{font-size:12px;word-break:break-all}.card .c{font-size:11px;color:#9db4d8}
pre{background:#1a1e26;padding:10px;border-radius:8px;overflow:auto}</style>
<h2>Asset Scout — catálogo MPFB/MakeHuman</h2>
<div>
 <input id=q placeholder="buscar (nome/categoria)..." size=32>
 <select id=cat><option value="">todas</option></select>
 <button id=go>Buscar</button>
 <span id=count></span>
</div>
<div style="margin-top:10px">
 <label>Referência (folha do personagem): <input type=file id=ref accept="image/*"></label>
 <button id=rank>Ordenar por referência (Gemini)</button>
 <span id=st></span>
</div>
<pre id=out style="display:none"></pre>
<div class=grid id=grid></div>
<script>
const grid=document.getElementById('grid'),out=document.getElementById('out');
let items=[];
fetch('/api/index').then(r=>r.json()).then(d=>{items=d.items;
 document.getElementById('count').textContent=d.items.length+' assets · raízes: '+d.roots.join(', ');
 const cats=[...new Set(items.map(i=>i.category))];
 const sel=document.getElementById('cat');cats.forEach(c=>{const o=document.createElement('option');o.value=c;o.textContent=c;sel.appendChild(o)});
 render(items);});
function render(list){grid.innerHTML='';for(const it of list.slice(0,600)){
 const d=document.createElement('div');d.className='card';
 d.innerHTML=(it.thumb?`<img src="${it.thumb}" loading="lazy">`:'<div style="height:110px"></div>')
  +`<div class=n>${it.name}</div><div class=c>${it.category} · ${it.files.slice(0,3).join(', ')}</div>`;
 grid.appendChild(d);}}
document.getElementById('go').onclick=()=>{
 const q=document.getElementById('q').value.toLowerCase(),cat=document.getElementById('cat').value;
 render(items.filter(i=>(!cat||i.category==cat)&&(!q||i.id.toLowerCase().includes(q))));};
document.getElementById('rank').onclick=async()=>{
 const f=document.getElementById('ref').files[0],st=document.getElementById('st');
 if(!f){st.textContent='selecione a imagem de referência';return;}
 st.textContent='consultando Gemini...';
 const buf=new Uint8Array(await f.arrayBuffer());
 let bin='';for(let i=0;i<buf.length;i+=0x8000)bin+=String.fromCharCode.apply(null,buf.subarray(i,i+0x8000));
 const r=await fetch('/api/rank',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({image:btoa(bin),mime:f.type||'image/png'})});
 const d=await r.json();st.textContent='';
 if(d.error){out.style.display='block';out.textContent='Erro: '+d.error;return;}
 out.style.display='block';out.textContent=JSON.stringify(d.rankings,null,2);};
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
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/api/rank":
            self._json({"error": "rota desconhecida"}, 404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode() or "{}")
        key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        if not key:
            self._json({"error": "sem GOOGLE_API_KEY/GEMINI_API_KEY no ambiente — busca textual apenas (campo buscar)."}, 400)
            return
        # candidatos: prioriza thumbs existentes (montagens legíveis), máx. 96
        cands = [it for it in INDEX if it.get("_thumb_path")][:96]
        try:
            rankings = gemini_rank(key, payload.get("image", ""), payload.get("mime", "image/png"), cands)
            self._json({"rankings": rankings})
        except Exception as e:
            self._json({"error": str(e)[:300]}, 500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--root", action="append", default=[], help="raiz extra de dados (repetível)")
    args = ap.parse_args()
    global INDEX, ROOTS
    ROOTS = default_roots() + [Path(r) for r in args.root if Path(r).is_dir()]
    INDEX = build_index(ROOTS)
    # caminhos absolutos das thumbs (uso interno das montagens; não expostos na API)
    for it in INDEX:
        if it.get("thumb"):
            from urllib.parse import unquote, urlparse, parse_qs
            it["_thumb_path"] = unquote(parse_qs(urlparse(it["thumb"]).query).get("path", [""])[0])
    print(f"Asset Scout: {len(INDEX)} assets de {[str(r) for r in ROOTS]}")
    print(f"Abra http://127.0.0.1:{args.port}")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
