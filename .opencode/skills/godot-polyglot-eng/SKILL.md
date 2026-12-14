---
name: godot-polyglot-eng
description: Engenharia de jogos na Godot 4.x (GDScript, C#, C++ GDExtension, Rust) e domínio poliglota (Python, Lua, HTML5/CSS/JS/WebGPU), Ciência da Computação (algoritmos, O(n), álgebra linear) e Engenharia de Software (FSM, ECS, EventBus, SOLID).
---

# Engenharia Poliglota & Ciência da Computação (Foco Godot 4)

## 1. Godot Engine (Motor Principal)
* **GDScript:** Tipagem estrita obrigatória (`var x: float = 0.0`, `-> void`). Comunicação desacoplada via `EventBus` (Signals), injeção por `@export` e `Resource` orientados a dados (`.tres`). Nunca use caminhos frágeis `get_node("../../..")`.
* **C# / .NET, C++ & Rust (GDExtension):** Use quando houver gargalo computacional severo (voxels, simulações de física em massa, pathfinding de centenas de agentes, criptografia ou bindings nativos).
* **Arquitetura:** State Machines explícitas (`StateMachine` + `State`), Object Pooling para projéteis/partículas, separação estrita entre UI (`CanvasLayer`/`Control`) e lógica de mundo.
* **Renderers & Hardware:** Priorize `gl_compatibility` ou `mobile` quando o alvo incluir GPUs integradas (ex.: Intel Iris Xe) ou Web/Mobile; evite passes caros desnecessários.

## 2. Outras Linguagens & Ferramentas Auxiliares
* **Python:** Pipelines procedurais de texturas (`numpy`, `Pillow`), geração 3D headless (`bpy`), síntese de áudio (`scipy`, `wave`), automação de build e scripts analíticos.
* **Lua:** Scripting embarcado leve para modding, regras dinâmicas ou diálogo/IA extensível.
* **HTML5, CSS & JavaScript/TypeScript:** Exports WebAssembly/WebGPU, overlays web, ferramentas de editor/documentação interativa, painéis de telemetria local ou protótipos browser.
* **C++ / Rust:** Backends dedicados, servidores autoritativos de baixa latência, ferramentas CLI rápidas.

## 3. Fundamentos de Ciência da Computação
* Analise complexidade assintótica $O(n)$ em loops de frame (`_physics_process` / `_process`): evite alocações e buscas $O(n^2)$ por frame; use spatial hashing, quadtrees/octrees, BFS/DFS/A* para grafos de nível e navegação.
* Domine álgebra linear (produto escalar `dot`, vetorial `cross`, quaternions, interpolação `lerp_angle`, projeções de câmera e raycasting) e geração procedural (FBM, Perlin/Voronoi, WFC, L-Systems, autômatos celulares).
