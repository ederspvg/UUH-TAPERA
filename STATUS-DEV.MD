# STATUS-DEV.MD — Handoff entre máquinas (UUH-TAPERA)

> **Para quem retomar em outra máquina:** leia este arquivo, depois siga a **§3 Rotina pós-pull** abaixo. A ordem de arranque no OpenCode é a do `AMBIENTE-GAME-DEV.MD` Seção 0 Caso A: ler `CEREBRO/STATUS_SESSAO.md` → `CEREBRO/CHECKLIST_PROJETO.md` → `CEREBRO/REPO_GITHUB.md` → `CEREBRO/UPDATE.MD`, carregar a skill `cg999-gamedev-core` e saudar o Mestre Éder como CG999 com o ponto exato.
>
> **Este arquivo não é a fonte viva do estado** — ele é a foto de transferência entre máquinas. A fonte canônica é sempre `CEREBRO/` (`STATUS_SESSAO.md` = status do projeto; `UPDATE.MD` = log cronológico). Em divergência entre este snapshot e o `git log`, **vale o `git log`**.
>
> **Estrutura (desde 2026-12-17, [UPD-021]):** §1 Foto do projeto (snapshot curto e datado) · §2 Log de ambiente (append-only: o que mudou de máquina/instalação/regra) · §3 Rotina pós-pull (checklist imperativo) · §4 Máquina do zero (resumo; detalhe nos UPDs citados).
>
> **Snapshot:** 2026-12-17 · `origin/main = 6f74c9b` (commits locais de DevEx aguardando push aprovado — ver `git log`)

---

## §1 Foto do projeto (snapshot — fonte viva: `CEREBRO/STATUS_SESSAO.md`)

* **Onde paramos:** Sprint 01 — Fundação, Plugins & Oficina Cartoon Noir. `01.1` concluída; `01.2` gerada/validada tecnicamente (texturas, terrenos, flora, kits), **Portão B visual pendente** (validação do Mestre Éder); `01.3` em andamento `[~]`, **batch NÃO continua antes do gate visual** abaixo. Áudio `.ogg` adiado (API do MECHA-ORCHESTRA em revisão pelo Mestre).
* **Feito (personagens):** Clara (base canônica no repo; look preto+cap do spike S0.3 segue referência), Dimitri Guerra base regenerada com o exporter FBX corrigido (9.063 tris/53 ossos/16 anims), **Mamba Black final promovido** (mistura punk do acervo, 8.980 tris, [UPD-017]/[UPD-018]). Diretriz oficial semi-realista Graphic Novel/Noir por aproximação + shaders `uuh_noir_*` ([UPD-015]) — likeness se cobra em dossiê→preset→textura→shader, nunca em deformação da malha.
* **Gate visual pendente (decisão do Mestre Éder):** (1) Spike A iterações 1–3 (`modelo_xyz`, **não promovido**; evidências do gate versionadas em `evidencias/spike_modeloA/` — renders Blender frente/¾/costas/rosto/Walk/Crouch + cabelo anime iter.3 + showcase Godot) — aprovar a tecnologia p/ portar ao `gen_characters.py`, iterar mais, ou spike externo imagem→3D; (2) Clara/Dimitri sob a diretriz (Camadas 3/4: textura ink/painterly + `uuh_noir` via helper; outline só quando calibrado — inverted-hull em FBX skinnado fragmenta, bug registrado).
* **Próxima atividade exata:** a do checkpoint `CEREBRO/STATUS_SESSAO.md` campo "Próxima Atividade Exata" (manter sincronizada lá; aqui só o resumo).
* **Regra desta seção:** atualizar no encerramento de um marco de retomada (2–4 linhas + data/commit). Nunca copiar o detalhe do checkpoint para cá.

## §2 Log de ambiente (append-only — nunca reescrever entradas; só acrescentar datada, com a máquina)

