# STATUS-DEV.MD — Handoff entre máquinas (UUH-TAPERA)

> **Para quem retomar em outra máquina (amanhã):** comece por este arquivo inteiro. Depois, no OpenCode, a ordem de arranque é a do `AMBIENTE-GAME-DEV.MD` **Seção 0, Caso A** (agora sim é Caso A: `CEREBRO/` e `.opencode/skills/` estão versionados) — ler `AGENTS.md` → `CEREBRO/STATUS_SESSAO.md` → `CEREBRO/CHECKLIST_PROJETO.md` → `CEREBRO/UPDATE.MD` e saudar o Mestre Éder como **CG999** com o ponto exato abaixo. Este arquivo não substitui o `CEREBRO/`; ele existe para a transferência de máquina (ambiente, downloads fora do git e armadilhas).
>
> **Data deste snapshot:** 2026-12-14 · **Repo:** https://github.com/ederspvg/UUH-TAPERA.git · **Branch:** `main`

---

## 0. Resumo em 30 segundos — onde paramos

* **Sprint 01:** `01.1` ✅ completa · `01.2` ✅ gerada e validada tecnicamente (**validação visual do Mestre Éder pendente** — artefatos no repo) · `01.3` **[~] parcial**: Clara revalidada tecnicamente (pipeline MPFB OK), **batch de personagens/criaturas pendente** e **áudio adiado** (ferramenta de geração do Mestre em melhoria).
* **Mapa:** revisto na **V8** (JSON canônico Passo G + `GDD-UUH-TAPERA/MAPA-REVISAO-V8.MD`); mapa HTML interativo corrigido e versionado na raiz (`mapa-interativo-tapera-para-reunioes-de-projeto.html`).
* **Referências:** pasta `REFERENCIAS-CONCEPT-ART/` criada e versionada, ainda **sem imagens** (só estrutura + README) — o Mestre depositará as refs de IA começando pela Clara.
* **Próximo passo exato:** (1) Mestre deposita refs da Clara em `REFERENCIAS-CONCEPT-ART/personagens/clara_lopez/` e conclui o Portão B visual da 01.2; (2) iteração de look da Clara (preto+cap × casual) cruzando refs × lore, com ajuste de orçamento de tris; (3) batch 01.3 restante (11 humanos + 8 criaturas) **sem áudio**; depois, com a ferramenta pronta, os 15 `.ogg`.

## 1. Estado do repositório

Últimos commits em `main` (= `origin/main` no snapshot):

```text
4f36cb0 docs: banco de referências concept-art + revalidação técnica da Clara (MPFB)
be58bf2 fix(mapa): corrige SyntaxError (continue em forEach) do mapa interativo V8
9ad8106 docs(mapa): revisão V8 - redistribuição de POIs, Ramal espalhado, vias, hidrografia e grafo subterrâneo (+ checkpoint 01.2)
a1ce1cd feat(sprint-01): gera artefatos 01.2 - 30 texturas, 5 terrenos, flora Sapling e 29 kits GLB
af1626f feat(sprint-01): completa 01.1 - tools/shaders extraidos, Input Map, pastas oficiais, MPFB2/Sapling no Blender
4ad7016 chore: regulariza ambiente (Godot 4.8, Blender no PATH, uv/Krita/GIMP/Audacity) + testes GUT smoke 2/2
e30f5f2 chore: bootstrap CG999 - AMBIENTE-GAME-DEV Seção 0 Caso B (CEREBRO, skills, agents, commands, plugin guard, opencode.json MCPs desativados)
```

O que está **no git** (transfere com clone): `AMBIENTE-GAME-DEV.MD`, `AGENTS.md`, `CEREBRO/` (memória CG999), `.opencode/` (skills/agents/commands/plugin + `godot-rules.md`), `opencode.json`, projeto Godot completo (`project.godot` 4.8, addons GUT/Terrain3D/godot_mcp, `tools/*.py`, shaders, assets da 01.1/01.2 + Clara canônica do spike), `GDD-UUH-TAPERA/` (GDD completo + mapa V8), `REFERENCIAS-CONCEPT-ART/` (estrutura) e o mapa HTML.

