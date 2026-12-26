#!/usr/bin/env python3
"""Grava no canonico os POIs institucionais propostos na prancha SW (UPD-224).

Idempotente: pula lote ja vinculado ou nome ja existente. Le
data/prancha_sw.json (campo poi_proposta) + canonico, anexa em
locais_camada_0/espacos_publicos_e_interesse_urbano e regrava o canonico.
Uso: python tools/nomear_instituicoes_sw.py [--dry-run]
"""
import argparse, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(ROOT, "GDD-UUH-TAPERA", "mapa-level-design-tapera.json")
FUNCAO = {
    "escola": "Escola municipal do bairro; ensino fundamental, refeitorio e patio interno.",
    "igreja": "Paroquia do bairro; culto, salao paroquial e assistencia a comunidade.",
    "posto_saude": "Unidade basica de saude do bairro; consultas, vacinacao e curativos.",
    "teatro_ativo": "Teatro do bairro; espetaculos e ensaios comunitarios.",
    "teatro_abandonado": "Teatro desativado; plateia e palco abandonados, uso marginal.",
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    prancha = json.load(open(os.path.join(ROOT, "data", "prancha_sw.json"), encoding="utf-8"))
    props = [r for r in prancha["lotes"] if r.get("poi_proposta")]
    d = json.load(open(CANON, encoding="utf-8"))
    esp = d["locais_camada_0"]["espacos_publicos_e_interesse_urbano"]
    nomes = {str(e.get("nome", "")).strip().lower() for e in esp}
    linked = set()
    def walk(o):
        if isinstance(o, dict):
            ev = o.get("endereco_vinculado")
            if isinstance(ev, dict) and ev.get("lote_id") is not None:
                linked.add(ev["lote_id"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(d)
    novos = []
    for r in props:
        if r["lote_id"] in linked or r["poi_proposta"].strip().lower() in nomes:
            print("pula (ja existe):", r["lote_id"], r["poi_proposta"])
            continue
        cx, cy = r["centroide"]
        novos.append({
            "id": f"LOC_SW_INST_{r['lote_id']}",
            "nome": r["poi_proposta"],
            "setor": "SETOR_SW",
            "x_range": [int(cx // 50), int(cx // 50)],
            "y_range": [int(cy // 50), int(cy // 50)],
            "z": 0,
            "funcao": FUNCAO.get(r["tipo_lote"], "Equipamento institucional do bairro."),
            "endereco_vinculado": {"lote_id": r["lote_id"], "rua": r["rua"], "numero": r["numero"],
                                   "bairro": r["bairro"], "area_m2": r["area_m2"], "tipo_lote": r["tipo_lote"]},
            "coordenada": [int(cx // 50), int(cy // 50), 0],
            "tags_v8": ["instituicao", r["tipo_lote"], "superficie"],
            "acesso_v8": "publico",
            "nomeacao": "proposta aprovada pelo Mestre (UPD-224, GF2)",
        })
    print(f"propostas: {len(props)} | novos a gravar: {len(novos)}")
    for n in novos:
        print(" GRAVA:", n["endereco_vinculado"]["lote_id"], n["nome"])
    if a.dry_run:
        print("dry-run: canonico NAO alterado")
        return
    esp.extend(novos)
    with open(CANON, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print("canonico regravado com", len(novos), "POIs novos")

if __name__ == "__main__":
    main()
