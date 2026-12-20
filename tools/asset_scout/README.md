# Asset Scout v2 — catálogo local de assets MPFB/MakeHuman

App local para **mapear e encontrar assets** do ecossistema MakeHuman/MPFB:
acervo instalado nesta máquina + **catálogo remoto completo** (packs oficiais
do makehumancommunity) em base SQLite local, com ranking por imagem de
referência via Gemini (opcional).

## Rodar

```powershell
python tools/asset_scout/scout.py --port 8765
# abra http://127.0.0.1:8765
```

- Raiz padrão dos instalados: dados do MPFB
  (`%APPDATA%\Blender Foundation\...\mpfb\data`); extras via `--root CAMINHO`
  (repetível) ou `ASSET_SCOUT_ROOTS` (`;`-separado).
- Categorias dos instalados: `hair`, `clothes`, `eyebrows`, `eyelashes`,
  `eyes`, `skins`, `teeth`, `tongue` (pastas com `.thumb`/`.mhclo`/`.mhmat`).
- Itens remotos aparecem com selo `remoto:<pack>`; instalados com `instalado`.

## Base do catálogo remoto (SQLite local)

```powershell
python tools/asset_scout/scout.py --build-catalog            # todos os packs
python tools/asset_scout/scout.py --build-catalog --packs hair02,suits01
```

Varrendo `static.makehumancommunity.org/assets/assetpacks/`, o build guarda em
`tools/asset_scout/catalog.db` (gitignored): pack, nome, tipo, categoria,
autor, licença, URL da miniatura, página e URL do zip de download.
**Nenhuma malha é baixada no build** — miniaturas entram em cache sob demanda
(`tools/asset_scout/cache/`, gitignored) ao abrir a galeria/ranquear.
Baixar um pack continua sendo passo separado, com aprovação (licença + hash).

## Busca por referência (requer chave)

Copie `.env.example` para `.env` (mesma pasta, gitignored) e preencha:

```powershell
Copy-Item tools/asset_scout/.env.example tools/asset_scout/.env
# edite a linha GOOGLE_API_KEY=...
python tools/asset_scout/scout.py
```

Com `GOOGLE_API_KEY`/`GEMINI_API_KEY` (ambiente ou `.env`), envie a imagem da
folha: o Gemini gera um dossiê textual dela, o Scout filtra o catálogo
(categoria escolhida ou palavras do dossiê, máx. 96 candidatos com miniatura)
e ranqueia por categoria com justificativa — saída pronta para virar preset.
Sem chave: galeria + busca textual apenas (erro orientativo no ranking).

## Limites honestos

- O catálogo remoto espelha as **páginas oficiais de packs** (assets marcados
  “checked” pela comunidade); assets avulsos fora de packs não entram.
- O ranking é consulta visual sobre miniaturas: shortlist, não verdade —
  confirmar sempre no render do personagem (Portão B).
- Servidor em `127.0.0.1`; só saem da máquina a referência e as miniaturas
  dos candidatos enviados ao Gemini. A chave nunca é impressa nem commitada.
