# BASE DE DADOS FORENSE E COMPILAÇÃO INTEGRAL DE URBEX: GUIA DE LEVEL DESIGN, PUZZLES E MISSÕES PARA AGENTES DE IA

## ESPECIFICAÇÃO DE INGESTÃO E QUERY PARA AGENTES DE IA (AI AGENT INGESTION GUIDE)

O presente documento constitui a base de dados oficial e exaustiva extraída do relatório forense sobre Exploração Urbana (Urbex), instalações derelitas e ocorrências em locais isolados. Esta versão foi re-arquitetada para consumo algorítmico e ingestão direta por Agentes de IA focados em desenvolvimento de jogos (Game Design, Level Design e Quest Generation).

### Protocolo de Leitura e Ingestão de Dados por LLMs
1. **Indexação por ID Sequencial**: Cada registro mantém um identificador único de formato  (de  a ). Os agentes podem referenciar e invocar casos específicos como sementes procedurais de missões.
2. **Camada Dupla de Fatos e Metadados**:
   - **Camada Forense Original (Campos 1 a 6)**: Fatos reais e rigorosamente fundamentados nas fontes primárias/secundárias (localização geográfica, fontes de informação, histórico e limitações da fonte).
   - **Camada de Metadados de Game Design**: Tradução estruturada do caso em tipologia de nível, perigos ambientais/riscos, objetos interagíveis (loot/documentos) e gatilhos de gameplay (puzzles/missões).
3. **Mapeamento de Regras Físicas e Narrativas**: O agente deve utilizar a Seção 4 para definir as constantes de físicas do jogo (taxa de colapso de estruturas, visibilidade sob escuridão, estresse térmico/cognitivo do jogador e mecânicas de privacidade/evidências).

---

## 1. INTRODUÇÃO E ENQUADRAMENTO PATRIMONIAL-FORENSE

A degradação de estruturas físicas e o abandono de espaços industriais, hospitalares, militares e de transporte configuram um fenômeno global de interesse para a arqueologia industrial, a sociologia urbana e a análise forense de riscos. A exploração urbana, vulgarmente denominada *urbex*, envolve o adentramento não autorizado em instalações desativadas, túneis subterrâneos, edifícios em ruínas e zonas isoladas. Embora motivada pela preservação documental, fotografia artística ou busca por entretenimento, essa prática expõe os indivíduos a vetores severos de risco, incluindo colapso estrutural, contaminação ambiental, agressões criminais e fatalidades por queda ou submersão.

Simultaneamente, áreas naturais isoladas, acampamentos remotos e infraestruturas periféricas são frequentemente palco de ocorrências perturbadoras, desaparecimentos sem explicação imediata ou episódios em que a falha cognitiva sob estresse ambiental culmina em tragédia. A ausência de manutenção e de fiscalização contínua nesses espaços permite não apenas a deterioração material, mas também o descarte inadvertido de arquivos confidenciais de Estado e restos mortais humanos.

O presente documento constitui a base de dados oficial de catalogação exaustiva de casos documentados nas fontes primárias e secundárias disponibilizadas. Todos os registros apresentados abstêm-se de extrapolações teóricas não fundamentadas, restringindo-se estritamente aos fatos evidenciados nos relatórios oficiais, matérias jornalísticas e depoimentos registrados.

---

## 2. ÍNDICE MATRIZ DOS CASOS E DECODIFICAÇÃO PARA GAMEDEV

A tabela a seguir sumariza a totalidade dos 70 registros catalogados na base de dados, detalhando o identificador sequencial, o título do relato, a tipologia do ambiente e a referência de origem.

### Tabela Matriz dos 70 Casos
| ID do Caso | Título Resumido | Tipologia do Ambiente / Local | Fonte de Origem |
| :--- | :--- | :--- | :--- |
| CASO-001 | Queda Fatal no Elevador Bunge Tower | Bunge Tower, elevador de grãos desativado no bairro de Como, Minneapolis, Minnesota (EUA). | MPR News (Reportagem de Mukhtar M. Ibrahim). |
| CASO-002 | Ascensão de Alto Risco em Mill Hell | Mill Hell, moinho industrial abandonado em Minneapolis, Minnesota (EUA). | MPR News. |
| CASO-003 | Queda Mortal em Poço de Escada na Plaza Tower | Plaza Tower, arranha-céu comercial desocupado em Nova Orleans, Louisiana (EUA). | WWL Louisiana / Beverly Law / KOMO News. |
| CASO-004 | Abrigo da Guerra Fria Destruído por Incêndio | Bunker subterrâneo de proteção pessoal da era da Guerra Fria em área florestal. | Discover-re (Relato registrado pelo usuário "Secretly_psycho"). |
| CASO-005 | Imóvel Confiscado e Suposta Cena de Execução | Residência desocupada apreendida pela polícia de uma gangue de motociclistas. | Discover-re (Relato registrado pelo usuário "YaSeeTheThingIs"). |
| CASO-006 | Encontro com Restos Orgânicos em Tubulação | Tubulação de esgoto e poço de visita subterrâneo em área de mata. | Discover-re (Relato registrado pelo explorador "Z" e parceiros). |
| CASO-007 | Habitação Clandestina sob Ponte de Canal | Vão inferior e margem estreita de ponte sobre canal em San Bernardino, Califórnia (EUA). | Discover-re (Relato registrado pelo inspetor "cavt949"). |
| CASO-008 | Perseguição Veicular em Campus Universitário | Edifício de três andares em campus universitário abandonado prestes a sofrer demolição. | Did You Know Facts (Relato número 16). |
| CASO-009 | Armazenamento de Luvas Congeladas em Fábrica | Terceiro andar de um complexo fabril abandonado. | Reddit AskReddit. |
| CASO-010 | Incêndio Seletivo em Sala de Arquivos Mortos | Edifício comercial térreo de escritórios abandonado. | Reddit AskReddit. |
| CASO-011 | Descarte de Morfina em Bunkers Industriais | Sistema de bunkers subterrâneos abaixo de um complexo fabril desativado no Leste Europeu. | Reddit AskReddit. |
| CASO-012 | Descoberta de Esqueleto Algemado Subterrâneo | Porão/área subterrânea de uma residência abandonada em local isolado. | Reddit AskReddit. |
| CASO-013 | Tambor Industrial em Sanitário de Drive-In | Edifício de conveniência e sanitários de um cinema drive-in abandonado em Bolingbrook, Illinois (EUA). | Reddit AskReddit. |
| CASO-014 | Danos Patrimoniais na Echo Canyon School | Instalações desativadas da Echo Canyon School em Phoenix, Arizona (EUA). | Beverly Law / Arizona Republic / 12 News. |
| CASO-015 | Invasão e Detecção Térmica em Arranha-Céu | Arranha-céu em construção desocupado na Rio Salado Parkway, Tempe, Arizona (EUA). | Beverly Law / Arizona Republic / 12 News. |
| CASO-016 | Queda Estrutural e Projeção de Objetos | Fruen Mill (moinho abandonado) e U.S. Bank Stadium em Minneapolis, Minnesota (EUA). | Bring Me The News. |
| CASO-017 | Expofilia de Prontuários Criminais em Moscou | Prédio de dois andares na Rua Bolshaya Cheremushkinskaya, Moscou (Rússia), antigo complexo policial e do Serviço Federal de Migração (FMS). | Meduza / Lana Sator / Kommersant. |
| CASO-018 | Frasco com Restos Autopsiados no D.C. General | Ala desativada do complexo hospitalar D.C. General Hospital em Washington, D.C. (EUA). | CBS News / The Washington Post. |
| CASO-019 | Maternidade Degradada na Zona de Pripyat | Maternidade e hospital geral em Pripyat, Zona de Exclusão de Chernobyl (Ucrânia). | CBS News / The Guardian (Registros do fotógrafo David McMillan). |
| CASO-020 | Crimes Homicidas no Sanatório Beelitz-Heilstätten | Sanatório e complexo hospitalar militar de Beelitz-Heilstätten (60 edifícios), Brandenburgo (Alemanha). | CBS News / Readers Digest / Abandoned Berlin. |
| CASO-021 | Queda Fatal em Passarela de Usina Térmica | Hearn Thermal Generating Station, usina térmica abandonada em Toronto (Canadá). | Wikipedia (Seção Urban Exploration). |
| CASO-022 | Arrasto por Enxurrada em Galeria Pluvial | Sistema subterrâneo de galerias de drenagem pluvial ao longo do Rio Mississippi em Saint Paul, Minnesota (EUA). | Wikipedia (Seção Urban Exploration). |
| CASO-023 | Queda em Escada em Caracol no Castelo de Ragnit | Ruínas medievais do Castelo de Ragnit em Neman, Oblast de Kaliningrado (Rússia). | Wikipedia (Seção Urban Exploration). |
| CASO-024 | Colapso de Bordas de Laje em Yekaterinburg | Cobertura de um edifício abandonado de um pavimento em Yekaterinburg (Rússia). | Wikipedia (Seção Urban Exploration). |
| CASO-025 | Ruptura de Telhado Industrial em Totnes | Cobertura industrial de fábrica abandonada em Totnes, Devon (Reino Unido). | Wikipedia (Seção Urban Exploration). |
| CASO-026 | Acidente Fatal de Criador de Conteúdo | Edifício abandonado em Moscou (Rússia). | Wikipedia (Seção Urban Exploration). |
| CASO-027 | Exposição de Prontuários no St. Philip's Hospital | St. Philip's Hospital, hospital geral em Malta desativado desde 2012. | Urbandoned (Documentário em vídeo no YouTube). |
| CASO-028 | Morgue de Pedra e Afrescos Degradados na Itália | Sanatório/Villa histórica desativada no topo de colina na Itália. | Registro em vídeo de equipe de Urbex. |
| CASO-029 | A Câmera Perdida nas Catacumbas de Paris | Galerias profundas e não oficiais das Catacumbas de Paris (França). | Documentário de Francis Freedland / Registros de Catáfilos. |
| CASO-030 | Cinema e Bar Subterrâneo do Grupo Les UX | Caverna subterrânea sob a praça do Trocadéro, Catacumbas de Paris (França). | Les UX / Polícia de Paris / The Guardian / Wikipedia. |
| CASO-031 | O Desaparecimento de Philibert Aspairt | Galerias subterrâneas de extração de pedra abaixo de Paris (França). | Registros do Hospital Val-de-Grâce / Lendas das Catacumbas de Paris. |
| CASO-032 | A Tragédia dos Cinco de Yuba em Plumas | Estrada isolada de montanha e trailer do Serviço Florestal dos EUA (Rogers Cow Camp), Floresta Nacional de Plumas (CA, EUA). | Registros Policiais / Plumas National Forest / Podcasts True Crime. |
| CASO-033 | Desaparecimento de Middie Rivers | Área florestal de Bickford Hollow, próxima a Glastenbury Mountain (VT, EUA). | Registros de Vermont / Pesquisas de Joseph A. Citro. |
| CASO-034 | Desaparecimento de Paula Jean Welden | Trilha de caminhada Long Trail nas imediações de Glastenbury Mountain (VT, EUA). | Registros de Vermont / Bennington College. |
| CASO-035 | Sumiço de James E. Tedford em Linha de Ônibus | Ônibus de viagem interestadual em trânsito com destino a Bennington, Vermont (EUA). | Registros Estaduais de Vermont. |
| CASO-036 | Desaparecimento do Menor Paul Jepson | Caminhonete estacionada em fazenda familiar nas imediações de Bennington (VT, EUA). | Registros Estaduais de Vermont. |
| CASO-037 | Ocorrência com Frieda Langer em Somerset | Acampamento nas imediações do Reservatório Somerset, Glastenbury (VT, EUA). | Registros Estaduais de Vermont. |
| CASO-038 | Morte de Carol Herrick em Glastenbury | Área florestal a nordeste da cidade fantasma de Glastenbury, Vermont (EUA). | Weekly Spooky / Registros Regionais de Vermont. |
| CASO-039 | Os Homicídios do Lago Bodom | Acampamento selvagem às margens do Lago Bodom em Espoo (Finlândia). | Registros da Polícia da Finlândia / Yle / Wikipedia. |
| CASO-040 | O Túnel da Morte no Sanatório Waverly Hills | Sanatório Waverly Hills e seu túnel subterrâneo motorizado de 500 pés em Louisville, Kentucky (EUA). | FrightMaps / American Hauntings / Registros Hospitalares de Kentucky. |
| CASO-041 | A Malha Inacabada do Metrô de Cincinnati | Túneis subterrâneos de 2,2 milhas e 4 estações inacabadas sob a Central Parkway em Cincinnati, Ohio (EUA). | Arquivos de Engenharia da Cidade de Cincinnati / Wikipedia / Ronny Salerno. |
| CASO-042 | Fratura Severa de Coluna em Queda Noturna | Edifício urbano em ruínas de múltiplos pavimentos. | Fstoppers / Sydney Morning Herald (Relato da artista "Slippn"). |
| CASO-043 | Invasões Massivas em Silos e Centro Comercial | Damen Silos (silos de grãos de 15 andares em Chicago) e North Randall Mall (shopping abandonado em Ohio). | Columbia Chronicle (Depoimentos de Michael Kinsch e Johnny Lawless). |
| CASO-044 | Desaparecimento dos Faroleiros das Ilhas Flannan | Farol da Ilha de Eilean Mòr, grupo das Ilhas Flannan, Hébridas Exteriores (Escócia). | National Records of Scotland / Northern Lighthouse Board / Relatório do Supt. Muirhead. |
| CASO-045 | Restauro Clandestino do Relógio do Panthéon | Cavidade oculta sob a cúpula do monumento Panthéon em Paris (França). | Les UX / Wikipedia (Seção Les UX / Urban Exploration). |
| CASO-046 | Homicídio de Modelo em Beelitz por Fotógrafo | Prédio desativado no complexo hospitalar de Beelitz-Heilstätten (Alemanha). | Abandoned Berlin / Imprensa Alemã. |
| CASO-047 | O massacre da Segunda Guerra em Oradour-sur-Glane | Vilarejo histórico de Oradour-sur-Glane (França). | LoveExploring / Registros Históricos da França. |
| CASO-048 | Cidade Fantasma de Areia em Kolmanskop | Cidade mineradora abandonada de Kolmanskop, Parque Nacional Tsau Khaeb (Namíbia). | LoveExploring / Parque Nacional Tsau Khaeb. |
| CASO-049 | Vilarejo Evacuado de Imber | Vilarejo isolado de Imber em Salisbury Plain, Wiltshire (Reino Unido). | LoveExploring / Ministério da Defesa do Reino Unido. |
| CASO-050 | Cidade Fantasma em "Decadência Parada" em Bodie | Bodie State Historic Park, Califórnia (EUA). | LoveExploring / California State Parks. |
| CASO-051 | Vilarejo Deserto pós-Guerra em Kayaköy | Povoado histórico de Kayaköy (Turquia). | LoveExploring. |
| CASO-052 | Sanatório e Hospital Psiquiátrico de Poveglia | Ilha de Poveglia na Lagoa de Veneza (Itália). | LoveExploring / Registros da Lagoa de Veneza. |
| CASO-053 | Torre de Resfriamento da Usina IM em Charleroi | Power Plant IM (usina a carvão) e sua torre de resfriamento em Charleroi (Bélgica). | Paul Finch / Muppix. |
| CASO-054 | As Ruínas do Chateau Champtoce | Ruínas do Chateau Champtoce em Maine, França Central. | Paul Finch. |
| CASO-055 | Antiga Delegacia da Rua Vyatka em Moscou | Edifício histórico de 1911 na Rua Vyatka, Moscou (Rússia). | Meduza / Lana Sator. |
| CASO-056 | Hudson River State Psychiatric Hospital | Complexo psiquiátrico abandonado em Poughkeepsie, Nova York (EUA). | Two Feet Outdoors (Canal no YouTube). |
| CASO-057 | Estação Abandonada no Túnel Twin Peaks | Estação Forest Hill desativada no Túnel Twin Peaks em San Francisco, Califórnia (EUA). | Documentário de Trânsito no YouTube. |
| CASO-058 | Estação Court Street e Museu de Trânsito | Estação Court Street em Brooklyn, Nova York (EUA). | Documentário de Trânsito no YouTube. |
| CASO-059 | Estação Fantasma de Aldwych no Metrô de Londres | Estação Aldwych (ramal desativado da Piccadilly Line), Londres (Reino Unido). | The Guardian. |
| CASO-060 | Estação Inacabada de North End em Londres | Estação North End na Northern Line, Londres (Reino Unido). | The Guardian. |
| CASO-061 | Relíquias em Notting Hill Gate | Poço de elevador lacrado na estação Notting Hill Gate, Londres (Reino Unido). | The Guardian (Relato de Tom Moran). |
| CASO-062 | Estação Oculta de Banco no Metrô de Barcelona | Estação subterrânea Banco no Metrô de Barcelona (Espanha). | The Guardian. |
| CASO-063 | Estação Gaudi sem Acesso Público | Estação Gaudi no Metrô de Barcelona (Espanha). | The Guardian. |
| CASO-064 | Usina Monumental Packard Automotive Plant | Complexo industrial Packard Automotive Plant em Detroit, Michigan (EUA). | CNRS News (Entrevista com o historiador Nicolas Offenstadt). |
| CASO-065 | Sede Abandonada do Partido Comunista Búlgaro | Monumento de Buzludzha no topo da montanha Buzludzha (Bulgária). | CNRS News. |
| CASO-066 | Complexo Hospitalar Deserto em Namie | Hospital desocupado na cidade de Namie, Fukushima (Japão). | CBS News. |
| CASO-067 | Cemitério Pré-Guerra Civil Isolado em Floresta | Zona de mata densa a uma hora de caminhada de qualquer rodovia conhecida. | Reddit AskReddit. |
| CASO-068 | Ataque de Urso Grizzly e Resgate de Colin Dowler | Trilha em montanha remota (Canadá). | The Crux: True Survival Stories Podcast / Canadian Blood Services. |
| CASO-069 | O Crime Não Solucionado na Fazenda Hinterkaifeck | Fazenda isolada de Hinterkaifeck (Alemanha). | RockSiders / Arquivos Criminais da Baviera. |
| CASO-070 | Desaparecimento de Maura Murray em Rodovia | Rota 112 em área rural de Woodsville, New Hampshire (EUA). | Reddit r/vermont / Polícia de New Hampshire. |

