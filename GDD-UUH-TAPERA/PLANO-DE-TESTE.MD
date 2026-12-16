# PLANO-DE-TESTE.MD — Protocolo Anti-Ilusão (*UUH: As Ruínas de Tapera*)

> **LEI INQUEBRÁVEL PARA O ANTIGRAVITY:**
> 1. **Proibição Anti-`PATCH-003`:** É **TERMINANTEMENTE PROIBIDO** enfraquecer, comentar ou alterar um `assert` de teste para "forçar" resultado verde quando a mecânica real falhar.
> 2. **Fim do Teatro `--headless`:** Nenhum Sprint está concluído apenas porque `--headless` retornou OK. Todo Sprint exige **Portão A (GUT Automatizado Real)** **E** **Portão B (Prova Visual & Gameplay Real em janela gráfica)**.
> 3. **Falha = `PATCH-UPDATE.MD`:** Qualquer erro descoberto durante os testes deve ser corrigido na causa raiz e registrado em `PATCH-UPDATE.MD` antes de atualizar `STATUS.MD` ou fazer `git commit`.

---

## 1. OS DOIS PORTÕES OBRIGATÓRIOS DE QUALIDADE

### Portão A — Suíte Automatizada GUT (Lógica, Contratos & Integridade Real)
Comando padrão para rodar toda a suíte via terminal:
```powershell
godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
```
**Regras do que os testes GUT DEVEM provar (proibido testar apenas `assert_not_null`):**
* **Personagem & Animação:** Confirmar que `AnimationPlayer` foi encontrado dentro do `.glb` instanciado, que existem animações reais (`Idle`, `Walk`, `Run`, `Crouch`, `Injured_Limp`), com `loop_mode` linear e troca real em `anim_player.current_animation`.
* **Câmera 360° & Movimento:** Confirmar que `rotate_camera(Vector2(x, 0))` altera efetivamente `camera_yaw` e a base da câmera, e que andar para frente após girar 180° desloca `Player.global_position` **na direção oposta** do mundo.
* **Cenas de Mundo (`Z01`–`Z05`):** Confirmar que **nenhuma zona é um plano vazio**. Toda cena deve conter terreno (`Terrain3D` com variação real de altura ou estrutura arquitetônica multi-nível), `>= 10` `MeshInstance3D` estruturais, colisões ativas, `WorldEnvironment` com neblina configurada e `ZoneTransition`.
* **Sistemas UUH:** Validar os 9 perfis (incluindo mudez de Raimundo, Lua Cheia de Dimitri, contatos de Sylvie, máscara Raposa/Oni/Hannya de Kitsune), escala de Proibição 1–9 (advertências $\rightarrow$ R$ 1.000 $\rightarrow$ R$ 10.000 $\rightarrow$ prisão 2h; nível 2 R$ 2.500; nível 9 militar), Fórum UUH (postagens/vendas/troféus) e escolhas sociais com Andarilhos/Ermitões.
* **Orçamento Intel Iris Xe:** Confirmar que modelos humanos carregam abaixo de `10.000` triângulos (`<= 8.000` base + mochila/máscara) e os `15` áudios `.ogg` carregam limpos.

---

### Portão B — Prova Visual & Gameplay Real (Janela Gráfica + Screenshot Audit)
Antes de fechar qualquer Sprint, o agente **DEVE** executar a cena em janela gráfica real (sem `--headless`) usando `tests/visual_audit.gd`, salvar os screenshots em `temp_assets/` (fora do Git) e conferir todos os critérios visuais:

```powershell
godot --path . -s res://tests/visual_audit.gd -- --scene=<caminho_da_cena>
```