* **[2026-12-14 · D:\EDER] Bootstrap + ambiente base ([UPD-001]/[UPD-002]):** Godot 4.8 (winget + hardlink `godot.exe`/`godot_console.exe` em `%LOCALAPPDATA%\Programs\Godot`; atalho do menu pode abrir 4.7 — usar o exe 4.8); Blender 5.3.0 no PATH de usuário; Krita 5.3.5/GIMP 3.2.4/Audacity 4.0.2 instalados, bin do Krita **no fim do PATH** (não sombrear o `ffmpeg`); Python 3.14.0 (numpy/Pillow/scipy); uv/uvx 0.13.15; Node 24/npx 11. *Outra máquina:* conferir sua auditoria própria (abaixo) — nada disso viaja no git.
* **[2026-12-14 · D:\EDER] 01.1 — MPFB/Sapling ([UPD-003]):** Blender 5.3 exige `preferences.system.use_online_access=True` + `extension sync/install` + **`addon_enable` persistente + `save_userpref()`** (enable simples não carrega em perfil novo). Automação Godot via **`godot_console`** (o GUI não bloqueia/retorna exit). *Outra máquina:* perfil novo do Blender = refazer a habilitação persistente antes de `gen_characters.py`/`gen_flora.py`.
* **[2026-12-15 · C:\DEV] Retomada ([UPD-008]):** Godot 4.8 via shim `C:\Users\eders\bin\godot.cmd`; Python 3.11.9; FFmpeg 9.1 OK; **Node/npx, Krita, GIMP e Audacity FORA do PATH** (pendência — instalar só sob autorização); gh logado (`ederspvg`). O bloco "Ferramentas Detectadas" do checkpoint é o desta auditoria C: — **não vale na D:** (e vice-versa).
* **[2026-12-16 · D:\EDER] Ambiente completo confirmado ([UPD-011] + spikes):** tudo presente (Godot 4.8 hardlink, Blender 5.3.0 MPFB/Sapling `(True,True)`, Python 3.14.0 deps OK, FFmpeg libvorbis, uv 0.13.15, Node 24.14.1); packs MPFB instalados (§2.1). Spikes A: targets granulares + `skin_paint` + MATFIX (Principled+TexImage) + exporter corrigido — tecnologia em `temp_assets/spike_modeloA/` (local, não viaja; evidências em `evidencias/`).
* **[2026-12-16 · C:\DEV] Diretriz + exporter ([UPD-015]):** pipeline FBX corrigido no gerador do repo (`bake_space_transform=False`, eixos `-Z/Y`, materiais canonizados + texturas embutidas): personagem em pé na Godot (Clara Y=1,54 m). *Vale p/ as duas:* todo FBX novo sai do gerador já atualizado via pull.
* **[2026-12-17 · D:\EDER] MCPs e caminhos ([UPD-019]/[UPD-020]):** `cwd`/`GODOT_MCP_PROJECT_DIR` do `godot-mcp` neutralizados p/ `"."` no `opencode.json` (sem caminho absoluto de máquina — fim do ping-pong C:/D:); **4/4 servidores `disabled:true`** — ativar só quando for usar, toggle temporário **não se commita**; `git`/`gh` via shell. *Outra máquina:* conferir o JSON, mas não "corrigir" caminho nenhum.
* **[2026-12-17 · ambas] Este arquivo ([UPD-021]):** `STATUS-DEV.MD` reestruturado em §1–§4 (foto + log + rotina pós-pull + rebuild); packs externos passam a ser inventariados em §2.1 com SHA-256 (decisão registrada no UPD). *Outra máquina:* nada a instalar por esta entrada além da §3.

* **[2026-12-17 · C:\DEV] Retomada pós-pull `f5b3902` (rotina §3):** import Godot exit 0 (avisos de UID das evidências/refs da outra máquina — inócuos, cache local regenera), GUT smoke 2/2, probe Blender processo novo MPFB/Sapling `(True,True)` + **12/12 assets** dos presets Clara/Dimitri/Mamba localizáveis; `opencode.json` conferido (cwd `"."`, 4/4 MCPs `disabled:true` — nada alterado). Instalações desta máquina: **GIMP 3.2.6** via winget (+bin no fim do PATH), **Node portátil oficial v26.15.1** em `%LOCALAPPDATA%\Programs\node-v26.15.1-win-x64` (+bin no fim do PATH; winget MSI foi cancelado no UAC da sessão do agente), **Audacity 3.7.5** já instalado → bin adicionado ao PATH de usuário (fim). **Krita pendente:** winget cancelado no UAC + URLs portáteis do KDE retornando 404 — instalar `KDE.Krita` pelo master na frente da máquina quando for pintar textura manual. Packs do Spike A (`suits01`/`bodyparts05`/`hair01`) seguem **ausentes aqui de propósito** até o gate visual — baixar pelo manifesto §2.1 (hash conferido) só se aprovados. Áudio: skill `mecha-orchestra-audio` + `SPECS_AUDIO.md` presentes no repo; MECHA-ORCHESTRA é projeto-irmão local (venv/própio), não instalado por este repo.

### §2.1 Manifesto de packs externos MPFB (não versionados — baixar do distribuidor oficial e conferir o hash)