### Mapeamento de Tipologias de Ambiente para Level Design
A distribuição dos 70 casos pelas categorias de níveis de jogo permite organizar a progressão e a variedade de cenários do jogo:

| Categoria de Tipologia de Nível | Quantidade de Casos Catalogados |
| :--- | :--- |
| Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma | 15 |
| Ambiente Selvagem / Acampamento Isolado & Floresta Nativa | 13 |
| Instalação Médica / Sanatório & Hospital Abandonado | 11 |
| Edificação Urbana / Arranha-Céu & Estrutura Inacabada | 6 |
| Complexo Industrial / Estrutura de Alta Verticalidade | 5 |
| Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais | 5 |
| Instalação Militar / Bunker & Abrigo Antiatômico | 4 |
| Patrimônio Histórico / Arquitetura Residencial & Pontes | 4 |
| Subterrâneo / Galerias Pluviais & Redes de Esgoto | 3 |
| Prédio Governamental / Delegacia & Arquivo Morto | 2 |
| Subterrâneo Profundo / Catacumbas & Necrópoles Subterrâneas | 2 |

---

## 3. CATALOGAÇÃO DETALHADA DOS CASOS EXTRATOS COM METADADOS DE GAMEDEV

### CASO-001: Queda Fatal no Elevador Bunge Tower
* **1. ID e Título do Caso**: CASO-001 - Queda Fatal no Elevador Bunge Tower.
* **2. Fonte**: MPR News (Reportagem de Mukhtar M. Ibrahim).
* **3. Local / Ambiente**: Bunge Tower, elevador de grãos desativado no bairro de Como, Minneapolis, Minnesota (EUA).
* **4. Resumo do Relato**: Emily Roland, estudante de 20 anos da Universidade de Minnesota, adentrou a estrutura desativa acompanhada de outros exploradores. Durante a ascensão no interior do edifício industrial, a jovem caiu de uma escada metálica de grande altura, sofrendo ferimentos fatais. O local é recorrentemente invadido por praticantes de *urbex* para captura de fotos do panorama urbano.
* **5. Elementos Chave / Detalhes**: Escadas metálicas deterioradas, vertigem de altura, equipamento fotográfico, ausência de iluminação e barreiras físicas de proteção.
* **6. Observações / Limitações da Fonte**: A matéria jornalística confirma o óbito por intermédio de fontes policiais e universitárias, mas não fornece a perícia detalhada sobre a integridade da escada no momento da queda.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Complexo Industrial / Estrutura de Alta Verticalidade
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-002: Ascensão de Alto Risco em Mill Hell
* **1. ID e Título do Caso**: CASO-002 - Ascensão de Alto Risco em Mill Hell.
* **2. Fonte**: MPR News.
* **3. Local / Ambiente**: Mill Hell, moinho industrial abandonado em Minneapolis, Minnesota (EUA).
* **4. Resumo do Relato**: Um adolescente de 16 anos subiu até o topo do complexo fabril, posicionando-se em um beiral suspenso a 300 pés de altura com as pernas penduradas no vácuo. No local, operou uma câmera GoPro e gravou *selfies* com o celular. O jovem admitiu realizar manobras de extremo risco em locais análogos, incluindo pendurar-se em guindastes operacionais apenas com uma das mãos.
* **5. Elementos Chave / Detalhes**: Beiral suspenso a 300 pés, câmeras digitais, guindastes, celular, ausência total de equipamentos de ancoragem ou segurança.
* **6. Observações / Limitações da Fonte**: O sobrenome do entrevistado foi omitido na fonte para evitar sua responsabilização legal por invasão de propriedade (*trespassing*).
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-003: Queda Mortal em Poço de Escada na Plaza Tower
* **1. ID e Título do Caso**: CASO-003 - Queda Mortal em Poço de Escada na Plaza Tower.
* **2. Fonte**: WWL Louisiana / Beverly Law / KOMO News.
* **3. Local / Ambiente**: Plaza Tower, arranha-céu comercial desocupado em Nova Orleans, Louisiana (EUA).
* **4. Resumo do Relato**: Em meados de agosto de 2026, um grupo de adolescentes rompeu a cerca de proteção do perímetro da Plaza Tower. Ao escalarem uma escadaria interna desprovida de corrimão, um jovem de 17 anos despencou por múltiplos andares, falecendo instantaneamente. Um segundo adolescente sofreu lacerações e traumas severos, necessitando de remoção hospitalar urgente.
* **5. Elementos Chave / Detalhes**: Perímetro de cerca violado, escadaria sem proteção lateral, poço vertical desprotegido, escuridão interna.
* **6. Observações / Limitações da Fonte**: Relato fundamentado em comunicados oficiais do Departamento de Polícia de Nova Orleans (NOPD).
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-004: Abrigo da Guerra Fria Destruído por Incêndio
* **1. ID e Título do Caso**: CASO-004 - Abrigo da Guerra Fria Destruído por Incêndio.
* **2. Fonte**: Discover-re (Relato registrado pelo usuário "Secretly_psycho").
* **3. Local / Ambiente**: Bunker subterrâneo de proteção pessoal da era da Guerra Fria em área florestal.
* **4. Resumo do Relato**: Um indivíduo encontrou uma escotilha circular de cimento no solo de uma mata. No dia seguinte, forçou a abertura com pé de cabra e desceu ao abrigo. O piso estava tomado por lodo espesso, o teto apresentava uma fissura massiva e as paredes exibiam inscrições perturbadoras aludindo à morte e ao fim. Ao retornar 24 horas depois, a instalação subterrânea havia sido totalmente queimada por um incêndio recente.
* **5. Elementos Chave / Detalhes**: Escotilha de cimento, pé de cabra, lodo escorregadio, rachadura no teto, pichações ("Este é o fim", "Nós devemos morrer"), fuligem.
* **6. Observações / Limitações da Fonte**: Relato de fórum anônimo; a origem das frases nas paredes e o autor do incêndio permanecem indeterminados.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Militar / Bunker & Abrigo Antiatômico
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-005: Imóvel Confiscado e Suposta Cena de Execução
* **1. ID e Título do Caso**: CASO-005 - Imóvel Confiscado e Suposta Cena de Execução.
* **2. Fonte**: Discover-re (Relato registrado pelo usuário "YaSeeTheThingIs").
* **3. Local / Ambiente**: Residência desocupada apreendida pela polícia de uma gangue de motociclistas.
* **4. Resumo do Relato**: Um perito encarregado de avaliar danos para uma seguradora inspecionou o imóvel. As paredes estavam totalmente pintadas de branco e o piso era composto por painéis de compensado pintados em tom vermelho escuro. Ao examinar a estrutura dos compartimentos, constatou marcas e arranjos espaciais que sugeriam o confinamento prévio de uma pessoa e sua posterior execução por arma de fogo no local.
* **5. Elementos Chave / Detalhes**: Paredes brancas sem adornos, compensado vermelho escuro no piso, marcas de impacto, portas trancadas por fora.
* **6. Observações / Limitações da Fonte**: Análise subjetiva de perito privado baseada nas alterações físicas do imóvel; sem confirmação do número do processo criminal.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Prédio Governamental / Delegacia & Arquivo Morto
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-006: Encontro com Restos Orgânicos em Tubulação
* **1. ID e Título do Caso**: CASO-006 - Encontro com Restos Orgânicos em Tubulação.
* **2. Fonte**: Discover-re (Relato registrado pelo explorador "Z" e parceiros).
* **3. Local / Ambiente**: Tubulação de esgoto e poço de visita subterrâneo em área de mata.
* **4. Resumo do Relato**: Três exploradores rastejaram por 600 pés dentro de uma tubulação estreita até alcançarem uma câmara vertical. Ao tentarem seguir por um duto menor, tiveram que passar por cima de uma massa escura e orgânica que bloqueava a passagem, exalando um odor de decomposição insuportável e impregnando suas roupas com sangue. Mais adiante, o líder avistou o que parecia ser um cadáver humano, provocando vômitos e uma fuga desesperada em marcha à ré.
* **5. Elementos Chave / Detalhes**: Tubulação de 600 pés, lanternas de cabeça fracas, resíduos sangrentos, odor de decomposição, volume compatível com cadáver humano.
* **6. Observações / Limitações da Fonte**: Devido ao pânico, o grupo não confirmou a identidade do corpo nem registrou se houve notificação posterior à polícia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Galerias Pluviais & Redes de Esgoto
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-007: Habitação Clandestina sob Ponte de Canal
* **1. ID e Título do Caso**: CASO-007 - Habitação Clandestina sob Ponte de Canal.
* **2. Fonte**: Discover-re (Relato registrado pelo inspetor "cavt949").
* **3. Local / Ambiente**: Vão inferior e margem estreita de ponte sobre canal em San Bernardino, Califórnia (EUA).
* **4. Resumo do Relato**: Um inspetor de engenharia civil realizava checagem de tinta com chumbo e amianto sob uma ponte. Ao iluminar o espaço vago abaixo da estrutura rodoviária, deparou-se com uma habitação subterrânea improvisada e organizada, contendo tapetes ornamentais, sofás de grande porte, televisão, mesa com vaso de flores, quadros e cerca de 20 pessoas vivendo reunidas em escuridão total, sem fornecimento de energia elétrica.
* **5. Elementos Chave / Detalhes**: Tapete decorativo, sofás de grande porte, televisão sem energia, vaso com flores, 20 indivíduos na escuridão.
* **6. Observações / Limitações da Fonte**: O inspetor retirou-se imediatamente da cena sem interagir com os ocupantes ou registrar dados demográficos.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-008: Perseguição Veicular em Campus Universitário
* **1. ID e Título do Caso**: CASO-008 - Perseguição Veicular em Campus Universitário.
* **2. Fonte**: Did You Know Facts (Relato número 16).
* **3. Local / Ambiente**: Edifício de três andares em campus universitário abandonado prestes a sofrer demolição.
* **4. Resumo do Relato**: Um explorador percorria o térreo de um prédio deserto gravando vídeos para um amigo. Ao aproximar-se de um automóvel aparentemente desocupado na área coberta, o motor do veículo foi acionado repentinamente com os faróis acesos. O explorador ergueu as mãos e caminhou para a saída, mas o motorista começou a acelerar, acionar a buzina continuamente e perseguir o jovem em alta velocidade ao longo da alameda de acesso.
* **5. Elementos Chave / Detalhes**: Prédio de 3 andares, veículo motorizado em operação, faróis altos, acionamento contínuo de buzina, perseguição veicular em área aberta.
* **6. Observações / Limitações da Fonte**: O explorador salvou o registro em vídeo da fuga, mas a identidade do motorista e a razão da agressão não foram descobertas.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-009: Armazenamento de Luvas Congeladas em Fábrica
* **1. ID e Título do Caso**: CASO-009 - Armazenamento de Luvas Congeladas em Fábrica.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Terceiro andar de um complexo fabril abandonado.
* **4. Resumo do Relato**: Durante a estação invernal, um explorador de 13 anos acessou as ruínas de uma fábrica onde o segundo pavimento já havia desabado. No terceiro andar, encontrou dois coolers industriais preenchidos até a borda com luvas de borracha. As luvas haviam sido cheias com água no verão e congelaram com o frio rigoroso, criando a aparência exata de dezenas de mãos humanas decepadas preservadas dentro de blocos de gelo.
* **5. Elementos Chave / Detalhes**: Estrutura industrial com desabamento parcial, coolers térmicos de grande porte, luvas de borracha cheias de gelo em formato de mãos.
* **6. Observações / Limitações da Fonte**: Relato de memória pessoal de usuário sem identificação dos autores da instalação artística ou trote.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-010: Incêndio Seletivo em Sala de Arquivos Mortos
* **1. ID e Título do Caso**: CASO-010 - Incêndio Seletivo em Sala de Arquivos Mortos.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Edifício comercial térreo de escritórios abandonado.
* **4. Resumo do Relato**: Um explorador adentrou um prédio de escritórios desativado e constatou que quase todas as dependências permaneciam intactas, contendo mesas, cadeiras e suprimentos organizados. A única exceção era a sala de arquivos mortos contendo armários de documentos, que havia sido destruída por um incêndio focado e violento, mantendo os cômodos adjacentes preservados sem marcas de fogo.
* **5. Elementos Chave / Detalhes**: Armários de arquivo metálicos, queima seletiva por fogo restrita a uma sala, preservação total das dependências ao redor.
* **6. Observações / Limitações da Fonte**: O autor do relato não divulgou a localização geográfica nem a identidade da empresa proprietária do imóvel.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-011: Descarte de Morfina em Bunkers Industriais
* **1. ID e Título do Caso**: CASO-011 - Descarte de Morfina em Bunkers Industriais.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Sistema de bunkers subterrâneos abaixo de um complexo fabril desativado no Leste Europeu.
* **4. Resumo do Relato**: Exploradores acessaram a rede de abrigos subterrâneos sob uma fábrica desativada. Durante a inspeção das salas de concreto, encontraram múltiplos compartimentos cujos pisos estavam cobertos por estojos de primeiros socorros militares abertos e rasgados. Milhares de ampolas e seringas de morfina vazias encontravam-se espalhadas pela instalação.
* **5. Elementos Chave / Detalhes**: Bunker de concreto subterrâneo, kits de primeiros socorros militares violados, ampolas descartáveis e agulhas de morfina vazias.
* **6. Observações / Limitações da Fonte**: Fonte anônima em fórum; não há indicação do ano exato do acesso ou do país específico do Leste Europeu.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Militar / Bunker & Abrigo Antiatômico
  * **Perigos Ambientais & Riscos**: Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-012: Descoberta de Esqueleto Algemado Subterrâneo