#### Checklist Obrigatório do Portão B (5/5 obrigatórios)
1. **[ ] Estética Semi-realista Graphic Novel:** Cenário com relevo/arquitetura detalhada, sombras profundas esculpidas na textura (albedo hachurado) + shader `uuh_noir` (`shadow_smoothness` 0.10–0.18), neblina espessa, neon urbano em `Z01` ou gótico tropical em `Z02`–`Z05` (zero plano vazio).
2. **[ ] Personagens *Wolf Among Us / Arcane* (aproximação):** Morfologia humana sólida via MPFB2 + textura painterly com *ink lines* (sem poros fotorrealistas; `Roughness` alto em pele/tecidos) + contorno `uuh_noir_outline` (`outline_width` 0.0015–0.004), pés apoiados no chão (zero cubos Minecraft!). Comparação com a referência é por **silhueta/paleta/textura** — divergências menores de corte/detalhe são aceitas por desenho (aproximação controlada, nunca clone pixel-a-pixel; diretriz em `CEREBRO/SPECS_ARTE.md`).
3. **[ ] Animação em Movimento:** `AnimationPlayer.is_playing() == true` alternando entre `Idle`, `Walk`, `Run`, `Crouch` e `Injured_Limp`.
4. **[ ] Câmera 360° & Captura Resiliente:** Rotação 360° fluida por mouse capturado, arraste ou `Q`/`E`, permitindo girar para trás e retornar pelo mesmo caminho.
5. **[ ] Performance ("Hogwarts"):** Taxa medida `>= 45 FPS` em `1280x720` (`gl_compatibility`) e zero erros críticos no console da Godot.

---

## 2. SCRIPT PRONTO DE AUDITORIA VISUAL (`tests/visual_audit.gd`)

Copie este script exato para `res://tests/visual_audit.gd`. Ele abre janela gráfica real, verifica geometria, gira a câmera 180°, faz o jogador caminhar, audita `AnimationPlayer` e mede FPS — salvando `temp_assets/audit_*.png`:

```gdscript
extends SceneTree
## Script de Auditoria Visual Real (Portão B).
## Executar SEM --headless:
##   godot --path . -s res://tests/visual_audit.gd -- --scene=res://scenes/world/hub/Z01_CidadeTapera.tscn

var _scene_path: String = "res://scenes/tests/AssetShowcase.tscn"
var _frames_waited: int = 0
var _phase: int = 0
var _loaded_scene: Node = null
var _player: Node = null
var _start_pos: Vector3 = Vector3.ZERO
var _start_yaw: float = 0.0
var _errors: Array[String] = []


func _init() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			_scene_path = arg.trim_prefix("--scene=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://temp_assets"))


func _initialize() -> void:
	var packed: PackedScene = load(_scene_path) as PackedScene
	if packed == null:
		printerr("[AUDIT FAIL] Não foi possível carregar a cena: ", _scene_path)
		quit(1)
		return
	_loaded_scene = packed.instantiate()
	root.add_child(_loaded_scene)
	_player = _loaded_scene.find_child("Player", true, false)
	print("[AUDIT] Cena carregada: ", _scene_path)


func _process(_delta: float) -> bool:
	_frames_waited += 1
	if _loaded_scene == null:
		return true

	# Fase 0: Estabilização visual (15 frames)
	if _phase == 0 and _frames_waited >= 15:
		_audit_world_geometry()
		if _player != null:
			_start_pos = (_player as Node3D).global_position
			if "camera_yaw" in _player:
				_start_yaw = float(_player.get("camera_yaw"))
		_save_shot("temp_assets/audit_01_inicial.png")
		_phase = 1
		_frames_waited = 0

	# Fase 1: Giro de câmera (~180 graus)
	elif _phase == 1:
		if _player != null and _player.has_method(&"rotate_camera"):
			_player.call(&"rotate_camera", Vector2(450.0, 0.0))
		if _frames_waited >= 10:
			if _player != null and "camera_yaw" in _player:
				var new_yaw: float = float(_player.get("camera_yaw"))
				if is_equal_approx(new_yaw, _start_yaw):
					_errors.append("Câmera NÃO girou após rotate_camera()!")
			_save_shot("temp_assets/audit_02_camera_girada.png")
			_phase = 2
			_frames_waited = 0

	# Fase 2: Caminhada na nova direção + auditoria de animação
	elif _phase == 2:
		Input.action_press(&"move_forward")
		if _frames_waited >= 25:
			Input.action_release(&"move_forward")
			_audit_player_movement_and_anim()
			_save_shot("temp_assets/audit_03_movimento_walk.png")
			_finish_audit()
			return true

	return false


func _audit_world_geometry() -> void:
	var meshes: Array[Node] = _loaded_scene.find_children("*", "MeshInstance3D", true, false)
	var multimeshes: Array[Node] = _loaded_scene.find_children("*", "MultiMeshInstance3D", true, false)
	var terrains: Array[Node] = _loaded_scene.find_children("*", "Terrain3D", true, false)
	var envs: Array[Node] = _loaded_scene.find_children("*", "WorldEnvironment", true, false)
	print("[AUDIT] MeshInstance3D: %d | MultiMesh: %d | Terrain3D: %d | WorldEnv: %d" % [
		meshes.size(), multimeshes.size(), terrains.size(), envs.size()
	])
	if meshes.size() < 8 and terrains.is_empty():
		_errors.append("Cenário pobre/estéril: menos de 8 malhas 3D e sem Terrain3D!")
	if envs.is_empty():
		_errors.append("Cena sem WorldEnvironment (neblina/iluminação noir ausentes)!")


func _audit_player_movement_and_anim() -> void:
	if _player == null:
		# Vitrine de Sprint 01 sem Player ainda é válida se explicitamente testada com AssetShowcase
		if not _scene_path.contains("AssetShowcase"):
			_errors.append("Nó Player não encontrado na cena!")
		return
	var moved_dist: float = (_player as Node3D).global_position.distance_to(_start_pos)
	print("[AUDIT] Distância percorrida pelo Player: %.3f m" % moved_dist)
	if moved_dist < 0.2:
		_errors.append("Player não se moveu após input move_forward!")

	var anim: AnimationPlayer = _player.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if anim == null:
		_errors.append("AnimationPlayer não encontrado dentro do Player!")
	else:
		print("[AUDIT] AnimationPlayer anims: %s | playing=%s | current=%s" % [
			str(anim.get_animation_list()), str(anim.is_playing()), str(anim.current_animation)
		])
		if anim.get_animation_list().is_empty():
			_errors.append("AnimationPlayer sem nenhuma animação importada!")
		elif not anim.is_playing():
			_errors.append("AnimationPlayer NÃO está tocando animação durante movimento!")


func _save_shot(rel_path: String) -> void:
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(ProjectSettings.globalize_path("res://" + rel_path))
		print("[AUDIT SHOT] Salvo: ", rel_path)


func _finish_audit() -> void:
	var fps: float = Engine.get_frames_per_second()
	print("[AUDIT] FPS medido: %.1f" % fps)
	if _errors.is_empty():
		print("[AUDIT PASS] Portão B aprovado em ", _scene_path)
		quit(0)
	else:
		for err: String in _errors:
			printerr("[AUDIT FAIL] ", err)
		quit(1)
```

---

## 3. MATRIZ DE TESTES POR SPRINT (SPRINTS 01 A 09 — `UUH-TAPERA`)

