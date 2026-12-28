# CHECKLIST_NOVO_LEVEL_DESIGNER.md — Reconstrução da camada urbana de Tapera

> Decisão do Mestre (2026-12-27): aposentar o pipeline GF5 como produção
> (fica como referência/teste histórico); reconstruir a camada urbana sobre o
> mapa canônico aprovado, por **tiles de 250 × 250 m**, começando por uma
> fatia vertical completa. **Áudio está fora do escopo desta frente e os sons
> gerados até aqui NÃO estão aprovados** — nenhum trabalho de áudio nesta
> reconstrução.
>
> Legenda: `[x]` concluída e provada · `[~]` em andamento · `[ ]` pendente

## Fase 0 — Congelamento e inventário
- [x] `0.1` Parar o bake GF5 do SW (processo encerrado; índice parou em 792 células)
- [~] `0.2` Inventário do que se reutiliza (DEM, canônico, gerador de plantas, assets, shaders) e do que se aposenta (pack GF5, ruas trianguladas, colisão por AABB)
- [x] `0.3` Orçamentos-alvo por tile **definidos** (medir na fatia 1.x): geração ≤10 min/tile · ≤400 mil triângulos/tile · ≤600 nós de cena/tile · ≤40 materiais/tile · ≤1,5 milhão de triângulos carregados no raio de streaming · FPS alvo ≥30 no raio (medir)
- [~] `0.4` Portões automáticos por tile: **grafo ✓** (rua no miolo do lote = 0, pontas mortas = 0, sobreposição de lotes = 0, faces ≥1 — `novo_level_tile.py --repair`); pendentes: continuidade de altura nas bordas, grade máxima de rua, material branco acidental, travessia de becos/portas por cápsula

