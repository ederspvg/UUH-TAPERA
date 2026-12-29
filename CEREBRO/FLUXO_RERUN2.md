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
> das formigas especiais. Desligado = não roda, não escreve saída, loga o skip.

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
  baixos). Rodada atual: **15**.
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
- `--min-destinos 6 --max-destinos 14` (quantidade sorteada por formiga),
  `--agents 60`,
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
  `--agents 60`; **ciclos próprios** `--cycles/--ciclos` (default 10, dobro
  das comuns, ajustável separado).
- Destino inalcançável conta como não alcançado (sem teleporte). Saídas:
  `special_avenues.json` (segmentos por tipo), campo de feromônio especial,
  `stats.json`, preview sobre a rede comum.

### 8+. Depois das especiais — tudo `Ativo=False` nesta rodada
Nenhum destes é excluído; só não roda até o Mestre reativar, um a um:
- **Quarteirões/lotes/streets** — `tools/gen_rerun_blocks.py` (`--ativo` default `False`).
- **Plataformas por face/lote** — sub-algoritmo a criar/portar ao candidato (`Ativo=False`).
- **Nomeação** (bairros → ruas → lotes) — a criar (`Ativo=False`).
- **Tipos por lote, religação de POIs, validação e promoção** do candidato — a criar/reusar do citygen (`Ativo=False`).
- **Pintura raster 1 m + mapa em camadas** — `tools/gen_rerun_raster.py` (`--ativo` default `False`); continua última etapa do fluxo.

## Rastreabilidade (todas as etapas)

Log por etapa/ciclo com progresso e tempo decorrido (flush imediato), checkpoint
em disco por ciclo (campos `.npy`) e `stats.json` parcial ao fim de cada etapa:
parado no log = travado; checkpoint presente = interrompível e inspecionável.
Preview obrigatório por etapa antes de avançar.

## Parâmetros da rodada atual (resumo)

| Parâmetro | Valor |
|---|---|
| Relevo | último CSV do Mestre, anel de borda 500 m, nascentes ≥130 m, **hidro-forca 15** (0=deserto … 100=dilúvio, esquema interno por valor) |
| Mapa urbano | 10×10, Linha 2 Coluna 2 → Linha 9 Coluna 4 |
| Zonas proibidas | `Ativo=False` |
| POIs comuns | 9 tipos, mínimo 9, máximo 16 por tipo; 75/20/5/0 por classe |
| POIs especiais | janela 500 m, passo 75 m, raio máximo de semeadura 350 m, separação mínima (dedupe) 82 m, tolerância ±100 m da média do entorno |
| Formigas comuns | 60 formigas, destinos 6–14, água máx. 50 m (parâmetro), decay mais rápido, ciclos próprios (5) |
| Formigas especiais | 60 formigas, 30 destinos em **3 áreas × 10** (distantes do nascimento, vizinho-mais-próximo dentro da área), passos ×2 das comuns, ciclos próprios (10), salto reto máximo 195 m, estilo de caminhada **C** (cruz reta H/V) |
| Depois das especiais | tudo `Ativo=False` |
