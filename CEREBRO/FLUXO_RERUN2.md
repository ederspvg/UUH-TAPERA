# CityGenMapPlan — fluxo de geração da planta baixa de uma cidade (especificação)

> **CityGenMapPlan** é o nome do conjunto de algoritmos deste documento: gera a
> planta baixa de uma cidade desde o relevo e a hidrografia até a planta urbana
> (avenidas, quarteirões, lotes, plataformas), reutilizável em qualquer projeto
> de jogo do Mestre. O arquivo era `FLUXO_RERUN2.md` (primeira rodada de Tapera).

> Fonte desta especificação: ordens do Mestre Éder de 2026-12-29 (fluxo novo completo,
> correções sobre o mapa urbano e sobre as formigas). Cada etapa tem as suas regras;
> nenhuma regra atravessa de uma etapa para outra ([UPD-346]). Toda etapa é
> determinística (seed fixa), roda por 1 comando, grava `stats.json` legível por
> máquina e tem preview próprio para conferência do Mestre.
>
> **Parâmetro `Ativo`:** todo algoritmo/sub-algoritmo do fluxo tem `--ativo` /
> `--no-ativo` (ou nome equivalente documentado abaixo). Nesta rodada ficam
> **desligados (`False`) apenas**: zonas proibidas do enxame e tudo que vem depois
> dos lotes-líquen (plataformas, nomeação, tipos, raster). Desligado = não roda,
> não escreve saída, loga o skip.

## Convenções

- Mapa 5.000 × 5.000 m, 1 unidade = 1 m na Godot. Arrays `.npy` do terreno:
  linha 0 = norte (como o CSV do Mestre), célula 10 m. Saídas JSON em metros
  canônicos: `x` leste, `y` norte a partir do sul.
- Datum vertical novo (Y=0 no planalto): abismos −200…0, planalto 0…+80,
  ondulado +80…+140, montanhas internas +130…+230, anel de borda +230…+410.
  Na Godot (etapa de população, não desta rodada): `Camera3D.far` 7500–8000,
  `near` 0,1–0,5, terreno com LOD/clipmap a 1–2 m.

## Etapas do fluxo

### 1. Relevo — `tools/gen_terrain_grid.py` · `Ativo=True`
Gera o DEM a partir da grade de códigos do Mestre (último CSV, 40×40), com os
perfis recalibrados ao datum acima e o **anel de borda** (`--anel-borda-m`,
default 500, faixa indicada 400–600 m) elevando as células `M` da borda para
+230…+410 m. Lagos em tigela deformada por bacia; **nascentes só em terreno
montanhoso** (altitude ≥ `--montanha-min-m`, default 130 m); fluxo D8 no DEM
preenchido escava rios das nascentes até os lagos (3 ciclos), máscara de água
por classe de vazão.
- **Força hidrográfica `--hidro-forca` (0–100):** resume a intensidade da
  geração de rios/córregos/lagos. Cada valor seleciona um **esquema interno
  pré-configurado e determinístico** (chuva por nascente, altitude mínima de
  nascente, fator/teto de escavação, profundidade mínima de lago e limiares
  de vazão dos rios), interpolado linearmente: **0 = deserto árido** (sem
  nascentes, sem chuva, sem escavação, sem lagos/rios), **100 = dilúvio**
  (chuva 1,5/nascente, nascentes desde 130 m, escavação máxima, limiares
  baixos). Rodada atual: **35** (cadeia inteira refeita desde a hidrografia,
  [UPD-403]; esquema: chuva 0,525, nascentes ≥214,5 m, carve 0,35/teto 2,1 —
  água 13,31%, rios ≈26 km).
Saídas: `<prefixo>_altura.npy`, `_agua.npy`,
`_umidade.npy`, `_meta.json` (com faixas medidas por código) + previews
(hillshade, declive) via `--preview`.

### 2. Mapa urbano secundário — `tools/gen_mapa_urbano.py` · `Ativo=True`
Grade secundária de quadrantes sobre o mapa (`--divisoes`, default 10 → células
de 500 m). **Finalidade única: indicar onde os POIs dos dois tipos serão
sorteados.** Não tem relação com altimetria, não classifica terreno e não
restringe movimento de formiga — só filtra coordenadas de POI.
Rodada atual: **Linha 2 Coluna 2 até Linha 9 Coluna 4** (nesta ordem:
linha, coluna; inclusivo), Linha 1 = primeira linha do array. Saídas:
`mapa_urbano.npy` (máscara na grade do DEM), `mapa_urbano.json` (parâmetros e
retângulo), preview com a grade numerada.

### 3. Zonas proibidas (obstáculos temporários) — dentro de `tools/gen_swarm_rerun.py` · `Ativo=False`
Polígonos geométricos temporários do enxame (semeados, penalidade/bloqueio só
no movimento e exclusão na extração; nunca viram zoneamento). Parâmetro
`--obstaculos-ativo`; **desligado nesta rodada** — a função continua no código,
não é chamada, nada é excluído da extração.

### 4. POIs comuns — `tools/gen_poi_network.py` (sub-algoritmo `--pois-comuns-ativo`) · `Ativo=True`
A rede comum de pontos de referência, com regras próprias:
- Classificação de terreno **pela altitude + declive suavizado** do mapa
  gerado: abismo (alt < 0), planalto (0…80 e declive ≤0,28), ondulado
  (80…130, ou declive 0,28–0,50), montanhoso (≥130 ou declive >0,50).
