# MAPA-REVISAO-V8.MD — Revisão do Mapa de Level Design de Tapera (CG999)

> **Data:** 2026-12-14 · **Autor:** CG999 a pedido do Mestre Éder · **Base:** V7 (`mapa-level-design-tapera.json` + `mapa-level-design-tapera-V7.MD.docx`)
> **Fonte canônica continua sendo** `mapa-level-design-tapera.json` (agora **Passo G / V8**) — em divergência, o JSON prevalece (regra da `ESCOPO-GAME.MD`). O `.docx` V7 fica como snapshot histórico. Este arquivo é a leitura humana da revisão e a matéria-prima para visualizações (ex.: mapa HTML interativo).

## 1. Princípios da revisão (decisões do Mestre Éder)

1. **Manter o hub SW, criar o nó NW** — o cluster comercial do sul faz sentido (spawn na Rodoviária), mas ele não pode ser o único: nasce um nó urbano secundário no Centro Histórico/Parque Norte.
2. **Ramal espalhado** — Casas de Máquinas e alojamentos distribuídos ao longo dos 5 km da ferrovia: operários passavam dias na serra e precisavam dormir em vários pontos; as casas de máquina ficam **alinhadas à linha, mas afastadas** umas das outras.
3. **Micro-POIs antes de prédios novos** — bueiros, paradas, becos, clareiras e pontos de conversa preenchem vazios com custo baixo.
4. **Ruas, hidrografia e subterrâneo como dados** — camadas próprias no JSON (vias, pontes, rio/lagos, grafo de nós/arestas), não só texto corrido.
5. **Classificação em todo POI** — `tags_v8` + `acesso_v8` (`seguro`, `seguro_condicional`, `vigiado`, `condicional`, `abandonado`, `natural`) para filtros de mapa e regras de jogo.

## 2. Distribuição antes → depois (contado no JSON)

| Grupo | Antes (V7) | Depois (V8) |
|---|---|---|
| Comércios | 7 (todos SW; 6 em 2 fileiras `x15–18, y53–55`) | **11** (SW 9 + **NW 2**), espalhados pela malha `x14–29, y52–62` |
| Hospedagens | 6 (5 SW + 1 NW sem ponto/tarifa) | 6 (NW **georreferenciada e tarifada**: `[16,10]`, R$ 60) |
| Espaços públicos | 8 (SW 5 / NW 3) | **11** (SW 6 / NW 5: +Prefeitura, +Escola, +Fliperama) |
| Exploráveis | 2 mega-locais | **6** (+Drive-In, Casa Confiscada, Casa Solarengo, Galpão da Periferia) |
| POIs principais com posição+tags | com buracos (Lan House/Bares sem `coordenada`) | **34/34 posicionados e tagueados** |

## 3. Comércio redistribuído (malha `COM` do SW, `x14–29, y50–64`)

| Loja | Antes | Depois (V8) |
|---|---|---|
| Mercado & Empório | (15,53) | **(14,52)** — esquina da Rodoviária |
| Ferragens & Sobrevivência | (16,53) | (18,53) |
| Farmácia Central | (17,53) | **(21,53)** — meio da Av. Central |
| Eletrônicos, Áudio & Foto | (18,53) | **(26,54)** — junto ao Shopping |
| Lan House CyberTapera | (15,55) | (15,55) — mantida |
| Antiguidades & Penhores | (16,55) | **(29,52)** — ponta leste, caminho da Estação |
| Bares & Botecos | (17–18,55) | (19–20,56) |

**Novos comércios:** `COM_NW_PADARIA_CAFE_PARQUE` (21,19 — café/padaria do Parque Norte), `COM_NW_OFICINA_AUTOMOTIVA` (28,13 — Avenida Norte), `COM_SW_LAVANDERIA` (27,57 — lavanderia 24h), `COM_SW_LOJA_CARROS_USADOS` (29,62 — vitrine; veículo dirigível = pós-demo). Catálogos completos no JSON; nenhum preço/item V7 foi removido.

## 4. Âncoras novas e micro-POIs

**Cívicas/públicas (NW):** Prefeitura & Praça Cívica (`x21–24, y11–14`, bueiro ao −1), Escola Municipal (`x19–20, y12–13`), Fliperama Retro (`[22,57]`, sub-local do Shopping).
**Abandonadas/exploráveis:** Drive-In Desativado (`x30–33, y66–69`, tambor lacrado de TR), Casa Confiscada (`[8,62]`, lacres dos Coletes), **Casa Solarengo do Bosque Norte** (`x18–19, y20–23` — casa de veraneio do engenheiro do Ramal; menor e doméstica, sem usurpar o desafio do Casarão Z02), Galpão da Periferia Sul (`[31,71]`).
**Parques com sublocais:** Parque Norte → Lago (`x24–27, y18–20`, formaliza o “lago” já citado na V7), Coreto (`[23,22]`), Casa do Zelador abandonada (`[20,16]`, refúgio condicional). Parque Sul → Relógio da Matriz (`[24,69]`, POI C04.2), Quadra/Vestiários (`[21,68]`).
**Mata:** Clareira da Névoa/camping (`[61,18]`), Travessia do Córrego da Névoa (`[57,12]`), Mirante da Crista/camping (`[83,30]`), Ponto de Corda (`[86,36]`), Clareira da Garganta/camping (`[60,74]`), Lagoa da Garganta (`x64–66, y69–71`).

## 5. Ramal Ferroviário redesenhado — alinhado, mas espalhado

As **Casas de Máquinas** são os grandes galpões-oficina das locomotivas (fossos de inspeção, guindastes de contrapeso, tornos, caldeiras/tubulações de vapor e óleo): faziam-sentido em série ao longo da linha para atender composições em qualquer trecho. Na V8 elas ocupam a Faixa `x44–48` com **espaçamento** entre si (numeração histórica preservada na nº7 de TR-01):

