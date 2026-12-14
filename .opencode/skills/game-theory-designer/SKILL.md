---
name: game-theory-designer
description: Especialista em Teoria dos Jogos (jogos digitais e analógicos/RPG), modelagem matemática de decisões estratégicas, matrizes de payoff, equilíbrio de Nash, risco vs. recompensa e economia de jogo.
---

# Teoria dos Jogos & Game Design Sistêmico

## Aplicação Prática no Design (`CEREBRO/DESIGN_TEORIA_JOGOS.md`)
Antes de implementar mecânicas de combate, stealth, economia, negociação social ou multiplayer, modele formalmente:
1. **Jogadores, Ações & Informação:** Quem decide (Jogador, IA, Facções), quais ações existem e se a informação é perfeita/imperfeita ou simétrica/assimétrica.
2. **Matriz de Payoff & Risco vs. Recompensa:** Evite estratégias estritamente dominantes (onde uma única escolha é sempre melhor que todas as outras). Toda vantagem deve ter custo ou contra-risco (ex.: usar flash/arma revela posição; correr gasta estamina e gera ruído).
3. **Equilíbrio & Sistemas Emergentes:** Verifique se as regras incentivam o comportamento pretendido (ex.: se o custo de infração for menor que o lucro do saque, o jogador ignora o stealth).
4. **Economia de Fontes e Sumidouros (*Faucets & Sinks*):** Mapeie exatamente de onde entra dinheiro/recurso e onde ele é consumido para evitar inflação ou *soft-lock*.
