---
name: charforge-blender
description: Constroi localmente no Blender o modelo 3D, rig, roupas, acessorios, shaders e pacote Godot 4.8 a partir do CharForge ZIP com gasto minimo de tokens.
---

# CharForge Local Blender Builder

Regras estritas de economia de tokens:
1. NAO leia `schemas.json`, arquivos em `blender_pipeline/` ou imagens binarias.
2. NAO gere nem reescreva codigo Python `bpy` — os scripts ja estao prontos.
3. Se o servidor MCP `charforge` estiver ativo, chame apenas `charforge_build_blender` e reporte o caminho final de `output/`.
4. Sem MCP, execute exatamente 1 comando no terminal na raiz do workspace:
   `python run_local_build.py --manifest job_manifest.json --godot`
5. Somente se o build falhar, leia as ultimas 20 linhas de `logs/blender_build.log` (ou chame `charforge_inspect_error`).