* **1. ID e Título do Caso**: CASO-012 - Descoberta de Esqueleto Algemado Subterrâneo.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Porão/área subterrânea de uma residência abandonada em local isolado.
* **4. Resumo do Relato**: Um grupo de jovens em viagem de carro fez uma parada em uma zona rural e adentrou uma casa em ruínas. Ao projetarem a iluminação no piso de terra de uma câmara subterrânea, avistaram um esqueleto humano parcialmente enterrado na sujeira. Os restos mortais apresentavam os braços posicionados nas costas com os pulsos presos por algemas metálicas.
* **5. Elementos Chave / Detalhes**: Piso de terra batida, esqueleto humano parcialmente sepultado, algemas metálicas presas aos pulsos nas costas.
* **6. Observações / Limitações da Fonte**: Os jovens não tocaram nos restos mortais e fugiram do local tomados pelo pânico, sem confirmar o posterior acionamento da polícia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Patrimônio Histórico / Arquitetura Residencial & Pontes
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-013: Tambor Industrial em Sanitário de Drive-In
* **1. ID e Título do Caso**: CASO-013 - Tambor Industrial em Sanitário de Drive-In.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Edifício de conveniência e sanitários de um cinema drive-in abandonado em Bolingbrook, Illinois (EUA).
* **4. Resumo do Relato**: Na primavera de 2008, dois exploradores acessaram o prédio de serviços de um cinema drive-in desativado. Em escuridão total dentro do bloco de sanitários, a lanterna ilumiou um tambor industrial de plástico azul de 55 galões posicionado no centro do cômodo. Após grande apreensão quanto ao conteúdo, a verificação confirmou que o recipiente continha apenas água da chuva acumulada por vazamentos do teto.
* **5. Elementos Chave / Detalhes**: Tambor plástico azul de 55 galões, água da chuva cristalina, escuridão total, estrutura de sanitários degradada.
* **6. Observações / Limitações da Fonte**: O relato resolve a suspeita inicial de forma direta e sem desdobramentos criminais.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Complexo Industrial / Estrutura de Alta Verticalidade
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-014: Danos Patrimoniais na Echo Canyon School
* **1. ID e Título do Caso**: CASO-014 - Danos Patrimoniais na Echo Canyon School.
* **2. Fonte**: Beverly Law / Arizona Republic / 12 News.
* **3. Local / Ambiente**: Instalações desativadas da Echo Canyon School em Phoenix, Arizona (EUA).
* **4. Resumo do Relato**: Entre outubro e novembro de 2026, três adolescentes e um jovem de 18 anos efetuaram invasões recorrentes à escola recém-fechada para a produção de conteúdo *urbex*. Nas incursões, vandalizaram a infraestrutura e furtaram equipamentos de informática do Distrito Escolar Unificado de Scottsdale, gerando um prejuízo de cerca de US$ 283.000.
* **5. Elementos Chave / Detalhes**: Equipamentos de informática destruídos e furtados, portas arrombadas, invasão continuada, indiciamento por furto qualificado.
* **6. Observações / Limitações da Fonte**: Evento confirmado oficialmente pelas investigações do Departamento de Polícia de Phoenix e pela promotoria do Condado de Maricopa.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-015: Invasão e Detecção Térmica em Arranha-Céu
* **1. ID e Título do Caso**: CASO-015 - Invasão e Detecção Térmica em Arranha-Céu.
* **2. Fonte**: Beverly Law / Arizona Republic / 12 News.
* **3. Local / Ambiente**: Arranha-céu em construção desocupado na Rio Salado Parkway, Tempe, Arizona (EUA).
* **4. Resumo do Relato**: Em meados de novembro de 2026, moradores de edifícios vizinhos alertaram a polícia sobre luzes no interior de uma obra de 19 andares. A Polícia de Tempe mobilizou um drone equipado com câmera térmica, confirmando a presença de invasores no 15º andar da edificação desprovida de paredes externas ou parapeitos. Seis adultos e sete adolescentes foram detidos por invasão de propriedade.
* **5. Elementos Chave / Detalhes**: Arranha-céu de 19 andares sem paredes/janelas, drone policial com visão térmica, 13 invasores detidos no 15º andar.
* **6. Observações / Limitações da Fonte**: Relatório policial oficial; não foram registrados ferimentos graves durante a abordagem.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-016: Queda Estrutural e Projeção de Objetos
* **1. ID e Título do Caso**: CASO-016 - Queda Estrutural e Projeção de Objetos.
* **2. Fonte**: Bring Me The News.
* **3. Local / Ambiente**: Fruen Mill (moinho abandonado) e U.S. Bank Stadium em Minneapolis, Minnesota (EUA).
* **4. Resumo do Relato**: Em 2026, o Departamento de Polícia de Minneapolis (MPD) registrou aumento acentuado em invasões para *urbex*. Em um dos casos, um invasor sofreu uma queda vertical de 20 andares em uma estrutura abandonada. Em outro incidente no mesmo período, um explorador arremessou um pé de cabra do alto de um edifício em direção à via pública. Oito e quinze prisões foram efetuadas pela MPD.
* **5. Elementos Chave / Detalhes**: Moinho de grãos abandonado, arremesso de pé de cabra do alto de edifício, queda de 20 andares, estádio violado.
* **6. Observações / Limitações da Fonte**: Comunicado oficial consolidado emitido pelo porta-voz da polícia local (Parten) agregando múltiplos eventos ocorridos na cidade.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Complexo Industrial / Estrutura de Alta Verticalidade
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-017: Expofilia de Prontuários Criminais em Moscou
* **1. ID e Título do Caso**: CASO-017 - Expofilia de Prontuários Criminais em Moscou.
* **2. Fonte**: Meduza / Lana Sator / Kommersant.
* **3. Local / Ambiente**: Prédio de dois andares na Rua Bolshaya Cheremushkinskaya, Moscou (Rússia), antigo complexo policial e do Serviço Federal de Migração (FMS).
* **4. Resumo do Relato**: Em agosto de 2018, a exploradora Lana Sator adentrou o prédio desativado por uma janela aberta, notando que o portão principal estava sem tranca ou vigilância. No interior, descobriu milhares de documentos oficiais abandonados contendo dados confidenciais da polícia, prontuários criminais originais, relatórios de investigação e passaportes mantidos sem proteção desde a reforma ministerial de 2013.
* **5. Elementos Chave / Detalhes**: Janelas abertas, portão destrancado, pilhas de prontuários criminais, documentos migratórios, passaportes originais descartados.
* **6. Observações / Limitações da Fonte**: A publicação das imagens na internet gerou a abertura imediata de inquérito criminal por negligência pelo Comitê de Investigação de Moscou.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-018: Frasco com Restos Autopsiados no D.C. General
* **1. ID e Título do Caso**: CASO-018 - Frasco com Restos Autopsiados no D.C. General.
* **2. Fonte**: CBS News / The Washington Post.
* **3. Local / Ambiente**: Ala desativada do complexo hospitalar D.C. General Hospital em Washington, D.C. (EUA).
* **4. Resumo do Relato**: Em 2010, durante acesso a um edifício não utilizado nas dependências do hospital público da capital norte-americana, um fotógrafo encontrou um grande frasco de conservação de laboratório com a etiqueta "Bebês que foram Autopsiados" (*Babies that have been Autopsied*). O recipiente continha corpos e restos mortais humanos fetais e infantis que jamais receberam sepultamento ou destinação sanitária.
* **5. Elementos Chave / Detalhes**: Prédio hospitalar deserto, frasco de conservação de vidro, etiqueta formal impressa, restos mortais fetais/infantis.
* **6. Observações / Limitações da Fonte**: Reportagem investigativa confirmada pela imprensa e por autoridades de saúde do distrito de Columbia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-019: Maternidade Degradada na Zona de Pripyat
* **1. ID e Título do Caso**: CASO-019 - Maternidade Degradada na Zona de Pripyat.
* **2. Fonte**: CBS News / The Guardian (Registros do fotógrafo David McMillan).
* **3. Local / Ambiente**: Maternidade e hospital geral em Pripyat, Zona de Exclusão de Chernobyl (Ucrânia).
* **4. Resumo do Relato**: Na sequência da catástrofe nuclear de 1986, o complexo hospitalar de Pripyat foi abandonado às pressas. Registros fotográficos ao longo de duas décadas documentaram berços metálicos de maternidade corroídos por ferrugem, dentro dos quais repousavam bonecas infantis deterioradas. As enfermarias e salas cirúrgicas permanecem degradadas pela radiação e pelo avanço da vegetação.
* **5. Elementos Chave / Detalhes**: Berços de ferro corroído, bonecas abandonadas, equipamentos de obstetrícia, radiação residual, vegetação infiltrada.
* **6. Observações / Limitações da Fonte**: Acesso altamente restrito, exigindo credenciamento dosimétrico oficial ou atuação de guias clandestinos (*stalkers*).
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos | Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-020: Crimes Homicidas no Sanatório Beelitz-Heilstätten
* **1. ID e Título do Caso**: CASO-020 - Crimes Homicidas no Sanatório Beelitz-Heilstätten.
* **2. Fonte**: CBS News / Readers Digest / Abandoned Berlin.
* **3. Local / Ambiente**: Sanatório e complexo hospitalar militar de Beelitz-Heilstätten (60 edifícios), Brandenburgo (Alemanha).
* **4. Resumo do Relato**: O complexo sanatorial (onde Adolf Hitler e Erich Honecker foram atendidos no passado) ficou deserto após a desocupação das tropas soviéticas em 1994. Entre 1989 e 1991, o serial killer Wolfgang Schmidt ("O Gigante Rosa") assassinou cinco mulheres e um bebê no perímetro deserto. Em julho de 2008, um fotógrafo espancou a modelo Anja (20 anos) com uma frigideira e a estrangulou dentro de um dos prédios abandonados, cometendo atos de necrofilia com o cadáver.
* **5. Elementos Chave / Detalhes**: 60 prédios em ruínas, peças de lingerie rosa deixadas pelo homicida, frigideira usada como arma, necrofilia, marcas de tiros das guerras.
* **6. Observações / Limitações da Fonte**: Processos criminais devidamente julgados e condenados pela Justiça da Alemanha.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-021: Queda Fatal em Passarela de Usina Térmica
* **1. ID e Título do Caso**: CASO-021 - Queda Fatal em Passarela de Usina Térmica.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Hearn Thermal Generating Station, usina térmica abandonada em Toronto (Canadá).
* **4. Resumo do Relato**: Em junho de 2008, um homem de 26 anos acessou a usina térmica desativada na companhia de um amigo para capturar fotografias artísticas. Ao caminhar sobre uma passarela elevada (*catwalk*), a estrutura cedeu ou o explorador perdeu o equilíbrio, caindo de grande altura. O indivíduo foi socorrido, mas faleceu dois dias depois no hospital.
* **5. Elementos Chave / Detalhes**: Passarela de metal suspensa, grande altitude, iluminação fotográfica noturna, falha mecânica.
* **6. Observações / Limitações da Fonte**: Registro oficial de fatalidade decorrente da prática de exploração urbana no Canadá.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-022: Arrasto por Enxurrada em Galeria Pluvial
* **1. ID e Título do Caso**: CASO-022 - Arrasto por Enxurrada em Galeria Pluvial.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Sistema subterrâneo de galerias de drenagem pluvial ao longo do Rio Mississippi em Saint Paul, Minnesota (EUA).
* **4. Resumo do Relato**: Em 26 de abril de 2009, um homem explorava uma galeria subterrânea quando uma chuva intensa caiu sobre a região. O volume de água invadiu o túnel rapidamente e arrastou o explorador até a foz no Rio Mississippi. O corpo foi resgatado das águas do rio, sendo o óbito por afogamento declarado no hospital.
* **5. Elementos Chave / Detalhes**: Galeria pluvial subterrânea, tempestade súbita, enxurrada em alta pressão, afogamento.
* **6. Observações / Limitações da Fonte**: Ocorrência confirmada por relatórios de resgate das equipes aquáticas policiais.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Galerias Pluviais & Redes de Esgoto
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-023: Queda em Escada em Caracol no Castelo de Ragnit
* **1. ID e Título do Caso**: CASO-023 - Queda em Escada em Caracol no Castelo de Ragnit.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Ruínas medievais do Castelo de Ragnit em Neman, Oblast de Kaliningrado (Rússia).
* **4. Resumo do Relato**: Em junho de 2013, um menino de 9 anos percorria o interior das ruínas do castelo. Ao subir uma antiga escada em caracol de pedra sem proteções laterais, a criança perdeu o equilíbrio e caiu de uma altura de 6 metros (20 pés) até o piso de alvenaria. A vítima faleceu em decorrência dos traumatismos.
* **5. Elementos Chave / Detalhes**: Ruínas de pedra medieval, escada em caracol sem guarda-corpo, altura de 6 metros, impacto no solo.
* **6. Observações / Limitações da Fonte**: Inquérito policial local atribuiu o acidente à ausência de cercamento nas ruínas históricas.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Patrimônio Histórico / Arquitetura Residencial & Pontes
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-024: Colapso de Bordas de Laje em Yekaterinburg
* **1. ID e Título do Caso**: CASO-024 - Colapso de Bordas de Laje em Yekaterinburg.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Cobertura de um edifício abandonado de um pavimento em Yekaterinburg (Rússia).
* **4. Resumo do Relato**: Em agosto de 2019, um jovem de 16 anos caminhava sobre o telhado de uma edificação desativada de um andar. Ao aproximar-se do limite da laje para observar o entorno, o segmento de concreto da borda cedeu sob seu peso, provocando a queda do adolescente juntamente com os escombros. O jovem sofreu traumas fatais.
* **5. Elementos Chave / Detalhes**: Edificação de um pavimento, laje de concreto desgastada, colapso de beiral, queda com escombros.
* **6. Observações / Limitações da Fonte**: Registro oficial efetuado pelos serviços de emergência da cidade de Yekaterinburg.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-025: Ruptura de Telhado Industrial em Totnes
* **1. ID e Título do Caso**: CASO-025 - Ruptura de Telhado Industrial em Totnes.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Cobertura industrial de fábrica abandonada em Totnes, Devon (Reino Unido).
* **4. Resumo do Relato**: Em julho de 2020, um homem de 22 anos subiu ao telhado de um complexo fabril desativado. Durante a movimentação sobre a superfície da cobertura, uma das placas metálicas rompeu-se, fazendo o indivíduo despencar no interior do galpão. O socorro médico constatou o óbito no local.
* **5. Elementos Chave / Detalhes**: Telhado industrial frágil, ruptura de placas, queda livre interior, traumatismos fatais.
* **6. Observações / Limitações da Fonte**: Relatório do legista do condado de Devon confirmou a natureza acidental do desabamento.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-026: Acidente Fatal de Criador de Conteúdo
* **1. ID e Título do Caso**: CASO-026 - Acidente Fatal de Criador de Conteúdo.
* **2. Fonte**: Wikipedia (Seção Urban Exploration).
* **3. Local / Ambiente**: Edifício abandonado em Moscou (Rússia).
* **4. Resumo do Relato**: Em setembro de 2021, um YouTuber de 34 anos acessou uma edificação abandonada em Moscou para gravar um vídeo sobre exploração urbana. Durante as filmagens em um ponto elevado desprotegido no interior do prédio, o criador de conteúdo sofreu uma queda vertical fatal.
* **5. Elementos Chave / Detalhes**: Equipamento de gravação de vídeo, gravação para redes sociais, zona elevada sem proteção, queda livre.
* **6. Observações / Limitações da Fonte**: O nome do canal e a identidade exata do YouTuber foram mantidos sob reserva em boletins de imprensa.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-027: Exposição de Prontuários no St. Philip's Hospital
* **1. ID e Título do Caso**: CASO-027 - Exposição de Prontuários no St. Philip's Hospital.
* **2. Fonte**: Urbandoned (Documentário em vídeo no YouTube).
* **3. Local / Ambiente**: St. Philip's Hospital, hospital geral em Malta desativado desde 2012.
* **4. Resumo do Relato**: Uma equipe de exploradores urbanos acessou o complexo hospitalar maltês abandonado. No interior, constataram que a administração deixara para trás equipamentos médicos intactos, incluindo scanners de ressonância magnética (MRI) e tomografia (CT). Além disso, encontraram milhares de arquivos físicos contendo prontuários de pacientes com dados pessoais e diagnósticos confidenciais expostos sem vigilância.
* **5. Elementos Chave / Detalhes**: Scanners de MRI e CT intactos, salas cirúrgicas equipadas, milhares de prontuários com nomes e exames expostos.
* **6. Observações / Limitações da Fonte**: Registro documental em vídeo gravado *in loco* demonstrando a quebra de privacidade sanitária.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-028: Morgue de Pedra e Afrescos Degradados na Itália
* **1. ID e Título do Caso**: CASO-028 - Morgue de Pedra e Afrescos Degradados na Itália.
* **2. Fonte**: Registro em vídeo de equipe de Urbex.
* **3. Local / Ambiente**: Sanatório/Villa histórica desativada no topo de colina na Itália.
* **4. Resumo do Relato**: Exploradores subiram a colina até o hospital italiano desativado há cerca de 30 anos. Na morgue, localizaram uma mesa de autópsia de pedra e duas mesas operatórias de dissecção. Na mansão principal, acessaram um salão renascentista com afrescos no teto; uma das pinturas raras fora inteiramente raspada e destruída por pichações de vândalos.
* **5. Elementos Chave / Detalhes**: Mesa de autópsia de pedra maciça, mesas de dissecção, teto com afrescos renascentistas raspados, pichações vandalizadas.
* **6. Observações / Limitações da Fonte**: A localização geográfica da mansão foi omitida pelos exploradores para prevenir a aceleração do vandalismo.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-029: A Câmera Perdida nas Catacumbas de Paris
* **1. ID e Título do Caso**: CASO-029 - A Câmera Perdida nas Catacumbas de Paris.
* **2. Fonte**: Documentário de Francis Freedland / Registros de Catáfilos.
* **3. Local / Ambiente**: Galerias profundas e não oficiais das Catacumbas de Paris (França).
* **4. Resumo do Relato**: No início dos anos 1990, exploradores subterrâneos encontraram uma câmera de vídeo (Hi-8) abandonada em um túnel profundo. A fita exibe um homem sozinho caminhando por corredores ladeados por ossos humanos. Conforme avança, ele acelera o passo, entra em pânico manifesto, corre na escuridão hiperventilando, solta a câmera acesa no chão e desaparece. Sua identidade e paradeiro permanecem desconhecidos.
* **5. Elementos Chave / Detalhes**: Gravação Hi-8, paredes de fêmures e crânios, iluminação oscilante de lanterna, corrida desorientada, câmera abandonada ligada.
* **6. Observações / Limitações da Fonte**: Há debate entre céticos sobre a possibilidade de encenação; contudo, nenhum corpo correspondente foi localizado na seção inspecionada.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo Profundo / Catacumbas & Necrópoles Subterrâneas
  * **Perigos Ambientais & Riscos**: Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos | Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-030: Cinema e Bar Subterrâneo do Grupo Les UX
