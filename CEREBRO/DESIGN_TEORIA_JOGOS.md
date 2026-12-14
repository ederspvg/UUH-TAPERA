# DESIGN_TEORIA_JOGOS.md — Teoria dos Jogos & Core Loop (CG999)

> **Status:** `[ ]` Esqueleto inicial criado no Bootstrap Caso B (2026-12-14).
> Modelagem formal pendente — ver CHECKLIST_PROJETO.md item `0.3`. Fontes canônicas: `GDD-UUH-TAPERA/GDD.MD`, `TRILHAS.MD`, `LORE.MD`, `mapa-level-design-tapera.json`.

## Sistemas de referência (a modelar formalmente)
* **Core loop investigativo:** exploração urbex nas 5 zonas (Z01 Osasco → Z05 Usina Atlântica), trilhas `TR-01…TR-30` (`TRILHAS.MD`), Fórum UUH, troféus e progressão por personagem.
* **Jogadores/Ações/Informação:** Jogador (9 personagens jogáveis), IA/agentes (vigias, guardas, entidades), facções; informação imperfeita (noite, Lua Cheia, amnésia de Dimitri) — `[ ]` matriz de payoff por sistema.
* **Risco vs. recompensa:** Proibição Níveis 1–9 (advertências, multas, prisão), gasto de estamina/ruído ao correr, exposição ao usar flash/arma — `[ ]` verificar estratégias dominantes e custos.
* **Economia (faucets & sinks):** hospedagens/lojas Z01 (`shop_id`, preços 40/75/90/320/480 citados em `STATUS.MD` C04.1), monetização individual dos 9 no Fórum — `[ ]` mapear fontes/sumidouros anti-inflação/anti-soft-lock.
* **Equilíbrio emergente:** custo da infração vs. lucro do saque (stealth não pode ser estritamente dominado nem estritamente inútil) — `[ ]` validar nos Sprints 02–05.

## Regra CG999
Nenhuma mecânica de combate/stealth/economia/negociação entra em código sem matriz de payoff e critério de teste registrados aqui.
