# AUDITORIA_SW.md — Fase 0: quadrante Sudoeste (piloto da geração funcional)

> Medido em 2026-12-26 sobre `GDD-UUH-TAPERA/mapa-level-design-tapera.json` (`malha_urbana_citygen`, 8.884 lotes).
> Convenção de quadrante do canônico: `x<2500`=oeste; `y<2500`=norte (o recorte NW do citygen é `(0,0)-(2500,2500)`).
> **Sudoeste = centroide com `x<2500` e `y>=2500`.** Âncora conferida: o lote `rodoviaria` é o lote 7111 em (1480,9; 4215,3), Rua Palmeira — cai no SW pela convenção.

## 1. Números do quadrante

* **Lotes no SW: 3.030** (de 8.884). Os demais 5.854 estão no NW; **não há lotes no leste** no canônico vigente (domínio urbano só no oeste/centro — serra/mata a leste, por desenho).
* Por `tipo_lote`: `casa` 1.770 · `comercio_pequeno` 904 · `predio_residencial` 217 · `cortico` 43 · `zona_de_mata` 33 · `terreno_vago_especial` 23 · `escola` 11 · `galpao_ativo` 7 · `igreja` 6 · `casa_abandonada` 4 · `galpao_abandonado` 4 · `rodoviaria` 1 · `estadio` 1 · `museu` 1 · `teatro_ativo` 1 · `teatro_abandonado` 1 · `posto_saude` 1 · `industria_abandonada` 1.
* Nota de nomenclatura: além dos 30 tipos com cota do estágio 6, o canônico tem tipos-fallback (`casa`, `condominio_residencial`, `zona_de_mata`, `terreno_vago_especial`) — os templates devem cobrir os 30 **e** esses fallbacks.
* Bairros com mais lotes: Praia do Rio do Sul (311), Enseada Verde do Norte (304), Enseada Verde (278), Estação Velha (272), Alto da Energia (193).

## 2. Classificação proposta `modo` (decisão do Mestre: dois níveis)

| Classe | Critério | Lotes SW |
| :--- | :--- | :--- |
| `heroi` (POI nomeado) | lote com POI de `endereco_vinculado` sobreposto | 84 POIs em 82 lotes |
| `heroi` (institucional) | `tipo_lote` institucional sem POI (ver §3) | 19 |
| `especial a revisar` | `uso=especial` sem POI nem tipo institucional | 75 |
| `cenario` | resto — casca completa nas 4 faces, sem miolo; vidro fumê+painel escuro; colisão maciça | 2.854 |

Regras dos dois níveis (aprovadas): **mesma planta lógica e mesma seed** para os dois (converter cenário→herói regenera o miolo sem mudar a casca); cenário = volume acabado em frente/fundos/laterais/telhado; herói = interior funcional validado. A classificação final é campo da prancha (F2), revisável lote a lote.

## 3. Lembrete do Mestre — instituições sem nome (realismo da cidade)

**Na geração da planta baixa não nomeamos coisas como escolas.** Confirmado por medição: há lotes `escola` (11), `igreja` (6), `posto_saude` (1), `teatro_*` (2) no SW **sem nenhum POI nomeado vinculado**. Antes de construir o quadrante, esses lotes precisam de POIs nomeados (nome próprio de instituição + endereço), senão a cidade nasce sem a vida institucional que um jogador espera encontrar.

Lotes institucionais SW sem POI (id, tipo, endereço, bairro):

* Escola: 6954 (Rua do Jatobá 115, Grotão), 8648 (Francisco Araujo 113, Praia do Rio do Sul), 8660 (Vitor Marques 103, Vila Resende), 8663 (Camila Marques 103, Enseada Verde), 8739 (Bruno Marques 103, São Roque), 8764 (Bismarckia 112, Grotão), 8765 (Tucano 103, Acácia), 8800 (das Orquídeas 103, Praia do Rio do Norte), 8827 (Av. Adriana Freitas 104, Praia do Rio do Norte), 8829 (Av. Francisca Freitas 104, Vila Macedo), 8831 (Av. da Pitanga 104, Praia do Rio do Norte).
* Igreja: 8661 (Aline Pena 108, Enseada Verde), 8813 (Alecrim 103, Grotão), 8814 (da Preguiça 104, Varzea), 8815 (da Preguiça 106, Largo da Matriz), 8821 (dos Cedros 114, Vila Ipê).
* Posto de saúde: 8668 (Rafael Pena 111, Enseada Verde do Norte).
* Teatro abandonado: 8770 (Av. Cachoeira 104, Quati) · Teatro ativo: 8667 (Mateus Marques 104, Enseada Verde do Norte).

Tarefas derivadas (antes da F2): criar esses 19 POIs nomeados no canônico + revisar os 75 `uso=especial`.

## 4. Desalinhamentos POI × tipo encontrados (a corrigir no saneamento)

A alocação antiga por escore de área casou POIs em lotes de tipo errado; exemplos medidos no SW:

* Lote 8656 `igreja` ← POI “Ferragens & Sobrevivência Serra Azul”.
* Lote 8665 `museu` ← dois POIs (“Loja de Antiguidades & Penhores” e “Albergue/Hostel Trilheiros da Serra”) — um lote, dois usos nomeados.
* Lote 1463 `comercio_pequeno` ← dois POIs (“Lan House CyberTapera” e “Lan House do Carvalho”).

Esses casos entram na lista de saneamento junto do §3; a prancha (F2) não deve herdar desalinhamento silencioso.

## 5. O que esta fase NÃO fez

* Nenhuma geometria ou cena foi alterada. A F2 (prancha desenhada do SW: ruas, plataformas, pegada+tipo+perfil+`modo` por lote) aguarda a aprovação dos itens acima.
* Não verificado: sobreposição fina lote×rua no SW (a validação de sobreposição global é a do UPD-176: 3 pares/2,66 m² no mapa inteiro; recorte SW não remedido).
