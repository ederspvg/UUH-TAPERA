# SPECS_ARTE.md — Especificação Técnica de Arte (CG999)

> **Status:** Oficial — **Diretriz Técnica de Personagens 3D adotada em 2026-12-16** (prompt do Mestre Éder; substitui a tentativa de modelagem cartoon exagerada).
> **Stack:** Referência Visual → Tradução Textual → MakeHuman/MPFB2 → Blender → Krita/GIMP (Texturas 2D) → Godot Engine (Shaders & Scripts).
> Itens ainda pendentes de aprovação do Mestre: paleta hexadecimal completa (ver §6).

## 1. Visão estética — o "Pivô" visual

Os personagens deixam de buscar deformação geométrica *cartoon* pura e passam ao **3D Semi-Realista com Texturização e Shading 2D (Graphic Novel / Noir Estilizado)**:

* ***The Wolf Among Us* (Telltale):** linhas de nanquim (*ink lines*) na textura (vincos faciais, dobras, sombras duras) + contornos de silhueta;
* ***Arcane* (Fortiche):** morfologia humana sólida, superfícies *hand-painted/painterly*, sem poros fotorrealistas, luz/sombra esculpidas na textura;
* ***Tekken / The King of Fighters*:** biotipos marcantes, postura expressiva, cabelos em blocos estilizados, roupas de silhueta forte.

Cenário/ambiente mantém a mescla já aprovada: neon urbano em `Z01` (Osasco) e gótico tropical sombrio em `Z02–Z05`, em `gl_compatibility` com escala 3D 85% como fallback sancionado na Iris Xe (S0.4).

## 2. Tradução visual → texto → aproximação paramétrica (fluxo oficial de personagens)

1. **Dossiê descritivo textual** da referência: faixa etária, altura, biotipo/massa muscular, estrutura facial, corte/volume de cabelo, paleta de cores, camadas de roupa e acessórios.
2. **Seleção exaustiva de assets** no acervo local MPFB2/Blender (targets/morphs, roupas, cabelos, acessórios, skins) guiada pelo dossiê.
3. **Ajustes numéricos/paramétricos** (sliders morfológicos, escala, posição, rotação, tints sobre o diffuse) para chegar o mais perto possível do texto.
4. **Princípio da Aproximação:** o modelo é **sempre uma aproximação** da referência dentro das limitações do acervo/malha base — nunca cópia pixel-a-pixel. Divergências menores de corte de roupa/detalhe/caimento são absorvidas pela customização de malha/textura e compensadas na pintura 2D e no shader.

### Regras (NÃO/DEVE)

* **NÃO** deformar radicalmente cabeça, olhos ou membros para forçar proporção cartoon exagerada;
* **NÃO** usar textura fotorrealista de pele (poros/veias microscópicas) nem `Roughness` baixo em pele/tecidos comuns (aparência plástica);
* **DEVE** gerar o dossiê textual, mapear os assets disponíveis, aplicar os ajustes e exportar limpo para a Godot;
* **Formatos por tipo de asset (evidência da engine, prevalece sobre a menção genérica a GLB da diretriz):** personagens/criaturas *skinned* = **FBX** (o GLB reimportado deformava o binding do rig MPFB — provado no Spike S0.3/01.0); props/cenários estáticos = **GLB**.

## 3. Pipeline em 4 camadas

1. **Tradução + morfologia (MPFB2):** dossiê textual × busca exaustiva de assets × parâmetros de forma (altura, massa, proporções) — ver `tools/gen_characters.py` e `FERRAMENTAS.MD` §6.
2. **Higienização e UV (Blender):** malha limpa e animável, UV organizado para pintura 2D; morphs assadas na base antes do Decimate; orçamento Iris Xe (Decimate por preset).
3. **Textura 2D (Krita/GIMP/automação Pillow/numpy):** albedo com blocos de cor, transições controladas e **hachuras/ink lines** nos vincos/dobras; `Roughness` **0.7–0.95** em pele/tecidos foscos — valores baixos só onde há brilho real (metais, couro, olhos, superfícies úmidas). Tints multiplicativos sobre o diffuse do pack são a técnica padrão de paleta (preservam a textura).
4. **Shading/automação (Godot):** par `uuh_noir_*` (§4) aplicado em lote pelo helper `scripts/apply_uuh_noir_material.gd`.