| Sprint | Alvo | Portão A (GUT Obrigatório) | Portão B (Prova Visual & Gameplay Real) |
| :--- | :--- | :--- | :--- |
| **Sprint 01** | Plugins, `FERRAMENTAS.MD` & Vitrine Cartoon Noir | Validar 10 texturas Noir, 5 terrenos (`height16`+`splat`+`meta`), 4 floras, 5 kits arquitetônicos (incl. Osasco neon, Casarão, Locomotiva, Sarcófago, Usina PC CRT/Cofre), 12 humanos MPFB2 `<= 8k` tris (incl. `kitsune_999` máscara Raposa/Oni/Hannya), 8 criaturas Metaballs, 15 `.ogg` base e 4 shaders. | Rodar `visual_audit.gd` em `AssetShowcase.tscn` confirmando visual *Wolf Among Us / Gotham* (preto absoluto + contorno `0.008` + neon + Clara/Kitsune/Vampiro/Locomotiva). |
| **Sprint 02** | `Player.gd`, Câmera 360°, Animações & Fisiologia | `AnimationPlayer` encontrado; `Idle/Walk/Run/Crouch/Injured_Limp` em loop; `rotate_camera` muda `camera_yaw`; `move_forward` após giro de 180° move no eixo oposto; 1ª pessoa oculta `VisualRoot` (anti-`PATCH-003`). | Rodar `visual_audit.gd` em `PlayerPlayground.tscn` confirmando 3 screenshots (inicial, câmera 180°, caminhada animada com lanterna na neblina). |
| **Sprint 03** | Núcleo UUH: 9 Perfis, Fórum UUH, Proibição 1–9 & Lua | Validar todos os 9 `.tres` (Dimitri Lua Cheia, Raimundo Mudo, Sylvie contatos, etc.), postagem/venda/troféu no Fórum UUH, escalada exata da Proibição Nível 1 (`2 adv -> R$1000 -> R$10000 -> prisão 2h`) e Nível 2 (`R$2500`), redução por máscara e Fome/Sede. | Testar UI do **Smartphone / Fórum UUH**, seleção dos 9 personagens com troca real de `.glb` (incluindo máscara Raposa/Oni/Hannya da Kitsune) e feedback visual de Lua Cheia. |
| **Sprint 04** | `Z01_CidadeTapera` Real (Hub Osasco Cyberpunk Neon) | Confirmar `Terrain3D` com relevo `> 2.5m`, `>= 120` instâncias de flora `MultiMeshInstance3D`, hospedagens alugáveis, loja completa, NPCs animados, espiar/subornar/intimidar funcionando. | Rodar `visual_audit.gd` em `Z01_CidadeTapera.tscn`: confirmar letreiros **neon** sobre preto profundo, casas Paranapiacaba/Osasco, postes, mata ao redor e Clara/Mamba andando. |
| **Sprint 05** | `Z02_CasaraoMorroVelho` (Desafio Inicial) | Testar armadilha de piso cedendo, incêndio por fiação apagável, escolha pacífica vs. hostil com morador de rua, e registro do troféu ao passar a noite e fotografar **"A Mulher de Vestido Branco", ossada e faca dos anos 70** (+ lista de compras documental). | Rodar `visual_audit.gd` em `Z02_CasaraoMorroVelho.tscn`: confirmar colina do Morro Velho, fachada gótica, interior com faísca de incêndio, escuridão tensa e quadro/esqueleto/faca visíveis. |
| **Sprint 06** | `Z03_EstacaoFerroviaria` (Paranapiacaba + Osasco) | Testar locomotiva/vagões investigáveis, casas de máquinas, puzzle elétrico, vigias Nível 1–4 aplicando advertência/multa/prisão real e cães ferais. | Rodar `visual_audit.gd` em `Z03_EstacaoFerroviaria.tscn`: confirmar plataforma coberta, passarela, trilhos, **locomotiva abandonada**, armazéns e vigias patrulhando com animação. |
| **Sprint 07** | `Z04_Catacumbas` (Galerias Fluviais & Criptas) | Testar válvulas drenando galerias, máscara/tosse no gás, criptas em profundidade crescente (médio = Fantasmas; fundo = Mutantes + **Cripta do Vampiro Colonial**) e ponte até Usina Atlântica. | Rodar `visual_audit.gd` em `Z04_Catacumbas.tscn`: confirmar túneis nervurados, `murky_water.gdshader`, nichos das catacumbas e sarcófago colonial. |
| **Sprint 08** | `Z05_UsinaAtlantica` & Bestiário Completo | Testar subníveis sci-fi, PC antigo abrindo Fórum UUH/arquivos, cofre selado (Samir), Proibição Nível 9, **Jacarés Mutantes**, **Homens-Anfíbios**, **Lobisomens** (e surto de Dimitri), **Chupa-Cabras**, **Onças**, **Vampiro** e Andarilhos/Ermitões. | Rodar `visual_audit.gd` em `Z05_UsinaAtlantica.tscn`: confirmar barragem/turbinas, celas, tanques emissivos, PC CRT verde e criaturas orgânicas animadas em perseguição. |
| **Sprint 09** | Polimento Cartoon Noir, Áudio 3D & Release `v1.0.0` | Regressão 100% GUT verde, carregamento dos `22 .ogg` (15 base + 7 cues) no `AudioDirector`, persistência de acessibilidade e economia completa. | Playtest completo `MainMenu -> Seleção 9 UUH -> Z01 -> Z02..Z05 -> Fórum/Extração`, auditando `>= 45 FPS` na Intel Iris Xe (`1280x720`) e zero erros. |

