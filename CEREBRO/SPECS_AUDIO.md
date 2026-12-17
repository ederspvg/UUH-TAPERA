# SPECS_AUDIO.md — Manifesto Sonoro e Vocal do UUH + Produção com MECHA-ORCHESTRA

> **Fonte estética:** especificação do Mestre Éder (2026-12-17) — referência para GDD, direção de arte, áudio e direção vocal. **Ferramenta:** MECHA-ORCHESTRA (`MECHA-ORCHESTRA/GUIA_AGENTES.md` na raiz deste repo; instalação da ferramenta fora do repo — ver §5). **Skill operacional:** `.opencode/skills/mecha-orchestra-audio/SKILL.md` (carregar só em tarefas de áudio). **Estado:** documento+skill criados em [UPD-022]; geração retorna ao plano via spike S0.6 (ver §7). Em conflito entre este arquivo e o guia da ferramenta, vale o guia para *operação* e este manifesto para *estética*.

---

## 1. Princípios gerais da estética sonora

1. **Zero MIDI retrô / zero fantasia épica clássica:** nada de synth de console anos 80/90 nem fanfarra medieval. Base = arranjos de banda, cordas e metais sombrios de orquestra, percussão orgânica/industrial, design de som moderno e camadas ambientais.
2. **Referências como ferramentas de cena, não regra única:** *Silent Hill*, *Alan Wake 2*, *Katana Zero*, *Hotline Miami*, *Arquivo X*, *Grimm*, *Outlast/Outlast 2*, *Drácula de Bram Stoker*, *Castlevania (Netflix)* entram conforme **personagem no controle**, **zona** e **tensão** (futura integração: `AudioDirector.gd` + `TimeCycleManager.gd`).
3. **Som ambiente e SFX são a espinha dorsal de sobrevivência:** passos em cascalho/dormentes, água turva, curto-circuito, zumbido elétrico, batimento, respiração e vultos ditam leitura espacial e tensão — não disputam espaço com a música.
4. **Identidade própria por personagem:** cada um dos 9 jogáveis tem direção musical e assinatura vocal próprias (§3). Prompt genérico de "terror com eletrônica" está **proibido** — prompt sempre nasce de **personagem + zona + cena** (§5–§6).

## 2. Trilhas e paisagens por zona / situação crítica

| Zona / situação | Direção musical | Ambiente & SFX dominantes |
| :--- | :--- | :--- |
| **2.1 Túneis, galerias e criptas de Joaquim Gonzalez** | Gótico denso tipo *Drácula de Bram Stoker* (cordas graves, órgão/texturas fúnebres) + orquestração sombria moderna tipo *Castlevania* Netflix — tragédia e tensão crescente, sem aventura épica luminosa | Morcegos rente à câmera, eco úmido de pedra/cal, gotejamento lento, madeira antiga, ossos/caixões, sopro frio subterrâneo |
| **2.2 Ferrovia abandonada, trilhos e catacumbas (Z02–Z04)** | Orquestra sombria de câmara + banda (guitarras/baixos, reverb longo) e texturas modernas (*Alan Wake 2*/*Arquivo X*/*Grimm*); eletrônica contida só em tensão/adrenalina calculada | Trilho estalando ao dilatar, vento em galpão vazio, água em galeria fluvial, mofo/esporos, claustrofobia (*Outlast*) |
| **2.3 Usina Atlântica (Z05)** | Orquestra sombria + percussão grave/industrial + eletrônica moderna fria (*Alan Wake 2*/*Arquivo X*) — ruína na mata × memória militar × segredo científico | Zumbido de transformador, faíscas/curto-circuito, pingos em piso metálico, passos em concreto molhado, chiado de equipamentos |
| **2.4 Z01 Cidade de Tapera (zonas seguras)** | Eclética, ancorada na lore do personagem ativo — **nem tudo leva eletrônica**; quando há, é moderna e integrada a banda/orquestra/cultura específica. Contraste refúgio urbano × horror das ruínas | Cidade viva contida: passos, rádios distantes, comércio — sem horror contínuo |

## 3. Direção musical e vocal — 9 jogáveis (blocos prontos para prompt)

> Formato por personagem: **trilha** (§3.x-a), **ambiente/SFX** (§3.x-b) e **voz** (§3.x-c, vira `voice_style`/descrição de fala). Nunca misturar identidades entre personagens no mesmo prompt.

### 01. Clara Lopez (`clara_lopez`) — YouTuber do *Dark City Brasil*
Foco: filmar a cripta colonial do vampiro Joaquim Gonzalez; câmera, flash tático, microfone direcional.
- **a) Trilha:** gótico sombrio moderno, rock alternativo sombrio com cordas graves e toques *Drácula/Castlevania* ao se aproximar das criptas; sem eletrônica obrigatória — perseguição ganha peso orquestral/percussivo moderno (*Alan Wake 2*/*Outlast*).
- **b) Ambiente/SFX:** cliques de câmera/flash, chiado do microfone direcional captando ecos e morcegos antes do olho ver, respiração contida ao gravar.
- **c) Voz:** feminina jovem-adulta, determinada e curiosa com camada de alerta; firme ao narrar, mais baixa/tensa/trêmula com o medo.

