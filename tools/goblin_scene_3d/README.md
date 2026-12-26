# GOBLIN-SCENE-3D — gerador local de pecas/kits de cenario 3D (UUH-TAPERA)

> Versao local (dentro deste repo) da Forja 3D do **GOBLIN-SCENE-STUDIO**
> (`github.com/ederspvg/GOBLIN-SCENE-STUDIO`, do Mestre). **Sem nuvem**: roda
> nesta maquina, versionado junto com o jogo, reutilizavel em projetos futuros.
> Padrao operacional = MECHA-ORCHESTRA: **CLI e o caminho** (headless,
> deterministico, zero-token); MCP/API e opcional e so por maquina (v2).

## O que e

Pipeline em tres estagios, cada um barato no seu eixo:

1. **Schema da peca** (`ModeloJson` portado do Studio, ver `schema.py`):
   um objeto de cena decomposto em **pecas** reais (cama = pernas + estrado +
   cabiceira + colchao + travesseiros + coberta; pneu = borracha + aro +
   calota + parafusos + eixo), cada uma com primitiva, dimensoes em metros,
   material, articulacao e **guia-de-encaixe** (`encaixe`: alvo + face +
   offset + modo). Molde completo em `EXAMPLE-SCHEMA-SCENE-MODEL-3D.JSON`.
2. **Biblioteca de schemas**: JSONs congelados em `schemas-scene-models/`
   (versionados) + indice SQLite derivado (`library.db`, fora do Git,
   reconstruido com `index`). Fonte unica dos modelos — gerar cena nova e
   montar pecas da biblioteca, **sem IA e sem tokens**.
3. **Builder deterministico** (`build_glb.py`, Blender headless): le schema,
   monta o GLB com um no por peca (nome = id da peca), materiais do schema
   (incl. emissivo p/ neon) e imprime medicoes (pecas/triangulos/bounds).

Quem escreve o schema (uma vez por peca; depois e gratis para sempre):
- **Gemini do Mestre**: `cli.py prompt "<spec>"` imprime o prompt de
  arquiteto/engenheiro; `cli.py generate "<spec>"` chama o Gemini com a chave
  do Mestre (leitura via `gen_image_gemini.load_gemini_key`, nunca imprime a
  chave), salva + valida + indexa.
- **CG999 (eu)**: gero o JSON na mao, economico, quando o Gemini estiver
  esgotado — mesmo contrato, mesmo validador.

## Convencoes (fixadas)

- Metros; origem no centro do modelo no piso (`y=0`); **Y cima, Z profundidade, frente +Z** (Godot).
- `posicao_m` = centro da peca; `dimensoes_m = [largura_x, altura_y, profundidade_z]`
  (cilindro/cone: `[diametro, altura, diametro]`; torus: `[diam_externo, diam_tubo, diam_externo]`).
- Conversao Godot→Blender no builder: `(x, -z, y)`; rotacao `[rx, ry, rz]`(Godot) → Euler Blender `(rx, -rz, ry)`.
- Primitivas v1: `box` (com bevel), `cylinder`, `cone`, `sphere`, `torus`, `plane`, `prism`.
  `arch`/`lathe`/`extrude` caem em aproximacao **com aviso impresso** (v2 refina).
- Nomes/textos de decals sempre **ficticios** (nada de marca/caso real no jogo).

## Uso

```powershell
python tools/goblin_scene_3d/cli.py validate tools/goblin_scene_3d/EXAMPLE-SCHEMA-SCENE-MODEL-3D.JSON
python tools/goblin_scene_3d/cli.py index
python tools/goblin_scene_3d/cli.py search cama
python tools/goblin_scene_3d/cli.py build tools/goblin_scene_3d/schemas-scene-models/cama_casal_padrao_v1.json temp_assets/goblin_scene_3d/cama.glb --render temp_assets/goblin_scene_3d/cama.png
python tools/goblin_scene_3d/cli.py prompt "pneu aro 15 completo: borracha com banda, aro, calota, 5 parafusos, eixo"
python tools/goblin_scene_3d/cli.py generate "cama de solteiro de madeira simples 0,88x1,88 m"
```

Regras de promocao (anti-mentira): GLB so vale apos **medicao** (builder imprime
pecas/triangulos/bounds) + **render/print** conferido; asset so entra em
`assets/models/` apos essa conferencia, com SHA registrado no CEREBRO.

## Mapa do caminho (proximo)

1. **Pecas-heroi na biblioteca**: cama (feita), roda/pneu, porta, janela,
   escada, lustre, estante, telhado — cada uma 1 schema congelado.
2. **Montador de kits** (evolucao do GoblinConstructor): le kits (lista de
   pecas + paredes com vaos) e bakeia GLB por kit (casa de suburbio tipo-1...).
3. **Bake procedural da cidade**: le o canonico (8.884 lotes com `tipo_lote`/
   `predios`), escolhe kit por lote, bakeia celulas p/ o CityStreamer.
4. **MCP opcional** (so por maquina, nunca commitado): espelha os comandos da
   CLI (validate/search/build) — padrao MECHA.

Orcamentos (a fixar no spike do primeiro kit): teto de triangulos por
categoria de peca e LOD baixo/medio/alto por distancia; luz real so perto do
jogador (neon de cidade = material emissivo).