O que **não** está no git (só na máquina de hoje — refazer na outra, ver §2): binários/instaladores, packs do MPFB (336 MB), candidata da Clara em `temp_assets/spike/` (gitignored; renders comparativos estão lá), cache `.godot/`.

## 2. Preparar a outra máquina (checklist de ambiente)

### 2.1 Clone e arranque no OpenCode
```powershell
git clone https://github.com/ederspvg/UUH-TAPERA.git
cd UUH-TAPERA
```
Abra a pasta no OpenCode: ele lê `AGENTS.md` + `opencode.json` automaticamente. **Se o caminho do projeto na outra máquina for diferente de `D:\EDER\DEV\PROJETOS_GITHUB\UUH-TAPERA`**, ajuste `mcp.servers.godot-mcp.cwd` e `environment.GODOT_MCP_PROJECT_DIR` no `opencode.json` (hoje estão desativados com `disabled: true`, então não quebram nada — só corrigir se for reativar).

### 2.2 Ferramentas (versões-alvo e como foram instaladas aqui)
| Ferramenta | Versão usada | Instalação nesta máquina |
|---|---|---|
| **Godot** | **4.8.stable** (`4.8.stable.official.6b1d9928d`) | `winget install -e --id GodotEngine.GodotEngine` — atenção: se já houver 4.7.x no PATH (ex.: cópia em `%LOCALAPPDATA%\Programs\Godot\godot.exe`), o `godot` continua resolvendo a antiga; ali foi resolvido com hardlink do 4.8 sobre esse nome (fallback 4.7.2 preservado). Confira com `godot --version` = 4.8. Atalho do Windows pode apontar p/ o 4.7 — use o executável versionado do pacote winget. |
| **Blender** | **5.3.0** | Instalador oficial + pasta `C:\Program Files\Blender Foundation\Blender 5.3` no **PATH de usuário** (senão `blender` não resolve). |
| **Python** | 3.14.0 (+ `numpy 2.5.5`, `Pillow 13.0.0`, `scipy 1.18.1`) | `pip install numpy pillow scipy` |
| **FFmpeg** | 9.1 full (com `libvorbis`) | WinGet Links já estava no PATH; conferir `ffmpeg -encoders \| findstr libvorbis`. |
| **Git / Node** | Git 2.52 · Node 24/npx 11 | padrão |
| **uv/uvx** | 0.13.15 | `winget install -e --id astral-sh.uv` |
| Krita 5.3.5 / Audacity 4.0.2 / GIMP 3.2.4 | opcionais p/ Sprint 01 | `winget install -e --id KDE.Krita` · `--id Audacity.Audacity` · GIMP oficial. **Cuidado:** `bin` do Krita na frente do PATH sombreia o `ffmpeg` (o bundled dele não tem `libvorbis`) — colocar no fim do PATH. |

### 2.3 Extensões do Blender (MPFB + Sapling) — ordem que funciona
```powershell
# 1) Habilitar acesso online nas prefs (Blender 5.3: fica em preferences.system)
blender -b --python-exit-code 1 -P <script que faz: bpy.context.preferences.system.use_online_access=True; bpy.ops.wm.save_userpref()>
# 2) Sincronizar e instalar
blender --command extension sync
blender --command extension install mpfb
blender --command extension install sapling_tree_gen
# 3) HABILITAR persistente (instalar NÃO basta — ver [UPD-003]):
#    bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.mpfb") e idem sapling + save_userpref()
```
Detalhes e armadilhas (enable simples não carrega o MPFB em perfil novo; scripts se auto-habilitam em runtime) em `CEREBRO/UPDATE.MD [UPD-003]`.