- Sorteio ponderado por classe: **75% planalto, 20% ondulado, 5% abismo,
  0% montanhoso** (e 0 em zona proibida se ela estiver ativa). Fora da água e
  **dentro do mapa urbano** da etapa 2.
- `--quantidade-tipos 9 --minimo 9 --maximo 16`: cada tipo neutro
  `T01…T09` recebe uma quantidade aleatória entre mínimo e máximo.
- Atributos de cada POI: coordenada, tipo, classe de terreno, altitude,
  declive. Saídas: `pois_comuns.json`, `stats.json`, preview por tipo/classe.

### 5. POIs Especiais de Planalto — `tools/gen_poi_network.py` (sub-algoritmo `--pois-especiais-ativo`) · `Ativo=True`
Semear pontos especiais a partir da rede comum:
- Para cada POI comum, altura média na janela `--janela-m` (default 500×500 m,
  imagem integral sobre o DEM) centrada nele — o mapa de altimetria média do
  entorno daquele POI.
- Marca pontos a cada `--passo-m` (default **75 m**; histórico: 100 → 50 → 75 m) nas 8
  direções (N, NE, L, SE, S, SO, O, NO) a partir do POI comum, somente dentro
  do **raio máximo de semeadura** `--especial-raio-max-m` (default 350 m,
  distância euclidiana ao POI Comum de origem), aceitando só onde a altitude
  está na faixa **média do entorno ±100 m** (`--tolerancia-alt-m`).
- **Nunca** em rio/córrego/lago nem na zona ciliar (lago 300 m, rio 30 m,
  córrego 15 m) e só **dentro do mapa urbano**. Deduplicados entre sementes.
- Atributos: coordenada, POI comum de origem, distância, média do entorno,
  altitude. Saídas: `pois_especiais.json`, preview sobre hipsometria/margens.
- Resultado: dois tipos de rede — a **comum** (etapa 4) e a **especial de
  planalto** (esta), percorridas por formigas diferentes (etapas 6 e 7).

### 6. Formigas Comuns — `tools/gen_swarm_rerun.py` · `Ativo=True`
Desenham as avenidas principais e as pontes (comportamento atual mantido, com
os ajustes abaixo na sua rodada):
- Não olham profundidade da água, só **largura da travessia**: cruzam apenas
  até `--agua-largura-max-m` (default 50 m); acima disso, bloqueio duro.
- Feromônio de ponte separado, depositado em maior quantidade nas travessias
  estreitas e bem menos nas largas; feromônio normal depositado mais nos
  caminhos planos e menos nos de muito desnível; evaporação mais rápida
  (`--decay`, valor registrado no stats).
- `--min-destinos 5 --max-destinos 10` (quantidade sorteada por formiga),
  `--agents 30`,
  `--decay 0,775` (default do código; rodada de malha aberta [UPD-364] sem o
  override 0,65 das rodadas de rede densa),
  destinos em coordenadas distantes do nascimento, sorteados da rede comum.
- Parâmetros próprios: quantidade de formigas, passos (teto por perna e total
  por formiga), **ciclos próprios** (`--cycles/--ciclos`, ajustável separado
  das formigas especiais); checkpoint de campo por ciclo.

### 7. Formigas Especiais — `tools/gen_swarm_special.py` · `Ativo=True`
Após as comuns desenharem as avenidas, desenham a própria rede sobre os POIs
especiais de planalto, com regras próprias:
- Cada formiga nasce num **POI comum** sorteado. A forma de andar fora das
  avenidas segue o parâmetro **`--estilo-caminhada`**:
  - **C** — cruz reta: saltos só na vertical e/ou horizontal (os dois eixos);
  - **D** — diagonal em qualquer sentido (nunca horizontal/vertical);
  - **R** — rotativo: a cada perna, sorteia entre C e D.
  Rodada atual: **C** (só cruz reta — sem saltos diagonais/triângulos).
- Nas estradas das comuns, anda em **qualquer direção**; fora delas, só anda
  entre POIs especiais do estilo vigente (qualquer sentido, ida e volta) em
  **saltos retos de até `--salto-max-m` (default 195 m)**.
  Se não houver POI Especial nesse raio, busca a rede de avenidas das comuns
  pelo ponto mais próximo, navega por ela e reentra pelo ponto próximo de
  outros POIs Especiais que levem ao destino. A rede desenhada é uma costura:
- **Nunca cruza uma avenida comum num salto especial:** se o salto reto de um
  POI Especial a outro cruzaria uma avenida das comuns, esse salto é proibido
  — a formiga vai até a avenida, percorre-a até a distância mínima do POI
  Especial mais viável para a rota (o destino ou o especial mais próximo na
  rede que leva ao destino) e só então sai da avenida.
- **Nunca cruza massa de água fora de uma avenida:** saltos especiais e
  conectores não atravessam água; a travessia de corpos d'água só acontece
  transitando pelas avenidas da rede comum.
  saltos curtos dentro dos aglomerados de especiais + trechos sobre as
  avenidas comuns entre aglomerados.