* **1. ID e Título do Caso**: CASO-030 - Cinema e Bar Subterrâneo do Grupo Les UX.
* **2. Fonte**: Les UX / Polícia de Paris / The Guardian / Wikipedia.
* **3. Local / Ambiente**: Caverna subterrânea sob a praça do Trocadéro, Catacumbas de Paris (França).
* **4. Resumo do Relato**: Em agosto de 2004, policiais em patrulha subterrânea escutaram latidos de cães gravados ativados por sensores de movimento. Ao avançarem, descobriram uma estrutura de 400 metros quadrados com energia elétrica clandestina, bar equipado com bebidas, sala de estar, oficina e uma sala de cinema para 20 pessoas com projetor e filmes clássicos. Câmeras no teto monitoravam os policiais. O espaço fora montado pelo grupo secreto "Les UX".
* **5. Elementos Chave / Detalhes**: Latidos gravados em alto-falantes, projetor de cinema, 20 assentos instalados, bar abastecido, câmeras de vigilância no teto.
* **6. Observações / Limitações da Fonte**: Quando a polícia retornou dias depois para apreender os materiais, os cabos haviam sido recolhidos e um bilhete no chão dizia "Não tente nos procurar".
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo Profundo / Catacumbas & Necrópoles Subterrâneas
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-031: O Desaparecimento de Philibert Aspairt
* **1. ID e Título do Caso**: CASO-031 - O Desaparecimento de Philibert Aspairt.
* **2. Fonte**: Registros do Hospital Val-de-Grâce / Lendas das Catacumbas de Paris.
* **3. Local / Ambiente**: Galerias subterrâneas de extração de pedra abaixo de Paris (França).
* **4. Resumo do Relato**: Em 3 de novembro de 1793, Philibert Aspairt, porteiro do Hospital Val-de-Grâce, adentrou o subsolo hospitalar buscando garrafas de licor na adega. Usando apenas uma vela, perdeu o rumo no labirinto de galerias idênticas quando a chama se apagou. Seu corpo mumificado foi encontrado 11 anos depois, em 1804, identificado pelo chaveiro da instituição que ainda trazia preso ao cinto.
* **5. Elementos Chave / Detalhes**: Vela de cera apagada, escuridão total, garrafas de licor, chaveiro hospitalar de identificação, sepultura com lápide *in situ*.
* **6. Observações / Limitações da Fonte**: Fato histórico documentado com lápide memorial instalada na galeria subterrânea da Rue d'Enfer.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Galerias Pluviais & Redes de Esgoto
  * **Perigos Ambientais & Riscos**: Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-032: A Tragédia dos Cinco de Yuba em Plumas
* **1. ID e Título do Caso**: CASO-032 - A Tragédia dos Cinco de Yuba em Plumas.
* **2. Fonte**: Registros Policiais / Plumas National Forest / Podcasts True Crime.
* **3. Local / Ambiente**: Estrada isolada de montanha e trailer do Serviço Florestal dos EUA (Rogers Cow Camp), Floresta Nacional de Plumas (CA, EUA).
* **4. Resumo do Relato**: Em 24 de fevereiro de 1978, cinco homens com leve deficiência intelectual ou condições psiquiátricas (Jack Madruga, Bill Sterling, Ted Weiher, Jack Huett e Gary Mathias) atolaram seu carro em um banco de neve em local isolado. O veículo permaneceu funcional. Em junho de 1978, Ted Weiher foi achado morto por fome e hipotermia dentro de um trailer florestal a 20 milhas do carro; ele sobreviveu por quase três meses no local sem consumir o estoque abundante de comida enlatada e combustível disponíveis. Os esqueletos de Madruga, Sterling e Huett foram achados na mata. Gary Mathias nunca foi localizado.
* **5. Elementos Chave / Detalhes**: Mercury Montego funcional, trailer trancado do USFS, 8 lençóis cobrindo o cadáver de Weiher, latas abertas com abridor P-38, sapatos de Mathias no trailer, carteira com dinheiro.
* **6. Observações / Limitações da Fonte**: A análise forense atribuiu a não utilização dos mantimentos ao estado de hipotermia severa e à incapacidade cognitiva de resolução de problemas novos sob estresse.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Amostras Médicas / Restos Biológicos / Fármacos Restritos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-033: Desaparecimento de Middie Rivers
* **1. ID e Título do Caso**: CASO-033 - Desaparecimento de Middie Rivers.
* **2. Fonte**: Registros de Vermont / Pesquisas de Joseph A. Citro.
* **3. Local / Ambiente**: Área florestal de Bickford Hollow, próxima a Glastenbury Mountain (VT, EUA).
* **4. Resumo do Relato**: Em 12 de novembro de 1945, Middie Rivers, um guia de caça experiente de 74 anos, liderava um grupo de quatro caçadores. Ao caminhar ligeiramente à frente do grupo em uma trilha familiar, Rivers dobrou uma curva e desapareceu. Apesar de buscas intensas com cães e voluntários, nenhum vestígio do caçador foi localizado, com exceção de um único cartucho de munição encontrado em um riacho.
* **5. Elementos Chave / Detalhes**: Trilhos florestais de caça, cartucho não deflagrado de rifle, cães de busca sem rastro, desaparecimento imediato a poucos passos do grupo.
* **6. Observações / Limitações da Fonte**: Caso não solucionado; primeira ocorrência da série atribuída à região do Triângulo de Bennington.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-034: Desaparecimento de Paula Jean Welden
* **1. ID e Título do Caso**: CASO-034 - Desaparecimento de Paula Jean Welden.
* **2. Fonte**: Registros de Vermont / Bennington College.
* **3. Local / Ambiente**: Trilha de caminhada Long Trail nas imediações de Glastenbury Mountain (VT, EUA).
* **4. Resumo do Relato**: Em 1º de dezembro de 1946, Paula Jean Welden, estudante de 18 anos do Bennington College, saiu para uma caminhada solo na trilha Long Trail trajando um casaco vermelho vivo. Testemunhas viram a jovem caminhando pela trilha. Um caminhante que vinha atrás dobrou uma curva segundos depois de observá-la e constatou que ela havia desaparecido. Buscas massivas com helicópteros e tropas militares não encontraram pertences ou pegadas.
* **5. Elementos Chave / Detalhes**: Casaco vermelho vivo visível a longa distância, neve no solo, ausência de marcas de passos na Trilha Long Trail.
* **6. Observações / Limitações da Fonte**: A ineficiência e os erros da investigação local levaram à criação oficial da Polícia Estadual de Vermont (VSP).
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Patrimônio Histórico / Arquitetura Residencial & Pontes
  * **Perigos Ambientais & Riscos**: Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-035: Sumiço de James E. Tedford em Linha de Ônibus