> Os packs **não** estão no GitHub (limites de 100 MB/arquivo e inchaço permanente do histórico). Nesta máquina os zips originais estão em `%LOCALAPPDATA%\Temp\opencode\` (evidência local — não presumir na outra). **Destino de instalação em qualquer máquina:** extrair para `%APPDATA%\Blender Foundation\Blender\5.3\extensions\.user\blender_org\mpfb\data\` (os assets se mesclam nas categorias `skins/`, `clothes/`, `hair/` etc.). **Fonte oficial:** páginas de asset packs do MakeHuman (`static.makehumancommunity.org/assets/assetpacks.html`; sistema em `.../assetpacks/makehuman_system_assets.html` — URLs lidas de `ui/weburls.py` do MPFB instalado, linhas 10/14). Créditos/licenças detalhados: `LICENSES-TERCEIROS.MD`.

| Arquivo (nome exato do zip) | Licença / autor | Tamanho | SHA-256 (conferido 2026-12-17 na D:) | Usado em |
| :--- | :--- | :--- | :--- | :--- |
| `makehuman_system_assets_cc0.zip` | CC0 / MakeHuman Community | ~267 MB | `B542127A8E25547C7C29C19F2D1D2ADB9A664C80396ECD694095DBC8028A0107` | Base de todas as gerações MPFB (skins, roupas, cabelos, sapatos) |
| `hair02_ccby.zip` | CC-BY / Elvaerwyn | ~68 MB | `C681E5EFD37DF4007A52253A8D071AEDBFE3B614F199D8DAE4AE76D5BD7D95C9` | Cabelos do pack — ex.: Clara (`elvs_that_80s_babe_hair`) |
| `suits01.zip` | CC0 / Margaret Toigo | ~40 MB | `2B1D8676F3863B188E9EEA98C1D8F234543D54C440E791D92B819F8EE1861F19` | Terno do Spike A (local, não promovido) |
| `bodyparts05.zip` | CC0 | ~6 MB | `262BBA42246F85B2A91F493DD920296B258A3B4544EB495C91C4D08E57C528FD` | Experimentos Spike A (local) |
| `hair01.zip` | CC0 (`learning_anime_hair`) | ~217 MB | `49445D69848A313EC41A9970F6A0FE4BCF925C9F1C6EF40A76F119C2E07940C9` | Cabelo anime do Spike A iter.3 (local, não promovido) |

*Validar após instalar:* probe `AssetService.find_asset_absolute_path` dos assets do preset pretendido (padrão de [UPD-006]: 6/6 localizados) — antes de gerar qualquer personagem.

## §3 Rotina pós-pull (checklist imperativo — executar após cada `git pull` em máquina já preparada)

1. `git status` + `git log --oneline -10`: conferir de onde veio e para onde vai; em divergência com o checkpoint, **vale o `git log`**. Nunca `git push` sem aprovação explícita do Mestre Éder.
2. Carregar a skill `cg999-gamedev-core`; ler `CEREBRO/STATUS_SESSAO.md`, `CEREBRO/CHECKLIST_PROJETO.md`, `CEREBRO/REPO_GITHUB.md`, `CEREBRO/UPDATE.MD` (só os [UPD-xxx] novos desde a última passagem); saudar como CG999 com última atividade + próxima exata.
3. **Reauditar as ferramentas DESTA máquina** (versões via PATH do registro: `godot --version`, `blender --version`, `python --version`, `git --version` + imports). O bloco "Ferramentas Detectadas" do checkpoint é o da outra máquina — nunca recitar como se fosse desta; discrepância vira nota datada (§2/checkpoint), não reescrita do bloco alheio.
4. `opencode.json`: conferir que parseia (JSON), que `cwd` segue `"."` (**não** trocar por caminho absoluto) e que os MCPs seguem `disabled:true`. Precisou de MCP? Ativar localmente, usar, desligar — sem commitar o toggle.
5. Godot (Portão A mínimo): `godot_console --headless --import` exit 0 + GUT smoke (`tests/test_spike_smoke.gd`) 2/2. FBX/PNG novo gera `.import` (inclusive em `evidencias/`) — conferir o `git status` resultante antes de qualquer commit.
6. Se o pull mexeu em `tools/*.py`: `python -m py_compile` nos arquivos alterados.
7. Se for gerar personagem/flora: probe Blender em processo novo — MPFB/Sapling `(True,True)` e assets dos presets localizáveis (§2.1). Faltou pack? Baixar pelo manifesto (hash + destino), nunca presumir que "veio no pull".
8. `temp_assets/` **não viaja no Git**: spikes, candidatos e renders locais de uma máquina não existem na outra. Evidência de gate versionada mora em `evidencias/`; o resto se regenera pelos scripts versionados.
9. Registrar a retomada: novo `[UPD-xxx]` no `CEREBRO/UPDATE.MD` (índice + detalhe), nota datada em `CEREBRO/STATUS_SESSAO.md` (última atividade; corrigir "Último Commit" se defasado), item no `CHECKLIST_PROJETO.md`. Entrada nova no §2 deste arquivo **só** se algo de ambiente tiver mudado de fato.
10. Se algum item acima falhar: diagnosticar na raiz, registrar no UPD correspondente e só então retomar a tarefa de jogo. Não pular direto para código sem passar por esta rotina.

## §4 Máquina do zero (resumo — detalhe vinculante nos UPDs citados)

1. Instalar Godot **4.8** (winget `GodotEngine.GodotEngine` + hardlink console — [UPD-002]), Blender 5.3.0 no PATH, Python 3.14 + numpy/Pillow/scipy, FFmpeg 9.1, uv/uvx, Node (só se for reativar MCP node); bin do Krita **no fim** do PATH ([UPD-002]).
2. Blender: `use_online_access` + `extension sync` + instalar `mpfb`/`sapling_tree_gen` + **habilitação persistente** + salvar prefs ([UPD-003]).
3. Baixar os packs do §2.1 (hash conferido) p/ o user-data do MPFB ([UPD-006]).
4. Clonar o repo, abrir o projeto na Godot 4.8, rodar a §3 inteira (import + GUT) e só então trabalhar.