- Rota em **áreas**: `--areas-por-rota 3` × `--destinos-por-area 10` = 30
  destinos. Cada área é um disco de até `--area-raio-max-m` (600 m) ao redor
  de um centro especial, com os 10 POIs mais próximos do centro (disjuntos
  entre áreas); centros a ≥ `--destino-dist-min-m` (1.000 m) do nascimento e
  ≥ `--areas-separacao-min-m` (1.500 m) entre si (relaxamento registrado se
  não fechar). A formiga visita as áreas em vizinho-mais-próximo e, dentro de
  cada área, os 10 POIs em ordem de vizinho-mais-próximo a partir da entrada
  — quadricula o aglomerado sem vagar demais pela área.
  quantidade total de passos = **dobro** das comuns; quantidade de formigas
  `--agents 30`; **ciclos próprios** `--cycles/--ciclos` (default 6 na rodada
  de malha aberta [UPD-364], ajustável separado).
- Destino inalcançável conta como não alcançado (sem teleporte). Saídas:
  `special_avenues.json` (segmentos por tipo), campo de feromônio especial,
  `stats.json`, preview sobre a rede comum.

### 8. Lotes-líquen (geometria bio-inspirada) — `tools/gen_lichen_lots.py` · `Ativo=True`
Desenha os **lotes** crescendo como líquens geométricos sobre a malha congelada das
formigas. **Não existe desenho prévio de quarteirões** nesta etapa: os quarteirões
emergem depois, do afastamento entre frentes (ver abaixo) — tentativas anteriores de
desenhar quarteirão primeiro (grelhas por face, corte-bolo) foram reprovadas.
- **Corredores de via das formigas:** cada segmento vira uma faixa de largura total
  parametrizável — **`--largura-via-formiga-comum-m` (default 20 m)** sobre os eixos
  das avenidas comuns e **`--largura-via-formiga-especial-m` (default 20 m)** sobre
  saltos especiais + conectores; 10 m por lado na rodada atual. A união dos dois
  corredores é restrição dura: **nenhum lote entra nela** (as distâncias seguintes são
  medidas a partir da **borda do corredor**, não do eixo). Água/lago têm buffers
  próprios (`--agua-dist-m` 30 m; `--lago-dist-m` 300 m sobre os núcleos largos de
  água), também restrições duras de qualquer face.
- **Zona urbana obrigatória:** líquenes **só semeiam e crescem dentro dos
  quadrantes urbanos** da matriz da etapa 2 (`--mapa-urbano`, L2C2–L9C4). O
  complemento é peça estática dura — semente fora é rejeitada na validação e
  candidato de crescimento é clipado na fronteira (rodada [UPD-365]; antes,
  sem essa trava, lotes nasciam fora da zona urbana).
- **Semeadura linear (estilo horta):** por POI Especial, uma fileira corre ao
  longo da via mais próxima, com as frentes encostadas na borda do corredor
  (`--semeadura-recuo-via-m`). O Especial **só demarca a zona propícia** (disco
  de `--zona-especial-raio-m`, 350 m): dentro dela, slots equidistantes de
  `--semeadura-passo-m` (10 m) a partir da entrada da corda da via na zona;
  slot em posição proibida (declive/água/corredor/lote vizinho) é **pulado** —
  a próxima semente sai a 2×passo da anterior e a fileira volta ao passo
  padrão. Aceitação probabilística por declive: chance plena até
  `--declive-livre` (0,28), decaindo exponencialmente acima dele. Filhos por
  reprodução **não** são ancorados — nascem no interior do bolso, de frente
  para a via mais próxima, e o afastamento frente×fundo em relação à fileira
  anterior desenha a rua emergente entre fileiras.
- **Atributos da semente:** potencial de crescimento por **escala aleatória 1–100**
  (viés p/ lotes pequenos; **piso = `--potencial-piso-mult` (3) × lote padrão
  residencial (125 m²) = 187,5 m²** na rodada atual): sorteio **1–75** → uniforme em
  [piso, padrão×`--escala-tier1-mult` (5)=625]; **76–90** → uniforme em [piso,
  padrão×10 ou ×20 sorteado]; **91–100** → uniforme em [piso,
  `--potencial-max-m2` (50.000, teto absoluto de shopping grande)]. Os tetos
  seguem ancorados no padrão residencial — só o piso mudou. O sorteio é gravado
  no lote (`escala_sorteio`). **Formato raiz: retângulo predominante**
  (`--prob-retangulo` 0,75 sobre `--formas quadrado,retangulo`; trapézio/
  triângulo seguem no código, religáveis por parâmetro), com orientação sorteada; **frente** = a face
  mais curta do formato, rotacionada para apontar à via mais próxima (a
  identidade da frente é rastreada durante o crescimento).
- **Crescimento por arestas:** a cada ciclo, cada aresta avança para fora por
  `--passo-crescimento-m` × fator de declive `exp(-k·max(0, declive-0,28))` medido
  logo à frente da aresta; aresta bloqueada para, as demais seguem e os cantos se
  reencontram — o formato se ajusta ao entorno de forma ordenada (um quadrado num
  vão triangular pode terminar com arestas clipadas pelos vizinhos, mantendo
  retas). Para ao atingir o potencial,
  ao esgotar `--ciclos-por-geracao`, ou ao ficar vários ciclos sem crescer contra
  vizinhos/elementos. Todos os líquenes crescem **em sincronia** por ciclo; as
  restrições são testadas contra a geometria do início do ciclo.
