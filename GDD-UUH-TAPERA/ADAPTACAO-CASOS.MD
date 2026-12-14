# ADAPTACAO-CASOS.MD — Auditoria de Adaptação da Base de Casos (INTERNO — NÃO É IMPLEMENTAÇÃO)

> **CLASSIFICAÇÃO (E1 aprovado):** arquivo de **autoria/auditoria**, marcado como **“não-implementação”** no `ESCOPO-GAME.MD`. Serve ao Mestre e a quem *autora* trilhas. O agente implementador do jogo **não o lê por padrão** e nenhuma linha daqui pode ser copiada para texto de jogo.
> **Fonte auditada:** `base-dados-urbex-gamedev.md` (70 casos, Seções 1–5). Ela permanece na pasta-guia como **biblioteca de inspiração (autoria)** (E2).
> **Regra de ouro (E4 confirmado):** nomes de pessoas/lugares reais, datas e fontes dos casos abaixo **nunca** entram em `TRILHAS.MD`, `GDD.MD`, `LORE.MD` ou sprints. Adaptamos só a **estrutura** (quem/oquê/onde-quebra), para um caso paralelo fictício ocorrido em Tapera e costurado à sua lore (facções, fantasmas, eras documentais, mapa).
> **Aviso de qualidade dos metadados da base:** Tipologia/Perigos/Objetos/Gatilhos são derivados grosseiros (só 11/7/5/5 valores distintos; “inundação” em 39/70 casos). Em conflito, valem **Resumo do Relato + Elementos Chave**. Ex.: CASO-002 consta como “Subterrâneo/Ferroviária” mas o relato é industrial vertical; CASO-070 consta como “Governamental” mas é rodovia/mata; CASO-001 lista “inundação” num caso de queda em torre. A coluna de adaptação abaixo já traz a reclassificação.

## Método de seleção (E3 aprovado, com distribuição de ameaças)

- **Espinha de trilha** (mistério/desaparecimento/crime com cadeia investigável) → candidato a TR.
- **Sub-trama** (um episódio autocontido que alimenta uma trilha maior) → `ST-TRxx`.
- **Vinheta** (acidente/perigo sem arco): vira hazard fotografável, fofoca de NPC ou item de fórum — nunca trilha inteira.
- **Textura/Reserva**: clima de lugar (cidade-fantasma, monumento) ou semente para trilha pós-demo.
- **Clusters fundidos**: casos irmãos no mesmo lugar foram reunidos numa trilha só, cada caso virando uma sub-trama (Bennington×6, estações-fantasma×7).
- Ameaças seguem a matriz canônica em `TRILHAS.MD` §4 (cemitério/Catacumbas = fantasmas; Ramal = Chupa-Cabras/lobisomem raro + fantasmas; mata = feras; Usina subterrânea = mutantes; esgotos = mutantes solitários; suspeitos/seriais = randomização homogênea ponderada).

## Mapeamento integral dos 70 casos

Legenda de confiança da fonte (campo 6 da base): **A** registro oficial acadêmico/policial · **B** imprensa/documentário · **C** relato de explorador/fórum/vídeo.