### 2.4 Packs de assets do MPFB (fora do git — baixar de novo)
```powershell
# System Assets CC0 (267 MB) e hair02 CC-BY Elvaerwyn (69 MB), mirrors oficiais:
#   https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
#   https://files.makehumancommunity.org/asset_packs/hair02/hair02_ccby.zip
# Extrair AMBOS para: %APPDATA%\Blender Foundation\Blender\5.3\extensions\.user\blender_org\mpfb\data
```
Créditos: sistema = CC0/MakeHuman Community; cabelo `elvs_that_80s_babe_hair` = **CC-BY Elvaerwyn** (registrado também em `GDD-UUH-TAPERA/FERRAMENTAS.MD §1.1`). Sem esses packs, `gen_characters.py` cai no fallback orgânico — **não** promover resultado assim.

### 2.5 Verificação rápida (tudo tem de passar)
```powershell
godot --version                 # 4.8.stable...
blender --version               # 5.3.0 (via PATH)
python -c "import numpy,PIL,scipy; print('deps ok')"
godot_console --headless --import --quit        # exit 0 (use godot_console, não o godot GUI, em automação/script)
godot_console --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit   # GUT smoke: 2/2, exit 0
```
No Godot, a cena de inspeção do terreno é `scenes/TerrenoSpike_Z01.tscn` (cena principal): viewport 3D → `F` enquadra a seleção; **botão direito segurado + WASD/QE (Shift rápido)** voa; `Shift+botão do meio` faz pan. Os postes `PoleCentro` (vermelho)/`PoleCanto` (verde) são marcadores do spike S0.4 — dá para ocultar no olho do dock *Cena*; o colorido do terreno é `show_colormap` (debug), não textura final.

## 3. O que foi feito até aqui (2026-12-14, máquina atual)

1. **Bootstrap CG999 (Caso B real, não A):** o clone não tinha `CEREBRO/` — criado `AGENTS.md`, `CEREBRO/` completa, 1+6 skills, 3 agentes, 3 comandos, plugin guard e merge V2 do `opencode.json` (MCPs desativados = CLI leve). `[UPD-001]`
2. **Ambiente regularizado:** Godot 4.7.2→**4.8**, Blender no PATH, uv/Krita/Audacity instalados, GIMP no PATH; testes de versão/encode/GUT. `[UPD-002]`
3. **Sprint 01 — 01.1 ✅:** 7 `tools/*.py` + 4 shaders extraídos literalmente de `FERRAMENTAS.MD`; Input Map (14 ações); pastas oficiais; MPFB/Sapling instalados e habilitados persistentes. `[UPD-003]`
4. **Sprint 01 — 01.2 ✅ técnica / ⏳ visual do Mestre:** 30 texturas, 15 arquivos de terreno (5 zonas), flora 4 GLB (**Sapling real**), 29 GLB de kits; header GLB 33/33; import Godot exit 0; GUT 2/2. Pendência: avaliação estética do Mestre (texturas em `assets/textures`, splats em `assets/terrain`, GLBs no Godot/Blender).
5. **Mapa V8:** JSON canônico revisto (Passo G): nó NW, âncoras novas (Prefeitura, Museu Ferroviário, Fábrica, Galpão do Sindicato, Casa Solarengo, Drive-In…), **Ramal espalhado** (Casas de Máquinas e 4 núcleos de alojamentos ao longo dos 5 km; âncoras TR-01 preservadas — Alojamento nº8 `(41,25)`, Casa nº7 `44..49/38..44`), rede viária/hidrografia/grafo subterrâneo (26 nós/24 arestas) e tags em 34/34 POIs. Leitura: `GDD-UUH-TAPERA/MAPA-REVISAO-V8.MD`. `[UPD-004]`
6. **Mapa HTML interativo** gerado por IA (referência visual p/ reuniões de família/concept): corrigido erro de sintaxe (`continue`→`return`, linha 2508) e testado no browser; versionado na raiz. `[UPD-005]`
7. **Refs + Clara:** `REFERENCIAS-CONCEPT-ART/` criada (vazia de imagens); packs MPFB baixados/instalados; Clara **regenerada isolada** e comparada (candidata `temp_assets/spike/`: 12.669 tris, 53 ossos, 16 animações) — **não promovida** (look casual claro × preto+cap canônico; aguarda refs de IA). `[UPD-006]`