### 02. Dimitri Guerra (`dimitri_guerra`) — Rastreador e caçador amaldiçoado (Lua Cheia)
Foco: *bushcraft*, armas, rastreamento, maldição lupina e surtos na Lua Cheia.
- **a) Trilha:** temática lobisomem/mata fechada — rock/metal sombrio ou folk noturno, percussão grave de pele/madeira e cordas tensas (*Grimm*/*Outlast 2*/*Alan Wake 2*), **sem eletrônica** na identidade; na Lua Cheia: primal, opressiva, instintiva.
- **b) Ambiente/SFX:** mata e folhas secas, galho estalando, uivos/rosnados distantes, respiração pesada e batimento quando a maldição pressiona.
- **c) Voz:** masculina, barítono grave e soturno, baixa e calma (padrão já validado em teste Gemini `Orus` — timbre natural, sem forçar grave); rosnado sutil e perda da calma só em tensão extrema/Lua Cheia.

### 03. Mamba_Black (`mamba_black`) — Grafiteiro urbano em busca de Laura
Foco: pé-de-cabra, lanterna UV, parkour, lockpick, eletrônica básica, imitação de fauna.
- **a) Trilha:** hip hop/rap alternativo, street/rock urbano e eletrônica moderna encorpada (produção atual, **sem synthwave retrô 8-bit**); becos/ruínas ganham camadas sombrias e pulsos tensos (*Katana Zero* atual/*Alan Wake 2*).
- **b) Ambiente/SFX:** spray chocalhando, ferro/pé-de-cabra, zumbido da lanterna UV, passos de parkour, imitação de aves/fauna.
- **c) Voz:** masculina jovem-adulta urbana, direta/sagaz/de rua; contida e rápida em furtividade/movimento, seca e urgente quando a pista de Laura aperta.

### 04. Luiz Nero (`luiz_nero`) — Investigador paranormal guiado pelo Espectro
Foco: vislumbres da Fantasma, medidor EMF, gravador EVP, armadilhas fotográficas.
- **a) Trilha:** mistério investigativo sobrenatural (*Arquivo X*/*Grimm*) — orquestra sombria + bandas atmosféricas + texturas modernas discretas; eletrônica fria só pontual/investigativa.
- **b) Ambiente/SFX:** varredura e estalos do EMF, chiado/sussurros no EVP, obturador de armadilha fotográfica, presenças espectrais.
- **c) Voz:** masculina analítica, atenta e levemente obsessiva; comedida ao ler leituras/escutar o gravador, cautelosa sob percepção da entidade.