- **Bloqueio progressivo do contorno (Opção 3, rodada [UPD-367]):** a cada ciclo
  mede-se a fração do perímetro bloqueada (aresta cujo avanço tocaria corredor/
  água/zona urbana/vizinho na distância exigida). A taxa de todas as arestas é
  multiplicada por `(1 − fração bloqueada)`; se a fração atinge
  `--bloqueio-limiar-congela` (default **0,5**), toda aresta parcialmente
  bloqueada **congela definitivamente** (identidade por faixa de ângulo da
  normal externa) e só as livres seguem, à taxa reduzida. O limiar é o botão de
  deformidade: maior = mais deformação tolerada, menor = formas mais retas.
  Cada lote grava `bloqueio_final`/`arestas_congeladas`, e o stats traz
  `metricas_forma` (retangularidade/convexidade medianas, vértices, % alinhado
  a ≤15° da via, alinhamento mediano).
- **Regras de vizinhança (por par de faces que se encaram):** frente de qualquer
  líquido contra frente ou lateral alheia mantém `--dist-frente-m` (12 m) — esse vão
  **desenha as ruas locais**; lateral×lateral mantém só `--dist-lateral-m` (1 m).
  Contra vias/água valem os corredores/buffers acima para qualquer face. A rua
  emergente nasce do vão frente×frente, sem desenho prévio.
- **Morte:** lote final com área < `--lote-min-m2` (**187,5 m²** nesta rodada,
  alinhado ao piso do potencial) **desaparece** e libera o espaço para gerações
  seguintes — nenhuma semente nasce com potencial abaixo da morte.
- **Reprodução:** a cada geração, todo sobrevivente (área ≥ lote mínimo) tenta
  semear um filho em ponto sorteado até `--raio-reproducao-m` (**100 m** nesta
  rodada — filho perto do pai, formando aglomerado contínuo em vez de ponto
  solitário no miolo do bolso) do seu
  centróide; o ponto só vale se o entorno estiver vazio pelas regras de semente
  (distância mínima de outros líquenes, longe de vias/água, chance de declive) e
  a até `--reproducao-dist-via-max-m` (250 m) da borda do corredor da via mais
  próxima — sem essa trava, a reprodução em cadeia migra para fora da malha e
  espalha lotes sem via ao redor (medido na 1ª rodada: 578 lotes a >250 m de via).
  Gerações até `--max-geracoes` — é a reprodução que preenche os bolsos entre vias
  distantes dos POIs Especiais.
- **Múltiplos endereços (registrado, sem fatiar):** lote com área ≥ 1 lote padrão
  pode ter mais de um endereço se mais de uma face fizer frente a via/rua emergente
  com comprimento ≥ `--frente-minima-m`; `enderecos` gravado no lote como contagem
  potencial pelo mínimo entre frentes elegíveis e `floor(área/lote padrão)`.
  Saídas: `lots.json` (polígono, área, potencial, frente, endereços potenciais),
  `stats.json` (sementes/mortes por motivo, corredores, histograma de áreas,
  validações de sobreposição/corredor/água/frente), previews geral + recorte.

### 8b. Jardineiro (modo alternativo de nascimento) — mesmo gerador, `--modo-lichen jardineiro|ambos`
Em vez de semear ao redor de POIs, o jardineiro planta por **bolsos delimitados**
(complemento dos corredores de via + buffers de água dentro da zona urbana;
bolso menor que um lote padrão **nem é semeado**):
- **Schema sorteado por bolso** (peso): `residencial_denso` [mín 100, alvo 200, máx 600 m²],
  `residencial` [187,5/450/1.500], `comercial` [400/900/4.000], `publico_grandes`
  [1.000/2.500/50.000]. Quantidade = área do bolso ÷ alvo (±15%); esporos de borda
  recebem potencial até o máximo do schema (lotes grandes nas sobras irregulares).
- **Plantio equidistante em fileiras**: grade orientada pelo retângulo mínimo do
  bolso, linhas alternadas de frente (frente-para-fora/fundo-com-fundo); semente
  encolhida ao espaçamento. Orientação é da fileira, não do ponto.
- **Validação por prazo**: crescimento por `--ciclos-por-geracao` recalculado
  (`--ciclos-validacao-min/max` 8–40, derivado da área mínima do schema); se
  **qualquer** esporo ficar abaixo do mínimo do schema, o schema é eliminado e o
  bolso é replantado com **metade dos lotes** (descida de densidade), até o limite
  de `--tentativas-schema-max`. No limite, **1 líquen com potencial máximo** ocupa
  o bolso inteiro (parque/praça/galpão/aeroporto) — nunca zera por eliminação.
- **Mutação**: validado o schema, os esporos seguem crescendo `--ciclos-mutacao`
  (30) limitados pelas regras clássicas (Opção 3 de bloqueio inclusa). O modo
  `individual` (semeadura linear + reprodução) segue disponível por parâmetro;
  `ambos` roda o jardineiro primeiro e o individual por cima.