* **1. ID e Título do Caso**: CASO-035 - Sumiço de James E. Tedford em Linha de Ônibus.
* **2. Fonte**: Registros Estaduais de Vermont.
* **3. Local / Ambiente**: Ônibus de viagem interestadual em trânsito com destino a Bennington, Vermont (EUA).
* **4. Resumo do Relato**: Em 1º de dezembro de 1949, James E. Tedford, veterano da Segunda Guerra Mundial de 68 anos, embarcou em um ônibus com destino a Bennington. Passageiros confirmaram que Tedford estava dormindo em seu assento durante o trajeto final. No entanto, ao desembarcar no terminal de Bennington, o homem não estava a bordo, embora suas malas, carteira, documentos e um bilhete impresso permanecessem intactos sobre o assento.
* **5. Elementos Chave / Detalhes**: Ônibus em movimento, bagagens no maleiro, carteira com documentos no assento, folheto de horários aberto.
* **6. Observações / Limitações da Fonte**: Nenhuma testemunha relatou ter visto Tedford levantar-se ou desembarcar em paradas intermediárias.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-036: Desaparecimento do Menor Paul Jepson
* **1. ID e Título do Caso**: CASO-036 - Desaparecimento do Menor Paul Jepson.
* **2. Fonte**: Registros Estaduais de Vermont.
* **3. Local / Ambiente**: Caminhonete estacionada em fazenda familiar nas imediações de Bennington (VT, EUA).
* **4. Resumo do Relato**: Em 12 de outubro de 1950, o menino Paul Jepson, de 8 anos de idade, ficou sentado dentro da caminhonete da família enquanto sua mãe alimentava os animais da propriedade. A mãe ausentou-se por cerca de dez minutos; ao retornar, a criança havia sumido. Paul vestia uma jaqueta vermelha chamativa. Cães de busca rastrearam seu odor até uma rodovia próxima, onde o rastro desapareceu subitamente.
* **5. Elementos Chave / Detalhes**: Jaqueta vermelha brilhante, caminhonete de fazenda, cães de faro, perda abrupta de rastro em rodovia.
* **6. Observações / Limitações da Fonte**: O menor nunca foi localizado apesar das operações conjuntas do Exército dos EUA e da polícia estadual.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-037: Ocorrência com Frieda Langer em Somerset
* **1. ID e Título do Caso**: CASO-037 - Ocorrência com Frieda Langer em Somerset.
* **2. Fonte**: Registros Estaduais de Vermont.
* **3. Local / Ambiente**: Acampamento nas imediações do Reservatório Somerset, Glastenbury (VT, EUA).
* **4. Resumo do Relato**: Em 28 de outubro de 1950, Frieda Langer, de 53 anos, caminhava com seu irmão quando caiu em um riacho. Ela avisou que correria até o acampamento (a pouca distância) para trocar as roupas molhadas, mas nunca chegou ao destino. Extensas buscas não encontraram vestígios. Sete meses depois, em maio de 1951, seu corpo decomposto foi localizado em uma área aberta que havia sido minuciosamente vasculhada pelas equipes de resgate anteriormente.
* **5. Elementos Chave / Detalhes**: Riacho de montanha, acampamento próximo, aparecimento posterior de corpo em local previamente inspecionado.
* **6. Observações / Limitações da Fonte**: O estado avançado de decomposição impediu a determinação pericial da causa da morte.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-038: Morte de Carol Herrick em Glastenbury
* **1. ID e Título do Caso**: CASO-038 - Morte de Carol Herrick em Glastenbury.
* **2. Fonte**: Weekly Spooky / Registros Regionais de Vermont.
* **3. Local / Ambiente**: Área florestal a nordeste da cidade fantasma de Glastenbury, Vermont (EUA).
* **4. Resumo do Relato**: Em 1943, o caçador Carol Herrick desapareceu na mata fechada de Glastenbury. Três dias depois, seu corpo foi localizado em condições atípicas: a perícia constatou que Herrick havia sido esmagado até a morte com fraturas massivas, sendo cercado por pegadas inexplicáveis de proporções gigantescas no solo.
* **5. Elementos Chave / Detalhes**: Lesões de esmagamento no tórax, marcas corporais não identificadas, pegadas gigantescas no chão de terra.
* **6. Observações / Limitações da Fonte**: Relato de arquivo histórico local com elementos folclóricos agregados pela imprensa da época.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-039: Os Homicídios do Lago Bodom
* **1. ID e Título do Caso**: CASO-039 - Os Homicídios do Lago Bodom.
* **2. Fonte**: Registros da Polícia da Finlândia / Yle / Wikipedia.
* **3. Local / Ambiente**: Acampamento selvagem às margens do Lago Bodom em Espoo (Finlândia).
* **4. Resumo do Relato**: Na madrugada de 5 de junho de 1960, quatro adolescentes (Maila Björklund, Anja Mäki, Seppo Boisman e Nils Gustafsson) dormiam dentro de uma barraca. Um agressor atacou a estrutura por fora, perfurando a lona com faca e desferindo golpes de pedra pesada nas cabeças das vítimas. Três jovens morreram no local; Gustafsson sobreviveu com graves fraturas faciais. Os sapatos das vítimas foram ocultados na mata.
* **5. Elementos Chave / Detalhes**: Lona de barraca rasgada e ensanguentada, pedras com sangue, faca, sapatos escondidos na mata, homem loiro de jaqueta clara visto por testemunhas.
* **6. Observações / Limitações da Fonte**: Investigação sem solução definitiva; o único sobrevivente (Gustafsson) foi julgado em 2005 e absolvido de todas as acusações por ausência de provas.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-040: O Túnel da Morte no Sanatório Waverly Hills
* **1. ID e Título do Caso**: CASO-040 - O Túnel da Morte no Sanatório Waverly Hills.
* **2. Fonte**: FrightMaps / American Hauntings / Registros Hospitalares de Kentucky.
* **3. Local / Ambiente**: Sanatório Waverly Hills e seu túnel subterrâneo motorizado de 500 pés em Louisville, Kentucky (EUA).
* **4. Resumo do Relato**: Durante o pico de internações por tuberculose no século XX, o sanatório Waverly Hills registrou a morte de milhares de pacientes. Para impedir que os óbitos constantes desoralizassem os sobreviventes, a direção instalou um túnel subterrâneo fechado de 500 pés (*body chute*) até a ferrovia no sopé da colina, transportando os cadáveres em macas sobre trilhos motorizados.
* **5. Elementos Chave / Detalhes**: Túnel inclinado de alvenaria de 500 pés, trilhos metálicos, macas industriais, vagões fúnebres de trem.
* **6. Observações / Limitações da Fonte**: Registro histórico confirmado; dados sobre o total de óbitos variam entre estatísticas oficiais de 152 mortes em um ano pico e estimativas populares hiperbolizadas.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-041: A Malha Inacabada do Metrô de Cincinnati
* **1. ID e Título do Caso**: CASO-041 - A Malha Inacabada do Metrô de Cincinnati.
* **2. Fonte**: Arquivos de Engenharia da Cidade de Cincinnati / Wikipedia / Ronny Salerno.
* **3. Local / Ambiente**: Túneis subterrâneos de 2,2 milhas e 4 estações inacabadas sob a Central Parkway em Cincinnati, Ohio (EUA).
* **4. Resumo do Relato**: Entre 1920 e 1928, a prefeitura de Cincinnati drenou o canal Miami e Erie e construiu 2,2 milhas de túneis de metrô com estações subterrâneas. O aumento de custos pós-Primeira Guerra e a crise de 1929 paralisaram as obras, impedindo a operação de trens. Os túneis vazios foram posteriormente utilizados para abrigar adutoras de água de 48 polegadas, fibra óptica e armações de beliche de abrigos anti-bomba da Guerra Fria.
* **5. Elementos Chave / Detalhes**: Estação Race Street com plataforma na altura dos vagões, adutora de água de 48 polegadas, fiação de fibra óptica, beliches de metal.
* **6. Observações / Limitações da Fonte**: Maior malha de metrô abandonada dos EUA; acessos lacrados por razões de segurança patrimonial.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-042: Fratura Severa de Coluna em Queda Noturna
* **1. ID e Título do Caso**: CASO-042 - Fratura Severa de Coluna em Queda Noturna.
* **2. Fonte**: Fstoppers / Sydney Morning Herald (Relato da artista "Slippn").
* **3. Local / Ambiente**: Edifício urbano em ruínas de múltiplos pavimentos.
* **4. Resumo do Relato**: A fotógrafa "Slippn" adentrou um prédio abandonado durante a noite para registrar fotografias do horizonte urbano. Ao deslocar-se por um pavimento estruturalmente comprometido, o piso cedeu sob seus pés, provocando uma queda livre de seis andares. A exploradora sobreviveu com fraturas severas na coluna vertebral.
* **5. Elementos Chave / Detalhes**: Estrutura elevada de 6 andares, laje desabada, queda livre noturna, fratura de coluna vertebral.
* **6. Observações / Limitações da Fonte**: Depoimento público de alerta emitido pela própria vítima para desencorajar manobras arriscadas em redes sociais.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Edificação Urbana / Arranha-Céu & Estrutura Inacabada
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-043: Invasões Massivas em Silos e Centro Comercial
* **1. ID e Título do Caso**: CASO-043 - Invasões Massivas em Silos e Centro Comercial.
* **2. Fonte**: Columbia Chronicle (Depoimentos de Michael Kinsch e Johnny Lawless).
* **3. Local / Ambiente**: Damen Silos (silos de grãos de 15 andares em Chicago) e North Randall Mall (shopping abandonado em Ohio).
* **4. Resumo do Relato**: Praticantes de *urbex* começaram a invadir os silos industriais de 15 andares Damen Silos para escalada recreativa. Paralelamente, a divulgação de imagens do interior destruído do North Randall Mall atraiu centenas de jovens, ocasionando acidentes por quedas em estruturas metálicas corroídas e intervenções policiais da Divisão de Polícia de Cleveland.
* **5. Elementos Chave / Detalhes**: Silos de grãos de 15 andares, corredores de shopping em ruínas, vidros quebrados, pichações, alertas policiais.
* **6. Observações / Limitações da Fonte**: Matéria jornalística focado no contágio social e no aumento de acidentes em locais abandonados viralizados.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Complexo Industrial / Estrutura de Alta Verticalidade
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-044: Desaparecimento dos Faroleiros das Ilhas Flannan
* **1. ID e Título do Caso**: CASO-044 - Desaparecimento dos Faroleiros das Ilhas Flannan.
* **2. Fonte**: National Records of Scotland / Northern Lighthouse Board / Relatório do Supt. Muirhead.
* **3. Local / Ambiente**: Farol da Ilha de Eilean Mòr, grupo das Ilhas Flannan, Hébridas Exteriores (Escócia).
* **4. Resumo do Relato**: Em 26 de dezembro de 1900, a equipe de alívio do navio *Hesperus* desembarcou no farol da ilha de Eilean Mòr e descobriu que os três faroleiros (James Ducat, Thomas Marshall e Donald McArthur) haviam desaparecido. No interior, os relógios estavam parados, as lâmpadas cheias de óleo e limpas, e a refeição servida. Na plataforma de desembarque oeste, trilhos de ferro a 110 pés de altura estavam bizarramente retorcidos por ondas violentas.
* **5. Elementos Chave / Detalhes**: Lâmpadas abastecidas, relógio parado, duas capas de chuva faltantes, porta trancada, trilhos de ferro retorcidos no penhasco.
* **6. Observações / Limitações da Fonte**: O relatório oficial concluiu que os faroleiros foram tragados por uma onda anormal gigante enquanto tentavam prender equipamentos durante um temporal.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-045: Restauro Clandestino do Relógio do Panthéon
* **1. ID e Título do Caso**: CASO-045 - Restauro Clandestino do Relógio do Panthéon.
* **2. Fonte**: Les UX / Wikipedia (Seção Les UX / Urban Exploration).
* **3. Local / Ambiente**: Cavidade oculta sob a cúpula do monumento Panthéon em Paris (França).
* **4. Resumo do Relato**: Membros da organização clandestina "Les UX" (seção UnterGunther) infiltraram-se no Panthéon de Paris e montaram uma oficina secreta em uma cavidade oculta sob a cúpula do monumento. Durante um ano, trabalharam à noite sem o conhecimento da administração estatal, restaurando inteiramente o relógio mecânico do século XIX da edificação que estava inoperante há décadas.
* **5. Elementos Chave / Detalhes**: Cavidade oculta sob cúpula, engrenagens de relógio de 150 anos, ferramentas de precisão, oficina clandestina.
* **6. Observações / Limitações da Fonte**: Operação confirmada pelo porta-voz do grupo, Lazar Kunstmann; a administração do Panthéon tentou processar o grupo, mas não encontrou respaldo legal para punir o restauro.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Relíquias Industriais / Maquinário de Época / Ferramentas
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-046: Homicídio de Modelo em Beelitz por Fotógrafo
* **1. ID e Título do Caso**: CASO-046 - Homicídio de Modelo em Beelitz por Fotógrafo.
* **2. Fonte**: Abandoned Berlin / Imprensa Alemã.
* **3. Local / Ambiente**: Prédio desativado no complexo hospitalar de Beelitz-Heilstätten (Alemanha).
* **4. Resumo do Relato**: Em julho de 2008, Anja, uma modelo de 20 anos, adentrou o hospital abandonado de Beelitz acompanhada de um fotógrafo de fetiches. Durante a sessão de fotos no interior do prédio degradado, o homem agrediu a jovem com uma frigideira pesada, estrangulou-a até a morte e praticou necrofilia com o cadáver. O agressor foi preso e julgado.
* **5. Elementos Chave / Detalhes**: Prédio em ruínas, frigideira metálica utilizada como arma, necrofilia, equipamento fotográfico.
* **6. Observações / Limitações da Fonte**: Caso julgado e condenado pelo Tribunal de Justiça da Alemanha.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Mídia com Evidências / Equipamentos Fotográficos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-047: O massacre da Segunda Guerra em Oradour-sur-Glane
* **1. ID e Título do Caso**: CASO-047 - O massacre da Segunda Guerra em Oradour-sur-Glane.
* **2. Fonte**: LoveExploring / Registros Históricos da França.
* **3. Local / Ambiente**: Vilarejo histórico de Oradour-sur-Glane (França).
* **4. Resumo do Relato**: Em junho de 1944, tropas nazistas da SS invadiram o povoado francês de Oradour-sur-Glane, trancaram os moradores na igreja e nos galpões e massacraram 642 pessoas. O vilarejo foi mantido intacto em ruínas após a guerra como um memorial permanente, exibindo casas queimadas, automóveis da década de 1940 corroídos e o altar da igreja perfurado por projéteis.
* **5. Elementos Chave / Detalhes**: Igreja com altar marcas de tiros, 642 vítimas, vilarejo em ruínas congelado no tempo, automóveis antigos queimados.
* **6. Observações / Limitações da Fonte**: Sítio histórico memorial oficial mantido pelo governo francês em "decadência controlada".
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais
  * **Perigos Ambientais & Riscos**: Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-048: Cidade Fantasma de Areia em Kolmanskop