### 05. Lucrécia Vasquez (`lucrecia_vasquez`) — Fotógrafa clandestina
Foco: câmera analógica que revela o invisível; vigilância, furtividade, altura, primeiros socorros.
- **a) Trilha:** orquestra de câmara sombria + banda melancólica/noturna + texturas modernas inquietantes (*Silent Hill*/*Alan Wake 2*/*Grimm*), sem depender de eletrônica.
- **b) Ambiente/SFX:** avanço de filme, clique de obturador no silêncio absoluto, vento em altura, papel/revelação.
- **c) Voz:** feminina reservada/observadora/contida; quase sussurrada em observação, firme e seca no risco.

### 06. Raimundo Silva (`raimundo_silva`) — Jovem mudo, ágil e furtivo ⚠️
Foco: parkour, escalada, contorcionismo em dutos, mergulho em água turva, lockpick, imitação de fauna; comunica-se por notas/gestos.
- **a) Trilha:** minimalista e tátil, **sem eletrônica dominante** — orquestra sombria sutil (cordas abafadas, percussão leve/orgânica) + camadas ambientes (*Outlast*/*Silent Hill*); o silêncio e a escuta comandam.
- **b) Ambiente/SFX:** respiração nasal silenciosa, roçar de roupa em duto, chapinhar abafado em água turva, estalo de lockpick, fauna imitada.
- **c) Voz:** **SEM FALA FALADA (mudo)** — proibido gerar linhas de diálogo falado para este personagem. Apenas reações não verbais contidas quando o asset pedir (respiração, esforço, suspiro curto, dor/susto contido conforme a furtividade).

### 07. Sylvie Lenoir (`sylvie_lenoir`) — YouTuber francesa cética (Especial 1)
Foco: desmontar lendas da Usina Atlântica; equipamentos sofisticados, contatos, intimidação/suborno.
- **a) Trilha:** banda contemporânea/alternativa europeia + orquestra sombria + eletrônica moderna sóbria (*Arquivo X*/*Alan Wake 2*), perdendo o ceticismo frio conforme a Usina se revela.
- **b) Ambiente/SFX:** aparelhos de medição/registro, ligações/mensagens, passos industriais, contenções de segurança.
- **c) Voz:** feminina adulta, **português com sotaque francês natural**, cética/segura/irônica no início; confiança cedendo à tensão real quando os fatos contrariam suas teorias.

### 08. Samir Vasconcelos (`samir_vasconcelos`) — Sobrevivencialista, *cobaia nr013* (Especial 2)
Foco: guia/instrutor da Serra do Mar, Usina e cofre subterrâneo; "companheiro de conversa noturna".
- **a) Trilha:** eletrônica moderna + instrumentos/escalas do Oriente Médio (oud, percussão oriental, timbres vocais/texturais) + orquestra sombria e peso de banda nas ruínas da *cobaia nr013*.
- **b) Ambiente/SFX:** equipamento de mata/sobrevivência, metais de cofre pesado, ecos de bunker, batidas graves do peso psicológico.
- **c) Voz:** masculina ~30 anos, **português brasileiro** maduro/calmo/reservado (solitário de noites na mata); mais grave e tenso ao confrontar os arquivos da *nr013*.

### 09. Kitsune_999 (`kitsune_999`) — Caçadora de troféus ninja+streetwear (Especial 3)
Foco: troféus 100% UUH, máscara de raposa/Oni/Hannya, techwear, gancho/corda, escalada alta.
- **a) Trilha:** eletrônica moderna atual (sem retrô anos 80/90) + temas orientais orquestrais + hip hop/street de banda — ágil, cortante, noturna (zonas seguras/infiltração).
- **b) Ambiente/SFX:** gancho/corda tensionando, aterrissagem silenciosa em altura, tecido techwear, eco metálico da máscara Oni/Hannya.
- **c) Voz:** feminina jovem, ágil/precisa/reservada; fala curta e objetiva, levemente abafada/filtrada com a máscara.