### 8c. Recorte de quarteirões — mesmo gerador, `--modo-lichen recorte` (default atual)
Substitui o nascimento por crescimento dentro de cada bolso por **subdivisão
determinística** (sem ciclos de crescimento/espremedura):
- **Ruas internas**: faixas de `--largura-rua-interna-m` (12 m) cortam o bolso
  orientado pelo seu retângulo mínimo, espaçadas por
  `--profundidade-quarteirao-m` (70 m) e `--comprimento-quarteirao-m` (140 m) —
  o bolso vira **quarteirões** poligonais;
- **Schema por quarteirão** (mesmos pesos/faixas do jardineiro): lotes em
  fileiras de testada ao longo das ruas que limitam o quarteirão, pares
  fundo-com-fundo com vão de rua (12 m) entre pares; frente/profundidade do lote
  do alvo do schema (`--lote-profundidade-frente-ratio` 2,5);
- **Sobras**: células clipadas pela borda irregular do quarteirão abaixo do
  mínimo do schema são **absorvidas pelo vizinho** (mutação); quarteirão menor
  que o mínimo vira lote único; lote com declive do centroide acima de
  `--declive-max-lote` (0,6) é descartado. Sem crescimento por arestas nesta
  etapa — geometria de recorte, portanto sem explosão de vértices nem formas
  espremidas. A **frente** é derivada por adjacência real após a subdivisão:
  cadeias colineares (testada inteira, ponta a ponta) voltadas **só para rua ou
  avenida de verdade** — rua interna do bolso, faixa de rua entre fileiras
  (12 m) ou corredor de avenida (amostra 1 m fora, fora de qualquer lote). Vão
  de divisa (fundos/paredes encostados) e vazio genérico do bolso **não**
  qualificam. Prioridade: direção da fileira, depois menor testada; sem aresta
  qualificada, a voltada para a rua mais próxima (contado em
  `recorte.frentes_sem_rua`). Células clipadas abaixo de 50% do alvo do schema
  são absorvidas pelo vizinho. Capacidade por tamanho: multiplicadores de
  alvo/máx por schema (denso ×1, residencial ×1,5, comercial ×2, público ×3).
  **Equipamento**: 1% dos bolsos (≥`--equipamento-min-m2`, sem furos, declive ok)
  viram um único lote gigante do tamanho do bolso. **Quinas miter**: em cada
  dobra/junção de corredores, a borda externa é esticada até o encontro das
  duas bordas (triângulo miter, distância capada em `--miter-limite`×meia-largura),
  fechando a brecha entre corredores retos **antes** do recorte — a cunha vira
  rua, lascas de quina somem e a face vizinha vira frente reta para a via.
  **Borda da zona urbana**: lote encostado no limite sem rua interna **não**
  ganha frente para fora (não há rua externa) — o fallback nunca escolhe
  aresta cuja amostra sai da zona, e o lote de borda sem rua é absorvido pelo
  vizinho de maior divisa no mesmo bolso (isolado, descartado).

### 9. Ruas Emergentes — `tools/gen_ruas_emergentes.py` · `Ativo=True`
Lê a planta congelada da etapa 8 (+ `fontes_ruas.json` exportado pela etapa 8:
uniões de avenidas com miter, ruas internas e faixas **clipadas pelo bolso** —
exportação auxiliar, `lots.json` idêntico) e **deriva** as ruas em vez de
desenhá-las: classifica a frente de cada lote pela fonte do outro lado
(avenida especial/comum, interna, faixa, perímetro), agrupa em componentes de
rua e monta o **grafo** (nós por agrupamento ≤2 m das pontas dos eixos +
arestas por classe com largura/comprimento/lotes de frente) em `streets.json`.
**Arestas são polilinhas fiéis** (`pts` em cada aresta): avenida = eixo
inteiro da fonte; rua interna/faixa = ramos do **esqueleto do polígono da
fonte** (thinning 1 m, ramos entre junções/pontas, recortados ao polígono)
— grade da quadra vira vários ramos conectados, nunca uma reta única
([UPD-384]: a reta do retângulo rotacionado e a corda de-para da avenida
cortavam lotes no grafo/preview, medido 5.173,9 m + 5.255,7 m dentro de
lotes; corrigido → 4,5 m residuais de lascas fonte×lote final, perímetro
experimental fora). Consumidores (atribuição de frente, nomeação, mapeamento
trecho→cadeia da etapa 10) leem `pts`, nunca só o par de-para.
**Emergente estrito**: nenhuma conexão inventada entre bolsos (componentes
desconexos são medidos, não ligados). **Ruas nunca cruzam lotes por
construção**: toda fonte é clipada ao complemento da união dos lotes (a rua
só existe no vão entre lotes; sobreposição ruas×lotes = 0 fora o perímetro
experimental). **Água não clipa fonte ([UPD-403], ordem do Mestre):** as
fontes cruzam a água inteiras (as formigas já limitam a travessia pela
largura na etapa 6); onde a rua cruza a água, a travessia transversal vira
**ponte** — deck = própria fonte ∩ água crua nas travessias do eixo
(campo `pontes` do `streets.json`, sem extensão sobre as margens), classe
própria no pixel (a etapa 10 repinta todo pixel de rua sobre a água
desenhada como `ponte`) e desenho marrom no HTML. Lote continua sendo
recorte duro das fontes (rua×lote = 0,0 m²). E as ruas do `streets.json` são **cadeias do grafo** (continuidade
mais reta em cada nó), não fragmentos de fonte (esses ficam em
`trechos_fonte`). Bolso-equipamento não exporta ruas internas (lote único
não é subdividido). **Perímetro experimental**
(`--perimetro/--no-perimetro`, default ligado): faixa de 12 m dentro da borda
urbana; lote de borda sem outra rua ganha frente no anel pela maior cadeia
sobre a linha da borda — se o preview reprovar, desliga-se só este item.
**Lotes sem testada** (frente sem fonte): sorteio com `--seed` entre
**abandonado** (porte por faixa de tamanho) e **absorvido pelo menor vizinho
com testada** (menor área inicial com divisa comum; sem vizinho → abandonado).
Saídas em `data/mapa_city/ruas_emergentes/`: `streets.json` (ruas + grafo +
disposição por lote), `lotes_pos_ruas.json` (geometria pós-tratamentos),
`stats.json`; previews com **tudo visível** (lotes por baixo, ruas por classe
por cima, nós brancos, abandonados em magenta, absorvidos tracejados):