## 4. Shader Godot (par canônico)

* `assets/shaders/uuh_noir_toon.gdshader` — Half-Lambert/Toon + Rim, `shadow_smoothness` típico **0.10–0.18** (leitura Arcane/Wolf Among Us sem virar desenho plano infantil);
* `assets/shaders/uuh_noir_outline.gdshader` — *inverted hull* como `next_pass` do material principal, `outline_width` típico **0.0015–0.004** conforme a escala do modelo;
* Aplicação em lote: `scripts/apply_uuh_noir_material.gd` (@tool: anexar à cena, ajustar exports, botão "Aplicar UUH Noir"; usa `set_surface_override_material`, não altera os recursos originais e copia albedo/roughness/normal/tint dos `StandardMaterial3D`);
* Os shaders legados `toon_comic_noir`/`outline_inverted_hull` permanecem no repo como histórico dos kits/cenas já montados — o par `uuh_noir_*` é o canônico para personagens novos (migração dos antigos é oportunística, sem retrabalho em massa).

## 4.1 Estudo WAU/Trollhunters → Godot 4.8 (2026-12-26, refs do Mestre)

Referências estudadas: prints de *The Wolf Among Us* (noite neon, dia exterior, interiores) + *Trollhunters* (colorido com sombras duras) + imagens aleatórias do mesmo idioma gráfico. Mapeamento traço → técnica (doc oficial `spatial_shader` 4.8):

| Traço da referência | Técnica Godot 4.8 no par canônico |
| :--- | :--- |
| Preto absoluto nas sombras profundas | `light()` customizado: `DIFFUSE_LIGHT` por luz; piso `shadow_floor=0.18` + `shadow_color` azul-violeta escuro (vec4 0.16,0.18,0.34 ≈ `#2E2E57`) |
| Blocos de cor viva, 2-3 tons por superfície | Rampa posterizada em `light()` (`diffuse_toon`) + `saturation_boost=1.12` no albedo (1.16 estourou telhado no pôr-do-sol — medido) |
| Contorno de silhueta nanquim | `uuh_noir_outline` inverted-hull via `next_pass`; largura por escala (personagem 0.0015-0.004; arquitetura futura ≥0.01) |
| Linha preta no terminador luz/sombra | Faixa de tinta (`ink_strength`/`ink_band_width`) sobre a transição da rampa |
| Hachura de HQ na sombra | Diagonal em espaço de tela (`hatch_fc`) multiplicando a luz, AA por `fwidth`; cruzada só no núcleo (`hatch_cross_strength`); fade 6-20 m (longe vira ruído) |
| Separação rim de luz na silhueta | Fresnel em `light()` (`rim_color/intensity/threshold`), quente no sol / ciano no neon — por material, não global |
| Sombras projetadas duras | `ATTENUATION` (shadow map) multiplica o difuso; rampa só pelo ângulo (senão o tom morre a poucos metros) |
| Clima, não só noite | Céu procedural + fog por horário na cena (sol/lua/neblina — item de cena, não de shader); dia sem fog |
| Sem estourar no sol forte | Joelho de luminância (`highlight_rolloff`) preservando o matiz; Compatibility não tem tonemap HDR útil p/ isto |

**Paleta de trabalho (amostragem visual das refs):** preto absoluto `#05060A` · sombra azul-violeta fria · meio-tom saturado do albedo · luz quente âmbar no sol / ciano-magenta no neon · acentos vivos (vermelho-coat, teal) mantidos pelo `saturation_boost`.

**Receita de aplicação (medida no A/B da rodoviária nova, UPD-240):**
* Personagens/vegetação/ônibus: par canônico atual (já validado em retratos/cenas).
* Arquitetura: **não** aplicar em lote cru — o teste colou telhado laranja-vivo à noite (persistiu com rim 0; suspeito specular/albedo sob práticas) e o terreno manchou. Entrada por superfície na passada de acabamento/GF5: prédios `rim_intensity ≤0.35`, `specular_intensity` baixa em telhados foscas, sem saturação extra em superfícies já intensas.
* Exclusões permanentes: terreno, ruas, água, vidro/decals/emissivos (o helper já pula transparentes; o builder pula glass/farol/letreiro).

