# Texturas + decals — onibus_rodoviario_t1_v1 (GOBLIN-SCENE-3D)

> Lista para geracao (Gemini do Mestre). Salvar com **estes nomes exatos** em
> `tools/goblin_scene_3d/texturas-onibus-t1/` (ou no GOBLIN-ASSETS avisando o caminho).
> Estetica alvo: suburbio brasileiro gasto, pintura semi-realista com leve tinta
> (diretriz do jogo) — nada de marca/texto real; textos dos decals sao ficticios.
> Regra tecnica: texturas de material = **tileaveis/sem emenda** quando indicado;
> decals = **PNG transparente** (alpha), sem fundo.

## Materiais (12) — texturas

| # | Arquivo | Material / pecas | Tam. | Prompt (colar no gerador) |
|:-:|---|---|---:|---|
| T01 | `pintura_creme_albedo.png` (+normal/rough da T02) | pintura_creme — saia, caixa superior, teto | 1024² | "seamless texture, aged cream painted metal bus body panels, subtle panel seams and rivets, light rust streaks running down, dust and road grime heavier at the bottom, scuffed worn paint, flat even lighting, top-down orthographic texture only, no object, no background" |
| T02 | `pintura_creme_normal.png` / `pintura_creme_roughness.png` | idem (derivadas podem ser geradas pelo CG999 a partir da T01) | 1024² | "seamless normal map of aged painted metal panels with seams, dents and surface bumps, neutral lighting" / "grayscale roughness map, worn painted metal, rougher at seams and bottom" |
| T03 | `faixa_azul_albedo.png` | faixa_azul — frisos laterais | 1024×256 | "seamless horizontal stripe texture, deep worn blue painted metal band, chipped paint revealing primer, scratches, dust, flat lighting, straight horizontal band filling the frame edge to edge" |
| T04 | `vidro_fume_albedo.png` | vidro — janelas, parabrisa, portas | 1024² | "dark smoked bus glass texture, subtly reflective, faint interior darkness behind the tint, light rain streaks and dust, a few fine scratches, flat even lighting, full-frame glass surface, no frame, no scenery" |
| T05 | `borracha_pneu_albedo.png` | borracha — pneus (lateral+banda) | 1024² | "seamless tire tread texture, chunky worn bus tire tread blocks with dust embedded, dark rubber, sidewall scuffs, top-down flat texture, no wheel, no background" |
| T06 | `borracha_pneu_normal.png` | idem | 1024² | "seamless normal map of worn tire tread blocks, chunky geometric tread pattern, neutral lighting" |
| T07 | `metal_claro_albedo.png` | metal_claro — aros, tanque, moldura | 1024² | "seamless brushed steel texture, light scratches, brake dust stains, dull worn metal surface, flat lighting" |
| T08 | `cromado_albedo.png` | cromado — calotas | 512² | "scratched chrome texture, dull reflective metal with fine circular scratches and dull patches, flat lighting, full frame" |
| T09 | `metal_escuro_albedo.png` | metal_escuro — chassi, grade, degraus | 1024² | "seamless rusty dark underbody metal texture, heavy rust, oil stains, mud splatter, worn industrial metal, flat lighting" |
| T10 | `plastico_preto_albedo.png` | plastico_preto — para-choques, espelhos | 1024² | "seamless black textured plastic texture, fine grain, scuffs and sun fading, dull worn bumpers plastic, flat lighting" |
| T11 | `farol_lente_albedo.png` | farol — farois + neblina (emissivo no material) | 512² | "headlight lens texture close-up, ribbed prismatic glass lens pattern, slightly yellowed aged lens, flat lighting, full frame circle pattern" |
| T12 | `lanterna_lente_albedo.png` | lanterna_vermelha — lanternas traseiras | 512² | "red bus tail light lens texture, segmented ribbed red plastic lens, slightly faded, flat lighting, full frame" |
| T13 | `seta_lente_albedo.png` | seta_ambar — setas | 512² | "amber indicator light lens texture, ribbed orange plastic lens, flat lighting, full frame" |
| T14 | `letreiro_led_albedo.png` | letreiro_ambar — letreiro de destino | 1024×256 | "bus destination sign LED dot matrix texture, black background, amber orange dot-matrix text reading TAPERA in capital letters, glowing dots, flat front view filling the frame" |

Opcionais (lift visual barato, se o gerador permitir lote):
| T15 | `pintura_creme_marcas.png` | pintura_creme — manchas de ferrugem escorrida p/ decal de sujeira | 1024² | "transparent rust streaks and grime drips decal texture on transparent background, vertical weather streaks, worn brown rust and dark dirt, alpha edges soft" |

## Decals (PNG transparente, texto ficticio)

| # | Arquivo | Tipo / alvo (peca do schema) | Tam. | Prompt |
|:-:|---|---|---:|---|
| D01 | `placa_traseira.png` | placa → `saia_inferior` (traseira) | 512×128 | "Brazilian style license plate, white background, dark blue text TAPERA 3D26, fictional plate, flat front view, transparent margins, no car, no background" |
| D02 | `logo_expresso_tapera.png` | logo → `saia_inferior` (laterais, espelhar) | 1024² | "fictional vintage bus company emblem, circular badge with stylized wings, text EXPRESSO TAPERA curved, navy blue and cream colors, worn painted logo, transparent background, flat vector style" |
| D03 | `numero_frota_214.png` | numeracao → `porta_dianteira_b` + traseira | 512² | "bold fleet number decal 214, navy blue stencil numbers on transparent background, worn scratched paint letters, flat" |
| D04 | `embarque_porta.png` | placa → `porta_central_b` (acima da porta) | 512×256 | "small worn sign decal, cream background, navy text EMBARQUE, scratched enamel sign, transparent edges, flat front view" |
| D05 | `destino_lateral.png` | placa → `caixa_superior` (janela do motorista) | 512×256 | "small destination sign decal, black background, amber dot-matrix text RODOVIARIA, glowing dots, transparent edges, flat front view" |
| D06 | `faixa_publicitaria.png` | pintura → `saia_inferior` (lateral baixa) | 2048×256 | "fictional faded side advertisement painted on bus panel, cream background, navy text VISITE A SERRA DE TAPERA, worn peeling paint, transparent edges, long horizontal banner, flat" |
| D07 | `emblema_grade.png` | emblema → `grade_frontal` | 256² | "circular chrome vehicle badge emblem, stylized T wings monogram, fictional, on transparent background, flat front view metal emblem" |
| D08 | `advertencia_degrau.png` | pintura → `degrau_dianteira`/`degrau_central` (topo) | 512×256 | "worn yellow and black diagonal hazard stripes texture for a bus step edge, scuffed paint, transparent edges, flat top view" |

## Notas de montagem (CG999)
- T01/T03/T07/T09/T10 tileaveis; T04 vidro NAO tileavel critico (mancha unica ok).
- Normais/roughness que voce nao gerar, eu derivo localmente (make_texture_maps) a partir do albedo.
- Decals entram como planos alpha-scissor colados nas pecas-alvo (mesmo padrao dos decals 3D do projeto); texto sempre ficticio.
- Ao entregar, avise o caminho (pasta) — monto, bakeio, importo na cena da Rodoviaria e trago print p/ validacao.