### 9.5 Nomeação — `tools/gen_nomeacao.py` · `Ativo=True`
Nomeia a planta da etapa 9 de forma **agnóstica** (qualquer projeto): bairros
em células de 500 m da zona urbana, ruas-cadeia com pools genéricos de nomes
(pré-fixados por classe) e lotes numerados ao longo da rua (ímpar/par por
lado, pela projeção da frente no eixo da cadeia; abandonados entram pela
cadeia mais próxima ≤30 m). **Adaptador canônico opcional e separável**
(`--pois-canonicos`, default o mapa do jogo): POIs externos (id/nome/
coordenada) ligados a lotes por distância + compatibilidade de schema por
palavra-chave genérica, exclusivos, sem travar lugar; sem arquivo, roda só
a nomeação genérica. **Tamanho mínimo duro por tipo de lugar** (cemitério/
estádio/usina ≥6.000–10.000 m²; igreja/escola/prefeitura ≥1.800–2.000 m²;
comércio ≥150 m² com teto suave — nunca forçar lote pequeno p/ lugar
grande: sem lote compatível, fica sem lote com motivo), estágios de raio
600→2.000→4.000 m, penalidade p/ lote grande demais p/ o tipo, bônus de
elevação (DEM `--altura`) p/ POI de MORRO, e dois passes: lugar de
superfície × acessos/subterrâneos ancorados no cluster do lugar
(USINA ancora na margem do lago da etapa 11, fora da malha). Cada ligado
carrega `endereco_completo` = `número — bairro (lugar canônico)`, área do
lote, categoria de tamanho e elevação. Saídas: `nomeacao.json`,
`lotes_nomeados.json`, `stats.json`.

### 9.6 Ramal Ferroviário Guiado — `tools/gen_ramal.py` · `Ativo=True`
Ferrovia histórica **autorada** (não emergente): eixo projetado a **leste
da zona urbana** — próximo da cidade, **sem invadi-la** (faixa mínima x =
borda leste + ~177 m; sobreposição com o retângulo urbano e com os lotes
urbanos medida **0,0 m²**). Traçado por âncoras suavizado (Chaikin), perfil
altimétrico do DEM com grade registrada, pontes onde o eixo cruza água e
estruturas tipadas com footprint fora da zona urbana — Estação Velha e
plataformas (acesso a pé desde a borda), pátio/oficinas, Casas de Máquina
nº 1–7 realocadas ao longo do corredor, fábrica desativada, torre de
vigia, caixa d'água e 3 núcleos de alojamento. Coordenadas canônicas dos
POIs ferroviários são âncoras aproximadas: o desvio de realocação de cada
estrutura vai ao dado (`desvio_da_ancora_m`). Emenda lateral: lotes urbanos
não são tocados nem renumerados; a etapa 10 consome o Ramal como camada
adicional (classes `via_ferrea`/`lote_ferroviario`, estruturas anexadas ao
fim de `lote_id` preservando índices) e a 11 alinha as galerias de serviço
a este corredor. Saídas: `ramal.json`, `lotes_ferroviarios.json`, `stats.json`.

### 9.7 Áreas Selvagens Guiadas — `tools/gen_selvagem.py` · `Ativo=True`
Camada de superfície **autorada** (mesmo padrão da 9.6) para os quadrantes
**Nordeste e Sudeste** (x>2.600): **Usina Atlântica de superfície** na margem
oeste do grande lago do leste — barragem, casa de força, pátio/subestação,
vila operária (6 casas) e estrada de acesso desde o corredor do Ramal;
**bunkers espalhados pela mata** (6 NE + 6 SE, dois com âncora canônica
`CAM_BUNKER_NE`/`CAM_BUNKER_ENCOSTA_SE`); **trilhas de caminhada** roteadas
por **A\* sobre a grade de terra de 10 m** (bloqueada pela água do artefato
de 1 m; custo = declive) ligando Estação do Ramal → Usina → Serra do Mar →
Circuito do Lago do Norte e a Trilha dos Bunkers da Encosta (Usina → os 3
bunkers SE mais próximos → saída oeste); **áreas de camping** em claros
planos perto de trilha/água e **cabanas de caça** junto às trilhas.
Posicionamento por amostragem com rejeição (nunca em água, fora da zona
urbana e da faixa do Ramal — sobreposição medida 0,0 m² nos dois —
declive por tipo, espaçamento mínimo). **Usina por estrangulamento
([UPD-404]):** a barragem é plantada na boca de uma baía do lago —
busca determinística da corda mais curta sobre a água entre pontas de
terra (reservatório de um lado, terra útil a jusante do outro) — com a
casa de força encostada no pé a jusante, o pátio/subestação ao lado e a
estrada de acesso cruzando a crista até a outra margem; o sítio sai em
`ancoras.usina_barragem`/`stats.usina_sitio`. A etapa 10 consome a camada
(classes 17–21: `area_usina`, `bunker_superficie`, `trilha`, `camping`,
`cabana_caca`; estruturas anexadas ao fim de `lote_id`) e a 12 a exibe
como camada própria com clique/busca. Saídas: `selvagem.json`, `stats.json`,
previews completo/NE/SE. Comprimentos de trilha incluem os contornos das
cabeceiras dos braços do lago (rota em terra honesta, 0% do eixo em água).

