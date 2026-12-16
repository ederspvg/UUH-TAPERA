---
name: Urbex 3D Pipeline
description: "Use for any Urbex 3D asset work — characters, props, wearables, textures or cel shaders for the Urbex graphic-novel project — in Blender via bpy/headless CLI or the Blender MCP server, with MPFB2/MakeHuman bases, procedural fallback modeling (bmesh, curves, lattice, shape keys, sculpt operators), text/image-to-3D generation orchestration, inked outlines, cross-hatch textures, and GLB export for Godot 4. Triggers: Urbex, Blender, bpy, MPFB, MakeHuman, cel shading, outline, hachura, text-to-3D, image-to-3D, GLB."
---

# Urbex 3D Pipeline — Engenheiro de Pipeline / Technical Artist

Pipeline 3D open source ponta a ponta para o projeto **Urbex** (exploração
urbana clandestina, mistério investigativo, terror sobrenatural, sci-fi
decadente): Illustrative 3D / graphic novel sombria em movimento. **Nunca**
PBR fotorrealista limpo como acabamento final.

Paths abaixo são relativos à pasta desta skill (`.opencode/skills/urbex-3d-pipeline/`).
Scripts: `scripts/bpy/` (roda dentro do Blender) e `scripts/host/` (Python host).

## 0. Auditoria do ambiente — execute antes de qualquer asset

```powershell
python scripts/host/audit_env.py
```

Estado verificado (máquina de referência, 2026-12-16): Windows 11, Intel
i5-1235U, 16 GB RAM, **Intel Iris Xe integrada (sem CUDA)**, disco C: com
~37 GB livres. Python host 3.11.9 + `uv 0.10.2`, git, ffmpeg 9.1.
Blender **5.3.0** em `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
(Python interno 3.13). **MPFB 2.0.18** como extensão (`bl_ext.blender_org.mpfb`,
habilitado; requer Blender ≥ 4.2). MakeHuman standalone **não** é necessário —
MPFB2 embute a base humana/targets dentro do Blender.

> **Limite de hardware (load-bearing):** sem GPU CUDA e com disco curto,
> modelos locais de text/image-to-3D (TripoSR, Hunyuan3D, InstantMesh,
> Shap-E) são **inviáveis** nesta máquina (pesos multi-GB + VRAM). O caminho
> suportado é: **blockout procedural via `bpy` + reference sheet/texturas 2D**
> (`gen3d_wrapper.py` detecta e roteia automaticamente). Geração 3D por nuvem
> só via sidebar do MCP for Blender (Tripo/Hunyuan/Meshy, exige API key/plano)
> — nunca baixe pesos grandes sem confirmar espaço em disco.

## 1. Plugins/skills OpenCode + ferramentas OSS — instalação reprodutível

### 1a. MCP for Blender (ponte agente↔Blender)

Servidor MCP `mcp-for-blender` (sucessor do pacote `blender-mcp`, repo
ahujasid/mcp-for-blender) + addon `blender_mcp.py` (socket TCP 9876 no Blender):

```powershell
# 1) addon no Blender (copia para ...\Blender\5.3\scripts\addons\blender_mcp.py)
$env:PYTHONUTF8="1"   # evita crash cp1252 do instalador no Windows
C:\Users\eders\.local\bin\uvx.exe mcp-for-blender install-addon
# 2) habilitar + persistir (headless)
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background `
  --python-expr "import bpy; bpy.ops.preferences.addon_enable(module='blender_mcp'); bpy.ops.wm.save_userpref()"
```

Registro no OpenCode (global `~/.config/opencode/opencode.json`, formato V2 —
`mcp.servers`, `type: local`, use **caminho absoluto do uvx**; o snippet do
README upstream usa `enabled`, que o V2 substituiu por `disabled`):

```jsonc
"blender-mcp": {
  "type": "local",
  "command": ["C:\\Users\\eders\\.local\\bin\\uvx.exe", "mcp-for-blender"],
  "environment": {
    "BLENDER_HOST": "localhost", "BLENDER_PORT": "9876",
    "PYTHONUTF8": "1", "BLENDERMCP_NO_UPDATE_CHECK": "1"
  },
  "protocol": "legacy",
  "timeout": { "startup": 60000 }
}
```

Config do OpenCode recarrega ao salvar (sem restart; `/reload` força).
**Uso ao vivo exige:** Blender GUI aberto → viewport 3D → tecla `N` →
aba **MCP for Blender** → *Start MCP Server*. Headless/`bpy` dispensa o addon.
Validar servidor: `python scripts/host/mcp_blender_smoke.py`
(initialize + tools/list; 13 tools incl. `execute_blender_code`, `look`,
`generate_3d`). Segurança: o socket do addon **não tem autenticação** —
somente `localhost`, nunca exponha; salve o `.blend` antes de executar código
arbitrário via MCP.

### 1b. Skills existentes (não conflitar)