## Fase 1 — Fatia vertical (tile piloto Rodoviária/Funileiro, origem canônica 1450,4100, 250 m)
- [x] `1.1` Extrair o grafo viário do tile a partir do canônico (nós, arestas, interseções, pontas mortas) — `tools/novo_level_tile.py`: tile 1450,4100 = 265 segmentos nodeados, 135 nós, 68 junções, **3 pontas mortas**, 7 faces fechadas, 61 lotes, **0 sobreposições**, mas **127,5 m de rua dentro de lotes** (saída em `temp_assets/novo_level/tile_1450_4100/`)
- [x] `1.2` Reparar a topologia: fechar circuitos, derivar quarteirões como faces do grafo planar, eliminar pontas sem função — **v2 (UPD-277, após reprovação da v1 pelo Mestre)**: clip por lotes erodidos (−1,2 m) + conectores A* com **custo de corredor** (prefere meio do corredor entre lotes e proximidade das ruas existentes; grade 1 m; snap na rua-alvo; segmento incidente fora dos alvos): **0 pontas mortas, 7 faces** (incl. rodoviária 13.709 m²), **rua no miolo do lote = 0,0 m**. Espaços indefinidos (livre − lotes − corredor de rua de 7 m) **classificados** em vez de tratados como rua: SE 2.837 m² e centro-leste 725/699 m² = praça/lote especial, bordas do tile decididas com o vizinho, scraps sem núcleo = artefato a absorver. Preview conferido em `preview_repaired.png`. **v3 (UPD-278, após nova reprovação com círculos no preview):** os "rabiscos" eram traçados canônicos duplicados a centímetros (dezenas de faces <1 m² em 1646–1662, 4205–4256) — correção por **clustering de vértices ≤1,5 m + remoção de linhas exatamente duplicadas** (faces 8, 0 pontas, miolo 0,0 m; rabiscos dos dois círculos sumiram do preview). Tentativas revertidas por regressão (faces 7→1/2): dedupe por cobertura paralela e filtro de ruas por polígono de praça+poda de faces — praça segue como classificação informativa até a etapa de desenho (1.4+). Resíduo honesto: 27 faces <25 m² em clusters de junção (abaixo da escala visual do preview), contadas no portão sem serem escondidas. **v4 (UPD-279, após reprovação focada nas linhas azuis/verdes — ruas/faces, não as laranjas de lotes):** cirurgia apenas nos segmentos **nodeados** — remove segmento com >60% dentro de praça/parque classificada e poda face miúda pelo menor segmento nodeado da borda; praças entram como bloqueio no roteamento dos fechos. Resultado: 176 segmentos pós-clip, 6 conectores, 8 faces, 0 pontas, miolo 0,0 m; diagonal dentro da praça do círculo sul removida, emaranhado do círculo leste reduzido a um traço junto ao lote. Resíduo declarado: micro-faces <25 m² seguem 27 no contador (recriadas pelos conectores/snap em junções) e um segmento diagonal persiste descendo do lote irregular leste — ambos visíveis no preview para veredito; se reprovado de novo, derivar rede dos perímetros dos componentes de lotes. **v5 (UPD-280, método trocado por ordem de avançar):** rede **derivada dos componentes** (Voronoi 3 m entre blocos opostos + costuras de buffer 9 m onde o corredor alarga; canônico só classifica indefinidos) — 132 segmentos derivados + 66 conectores A*, **0 pontas mortas, polygonize 5 faces** (4129/2668/545/272/2,9 m²), rua no miolo 2,61 m (portão ≤1 m falha declarado). Resíduos visíveis no preview: zigzag do Voronoi na borda oeste do lote irregular leste, cruzamento no canto NW, vão visual na avenida oeste ligado por desvio, anéis de quarteirão ainda abertos em quinas. Tentativas revertidas medidas: costuras sozinhas, amostragem 1,5 m, simplify+re-clip. Aguardando veredito: avançar p/ 1.3 com resíduos rastreados ou iterar 1.2. **v6 (UPD-281, após reprovação do print v5):** causa raiz por crop = **poda de esporões comia elos de corredor** (A/B: poda 18/6/4 m gera vãos; desligada, corredores contínuos). Pipeline limpo: Voronoi 2 m dos perímetros (rejeita ridge >50% na massa; sem clip/poda/simplify/costura) + snap 1,5 m + Chaikin por cadeia + fecho A*: **17 conectores, 0 pontas, miolo 0,0 m, micro-faces 0, polygonize 3 faces** (todos os portões verdes), preview conferido tile+crop leste. Resíduos: face sul da quadra central sem rua (indefinido fragmentado <600 m² fora dos geradores), contorno da praça SE ausente, vão na rua sul da rodoviária — dívidas p/ desenho 1.4/1.10 se aceito. **v7 (UPD-282, círculos+pergunta de cores do Mestre):** legenda no print; fecho dos trechos circulados por costura de buffer só onde falta linha + snap guloso pelo centro (transitivo colapsava junções) + extensão de ponta ≤3,5 m. Fechados: sul da quadra central, leste do lote irregular, junção SE, canto NW. Restam: saída norte curta, gancho NE aberto, 2 pontas mortas (1516,4306 / 1631,4243), stub diagonal SW da quadra central, 6 micro-faces de junção — portões pontas/faces/micro seguem vermelhos declarados
- [x] `0.5` **CityGen refeito na fonte (UPD-285, por ordem do Mestre — volta à estaca zero no algoritmo, não remendo por tile)**: estágios 1–4 mantidos; estágio 5 sem descarte de áreas (lobo/fragmento ≥400 m²), **fecho de vazios** (absorve/fanja viária/mata por declive/parque/especial — resíduo full 52,4 m²), parques exportados como lotes, **rede final única** no estágio 7 (fontes nodeadas juntas + conectores, clip, snap guloso, dedupe, poda de cadeias sem lote) com **poda de conectores redundantes por componente** (full: 206 removidos/25 mantidos), **`corpos_agua` dentro da malha**, `ruas_limpeza` aposentada como corretora (estágio 8 valida e reprova). Candidato full: 9.541 lotes/1.156 vias, validação interna aprovada (miolo 9,36 m, 293 pontas todas justificadas). **Não promovido** (canônico intocado) — defeitos medidos no comparador independente: 55 lotes inválidos, 218 pares sobrepostos, miolo 32,7 m no arquivo, rodoviaria fora do sítio canônico (religar POIs antes de promover). HTML v3 + preview completo em `evidencias/citygen_v3/`
- [ ] `1.3` Campo de altura urbano único: plataforma por quarteirão (nivelada para cima a partir do DEM), rua 20–30 cm abaixo, grades limitadas, talude suave fora da malha — **sobre a malha nova do UPD-285** (tile piloto 1450,4100 recortado do candidato)
- [ ] `1.4` Seção transversal paramétrica da rua: calçada / guia / sarjeta / asfalto / sarjeta / guia / calçada, com larguras por hierarquia e rampas de esquina
- [ ] `1.5` Cruzamentos como peças próprias (guias param antes, calçadas com cantos, sarjeta conduz ao bueiro, asfalto do encontro)
- [ ] `1.6` Pontes paramétricas onde houver água/depressão (encontros, vão, pilares enterrados até o terreno)
- [ ] `1.7` Hidrografia derivada do DEM (fluxo D8 -> córregos/lagos, margens, proibição de lotes/construções na faixa de drenagem)
- [ ] `1.8` SPOTS-URBANOS: árvore de calçada, poste de energia, poste de luz, bueiro, banco, planter, monumento — posição/orientação/espaçamento/regras por uso do solo
- [ ] `1.9` Dividir faces em lotes sem sobreposição (frentes, recuos, quintal, garagem, muros/portões como dados do lote)
- [ ] `1.10` Classificar lotes por área/frente/profundidade/esquina/bairro (casa, comércio, prédio, mata, parque, especial)
- [ ] `1.11` Construções: planta contida no lote, garagem/quintal quando couber, 1–2 pavimentos e prédios onde couber, muros de 2/3/5 m por tipo, ≥2 materiais de parede por tipologia
- [ ] `1.12` Malha final fusionada por material (sem GLB individual pesado por casa; peças repetidas instanciadas/fundidas), orçamento de triângulos do tile
- [ ] `1.13` Colisão desde a fonte (terreno = mesma grade; paredes/muros = caixas dos próprios volumes; sem AABB reconstruída depois)
- [ ] `1.14` Prova visual do tile: prints de vários ângulos + travessia a pé (becos, portas, meio-fio) com prints conferidos pelo agente **antes** de apresentar