* **1. ID e Título do Caso**: CASO-048 - Cidade Fantasma de Areia em Kolmanskop.
* **2. Fonte**: LoveExploring / Parque Nacional Tsau Khaeb.
* **3. Local / Ambiente**: Cidade mineradora abandonada de Kolmanskop, Parque Nacional Tsau Khaeb (Namíbia).
* **4. Resumo do Relato**: Construída durante a corrida do diamante no início do século XX, a cidade de Kolmanskop foi totalmente abandonada na década de 1950. Desde então, as dunas de areia do deserto invadiram o povoado, preenchendo as salas das mansões, instituições e estabelecimentos comerciais até a metade das janelas e portas.
* **5. Elementos Chave / Detalhes**: Dunas de areia invadindo interiores, papéis de parede descascados, arquitetura alemã no deserto.
* **6. Observações / Limitações da Fonte**: Acesso permitido mediante passe de visitação oficial no parque restrito de diamantes.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-049: Vilarejo Evacuado de Imber
* **1. ID e Título do Caso**: CASO-049 - Vilarejo Evacuado de Imber.
* **2. Fonte**: LoveExploring / Ministério da Defesa do Reino Unido.
* **3. Local / Ambiente**: Vilarejo isolado de Imber em Salisbury Plain, Wiltshire (Reino Unido).
* **4. Resumo do Relato**: Em novembro de 1943, os habitantes do povoado rural de Imber foram sumariamente evacuados pelo exército britânico para dar lugar a um campo de treinamento militar de combate para a Segunda Guerra Mundial. As construções civis, a igreja do século XIII (St Giles) e o pub (The Bell Inn) permanecem vazios e cercados por áreas de exercícios de tiro.
* **5. Elementos Chave / Detalhes**: Igreja St Giles do século XIII, pub deserto The Bell Inn, sinalizações de perigo militar, ausência de moradores civis desde 1943.
* **6. Observações / Limitações da Fonte**: Área militar restrita, aberta ao público apenas em datas comemorativas selecionadas por ano.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais
  * **Perigos Ambientais & Riscos**: Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-050: Cidade Fantasma em "Decadência Parada" em Bodie
* **1. ID e Título do Caso**: CASO-050 - Cidade Fantasma em "Decadência Parada" em Bodie.
* **2. Fonte**: LoveExploring / California State Parks.
* **3. Local / Ambiente**: Bodie State Historic Park, Califórnia (EUA).
* **4. Resumo do Relato**: Antiga cidade de mineração de ouro do Velho Oeste norte-americano, Bodie foi abandonada após a falência das minas. Na década de 1960, foi convertida em Parque Estadual sob o conceito de "decadência parada" (*arrested decay*), onde as casas mantêm seus interiores exatamente como foram deixados pelos moradores, com mobílias, pratos nas mesas e relíquias pessoais.
* **5. Elementos Chave / Detalhes**: Mobília de madeira antiga, papéis de parede ressecados pelo sol, lojas com mercadorias originais nas prateleiras.
* **6. Observações / Limitações da Fonte**: Preservada e protegida por guarda-parques estaduais da Califórnia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-051: Vilarejo Deserto pós-Guerra em Kayaköy
* **1. ID e Título do Caso**: CASO-051 - Vilarejo Deserto pós-Guerra em Kayaköy.
* **2. Fonte**: LoveExploring.
* **3. Local / Ambiente**: Povoado histórico de Kayaköy (Turquia).
* **4. Resumo do Relato**: Kayaköy era uma próspera cidade habitada por cristãos gregos e muçulmanos anatólios. Na sequência da Guerra Greco-Turca e das trocas populacionais forçadas na década de 1920, os milhares de moradores abandonaram o local. Centenas de casas de pedra e igrejas sem teto permanecem abandonadas nas encostas da montanha.
* **5. Elementos Chave / Detalhes**: Centenas de casas de pedra sem telhado, igrejas desertas, encostas rochosas.
* **6. Observações / Limitações da Fonte**: Conservado como sítio museológico ao ar livre.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Cidade-Fantasma / Povoado Evacuado & Ruínas Rurais
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-052: Sanatório e Hospital Psiquiátrico de Poveglia
* **1. ID e Título do Caso**: CASO-052 - Sanatório e Hospital Psiquiátrico de Poveglia.
* **2. Fonte**: LoveExploring / Registros da Lagoa de Veneza.
* **3. Local / Ambiente**: Ilha de Poveglia na Lagoa de Veneza (Itália).
* **4. Resumo do Relato**: Utilizada historicamente como estação de quarentena de peste e posteriormente como hospital psiquiátrico no século XX, a ilha de Poveglia abriga edifícios hospitalares em ruínas. Relatos locais mencionam atos ilícitos cometidos por um médico que realizava experimentos em pacientes antes de saltar da torre de sinos da ilha. A ilha encontra-se totalmente abandonada e desocupada.
* **5. Elementos Chave / Detalhes**: Prédio hospitalar em ruínas, torre de sinos de tijolos, vegetação densa, isolamento marítimo.
* **6. Observações / Limitações da Fonte**: O acesso à ilha é estritamente proibido pelo governo italiano.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-053: Torre de Resfriamento da Usina IM em Charleroi
* **1. ID e Título do Caso**: CASO-053 - Torre de Resfriamento da Usina IM em Charleroi.
* **2. Fonte**: Paul Finch / Muppix.
* **3. Local / Ambiente**: Power Plant IM (usina a carvão) e sua torre de resfriamento em Charleroi (Bélgica).
* **4. Resumo do Relato**: Construída em 1921 e desativada em 2007 devido às altíssimas emissões de dióxido de carbono apontadas em protestos ecológicos, a Usina IM tornou-se um dos destinos mais frequentados por exploradores industriais da Europa. Sua colossal torre de resfriamento hiperbolóide vazia apresenta interior cavernoso em escuridão e mofo permanente.
* **5. Elementos Chave / Detalhes**: Torre de resfriamento hiperbolóide maciça, névoa interna, ferrugem industrial, segurança privada de patrulha.
* **6. Observações / Limitações da Fonte**: A despeito da vigilância de seguranças, invasões fotográficas continuam ocorrendo.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Complexo Industrial / Estrutura de Alta Verticalidade
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-054: As Ruínas do Chateau Champtoce
* **1. ID e Título do Caso**: CASO-054 - As Ruínas do Chateau Champtoce.
* **2. Fonte**: Paul Finch.
* **3. Local / Ambiente**: Ruínas do Chateau Champtoce em Maine, França Central.
* **4. Resumo do Relato**: O castelo pertenceu no século XV a Gilles de Rais, comandante militar na Guerra dos Cem Anos e auxiliar de Joana d'Arc. No local, de Rais atraiu, torturou e assassinou entre 80 e 600 crianças camponesas em rituais macabros antes de ser executado na fogueira em 1440. Restam poucas fundações de pedra do castelo em estado de ruína total.
* **5. Elementos Chave / Detalhes**: Fundações de pedra desmoronadas, vegetação rasteira, ruínas medievais.
* **6. Observações / Limitações da Fonte**: Registro fundamentado na historiografia do processo criminal de Gilles de Rais.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Patrimônio Histórico / Arquitetura Residencial & Pontes
  * **Perigos Ambientais & Riscos**: Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-055: Antiga Delegacia da Rua Vyatka em Moscou
* **1. ID e Título do Caso**: CASO-055 - Antiga Delegacia da Rua Vyatka em Moscou.
* **2. Fonte**: Meduza / Lana Sator.
* **3. Local / Ambiente**: Edifício histórico de 1911 na Rua Vyatka, Moscou (Rússia).
* **4. Resumo do Relato**: Edifício construído em 1911 que abrigou uma delegacia da polícia de trânsito de Moscou. Após a reformulação do Ministério do Interior, o imóvel foi abandonado sem a retirada de móveis, pastas de arquivos e documentos operacionais das forças de segurança, ficando vulnerável ao adentramento por praticantes de *urbex*.
* **5. Elementos Chave / Detalhes**: Edificação de 1911, documentos policiais em gavetas abertas, janelas sem proteção.
* **6. Observações / Limitações da Fonte**: Um dos múltiplos prédios policiais mapeados pela exploradora Lana Sator em Moscou.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Militar / Bunker & Abrigo Antiatômico
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-056: Hudson River State Psychiatric Hospital
* **1. ID e Título do Caso**: CASO-056 - Hudson River State Psychiatric Hospital.
* **2. Fonte**: Two Feet Outdoors (Canal no YouTube).
* **3. Local / Ambiente**: Complexo psiquiátrico abandonado em Poughkeepsie, Nova York (EUA).
* **4. Resumo do Relato**: Operou de 1871 a 2003 para internação psiquiátrica de longa permanência. Exploradores urbanos acessaram os prédios principais, registrando severos danos decorrentes de incêndios criminosos passados, desabamentos parciais de telhados e pisos de madeira apodrecidos, em meio a aparelhos terapêuticos e móveis deixados nas alas.
* **5. Elementos Chave / Detalhes**: Telhados desabados, assoalhos podres, marcas de fogo, mobília psiquiátrica original.
* **6. Observações / Limitações da Fonte**: Exploração efetuada sob risco extremo de colapso estrutural interno.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Risco Químico / Biológico / Fumaça Nociva
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-057: Estação Abandonada no Túnel Twin Peaks
* **1. ID e Título do Caso**: CASO-057 - Estação Abandonada no Túnel Twin Peaks.
* **2. Fonte**: Documentário de Trânsito no YouTube.
* **3. Local / Ambiente**: Estação Forest Hill desativada no Túnel Twin Peaks em San Francisco, Califórnia (EUA).
* **4. Resumo do Relato**: Estação de bondes elétricos inaugurada em 1918. Durante a construção do sistema de metrô de Market Street na década de 1970, a estação subterrânea foi desativada e selada em 1972. As estruturas de superfície foram demolidas, mas as plataformas permanecem visíveis de relance para passageiros dos trens em movimento através de muros vazados.
* **5. Elementos Chave / Detalhes**: Plataforma oculta, muros de concreto de vedação, trilhos ativos paralelos.
* **6. Observações / Limitações da Fonte**: Visível exclusivamente de dentro dos trens da linha MUNI em operação.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-058: Estação Court Street e Museu de Trânsito
* **1. ID e Título do Caso**: CASO-058 - Estação Court Street e Museu de Trânsito.
* **2. Fonte**: Documentário de Trânsito no YouTube.
* **3. Local / Ambiente**: Estação Court Street em Brooklyn, Nova York (EUA).
* **4. Resumo do Relato**: Aberta em 1936 e encerrada em 1946 devido ao baixo fluxo de passageiros. Nos anos 1960 e 1970, foi usada como cenário cinematográfico. Em 1976, para as comemorações do Bicentenário dos EUA, a cidade montou uma exposição temporária de trânsito na estação abandonada, que devido ao sucesso transformou-se no permanente New York Transit Museum.
* **5. Elementos Chave / Detalhes**: Plataformas subterrâneas de 1936, vagões de metrô e trólebus históricos em exposição.
* **6. Observações / Limitações da Fonte**: Exemplo único de reconversão funcional bem-sucedida de infraestrutura abandonada.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-059: Estação Fantasma de Aldwych no Metrô de Londres
* **1. ID e Título do Caso**: CASO-059 - Estação Fantasma de Aldwych no Metrô de Londres.
* **2. Fonte**: The Guardian.
* **3. Local / Ambiente**: Estação Aldwych (ramal desativado da Piccadilly Line), Londres (Reino Unido).
* **4. Resumo do Relato**: Fechada definitivamente por escasso número de usuários. Em 2012, o explorador urbano Bradley Garrett foi preso pela Polícia de Transporte de Londres (BTP) por invadir a estação e escalar estruturas da rede subterrânea, recebendo pena de liberdade condicional. A autoridade de transporte estuda vender estações desativadas para conversão comercial.
* **5. Elementos Chave / Detalhes**: Trilhos desativados, plataformas intactas do século XX, sinalização antiga.
* **6. Observações / Limitações da Fonte**: Caso de repercussão jurídica internacional sobre a criminalização do *urbex* no Reino Unido.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Infiltração Furtiva e Evasão de Sistemas de Detecção / Invasores Hostis

---

### CASO-060: Estação Inacabada de North End em Londres
* **1. ID e Título do Caso**: CASO-060 - Estação Inacabada de North End em Londres.
* **2. Fonte**: The Guardian.
* **3. Local / Ambiente**: Estação North End na Northern Line, Londres (Reino Unido).
* **4. Resumo do Relato**: Estação subterrânea construída em 1906, mas que jamais foi aberta ao público ou prestou serviço de passageiros devido à interrupção do projeto imobiliário de superfície à época. Os túneis e poços de acesso permanecem lacrados e inacessíveis dentro do sistema ativo.
* **5. Elementos Chave / Detalhes**: Escavações em alvenaria de 1906, absência de bilheterias ou acessos de superfície.
* **6. Observações / Limitações da Fonte**: Integra a lista de mais de 40 estações fantasmas registradas no subsolo de Londres.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-061: Relíquias em Notting Hill Gate
* **1. ID e Título do Caso**: CASO-061 - Relíquias em Notting Hill Gate.
* **2. Fonte**: The Guardian (Relato de Tom Moran).
* **3. Local / Ambiente**: Poço de elevador lacrado na estação Notting Hill Gate, Londres (Reino Unido).
* **4. Resumo do Relato**: Durante obras de reforma na estação ativa de Notting Hill Gate, operários perfuraram uma parede e descobriram um antigo poço de elevador desativado e lacrado desde a década de 1950. No interior mantido em casulo hermético, encontraram cartazes publicitários originais intactos e preservados daquela época.
* **5. Elementos Chave / Detalhes**: Poço de elevador lacrado, cartazes publicitários vintage da década de 1950 intactos.
* **6. Observações / Limitações da Fonte**: Descoberta acidental durante intervenção de engenharia civil no metrô.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-062: Estação Oculta de Banco no Metrô de Barcelona
* **1. ID e Título do Caso**: CASO-062 - Estação Oculta de Banco no Metrô de Barcelona.
* **2. Fonte**: The Guardian.
* **3. Local / Ambiente**: Estação subterrânea Banco no Metrô de Barcelona (Espanha).
* **4. Resumo do Relato**: Estação construída mas jamais aberta aos passageiros. Rumores e arquivos locais indicavam que a estação fora projetada em segredo para servir exclusivamente como ponto de transporte e entrega direta de fundos e valores para a sede do Banco da Espanha na cidade.
* **5. Elementos Chave / Detalhes**: Plataformas sem acesso à rua, acessos protegidos para transferência bancária.
* **6. Observações / Limitações da Fonte**: Relato de infraestrutura de uso logístico especial desativada.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Deterioração de Material e Ambientes Hostis
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-063: Estação Gaudi sem Acesso Público
* **1. ID e Título do Caso**: CASO-063 - Estação Gaudi sem Acesso Público.
* **2. Fonte**: The Guardian.
* **3. Local / Ambiente**: Estação Gaudi no Metrô de Barcelona (Espanha).
* **4. Resumo do Relato**: Estação subterrânea construída próxima à basílica da Sagrada Família. O ponto de parada nunca foi inaugurado devido a alterações na malha de linhas. É frequentemente citada por funcionários do metrô e exploradores devido a relatos de aparições visuais nos túneis.
* **5. Elementos Chave / Detalhes**: Plataforma deserta iluminada por luzes de serviço, proximidade com a Sagrada Família.
* **6. Observações / Limitações da Fonte**: Estação mantida em estado de abandono funcional pela autoridade de trânsito.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Subterrâneo / Infraestrutura Ferroviária & Metrô Fantasma
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Desafio de Orientação em Labirinto Subterrâneo Sem Sinal de Comunicação