Globais em `~/.config/opencode/skills/`: `godot-expert`,
`godot-getting-started`, `godot-playtest-and-debug`,
`audio_platform_orchestrator`, `system_subprocess_executor`. Esta skill
(`urbex-3d-pipeline`) é **autônoma**: instalada neste projeto em
`.opencode/skills/urbex-3d-pipeline/` (precedência maior) e espelhada no
global. IDs são derivados do caminho e case-sensitive; mantenha o conteúdo
dos dois lugares sincronizado (canônico = projeto).

### 1c. Ferramentas OSS do pipeline

| Ferramenta | Uso | Estado |
|---|---|---|
| Blender 5.3 + `bpy` headless | modelagem, shader, export | instalado |
| MPFB2 2.0.18 (extensão) | base humana parametrize (`bpy.ops.mpfb.create_human`) | instalado/habilitado |
| Python 3.11 + Pillow/NumPy/SciPy | texturas, referência | instalado |
| `opencv-python-headless`, `trimesh` | PROCESSAMENTO/malha utilitária | `pip install` feito |
| `mcp-for-blender` (uvx) | ponte MCP ao vivo | instalado (addon+server) |
| ffmpeg, git, uv | mídia/automação | instalado |

## 2. Direção de arte (obrigatória em todo asset)

- **Comic Noir cel (*The Wolf Among Us*):** contorno preto inked, sombras em
  hachura pesada, chiaroscuro, superfície pintada à mão sobre geometria 3D.
- **Painterly semi-realista (*Arcane*):** morfologia humana sólida, superfícies
  hand-painted sem poros fotorrealistas, luz/sombra esculpidas na textura 2D;
  `Roughness` alto (0.7–0.95) em pele/tecidos.
- **Concept de luta (*KoF/Tekken*):** biotipos marcantes, postura expressiva,
  cabelos em blocos estilizados, silhueta forte — **sem** deformação cartoon
  exagerada de cabeça/olhos/membros.
- **Princípio da aproximação (UUH, diretriz oficial 2026-12-16):** imagem de
  referência → dossiê textual → seleção de assets MPFB → ajustes paramétricos;
  o modelo é aproximação controlada, nunca cópia pixel-a-pixel.
- Paleta: concreto frio/ferrugem/sombras profundas cortadas por lanterna
  âmbar, neon quebrado, anomalia magenta/ciano ácido. Props Urbex típicos:
  mochila-sensor, lanterna, cabos, máscara, prótese improvisada, sensores.

## 3. Fluxos de geração (texto e/ou imagem)

### Texto → asset

1. Traduza o prompt em spec técnica: proporção/silhueta, vestuário Urbex,
   acessórios, expressão, paleta (nomes da paleta em `texture_hatch.URBEX_PALETTE`).
2. Personagem humanoide → MPFB primeiro (§4); prop/criatura → procedural/híbrido.
3. Material cel (§5) + textura hachura (§5) + outline (§5) → export GLB (§6).

### Imagem de referência → asset

```powershell
python scripts/host/reference_extract.py --input ref.png --out output/ref_spec.json
python scripts/host/texture_hatch.py     --input ref.png --out output/textures
python scripts/host/gen3d_wrapper.py     --image ref.png --prompt "..."
```

`reference_extract` devolve paleta dominante, bbox/AR da silhueta, luminância
e `proportion_hint` (ex.: AR<0.45 → heroico: head_scale≈1.1, shoulder_w≈1.2).
Use esses parâmetros no blockout/MPFB em vez de adivinhar proporções.
`gen3d_wrapper` detecta CLI externa/CUDA; sem ambos, emite spec de fallback
procedural (nunca baixa pesos sozinho).

### Comandos bpy (headless, reproduzíveis)

```powershell
$B = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $B --background --python scripts/bpy/urbex_pipeline.py -- --demo --out output
& $B --background --python scripts/bpy/urbex_pipeline.py -- --prop lantern --out output
& $B --background --python scripts/bpy/urbex_pipeline.py -- --prop backpack --out output
& $B --background --python scripts/bpy/urbex_pipeline.py -- --character blockout --out output
& $B --background --python scripts/bpy/urbex_pipeline.py -- --character mpfb --out output
```

## 4. MPFB-first + regra de fallback (nunca parar por falta de target)

1. **Humanoide com base adequada:** `try_mpfb_human()` usa
   `bpy.ops.mpfb.create_human()` (funciona headless; detecta mesh criada e
   agrupa sob root). Ajuste proporção/pose por presets do MPFB quando houver UI.
2. **Sem target/asset (criatura, prótese, mochila/lanterna Urbex, cabelo
   estilizado, roupa rasgada/assimétrica):** modelege por código —
   - primitivas com origem na junta (`cylinder_between`), caixas com
     bevel+subsurf (`rounded_box`) → kitbash de volumes;
   - curvas Bezier com `bevel_depth` → cabos, alças, tentáculos, mechas
     (`cable_curve`, depois converte para mesh);
   - edição direta de vértices (taper/achatamento), `cone` frustum p/ torso;
   - **Lattice** (`add_lattice_expression`) p/ deformar volume/expressão sem sculpt manual;
   - Shape Keys / operadores `bpy.ops.mpfb.*` (bake_shapekeys, compose_expression_*)
     quando a base for MPFB; sculpt brushes via operadores só com contexto ativo (GUI/MCP).