### 10. Mapa de pixels 1 m (guia Godot) — `tools/gen_mapa_pixels_1m.py` · `Ativo=True`
Rasteriza a planta congelada (lotes pós-tratamentos + trechos de rua da etapa 9,
já clipados ao não-lote) em grade **5000×5000, 1 px = 1 m, linha 0 = norte**:
`mapa_classes_1m.png` (paletizado, 22 classes em `legenda.json`: fora da zona,
água vetorizada suavizada dos contornos, vazio urbano, avenidas
comum/especial, interna, faixa, perímetro experimental, lotes por
schema/abandonado, `via_ferrea`/`lote_ferroviario` da etapa 9.6 e
`area_usina`/`bunker_superficie`/`trilha`/`camping`/`cabana_caca` da 9.7) e `mapa_altura_1m_16bit.png` **na mesma grade** (DEM de
10 m subido por interpolação cúbica + detalhe procedural com seed,
amplitude `--detalhe-amplitude-m`; plataforma básica por lote = mediana com
transição `--transicao-plataforma-m` — o nivelamento fino segue etapa própria).
Decodificação da altura em `legenda.json` (`m = pixel/100 + altura_min_m`).
O vetor continua fonte da verdade; o pixel é guia derivado (splat do
Terrain3D + conferência), nunca substitui o vetor. **Identidade exata**:
rasters `lote_id_1m_16bit.png`/`trecho_id_1m_16bit.png` na mesma grade
(1 px = no máximo 1 lote/trecho; `trecho_para_rua.json` liga trecho à
cadeia) e **auditoria de sobreposição na pintura** no `stats.json`
(primeira classe × classe final por pixel; ruas×lotes vetorial = 0 pelo
clip da etapa 9, resíduos são artefato de borda ±1 px + prioridades
declaradas) com conferência vetor×pixel (área raster×vetor por lote,
centroide na classe certa, amostra da frente em rua).

### 11. Subsolo Emergente — `tools/gen_subsolo.py` · `Ativo=True`
Gera **somente os estratos canônicos** de Tapera (um nível representativo
por estrato, faixa `z` canônica guardada no dado): esgoto/galerias `-1/-2`
sob a zona urbana, galerias de serviço do Ramal `-2` sob o corredor da
9.6, criptas do Cemitério `-2`, porão `-1` e bunker `-2` do Casarão, porão
da CM7 `-1`, Catacumbas `-3/-8/-12` (a partir do Cemitério, estendendo-se
para leste) e Usina Atlântica `-3/-20/-38` na margem oeste do grande lago
do leste (Serra do Mar). **Cada nível tem área própria** `[x0,y0,x1,y1]`
(único parâmetro de domínio; não se limita à malha urbana), estilo de
caminhada das formigas (`ortogonal` para esgoto/catacumbas/instalações,
`reto` para ramal/porão, `natural` para o estrato profundo das
Catacumbas), orçamento de comprimento por área, túneis simplificados e
recortados à área, câmaras por tipo com tamanhos de jogo (criptas
6×4–15×8 m; bunker 8×6–20×12 m; laboratório/Usina 10×8–30×20 m; salão de
turbinas 40×25 m; formas retangulares ou irregulares por origem),
entradas de superfície ancoradas em POIs ligados/estruturas do Ramal/
bocas de lobo (nós do grafo) e **conexões verticais** entre níveis quando
túneis se aproximam (≤30 m, pares canônicos de ligação com limiar maior).
Coordenadas canônicas são aproximações realocadas com lógica e âncoras
registradas no `subsolo.json`. Saídas: `subsolo.json`, `stats.json`,
previews completo/cidade/catacumbas/usina. Resíduo declarado: agentes
concentram traçado espiralado perto das sementes (comportamento do
caminhar, não geometria de engenharia).