| Casa | Y (células) | Papel V8 |
|---|---|---|
| nº 1 | 2–5 | Extremo norte selado, ponto avançado ao Casarão |
| nº 2 | 10–13 | Atende núcleo de alojamentos 1–3 |
| nº 3 | 20–23 | Junto ao núcleo do zelador (rota de trabalho do Zé) |
| **nº 7** | **38–44** | **Preservada**: oficina do incêndio + porão/cofre `serra-337` (TR-01) |
| nº 4 | 66–69 | Fecha o pátio pelo sul |
| nº 5 | 78–81 | Isolada rumo à Usina |
| nº 6 | 90–93 | Ponta sul degradada (candidata a “estação selada” de superfície) |

**Alojamentos** viram **4 núcleos de 3 unidades** (nº1–3 em `y8–11` incl. Máscara de Raposa no nº 3; nº4–6 em `y17–20`; **nº7–9 em `y23–26`, com o nº 8 preservado em `(41,25)`**; nº10–12 em `y70–73`) — dormir em vários pontos encurta travessias e cria refúgios condicionais ao longo do corredor. **Subáreas novas:** Museu Ferroviário na Estação Velha (`[42,48]`, de dia) + Relógio Parado (`[43,50]`), Galpão do Sindicato Ferro & Aço (`x46–49, y56–59`, TR-09, com túnel de desmanche), **Fábrica Desativada do Ramal Sul** (`x44–49, y82–87`), Torre de Vigia do Ramal (`[43,18]`, TR-10).

## 6. Rede viária (`rede_viaria_camada_0`)

Sete vias como waypoints de células: **Av. Central** (Rodoviária→Estação), **Av. do Ramal** (servidão N–S à ferrovia), **Centro Histórico**, **Estrada Cemitério→Casarão**, **Av. do Parque Norte**, **Perimetral Sul** e **Estrada da Usina** (via Ponte do Ramal). Três pontes (Ponte do Ramal `[51,53]`, Ponte da Perimetral Sul `[52,72]`, passagem ferroviária do rio `[45,81]`), **7 pontos de ônibus** e a rota circular (diurna + ramal ao Centro Histórico). Quatro becos/refúgios nomeados (Lavanderia, bastidores da Rodoviária, escadaria Cemitério→Parque, varanda da Casa Confiscada). Malha fina (lotes) segue para o Sprint 04.

## 7. Hidrografia (`hidrografia_camada_0`)

**Rio Tapera** (principal): nasce na encosta norte (`x~54`), desce o vale entre Ramal e encosta, cruza a ferrovia ao sul (`[45,81]`) e sai a oeste em `y~78`. **Tributários:** Córrego da Névoa, Córrego do Casarão→Lago do Parque Norte, Tributário do Parque Sul, Córrego da Garganta/Vertedouro da Represa. **Lagos:** Parque Norte, Parque Sul (Praça da Matriz) e Lagoa da Garganta; a **Represa da Usina** segue destaque do SE. Nota de honestidade: isto é desenho de dados — a calha no relevo atual é a do `gen_terrain` (o verde “rio” do spike é colormap de altura baixa); escultura fina de margens/lagos entra com os Sprints 04–08.

## 8. Subterrâneo como grafo (`rede_subterranea_grafo_v8`)

Espinha legível: **−1 = galerias pluviais/drenagem** (labirinto visitável sob Av. Central, Parque Sul e Ramal; 9 bueiros/acessos nomeados) e **−2 = esgoto profundo** (gás/mofo, máscara/filtro) ligando SW↔NW, Bunker do Casarão e escoamento do Ramal. **26 nós, 24 arestas** validados no JSON: acessos (Rodoviária, Shopping, Av. Central, Prefeitura, Parque Sul, Estação, Cemitério), câmaras (Bunker do Casarão, Porão da CM7, Criptas, túnel do Sindicato, galeria da Fábrica, dutos dos bunkers NE/SE), **3 estações seladas TR-28** (plataforma fantasma, poço, estação-cofre sob o Museu) e os estratos **Catacumbas** (−1…−13) e **Usina** (−1…−42) ligados em profundidade. Os corredores fino-labirínticos serão gerados proceduralmente (Sprints 07/08) a partir destes nós — o grafo V8 é o esqueleto autoral, não o mapa final de cada corredor.

## 9. Ordem de implementação (nada muda nos Sprints 01–03 em curso)

- **Sprint 01 (01.3/01.4):** sem impacto — personagens/áudio/vitrine seguem o roteiro.
- **Sprint 04 (Z01):** vias, micro-POIs urbanos, nó NW, lagos urbanos e hidrografia fina.
- **Sprint 05 (Z02):** só a Estrada do Casarão como acesso; o Casarão permanece o desafio-âncora.
- **Sprint 06 (Z03):** Ramal redesenhado (Casas espalhadas, 4 núcleos, Museu, Sindicato, Fábrica, Torre).
- **Sprint 07 (Z04):** `DungeonGraphGenerator` a partir do grafo V8 (bandas −1…−13).
- **Sprint 08 (Z05):** estratos da Usina (−1…−42) e ligações profundas.

## 10. Validação da revisão

Script validador (2026-12-14) sobre o JSON antes/depois: nenhum item V7 removido; âncoras TR-01 intactas (Alojamento nº8 `(41,25)`, Casa nº7 `44..49/38..44`); unidades de alojamento 1–12 completas; grafo sem pontas órfãs; 34/34 POIs principais com posição e tags. Visualizações derivadas (HTML estilo mapa de jogo) devem tratar o JSON como única fonte — nunca inventar POI fora dele.