## Fase 2 — Produção por tiles
- [ ] `2.1` Grade oficial de tiles 250 × 250 m sobre o mapa 5 × 5 km (400 tiles), com contexto de borda e IDs estáveis de ruas/lotes
- [ ] `2.2` Gerador retomável por tile (cache, parágrafo de erro, log), conectado pelas bordas ao grafo global
- [ ] `2.3` Benchmark de tempo/tile; só escalar se o tempo por tile for aceitável nesta máquina
- [ ] `2.4` Gerar o quadrante sudoeste tile a tile (100 tiles), validando cada um nos portões da Fase 0
- [ ] `2.5` Streaming por setores do tile (raio próximo em detalhe, distante em LOD)

## Fase 3 — Expansão
- [ ] `3.1` Tipos especiais completos (escola, hospital, prefeitura, teatro, estádio, museu) como peças heroicas sobre lotes reservados
- [ ] `3.2` Interior jogável (GF3b) somente onde o programa exigir
- [ ] `3.3` Restante do mapa por prioridade de demo/jogo
- [ ] `3.4` Áudio — **fora de escopo até nova ordem do Mestre** (sons atuais não aprovados)

## Regras permanentes desta frente
- Uma única fonte de altura por tile (visual = colisão = assentamento).
- Nenhuma camada é gerada independentemente e depois “costurada” sobre outra.
- Nenhum elemento decorativo sem spot/regra que justifique o lugar.
- Nenhum material com fallback branco silencioso.
- Nenhuma entrega sem prints de vários ângulos conferidos pelo agente.
