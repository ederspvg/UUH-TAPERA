---
name: devops-net-deploy
description: Engenharia DevOps, Git/GitHub, automação de builds headless, infraestrutura de redes e multiplayer (TCP/UDP/WebSockets/ENet/WebRTC), profiling e deploy multiplataforma.
---

# DevOps, Infraestrutura, Redes & Deploy

## 1. Git, Automação & CI/CD
* Mantenha `.gitignore` rigoroso excluindo caches (`.godot/`), temporários (`*.blend1`, `__pycache__/`, `temp_assets/`), credenciais (`.env`) e binários pesados (`builds/`).
* Automatize validações e exportações headless da Godot (`godot --headless --export-release ...`) via scripts/Makefiles ou GitHub Actions.

## 2. Redes & Multiplayer
* Escolha o protocolo certo: **ENet / UDP** (Godot `MultiplayerAPI`) para ação em tempo real com *client-side prediction* e reconciliação; **WebSockets / HTTP REST** para lobbies, rankings, fóruns assíncronos ou jogos em turnos; **WebRTC** para P2P em browser/HTML5.
* Nunca confie no cliente para estado crítico em multiplayer competitivo (autoridade no servidor).

## 3. Deploy por Plataforma
* **PC (Windows/Linux/Steam Deck):** Builds nativos + suporte a Vulkan/OpenGL fallback e controle/gamepad.
* **Web (HTML5/WASM):** Otimizar tamanho do `.pck`, tratar política de áudio pós-clique do navegador.
* **Mobile (Android/iOS):** Texturas comprimidas ETC2/ASTC, economia de bateria e áreas seguras de toque.
* **Consoles:** Orientar conformidade TRC/TCR e soluções abertas/parceiras de porte (ex.: W4 Games para Godot).