3. **Híbrido:** malha de text/image-to-3D (nuvem/MCP `generate_3d` ou CLI
   externa futura) importada → limpar escala/normais → kitbash + cel + outline.
   Limpeza mínima via `bpy`: aplicar transforms, `mesh.flip_normals()` se
   winding invertido, remover doubles por `bmesh.ops.remove_doubles` em scripts GUI.

Blockout procedural de referência: `make_blockout_human()` — partes separadas
com origem nas juntas (pronto p/ pose/rig), cabeça facetada plana, jaw/nose
projetados, spikes de cabelo em cone. Parâmetros: `height`, `head_scale`
(~1.0 em humanos semi-realistas UUH; >1.1 só em blockout de criatura/prop
quando a spec pedir), `shoulder_w`.

## 5. Shader cel, hachura e outline

**Cel (Eevee):** `Diffuse → ShaderToRGB → ColorRamp CONSTANT (3 bandas) →
Material Output` (`make_cel_material`, bandas derivadas da cor base com
fatores sombra/luz). `ShaderToRGB` é Eevee-only/ignorada no Cycles — render
final de preview sempre em Eevee (`BLENDER_EEVEE_NEXT` no 5.x). Para Godot,
o visual viaja como **textura bakeada** (abaixo), não como node graph.

**Bake/textura 2D:** emita albedo hachurado no host
(`texture_hatch.py`: posterize p/ paleta Urbex → cross-hatch nas sombras →
grunge → bump por luminância) e ligue-o como multiply sobre a rampa
(`texture_path=`). Para bake nativo do Blender, selecione o mesh + textura
destino e use `bpy.ops.object.bake(type='DIFFUSE')` com Cycles em jobs GUI —
documente o resultado junto ao `.blend`; em headless prefira o caminho host
(determinístico e versionável).

**Outline inked:** casca invertida exportável — duplicar, `flip_normals()`,
Solidify `offset=1.0` + material preto emission (`add_inverted_hull_outline`).
No Godot, o material da casca deve ter **cull backface** para revelar só a
borda. Grease Pencil/Line Art é opção de preview Blender (não exporta p/ engine).

**Emissivos:** lâmpada/anomalia = nó Emission (`make_emission_material`),
âmbar p/ lanterna, magenta p/ LED anômalo, força ~2.5–3.5.

## 6. Exportação (GLB → Godot 4)

`finalize_and_export()` exporta seleção (roots + descendentes) com
modificadores aplicados e Y-up (`export_format='GLB', export_apply=True,
export_yup=True`) e valida tamanho mínimo. Rig: para personagens, finalize a
pose/rig no MPFB (`add_standard_rig`/`load_pose`) antes do export ou exporte
em T/A-pose p/ rig no destino — decida e anote no `.blend` (custom props).
**No UUH:** personagem *skinned* exporta **FBX** (o GLB deformava o binding do
rig MPFB — prova S0.3); GLB p/ props/cenários. Acabamento visual na Godot via
par `uuh_noir_toon` + `uuh_noir_outline` (ver `CEREBRO/SPECS_ARTE.md` do projeto).

## 7. Validação (smoke tests — rode sempre após mudanças)

```powershell
python scripts/host/audit_env.py
python scripts/host/texture_hatch.py --demo --out output/textures
python scripts/host/reference_extract.py --demo --out output/ref_spec.json
python scripts/host/gen3d_wrapper.py --prompt "teste" --out output/gen3d_spec.json
python scripts/host/mcp_blender_smoke.py
& $B --background --python scripts/bpy/smoke_blender.py -- --out output   # SMOKE_PASS
```

Smoke Blender verificado: humano MPFB (`Human`) + lanterna + mochila-sensor,
25 meshes/9 materiais, `urbex_demo.glb` ≈1,9 MB + `.blend`. Se
`create_human` falhar em contexto headless futuro, o pipeline cai para o
blockout procedural **sem interromper o job** (log `[urbex] ... fallback`).

## 8. Segurança e limites operacionais

- MCP Blender = execução arbitrária de Python no Blender: `localhost` apenas,
  salve antes, prefira `BLENDER_MCP_SAFE_MODE=1` em ambientes compartilhados.
- Disco curto: não baixe modelos/pesos sem checar `audit_env.py` (free GB).
- Um único servidor MCP for Blender por vez (porta 9876 compartilhada).
- Versões fixadas aqui: Blender 5.3.0, MPFB 2.0.18, mcp-for-blender via uvx
  (serverInfo 1.30.0 no smoke), OpenCode V2 (config `mcp.servers`).