## 5. Orçamentos

* Personagens: meta **≤10.000 tris totais** por modelo (probe na engine antes da promoção; peças fora do Decimate — cabelo/sobrancelha/cílios — contam no total);
* Texturas: `512×512` padrão (`1024×1024` só heightmaps/splats de terreno e peças-herói);
* Renderer `gl_compatibility` (Iris Xe), escala 3D 85% quando necessário (S0.4).

## 6. Paleta (defaults do shader — paleta oficial completa pendente do Mestre)

Defaults atuais do par `uuh_noir_*`, a confirmar/expandir para a paleta hex oficial (item `0.2` do checklist segue `[~]` só por este subitem):

* Sombra (`shadow_color`): `#1A1F2E` aprox. · Rim: `#40D9F2` aprox. · Outline: `#030304` aprox.
* Neon urbano (Z01) e verde-azul tropical sombrio (Z02–Z05) entram por **textura/luz da cena**, não por troca de shader.

## Spike A modelo_xyz — achados da máquina D: (2026-12-16, [UPD-012..014])

* **Referência-alvo do spike:** `modelo_3` (terno escuro, cabelo longo, proporções alongadas) — exploração de tecnologia, **não promovida e DESCARTADA pelo Mestre Éder em 2026-12-17** (renders de evidência em `evidencias/spike_modeloA/`; packs `suits01`/`bodyparts05`/`hair01` **não baixar** nesta máquina — só reavaliar se o Mestre reabrir a frente).
* **Packs testados:** `suits01_cc0` (CC0, Margaret Toigo — `toigo_male_suit_tie_and_jacket` aprovado no corpo) e `bodyparts05_cc0` (CC0 — `wdg_scruffy_beard` **rejeitado**: anel de bolhas; stubble pintado no diffuse foi o substituto). Na iteração 3, `learning_anime_hair` (CC0, 217 MB) foi baixado e aplicado (massa escura no ombro = silhueta do modelo_3).
* **Tecnologia validada no spike:** targets granulares do MPFB (`head-scale-*`, `chin-*`, `*-cheek-bones-*`, `lowerlegs-height-*`, `measure-waist/shoulder-*`) via `bulk_load_targets` antes do bake + `proportions` por preset + `skin_paint` em numpy (suavizar poros, repintar olhos no atlas, stubble) + **MATFIX** (reconstruir Principled+TexImage por slot resolveu o albedo de cabelo/sapatos/sobrancelhas/cílios no FBX — mesma causa-raiz encontrada nesta máquina no teste da Clara, [UPD-015]).
* **Limites registrados:** outline inverted-hull como `next_pass` fragmenta/blob em FBX skinnado (bug estrutural de skinning/escala, não largura — reproduzido nas duas máquinas); olhos convergentes com resíduo vermelho parcial (calibração de íris no atlas); tris finais 7.761 (≤10k) após `decimate_cloth .20` e remoção de brow/lash geométricas no spike.

## 7. Evidências e histórico da decisão

* Clara (S0.2/S0.3, máquina original): FBX vestida com rig correto — base do fluxo.
* Dimitri (2026-12-15, [UPD-009]/[UPD-010]): base MPFB gerada das fichas e iterada em 3 ciclos; resultado **reprovado visualmente pelo Mestre** sob a régua cartoon-exagerada. **Sob esta diretriz, o critério muda:** a base passa a ser lida como *aproximação* (silhueta/paleta/textura), e os refinamentos pendentes são de textura 2D (ink, tatuagem via diffuse, barba/cicatriz pintadas) + shader — não de deformação geométrica. A avaliação de modelo externo por imagem continua disponível como spike futuro com critérios (tris pós-decimate, deformação em poses, likeness lado a lado), mas **deixa de ser pré-requisito** para o batch `01.3`.
* Shaders 01.1 (`toon_comic_noir`, `outline_inverted_hull`, `flashlight_cone`, `murky_water`) existem em `assets/shaders/`; o par `uuh_noir_*` + helper foram criados em 2026-12-16 junto com esta diretriz.
