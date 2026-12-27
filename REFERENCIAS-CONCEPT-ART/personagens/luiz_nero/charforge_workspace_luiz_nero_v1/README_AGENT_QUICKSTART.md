# Goblin Model Studio — Workspace Local do Agente

Este pacote é **100% autossuficiente** para construir o personagem no Blender local e exportar para a **Godot 4.8** com consumo mínimo de tokens.

## Opção 1: Execução Direta (1 Comando)
```bash
python run_local_build.py --manifest job_manifest.json --godot
```
(No Windows, basta dar duplo-clique em `build_windows.bat`.)

## Opção 2: OpenCode / Google Antigravity (Modo Ultra-Enxuto)
1. Extraia este ZIP e abra a pasta no **OpenCode** ou **Google Antigravity**.
2. As Skills em `.agents/skills/charforge-blender/SKILL.md` e `.opencode/skills/charforge-blender/SKILL.md` e os configs MCP (`opencode.jsonc` e `mcp_config.json`) são detectados automaticamente.
3. Peça ao agente: *"Construa o personagem no Blender e exporte para Godot 4.8 usando a skill charforge-blender"*.
4. Os arquivos finais estarão em `output/godot_4_8_project/`.
