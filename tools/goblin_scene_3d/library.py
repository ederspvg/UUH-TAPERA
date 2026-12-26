#!/usr/bin/env python3
"""
GOBLIN-SCENE-3D — biblioteca de schemas em SQLite (indice derivado dos JSONs).

Os JSONs em schemas-scene-models/ (+ EXAMPLE) sao a FONTE versionada;
o .db e derivado (rebuild com `cli.py index`) e fica fora do Git.
"""
import hashlib
import json
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMAS_DIR = os.path.join(HERE, "schemas-scene-models")
EXAMPLE = os.path.join(HERE, "EXAMPLE-SCHEMA-SCENE-MODEL-3D.JSON")
DB = os.path.join(HERE, "library.db")


def _fontes():
    out = []
    if os.path.exists(EXAMPLE):
        out.append(EXAMPLE)
    if os.path.isdir(SCHEMAS_DIR):
        for f in sorted(os.listdir(SCHEMAS_DIR)):
            if f.lower().endswith(".json"):
                out.append(os.path.join(SCHEMAS_DIR, f))
    return out


def index_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS schemas(
        modelo_id TEXT PRIMARY KEY, titulo TEXT, categoria TEXT, arquivo TEXT,
        pecas INTEGER, materiais INTEGER, sha256 TEXT, validacao TEXT)""")
    con.execute("DELETE FROM schemas")
    n = 0
    from schema import summarize, validate_modelo
    for path in _fontes():
        try:
            raw = open(path, "rb").read()
            data = json.loads(raw.decode("utf-8"))
        except Exception as e:
            print(f"[lib] ignorado (leitura): {os.path.basename(path)}: {e}")
            continue
        crit, warn = summarize(validate_modelo(data))
        con.execute("INSERT OR REPLACE INTO schemas VALUES (?,?,?,?,?,?,?,?)",
                    (data.get("modelo_id", "?"), data.get("titulo", ""), data.get("categoria", ""),
                     os.path.basename(path), len(data.get("pecas", [])), len(data.get("materiais", [])),
                     hashlib.sha256(raw).hexdigest()[:16], f"crit={crit} warn={warn}"))
        n += 1
    con.commit()
    con.close()
    return n


def search(q):
    if not os.path.exists(DB):
        index_db()
    con = sqlite3.connect(DB)
    cur = con.execute("SELECT modelo_id, titulo, categoria, pecas, validacao FROM schemas "
                      "WHERE lower(modelo_id) LIKE ? OR lower(titulo) LIKE ? OR lower(categoria) LIKE ? "
                      "ORDER BY modelo_id", (*([f"%{q.lower()}%"] * 3),))
    rows = cur.fetchall()
    con.close()
    return rows


def list_all():
    return search("")
