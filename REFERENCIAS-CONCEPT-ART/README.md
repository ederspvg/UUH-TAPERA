# REFERENCIAS-CONCEPT-ART — Banco de referências visuais do UUH-TAPERA

> Pasta **versionada no GitHub** (decisão do Mestre Éder, 2026-12-14): as imagens aqui são a matéria-prima visual do jogo — geradas com IA generativa pelo Mestre (e, futuramente, pela família nas sessões de concept) — e serão **cruzadas com as descrições textuais/lore** (`GDD-UUH-TAPERA/LORE.MD`, `GDD.MD`, `TRILHAS.MD`) para derivar parâmetros concretos de produção: presets do MPFB2 (`tools/gen_characters.py`), primitivas/metaballs de criaturas, paleta e materiais (`CEREBRO/SPECS_ARTE.md`), shaders Cartoon Noir e kits de arquitetura (`tools/gen_architecture.py`).

## Estrutura

| Pasta | Conteúdo | Fonte canônica do texto |
|---|---|---|
| `personagens/<id>/` | Os 9 jogáveis: `clara_lopez`, `dimitri_guerra`, `mamba_black`, `luiz_nero`, `lucrecia_vasquez`, `raimundo_silva`, `sylvie_lenoir`, `samir_vasconcelos`, `kitsune_999` | `LORE.MD` + presets em `tools/gen_characters.py` |
| `npcs/` | `vigia`, `guarda_florestal`, `ermitao`, `morador_de_rua` | `GDD.MD` (Hub/Proibição), `TRILHAS.MD` |
| `inimigos/` | `faccao_sindicato`, `agentes_coletes`, `ameacas_humanas` | `TRILHAS.MD` (TR-09 e matriz de ameaças) |
| `criaturas/` | `vampiro_colonial`, `lobisomem`, `chupacabra`, `fantasmas`, `jacare_mutante`, `onca_sucuarana`, `homem_anfibio`, `cao_feral` | `TRILHAS.MD` §4 (matriz por território), `FERRAMENTAS.MD §6` |
| `ambientes-e-locais/` | `casarao_morro_velho`, `ramal_ferroviario`, `usina_atlantica`, `catacumbas`, `osasco_z01` | `mapa-level-design-tapera.json` + `MAPA-REVISAO-V8.MD` |
| `materiais-e-texturas/` | superfícies/props de referência (ferrugem, concreto, neon…) | `FERRAMENTAS.MD §2/§5`, `CEREBRO/SPECS_ARTE.md` |

## Convenção de nomes e proveniência

- Arquivos: `NN-descricao-curta--personagem-ou-elemento.png` (ex.: `01-clara-frente-rosto--clara_lopez.png`, `02-clara-perfil-cabelo-roxo--clara_lopez.png`). Numeração sequencial por pasta, sem espaços.
- Ao lado de cada imagem relevante, um `.txt` homônimo é bem-vindo com: ferramenta de IA usada, prompt essencial, data e a intenção (“rosto”, “silhueta”, “paleta”, “pose de referência”). Isso preserva a linhagem referência → asset.
- Imagens geradas por IA pelo Mestre/família são o material esperado aqui. Nada de boards de terceiros copiados sem registro de fonte/licença no `.txt` companheiro.

## Fluxo de trabalho (refs → asset)

1. Mestre/família gera e deposita as imagens nesta pasta.
2. O agente lê as imagens **junto** da descrição textual/lore do alvo.
3. O agente escreve o **dossiê textual** da referência (faixa etária, altura, biotipo/massa, estrutura facial, cabelo, paleta, camadas de roupa, acessórios), seleciona exaustivamente os assets do acervo MPFB2/Blender que melhor se adaptam e aplica os ajustes numéricos (preset MPFB `skin_mhmat`/`hair_asset`/`cloth_tint`/acessórios; paleta em `SPECS_ARTE.md`) — o asset gerado é uma **aproximação controlada**, nunca cópia da imagem.
4. Validação visual (Portão B) compara **silhueta/paleta/textura** do asset contra estas referências (não pixel-a-pixel) — divergências relevantes viram `[UPD-XXX]` em `CEREBRO/UPDATE.MD`.

Diretriz visual geral: `CEREBRO/SPECS_ARTE.md` (3D semi-realista Graphic Novel/Noir — textura 2D painterly com nanquim, shader `uuh_noir`, neon Osasco/Paranapiacaba Brasil) + `GDD-UUH-TAPERA/SKILL-CONCEPT-ART.MD`.
