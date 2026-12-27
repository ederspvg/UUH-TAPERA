# GF3_PLANTAS_GUIA.md — Gerador de plantas v3 (UPD-238)

> A construção nasce da planta, nunca de uma caixa decorada.
> Pipeline: `tools/gen_planta.py` (plantas complexas por tipo/lote/seed) →
> `tools/gen_construcao_v3.py` (paredes, portas, escadas, lajes e telhados derivados da planta) →
> `tools/goblin_scene_3d/build_glb.py` (primitivas modeladas/deformadas no Blender).

## Como a planta é gerada (regras rígidas, escolha aleatória por seed)
1. **Limites do lote/tipo:** quadro construível do lote (`frame_do_lote`) capado por `max_w/max_d` do tipo; área-alvo sorteada entre `area_min/area_max` do tipo, limitada pela cobertura máxima.
2. **Volumes complexos:** volume principal (fração do alvo, encostado na frente) + alas/anexos encostados nas laterais/fundos (garagem, suíte, serviço, depósito, ginásio, camarins etc.), sem sobreposição, dentro dos limites. Resultado: pegada em L/U/escalonada, nunca um paralelepípedo único obrigatório.
3. **Cômodos:** cada volume é subdividido em fileira de cômodos (template único por volume, repetido nos pavimentos) com tamanhos sorteados em faixas; corredor quando o volume é longo; escada reservada em segmento próprio do volume principal multicamada (trecho de 2,6–3,4 m junto ao hall, alinhada nos andares).
4. **Tipos por regras:** entrada no cômodo da frente; núcleo molhado (cozinha/banheiros/lavanderia) ancorado nos fundos e agrupado por proximidade; **molhados superiores só sobre o núcleo do térreo**; públicos perto da entrada; quartos longe; salas/consultórios com janela externa; serviço nos fundos. Demanda mínima por tipo é garantida antes dos extras (casa nunca fica sem banheiro/quarto se o lote comporta).
5. **Portas pelo grafo de circulação:** BFS a partir da entrada cria portas entre vizinhos permitidos (quarto não vira passagem para outro quarto; banheiro só via hall/corredor ou suíte); cômodos restantes são alcançados pela vizinhança mais próxima. Porta externa principal + serviço nos fundos + veículo na garagem.
6. **Janelas por ambiente:** segmentos expostos da fachada, tamanho por uso (quarto, sala de aula, banheiro alto/pequeno...), padrão de moldura por tipo/estilo; **janela nunca nasce sobre porta** na mesma parede.
7. **Determinismo:** mesma seed do lote = mesma planta; seeds diferentes = plantas diferentes dentro das regras.

## Modelador de primitivas (builder)
- `telha_modelada`: placa com canais transversais + degraus de sobreposição (relevo geométrico real, solidificada).
- `porta_modelada`: folha + moldura (ombreiras/verga) + painéis em relevo em degraus; estilos 2 painéis, 4 painéis, vidro, lisa e garagem segmentada.
- `macaneta_modelada`: roseta priceada + pescoço + alavanca em tubo afunilado curvo (ou pomo trabalhado), espelhável por jamb.
- `janela_modelada`: malha única de barras com peitoril saliente; padrões colonial, craftsman, prairie, tradicional, heritage, plaza/elegant, industrial, victorian (arco) e diamante.
- `cantoneira`: perfil em L extrudado para cantos de parede.
- Economia: formas deformadas (bevel, tubo afunilado, onda na placa), reutilização de kits por tipo/estilo — sem colar dezenas de caixotes.