---

## 4. PROCEDIMENTO EM CASO DE FALHA DE TESTE

1. **Identifique o Portão que falhou:** Se o Portão A passou mas o Portão B mostrou cenário estéril, boneco estático ou câmera travada, **o Sprint está REPROVADO**.
2. **Inspecione antes de editar:** Verifique `temp_assets/audit_*.png`, logs de console e árvore de nós via Godot MCP.
3. **Corrija na raiz + Registre `[PATCH-XXX]`:** Anote em `PATCH-UPDATE.MD` o sintoma, a causa raiz, a correção aplicada e a regra preventiva.
4. **Revalide ambos os portões** e só então atualize `STATUS.MD` e execute `git commit` + `git push`.

---

## 5. ADENDO LOTE B/C — TESTES DE TRILHAS, SISTEMAS E LINKS (suplementa a Matriz da §3)

> A Matriz da §3 continua valendo por sprint; este adendo acrescenta as asserções das 30 trilhas detalhadas (`TRILHAS.MD`) e dos sistemas do Lote C (`GDD.MD` §3.3–§3.5, §4.4–§4.5, §6.1). Nenhum teste deste adendo altera um teste existente — só adiciona arquivos `*_lotec*.gd`.

### 5.1 Portão A — asserções novas por sprint
| Sprint | Arquivo novo | Asserções obrigatórias |
|---|---|---|
| 02 (C02) | `tests/integration/test_sprint02_lotec.gd` | humor muda com causa/efeito; forma bestial bloqueia precisão e altera velocidade; trio troca controle preservando fisiologia individual; seguidor não-roaming quando controlado |
| 03 (C03) | `tests/unit/test_sprint03_lotec.gd` | fronteiras de rank (24/25, 49/50, 99/100★); troféu soma estrela uma vez; amnésia (cursed) não persiste nada; especial só com Rank C nos 6 + item; frase de GPS exata |
| 04 (C04) | `tests/integration/test_sprint04_lotec.gd` | catálogos §C04.1 carregam os `shop_id` do mapa c/ preços 40/75/90/320/480; Anúbis negada sem carta, liberada com carta; mausoléu respeita turno; cova 337 emite a flag uma vez |
| 05 (C05) | `tests/integration/test_sprint05_lotec.gd` | IDs canônicos TR02-01/TR08-02/TR08-03; pergaminho exige luz rasante; porta de ferro exige a chave; bueiro desce e retorna |
| 06 (C06) | `tests/integration/test_sprint06_lotec.gd` | bancada sem diário não dá página; cofre nega senha errada/sem página e abre com `serra-337`; fantasma da oficina spawna uma vez; tags UV contam p/ qualquer personagem |
| 07 (C07) | `tests/integration/test_sprint07_lotec.gd` | conteúdo por banda (símbolo/ritual/boss); Sonoro nunca visível, Visual some sob luz; Joaquim só acorda com os 3 selos; câmera e diários emitem uma vez |
| 08 (C08) | `tests/integration/test_sprint08_lotec.gd` | estratos 1–2 livres, estrato 3 só com os 3 especiais; quadro exige a foto de TR02-01; Karim só acorda nas condições; lobisomem/vampiro respeitam pesos+condições |
| 09 (C09) | `tests/integration/test_sprint09_lotec_regressao.gd` | cadeias TR-01 e TR-02 ponta a ponta; qualquer-personagem (Clara × Raimundo) nas mesmas flags; cobertura dos 155 troféus distintos da §7; HUD lê humor/rank do save de teste |