---

### CASO-064: Usina Monumental Packard Automotive Plant
* **1. ID e Título do Caso**: CASO-064 - Usina Monumental Packard Automotive Plant.
* **2. Fonte**: CNRS News (Entrevista com o historiador Nicolas Offenstadt).
* **3. Local / Ambiente**: Complexo industrial Packard Automotive Plant em Detroit, Michigan (EUA).
* **4. Resumo do Relato**: Enorme complexo fabril automobilístico abandonado que se tornou símbolo global da ruína industrial de Detroit. O local abrigou pesquisas de historiadores e exploradores que catalogaram a perda progressiva do patrimônio e o avanço da vegetação sobre as estruturas de concreto.
* **5. Elementos Chave / Detalhes**: Galpões de concreto armado, escombros industriais, vegetação nativa infiltrada.
* **6. Observações / Limitações da Fonte**: Objeto de estudos historiográficos sobre o fenômeno da exploração urbana contemporânea.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Militar / Bunker & Abrigo Antiatômico
  * **Perigos Ambientais & Riscos**: Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-065: Sede Abandonada do Partido Comunista Búlgaro
* **1. ID e Título do Caso**: CASO-065 - Sede Abandonada do Partido Comunista Búlgaro.
* **2. Fonte**: CNRS News.
* **3. Local / Ambiente**: Monumento de Buzludzha no topo da montanha Buzludzha (Bulgária).
* **4. Resumo do Relato**: Edifício em formato de disco voador brutalista que serviu como sede principal do Partido Comunista Búlgaro. Com a queda do Muro de Berlim nos anos 1990, a estrutura foi completamente abandonada, sofrendo ação de neve, saques de mosaicos e pichações de exploradores.
* **5. Elementos Chave / Detalhes**: Arquitetura brutalista em disco, mosaicos ideológicos em degradação, teto desmoronado.
* **6. Observações / Limitações da Fonte**: Destino de alto relevo internacional na subcultura *urbex* europeia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-066: Complexo Hospitalar Deserto em Namie
* **1. ID e Título do Caso**: CASO-066 - Complexo Hospitalar Deserto em Namie.
* **2. Fonte**: CBS News.
* **3. Local / Ambiente**: Hospital desocupado na cidade de Namie, Fukushima (Japão).
* **4. Resumo do Relato**: Na sequência do colapso da Usina Nuclear de Fukushima Daiichi em 2011 por conta de tsunami, a cidade de Namie foi evacuada emergencialmente. O hospital local permaneceu com Leitos, equipamentos de emergência e registros médicos mantidos exatamente na posição de abandono repentino.
* **5. Elementos Chave / Detalhes**: Leitos cirúrgicos, equipamentos eletrônicos desalimentados, poeira e isolamento por radiação.
* **6. Observações / Limitações da Fonte**: Localizado na zona restrita de exclusão da prefeitura de Fukushima.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Instalação Médica / Sanatório & Hospital Abandonado
  * **Perigos Ambientais & Riscos**: Verticalidade Extrema e Risco de Queda Estrutural
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Documentos Confidenciais / Prontuários Criminais ou Médicos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Navegação Vertical e Plataforma sob Alto Risco de Colapso de Superfície

---

### CASO-067: Cemitério Pré-Guerra Civil Isolado em Floresta
* **1. ID e Título do Caso**: CASO-067 - Cemitério Pré-Guerra Civil Isolado em Floresta.
* **2. Fonte**: Reddit AskReddit.
* **3. Local / Ambiente**: Zona de mata densa a uma hora de caminhada de qualquer rodovia conhecida.
* **4. Resumo do Relato**: Um explorador e seu pai encontraram uma necrópole antiga totalmente isolada no meio da floresta. O local mantinha estruturas pequenas de pedra em ruínas e lápides de soldados da Guerra Civil Americana e de períodos anteriores, sem qualquer sinal de visitação recente ou manutenção.
* **5. Elementos Chave / Detalhes**: Lápides de pedra deterioradas, túmulos de veteranos da Guerra Civil, silêncio absoluto, neve caindo.
* **6. Observações / Limitações da Fonte**: Relato de experiência pessoal sem indicação das coordenadas de GPS do cemitério.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Inundação Rápida e Afogamento em Galerias | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-068: Ataque de Urso Grizzly e Resgate de Colin Dowler
* **1. ID e Título do Caso**: CASO-068 - Ataque de Urso Grizzly e Resgate de Colin Dowler.
* **2. Fonte**: The Crux: True Survival Stories Podcast / Canadian Blood Services.
* **3. Local / Ambiente**: Trilha em montanha remota (Canadá).
* **4. Resumo do Relato**: Colin Dowler realizava uma caminhada solo quando foi atacado por um urso grizzly. Utilizando um pequeno canivete para ferir o animal, conseguiu que este o soltasse. Com ferimentos graves e perda maciça de sangue, rastejou até um acampamento de trabalhadores madeireiros, que prestaram socorro emergencial garantindo sua sobrevivência.
* **5. Elementos Chave / Detalhes**: Urso grizzly, canivete de bolso, lacerações severas, acampamento de madeireiros, evacuação médica.
* **6. Observações / Limitações da Fonte**: Relato médico e de sobrevivência confirmado por hospitais canadenses.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Fauna Selvagem e Insetos Agressivos
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Exploração de Reconhecimento, Coleta de Provas e Evacuação de Emergência

---

### CASO-069: O Crime Não Solucionado na Fazenda Hinterkaifeck
* **1. ID e Título do Caso**: CASO-069 - O Crime Não Solucionado na Fazenda Hinterkaifeck.
* **2. Fonte**: RockSiders / Arquivos Criminais da Baviera.
* **3. Local / Ambiente**: Fazenda isolada de Hinterkaifeck (Alemanha).
* **4. Resumo do Relato**: Em 1922, os seis moradores da fazenda de Hinterkaifeck foram atraídos um a um para o celeiro e mortos com golpes de picareta. O agressor permaneceu na propriedade por dias após os assassinatos, alimentando o gado e utilizando a cozinha antes de desaparecer sem deixar pistas.
* **5. Elementos Chave / Detalhes**: Celeiro de madeira, ferramenta agrícola (picareta), gado alimentado pós-crime, cadáveres ocultados.
* **6. Observações / Limitações da Fonte**: Caso de homicídio múltiplo em propriedade isolada não solucionado na história europeia.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Ambiente Selvagem / Acampamento Isolado & Floresta Nativa
  * **Perigos Ambientais & Riscos**: Risco Químico / Biológico / Fumaça Nociva | Ameaça Humana Hostil / Patrulhas de Segurança / Invasores
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Relíquias Industriais / Maquinário de Época / Ferramentas
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

### CASO-070: Desaparecimento de Maura Murray em Rodovia
* **1. ID e Título do Caso**: CASO-070 - Desaparecimento de Maura Murray em Rodovia.
* **2. Fonte**: Reddit r/vermont / Polícia de New Hampshire.
* **3. Local / Ambiente**: Rota 112 em área rural de Woodsville, New Hampshire (EUA).
* **4. Resumo do Relato**: Em 2004, a estudante de enfermagem Maura Murray (21 anos) colidiu seu veículo em uma curva de rodovia rural. Um morador local parou para oferecer ajuda, mas a jovem recusou. Quando a polícia chegou ao local minutos depois, o carro estava trancado e Maura havia desaparecido na área de mata adjacente, sem deixar rastros.
* **5. Elementos Chave / Detalhes**: Automóvel acidentado, rodovia escura perto de floresta, ausência de pegadas na neve densa.
* **6. Observações / Limitações da Fonte**: Investigação de desaparecimento de alta repercussão mantida em aberto pelas autoridades.
* **Metadados de Game Design para Agentes de IA**:
  * **Tipologia de Nível**: Prédio Governamental / Delegacia & Arquivo Morto
  * **Perigos Ambientais & Riscos**: Ameaça Humana Hostil / Patrulhas de Segurança / Invasores | Escuridão Total, Perda de Sinal e Estresse Térmico
  * **Objetos Interagíveis & Documentos (Loot/Clues)**: Pertences Pessoais / Evidências Fotográficas / Artefatos Históricos
  * **Gatilhos de Gameplay / Puzzles & Missões**: Missão de Investigação Forense e Reconstrução de Cenas de Crime/Desaparecimento

---

## 4. ANÁLISE INTERDISCIPLINAR E IMPLICAÇÕES PARA LEVEL DESIGN E MECÂNICAS DE JOGO

A compilação sistemática dos relatos permite extrair conclusões de segunda e terceira ordem sobre os riscos associados ao patrimônio derelito e à exploração clandestina:

1. **Vulnerabilidade Estrutural e Inércia Operacional**: A degradação física dos edifícios industriais e hospitalares avança em ritmo superior à capacidade de contenção das autoridades proprietárias. Lajes de concreto comprometidas pela umidade e passarelas metálicas sem sustentação representam armadilhas mortais que se sobrepõem à inexperiência dos invasores.
2. **Exposição de Dados e Restos Mortais**: O abandono irresponsável de instalações de saúde e órgãos de segurança pública resulta na descontinuidade da custódia legal de documentos confidenciais de cidadãos e de resíduos biológicos. Esse cenário expõe os governos a responsabilidades jurídicas e sanções por infração às leis de privacidade patrimonial e sanitária.
3. **Erros Cognitivos sob Estresse de Sobrevivência**: Em cenários de isolamento térmico e florestal, o colapso do raciocínio lógico decorrente da hipotermia e do pavor claustrofóbico leva indivíduos a tomarem decisões ilógicas — como não consumir suprimentos alimentares ou não acionar fontes de calor — que culminam em óbito.

---

*Este documento permanece em constante atualização. O próximo lote integrará novos registros sequenciais até que a meta de ao menos 300 casos catalogados seja atingida.*

### Tradução dos Pilares Forenses em Mecânicas de Gameplay

1. **Física de Degradação Estrutural e Plataforma de Risco**:
   - *Mecânica*: Implementação de barra de integridade da superfície. Superfícies de madeira podre, concreto fraturado e passarelas metálicas enferrujadas cede com base no peso do jogador ou vibrações bruscas.
   - *Desafio/Puzzle*: O jogador deve inspecionar a solidez do solo usando lanterna antes de pular ou correr, utilizando vigas de sustentação para travessia segura.

2. **Sistemas de Coleta de Evidências e Privacidade Custodial**:
   - *Mecânica*: Mecânica de escaneamento de documentos (prontuários médicos, arquivos policiais, mídias antigas). A retenção de evidências desbloqueia lore e segredos do nível, mas atrai a atenção de facções hostis ou agentes de segurança.
   - *Desafio/Puzzle*: Hackear ou arrombar cofres e salas de arquivos mortos sem ativar alarmes passivos ou fazer barulho excessivo.

3. **Gerenciamento de Estresse Cognitivo, Visibilidade e Sobrevivência**:
   - *Mecânica*: Indicadores de pânico, estresse térmico e visibilidade. A ausência prolongada de iluminação ou a exposição ao frio extremo provoca alucinações visuais/auditivas e degradação dos comandos de movimento.
   - *Desafio/Puzzle*: Gerenciamento de baterias de lanterna, acendimento de fogueiras de emergência e uso de bússola/mapa manual em zonas com interferência eletromagnética ou ausência de sinal GPS.

---

## 5. REFERÊNCIAS BIBLIOGRÁFICAS E FONTES DE DADOS