## 4. Inimigos, criaturas e NPCs

### 4.1 Criaturas e ameaças — sem "fala de vilão genérico", sem caricatura teatral
* **Lobisomem / Cão Feral / Onça:** respiração ofegante, rosnados graves, estalos de mandíbula, uivos/chamados animais pesados (sobreposição sutil quando há maldição/mutação).
* **Vampiro Colonial (Joaquim Gonzalez):** presença gótica fria, silvos contidos, respiração lenta; se houver palavra — grave, arcaica e cortante, sem exagero.
* **Fantasma:** ecos sobrepostos, sussurros distorcidos, estática e camadas acústicas sobrepostas (EVP / pressão / paranoia).
* **Chupa-Cabra / Homem-Anfíbio / Jacaré Mutante:** cliques, estalos úmidos, chiados respiratórios, deslocamento pesado em lama/água, sons orgânicos/metálicos de mutação.

### 4.2 NPCs genéricos
* **Vigias/guardas (ferrovia, galpões):** pragmáticos, desconfiados, diretos; avisos curtos, ordens de saída, rádio chiando, passos pesados de ronda.
* **Polícia/autoridades (áreas de alta proibição):** fala seca/formal/ríspida conforme infração e risco da zona.
* **Moradores/comerciantes/informantes de Tapera:** fala natural cotidiana, crível (urbano/operário/serra de SP); cautela com boatos, desconfiança em suborno/intimidação.

## 5. Produção com MECHA-ORCHESTRA (operação — detalhe vinculante em `MECHA-ORCHESTRA/GUIA_AGENTES.md`)

* **Onde a ferramenta mora:** instalação **fora** deste repo (nesta máquina D:\EDER: `D:\EDER\DEV\PROJETOS_GITHUB\MECHA-ORCHESTRA`, `.venv` via `uv sync`; outra máquina localizar a sua instalação). Daí `GUIA_AGENTES.md` estar versionado aqui, mas o código/pesos não.
* **Caminho padrão do agente: CLI** (`uv run python -m mcps.mecha_audio_cli …` na raiz do MECHA) — headless, manifesto/batch e fila retomável, zero tokens de schema MCP. **MCP `mecha-audio` é opcional** e segue a política do projeto (só quando for usar; registro por máquina **fora do commit** — o caminho absoluto da instalação nunca entra no `opencode.json` versionado; GUIA §1). Saída padrão: `<MECHA>/output` — promover é **cópia auditada** para `assets/audio/…` neste repo (só após o gate de escuta, §7).
* **Categorias e motores (GUIA §2/§3):** **falas** = `mecha_generate_voice` (`tts_engine` edge/piper/kokoro/gemini/google-cloud/bridge; voz travada por personagem em `characters.json` — falha **não** troca o timbre em silêncio); **trilhas** = `mecha_generate_music` (`render_engine` dsp/fluidsynth/hybrid/orchestra/stable-audio) ou `mecha_score_render` (partitura ABC validada → orquestra/FluidSynth); **SFX** = `mecha_generate_sfx` (dsp/stable-audio/dasheng); **ambiente** = `mecha_generate_ambience`; **músicas/cançao completa** = `mecha_generate_song`/`song_engine: "ace-step"` via bridge neural — **pendente de teste** nesta máquina (exige Mirli no ar; indisponível = erro explícito, sem fallback fingido).
* **Fila serial, nunca paralelo:** toda geração enfileira no worker; `wait=true` aguarda `timeout_s` e, se estourar, faz polling com `mecha_job_status` até `done|error|cancelled`. Lotes: manifesto + fila noturna (`noturno_qualidade`) com retomada idempotente dos `done` (GUIA §4c).
* **Cotas e licenças (travas duras):** Google TTS — conferir `mecha_google_quota` antes; `429`/cota esgotada = **parar** (nunca loop de retry; reuso idêntico sai do cache). Bridge neural Stable Audio é licença **Community (amarela)**: uso comercial exige `license_confirmed=true` consciente ([UPD-022] registra a decisão de licenciamento no marco de promoção do asset); modelos vermelhos ficam bloqueados. Referências de YouTube entram só como **schemas matemáticos** via RAG — áudio original de referência **nunca** vira saída nem entra em commit (GUIA §4d).
* **Modos:** `diurno_rapido` (testes interativos) · `noturno_qualidade` (lotes/série final) · `gpu_studio` (só seleciona executores; CUDA real exige GPU na máquina). Manifesto suporta `count: 1..8` variantes determinísticas, `channels: "mono"` p/ áudio 3D e tetos/LUFS da config do MECHA (GUIA §3).
* **Receita validada de referência (GUIA §4f, 2026-12-17):** teste noturno Dimitri — manifesto `presets/dimitri_night_test.manifest.json` (trilha stable-audio 18 s loop) + fala Gemini (`voice_model:"Orus"`) auditados 2/2 (`audit_batch.py` + `mecha_report_*.json`). Replicar este padrão de prova (saúde → gerar → auditar relatório → escutar) em todo asset novo.