### 5.2 Portão B — screenshots e cenas novas obrigatórias
Além dos audits atuais por zona: `cemiterio_cripta_portao` (Z01, de dia vs. noite no mausoléu) · `casa_maquina7_oficina` + `porao_cofre` (Z03) · `cabana_norte_interior` + `cripta_joaquim_dormant` (Z04) · `enfermaria_vazia` + `alcovas_karim` (Z05) · `trio_playground` (Sprint-02, com FPS medido). Nenhum sprint fecha com POI de trilha só por `assert_not_null` em plano vazio (regra anti-ilusão da §1).

### 5.3 Validador de links (obrigatório antes de qualquer commit que toque `TRILHAS.MD`/`GDD.MD` §7)
```powershell
python tools/validate_links.py --trilhas TRILHAS.MD --gdd GDD.MD --mapa mapa-level-design-tapera.json
```
Falha (exit ≠ 0) se: mapa_id/coordenada citado não existir no JSON · ID de troféu duplicado ou fora da §7 · `clue_flag` de `TRILHAS.MD` ausente da §7 · trilha `detalhada` com <3 sub-tramas. O validador **não** lê `ADAPTACAO-CASOS.MD`/`base-dados-urbex-gamedev.md` ( firewall E1/E2): nomes reais são revistos na autoria da trilha, nunca por teste de implementação.

### 5.4 Regra de ouro dos testes de trilha
Todo teste novo de trilha deve montar o **save de teste semeado** (estrelas/flags em `tests/`) em vez de jogar desde o início — a economia de ranks é do jogo final, não do CI. Jogabilidade semeada nunca pode escrever no `user://uuh_tapera_save.json` do jogador (usar `save_override_path` de teste quando o `SaveSystem` for chamado em testes headless).

---

## 6. ADENDO — GATES DOS SPIKES `01.0` (pré-Sprint 01: arte, addons 4.8 e áudio)

> Nenhum Portão A/B dos sprints vale antes do gate correspondente abaixo. Cada spike fecha com print/log em `PATCH-UPDATE.MD` (`[SPIKE-01.0]`).

| Gate | Prova exigida | Aceite | Fallback se reprovar |
|---|---|---|---|
| **S0.1 PATH** | `blender --version` + `godot --version` em terminal novo | Blender 5.3.0 + Godot 4.8.stable | caminho completo do `.exe` nos comandos do sprint |
| **S0.2 MPFB vestida** | Clara via MPFB2 + pack de roupa/cabelo, GLB no editor | screenshot a 2–3 m com roupa legível (toon+outline) e sem erro | GUI do Blender p/ gerar; depois Quaternius CC0 / builder próprio — **nunca** fallback cru como final |
| **S0.3 Rosto/roupa pintados** | UV checker + textura `skin_/cloth_` procedural | feições legíveis a 2–3 m | Krita p/ retoque manual do rosto-herói |
| **S0.4 Terrain3D** | edição v1.1.0 build 4.8 (AssetLib), terreno `z01` em `gl_compatibility` | splat visível, zero erro de GDExtension, FPS ≥45 (1280×720, escala 85% se preciso) | `ArrayMesh` de heightmap do mesmo gerador (§5.1 do plano de spikes) |
| **S0.5 GUT** | suíte smoke de 2 asserts via `gut_cmdln.gd` headless no 4.8 | PASS + exit 0 | runner próprio mínimo em GDScript (este §6 vira o comando oficial) |
| **S0.6 Áudio** | escuta dos 3 loops atuais (corte/rotação) + medição de fronteira de loop (RMS) | checklist registrado; loops novos seamless validados por RMS | — (o desenho v2 do C09.6 é o plano; a Via B ACE-Step é opcional e só entra se passar no gate de tempo/licença do plano de spikes) |