## 4. Próximo passo exato (nesta ordem)

1. **Mestre Éder:** depositar as refs de IA da Clara em `REFERENCIAS-CONCEPT-ART/personagens/clara_lopez/` (frente/perfil/3-4, rosto, cabelo, roupa) + concluir o Portão B visual da 01.2.
2. **CG999:** cruzar refs × lore da Clara (`LORE.MD`/`GDD.MD`) → iteração de look (preto+cap codificado no preset/script, não retoque manual perdido) + registrar a paleta/decisões em `CEREBRO/SPECS_ARTE.md`; afinar orçamento (total da Clara candidata: 12.669 tris > meta 10k do teste da 01.4 — reduzir decimate de roupas/cabelo).
3. **Batch 01.3 restante (sem áudio):** 11 humanos + 8 criaturas (`gen_characters.py --preset all` após a Clara aprovada), conferindo tris/animações por personagem contra suas pastas em `REFERENCIAS-CONCEPT-ART/`.
4. **Áudio (depois):** os 15 `.ogg` (`gen_audio.py`) só quando a ferramenta de geração do Mestre estiver pronta — não gerar antes.
5. Fechar o Sprint 01 na **01.4** (`tests/visual_audit.gd`, `AssetShowcase`, teste GUT de assets) — Portão A + Portão B, checkpoint e gate de push com o Mestre.

## 5. Armadilhas conhecidas (não redescobrir)

- **`godot.exe` (GUI) não bloqueia o shell** nem devolve exit/output com redirect — em automação use sempre `godot_console`. `[UPD-003]`
- **MPFB em perfil novo:** instalar a extensão não basta; precisa `addon_enable` + `save_userpref` (e `use_online_access` antes do `sync`). Sem packs CC0/CC-BY, nenhum humano sai decente.
- **Krita no início do PATH** sombreia o `ffmpeg` (bundled sem `libvorbis`) — `bin` do Krita só no fim do PATH.
- **`temp_assets/` não vai para o git:** candidata da Clara, renders comparativos e spikes moram lá. Para reproduzir amanhã: packs (§2.4) + `blender -b --python-exit-code 1 -P tools/gen_characters.py -- --preset clara_lopez --out temp_assets/spike`.
- **Terreno vermelho/verde no editor** é colormap de debug do Terrain3D (`show_colormap`), não o material final — visualização estética real só na vitrine da 01.4.
- **Mapa HTML é derivado:** fonte única = `GDD-UUH-TAPERA/mapa-level-design-tapera.json` (V8). Se o HTML divergir, o JSON vence.
- Push no Windows pode pedir `git -c http.sslBackend=openssl push` (SSL) — e **push só com aprovação explícita do Mestre Éder** (regra do `AGENTS.md`).

## 6. Mapa de arquivos-chave

| Arquivo | Papel |
|---|---|
| `AMBIENTE-GAME-DEV.MD` | Bootstrap universal do estúdio (Seção 0 = Caso A nesta retomada) |
| `STATUS-DEV.MD` (este) | Handoff entre máquinas |
| `CEREBRO/STATUS_SESSAO.md` | Checkpoint vivo do CG999 (ler primeiro no OpenCode) |
| `CEREBRO/CHECKLIST_PROJETO.md` / `UPDATE.MD` | Backlog SCRUM / log `[UPD-XXX]` |
| `GDD-UUH-TAPERA/STATUS.MD` | Painel do GDD (sprints/trilhas) — sincronizar ao fechar marcos |
| `GDD-UUH-TAPERA/mapa-level-design-tapera.json` + `MAPA-REVISAO-V8.MD` | Mapa canônico V8 + leitura humana |
| `REFERENCIAS-CONCEPT-ART/README.md` | Fluxo refs de IA × lore → assets |
| `mapa-interativo-tapera-para-reunioes-de-projeto.html` | Mapa interativo p/ reuniões (derivado do JSON) |