## Equipamentos modelados (UPD-239/240 — deformar primitivas, nunca colar caixotes)
- `caixa_agua_modelada` (corpo canelado + tampa nervurada), `torre_agua` (pernas/diagonais/passarela/escada/cano central), `vaso_planta` (vaso torneado + folhagem deformada em material próprio), `ar_condicionado` (ventoinha com pás ou grelha de lâminas sob a janela), `poste_luz` (fuste afunilado + braço curvo em tubo + luminária emissiva), `antena_modelada` e `antena_parabolica` (disco revolvido + tripé + receptor), `torre_celular` (treliça 3 pernas com diagonais e painéis), `gerador` (corpo + tanque superior + escape curvo), `quadro_eletrico` (porta emoldurada + conduítes + botoeiras), `tubulacao` (trechos por pontos + juntas + flanges + válvula com volante), `tanque_industrial` (canelas + passarela anular + escada + tubo lateral), `escada_gaiola` (montantes/degraus/aros a partir de 2,2 m) e `grade_modelada` (verticais/losango/oval).
- Distribuição por tipo/seed: caixa-d'água e antenas em coberturas planas/cumeeiras; parabólica/torre de celular/torre d'água raros em prédios altos; AC sob janelas de quartos/consultórios/salas; postes na calçada; luminárias e vasos na porta principal; neon no comércio (filetes + lâmina) e na marquise do teatro; gerador/tanques/tubulação nos fundos de galpão/indústria/comércio; quadro elétrico junto à entrada.

## Acabamento fino (UPD-241)
- **Texturas por estilo (`materiais()` em `gen_casa_cenario.py`):** `find_tex` prioriza o CANDIDATO (depois a pasta topo/`urban/`) — a inversão antiga fazia o terracotta da raiz vencer o telhado de barro `roof_clay_tiles_albedo.jpg` do Mestre nas 16 coberturas não-periferia. Parede palha (`tijolo_palha_fachada_historico_ref01.png`, restaurada em `assets/textures/urban/` na 1024 a partir do GOBLIN-ASSETS) nos estilos centro_antigo/vintage/colonial; telha de barro modelada+textura nas coberturas inclinadas; fibrocimento na periferia/galpão.
- **Envelhecimento por condição:** lotes `abandonado` usam variantes sujas determinísticas (`tools/make_aged_textures.py` → `brick_red_wall_aged`, `mansao_board_concrete_aged`, `roof_fibrocement_aged`: escurece/dessatura/manchas/escorridos/ferrugem sobre CÓPIAS — as texturas-base do Mestre nunca são tocadas). O `cor_base_hex` sozinho NÃO envelhece parede texturizada (o builder liga a textura no Base Color, substituindo a cor).

## Construção derivada da planta
- Paredes externas fatiadas por abertura apenas nos segmentos expostos do contorno (volume vizinho vira parede interna única).
- Divisórias internas entre cômodos vizinhos com as portas do grafo; lajes de piso por cômodo; escadas com degraus/patamar dentro do cômodo de escada.
- Telhados por volume: 2 águas, 1 água, plana com platibanda/HVAC/caixa assentados e monitor de galpão; chaminés assentadas na cumeeira. Vários desenhos por tipo/seed.
- Frisos contínuos por segmento, cantoneiras nos cantos expostos, plinto por volume, patamar/caminho na porta principal, alpendre na casa, calçada+letreiro no comércio, doca no galpão/industria.

## Tipos (programa resumido)
- **casa:** hall/estar/jantar/cozinha/despensa/lavanderia/quartos/suíte/banheiros/garagem/alpendre.
- **comercio_pequeno:** salão/vitrine, depósito, escritório, copa, banheiro, calçada e letreiro.
- **cortico:** unidades em fileira com corredor, banho comum/lavanderia no volume comunal.
- **predio_residencial:** pódio térreo (portaria/serviço) + torre recuada com hall de andar, escada e apartamentos empilhados (molhados sobre a mesma pilha).
- **galpao/industria:** nave alta + escritório/depósito/caldeira anexos, doca, monitor, chaminés/respiros.
- **escola:** salas em alas, hall, biblioteca, ginásio anexo, refeitório/cozinha, banheiros agrupados.
- **igreja:** nave alta + santuário, sacristia/secretaria anexas, torre sineira e ábside são volumes/extra de tipo (cobertura íngreme).
- **posto_saude:** recepção/espera, consultórios, farmácia/triagem, esterilização, anexo de serviço.
- **teatro:** foyer, sala/palco, torre de cena alta, camarins, bilheteria, banheiros.
- **museu:** galerias, hall/recepção, reserva técnica, admin, alas laterais.
- **estadio:** gerador próprio em tiers (não é planta de cômodos) — `gen_especiais_cenario.EstadioGen`.