### 12. Mapa Interativo HTML — `tools/gen_mapa_html.py` · `Ativo=True`
Artefato final de conferência: **HTML único autônomo** (sem CDN) estilo
Google Maps sobre a planta congelada — pan/zoom próprios com escala e
coordenadas, **3 temas** (Padrão/Claro/Noir sobre a base de classes da
etapa 10), camadas comutáveis (base, relevo sombreado do DEM,
hidrografia vetorial, lotes, ruas, bairros, POIs canônicos, Ramal e
**subsolo por nível** com túneis/câmaras/entradas/conexões), **busca sem
acentos e parcial** por rua, bairro, POI, endereço completo (lote
numerado) e entradas/sistemas do subsolo, e clique para inspecionar
(polígono primeiro, limiares em pixels de tela; ponto de referência do
lote = ponto representativo garantido dentro do polígono) com endereço
completo `rua, número — bairro (lugar canônico)`. Renderização: `Path2D`
pré-montados por camada/classe + transform de mundo + rAF (frame completo
com subsolo+relevo em ~15 ms), relevo hipsométrico (verde→ocre→rocha)
modulado por sombra, hidrografia suavizada por Chaikin. Saídas:
`mapa-interativo-tapera.html`, `stats.json`.

### 13. Local oficial, interface web e protocolo de agentes ([UPD-410])
A ferramenta ganhou endereço oficial agnóstico em
`tools/citygen_mapplan/` (pacote Python, só biblioteca padrão +
os geradores existentes em `tools/gen_*.py`, chamados com caminhos
explícitos por cidade). **Saída padrão de artefatos:**
`data/citygen/<slug>/` — config, `<slug>_database.json` (manifesto +
stats de todas as etapas), artefatos por etapa, previews e
`mapa_html/mapa-interativo-<slug>.html`. `data/mapa_city/` fica como
histórico experimental de Tapera. A fonte única de parâmetros é
`tools/citygen_mapplan/schema.py` (abas = seções da interface):
**web** (`python -m tools.citygen_mapplan serve`) com abas por
seção, preenchimento por IA local (Ollama) ou web (OpenAI/Gemini,
modelos indicados na lista, chaves só por ambiente) que devolve
JSON validado/clampado contra o schema; **CLI** (`run`, `schema`,
`ai-fill`, `--plan`); **MCP** stdio mínimo (6 ferramentas enxutas)
para agentes — protocolo completo em
`CEREBRO/PROTOCOLO_CITYGEN_AGENTES.md`. Nada do pacote é carregado
pelo jogo Godot (sem `res://`, sem autoload) — a ferramenta é um
programa separado, futuro componente da engine de criação do
Estúdio, e não conflita com a criação de UUH-TAPERA.

### 9+. Depois do mapa interativo — segue pendente
- **Plataformas por lote/face** (nivelamento fino) — etapa própria posterior (`Ativo=False`); o pixel usa hoje só a plataforma básica por mediana.
- **Tipos construtivos/footprints e promoção** do candidato — a reusar do citygen; o artefato final do CityGenMapPlan é o mapa de pixels + vetores + subsolo + HTML.

## Rastreabilidade (todas as etapas)

Log por etapa/ciclo com progresso e tempo decorrido (flush imediato), checkpoint
em disco por ciclo (campos `.npy`) e `stats.json` parcial ao fim de cada etapa:
parado no log = travado; checkpoint presente = interrompível e inspecionável.
Preview obrigatório por etapa antes de avançar.

## Parâmetros da rodada atual (resumo)

| Parâmetro | Valor |
|---|---|
| Relevo | último CSV do Mestre, anel de borda 500 m, nascentes ≥130 m, **hidro-forca 35** (0=deserto … 100=dilúvio, esquema interno por valor) |
| Mapa urbano | 10×10, Linha 2 Coluna 2 → Linha 9 Coluna 4 |
| Zonas proibidas | `Ativo=False` |
| POIs comuns | 9 tipos, mínimo 9, máximo 16 por tipo; 75/20/5/0 por classe |
| POIs especiais | janela 500 m, passo 75 m, raio máximo de semeadura 350 m, separação mínima (dedupe) 82 m, tolerância ±100 m da média do entorno |
| Formigas comuns | 30 formigas, destinos 5–10, água máx. 50 m (parâmetro), decay 0,775, ciclos próprios (5) — rodada de malha aberta |
| Formigas especiais | 30 formigas, 30 destinos em **3 áreas × 10** (distantes do nascimento, vizinho-mais-próximo dentro da área), passos ×2 das comuns, ciclos próprios (6), salto reto máximo 195 m, estilo de caminhada **C** (cruz reta H/V) — rodada de malha aberta |
| Vias das formigas (etapa 8) | **largura 20 m** (comum) e **20 m** (especial), corredor = eixo ±10 m, restrição dura |
| Lotes-líquen | só dentro da zona urbana (matriz da etapa 2); **modo default `recorte` (8c)**: ruas internas de 12 m a cada 70×140 m recortam os bolsos em quarteirões subdivididos em lotes de testada (schema por quarteirão, sobras absorvidas); modos `jardineiro` (8b, plantio+crescimento) e `individual` (semeadura linear passo 10 m/zona 350 m, retângulo 75%, escala 1–100 piso 187,5 m², Opção 3 de bloqueio limiar 0,5, reprodução 100 m) seguem por parâmetro; lote padrão 125 m²; frente×frente 12 m, lateral 1 m |
| Depois dos lotes | tudo `Ativo=False` |
| Ramal (9.6) | guiado a leste da zona urbana, faixa 24 m, sem invadir o retângulo urbano |
| Subsolo (11) | só estratos canônicos, área própria por nível, estilos ortogonal/reto/natural |
| HTML (12) | autônomo, 3 temas, camadas + busca de endereços + seletor de nível |
