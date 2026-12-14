# SPECS_ARTE.md — Especificação Técnica de Arte (CG999)

> **Status:** `[~]` Esqueleto inicial criado no Bootstrap Caso B (2026-12-14) a partir de `GDD-UUH-TAPERA/`.
> Falta detalhar/aprovar com o Mestre Éder — ver CHECKLIST_PROJETO.md item `0.2`.

## Visão estética (fontes)
* **Estilo:** Cartoon Noir Real — referências citadas no GDD: preto absoluto, neon (Osasco Cyberpunk), contorno fino, espírito *Wolf Among Us* / Gotham (`GDD-UUH-TAPERA/sprints/SPRINT-01.MD` Passo 4.3/4.4).
* **Renderer alvo:** `gl_compatibility` (`project.godot`), escala 3D 85% como fallback sancionado de performance (S0.4).

## A detalhar antes da produção de assets (item 0.2)
1. **Paleta hexadecimal oficial:** dominantes, sombras, luzes e acentos neon — `[ ]` definir com o Mestre.
2. **Iluminação & pós-processamento:** névoa, contraste, cel-shading/toon e contorno (*inverted hull* `0.008` citado no Sprint 01 vs. screen-space) — `[ ]` consolidar.
3. **Orçamento geométrico/texturas:** limites por personagem/prop (Sprint 01 cita humanos MPFB2 `<= 8k` tris; texturas Noir `512x512`), formatos (`.fbx` personagens, `.glb` kits, `.png`, `.ogg`) — `[ ]` consolidar de `FERRAMENTAS.MD`.
4. **Pipeline por tipo de asset:** Blender 5.3 + MPFB2/MakeHuman, Terrain3D, Sapling/flora procedural, Python (`numpy`/`Pillow`/`scipy`) para texturas/áudio, Krita/GIMP/Audacity quando instalados — `[ ]` consolidar de `FERRAMENTAS.MD`/`SKILL.MD`.

## Referências visuais (banco versionado)

* Pasta **`REFERENCIAS-CONCEPT-ART/`** na raiz (no git, decisão do Mestre Éder): imagens de IA generativa dele por personagem/NPC/inimigo/criatura/ambiente, cruzadas com a lore textual (`LORE.MD`/`GDD.MD`/`TRILHAS.MD`) para derivar presets e paleta. Convenções e fluxo em `REFERENCIAS-CONCEPT-ART/README.md`. A pasta estava vazia na criação (2026-12-14) — a Clara é o primeiro alvo de refs (`personagens/clara_lopez/`); o look final dela (preto+cap da canônica vs. casual azul da candidata regenerada `[UPD-006]`) será decidido contra essas refs.

## Evidências já commitadas (máquina original, não revalidadas em 2026-12-14)
* `assets/models/characters/clara_lopez.fbx` (S0.2/S0.3) e `assets/terrain/z01_data/` (9 regiões, S0.4) existem no repo.
* Shaders Noir (`toon_comic_noir`, `outline_inverted_hull`, `flashlight_cone`, `murky_water`) ainda **não** existem em `assets/shaders/` — pendência da `01.1`.
