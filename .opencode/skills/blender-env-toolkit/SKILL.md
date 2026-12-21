---
name: blender-env-toolkit
description: Toolkit de ambientes no Blender para o UUH-TAPERA — interiores/blockout (Archimesh), scatter e arrays procedurais (BagaPie), fachadas modulares (Buildify), referência GIS (BlenderGIS/Blosm), geradores de prédios e props do BlenderKit, com exportação modular em GLB para a Godot. Carregar SOMENTE em tarefas de cenário, terreno, arquitetura ou props; nunca por padrão.
---

# Blender Env Toolkit — Cenários UUH (sob demanda)

> Carregar **apenas** ao planejar/gerar cenários, terrenos, prédios ou props no Blender. Não carregar em tarefas de personagem, áudio, UI ou código de gameplay. Nunca ativar MCP por causa desta skill: pipeline é **CLI/headless** (`blender -b --python-exit-code 1 -P ...`).

## 1. Regra de ouro (economia de tokens)

A economia **não** vem de listar ferramentas, e sim de: (a) matriz de decisão abaixo; (b) receitas CLI testadas; (c) probe medido na engine; (d) **nunca** afirmar "validado" sem evidência (log + GLB no disco + import/probe na Godot + print conferido).

Ordem de preferência em qualquer tarefa de ambiente:
1. **Generators próprios do projeto** (`tools/gen_terrain.py`, `tools/gen_architecture.py`, `tools/gen_flora.py`) — determinísticos, já validados.
2. **Extensões oficiais do Blender** instaladas e com spike headless registrado (ver §4).
3. **Candidatas** (Buildify, geradores genéricos, GIS aplicado, BlenderKit) — só entram após spike próprio com fonte/licença/versão registradas.

## 2. Matriz de decisão

| Tarefa | Primeira opção | Alternativa | Estado |
|---|---|---|---|
| Terreno de zona (heightmap+splat p/ Terrain3D) | `gen_terrain.py` | BlenderGIS **só referência** (ver §5) | validado |
| Flora (árvores/arbustos) | broadleaf low-poly própria (`broadleaf_tree_v1-3`, fundo) + Sapling/`fern_atlantic` (perto) | BagaPie scatter | validado [UPD-058] |
| Kits arquitetônicos simples (casca, cobertura, props) | `gen_architecture.py` (BMesh) | Buildify (fachadas) | validado / candidato |
| Interior blockout (paredes, portas, janelas, escadas) | Archimesh | BMesh manual em `gen_architecture.py` | spike oficial |
| Scatter (entulho, pedras, tábuas, mato, hera) | BagaPie (Scatter/Array) | Python `random` com seed em script próprio | spike oficial |
| Fachadas modulares (limpa ↔ deteriorada) | `gen_architecture.py` (`add_wall_openings` + UV box) | Buildify (dispensado por economia) | validado [UPD-057/058] |
| Vegetação urbana (hera, tufos, samambaias) | kits próprios com zonas de plantio (só solo/base/fenda) | BagaPie | validado [UPD-058] |
| Skyline/ruína distante low-poly | caixas + materiais próprios | Procedural/Abandoned City Generator | candidato, sem produto identificado |
| Props prontos de biblioteca | **só asset aprovado** (§6) | modelar em BMesh | travado por licença |

## 3. Pipeline obrigatório de exportação (GLB → Godot)

1. **Módulo, não cidade**: exportar kits/peças separadas; cidade/POI é montado e instanciado na Godot. Exceção: terreno fica no Terrain3D (heightmap/splat), nunca como GLB.
2. **Realizar antes de exportar**: aplicar Geometry Nodes (realize instances), aplicar modificadores (`export_apply=True` no glTF). Bake de textura **somente** quando a rede procedural não for portátil ou quando o mapa precisar viajar — nunca por reflexo; respeitar orçamento (texturas ≤512–1024 px, atlas quando repetido).
3. **Colisão por sufixo no nome do nó** (Godot 4): `-col` (malha de triângulos do próprio mesh), `-convcol` (convexo do mesh), `-colonly` (só colisão, sem visual), `-convcolonly` (primitiva de Empty: cubo→Box, esfera→esfera etc.). **Preferir primitivas** (`-convcolonly`) em paredes/props; `-col` só quando a forma exigir e o custo for medido.
4. **Instancing**: scatter denso vira `MultiMeshInstance3D` na Godot (1 mesh, N transforms), colisão separada e simples; agrupar por material para culling.
5. **Probe pós-import** (obrigatório): tris, bounds (m), nº de materiais/superfícies com albedo, nós de colisão presentes, exit 0 do `--import`. Sem probe, nada é "validado".

## 4. Spikes oficiais (Archimesh / BagaPie)

* Fontes oficiais: `extensions.blender.org` (Archimesh GPL-2+; BagaPie GPL-3+, compat. Blender 5.0+).
* Instalação: sincronizar repo `blender_org` e instalar o pacote; **registrar versãoExata** no log desta skill/UPDATE.
* Spike mínimo antes de usar em produção:
  1. Archimesh: `bpy.ops.mesh.archimesh_room(...)` (ou equivalente da versão) → parede com porta+janela → export GLB → import Godot.
  2. BagaPie: Scatter/Array via operador ou GeoPack em headless → realize instances → export GLB → import Godot.
* Se o operador não existir em headless ou falhar no 5.3: marcar **bloqueado**, registrar o erro literal e cair para BMesh/Python. Nunca maquiar.

## 5. GIS / BlenderGIS / Blosm — referência estrutural apenas

* Permitido: usar traçado/relevo real como **esqueleto de estudo**; a geometria final é fictionalizada (Tapera), sem nomes/lugares reais nos textos finais (regra do projeto) e com proveniência registrada.
* Cuidado: OSM = ODbL (atribuição/compartilhamento); Google 3D Tiles (Blosm) tem termos próprios — não redistribuir malha crua sem conferir. Terreno jogável continua sendo o do `gen_terrain.py`.

## 6. BlenderKit — somente asset aprovado

* Não é biblioteca FLOSS irrestrita: conta/serviço externo e **licença por asset**.
* Nenhum download sem registrar antes: URL do asset, autor, licença, tamanho e SHA-256 (mesmo regime dos packs MPFB). Baixado = ativo externo fora do Git; no repo ficam só manifesto+hash.
* Preferir sempre o kit próprio quando existir equivalente simples.

## 7. Buildify e geradores genéricos — candidatos

* Buildify (Geometry Nodes, fachadas modulares): ideia alinhada, mas é biblioteca antiga (era Blender 3.x); compatibilidade com 5.3 **não verificada**. Só entra após spike com a fonte/versão exatas registradas.
* "Procedural Building Generator"/"Abandoned City Generator": nomes genéricos com produtos distintos (alguns pagos). Sem produto identificado (URL+preço/licença+versão), ficam como categoria — nunca catalogar preço/compatibilidade presumidos.

## 8. Orçamentos (alvo aproximado, medir sempre)

* Kit arquitetônico típico: ≤ 8 mil tris; prop: ≤ 2 mil; ruína grande: ≤ 15 mil.
* Materiais por kit: ≤ 6; texturas ≤ 512 px (1024 só em fachada herói).
* Scatter: instâncias via MultiMesh, nunca milhares de nós individuais.

## 9. Registro

Toda adoção/ alteração de ferramenta entra em `CEREBRO/UPDATE.MD` (`[UPD-XXX]`) com: fonte oficial, versão, licença, comando CLI usado, arquivos gerados, probe na Godot e veredito honesto (validado/candidato/bloqueado). `git push` só com aprovação do Mestre.