1. Urbex, the thrill of urban exploration | CNRS News, [https://news.cnrs.fr/articles/urbex-the-thrill-of-urban-exploration](https://news.cnrs.fr/articles/urbex-the-thrill-of-urban-exploration)
2. Heritage Views through Urban Exploration: The Case of 'Abandoned Berlin' - Digital CSIC, [https://digital.csic.es/bitstream/10261/281324/1/Heritage_views_urban_exploration.pdf](https://digital.csic.es/bitstream/10261/281324/1/Heritage_views_urban_exploration.pdf)
3. The temptations that lead urban explorers to trespass - MPR News, [https://www.mprnews.org/story/2015/06/16/urban-explorers](https://www.mprnews.org/story/2015/06/16/urban-explorers)
4. Urban explorers discourage young people from entering abandoned buildings | wwltv.com, [https://www.wwltv.com/article/news/local/urban-explorers-discourage-young-people-from-entering-abandoned-buildings/289-2397b50b-baea-4228-bcd5-8282e9483423](https://www.wwltv.com/article/news/local/urban-explorers-discourage-young-people-from-entering-abandoned-buildings/289-2397b50b-baea-4228-bcd5-8282e9483423)
5. Urban exploration - Wikipedia, [https://en.wikipedia.org/wiki/Urban_exploration](https://en.wikipedia.org/wiki/Urban_exploration)
6. Urban Exploration Gone Wrong- Top 5 Urbex Horror Stories - Discover.re, [https://discover.re/guides/urban-exploration-gone-wrong-top-5-urbex-horror-stories/](https://discover.re/guides/urban-exploration-gone-wrong-top-5-urbex-horror-stories/)
7. Urbex (Abandoned and Unfinished Buildings): Injuries, Deaths and Who Can Be Sued (Updated December 2026) - Call Beverly Law NOW, [https://www.beverlylaw.org/dangerous-social-media-challenges/urbex/](https://www.beverlylaw.org/dangerous-social-media-challenges/urbex/)
8. Minneapolis police warn urban explorers to stop after teen's 20-story fall, [https://bringmethenews.com/minnesota-news/minneapolis-police-warn-urban-explorers-to-stop-after-teens-20-story-fall](https://bringmethenews.com/minnesota-news/minneapolis-police-warn-urban-explorers-to-stop-after-teens-20-story-fall)
9. Yuba County Five - Wikipedia, [https://en.wikipedia.org/wiki/Yuba_County_Five](https://en.wikipedia.org/wiki/Yuba_County_Five)
10. The Yuba County Five Did Not Vanish Into Mystery. They Died of Cold and Cognitive Overload. - Clutch Justice, [https://clutchjustice.com/2026/04/03/yuba-county-five-cold-cognitive-overload/](https://clutchjustice.com/2026/04/03/yuba-county-five-cold-cognitive-overload/)
11. The Bennington Triangle. The Place Where People Walk Into the Woods and Never Walk Out | by Nikita Gomes | Medium, [https://medium.com/@nikitagomes.stories/the-bennington-triangle-the-place-where-people-walk-into-the-woods-and-never-walk-out-ad359ede069e](https://medium.com/@nikitagomes.stories/the-bennington-triangle-the-place-where-people-walk-into-the-woods-and-never-walk-out-ad359ede069e)
12. The Flannan Islands Lighthouse: A disappearance - National Records of Scotland (NRS), [https://www.nrscotland.gov.uk/learning-and-events/for-the-safety-of-all-scotlands-lighthouses/the-flannan-islands-lighthouse-a-disappearance/](https://www.nrscotland.gov.uk/learning-and-events/for-the-safety-of-all-scotlands-lighthouses/the-flannan-islands-lighthouse-a-disappearance/)
13. Russian blogger uncovers a treasure trove of police records at an abandoned station in Moscow - Meduza, [https://meduza.io/en/feature/2018/08/17/russian-blogger-uncovers-a-treasure-trove-of-police-records-at-an-abandoned-station-in-moscow](https://meduza.io/en/feature/2018/08/17/russian-blogger-uncovers-a-treasure-trove-of-police-records-at-an-abandoned-station-in-moscow)
14. Abandoned hospitals: World's most eerie locations - CBS News, [https://www.cbsnews.com/pictures/worlds-most-eerie-abandoned-hospitals/](https://www.cbsnews.com/pictures/worlds-most-eerie-abandoned-hospitals/)
15. Exploring an Abandoned Hospital: Modern Equipment Wasted - YouTube, [https://www.youtube.com/watch?v=D6h1UlTY4Uw](https://www.youtube.com/watch?v=D6h1UlTY4Uw)
16. Lake Bodom murders - Wikipedia, [https://en.wikipedia.org/wiki/Lake_Bodom_murders](https://en.wikipedia.org/wiki/Lake_Bodom_murders)
17. Cincinnati Subway - Wikipedia, [https://en.wikipedia.org/wiki/Cincinnati_Subway](https://en.wikipedia.org/wiki/Cincinnati_Subway)
18. 16 Urban Explorers Share Chilling Moments They Knew It Was Time to Go - did you know?, [https://didyouknowfacts.com/16-urban-explorers-share-chilling-moments-they-knew-it-was-time-to-go/](https://didyouknowfacts.com/16-urban-explorers-share-chilling-moments-they-knew-it-was-time-to-go/)
19. [Serious] Urban Explorers of Reddit, what was the creepiest or most mysterious thing you've seen or found during your exploration? : r/AskReddit, [https://www.reddit.com/r/AskReddit/comments/88jjy9/serious_urban_explorers_of_reddit_what_was_the/](https://www.reddit.com/r/AskReddit/comments/88jjy9/serious_urban_explorers_of_reddit_what_was_the/)
20. Several arrested at Tempe high-rise amid 'urban exploration' trend | 12news.com, [https://www.12news.com/article/news/crime/several-arrested-at-tempe-high-rise-amid-urban-exploration-trend/75-c6de1fa8-da96-41c7-b37f-ec01c2b47ece](https://www.12news.com/article/news/crime/several-arrested-at-tempe-high-rise-amid-urban-exploration-trend/75-c6de1fa8-da96-41c7-b37f-ec01c2b47ece)
21. Urban exploration | The Guardian, [https://www.theguardian.com/cities/urban-exploration](https://www.theguardian.com/cities/urban-exploration)
22. Beelitz Heilstätten: The Abandoned Hospital near Berlin - Things Helen Loves, [https://thingshelenloves.com/beelitz-heilstatten-abandoned-hospital-berlin/](https://thingshelenloves.com/beelitz-heilstatten-abandoned-hospital-berlin/)
23. Beelitz-Heilstätten - Abandoned Berlin, [https://www.abandonedberlin.com/stories/beelitz](https://www.abandonedberlin.com/stories/beelitz)
24. Exploring Notorious Abandoned Asylum Complex - URBEX Italy - YouTube, [https://www.youtube.com/watch?v=c-Ft1tyOeAw](https://www.youtube.com/watch?v=c-Ft1tyOeAw)
25. What Really Happened in the Paris Catacombs? - Glasp, [https://glasp.co/youtube/p89pxOM4r0M](https://glasp.co/youtube/p89pxOM4r0M)
26. The missing man in the Catacombs of Paris. : r/UnresolvedMysteries - Reddit, [https://www.reddit.com/r/UnresolvedMysteries/comments/de7yub/the_missing_man_in_the_catacombs_of_paris/](https://www.reddit.com/r/UnresolvedMysteries/comments/de7yub/the_missing_man_in_the_catacombs_of_paris/)
27. The Catacombs of Paris: Underground City of the Dead | Limitless - Accor Group, [https://all.accor.com/a/en/limitless/thematics/off-the-beaten-track/paris-catacombs.html](https://all.accor.com/a/en/limitless/thematics/off-the-beaten-track/paris-catacombs.html)
28. Les UX - Wikipedia, [https://en.wikipedia.org/wiki/Les_UX](https://en.wikipedia.org/wiki/Les_UX)
29. 9 Eminently Haunted Places In Paris - Offbeat France, [https://www.offbeatfrance.com/most-haunted-places-in-paris.html](https://www.offbeatfrance.com/most-haunted-places-in-paris.html)
30. Bennington Triangle - Wikipedia, [https://en.wikipedia.org/wiki/Bennington_Triangle](https://en.wikipedia.org/wiki/Bennington_Triangle)
31. Disappearance of Paula Jean Welden - Wikipedia, [https://en.wikipedia.org/wiki/Disappearance_of_Paula_Jean_Welden](https://en.wikipedia.org/wiki/Disappearance_of_Paula_Jean_Welden)
32. Secrets of the Bennington Triangle - Vermont Daily Chronicle, [https://vermontdailychronicle.com/secrets-of-the-bennington-triangle/](https://vermontdailychronicle.com/secrets-of-the-bennington-triangle/)
33. Terrifying & True | The Bennington Triangle — Five Unsolved Vermont Disappearances, [https://www.weeklyspooky.com/terrifying-true-the-bennington-triangle-vermonts-creepiest-unsolved-mystery/](https://www.weeklyspooky.com/terrifying-true-the-bennington-triangle-vermonts-creepiest-unsolved-mystery/)
34. What happened at Lake Bodom? - YouTube, [https://www.youtube.com/shorts/v0vkTfj63kk](https://www.youtube.com/shorts/v0vkTfj63kk)
35. Waverly Hills Sanatorium: The Hospital and the Body Chute | FrightMaps, [https://frightmaps.com/blog/haunted-waverly-hills-sanatorium](https://frightmaps.com/blog/haunted-waverly-hills-sanatorium)
36. WAVERLY HILLS SANATORIUM - American Hauntings, [https://www.americanhauntingsink.com/waverlytb](https://www.americanhauntingsink.com/waverlytb)
37. Cincinnati Subway, Cincinnati, Visitor Guide & Things to Do Nearby - Questo, [https://questoapp.com/cincinnati-oh/places-to-visit/cincinnati-subway](https://questoapp.com/cincinnati-oh/places-to-visit/cincinnati-subway)
38. 'This Is a Dumb Way to Die': Urban Explorer Speaks of Subculture's Fatal Risks | Fstoppers, [https://fstoppers.com/news/dumb-way-die-urban-explorer-speaks-subcultures-fatal-risks-600712](https://fstoppers.com/news/dumb-way-die-urban-explorer-speaks-subcultures-fatal-risks-600712)
39. No Trespassing: The Dangers and thrills of urban exploration - The Columbia Chronicle, [https://columbiachronicle.com/arts-culture/c6123992-c0f7-11e7-8503-f7b32a8d0cdd/](https://columbiachronicle.com/arts-culture/c6123992-c0f7-11e7-8503-f7b32a8d0cdd/)
40. Flannan Isles - Northern Lighthouse Board, [https://www.nlb.org.uk/history/flannan-isles/](https://www.nlb.org.uk/history/flannan-isles/)
41. Hauntingly beautiful historic places time forgot | loveexploring.com, [http://www.loveexploring.com/gallerylist/567094/hauntingly-beautiful-historic-places-time-forgot](http://www.loveexploring.com/gallerylist/567094/hauntingly-beautiful-historic-places-time-forgot)
42. Walking in the dark: Back on the chiller trail: more eerie places - Paul Finch, [http://paulfinch-writer.blogspot.com/2019/05/back-on-chiller-trail-more-eerie-places.html](http://paulfinch-writer.blogspot.com/2019/05/back-on-chiller-trail-more-eerie-places.html)
43. derelict | muppix.net, [https://muppix.net/tag/derelict/](https://muppix.net/tag/derelict/)
44. Exploring NY's Most Notorious Abandoned Asylum | Hudson River Psych - YouTube, [https://www.youtube.com/watch?v=_GjgMSr7WuE](https://www.youtube.com/watch?v=_GjgMSr7WuE)
45. Hidden History of Abandoned Subway Tunnels Around the World - YouTube, [https://www.youtube.com/watch?v=LFRsyXQ-luQ](https://www.youtube.com/watch?v=LFRsyXQ-luQ)
46. The weird afterlife of the world's subterranean 'ghost stations' | Cities - The Guardian, [https://www.theguardian.com/cities/2014/sep/25/-sp-world-subterranean-ghost-stations-tube-abandoned-underground](https://www.theguardian.com/cities/2014/sep/25/-sp-world-subterranean-ghost-stations-tube-abandoned-underground)
47. The Crux True Survival Stories - Spreaker, [https://www.spreaker.com/podcast/the-crux-true-survival-stories--7265181](https://www.spreaker.com/podcast/the-crux-true-survival-stories--7265181)
48. Still Out There: Unsolved Murders That Refuse to Stay Buried: 250, [https://www.rocksiders.com/products/still-out-there-unsolved-murders-that-refuse-to-stay-buried?srsltid=237127316](https://www.rocksiders.com/products/still-out-there-unsolved-murders-that-refuse-to-stay-buried?srsltid=237127316)
49. The Bennington Triangle : r/vermont - Reddit, [https://www.reddit.com/r/vermont/comments/1p8yyem/the_bennington_triangle/](https://www.reddit.com/r/vermont/comments/1p8yyem/the_bennington_triangle/)
50. 15 of the eeriest abandoned hospitals and asylums around the world, [https://www.readersdigest.com.au/culture/15-of-the-eeriest-abandoned-hospitals-and-asylums-around-the-world](https://www.readersdigest.com.au/culture/15-of-the-eeriest-abandoned-hospitals-and-asylums-around-the-world)
51. The Catacombs of Paris, France | Dead Good Travel, [https://deadgoodtravel.com/2017/04/22/the-catacombs-of-paris/](https://deadgoodtravel.com/2017/04/22/the-catacombs-of-paris/)
52. Beneath the City of Light: The Haunted Labyrinth of Paris's Catacombs | Horror, [https://vocal.media/horror/beneath-the-city-of-light-the-haunted-labyrinth-of-paris-s-catacombs](https://vocal.media/horror/beneath-the-city-of-light-the-haunted-labyrinth-of-paris-s-catacombs)
53. Paris Catacombs: Unearthing the Secrets Below, [https://theperfectvacation.fr/blog-detail/paris-catacombs:-unearthing-the-secrets-below](https://theperfectvacation.fr/blog-detail/paris-catacombs:-unearthing-the-secrets-below)
54. What is a mysterious piece of footage that has not been debunked yet? - Reddit, [https://www.reddit.com/r/AskReddit/comments/2of2an/what_is_a_mysterious_piece_of_footage_that_has/](https://www.reddit.com/r/AskReddit/comments/2of2an/what_is_a_mysterious_piece_of_footage_that_has/)
55. What really happened to the French catacombs explorer, and why did he drop the camera and run? - Quora, [https://www.quora.com/What-really-happened-to-the-French-catacombs-explorer-and-why-did-he-drop-the-camera-and-run](https://www.quora.com/What-really-happened-to-the-French-catacombs-explorer-and-why-did-he-drop-the-camera-and-run)
56. Page 49 | The Trail Went Cold, [https://www.trailwentcold.com/page/49/](https://www.trailwentcold.com/page/49/)
57. Paula Welden - International Missing Persons Wiki - Fandom, [https://int-missing.fandom.com/wiki/Paula_Welden](https://int-missing.fandom.com/wiki/Paula_Welden)
58. FACTUAL: Jari – the modern Sherlock Holmes - Nordvision, [https://www.nordvision.org/annual-report-2020/factual-jari-the-modern-sherlock-holmes/](https://www.nordvision.org/annual-report-2020/factual-jari-the-modern-sherlock-holmes/)
59. The Cincinnati Subway - Transportation & Engineering, [https://www.cincinnati-oh.gov/dote/about-transportation-engineering/historical-information/the-cincinnati-subway/](https://www.cincinnati-oh.gov/dote/about-transportation-engineering/historical-information/the-cincinnati-subway/)
60. In 1920, Cincinnati started building a subway. Two miles of tunnel and four stations are still sitting under Central Parkway — and no train has ever run through them. I made a short documentary about why, using the city engineer's original photos. - Reddit, [https://www.reddit.com/r/cincinnati/comments/1vrpvc5/in_1920_cincinnati_started_building_a_subway_two/](https://www.reddit.com/r/cincinnati/comments/1vrpvc5/in_1920_cincinnati_started_building_a_subway_two/)
61. The Cincinnati Subway - Ronny Salerno, [https://ronnysalerno.com/cincinnati-subway-stories](https://ronnysalerno.com/cincinnati-subway-stories)
62. In the 1920s, this American city built a subway beneath its streets but it never carried a single passenger | World News - The Times of India : r/cincinnati - Reddit, [https://www.reddit.com/r/cincinnati/comments/1um9xvh/in_the_1920s_this_american_city_built_a_subway/](https://www.reddit.com/r/cincinnati/comments/1um9xvh/in_the_1920s_this_american_city_built_a_subway/)
63. The mystery of the Flannan Islands Lighthouse - National Records of Scotland, [https://www.nrscotland.gov.uk/learning-and-events/research-guides/lighthouses/?section=the-mystery-of-the-flannan-islands-lighthouse](https://www.nrscotland.gov.uk/learning-and-events/research-guides/lighthouses/?section=the-mystery-of-the-flannan-islands-lighthouse)