| Caso | Título (interno — não usar no jogo) | Conf. | Destino | Adaptação em Tapera (estrutura → TR/POI/ameaça) |
|---|---|---|---|---|
| CASO-001 | Queda Fatal no Elevador Bunge Tower | B | ST-TR27 | Queda em silo/torre de grãos do Ramal; vinheta de verticalidade + foto de risco no fórum |
| CASO-002 | Ascensão de Alto Risco em Mill Hell | B | ST-TR27 | Manobras em beiral p/ câmera (cultura de selfie do fórum); hazard da passarela |
| CASO-003 | Queda Mortal em Poço de Escada na Plaza Tower | B | VIN | Poço de escada sem corrimão em prédio inacabado de Z01; armadilha ambiental |
| CASO-004 | Abrigo da Guerra Fria Destruído por Incêndio | C | ST-TR04 | Incêndio por fiação em bunker isolado (Bunker NE); padrão de risco dos bunkers |
| CASO-005 | Imóvel Confiscado e Suposta Cena de Execução | C | **TR-13** | Casa de periferia ocupada por facção; encenação de execução como pista falsa |
| CASO-006 | Encontro com Restos Orgânicos em Tubulação | C | ST-TR05 | Restos em tubulação dos esgotos/drenagem; achado com o Povo-Anfíbio solitário ao fundo |
| CASO-007 | Habitação Clandestina sob Ponte de Canal | C | ST-TR13 | Morador clandestino sob viaduto/pontes do Ramal; escolha social (ermitão) |
| CASO-008 | Perseguição Veicular em Campus Universitário | C | ST-TR09 | Perseguição de vigia veicular no pátio do Ramal (ação de fuga, sem ser trilha) |
| CASO-009 | Armazenamento de Luvas Congeladas em Fábrica | C | ST-TR23 | Objeto impossível estocado num andar morto da Usina; quem guardou e por quê |
| CASO-010 | Incêndio Seletivo em Sala de Arquivos Mortos | C | ST-TR03 | Queima seletiva no arquivo da Usina/Biblioteca: o que foi apagado da história oficial |
| CASO-011 | Descarte de Morfina em Bunkers Industriais | C | ST-TR12 | Descarte de amostras/fármacos em bunker da encosta; rastro dos Tigres/Ouroboros |
| CASO-012 | Descoberta de Esqueleto Algemado Subterrâneo | C | **TR-14** | Esqueleto algemado em porão isolado; identificação via documento de época |
| CASO-013 | Tambor Industrial em Sanitário de Drive-In | B | ST-TR23 | Tambor tóxico em banheiro de drive-in desativado da periferia; risco químico |
| CASO-014 | Danos Patrimoniais na Echo Canyon School | B | **TR-22** | Escola desativada depredada; foto de turma como documento-âncora |
| CASO-015 | Invasão e Detecção Térmica em Arranha-Céu | B | ST-TR13 | Prédio vigiado com câmeras/sensores modernos (Coletes Cinzas); infiltração técnica |
| CASO-016 | Queda Estrutural e Projeção de Objetos | B | VIN | Colapso com projeção de peças em galpão do Ramal; template de hazard |
| CASO-017 | Expofilia de Prontuários Criminais em Moscou | A/B | ST-TR11 | Prontuários expostos em delegacia/arquivo morto (NW); vazamento documental |
| CASO-018 | Frasco com Restos Autopsiados no D.C. General | B | ST-TR30 | Frascos de amostras na ala médica da Usina; elo com vítimas de TR-14 |
| CASO-019 | Maternidade Degradada na Zona de Pripyat | B | ST-TR30 | Ala de maternidade degradada da Usina (eco fictício ao passado de Clarice) |
| CASO-020 | Crimes Homicidas no Sanatório Beelitz-Heilstätten | B | ST-TR30 | Escala do complexo médico da Usina; crimes de época como prontuário aberto |
| CASO-021 | Queda Fatal em Passarela de Usina Térmica | A/B | **TR-27** | Passarela da Casa de Força: a espinha vertical da trilha |
| CASO-022 | Arrasto por Enxurrada em Galeria Pluvial | A | ST-TR05 | Enxurrada cronometrada nos túneis de escoamento do Ramal (horário/chuva) |
| CASO-023 | Queda em Escada em Caracol no Castelo de Ragnit | A | VIN | Escada em caracol da torre do Casarão; template de queda |
| CASO-024 | Colapso de Bordas de Laje em Yekaterinburg | A | VIN | Borda de laje podre em galpão/prédio; template de hazard |
| CASO-025 | Ruptura de Telhado Industrial em Totnes | A | VIN | Telhado que cede em galpão do Ramal; travessia por vigas |
| CASO-026 | Acidente Fatal de Criador de Conteúdo | A/B | ST-TR11 | Morte de youtuber de urbex em Moscou→ memorial/regras de segurança no fórum UUH |
| CASO-027 | Exposição de Prontuários no St. Philip's Hospital | B | ST-TR30 | Prontuários médicos expostos na enfermaria vazia; leitura = pista |
| CASO-028 | Morgue de Pedra e Afrescos Degradados na Itália | B | ST-TR29 | Morgue de pedra com afrescos junto ao cemitério da Serra; arte funerária antiga |
| CASO-029 | A Câmera Perdida nas Catacumbas de Paris | B | **TR-15** | Câmera com gravação de fuga em pânico nos estratos médios das Catacumbas |
| CASO-030 | Cinema e Bar Subterrâneo do Grupo Les UX | A/B | **TR-16** | Câmara de facção com cinema/bar clandestino e alarme por latidos gravados |
| CASO-031 | O Desaparecimento de Philibert Aspairt | A/B | ST-TR15 | Chaveiro sumido nas galerias, corpo achado anos depois com a chave — par de TR-15 |
| CASO-032 | A Tragédia dos Cinco de Yuba em Plumas | A | ST-TR17 | Grupo perdido na mata Serra Norte; erros sob fome/frio ilustram o sistema de humor |
| CASO-033 | Desaparecimento de Middie Rivers | A | ST-TR17 | Sumida na mesma serra em época antiga; sub-trama-berço do Vale da Névoa |
| CASO-034 | Desaparecimento de Paula Jean Welden | A | ST-TR17 | Sumida em trilha de montanha; última vista = ponto de referência da trilha-mãe |
| CASO-035 | Sumiço de James E. Tedford em Linha de Ônibus | A | **TR-24** | Passageiro que desce do ônibus/rodoviária e some na estrada da Serra |
| CASO-036 | Desaparecimento do Menor Paul Jepson | A | ST-TR17* | *Estrutura apenas (saiu da fazenda/chamando o animal e não voltou). **Idade/vítima trocados** para adulto fictício |
| CASO-037 | Ocorrência com Frieda Langer em Somerset | A | ST-TR17 | Ocorrência em acampamento junto a reservatório; eco em TR-18 |
| CASO-038 | Morte de Carol Herrick em Glastenbury | B | ST-TR17 | Corpo achado semanas depois na mata; datação por documento de época |
| CASO-039 | Os Homicídios do Lago Bodom | A | **TR-18** | Acampamento atacado à noite na represa — estrutura refeita como caso fictício de Tapera |
| CASO-040 | O Túnel da Morte no Sanatório Waverly Hills | B | ST-TR30 | Túnel de serviço médico (500 pés→lig. Usina↔enfermaria) com fantasma telecinético |
| CASO-041 | A Malha Inacabada do Metrô de Cincinnati | A | **TR-28** | Rede inacabada sob Tapera/Ramal: estações que nunca abriram como espinha |
| CASO-042 | Fratura Severa de Coluna em Queda Noturna | B | ST-TR22 | Queda com lesão na escola vazia; resgate de emergência como beat narrativo |
| CASO-043 | Invasões Massivas em Silos e Centro Comercial | B | ST-TR11 | Invasões em massa a silo/shopping desativado; alerta do fórum + subcultura |
| CASO-044 | Desaparecimento dos Faroleiros das Ilhas Flannan | A | **TR-19** | Torre de vigia da Usina: logs pulados, mesa posta, ninguém na torre |
| CASO-045 | Restauro Clandestino do Relógio do Panthéon | A | **TR-20** | Relógio da Matriz restaurado em segredo por grupo precursor da Confraria |
| CASO-046 | Homicídio de Modelo em Beelitz por Fotógrafo | B | **TR-21** | Darkroom do porão da Usina; negativos de vítima não registrada (cruzamento TR-08) |
| CASO-047 | O massacre da Segunda Guerra em Oradour-sur-Glane | A | TEX (TR-03/TR-09) | **Só estrutura espacial**: vila apagada do mapa (evacuada p/ a Usina) — nenhum evento copiado |
| CASO-048 | Cidade Fantasma de Areia em Kolmanskop | B | ST-TR09 | Alojamentos do Ramal sendo retomados pela mata; decadência parada |
| CASO-049 | Vilarejo Evacuado de Imber | B | ST-TR03 | Vila evacuada por área de restrição militar (proibição 9) junto à Usina |
| CASO-050 | Cidade Fantasma em "Decadência Parada" em Bodie | B | VIN | Ponto fotográfico de decadência preservada (Casarão/alojamentos) |
| CASO-051 | Vilarejo Deserto pós-Guerra em Kayaköy | B | RES | Textura de vila deserta; reserva p/ trilha pós-demo |
| CASO-052 | Sanatório e Hospital Psiquiátrico de Poveglia | B | **TR-30** | Enfermaria/hospital isolado da Usina: a espinha médica de Tapera |
| CASO-053 | Torre de Resfriamento da Usina IM em Charleroi | C | **TR-27** | Torre de resfriamento como segundo polo vertical (par de CASO-021) |
| CASO-054 | As Ruínas do Chateau Champtoce | C | ST-TR02 | Ruína senhorial no caminho do Casarão; romantismo colonial apodrecido |
| CASO-055 | Antiga Delegacia da Rua Vyatka em Moscou | A/B | ST-TR11 | Delegacia antiga (1911) como arquivo morto de Tapera (NW) |
| CASO-056 | Hudson River State Psychiatric Hospital | C | ST-TR30 | Ala psiquiátrica da enfermaria; prontuários e alas seladas |
| CASO-057 | Estação Abandonada no Túnel Twin Peaks | B | ST-TR28 | Estação desativada dentro do túnel do Ramal |
| CASO-058 | Estação Court Street e Museu de Trânsito | B | ST-TR28 | Estação-museu de dia / passagem selada de noite |
| CASO-059 | Estação Fantasma de Aldwych no Metrô de Londres | B | ST-TR28 | Estação-fantasma lacrada para sempre (acesso clandestino) |
| CASO-060 | Estação Inacabada de North End em Londres | B | ST-TR28 | Estação nunca inaugurada — a sub-trama central de TR-28 |
| CASO-061 | Relíquias em Notting Hill Gate | B | ST-TR28 | Poço/elevador lacrado com relíquias em estação do Ramal |
| CASO-062 | Estação Oculta de Banco no Metrô de Barcelona | B | ST-TR28 | Estação-cofre usada por facção (Ouroboros) |
| CASO-063 | Estação Gaudi sem Acesso Público | B | ST-TR28 | Estação cavada sem abertura pública; acesso só de manutenção |
| CASO-064 | Usina Monumental Packard Automotive Plant | B | TEX (TR-27) | Escala monumental industrial como textura dos galpões da Usina |
| CASO-065 | Sede Abandonada do Partido Comunista Búlgaro | B | ST-TR03 | Monumento do regime abandonado na Crista SE (propaganda da ditadura) |
| CASO-066 | Complexo Hospitalar Deserto em Namie | B | ST-TR30 | Hospital deserto pós-evacuação → ala da Usina interditada por “risco estrutural” |
| CASO-067 | Cemitério Pré-Guerra Civil Isolado em Floresta | C | **TR-29** | Cemitério pioneiro a 1h de trilha na mata Norte; sepulturas sem registro |
| CASO-068 | Ataque de Urso Grizzly e Resgate de Colin Dowler | A | **TR-26** | Ataque de **onça-parda** (sem urso em Tapera) na Crista; socorro em acampamento |
| CASO-069 | O Crime Não Solucionado na Fazenda Hinterkaifeck | A/B | **TR-25** | Fazenda isolada: autor ficou dias no local após o crime; rastros em lama/folhas |
| CASO-070 | Desaparecimento de Maura Murray em Rodovia | B | **TR-24** | Carro batido em curva da estrada da Serra; ocupante recusa ajuda e some na mata |

## Notas de governança desta auditoria

1. **Contagem**: 70 casos → 18 novas trilhas (TR-13…TR-30, algumas compostas por 2+ casos), 25 sub-tramas, 6 vinhetas, 3 texturas, 1 reserva. Nenhum caso fora da estrutura foi descartado sem destino.
2. **Sensíveis** (027 prontuários reais, 032–039/046/047/069/070 vítimas): usar só a *forma* do mistério — nunca nomes, datas, locais ou circunstâncias. CASO-047 entra apenas como “vila apagada do mapa”, sem evento histórico copiado.
3. **Validação ao autorar cada TR**: conferir a Registros completos no JSON do mapa; declarar `clue_flag`s; rodar a busca de termos reais (lista desta tabela) sobre `TRILHAS.MD`/sprints antes de aprovar; testar conclusão com qualquer personagem.
4. Esta tabela é a **única** correspondência CASO↔TR. Se uma trilha mudar de espinha, a mudança nasce aqui primeiro e sobe para `TRILHAS.MD`.