## 6. Como montar o prompt (regra de ouro: personagem/zona + cena)

Estrutura obrigatória: **`[quem/onde] + [cena] + [bloco de trilha ou ambiente da §2/§3] + [parâmetros de uso: duração, loop, mono]`** — nunca "terror genérico". Exemplos de forma (adaptar idioma ao motor — neural aceita EN; score/ABC aceita PT descritivo):

* **Trilha (neural, loop de área):** `"Clara Lopez descending into Joaquim Gonzalez colonial crypts, dark gothic orchestral strings and low organ, Bram Stoker Dracula tragedy, no retro synth, damp stone echo, loop"` → `duration_s` curto de área, `loop=true`.
* **Trilha (partitura):** `"orquestra sombria de câmara, ferrovia abandonada à noite, cordas graves em Lá menor, 16 compassos, tensão crescente sem eletrônica"` via `mecha_score_render(engine="orchestra")` (validado no retorno).
* **SFX/ambiente:** bloco §3.x-b + objeto-fonte identificável (ex.: `"medidor EMF varrendo, estalos e chiado estático, sussurro distante, em galeria de pedra"`), `channels:"mono"` quando for 3D posicional.
* **Fala:** texto da linha + `character_id` + `voice_model`/`voice_style` derivados do bloco §3.x-c (never trocar timbre travado em silêncio; Raimundo = **sem fala**, §3.06). Um asset de fala por intenção de cena; nome de arquivo diz personagem+cena.

## 7. Estado, validação e promoção (plano reativado em [UPD-022])

* **Caminho validado:** falas (Gemini/Orus-Dimitri), trilha neural curta e score orquestral têm receita validada no GUIA (2026-12-17). **Músicas/cançao completa (`ace-step`) = pendente de teste** — não prometer asset de música antes do spike com Mirli.
* **Spike S0.6 (próximo passo de áudio, após o gate visual):** gerar em `temp_assets/audio_spike/` 3 loops (trilha de zona, ambiente, SFX de assinatura) + 1 fala de personagem, com relatório auditado; **escuta do Mestre Éder** (Portão B de áudio — loop que funciona no papel e incomoda no ouvido não promove) e registro do gate.
* **Promoção:** aprovado na escuta → copiar para `assets/audio/` com nome `categoria_personagem_cena.ogg` (`.ogg` Vorbis), conferir licença do motor usado, registrar em `UPDATE.MD`. O batch de 15 `.ogg` da tarefa `01.3` só abre depois do spike S0.6 aprovado. Integração (`AudioDirector.gd`, `TimeCycleManager.gd`, zonas Z01–Z05) é dos Sprints 02/03 — este documento não antecipa código.
