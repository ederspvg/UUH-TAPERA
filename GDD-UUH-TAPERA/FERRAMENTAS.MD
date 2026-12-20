# FERRAMENTAS.MD — Oficina de Produção Procedural FLOSS (*UUH: As Ruínas de Tapera*)

> **DIREÇÃO DE ARTE OFICIAL (SEM DESVIOS):**
> * **Personagens 3D:** Proporções humanas maduras (*The Wolf Among Us*, *Bloodstained*, *Gotham City* e HQ europeia) com texturas pintadas/hachuradas 2D, sombras em **preto absoluto** e contorno fino de nanquim.
> * **Cenários 3D:** Mescla de arquitetura real-estilizada com texturas estilo ilustração 2D hiper-contrastada — **Cyberpunk urbano com neon** em `Z01` (Osasco) e **Gótico Tropical sombrio** na Mata Atlântica, Casarão do Morro Velho, Ferrovia (Paranapiacaba), Catacumbas e Usina Atlântica Sci-Fi.
>
> **REGRAS TÉCNICAS PARA O ANTIGRAVITY:**
> 1. **SEMPRE** use `--python-exit-code 1` ao rodar Blender headless (`blender -b --python-exit-code 1 -P ...`).
> 2. **Economia de SSD ("Hogwarts"):** Exporte diretamente `.png`, `.glb`, `.ogg` e heightmaps para `res://assets/`. Nunca deixe `.blend` ou `.wav` temporários no repositório.

---

## 1. INSTALAÇÃO DE PLUGINS OPEN-SOURCE & AMBIENTE

### 1.1. Blender 5.3.0 (Extensões Oficiais FLOSS)
Abra o **Blender 5.3.0** uma única vez (`Edit -> Preferences -> Get Extensions`) e instale:
1. **MPFB2 (`mpfb` — MakeHuman Plugin for Blender):**
   * Extensão oficial `https://extensions.blender.org/add-ons/mpfb/`.
   * Ative o **System Assets Pack** (pele, olhos, cabelos, roupas base CC0) no painel do MPFB2. **Obrigatório no Spike `01.0`/S0.2** (decisão do Mestre): baixados os packs de roupas/cabelo a usar e registrada a licença de cada um (CC0/CC-BY). O fallback orgânico do `gen_characters.py` é **só blockout interno** — nunca personagem final sem roupa na demo (ver §6, requisito do Spike).
   * **Pack `hair02` (CC-BY, Elvaerwyn)** (`asset_packs/hair02/hair02_ccby.zip`): instalar extraindo em `<user_data do MPFB>/data/` — necessário p/ o preset da Clara (`elvs_that_80s_babe_hair`) e futuros cabelos do pack; registrar cada asset usado na §10.2.
   * **Instalação registrada (nova máquina, 2026-12-14):** `makehuman_system_assets_cc0.zip` (267 MB, mirrors `files.makehumancommunity.org`/`files2.…`) + `hair02_ccby.zip` (69 MB, CC-BY Elvaerwyn) baixados e extraídos no user-data do MPFB; Clara revalidada por sonda (6/6 assets localizados) — ver `CEREBRO/UPDATE.MD [UPD-006]`. Cabelo `elvs_that_80s_babe_hair` (CC-BY) creditado aqui e na pasta de refs `REFERENCIAS-CONCEPT-ART/personagens/clara_lopez/` quando as imagens chegarem.
   * **Spike A `modelo_xyz` (2026-12-16):** packs `suits01_cc0` (40 MB, **CC0 — Margaret Toigo**; `toigo_male_suit_tie_and_jacket` aprovado no corpo) e `bodyparts05_cc0` (6 MB, **CC0**; `wdg_scruffy_beard` rejeitado por render — ver [UPD-012]) baixados/extraídos no user-data do MPFB. `hair01_cc0` (217 MB, CC0, estilizados) identificado e pendente de teste. Targets granulares (`bulk_load_targets`) + `proportions` por preset validados headless no spike (script em `temp_assets/spike_modeloA/`, descartável até o gate).
2. **Sapling Tree Gen (`sapling_tree_gen` v1.2+):** Extensão oficial de árvores orgânicas da Mata Atlântica. *(Possui fallback ramificado nativo em curva/mesh dentro de `gen_flora.py`.)* No Blender 5.3 ela **não vem built-in** — instalar via extensions.blender.org só se o spike de flora pedir; o fallback orgânico é aceitável p/ o estilo low-poly da demo.

### 1.2. Godot 4.8 (Addons MIT / FLOSS)
1. **GUT (Godot Unit Testing):** Instalar em `res://addons/gut/`.
2. **Terrain3D (`v1.1.0-stable`+):** Instalar via AssetLib ou Releases oficiais (`https://github.com/TokisanGames/Terrain3D/releases`) em `res://addons/terrain_3d/` e ativar em `Project Settings -> Plugins`. Compatível com **`gl_compatibility`** (Intel Iris Xe).
> **Alvo de versão (ajustado):** Godot **4.8** (binário `C:\Godot\Godot_v4.8-stable_win64_console.exe`; o comando `godot` do PATH foi alinhado para 4.8 via shim em `C:\Users\eders\bin\godot.cmd` — reabrir terminais p/ valer). Na Sprint 01 (`01.1`), confirmar que a release escolhida do Terrain3D e do GUT declara suporte a Godot 4.8 antes de importar; se não declarar, registrar em `PATCH-UPDATE.MD` e usar o AssetLib da versão do editor.

### 1.3. Dependências Python & CLI
```powershell
pip install numpy pillow scipy
```
Confirme no PATH: `blender --version`, `godot --version`, `ffmpeg -version`, `python --version`.
> **PATH nesta máquina (Spike S0.1 da Sprint `01.0`):** adicionar `C:\Program Files\Blender Foundation\Blender 5.3` ao PATH de usuário (hoje o `blender` **não** resolve sozinho; o `godot` já resolve 4.8 via shim `C:\Users\eders\bin\godot.cmd`). Reabrir terminais após ajustar. Critério: `blender --version` → `Blender 5.3.0` e `godot --version` → `4.8.stable...`.

---

## 2. `tools/gen_textures.py` — TEXTURAS 2D CARTOON NOIR (NEON URBANO + GÓTICO TROPICAL)

Gera mapas *tileáveis* (`512x512`) de **Albedo**, **Normal** (Sobel) e **Roughness** com quantização cinematográfica, **preto absoluto nas sombras**, **hachuras de nanquim 2D (`cross-hatching`)**, acentos **neon cyberpunk** (`osasco_neon_wall`, `cobble_road`, `lab_tile`) e **gótico tropical** (`gothic_plaster`, `foliage_atlantic`, `forest_mud`).

```python
#!/usr/bin/env python3
"""
tools/gen_textures.py
Uso:
  python tools/gen_textures.py --all --out assets/textures --size 512
"""
import argparse
import os
import numpy as np
from PIL import Image


def tileable_fbm(size: int, octaves: int = 5, base_res: int = 4, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total_amp = 0.0
    for i in range(octaves):
        grid_res = min(size, base_res * (2 ** i))
        noise_small = rng.random((grid_res, grid_res), dtype=np.float32)
        padded = np.pad(noise_small, 2, mode="wrap")
        img = Image.fromarray((padded * 255.0).astype(np.uint8), mode="L")
        scale = size / grid_res
        up_size = int(round((grid_res + 4) * scale))
        up = np.asarray(img.resize((up_size, up_size), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0
        crop_offset = int(round(2 * scale))
        layer = up[crop_offset:crop_offset + size, crop_offset:crop_offset + size]
        if layer.shape != (size, size):
            layer = np.asarray(
                Image.fromarray((layer * 255.0).astype(np.uint8)).resize((size, size), Image.Resampling.BILINEAR),
                dtype=np.float32,
            ) / 255.0
        acc += layer * amp
        total_amp += amp
        amp *= 0.5
    acc /= max(total_amp, 1e-6)
    return np.clip((acc - acc.min()) / max(acc.max() - acc.min(), 1e-6), 0.0, 1.0)


def height_to_normal(height: np.ndarray, strength: float = 5.2) -> np.ndarray:
    p = np.pad(height, 1, mode="wrap")
    dx = ((p[:-2, 2:] + 2.0 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[1:-1, :-2] + p[2:, :-2])) * strength
    dy = ((p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2.0 * p[:-2, 1:-1] + p[:-2, 2:])) * strength
    nx, ny, nz = -dx, -dy, np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    rgb = np.stack([(nx / norm) * 0.5 + 0.5, (ny / norm) * 0.5 + 0.5, (nz / norm) * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def apply_noir_european_ink(base: np.ndarray, height: np.ndarray, size: int, mood: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Aplica estética 2D europeia / Wolf Among Us / Gotham / Bloodstained:
    - Bandas cinematográficas + sombras profundas em preto absoluto
    - Hachuras de nanquim nos vales
    - Realce de borda de caneta + color grading (cyberpunk neon / gótico tropical)
    """
    y_idx, x_idx = np.mgrid[0:size, 0:size]
    hatch1 = (((x_idx + y_idx) % 8) < 2).astype(np.float32)
    hatch2 = (((x_idx - y_idx) % 14) < 1).astype(np.float32)
    ink = np.clip(hatch1 * 0.6 + hatch2 * 0.5, 0.0, 1.0)

    quant = np.floor(base * 5.0) / 5.0
    styled = base * 0.40 + quant * 0.60

    shadow_mask = np.clip((0.40 - height) * 3.4, 0.0, 1.0)[..., None]
    # Preto quase absoluto nos sulcos e sombras pintadas
    styled = styled * (1.0 - shadow_mask * 0.85)
    styled = styled * (1.0 - shadow_mask * ink[..., None] * 0.88)

    if mood == "cyberpunk":
        styled[..., 2] = np.clip(styled[..., 2] * 1.20 + shadow_mask[..., 0] * 0.02, 0.0, 1.0)
        styled[..., 0] = np.clip(styled[..., 0] * 1.06, 0.0, 1.0)
    elif mood == "tropical":
        styled[..., 1] = np.clip(styled[..., 1] * 1.16, 0.0, 1.0)
        styled[..., 2] = np.clip(styled[..., 2] * 1.08, 0.0, 1.0)
        styled[..., 0] = np.clip(styled[..., 0] * 0.88, 0.0, 1.0)
    elif mood == "gothic":
        # Contraste carmesim/ferrugem sombrio (Casarão / Catacumbas / Bloodstained)
        styled[..., 0] = np.clip(styled[..., 0] * 1.12, 0.0, 1.0)
        styled[..., 2] = np.clip(styled[..., 2] * 1.05, 0.0, 1.0)

    gx = np.abs(np.roll(height, -1, axis=1) - height)
    gy = np.abs(np.roll(height, -1, axis=0) - height)
    edge = np.clip((gx + gy - 0.045) * 15.0, 0.0, 1.0)[..., None]
    styled = styled * (1.0 - edge * 0.80)
    return np.clip(styled, 0.0, 1.0), height


def generate_preset(preset: str, size: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    fbm1 = tileable_fbm(size, octaves=5, base_res=4, seed=seed)
    fbm2 = tileable_fbm(size, octaves=4, base_res=8, seed=seed + 101)
    y_idx, x_idx = np.mgrid[0:size, 0:size]
    mood = "tropical"

    if preset == "concrete_mold":
        height = 0.65 * fbm1 + 0.35 * fbm2
        mold = np.clip((fbm2 - 0.54) * 3.0, 0.0, 1.0)
        base = np.stack([
            0.30 + 0.16 * fbm1 - 0.14 * mold,
            0.33 + 0.15 * fbm1 - 0.03 * mold,
            0.34 + 0.14 * fbm1 - 0.12 * mold,
        ], axis=-1)
        rough = np.clip(0.84 - 0.35 * mold + 0.1 * fbm2, 0.22, 0.98)

    elif preset == "osasco_neon_wall":
        # Concreto urbano escuro contemporâneo com faixas de tinta/grafite vibrante
        mood = "cyberpunk"
        panel_seam = (((x_idx % (size // 4)) < 3) | ((y_idx % (size // 2)) < 3)).astype(np.float32)
        graffiti = np.clip((fbm2 - 0.62) * 5.0, 0.0, 1.0)
        height = (1.0 - panel_seam) * (0.55 + 0.35 * fbm1) + panel_seam * 0.15
        base = np.stack([
            0.14 + 0.10 * fbm1 + 0.55 * graffiti,
            0.15 + 0.10 * fbm1 + 0.10 * graffiti,
            0.20 + 0.12 * fbm1 + 0.68 * graffiti,
        ], axis=-1)
        rough = np.clip(0.70 - 0.25 * panel_seam, 0.25, 0.95)

    elif preset == "gothic_plaster":
        # Reboco antigo descascado para Casarão do Morro Velho e Criptas
        mood = "gothic"
        peel = np.clip((fbm1 - 0.52) * 3.5, 0.0, 1.0)
        height = 0.6 * fbm2 + 0.4 * peel
        base = np.stack([
            0.36 * (1.0 - peel) + 0.24 * peel,
            0.30 * (1.0 - peel) + 0.16 * peel,
            0.28 * (1.0 - peel) + 0.15 * peel,
        ], axis=-1)
        rough = np.clip(0.82 + 0.12 * peel, 0.4, 0.98)

    elif preset == "brick_railway":
        mood = "gothic"
        rows, cols = 8, 4
        bh, bw = size // rows, size // cols
        row_id = y_idx // bh
        x_shifted = (x_idx + (row_id % 2) * (bw // 2)) % size
        mortar = (((y_idx % bh) < 3) | ((x_shifted % bw) < 3)).astype(np.float32)
        height = (1.0 - mortar) * (0.65 + 0.35 * fbm1) + mortar * (0.18 + 0.15 * fbm2)
        bvar = ((row_id * 17 + (x_shifted // bw) * 31) % 7) / 25.0
        base = np.stack([
            (1.0 - mortar) * (0.45 + bvar + 0.12 * fbm1) + mortar * 0.18,
            (1.0 - mortar) * (0.19 + bvar * 0.5 + 0.08 * fbm1) + mortar * 0.18,
            (1.0 - mortar) * (0.17 + 0.06 * fbm1) + mortar * 0.20,
        ], axis=-1)
        rough = np.clip(0.76 + 0.18 * mortar + 0.08 * fbm2, 0.4, 0.98)

    elif preset == "rusted_iron":
        mood = "gothic"
        streaks = tileable_fbm(size, octaves=5, base_res=2, seed=seed + 7)
        rust = np.clip((fbm1 * 0.6 + streaks * 0.4 - 0.35) * 2.2, 0.0, 1.0)
        height = 0.5 * fbm2 + 0.5 * rust
        base = np.stack([
            0.15 * (1.0 - rust) + 0.50 * rust,
            0.18 * (1.0 - rust) + 0.21 * rust,
            0.22 * (1.0 - rust) + 0.10 * rust,
        ], axis=-1)
        rough = np.clip(0.32 + 0.60 * rust, 0.2, 0.96)

    elif preset == "wood_rotten":
        mood = "gothic"
        grain = np.sin((x_idx / size) * 48.0 * np.pi + fbm1 * 10.0) * 0.5 + 0.5
        plank = ((x_idx % (size // 4)) < 2).astype(np.float32)
        height = grain * 0.6 + fbm2 * 0.4 - plank * 0.38
        base = np.stack([
            0.28 + 0.12 * grain - 0.14 * plank,
            0.19 + 0.09 * grain - 0.10 * plank,
            0.14 + 0.06 * grain - 0.07 * plank,
        ], axis=-1)
        rough = np.clip(0.75 + 0.2 * fbm2, 0.45, 0.98)

    elif preset == "forest_mud":
        mood = "tropical"
        height = 0.7 * fbm1 + 0.3 * fbm2
        puddle = np.clip((0.38 - height) * 4.0, 0.0, 1.0)
        base = np.stack([
            0.14 + 0.10 * fbm2 - 0.08 * puddle,
            0.18 + 0.16 * fbm1 - 0.07 * puddle,
            0.10 + 0.08 * fbm2 - 0.05 * puddle,
        ], axis=-1)
        rough = np.clip(0.88 - 0.75 * puddle, 0.10, 0.98)

    elif preset == "foliage_atlantic":
        mood = "tropical"
        vein = np.abs(np.sin((x_idx / size) * 18.0 * np.pi + fbm1 * 4.0))
        height = 0.5 * fbm1 + 0.5 * vein
        base = np.stack([
            0.05 + 0.06 * fbm2,
            0.26 + 0.24 * fbm1 + 0.10 * vein,
            0.11 + 0.09 * fbm2,
        ], axis=-1)
        rough = np.clip(0.65 + 0.25 * fbm2, 0.3, 0.95)

    elif preset == "lab_tile":
        mood = "cyberpunk"
        tile = size // 8
        grout = (((x_idx % tile) < 2) | ((y_idx % tile) < 2)).astype(np.float32)
        grime = np.clip((fbm1 - 0.48) * 2.4, 0.0, 1.0)
        height = (1.0 - grout) * 0.8 + grout * 0.2 - grime * 0.15
        base = np.stack([
            (1.0 - grout) * (0.50 - 0.26 * grime) + grout * 0.12,
            (1.0 - grout) * (0.64 - 0.20 * grime) + grout * 0.16,
            (1.0 - grout) * (0.66 - 0.22 * grime) + grout * 0.20,
        ], axis=-1)
        rough = np.clip(0.18 + 0.55 * grime + 0.2 * grout, 0.12, 0.95)

    elif preset == "cobble_road":
        mood = "cyberpunk"
        grid_x = np.sin((x_idx / size) * 20.0 * np.pi + fbm2 * 2.0)
        grid_y = np.sin((y_idx / size) * 20.0 * np.pi + fbm1 * 2.0)
        stone = np.clip((grid_x * grid_y + 0.4) * 1.2, 0.0, 1.0)
        height = stone * (0.65 + 0.35 * fbm1)
        base = np.stack([
            0.14 + 0.14 * stone + 0.06 * fbm2,
            0.15 + 0.14 * stone + 0.06 * fbm2,
            0.20 + 0.17 * stone + 0.07 * fbm2,
        ], axis=-1)
        rough = np.clip(0.24 + 0.58 * (1.0 - stone), 0.12, 0.95)

    else:
        raise ValueError(f"Preset desconhecido: {preset}")

    base, height = apply_noir_european_ink(base, height, size, mood=mood)
    albedo_u8 = np.clip(base * 255.0, 0, 255).astype(np.uint8)
    normal_u8 = height_to_normal(height, strength=5.4)
    rough_u8 = np.clip(rough * 255.0, 0, 255).astype(np.uint8)
    return albedo_u8, normal_u8, rough_u8


def main() -> None:
    presets = [
        "concrete_mold", "osasco_neon_wall", "gothic_plaster", "brick_railway",
        "rusted_iron", "wood_rotten", "forest_mud", "foliage_atlantic",
        "lab_tile", "cobble_road",
    ]
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", type=str, default="concrete_mold", choices=presets)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=str, default="assets/textures")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    targets = presets if args.all else [args.preset]
    for idx, name in enumerate(targets):
        albedo, normal, rough = generate_preset(name, args.size, args.seed + idx * 13)
        Image.fromarray(albedo, mode="RGB").save(os.path.join(args.out, f"{name}_albedo.png"))
        Image.fromarray(normal, mode="RGB").save(os.path.join(args.out, f"{name}_normal.png"))
        Image.fromarray(rough, mode="L").save(os.path.join(args.out, f"{name}_roughness.png"))
        print(f"[TEXTURE NOIR OK] {name} ({args.size}x{args.size})")


if __name__ == "__main__":
    main()
```

---

## 3. `tools/gen_terrain.py` — TERRENOS DA SERRA & CIDADE PARA `Terrain3D`

Gera **Heightmap 16-bit (`513x513`)**, **Splatmap RGB** e **`_meta.json`** com pontos seguros para as **5 zonas principais (`z01_cidade_osasco`, `z02_morro_velho`, `z03_estacao`, `z04_mata_catacumbas`, `z05_usina_atlantica`)**.

```python
#!/usr/bin/env python3
"""
tools/gen_terrain.py
Uso:
  python tools/gen_terrain.py --all --out assets/terrain --size 513
"""
import argparse
import json
import os
import numpy as np
from PIL import Image


def fbm_2d(size: int, octaves: int = 6, base_res: int = 4, seed: int = 1986) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    for i in range(octaves):
        res = min(size, base_res * (2 ** i))
        grid = rng.random((res, res), dtype=np.float32)
        up = np.asarray(
            Image.fromarray((grid * 255.0).astype(np.uint8), mode="L").resize((size, size), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        acc += up * amp
        total += amp
        amp *= 0.5
    acc /= max(total, 1e-6)
    return (acc - acc.min()) / max(acc.max() - acc.min(), 1e-6)


def generate_zone_terrain(zone: str, size: int, world_size: float, max_height: float, seed: int, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    y_i, x_i = np.mgrid[0:size, 0:size]
    nx = (x_i / (size - 1)) * 2.0 - 1.0
    ny = (y_i / (size - 1)) * 2.0 - 1.0

    fbm = fbm_2d(size, octaves=6, base_res=4, seed=seed)
    ridge = 1.0 - np.abs(fbm * 2.0 - 1.0)
    dist_center = np.sqrt(nx * nx + ny * ny)
    road_curve_x = 0.14 * np.sin(ny * 3.2)
    road_mask = np.clip(1.0 - (np.abs(nx - road_curve_x) / 0.07), 0.0, 1.0)

    if zone == "z01_cidade_osasco":
        # Centro urbano plano estilo Osasco-SP cercado pelos morros sombrios da Serra
        hills = np.clip((dist_center - 0.30) * 1.45, 0.0, 1.0) ** 1.6
        h = 0.18 + hills * (0.45 * fbm + 0.35 * ridge) + 0.015 * fbm
        flat_city = np.clip(1.0 - dist_center / 0.34, 0.0, 1.0)
        h = h * (1.0 - flat_city * 0.94) + 0.18 * (flat_city * 0.94)
        h = h * (1.0 - road_mask * 0.9) + 0.18 * (road_mask * 0.9)
        flat_radius = 0.28
    elif zone == "z02_morro_velho":
        # Colina isolada com platô no topo para o Antigo Casarão do Morro Velho
        slope_hill = np.clip(1.0 - dist_center * 0.85, 0.0, 1.0)
        plateau = np.clip(1.0 - dist_center / 0.20, 0.0, 1.0)
        h = 0.15 + slope_hill * 0.32 + 0.12 * fbm
        h = h * (1.0 - plateau * 0.9) + 0.42 * (plateau * 0.9)
        h = h * (1.0 - road_mask * 0.5) + 0.28 * (road_mask * 0.5)
        flat_radius = 0.18
    elif zone == "z03_estacao":
        # Corredor ferroviário Leste-Oeste estilo Paranapiacaba com taludes íngremes
        corridor = np.clip(1.0 - np.abs(ny) / 0.26, 0.0, 1.0)
        h = 0.20 + (1.0 - corridor) * (0.55 * ridge + 0.25 * fbm)
        road_mask = corridor * 0.72
        flat_radius = 0.24
    elif zone == "z04_mata_catacumbas":
        # Selva fechada com depressão para entrada das galerias fluviais e catacumbas
        h = 0.22 + 0.55 * ridge + 0.20 * fbm
        h = h * (1.0 - road_mask * 0.7) + 0.24 * (road_mask * 0.7)
        flat_radius = 0.14
    else:  # z05_usina_atlantica
        # Vale com barragem/depressão alagada e paredes da Serra do Mar
        valley = np.clip(dist_center / 0.45, 0.0, 1.0)
        h = 0.14 + valley * (0.55 * ridge + 0.25 * fbm)
        h = h * (1.0 - road_mask * 0.65) + 0.20 * (road_mask * 0.65)
        flat_radius = 0.22

    h = np.clip(h, 0.0, 1.0)
    h16 = (h * 65535.0).astype(np.uint16)
    Image.fromarray(h16).save(os.path.join(out_dir, f"{zone}_height16.png"))  # Pillow 13: mode="I;16" explicito quebra no fromarray (Spike S0.4)

    gy, gx = np.gradient(h)
    slope = np.clip(np.sqrt(gx * gx + gy * gy) * 18.0, 0.0, 1.0)
    rock = np.clip((slope - 0.30) * 2.5, 0.0, 1.0)
    road = road_mask * (1.0 - rock)
    mud = np.clip(1.0 - road - rock, 0.0, 1.0)
    splat = np.stack([mud, road, rock], axis=-1)
    Image.fromarray((np.clip(splat, 0.0, 1.0) * 255.0).astype(np.uint8), mode="RGB").save(
        os.path.join(out_dir, f"{zone}_splat.png")
    )

    rng = np.random.default_rng(seed + 500)
    trees: list[dict[str, float]] = []
    for _ in range(420):
        px = int(rng.integers(12, size - 12))
        py = int(rng.integers(12, size - 12))
        if road_mask[py, px] > 0.15 or slope[py, px] > 0.55 or dist_center[py, px] < flat_radius:
            continue
        wx = (px / (size - 1) - 0.5) * world_size
        wz = (py / (size - 1) - 0.5) * world_size
        wy = float(h[py, px]) * max_height
        trees.append({
            "x": round(wx, 2),
            "y": round(wy, 2),
            "z": round(wz, 2),
            "scale": round(float(rng.uniform(0.85, 1.50)), 2),
            "rot_y": round(float(rng.uniform(0.0, 6.28)), 2),
        })

    meta = {
        "zone": zone,
        "world_size": world_size,
        "max_height": max_height,
        "center_y": round(float(h[size // 2, size // 2]) * max_height, 3),
        "tree_spawns": trees,
    }
    with open(os.path.join(out_dir, f"{zone}_meta.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, indent=2)
    print(f"[TERRAIN OK] {zone}: height16 + splat + {len(trees)} árvores mapeadas")


def main() -> None:
    zones = ["z01_cidade_osasco", "z02_morro_velho", "z03_estacao", "z04_mata_catacumbas", "z05_usina_atlantica"]
    parser = argparse.ArgumentParser()
    parser.add_argument("--zone", type=str, default="z01_cidade_osasco", choices=zones)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=str, default="assets/terrain")
    parser.add_argument("--size", type=int, default=513)
    parser.add_argument("--world-size", type=float, default=256.0)
    parser.add_argument("--max-height", type=float, default=28.0)
    parser.add_argument("--seed", type=int, default=1986)
    args = parser.parse_args()

    targets = zones if args.all else [args.zone]
    for idx, z in enumerate(targets):
        generate_zone_terrain(z, args.size, args.world_size, args.max_height, args.seed + idx * 77, args.out)


if __name__ == "__main__":
    main()
```

---

## 4. `tools/gen_flora.py` — MATA ATLÂNTICA (`Sapling Tree Gen` + Fallback Orgânico)

Gera árvores nativas da Serra do Mar e samambaias para `MultiMeshInstance3D` (usando `Sapling Tree Gen` ou fallback ramificado determinístico).

```python
#!/usr/bin/env python3
"""
tools/gen_flora.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_flora.py -- --out assets/models/flora --tex assets/textures
"""
import argparse
import math
import os
import random
import sys
import bpy
import bmesh
from mathutils import Vector


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=str, default="assets/models/flora")
    parser.add_argument("--tex", type=str, default="assets/textures")
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat_factory(name: str, color: tuple[float, float, float, float], roughness: float, tex_dir: str, prefix: str):
    def _create() -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        if not mat.use_nodes:
            mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.25
        albedo_p = os.path.abspath(os.path.join(tex_dir, f"{prefix}_albedo.png"))
        if os.path.exists(albedo_p):
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(albedo_p)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        return mat
    return _create


def try_sapling_tree(seed: int) -> bool:
    try:
        import addon_utils
        addon_utils.enable("bl_ext.blender_org.sapling_tree_gen", default_set=False, persistent=False)
    except Exception:
        pass
    if not hasattr(bpy.ops.curve, "tree_add"):
        return False
    try:
        bpy.ops.curve.tree_add(
            do_update=True, bevel=True, bevelRes=2, resU=2, levels=3,
            length=(1.0, 0.45, 0.55, 0.35), branches=(0, 18, 12, 6),
            seed=seed, showLeaves=True, leaves=14, leafScale=0.45,
        )
        bpy.ops.object.select_all(action="SELECT")
        for obj in list(bpy.context.selected_objects):
            if obj.type == "CURVE":
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.convert(target="MESH")
        return True
    except Exception:
        return False


def build_organic_fallback_tree(seed: int, mat_bark_fn, mat_leaf_fn) -> None:
    rng = random.Random(seed)
    mat_bark = mat_bark_fn()
    mat_leaf = mat_leaf_fn()

    mesh = bpy.data.meshes.new("TreeMesh")
    obj = bpy.data.objects.new("TreeAtlantic", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_bark)
    obj.data.materials.append(mat_leaf)

    bm = bmesh.new()
    canopy_centers: list[tuple[Vector, float]] = []

    def grow_branch(start: Vector, direction: Vector, length: float, radius: float, depth: int) -> None:
        steps = 4
        curr = start.copy()
        prev_ring = None
        for s in range(steps + 1):
            t = s / float(steps)
            r = radius * (1.0 - 0.45 * t)
            ring = []
            up = Vector((0, 0, 1)) if abs(direction.z) < 0.9 else Vector((1, 0, 0))
            side1 = direction.cross(up).normalized()
            side2 = direction.cross(side1).normalized()
            segs = 6 if depth == 0 else 5
            for k in range(segs):
                ang = (k / float(segs)) * 2.0 * math.pi
                ring.append(bm.verts.new(curr + (side1 * math.cos(ang) + side2 * math.sin(ang)) * r))
            if prev_ring is not None:
                for k in range(segs):
                    nk = (k + 1) % segs
                    f = bm.faces.new((prev_ring[k], prev_ring[nk], ring[nk], ring[k]))
                    f.material_index = 0
            prev_ring = ring
            drift = Vector((rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18), rng.uniform(0.0, 0.15)))
            direction = (direction + drift).normalized()
            curr = curr + direction * (length / steps)

        if depth < 2:
            for _ in range(3 if depth == 0 else 2):
                new_dir = (direction + Vector((rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0.1, 0.6)))).normalized()
                grow_branch(curr - direction * 0.25, new_dir, length * 0.68, radius * 0.55, depth + 1)
        else:
            canopy_centers.append((curr, rng.uniform(1.0, 1.65)))

    grow_branch(Vector((0, 0, 0)), Vector((0, 0, 1)), rng.uniform(4.2, 5.8), 0.35, 0)

    for center, rad in canopy_centers:
        for _ in range(3):
            offset = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.5)))
            ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rad * rng.uniform(0.65, 1.0))
            for v in ret["verts"]:
                v.co.x *= 1.25
                v.co.y *= 1.25
                v.co.z *= 0.65
                v.co += center + offset
            for f in set(f for v in ret["verts"] for f in v.link_faces):
                f.material_index = 1

    bm.to_mesh(mesh)
    bm.free()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")


def build_fern_clump(out_path: str, mat_leaf_fn) -> None:
    reset_scene()
    mat_leaf = mat_leaf_fn()
    mesh = bpy.data.meshes.new("FernMesh")
    obj = bpy.data.objects.new("FernAtlantic", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_leaf)

    bm = bmesh.new()
    for i in range(7):
        ang = (i / 7.0) * 2.0 * math.pi
        v0 = bm.verts.new((0, 0, 0.05))
        v1 = bm.verts.new((math.cos(ang - 0.25) * 0.55, math.sin(ang - 0.25) * 0.55, 0.45))
        v2 = bm.verts.new((math.cos(ang) * 1.1, math.sin(ang) * 1.1, 0.18))
        v3 = bm.verts.new((math.cos(ang + 0.25) * 0.55, math.sin(ang + 0.25) * 0.55, 0.45))
        bm.faces.new((v0, v1, v2, v3))

    bm.to_mesh(mesh)
    bm.free()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(out_path), export_format="GLB", export_apply=True)
    print(f"[FLORA GLB OK] {out_path}")


def main() -> None:
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)
    mat_bark_fn = make_mat_factory("M_Bark", (0.16, 0.13, 0.10, 1.0), 0.92, args.tex, "wood_rotten")
    mat_leaf_fn = make_mat_factory("M_Leaf", (0.08, 0.24, 0.12, 1.0), 0.78, args.tex, "foliage_atlantic")

    for variant in range(1, 4):
        reset_scene()
        used_sapling = try_sapling_tree(seed=100 + variant * 17)
        if not used_sapling:
            build_organic_fallback_tree(100 + variant * 17, mat_bark_fn, mat_leaf_fn)
        else:
            for obj in bpy.context.scene.objects:
                if obj.type == "MESH" and len(obj.data.materials) == 0:
                    obj.data.materials.append(mat_bark_fn())
        out_path = os.path.abspath(os.path.join(args.out, f"tree_atlantic_v{variant}.glb"))
        bpy.ops.export_scene.gltf(filepath=out_path, export_format="GLB", export_apply=True)
        print(f"[FLORA GLB OK ({'Sapling' if used_sapling else 'OrganicFallback'})] {out_path}")

    build_fern_clump(os.path.join(args.out, "fern_atlantic.glb"), mat_leaf_fn)


if __name__ == "__main__":
    main()
```

---

## 5. `tools/gen_architecture.py` — ARQUITETURA REAL (OSASCO NEON, CASARÃO, FERROVIA, CATACUMBAS & USINA ATLÂNTICA)

Gera todos os prédios, locomotivas, móveis narrativos, criptas e estruturas *sci-fi* da Usina Atlântica em `.glb`, respeitando a regra anti-`PATCH-001` (fábricas de material após `reset_scene()`) e suporte nativo a Blender 5.3.

```python
#!/usr/bin/env python3
"""
tools/gen_architecture.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_architecture.py -- --kit all --out assets/models/kits --tex assets/textures
"""
import argparse
import math
import os
import sys
import bpy
import bmesh


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=str, default="all", choices=["all", "cidade_osasco", "casarao_morro", "ferrovia", "galeria_catacumba", "usina_atlantica"])
    parser.add_argument("--out", type=str, default="assets/models/kits")
    parser.add_argument("--tex", type=str, default="assets/textures")
    return parser.parse_args(argv)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat_factory(
    name: str,
    color: tuple[float, float, float, float],
    roughness: float,
    metallic: float,
    tex_dir: str = "",
    tex_prefix: str = "",
    emission: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
):
    def _create() -> bpy.types.Material:
        mat = bpy.data.materials.new(name=name)
        if not mat.use_nodes:
            mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.30
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Strength"].default_value = emission_strength

        if tex_prefix and tex_dir:
            for suffix, slot, non_col in (
                ("_albedo.png", "Base Color", False),
                ("_roughness.png", "Roughness", True),
                ("_normal.png", "Normal", True),
            ):
                p = os.path.abspath(os.path.join(tex_dir, tex_prefix + suffix))
                if not os.path.exists(p):
                    continue
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = bpy.data.images.load(p)
                if non_col:
                    tex.image.colorspace_settings.name = "Non-Color"
                if slot == "Normal":
                    nn = nt.nodes.new("ShaderNodeNormalMap")
                    nn.inputs["Strength"].default_value = 0.9
                    nt.links.new(tex.outputs["Color"], nn.inputs["Color"])
                    nt.links.new(nn.outputs["Normal"], bsdf.inputs["Normal"])
                else:
                    nt.links.new(tex.outputs["Color"], bsdf.inputs[slot])
        return mat
    return _create


def add_box(bm: bmesh.types.BMesh, center: tuple[float, float, float], size: tuple[float, float, float], mat_idx: int = 0) -> None:
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x = v.co.x * size[0] + center[0]
        v.co.y = v.co.y * size[1] + center[1]
        v.co.z = v.co.z * size[2] + center[2]
    for f in set(f for v in verts for f in v.link_faces):
        f.material_index = mat_idx


def add_gable_roof(bm: bmesh.types.BMesh, width: float, depth: float, z_base: float, height: float, mat_idx: int = 1) -> None:
    hw, hd = width * 0.5, depth * 0.5
    v1, v2 = bm.verts.new((-hw, -hd, z_base)), bm.verts.new((hw, -hd, z_base))
    v3, v4 = bm.verts.new((hw, hd, z_base)), bm.verts.new((-hw, hd, z_base))
    r1, r2 = bm.verts.new((0.0, -hd, z_base + height)), bm.verts.new((0.0, hd, z_base + height))
    for verts in ((v1, v2, r1), (v3, v4, r2), (v1, r1, r2, v4), (v2, v3, r2, r1), (v1, v4, v3, v2)):
        f = bm.faces.new(verts)
        f.material_index = mat_idx


def build_and_export(name: str, mat_factories: list, builder_fn, filepath: str) -> None:
    reset_scene()
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for mf in mat_factories:
        obj.data.materials.append(mf())
    bm = bmesh.new()
    builder_fn(bm)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")

    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(filepath), export_format="GLB", use_selection=True, export_apply=True)
    print(f"[ARCH GLB OK] {filepath}")


def build_cidade_osasco(out_dir: str, tex_dir: str) -> None:
    m_wall = make_mat_factory("M_Osasco", (0.18, 0.19, 0.24, 1.0), 0.72, 0.0, tex_dir, "osasco_neon_wall")
    m_brick = make_mat_factory("M_Brick", (0.38, 0.18, 0.16, 1.0), 0.85, 0.0, tex_dir, "brick_railway")
    m_iron = make_mat_factory("M_Iron", (0.14, 0.14, 0.16, 1.0), 0.50, 0.8, tex_dir, "rusted_iron")
    m_cyan = make_mat_factory("M_NeonCyan", (0.05, 0.95, 0.92, 1.0), 0.15, 0.0, emission=(0.05, 0.95, 0.92, 1.0), emission_strength=3.0)
    m_mag = make_mat_factory("M_NeonMag", (0.96, 0.12, 0.58, 1.0), 0.15, 0.0, emission=(0.96, 0.12, 0.58, 1.0), emission_strength=2.8)
    m_amber = make_mat_factory("M_Amber", (1.0, 0.70, 0.25, 1.0), 0.20, 0.0, emission=(1.0, 0.70, 0.25, 1.0), emission_strength=2.0)

    def hotel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.25), (11.2, 8.8, 0.5), 2)
        add_box(bm, (0, 0.2, 3.4), (10.6, 7.8, 5.8), 0)
        add_box(bm, (0, 0.2, 6.45), (11.0, 8.2, 0.35), 2)
        add_box(bm, (0, -3.9, 2.85), (4.2, 1.2, 0.22), 2)
        add_box(bm, (0, -4.52, 2.85), (4.0, 0.08, 0.16), 3)
        add_box(bm, (0, -3.72, 1.5), (1.5, 0.15, 2.4), 2)
        add_box(bm, (-3.1, -3.75, 4.4), (0.55, 0.18, 2.2), 4)
        for z_l in (1.9, 4.4):
            for wx in (-3.2, -1.6, 1.6, 3.2):
                add_box(bm, (wx, -3.72, z_l), (1.05, 0.14, 1.15), 2)
                add_box(bm, (wx, -3.76, z_l), (0.85, 0.06, 0.95), 5)
    build_and_export("osasco_hotel_neon", [m_wall, m_brick, m_iron, m_cyan, m_mag, m_amber], hotel, os.path.join(out_dir, "cidade_osasco", "osasco_hotel_neon.glb"))

    def shop(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.2), (8.2, 6.8, 0.4), 2)
        add_box(bm, (0, 0.2, 2.2), (7.8, 6.0, 3.6), 0)
        add_box(bm, (0, 0.2, 4.1), (8.2, 6.4, 0.28), 2)
        add_box(bm, (0, -2.85, 1.55), (4.4, 0.12, 1.9), 3)
        add_box(bm, (0, -2.92, 3.25), (3.8, 0.16, 0.45), 4)
    build_and_export("osasco_shop_neon", [m_wall, m_brick, m_iron, m_cyan, m_mag], shop, os.path.join(out_dir, "cidade_osasco", "osasco_shop_neon.glb"))

    def house(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.25), (7.4, 7.6, 0.5), 2)
        add_box(bm, (0, 0.4, 2.1), (6.6, 5.4, 3.2), 1)
        add_gable_roof(bm, 7.6, 6.4, 3.7, 1.7, 2)
        add_box(bm, (0, -2.85, 0.45), (6.8, 1.6, 0.18), 1)
        add_box(bm, (0, -2.32, 1.6), (1.1, 0.12, 2.2), 2)
        for wx in (-2.0, 2.0):
            add_box(bm, (wx, -2.34, 2.0), (0.95, 0.10, 0.95), 5)
    build_and_export("house_paranapiacaba", [m_wall, m_brick, m_iron, m_cyan, m_mag, m_amber], house, os.path.join(out_dir, "cidade_osasco", "house_paranapiacaba.glb"))

    def lamp(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.2), (0.4, 0.4, 0.4), 0)
        add_box(bm, (0, 0, 2.4), (0.14, 0.14, 4.4), 0)
        add_box(bm, (0, 0.5, 4.5), (0.10, 1.0, 0.10), 0)
        add_box(bm, (0, 0.9, 4.35), (0.30, 0.45, 0.16), 1)
    build_and_export("streetlamp_neon", [m_iron, m_cyan], lamp, os.path.join(out_dir, "cidade_osasco", "streetlamp_neon.glb"))

    def fence(bm: bmesh.types.BMesh) -> None:
        for x in (-1.8, -0.6, 0.6, 1.8):
            add_box(bm, (x, 0, 0.8), (0.12, 0.12, 1.6), 0)
        add_box(bm, (0, 0, 0.5), (4.0, 0.08, 0.12), 0)
        add_box(bm, (0, 0, 1.25), (4.0, 0.08, 0.12), 0)
    build_and_export("fence_4m", [m_iron], fence, os.path.join(out_dir, "cidade_osasco", "fence_4m.glb"))


def build_casarao_morro(out_dir: str, tex_dir: str) -> None:
    m_plaster = make_mat_factory("M_Plaster", (0.34, 0.28, 0.26, 1.0), 0.88, 0.0, tex_dir, "gothic_plaster")
    m_wood = make_mat_factory("M_Wood", (0.24, 0.16, 0.11, 1.0), 0.85, 0.0, tex_dir, "wood_rotten")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.14, 0.12, 1.0), 0.55, 0.75, tex_dir, "rusted_iron")
    m_bone = make_mat_factory("M_Bone", (0.72, 0.68, 0.58, 1.0), 0.75, 0.0)
    m_spark = make_mat_factory("M_Spark", (1.0, 0.45, 0.10, 1.0), 0.2, 0.0, emission=(1.0, 0.45, 0.10, 1.0), emission_strength=3.0)

    def mansion(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.15), (12.4, 12.4, 0.3), 1)
        add_box(bm, (-6.0, 0, 2.2), (0.35, 12.0, 4.4), 0)
        add_box(bm, (6.0, 0, 2.2), (0.35, 12.0, 4.4), 0)
        add_box(bm, (0, 6.0, 2.2), (12.4, 0.35, 4.4), 0)
        add_box(bm, (-3.6, -6.0, 2.2), (5.0, 0.35, 4.4), 0)
        add_box(bm, (3.6, -6.0, 2.2), (5.0, 0.35, 4.4), 0)
        add_box(bm, (0.0, -6.0, 3.65), (2.4, 0.35, 1.5), 0)
        add_box(bm, (-1.8, 1.5, 2.2), (0.25, 8.5, 4.4), 1)
        add_box(bm, (2.2, 2.2, 2.2), (7.6, 0.25, 4.4), 1)
        add_gable_roof(bm, 13.0, 13.0, 4.4, 3.2, 2)
        for cx in (-4.8, -1.8, 1.8, 4.8):
            add_box(bm, (cx, -7.4, 2.0), (0.24, 0.24, 4.0), 1)
        add_box(bm, (0, -6.8, 4.15), (12.4, 2.0, 0.25), 2)
    build_and_export("mansion_morro_velho", [m_plaster, m_wood, m_iron], mansion, os.path.join(out_dir, "casarao_morro", "mansion_morro_velho.glb"))

    def painting(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0), (1.3, 0.08, 1.6), 1)
        add_box(bm, (0, -0.05, 0), (1.05, 0.03, 1.35), 0)
    build_and_export("mansion_hidden_painting", [m_plaster, m_wood], painting, os.path.join(out_dir, "casarao_morro", "mansion_hidden_painting.glb"))

    def knife(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.08), (0.04, 0.14, 0.04), 1)
        add_box(bm, (0, 0.16, 0.08), (0.02, 0.22, 0.05), 2)
    build_and_export("mansion_crime_knife", [m_plaster, m_wood, m_iron], knife, os.path.join(out_dir, "casarao_morro", "mansion_crime_knife.glb"))

    def skeleton(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.12), (0.35, 0.55, 0.18), 0)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.14)
        add_box(bm, (-0.12, -0.55, 0.06), (0.08, 0.65, 0.08), 0)
        add_box(bm, (0.12, -0.55, 0.06), (0.08, 0.65, 0.08), 0)
    build_and_export("mansion_skeleton_prop", [m_bone], skeleton, os.path.join(out_dir, "casarao_morro", "mansion_skeleton_prop.glb"))

    def fuse_fire(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 1.3), (0.65, 0.18, 0.85), 0)
        add_box(bm, (0, -0.10, 1.15), (0.35, 0.06, 0.35), 1)
    build_and_export("mansion_fuse_spark", [m_iron, m_spark], fuse_fire, os.path.join(out_dir, "casarao_morro", "mansion_fuse_spark.glb"))


def build_ferrovia(out_dir: str, tex_dir: str) -> None:
    m_brick = make_mat_factory("M_Brick", (0.4, 0.2, 0.16, 1.0), 0.85, 0.0, tex_dir, "brick_railway")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.15, 0.13, 1.0), 0.52, 0.8, tex_dir, "rusted_iron")
    m_wood = make_mat_factory("M_Wood", (0.25, 0.18, 0.12, 1.0), 0.85, 0.0, tex_dir, "wood_rotten")
    m_headlight = make_mat_factory("M_Headlight", (1.0, 0.82, 0.45, 1.0), 0.15, 0.0, emission=(1.0, 0.82, 0.45, 1.0), emission_strength=1.5)

    def station(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.4), (8.0, 5.2, 0.8), 0)
        for px in (-3.5, 0.0, 3.5):
            add_box(bm, (px, -2.1, 2.4), (0.22, 0.22, 3.2), 1)
            add_box(bm, (px, 2.1, 2.4), (0.22, 0.22, 3.2), 1)
            add_box(bm, (px, 0.0, 3.9), (0.16, 4.4, 0.18), 1)
        add_gable_roof(bm, 8.4, 5.8, 4.0, 1.4, 2)
    build_and_export("station_canopy_8m", [m_brick, m_iron, m_wood], station, os.path.join(out_dir, "ferrovia", "station_canopy_8m.glb"))

    def overpass(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-4.6, 0, 2.3), (0.4, 2.2, 4.6), 0)
        add_box(bm, (4.6, 0, 2.3), (0.4, 2.2, 4.6), 0)
        add_box(bm, (0, 0, 4.5), (9.6, 2.2, 0.25), 0)
        add_box(bm, (0, -1.05, 5.15), (9.6, 0.08, 1.1), 0)
        add_box(bm, (0, 1.05, 5.15), (9.6, 0.08, 1.1), 0)
    build_and_export("overpass_bridge", [m_iron], overpass, os.path.join(out_dir, "ferrovia", "overpass_bridge.glb"))

    def rail(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-0.72, 0, 0.1), (0.10, 4.0, 0.16), 0)
        add_box(bm, (0.72, 0, 0.1), (0.10, 4.0, 0.16), 0)
        for y in (-1.5, -0.75, 0.0, 0.75, 1.5):
            add_box(bm, (0, y, 0.04), (2.2, 0.24, 0.08), 1)
    build_and_export("rail_track_4m", [m_iron, m_wood], rail, os.path.join(out_dir, "ferrovia", "rail_track_4m.glb"))

    def wagon(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.55), (2.9, 8.0, 0.22), 0)
        add_box(bm, (0, 0, 1.95), (2.75, 7.6, 2.6), 1)
        add_gable_roof(bm, 2.95, 7.8, 3.25, 0.45, 0)
        add_box(bm, (-1.42, 0, 1.9), (0.10, 2.1, 2.3), 0)
        add_box(bm, (1.42, 0, 1.9), (0.10, 2.1, 2.3), 0)
        for wy in (-3.0, -1.8, 1.8, 3.0):
            add_box(bm, (-0.85, wy, 0.25), (0.18, 0.7, 0.5), 0)
            add_box(bm, (0.85, wy, 0.25), (0.18, 0.7, 0.5), 0)
    build_and_export("cargo_wagon_sealed", [m_iron, m_wood], wagon, os.path.join(out_dir, "ferrovia", "cargo_wagon_sealed.glb"))

    def locomotive(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.65), (2.8, 9.2, 0.35), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.05, radius2=1.05, depth=5.2)
        for v in ret["verts"]:
            v.co.y, v.co.z = v.co.z + 1.2, v.co.y + 2.0
        add_box(bm, (0, -2.8, 2.3), (2.7, 2.8, 2.9), 0)
        add_box(bm, (0, -2.8, 3.85), (2.95, 3.1, 0.22), 1)
        add_box(bm, (0, 3.1, 3.25), (0.45, 0.45, 1.2), 0)
        add_box(bm, (0, 4.7, 0.45), (2.2, 0.65, 0.55), 0)
        add_box(bm, (0, 3.9, 2.65), (0.38, 0.16, 0.38), 2)
        for wy in (-3.2, -1.0, 1.2, 3.1):
            add_box(bm, (-0.95, wy, 0.35), (0.20, 0.85, 0.7), 0)
            add_box(bm, (0.95, wy, 0.35), (0.20, 0.85, 0.7), 0)
    build_and_export("locomotive_abandoned", [m_iron, m_wood, m_headlight], locomotive, os.path.join(out_dir, "ferrovia", "locomotive_abandoned.glb"))

    def boiler(bm: bmesh.types.BMesh) -> None:
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=1.1, radius2=1.1, depth=3.2)
        for v in ret["verts"]:
            v.co.y, v.co.z = v.co.z, v.co.y + 1.4
        add_box(bm, (0, 0, 0.3), (2.4, 3.4, 0.6), 0)
        add_box(bm, (0, 1.1, 3.2), (0.45, 0.45, 2.4), 0)
    build_and_export("engine_boiler_prop", [m_iron], boiler, os.path.join(out_dir, "ferrovia", "engine_boiler_prop.glb"))

    def warehouse(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.1), (8.0, 8.0, 0.2), 0)
        add_box(bm, (-3.85, 0, 2.2), (0.3, 8.0, 4.4), 0)
        add_box(bm, (3.85, 0, 2.2), (0.3, 8.0, 4.4), 0)
        add_box(bm, (0, 3.85, 2.2), (8.0, 0.3, 4.4), 0)
        add_gable_roof(bm, 8.4, 8.4, 4.4, 1.5, 1)
    build_and_export("warehouse_8x8", [m_brick, m_iron], warehouse, os.path.join(out_dir, "ferrovia", "warehouse_8x8.glb"))


def build_galeria_catacumba(out_dir: str, tex_dir: str) -> None:
    m_conc = make_mat_factory("M_Concrete", (0.30, 0.32, 0.31, 1.0), 0.88, 0.0, tex_dir, "concrete_mold")
    m_iron = make_mat_factory("M_Iron", (0.22, 0.15, 0.12, 1.0), 0.55, 0.78, tex_dir, "rusted_iron")
    m_gothic = make_mat_factory("M_Gothic", (0.28, 0.23, 0.22, 1.0), 0.90, 0.0, tex_dir, "gothic_plaster")

    def tunnel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.15), (4.0, 4.0, 0.3), 0)
        add_box(bm, (-1.85, 0, 1.75), (0.3, 4.0, 3.5), 0)
        add_box(bm, (1.85, 0, 1.75), (0.3, 4.0, 3.5), 0)
        add_box(bm, (0, 0, 3.55), (4.0, 4.0, 0.3), 0)
        for ry in (-1.4, 0.0, 1.4):
            add_box(bm, (-1.65, ry, 1.75), (0.14, 0.22, 3.2), 0)
            add_box(bm, (1.65, ry, 1.75), (0.14, 0.22, 3.2), 0)
            add_box(bm, (0, ry, 3.35), (3.4, 0.22, 0.18), 0)
        add_box(bm, (-1.58, 0, 2.65), (0.14, 4.0, 0.14), 1)
    build_and_export("tunnel_straight_4x4", [m_conc, m_iron], tunnel, os.path.join(out_dir, "galeria_catacumba", "tunnel_straight_4x4.glb"))

    def channel(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.55), (4.0, 4.0, 0.2), 0)
        add_box(bm, (-1.45, 0, 0.15), (1.1, 4.0, 0.8), 0)
        add_box(bm, (1.45, 0, 0.15), (1.1, 4.0, 0.8), 0)
        add_box(bm, (-1.45, 0, 0.58), (1.05, 4.0, 0.06), 1)
        add_box(bm, (1.45, 0, 0.58), (1.05, 4.0, 0.06), 1)
    build_and_export("fluvial_channel_4x4", [m_conc, m_iron], channel, os.path.join(out_dir, "galeria_catacumba", "fluvial_channel_4x4.glb"))

    def valve(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.6), (0.24, 0.24, 1.2), 0)
        add_box(bm, (0, 0, 1.22), (0.65, 0.08, 0.08), 0)
        add_box(bm, (0, 0, 1.22), (0.08, 0.65, 0.08), 0)
    build_and_export("valve_pillar", [m_iron], valve, os.path.join(out_dir, "galeria_catacumba", "valve_pillar.glb"))

    def catacomb(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 1.88, 1.75), (4.0, 0.24, 3.5), 0)
        for x in (-1.3, 0.0, 1.3):
            add_box(bm, (x - 0.58, 1.55, 1.75), (0.16, 0.45, 3.4), 0)
            for z in (0.65, 1.60, 2.55):
                add_box(bm, (x, 1.55, z), (1.05, 0.45, 0.14), 0)
                add_box(bm, (x, 1.62, z + 0.28), (0.85, 0.08, 0.22), 1)
    build_and_export("catacomb_niche_wall_4x4", [m_gothic, m_iron], catacomb, os.path.join(out_dir, "galeria_catacumba", "catacomb_niche_wall_4x4.glb"))

    def sarcophagus(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.18), (1.7, 2.8, 0.36), 0)
        add_box(bm, (0, 0, 0.62), (1.2, 2.3, 0.56), 0)
        add_box(bm, (0.18, 0.08, 0.96), (1.28, 2.38, 0.18), 1)
    build_and_export("vampire_sarcophagus", [m_gothic, m_iron], sarcophagus, os.path.join(out_dir, "galeria_catacumba", "vampire_sarcophagus.glb"))


def build_usina_atlantica(out_dir: str, tex_dir: str) -> None:
    m_lab = make_mat_factory("M_Lab", (0.52, 0.60, 0.60, 1.0), 0.38, 0.0, tex_dir, "lab_tile")
    m_iron = make_mat_factory("M_Iron", (0.20, 0.16, 0.14, 1.0), 0.48, 0.82, tex_dir, "rusted_iron")
    m_conc = make_mat_factory("M_Conc", (0.28, 0.30, 0.29, 1.0), 0.9, 0.0, tex_dir, "concrete_mold")
    m_cyan = make_mat_factory("M_SciFiGlow", (0.08, 0.92, 0.72, 1.0), 0.15, 0.0, emission=(0.08, 0.92, 0.72, 1.0), emission_strength=2.2)
    m_crt = make_mat_factory("M_CRTScreen", (0.15, 0.95, 0.32, 1.0), 0.15, 0.0, emission=(0.15, 0.95, 0.32, 1.0), emission_strength=2.4)

    def lab_corr(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, -0.1), (4.0, 4.0, 0.2), 0)
        add_box(bm, (-1.9, 0, 1.75), (0.2, 4.0, 3.5), 0)
        add_box(bm, (1.9, 0, 1.75), (0.2, 4.0, 3.5), 0)
        add_box(bm, (0, 0, 3.5), (4.0, 4.0, 0.2), 0)
        add_box(bm, (0, 0, 3.25), (0.8, 4.0, 0.3), 1)
        add_box(bm, (0, 0, 3.08), (0.6, 1.4, 0.06), 2)
    build_and_export("lab_corridor_4x4", [m_lab, m_iron, m_cyan], lab_corr, os.path.join(out_dir, "usina_atlantica", "lab_corridor_4x4.glb"))

    def cage(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.05), (2.4, 2.4, 0.1), 0)
        add_box(bm, (0, 0, 2.35), (2.4, 2.4, 0.1), 0)
        for x in (-1.05, -0.52, 0.0, 0.52, 1.05):
            add_box(bm, (x, 1.05, 1.2), (0.06, 0.06, 2.2), 0)
        for y in (-0.52, 0.0, 0.52):
            add_box(bm, (-1.05, y, 1.2), (0.06, 0.06, 2.2), 0)
            add_box(bm, (1.05, y, 1.2), (0.06, 0.06, 2.2), 0)
    build_and_export("bio_cage_broken", [m_iron], cage, os.path.join(out_dir, "usina_atlantica", "bio_cage_broken.glb"))

    def tank(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.2), (1.3, 1.3, 0.4), 0)
        add_box(bm, (0, 0, 2.5), (1.3, 1.3, 0.35), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.52, radius2=0.52, depth=1.95)
        for v in ret["verts"]:
            v.co.z += 1.38
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = 1
    build_and_export("containment_tank", [m_iron, m_cyan], tank, os.path.join(out_dir, "usina_atlantica", "containment_tank.glb"))

    def turbine(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.25), (3.4, 3.4, 0.5), 0)
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.35, radius2=1.35, depth=2.6)
        for v in ret["verts"]:
            v.co.z += 1.7
    build_and_export("hydro_turbine_prop", [m_iron], turbine, os.path.join(out_dir, "usina_atlantica", "hydro_turbine_prop.glb"))

    def retro_pc(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 0.4), (1.4, 0.8, 0.8), 1)
        add_box(bm, (-0.15, 0.05, 1.05), (0.55, 0.52, 0.50), 0)
        add_box(bm, (-0.15, -0.22, 1.07), (0.42, 0.03, 0.34), 2)
        add_box(bm, (0.42, 0.05, 0.98), (0.24, 0.48, 0.38), 1)
    build_and_export("retro_computer_terminal", [m_conc, m_iron, m_crt], retro_pc, os.path.join(out_dir, "usina_atlantica", "retro_computer_terminal.glb"))

    def vault(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (0, 0, 1.15), (1.8, 1.5, 2.3), 0)
        add_box(bm, (0, -0.78, 1.15), (1.35, 0.14, 1.9), 0)
        add_box(bm, (0, -0.88, 1.15), (0.48, 0.08, 0.08), 1)
        add_box(bm, (0, -0.88, 1.15), (0.08, 0.08, 0.48), 1)
    build_and_export("armored_vault_safe", [m_iron, m_cyan], vault, os.path.join(out_dir, "usina_atlantica", "armored_vault_safe.glb"))

    def prison_door(bm: bmesh.types.BMesh) -> None:
        add_box(bm, (-1.1, 0, 1.2), (0.14, 0.14, 2.4), 0)
        add_box(bm, (1.1, 0, 1.2), (0.14, 0.14, 2.4), 0)
        add_box(bm, (0, 0, 2.35), (2.3, 0.14, 0.14), 0)
        for bx in (-0.75, -0.45, -0.15, 0.15, 0.45, 0.75):
            add_box(bm, (bx, 0, 1.2), (0.05, 0.05, 2.2), 0)
    build_and_export("prison_cell_door", [m_iron], prison_door, os.path.join(out_dir, "usina_atlantica", "prison_cell_door.glb"))


def main() -> None:
    args = parse_args()
    builders = {
        "cidade_osasco": lambda: build_cidade_osasco(args.out, args.tex),
        "casarao_morro": lambda: build_casarao_morro(args.out, args.tex),
        "ferrovia": lambda: build_ferrovia(args.out, args.tex),
        "galeria_catacumba": lambda: build_galeria_catacumba(args.out, args.tex),
        "usina_atlantica": lambda: build_usina_atlantica(args.out, args.tex),
    }
    targets = builders.keys() if args.kit == "all" else [args.kit]
    for k in targets:
        builders[k]()


if __name__ == "__main__":
    main()
```

---

## 6. `tools/gen_characters.py` — MPFB2 ESTILIZADO (*WOLF AMONG US / GOTHAM* — 9 PERSONAGENS + BESTIÁRIO COMPLETO)

Gera os **9 personagens jogáveis** (incluindo pele afro/estilo punk do *Mamba_Black*, *Raimundo* adolescente menor/ágil e **máscara Raposa/Oni/Hannya da `kitsune_999`**), mais **3 NPCs humanos** (`vigia`, `guarda`, `ermitao`) e **8 criaturas orgânicas via Metaballs** (**Vampiro Colonial**, **Lobisomem**, **Chupa-Cabra**, **Fantasma**, **Homem-Anfíbio**, **Jacaré Mutante**, **Onça** e **Cão Feral**), mantendo proporções humanas maduras (`proportions = 0.50`, zero caricatura cômica!) e `<= 8.000` triângulos via *Decimate*.

> **Diretriz oficial de personagens (2026-12-16 — `CEREBRO/SPECS_ARTE.md`):** estilo **3D semi-realista Graphic Novel/Noir** (referência → dossiê textual → seleção exaustiva de assets → ajustes paramétricos → textura 2D painterly → shader `uuh_noir_*`). **Aproximação, nunca cópia:** sem deformação cartoon radical de cabeça/olhos/membros; sem textura fotorrealista de pele; `Roughness` alto (0.7–0.95) em pele/tecidos. Personagens *skinned* exportam **FBX** (binding provado no Spike S0.3; GLB deformava); kits/props, GLB.

> **Requisito do Spike `01.0`/S0.2–S0.3 (decisão do Mestre — sem roupa, sem demo):** o código atual usa cores chapadas e o flag `coat` **não invoca roupa** (só mochila/máscara em `attach_accessories`). Antes do batch dos 12 humanos, o spike deve provar **1 heroína vestida + rosto pintado** (roupas/cabelo dos asset packs CC0/CC-BY do MPFB2 via serviço de roupas, ou GUI do Blender p/ gerar e exportar pelo mesmo script; textura de pele/roupa/rosto sobre o UV estendendo o `apply_noir_european_ink` da §2 com presets `skin_*`/`cloth_*`). Se o MPFB falhar no Blender 5.3, vale a árvore de Plano B: **Quaternius CC0** (corpos/animação) → **builder paramétrico próprio** com conchas de roupa — o fallback orgânico atual (cones/icosferas) é só blockout interno, nunca personagem final. Registrar o resultado e prints em `PATCH-UPDATE.MD`.

```python
#!/usr/bin/env python3
"""
tools/gen_characters.py
Executar via Blender Headless:
  blender -b --python-exit-code 1 -P tools/gen_characters.py -- --preset all --out assets/models/characters
"""
import argparse
import importlib
import math
import os
import sys
import bpy
import bmesh
from mathutils import Euler, Vector


HUMAN_PRESETS = {
    "clara_lopez":       {"gender": 0.0, "height": 0.44, "age": 0.40, "muscle": 0.48, "weight": 0.30, "skin": (0.76, 0.58, 0.48, 1.0), "skin_mhmat": "young_caucasian_female.mhmat", "eye_colors": ["violet", "violet"], "hair_asset": "elvs_short_side_do.mhclo", "hair_tint": [0.95, 0.22, 0.32], "outfit": [("toigo_bodice-style_top.mhclo", "clothes", "Clothes"), ("elvs_pleated_plaid_mini_skirt.mhclo", "clothes", "Clothes"), ("punkduck_female_tight_jeans.mhclo", "clothes", "Clothes"), ("scailman_gogo_platform_boots.mhclo", "clothes", "Clothes"), ("v0rt3x_armsleeves_black_fishnet_medium.mhclo", "clothes", "Clothes"), ("punkduck_spike_collar.mhclo", "clothes", "Clothes"), ("elvs_goth_statement_necklace1.mhclo", "clothes", "Clothes"), ("elvs_short_side_do.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows")], "cloth": (0.10, 0.09, 0.14, 1.0), "cloth_tint": {"toigo_bodice-style_top": [0.55, 0.55, 0.60], "elvs_pleated_plaid_mini_skirt": [0.16, 0.16, 0.20], "punkduck_female_tight_jeans": [1.25, 0.45, 0.85], "scailman_gogo_platform_boots": [0.22, 0.22, 0.25], "v0rt3x_armsleeves_black_fishnet_medium": [0.50, 0.50, 0.55], "punkduck_spike_collar": [0.70, 0.70, 0.75], "elvs_goth_statement_necklace1": [0.45, 0.45, 0.50]}, "inflate": {"elvs_pleated_plaid_mini_skirt": 0.012}, "hair": (0.28, 0.07, 0.10, 1.0), "hair_flat": [0.32, 0.03, 0.045], "brow_flat": [0.16, 0.07, 0.07], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.09, "decimate_cloth": 0.045, "decimate_hair": 0.028},
    "dimitri_guerra":    {"gender": 1.0, "height": 0.667, "age": 0.50, "muscle": 0.84, "weight": 0.275, "proportions": 0.522, "targets": [["measure-shoulder-dist-incr", 0.762], ["torso-scale-horiz-incr", 0.756], ["torso-scale-depth-incr", 0.756], ["measure-waist-circ-decr", 0.343], ["hip-scale-horiz-decr", 0.286], ["buttocks-volume-incr", 0.289], ["measure-upperarm-length-incr", 0.16], ["measure-lowerarm-length-incr", 0.16], ["l-upperarm-scale-depth-incr", 0.756], ["r-upperarm-scale-depth-incr", 0.756], ["l-lowerarm-scale-depth-incr", 0.756], ["r-lowerarm-scale-depth-incr", 0.756], ["l-upperleg-scale-depth-incr", 0.711], ["r-upperleg-scale-depth-incr", 0.711], ["l-lowerleg-scale-depth-incr", 0.711], ["r-lowerleg-scale-depth-incr", 0.711], ["l-hand-scale-incr", 0.073], ["r-hand-scale-incr", 0.073], ["l-foot-scale-incr", 0.04], ["r-foot-scale-incr", 0.04], ["neck-scale-vert-incr", 0.057], ["neck-scale-horiz-incr", 0.3], ["neck-scale-depth-incr", 0.3], ["head-scale-decr", 0.045], ["head-scale-horiz-incr", 0.057], ["head-rectangular", 0.68], ["l-cheek-bones-incr", 0.72], ["r-cheek-bones-incr", 0.72], ["l-cheek-inner-decr", 0.65], ["r-cheek-inner-decr", 0.65], ["forehead-trans-forward", 0.72], ["l-eye-scale-decr", 0.171], ["r-eye-scale-decr", 0.171], ["nose-scale-vert-incr", 0.437], ["nose-scale-horiz-incr", 0.104], ["mouth-scale-horiz-incr", 0.4], ["mouth-upperlip-volume-decr", 0.133], ["mouth-lowerlip-volume-decr", 0.133], ["l-ear-scale-incr", 0.164], ["r-ear-scale-incr", 0.164], ["l-ear-shape-pointed", 0.4], ["r-ear-shape-pointed", 0.4]], "skin": (0.847, 0.663, 0.533, 1.0), "skin_mhmat": "young_caucasian_male.mhmat", "eye_colors": ["brown", "amber"], "hair_asset": "curly2.mhclo", "hair_tint": [5.1, 5.2, 5.3], "hair_bulge": 0.60, "outfit": [("mens_trench_coat_elv1.mhclo", "clothes", "Clothes"), ("elvs_crude_t-shirt_male.mhclo", "clothes", "Clothes"), ("mens_trouser_f_elv_chr.mhclo", "clothes", "Clothes"), ("boots_ankle_male.mhclo", "clothes", "Clothes"), ("faun_beard.mhclo", "clothes", "Clothes"), ("curly2.mhclo", "hair", "Hair"), ("eyebrow009.mhclo", "eyebrows", "Eyebrows")], "cloth": (0.10, 0.09, 0.08, 1.0), "cloth_tint": {"elvs_crude_t-shirt_male": [1.40, 1.40, 1.40], "mens_trouser_f_elv_chr": [0.82, 0.885, 0.972], "boots_ankle_male": [0.901, 0.691, 0.58], "mens_trench_coat_elv1": [0.147, 0.25, 0.459], "faun_beard": [1.0, 1.0, 1.0]}, "inflate": {}, "hair": (0.08, 0.06, 0.05, 1.0), "beard_flat": [0.20, 0.20, 0.21], "brow_tint": [0.15, 0.12, 0.10], "brow_flat": [0.07, 0.05, 0.04], "necklace": False, "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.35, "decimate_hair": 0.5},
    "mamba_black":       {"gender": 1.0, "height": 0.58, "age": 0.35, "muscle": 0.62, "weight": 0.38, "skin": (0.24, 0.15, 0.10, 1.0), "skin_mhmat": "young_african_male.mhmat", "race_dict": {"african": 1.0, "asian": 0.0, "caucasian": 0.0}, "hair_asset": "afro01.mhclo", "hair_tint": [0.35, 0.30, 0.28], "hair_bulge": 0.82, "outfit": [("elvs_crude_t-shirt_male.mhclo", "clothes", "Clothes"), ("cortu_cargo_pants.mhclo", "clothes", "Clothes"), ("mindfront_shoes_biker_boots_male.mhclo", "clothes", "Clothes"), ("afro01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.10, 0.11, 0.14, 1.0), "cloth_tint": [0.20, 0.20, 0.23], "inflate": {"cortu_cargo_pants": 0.005}, "hair": (0.04, 0.04, 0.05, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.25},
    "luiz_nero":         {"gender": 1.0, "height": 0.56, "age": 0.50, "muscle": 0.52, "weight": 0.42, "skin": (0.74, 0.58, 0.48, 1.0), "skin_mhmat": "young_caucasian_male.mhmat", "hair_asset": "short01.mhclo", "hair_tint": [0.65, 0.50, 0.38], "outfit": [("male_elegantsuit01.mhclo", "clothes", "Clothes"), ("mindfront_shoes_biker_boots_male.mhclo", "clothes", "Clothes"), ("short01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.08, 0.09, 0.11, 1.0), "cloth_tint": [0.18, 0.18, 0.20], "hair": (0.16, 0.11, 0.08, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.18},
    "lucrecia_vasquez":  {"gender": 0.0, "height": 0.48, "age": 0.50, "muscle": 0.40, "weight": 0.34, "skin": (0.70, 0.52, 0.44, 1.0), "skin_mhmat": "young_caucasian_female.mhmat", "hair_asset": "long01.mhclo", "hair_tint": [0.50, 0.32, 0.80], "outfit": [("male_elegantsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), ("long01.mhclo", "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")], "cloth": (0.08, 0.09, 0.12, 1.0), "cloth_tint": [0.18, 0.18, 0.20], "hair": (0.20, 0.12, 0.30, 1.0), "brow_flat": [0.07, 0.05, 0.04], "coat": True,  "backpack": False,  "oni_mask": False, "decimate_body": 0.16, "decimate_cloth": 0.28},
    "raimundo_silva":    {"gender": 1.0, "height": 0.24, "muscle": 0.28, "weight": 0.30, "skin": (0.58, 0.40, 0.30, 1.0), "cloth": (0.22, 0.26, 0.32, 1.0), "hair": (0.07, 0.06, 0.06, 1.0), "coat": False, "backpack": True,  "oni_mask": False},
    "sylvie_lenoir":     {"gender": 0.0, "height": 0.52, "muscle": 0.42, "weight": 0.36, "skin": (0.80, 0.64, 0.56, 1.0), "cloth": (0.10, 0.32, 0.42, 1.0), "hair": (0.34, 0.22, 0.12, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
    "samir_vasconcelos": {"gender": 1.0, "height": 0.68, "muscle": 0.70, "weight": 0.52, "skin": (0.52, 0.36, 0.26, 1.0), "cloth": (0.28, 0.24, 0.16, 1.0), "hair": (0.06, 0.05, 0.05, 1.0), "coat": False, "backpack": True,  "oni_mask": False},
    "kitsune_999":       {"gender": 0.0, "height": 0.48, "muscle": 0.48, "weight": 0.32, "skin": (0.74, 0.58, 0.50, 1.0), "cloth": (0.08, 0.08, 0.11, 1.0), "hair": (0.05, 0.05, 0.07, 1.0), "coat": False, "backpack": True,  "oni_mask": True},
    "npc_vigia":         {"gender": 1.0, "height": 0.62, "muscle": 0.65, "weight": 0.58, "skin": (0.68, 0.52, 0.42, 1.0), "cloth": (0.10, 0.16, 0.30, 1.0), "hair": (0.12, 0.10, 0.09, 1.0), "coat": False, "backpack": False, "oni_mask": False},
    "npc_guarda":        {"gender": 1.0, "height": 0.66, "muscle": 0.68, "weight": 0.54, "skin": (0.64, 0.48, 0.38, 1.0), "cloth": (0.14, 0.26, 0.16, 1.0), "hair": (0.10, 0.09, 0.08, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
    "npc_ermitao":       {"gender": 1.0, "height": 0.50, "muscle": 0.38, "weight": 0.38, "skin": (0.60, 0.44, 0.36, 1.0), "cloth": (0.28, 0.22, 0.17, 1.0), "hair": (0.58, 0.56, 0.54, 1.0), "coat": True,  "backpack": True,  "oni_mask": False},
}

CREATURE_PRESETS = {
    "ent_vampiro_colonial": {"color": (0.22, 0.06, 0.10, 1.0), "scale": 1.12, "quadruped": False},
    "ent_lobisomem":        {"color": (0.14, 0.11, 0.10, 1.0), "scale": 1.32, "quadruped": False},
    "ent_chupacabra":       {"color": (0.20, 0.26, 0.16, 1.0), "scale": 0.86, "quadruped": False},
    "ent_fantasma":         {"color": (0.45, 0.72, 0.78, 1.0), "scale": 1.05, "quadruped": False},
    "ent_homem_anfibio":    {"color": (0.10, 0.32, 0.26, 1.0), "scale": 1.15, "quadruped": False},
    "fauna_jacare_mutante": {"color": (0.14, 0.24, 0.12, 1.0), "scale": 1.25, "quadruped": True},
    "fauna_onca":           {"color": (0.62, 0.44, 0.16, 1.0), "scale": 0.85, "quadruped": True},
    "fauna_cao":            {"color": (0.24, 0.18, 0.14, 1.0), "scale": 0.65, "quadruped": True},
}


def parse_args() -> argparse.Namespace:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--preset", type=str, default="all")
    parser.add_argument("--out", type=str, default="assets/models/characters")
    return parser.parse_args(argv)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def dynamic_import_mpfb(module_tail: str, class_name: str):
    try:
        import addon_utils
        for ext in ("bl_ext.blender_org.mpfb", "bl_ext.user_default.mpfb", "mpfb"):
            try:
                addon_utils.enable(ext, default_set=False, persistent=False)
            except Exception:
                pass
    except Exception:
        pass
    for mod_name in list(sys.modules.keys()):
        if mod_name.endswith(module_tail) or module_tail in mod_name:
            mod = sys.modules[mod_name]
            if hasattr(mod, class_name):
                return getattr(mod, class_name)
    for prefix in ("bl_ext.blender_org.mpfb.", "bl_ext.user_default.mpfb.", "mpfb."):
        try:
            mod = importlib.import_module(prefix + module_tail)
            if hasattr(mod, class_name):
                return getattr(mod, class_name)
        except Exception:
            continue
    return None


def make_mat(name: str, color: tuple[float, float, float, float], roughness: float = 0.72) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    return mat


def attach_accessories(arm_obj: bpy.types.Object, cfg: dict, is_mpfb: bool) -> None:
    spine_bone = next((b.name for b in arm_obj.data.bones if "spine" in b.name.lower()), None)
    head_bone = next((b.name for b in arm_obj.data.bones if "head" in b.name.lower()), None)

    if spine_bone and cfg.get("backpack"):
        mesh = bpy.data.meshes.new("BackpackMesh")
        pack = bpy.data.objects.new("BackpackProp", mesh)
        bpy.context.collection.objects.link(pack)
        pack.data.materials.append(make_mat("M_PackDark", (0.09, 0.07, 0.06, 1.0), 0.8))
        bm = bmesh.new()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x *= 0.22
            v.co.y *= 0.13
            v.co.z *= 0.26
            v.co += Vector((0.0, 0.16 if is_mpfb else -0.16, 1.12))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.03, segments=2, affect="EDGES")
        bm.to_mesh(mesh)
        bm.free()
        vg = pack.vertex_groups.new(name=spine_bone)
        vg.add(list(range(len(pack.data.vertices))), 1.0, "REPLACE")
        pack.parent = arm_obj
        pack.modifiers.new("Armature", "ARMATURE").object = arm_obj

    if spine_bone and cfg.get("necklace"):
        # Colar de dentes + pingente-bala (ficha do Dimitri): arco no peito + cápsula central
        _top_z = 0.0
        for _o in bpy.data.objects:
            if _o.type == "MESH":
                for _c in _o.bound_box:
                    _top_z = max(_top_z, (_o.matrix_world @ Vector(_c)).z)
        _s = _top_z / 1.99  # escala relativa (Dimitri ~1.99m); personagens menores encolhem o colar junto
        _neck_z = 1.50 * _s
        _nmesh = bpy.data.meshes.new("NecklaceMesh")
        _neck_ob = bpy.data.objects.new("Necklace", _nmesh)
        bpy.context.collection.objects.link(_neck_ob)
        _nmesh.materials.append(make_mat("M_BoneTeeth", (0.82, 0.76, 0.62, 1.0), 0.5))
        _nmesh.materials.append(make_mat("M_BulletMetal", (0.45, 0.46, 0.48, 1.0), 0.35))
        _nmesh.materials.append(make_mat("M_BulletTip", (0.55, 0.32, 0.16, 1.0), 0.4))
        _bm = bmesh.new()
        for _i in range(7):
            _t = -1.0 + _i * (2.0 / 6.0)
            _cone = bmesh.ops.create_cone(_bm, cap_ends=True, segments=6, radius1=0.0015, radius2=0.015 * _s, depth=0.06 * _s)
            _cx = _t * 0.10 * _s
            _cy = -(0.20 - abs(_t) * 0.11) * _s
            _cz = _neck_z - (1.0 - abs(_t)) * 0.10 * _s
            for _v in _cone["verts"]:
                _v.co += Vector((_cx, _cy, _cz))
            for _f in set(f for _v in _cone["verts"] for f in _v.link_faces):
                _f.material_index = 0
        _body = bmesh.ops.create_cone(_bm, cap_ends=True, segments=8, radius1=0.019 * _s, radius2=0.019 * _s, depth=0.065 * _s)
        for _v in _body["verts"]:
            _v.co += Vector((0.0, -0.205 * _s, _neck_z - 0.185 * _s))
        for _f in set(f for _v in _body["verts"] for f in _v.link_faces):
            _f.material_index = 1
        _tip = bmesh.ops.create_cone(_bm, cap_ends=True, segments=8, radius1=0.0015, radius2=0.018 * _s, depth=0.032 * _s)
        for _v in _tip["verts"]:
            _v.co += Vector((0.0, -0.205 * _s, _neck_z - 0.235 * _s))
        for _f in set(f for _v in _tip["verts"] for f in _v.link_faces):
            _f.material_index = 2
        _bm.to_mesh(_nmesh)
        _bm.free()
        _vg = _neck_ob.vertex_groups.new(name=spine_bone)
        _vg.add(list(range(len(_neck_ob.data.vertices))), 1.0, "REPLACE")
        _neck_ob.parent = arm_obj
        _neck_ob.modifiers.new("Armature", "ARMATURE").object = arm_obj

    if head_bone and cfg.get("oni_mask"):
        mesh_m = bpy.data.meshes.new("OniMaskMesh")
        mask = bpy.data.objects.new("OniHanyaMask", mesh_m)
        bpy.context.collection.objects.link(mask)
        mask.data.materials.append(make_mat("M_OniWhite", (0.86, 0.82, 0.78, 1.0), 0.45))
        mask.data.materials.append(make_mat("M_OniCrimson", (0.76, 0.08, 0.14, 1.0), 0.45))
        bm = bmesh.new()
        ret = bmesh.ops.create_cube(bm, size=1.0)
        for v in ret["verts"]:
            v.co.x *= 0.19
            v.co.y *= 0.06
            v.co.z *= 0.22
            v.co += Vector((0.0, -0.11 if is_mpfb else 0.11, 1.59))
        for f in bm.faces:
            f.material_index = 0
        for sx in (-0.06, 0.06):
            horn = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.022, radius2=0.004, depth=0.11)
            for v in horn["verts"]:
                v.co += Vector((sx, -0.10 if is_mpfb else 0.10, 1.72))
            for f in set(f for v in horn["verts"] for f in v.link_faces):
                f.material_index = 1
        bm.to_mesh(mesh_m)
        bm.free()
        vg = mask.vertex_groups.new(name=head_bone)
        vg.add(list(range(len(mask.data.vertices))), 1.0, "REPLACE")
        mask.parent = arm_obj
        mask.modifiers.new("Armature", "ARMATURE").object = arm_obj


def try_build_mpfb2_human(name: str, cfg: dict) -> bpy.types.Object | None:
    HumanService = dynamic_import_mpfb("mpfb.services.humanservice", "HumanService")
    if HumanService is None:
        return None
    try:
        # MPFB atual exige o sub-dicionario "race" (Spike 01.0/S0.2): partir do default oficial.
        TargetService = dynamic_import_mpfb("mpfb.services.targetservice", "TargetService")
        macro = TargetService.get_default_macro_info_dict() if TargetService is not None else {
            "gender": 0.5, "age": 0.45, "muscle": 0.5, "weight": 0.5, "height": 0.5,
            "proportions": 0.50, "race": {"african": 0.0, "asian": 0.0, "caucasian": 1.0},
        }
        macro.update({
            "gender": cfg["gender"],
            "age": cfg.get("age", 0.45),
            "muscle": cfg["muscle"],
            "weight": cfg["weight"],
            "height": cfg["height"],
            "proportions": cfg.get("proportions", 0.50),
        })
        macro["race"] = cfg.get("race_dict", {"african": 0.0, "asian": 0.0, "caucasian": 1.0})
        # detailed_helpers/extra_vertex_groups=True SAO OBRIGATORIOS: False exclui os grupos joint-*
        # e o rig cai nas posicoes-padrao pequenas do JSON (pivos a ~0.35x -> toda rotacao estica; Spike 01.0).
        basemesh = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, scale=0.1, macro_detail_dict=macro)
        # Targets extras da ficha (Studio): carrega shape keys e aplica valores; loga o que entrou.
        _targets = cfg.get("targets") or []
        if _targets and TargetService is not None:
            try:
                TargetService.bulk_load_targets(basemesh, [{"target": _t[0], "value": float(_t[1])} for _t in _targets])
                _loaded = {kb.name for kb in basemesh.data.shape_keys.key_blocks} if basemesh.data.shape_keys else set()
                _applied = [str(_t[0]) for _t in _targets if any(str(_t[0]).split("/")[-1].lower() in _k.lower() for _k in _loaded)]
                print(f"[TARGETS] aplicados {len(_applied)}/{len(_targets)}: {_applied}")
                _missing = [str(_t[0]) for _t in _targets if str(_t[0]) not in _applied]
                if _missing:
                    print(f"[TARGETS] NAO resolvidos: {_missing}")
            except Exception as _exc_t:
                print(f"[AVISO TARGETS] {_exc_t}")
        arm_obj = HumanService.add_builtin_rig(basemesh, "game_engine", import_weights=True)

        # Roupas/cabelo dos asset packs (CC0/CC-BY) — Spike 01.0/S0.2 provou a API:
        # HumanService.add_mhclo_asset(find_asset_absolute_path("<nome>.mhclo", subdir), basemesh, asset_type=...)
        AssetService = dynamic_import_mpfb("mpfb.services.assetservice", "AssetService")
        # Pele do pack (GAMEENGINE exporta limpo) antes das roupas, se o preset declarar skin_mhmat.
        _skin_mhmat = cfg.get("skin_mhmat")
        if _skin_mhmat and AssetService is not None:
            try:
                _skin_pth = AssetService.find_asset_absolute_path(_skin_mhmat, asset_subdir="skins")
                if _skin_pth:
                    HumanService.set_character_skin(_skin_pth, basemesh, skin_type="GAMEENGINE")
            except Exception as _exc:
                print(f"[AVISO SKIN] {_skin_mhmat}: {_exc}")
        _outfit = cfg.get("outfit") or (
            [("female_casualsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), (cfg.get("hair_asset", "long01.mhclo"), "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")]
            if cfg["gender"] == 0.0 else
            [("male_casualsuit01.mhclo", "clothes", "Clothes"), ("shoes01.mhclo", "clothes", "Clothes"), (cfg.get("hair_asset", "short01.mhclo"), "hair", "Hair"), ("eyebrow005.mhclo", "eyebrows", "Eyebrows"), ("eyelashes01.mhclo", "eyelashes", "Eyelashes")]
        )
        if AssetService is not None:
            for _frag, _subdir, _atype in _outfit:
                try:
                    _pth = AssetService.find_asset_absolute_path(_frag, asset_subdir=_subdir)
                    if _pth:
                        HumanService.add_mhclo_asset(_pth, basemesh, asset_type=_atype, subdiv_levels=1, material_type="MAKESKIN")
                except Exception as _exc:
                    print(f"[AVISO ROUPA] {_frag}: {_exc}")

        # Globos separados do pack de olhos (malha propria, UV de textura de olho):
        # criados aqui (ponto do fluxo em que o refit aceita) e vestidos apos a
        # repintura do atlas, removendo os globos fundidos do corpo.
        _eye_ob = None
        try:
            _eye_mesh_p = AssetService.find_asset_absolute_path("low-poly.mhclo", asset_subdir="eyes/low-poly") if AssetService is not None else None
            if _eye_mesh_p:
                _eye_ob = HumanService.add_mhclo_asset(_eye_mesh_p, basemesh, asset_type="Eyes", subdiv_levels=1, material_type="MAKESKIN")
                print(f"[EYE-OBJ] globos separados: {_eye_ob.name if _eye_ob else None}")
        except Exception as _exc_eyeob:
            print(f"[AVISO EYE-OBJ] {_exc_eyeob}")
            _eye_ob = None

        # Tingimento do cabelo sobre a textura do asset (preserva luzes; Spike 01.0/S0.3)
        _tint = cfg.get("hair_tint")
        _hair_frag = (cfg.get("hair_asset") or "").replace(".mhclo", "")
        if _tint and _hair_frag:
            _hair_ob = next((o for o in bpy.data.objects if _hair_frag in o.name), None)
            if _hair_ob is not None:
                try:
                    import numpy as _np

                    for _mat in _hair_ob.data.materials:
                        if _mat is None or not _mat.node_tree:
                            continue
                        _tex_nodes = [n for n in _mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image is not None]
                        _tex_nodes.sort(key=lambda n: 0 if n.image.colorspace_settings.name == "sRGB" else 1)
                        for _node in _tex_nodes:
                            if True:
                                _src = _node.image
                                _w, _h = _src.size
                                _arr = _np.empty(len(_src.pixels), dtype=_np.float32)
                                _src.pixels.foreach_get(_arr)
                                _arr = _arr.reshape(_h, _w, 4)
                                _flat = cfg.get("hair_flat")
                                if _flat:
                                    _lum = _arr[:, :, 0] * 0.2126 + _arr[:, :, 1] * 0.7152 + _arr[:, :, 2] * 0.0722
                                    _mask = _arr[:, :, 3] > 0.05
                                    _p99 = float(_np.percentile(_lum[_mask], 99)) if _np.any(_mask) else 1.0
                                    _g = _np.clip(_lum / max(_p99, 1e-4), 0.0, 1.0)
                                    _arr[:, :, :3] = _np.array(_flat, dtype=_np.float32)[None, None, :] * (0.30 + 0.70 * _g[:, :, None]) * 1.6
                                else:
                                    _arr[:, :, :3] = _np.clip(_arr[:, :, :3] * _np.array(_tint, dtype=_np.float32), 0.0, 1.0)
                                _new = bpy.data.images.new("HairTint", _w, _h, alpha=True)
                                _new.pixels.foreach_set(_arr.ravel())
                                _new.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src.filepath)), _hair_frag + "_tint.png")
                                _new.file_format = "PNG"
                                _new.save()
                                _node.image = _new
                                break
                except Exception as _exc:
                    print(f"[AVISO HAIR TINT] {_exc}")

        # Tint da roupa do pack (multiplicativo sobre o diffuse sRGB; ficha do Dimitri = vinho/preto)
        _cloth_tint = cfg.get("cloth_tint")
        if _cloth_tint:
            try:
                import numpy as _np2

                _cloth_frags = [f[0].replace(".mhclo", "").lower() for f in (cfg.get("outfit") or [("male_casualsuit01.mhclo", "clothes", "Clothes")]) if len(f) > 1 and f[1] == "clothes"]
                for _ob in bpy.data.objects:
                    _mats = _ob.data.materials if _ob.type == "MESH" else []
                    _hay = (_ob.name + " " + " ".join(m.name if m else "" for m in _mats)).lower()
                    _frag_match = next((_fr for _fr in _cloth_frags if _fr in _hay), None)
                    if not _frag_match:
                        continue
                    _tint_r = _cloth_tint.get(_frag_match, [1.0, 1.0, 1.0]) if isinstance(_cloth_tint, dict) else _cloth_tint
                    for _mat in _mats:
                        if _mat is None or not _mat.node_tree:
                            continue
                        for _node in _mat.node_tree.nodes:
                            if _node.type == "TEX_IMAGE" and _node.image is not None and _node.image.colorspace_settings.name == "sRGB":
                                _src2 = _node.image
                                _w2, _h2 = _src2.size
                                _arr2 = _np2.empty(len(_src2.pixels), dtype=_np2.float32)
                                _src2.pixels.foreach_get(_arr2)
                                _arr2 = _arr2.reshape(_h2, _w2, 4)
                                _arr2[:, :, :3] = _np2.clip(_arr2[:, :, :3] * _np2.array(_tint_r, dtype=_np2.float32), 0.0, 1.0)
                                # Fundo branco nao usado do atlas -> cor media da peca:
                                # faces grandes decimadas interpolam texels do fundo e
                                # vazam bege/branco na Godot (rasgo no abdomen da Clara).
                                _lum2 = _arr2[:, :, 0] * 0.2126 + _arr2[:, :, 1] * 0.7152 + _arr2[:, :, 2] * 0.0722
                                _sat2 = _arr2[:, :, :3].max(axis=2) - _arr2[:, :, :3].min(axis=2)
                                _bg2 = (_lum2 > 0.85) & (_sat2 < 0.15)
                                if float(_bg2.mean()) > 0.25:
                                    _fill2 = _arr2[~_bg2][:, :3].mean(axis=0)
                                    _arr2[_bg2] = (*_fill2, 1.0)
                                _new2 = bpy.data.images.new("ClothTint", _w2, _h2, alpha=True)
                                _new2.pixels.foreach_set(_arr2.ravel())
                                _base2 = os.path.splitext(os.path.basename(_src2.filepath))[0] if _src2.filepath else "cloth"
                                _new2.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src2.filepath)), _base2 + "_dtint.png")
                                _new2.file_format = "PNG"
                                _new2.save()
                                _node.image = _new2
                                break
            except Exception as _exc2:
                print(f"[AVISO CLOTH TINT] {_exc2}")

        # Olhos COM IRIS: os globos sao ilhas UV no atlas do corpo (sem mesh/material
        # separado — provado por sondagem 2026-12-18); repintar as ilhas dos globos
        # no difuso da pele (esclera + iris/pupila por olho). Ilhas medidas no atlas
        # 2048 dos skins caucasianos (layout UV unico da base): A u.008-.080 = olho
        # DIREITO do personagem (x<0), B u.082-.153 = ESQUERDO (x>0); v .544-.637;
        # centros da iris (faces frontais): A(.0502,.5892) B(.1105,.5901).
        # cfg["eye_colors"] = [direito, esquerdo], nomes em _iris_rgb (default brown/brown).
        try:
            import numpy as _npe

            _iris_rgb = {"brown": (0.32, 0.16, 0.07), "amber": (0.95, 0.55, 0.06), "violet": (0.42, 0.18, 0.72), "pink": (0.85, 0.35, 0.55), "blue": (0.16, 0.32, 0.58), "deepblue": (0.10, 0.20, 0.45), "green": (0.16, 0.42, 0.24), "grey": (0.36, 0.38, 0.39), "lightblue": (0.48, 0.68, 0.88), "ice": (0.62, 0.78, 0.95)}
            _eye_cols = cfg.get("eye_colors") or ["brown", "brown"]
            _islands = [
                (0.008, 0.080, 0.544, 0.637, (0.0493, 0.5936)),
                (0.082, 0.153, 0.544, 0.637, (0.1135, 0.5939)),
            ]
            _body_ob = basemesh
            for _mat in _body_ob.data.materials:
                if _mat is None or not _mat.node_tree:
                    continue
                _src_nodes = [n for n in _mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image is not None and n.image.colorspace_settings.name == "sRGB"]
                if not _src_nodes:
                    continue
                _node = _src_nodes[0]
                _src = _node.image
                _w, _h = _src.size
                _arr = _npe.empty(len(_src.pixels), dtype=_npe.float32)
                _src.pixels.foreach_get(_arr)
                _arr = _arr.reshape(_h, _w, 4)
                for _idx, (_u0, _u1, _v0, _v1, (_cu, _cv)) in enumerate(_islands):
                    _x0, _x1 = int(_u0 * _w), int(_u1 * _w)
                    _y0, _y1 = int(_v0 * _h), int(_v1 * _h)
                    _sub = _arr[_y0:_y1, _x0:_x1]
                    _yy, _xx = _npe.mgrid[_y0:_y1, _x0:_x1]
                    _eu = (_xx - (_u0 + _u1) * 0.5 * _w) / (0.034 * _w)
                    _ev = (_yy - (_v0 + _v1) * 0.5 * _h) / (0.043 * _h)
                    _sub[(_eu * _eu + _ev * _ev) <= 1.0] = (0.92, 0.89, 0.82, 1.0)
                    _arr[_y0:_y1, _x0:_x1] = _sub
                    # Textura REAL do olho projetada por direcao radial interpolada:
                    # amostra o disco da textura do pack (brown_eye.png; amber =
                    # recolor da marrom) por texel via posicao interpolada da face.
                    # Disco A medido na imagem 1024: centro PIL (291,730), raio iris ~150px.
                    try:
                        _uvl = _body_ob.data.uv_layers.active
                        _mw = _body_ob.matrix_world
                        _faces = []
                        for _poly in _body_ob.data.polygons:
                            _uvs0 = [_uvl.data[_li].uv for _li in _poly.loop_indices]
                            _uc0 = sum(_u.x for _u in _uvs0) / len(_uvs0)
                            _vc0 = sum(_u.y for _u in _uvs0) / len(_uvs0)
                            if _u0 <= _uc0 <= _u1 and _v0 <= _vc0 <= _v1:
                                _faces.append(_poly)
                        _cor = str(_eye_cols[_idx])
                        _eye_tex_map = {
                            "brown": ("wojackowl_brown_eyes_toon/brown_eye_toon.png", (299.0, 723.0), 129.0),
                            "amber": ("wojackowl_brown_eyes_toon/brown_eye_toon.png", (299.0, 723.0), 129.0),
                        }
                        _entry = _eye_tex_map.get(_cor)
                        _tex_rel, (_disc_cx, _disc_cy), _disc_r = _entry if _entry else (f"{_cor}_eye.png", (291.0, 730.0), 150.0)
                        _tex_path = AssetService.find_asset_absolute_path(_tex_rel, asset_subdir="eyes/materials") if AssetService is not None else None
                        if _tex_path is None and _entry:
                            _tex_path = AssetService.find_asset_absolute_path("brown_eye.png", asset_subdir="eyes/materials") if AssetService is not None else None
                            _disc_cx, _disc_cy, _disc_r = 291.0, 730.0, 150.0
                        if _faces and _tex_path:
                            _timg = bpy.data.images.load(str(_tex_path))
                            _tw, _th = _timg.size
                            _tarr = _npe.empty(len(_timg.pixels), dtype=_npe.float32)
                            _timg.pixels.foreach_get(_tarr)
                            _tarr = _tarr.reshape(_th, _tw, 4).copy()
                            _dcx, _dcy = _disc_cx, float(_th - 1 - _disc_cy)
                            if _cor == "amber":
                                _ty, _tx = _npe.mgrid[0:_th, 0:_tw]
                                _td2 = (_tx - _dcx) ** 2 + (_ty - _dcy) ** 2
                                _lum = _tarr[:, :, 0] * 0.2126 + _tarr[:, :, 1] * 0.7152 + _tarr[:, :, 2] * 0.0722
                                _imask = (_td2 <= _disc_r ** 2) & (_lum > 0.04)
                                _tarr[_imask, 0] = 0.80
                                _tarr[_imask, 1] = 0.35
                                _tarr[_imask, 2] = 0.02
                            _centers = [_mw @ _p.center for _p in _faces]
                            _center = Vector((
                                (min(c.x for c in _centers) + max(c.x for c in _centers)) * 0.5,
                                (min(c.y for c in _centers) + max(c.y for c in _centers)) * 0.5,
                                (min(c.z for c in _centers) + max(c.z for c in _centers)) * 0.5,
                            ))
                            _front6 = sorted(_faces, key=lambda _p: (_mw @ _p.center).y)[:6]
                            _fwd = sum((_mw @ _p.center for _p in _front6), Vector((0.0, 0.0, 0.0))) / len(_front6) - _center
                            _fwd.normalize()
                            _uax = Vector((0.0, 0.0, 1.0)).cross(_fwd)
                            if _uax.length < 1e-4:
                                _uax = Vector((1.0, 0.0, 0.0))
                            _uax.normalize()
                            _vax = _fwd.cross(_uax)
                            _f_np = _npe.array([_fwd.x, _fwd.y, _fwd.z], dtype=_npe.float32)
                            _ua_np = _npe.array([_uax.x, _uax.y, _uax.z], dtype=_npe.float32)
                            _va_np = _npe.array([_vax.x, _vax.y, _vax.z], dtype=_npe.float32)
                            _vpos = {v.index: (_mw @ v.co) for v in _body_ob.data.vertices}
                            import math as _math_eye

                            _tan27 = _math_eye.tan(_math_eye.radians(27.0))
                            for _poly in _faces:
                                _pts = [(_uvl.data[_li].uv.x * _w, _uvl.data[_li].uv.y * _h) for _li in _poly.loop_indices]
                                _wpos = [_vpos[_vi] for _vi in _poly.vertices]
                                for _ti in range(1, len(_pts) - 1):
                                    (_ax, _ay), (_bx, _by), (_cx2, _cy2) = _pts[0], _pts[_ti], _pts[_ti + 1]
                                    _pa, _pb, _pc = _wpos[0], _wpos[_ti], _wpos[_ti + 1]
                                    _minx = max(0, int(min(_ax, _bx, _cx2)))
                                    _maxx = min(_w - 1, int(max(_ax, _bx, _cx2)))
                                    _miny = max(0, int(min(_ay, _by, _cy2)))
                                    _maxy = min(_h - 1, int(max(_ay, _by, _cy2)))
                                    if _maxx < _minx or _maxy < _miny:
                                        continue
                                    _gy, _gx = _npe.mgrid[_miny:_maxy + 1, _minx:_maxx + 1]
                                    _e0 = (_bx - _ax) * (_gy - _ay) - (_by - _ay) * (_gx - _ax)
                                    _e1 = (_cx2 - _bx) * (_gy - _by) - (_cy2 - _by) * (_gx - _bx)
                                    _e2 = (_ax - _cx2) * (_gy - _cy2) - (_ay - _cy2) * (_gx - _cx2)
                                    _inside = ((_e0 >= 0) & (_e1 >= 0) & (_e2 >= 0)) | ((_e0 <= 0) & (_e1 <= 0) & (_e2 <= 0))
                                    _denom = (_e0 + _e1 + _e2)
                                    _denom[_denom == 0] = 1.0
                                    _wa = (_e1 / _denom)
                                    _wb = (_e2 / _denom)
                                    _wc = (_e0 / _denom)
                                    _px = _wa * _pa.x + _wb * _pb.x + _wc * _pc.x - _center.x
                                    _py = _wa * _pa.y + _wb * _pb.y + _wc * _pc.y - _center.y
                                    _pz = _wa * _pa.z + _wb * _pb.z + _wc * _pc.z - _center.z
                                    _len = _npe.sqrt(_px * _px + _py * _py + _pz * _pz)
                                    _len[_len < 1e-9] = 1.0
                                    _cosang = _npe.clip((_px * _f_np[0] + _py * _f_np[1] + _pz * _f_np[2]) / _len, -1.0, 1.0)
                                    _theta = _npe.arccos(_cosang)
                                    _sinth = _npe.sin(_theta)
                                    _sinth[_sinth < 1e-4] = 1e-4
                                    _rad = _npe.tan(_theta) / _tan27 * _disc_r * 1.26
                                    _rad = _npe.minimum(_rad, 235.0)
                                    _du = (_px * _ua_np[0] + _py * _ua_np[1] + _pz * _ua_np[2]) / _len / _sinth * _rad
                                    _dv = (_px * _va_np[0] + _py * _va_np[1] + _pz * _va_np[2]) / _len / _sinth * _rad
                                    _sx = _npe.round(_dcx + _du).astype(int)
                                    _sy = _npe.round(_dcy + _dv).astype(int)
                                    _sx = _npe.clip(_sx, 0, _tw - 1)
                                    _sy = _npe.clip(_sy, 0, _th - 1)
                                    _sampled = _tarr[_sy, _sx]
                                    _reg = _arr[_miny:_maxy + 1, _minx:_maxx + 1]
                                    _reg[_inside] = _npe.concatenate([_sampled[_inside][:, :3], _npe.ones((_inside.sum(), 1), dtype=_npe.float32)], axis=1)
                                    _arr[_miny:_maxy + 1, _minx:_maxx + 1] = _reg
                            print(f"[IRIS-TEX] ilha {_idx} {_cor}: {len(_faces)} faces, textura projetada")
                    except Exception as _exc_geo:
                        print(f"[AVISO EYE-GEO] {_exc_geo}")
                _new = bpy.data.images.new("BodyIris", _w, _h, alpha=True)
                _new.pixels.foreach_set(_arr.ravel())
                _new.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src.filepath)), f"{name}_body_iris.png")
                _new.file_format = "PNG"
                _new.save()
                _node.image = _new
                print(f"[IRIS] {_eye_cols} aplicado no difuso de {name}")
                break
        except Exception as _exc_eye:
            print(f"[AVISO EYE] {_exc_eye}")
        # Vestir os globos separados: remover os globos fundidos (faces das ilhas
        # no corpo) e aplicar a textura heterocromica composta do pack
        # (disco esquerdo da textura = olho direito do personagem; direito = esquerdo).
        if _eye_ob is not None:
            try:
                import math as _math_eye
                import numpy as _npg

                _bm3 = bmesh.new()
                _bm3.from_mesh(basemesh.data)
                _uvl3 = _bm3.loops.layers.uv.active
                _del3 = []
                for _f3 in _bm3.faces:
                    _uvs3 = [l[_uvl3].uv for l in _f3.loops]
                    _uc3 = sum(_u.x for _u in _uvs3) / len(_uvs3)
                    _vc3 = sum(_u.y for _u in _uvs3) / len(_uvs3)
                    if (0.008 <= _uc3 <= 0.080 and 0.544 <= _vc3 <= 0.637) or (0.082 <= _uc3 <= 0.153 and 0.544 <= _vc3 <= 0.637):
                        _del3.append(_f3)
                bmesh.ops.delete(_bm3, geom=_del3, context="FACES_ONLY")
                _bm3.to_mesh(basemesh.data)
                _bm3.free()
                _repo_eye_tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "eyes", "hetero_brown_amber.png")
                _repo_violet_tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "eyes", "violet_eyes_small.png")
                _skip_recolor3 = os.path.isfile(_repo_eye_tex) and str(_eye_cols[1]) == "amber"
                _use_violet3 = os.path.isfile(_repo_violet_tex) and str(_eye_cols[0]) == "violet" and str(_eye_cols[1]) == "violet"
                if _use_violet3:
                    _texp3 = _repo_violet_tex
                    _skip_recolor3 = True
                elif _skip_recolor3:
                    _texp3 = _repo_eye_tex
                else:
                    _texp3 = AssetService.find_asset_absolute_path("wojackowl_brown_eyes_toon/brown_eye_toon.png", asset_subdir="eyes/materials") if AssetService is not None else None
                if _texp3:
                    _timg3 = bpy.data.images.load(str(_texp3), check_existing=False)
                    _timg3.update()
                    _tw3, _th3 = _timg3.size
                    _tarr3 = _npg.empty(len(_timg3.pixels), dtype=_npg.float32)
                    _timg3.pixels.foreach_get(_tarr3)
                    _tarr3 = _tarr3.reshape(_th3, _tw3, 4).copy()
                    _flat3 = {"violet": (0.42, 0.18, 0.72), "pink": (0.85, 0.35, 0.55), "amber": (0.80, 0.35, 0.02)}
                    _discs3 = [((299.0, float(_th3 - 1 - 723)), str(_eye_cols[0])), ((718.0, float(_th3 - 1 - 304)), str(_eye_cols[1]))]
                    for (_dcx3, _dcy3), _cor3 in _discs3:
                        if _cor3 not in _flat3 or _skip_recolor3:
                            continue
                        _ty3, _tx3 = _npg.mgrid[0:_th3, 0:_tw3]
                        _td23 = (_tx3 - _dcx3) ** 2 + (_ty3 - _dcy3) ** 2
                        _lum3 = _tarr3[:, :, 0] * 0.2126 + _tarr3[:, :, 1] * 0.7152 + _tarr3[:, :, 2] * 0.0722
                        _imask3 = (_td23 <= 150.0 ** 2) & (_lum3 > 0.04)
                        _frgb3 = _flat3[_cor3]
                        _tarr3[_imask3, 0] = _frgb3[0]
                        _tarr3[_imask3, 1] = _frgb3[1]
                        _tarr3[_imask3, 2] = _frgb3[2]
                    _new3 = bpy.data.images.new("EyeHetero", _tw3, _th3, alpha=True)
                    _new3.pixels.foreach_set(_tarr3.ravel())
                    _new3.filepath_raw = os.path.join(os.path.dirname(str(_texp3)), f"{name}_eyes_hetero.png")
                    _new3.file_format = "PNG"
                    _new3.save()
                    _emat3 = bpy.data.materials.new(name=f"M_{name}_EyesHetero")
                    _emat3.use_nodes = True
                    _bsdf3 = next(n for n in _emat3.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    _bsdf3.inputs["Roughness"].default_value = 0.25
                    _tex3 = _emat3.node_tree.nodes.new("ShaderNodeTexImage")
                    _tex3.image = _new3
                    _emat3.node_tree.links.new(_tex3.outputs["Color"], _bsdf3.inputs["Base Color"])
                    _eye_ob.data.materials.clear()
                    _eye_ob.data.materials.append(_emat3)
                    # Pitch do olhar: o polo da malha de olho aponta para cima/frente;
                    # rotacionar cada globo em torno do proprio centro p/ olhar reto.
                    import math as _math_eye

                    _pitch = 0.35
                    _cos_p, _sin_p = _math_eye.cos(_pitch), _math_eye.sin(_pitch)
                    for _side in (-1.0, 1.0):
                        _vs = [v for v in _eye_ob.data.vertices if v.co.x * _side > 0]
                        if not _vs:
                            continue
                        _px0 = sum(v.co.x for v in _vs) / len(_vs)
                        _py0 = sum(v.co.y for v in _vs) / len(_vs)
                        _pz0 = sum(v.co.z for v in _vs) / len(_vs)
                        for _v in _vs:
                            _dy, _dz = _v.co.y - _py0, _v.co.z - _pz0
                            _v.co.y = _py0 + _dy * _cos_p - _dz * _sin_p
                            _v.co.z = _pz0 + _dy * _sin_p + _dz * _cos_p
                    print("[EYE-PITCH] globos rotacionados +0,35 rad no X por centro")
                    print(f"[EYE-HETERO] globos vestidos, {_eye_cols} faces removidas={len(_del3)}")
            except Exception as _exc_eh:
                print(f"[AVISO EYE-HETERO] {_exc_eh}")
        _brow_tint = cfg.get("brow_tint")
        if _brow_tint:
            try:
                import numpy as _np3

                for _ob in bpy.data.objects:
                    if "eyebrow" not in _ob.name.lower():
                        continue
                    for _mat in _ob.data.materials:
                        if _mat is None or not _mat.node_tree:
                            continue
                        for _node in _mat.node_tree.nodes:
                            if _node.type == "TEX_IMAGE" and _node.image is not None:
                                _src3 = _node.image
                                _w3, _h3 = _src3.size
                                _arr3 = _np3.empty(len(_src3.pixels), dtype=_np3.float32)
                                _src3.pixels.foreach_get(_arr3)
                                _arr3 = _arr3.reshape(_h3, _w3, 4)
                                _arr3[:, :, :3] = _np3.clip(_arr3[:, :, :3] * _np3.array(_brow_tint, dtype=_np3.float32), 0.0, 1.0)
                                _new3 = bpy.data.images.new("BrowTint", _w3, _h3, alpha=True)
                                _new3.pixels.foreach_set(_arr3.ravel())
                                _new3.filepath_raw = os.path.join(os.path.dirname(bpy.path.abspath(_src3.filepath)), "eyebrow_tint.png")
                                _new3.file_format = "PNG"
                                _new3.save()
                                _node.image = _new3
                                break
            except Exception as _exc3:
                print(f"[AVISO BROW TINT] {_exc3}")

        # Volume do cabelo ao redor do crânio (fecha a coroa rala do fit; cards de mecha ficam maiores)
        _bulge = cfg.get("hair_bulge")
        if _bulge:
            _top = 0.0
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and "long01" in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _top = max(_top, (_ob.matrix_world @ _v.co).z)
            _c = Vector((0.0, 0.0, _top * 0.88))
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and "long01" in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co.x = _c.x + (_v.co.x - _c.x) * _bulge
                        _v.co.y = _c.y + (_v.co.y - _c.y) * 1.03
                        _v.co.z = _c.z + (_v.co.z - _c.z) * _bulge
        # Deslocar o cabelo (cfg["hair_shift"]=[dx,dy,dz] em metros): libera o rosto
        # quando a franja/mecha frontal cobre os olhos (provado no wavy_bob do Dimitri).
        _hair_shift = cfg.get("hair_shift")
        if _hair_shift:
            _hfrag = str(cfg.get("hair_asset", "")).replace(".mhclo", "").lower()
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _hfrag and _hfrag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co.x += float(_hair_shift[0])
                        _v.co.y += float(_hair_shift[1])
                        _v.co.z += float(_hair_shift[2])
                    print(f"[HAIR_SHIFT] {_ob.name}: {_hair_shift}")

        # Sobrancelha com cor flat (desconecta o diffuse claro; mantém o alpha dos fios)
        if cfg.get("brow_flat") is not None:
            for _ob in bpy.data.objects:
                if "eyebrow" not in _ob.name.lower():
                    continue
                for _mat in _ob.data.materials:
                    if _mat is None or not _mat.node_tree:
                        continue
                    for _node in _mat.node_tree.nodes:
                        if _node.type == "BSDF_PRINCIPLED":
                            _inp = _node.inputs.get("Base Color")
                            if _inp is not None:
                                for _link in list(_mat.node_tree.links):
                                    if _link.to_socket == _inp:
                                        _mat.node_tree.links.remove(_link)
                                _inp.default_value = (*cfg["brow_flat"], 1.0)

        # Regata procedural: remove as mangas das peças listadas em cfg["sleeveless"] (faces altas e laterais).
        # ATENÇÃO (provado no Mamba): em peça justa o critério x/z apaga o tronco junto — só usar com render de conferência.
        _sleeveless = cfg.get("sleeveless") or []
        if _sleeveless:
            try:
                for _ob in bpy.data.objects:
                    if _ob.type != "MESH" or not any(fr in _ob.name.lower() for fr in _sleeveless):
                        continue
                    _top_z = max((_ob.matrix_world @ Vector(c)).z for c in _ob.bound_box)
                    _bm2 = bmesh.new()
                    _bm2.from_mesh(_ob.data)
                    _faces = []
                    for _f in _bm2.faces:
                        _cen = _f.calc_center_median()
                        if abs(_cen.x) > 0.165 and _cen.z > _top_z - 0.32:
                            _faces.append(_f)
                    bmesh.ops.delete(_bm2, geom=_faces, context="FACES_ONLY")
                    _bm2.to_mesh(_ob.data)
                    _bm2.free()
                    print(f"[SLEEVELESS] {_ob.name}: {len(_faces)} faces removidas (top_z={_top_z:.2f})")
            except Exception as _exc4:
                print(f"[AVISO SLEEVELESS] {_exc4}")

        # Regata procedural: remove as mangas das peças listadas em cfg["sleeveless"] (faces altas e laterais).
        # ATENÇÃO (provado no Mamba): em peça justa o critério x/z apaga o tronco junto — só usar com render de conferência.
        _sleeveless = cfg.get("sleeveless") or []
        if _sleeveless:
            try:
                for _ob in bpy.data.objects:
                    if _ob.type != "MESH" or not any(fr in _ob.name.lower() for fr in _sleeveless):
                        continue
                    _top_z = max((_ob.matrix_world @ Vector(c)).z for c in _ob.bound_box)
                    _bm2 = bmesh.new()
                    _bm2.from_mesh(_ob.data)
                    _faces = []
                    for _f in _bm2.faces:
                        _cen = _f.calc_center_median()
                        if abs(_cen.x) > 0.165 and _cen.z > _top_z - 0.32:
                            _faces.append(_f)
                    bmesh.ops.delete(_bm2, geom=_faces, context="FACES_ONLY")
                    _bm2.to_mesh(_ob.data)
                    _bm2.free()
                    print(f"[SLEEVELESS] {_ob.name}: {len(_faces)} faces removidas (top_z={_top_z:.2f})")
            except Exception as _exc4:
                print(f"[AVISO SLEEVELESS] {_exc4}")

        # Assar as morphs (shape keys do macro) na base ANTES de decimar: limpar as chaves
        # revertia a malha ao basis generico e dessincronizava ossos/pivos (Spike 01.0: fator ~0.88).
        for _ob in list(bpy.data.objects):
            if _ob.type == "MESH" and _ob.data.shape_keys and len(_ob.data.shape_keys.key_blocks) > 1:
                _dg = bpy.context.evaluated_depsgraph_get()
                _ob.data = bpy.data.meshes.new_from_object(_ob.evaluated_get(_dg), depsgraph=_dg)
        # Orcamento Iris Xe: o corpo MPFB sai com ~37k polys -> ratio 0.20 mira <=8k (0.28 deu 10.352 tris no spike).
        _hair_frag = str(cfg.get("hair_asset", "")).replace(".mhclo", "").lower()
        for _ob in [o for o in bpy.data.objects if o.type == "MESH"]:
            _lower = _ob.name.lower()
            if "eyebrow" in _lower or "eyelashes" in _lower or "low-poly" in _lower:
                continue  # Spike S0.3: decimar malhas finas afunda sobrancelha na cabeca; globos (86 faces) viram piramide e distorcem a iris
            _is_hair = ("hair" in _lower) or (_hair_frag and _hair_frag in _lower)
            if not _is_hair and len(_ob.data.polygons) > 4000 and float(cfg.get("decimate_cloth", 0.35)) > 0.5:
                continue  # pecas densas hm08 (ex.: trench): decimacao agressiva colapsa a malha fina; moderada (<=0.5) e segura
            if _is_hair and not cfg.get("decimate_hair"):
                continue  # Spike S0.3: idem cabelo, salvo preset com decimate_hair explicito
            try:
                _dec = _ob.modifiers.new("Decimate_IrisXe", "DECIMATE")
                if _ob == basemesh:
                    _dec.ratio = cfg.get("decimate_body", 0.20)
                elif _is_hair:
                    _dec.ratio = float(cfg["decimate_hair"])
                else:
                    _dec.ratio = cfg.get("decimate_cloth", 0.35)
                bpy.context.view_layer.objects.active = _ob
                _ob.select_set(True)
                bpy.ops.object.modifier_apply(modifier=_dec.name)
                _ob.select_set(False)
            except Exception as _exc:
                print(f"[AVISO DECIMATE] {_ob.name}: {_exc}")

        # Corrigir faces invertidas do torso (decimate pode virar faces -> buraco
        # por cull_back na Godot): virar face cuja normal horizontal opoe a radial
        # do eixo do corpo (so na faixa do tronco; mangas/pernas fora do criterio).
        try:
            _Htot = max((basemesh.matrix_world @ Vector(_cv)).z for _cv in basemesh.bound_box)
            _axis_y = sum((basemesh.matrix_world @ Vector(_cv)).y for _cv in basemesh.bound_box) / 8.0
            for _ob in bpy.data.objects:
                if _ob.type != "MESH" or _ob == basemesh:
                    continue
                _bm4 = bmesh.new()
                _bm4.from_mesh(_ob.data)
                _flipped = 0
                for _f4 in _bm4.faces:
                    _cw = _ob.matrix_world @ _f4.calc_center_median()
                    if not (0.55 * _Htot < _cw.z < 0.88 * _Htot and abs(_cw.x) < 0.20):
                        continue
                    _n4 = _ob.matrix_world.to_3x3() @ _f4.normal
                    _radx, _rady = _cw.x, _cw.y - _axis_y
                    if _n4.x * _radx + _n4.y * _rady < 0:
                        _f4.normal_flip()
                        _flipped += 1
                _bm4.to_mesh(_ob.data)
                _bm4.free()
                if _flipped:
                    print(f"[NORMALS] {_ob.name}: {_flipped} faces viradas")
        except Exception as _exc_n:
            print(f"[AVISO NORMALS] {_exc_n}")

        # Encurtar peças selecionadas abaixo do pivô Z (ex.: cardigan longo -> casaco na coxa)
        _shorten = cfg.get("shorten") or {}
        for _frag, _spec in _shorten.items():
            _pivot, _factor = float(_spec[0]), float(_spec[1])
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _frag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        if _v.co.z < _pivot:
                            _v.co.z = _pivot + (_v.co.z - _pivot) * _factor
                    print(f"[SHORTEN] {_ob.name}: hem abaixo de {_pivot} x{_factor}")

        # Inflar peças de roupa selecionadas ao longo das normais (fit: tira a malha de dentro da pele apos o Decimate)
        _inflate = cfg.get("inflate") or {}
        for _frag, _off in _inflate.items():
            for _ob in bpy.data.objects:
                if _ob.type == "MESH" and _frag in _ob.name.lower():
                    for _v in _ob.data.vertices:
                        _v.co += _v.normal * float(_off)
                    print(f"[INFLATE] {_ob.name}: {float(_off)}m ao longo das normais")

        # Pele chapada do preset so quando NAO ha skin_mhmat (GAMEENGINE ja aplicou a textura do pack).
        if not cfg.get("skin_mhmat"):
            _skin_mat = make_mat(f"M_{name}_Skin", cfg["skin"])
            if len(basemesh.data.materials) == 0:
                basemesh.data.materials.append(_skin_mat)
            else:
                basemesh.data.materials[0] = _skin_mat
        # Barba com cor flat no mesmo tom do cabelo (apos canonizar: o diffuse quase preto satura o tint)
        _beard_flat = cfg.get("beard_flat")
        if _beard_flat is not None:
            for _ob in bpy.data.objects:
                if "beard" not in _ob.name.lower():
                    continue
                for _mat in _ob.data.materials:
                    if _mat is None or not _mat.node_tree:
                        continue
                    for _node in _mat.node_tree.nodes:
                        if _node.type == "BSDF_PRINCIPLED":
                            _inp = _node.inputs.get("Base Color")
                            if _inp is not None:
                                for _link in list(_mat.node_tree.links):
                                    if _link.to_socket == _inp:
                                        _mat.node_tree.links.remove(_link)
                                _inp.default_value = (*_beard_flat, 1.0)

        attach_accessories(arm_obj, cfg, is_mpfb=True)
        print(f"[MPFB2 NOIR OK] {name} ({len(basemesh.data.polygons)} polys)")
        return arm_obj
    except Exception as exc:
        print(f"[AVISO MPFB2] Fallback orgânico para {name} ({exc})")
        clear_scene()
        return None


def build_organic_sculpt_human(name: str, cfg: dict) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("HumanoidRig")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    s = 0.90 + cfg["height"] * 0.16
    bones_def = {
        "Hips":       (None, (0, 0, 0.90), (0, 0, 1.05)),
        "Spine":      ("Hips", (0, 0, 1.05), (0, 0, 1.46)),
        "Head":       ("Spine", (0, 0, 1.48), (0, 0, 1.74)),
        "UpperArm_L": ("Spine", (-0.21, 0, 1.42), (-0.24, 0, 1.13)),
        "LowerArm_L": ("UpperArm_L", (-0.24, 0, 1.13), (-0.24, 0, 0.85)),
        "UpperArm_R": ("Spine", (0.21, 0, 1.42), (0.24, 0, 1.13)),
        "LowerArm_R": ("UpperArm_R", (0.24, 0, 1.13), (0.24, 0, 0.85)),
        "Thigh_L":    ("Hips", (-0.10, 0, 0.90), (-0.10, 0, 0.48)),
        "Shin_L":     ("Thigh_L", (-0.10, 0, 0.48), (-0.10, 0, 0.04)),
        "Thigh_R":    ("Hips", (0.10, 0, 0.90), (0.10, 0, 0.48)),
        "Shin_R":     ("Thigh_R", (0.10, 0, 0.48), (0.10, 0, 0.04)),
    }
    created = {}
    for bn, (par, h, t) in bones_def.items():
        b = eb.new(bn)
        b.head, b.tail = Vector(h) * s, Vector(t) * s
        if par:
            b.parent = created[par]
        created[bn] = b
    bpy.ops.object.mode_set(mode="OBJECT")

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    obj = bpy.data.objects.new(f"{name}_Body", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(make_mat(f"M_{name}_Cloth", cfg["cloth"]))
    obj.data.materials.append(make_mat(f"M_{name}_Skin", cfg["skin"]))
    obj.data.materials.append(make_mat(f"M_{name}_Hair", cfg["hair"]))

    bm = bmesh.new()
    vert_to_bone: list[tuple[int, str]] = []
    parts = [
        ("Hips",       (0, 0, 0.94),      (0.15, 0.11, 0.11), 0, False),
        ("Spine",      (0, 0, 1.26),      (0.18, 0.12, 0.22), 0, False),
        ("Head",       (0, 0, 1.60),      (0.105, 0.115, 0.13), 1, True),
        ("Head",       (0, 0.02, 1.66),   (0.115, 0.125, 0.09), 2, True),
        ("UpperArm_L", (-0.22, 0, 1.27),  (0.055, 0.055, 0.15), 0, False),
        ("LowerArm_L", (-0.24, 0, 0.99),  (0.045, 0.045, 0.14), 1, False),
        ("UpperArm_R", (0.22, 0, 1.27),   (0.055, 0.055, 0.15), 0, False),
        ("LowerArm_R", (0.24, 0, 0.99),   (0.045, 0.045, 0.14), 1, False),
        ("Thigh_L",    (-0.10, 0, 0.69),  (0.072, 0.075, 0.21), 0, False),
        ("Shin_L",     (-0.10, 0, 0.26),  (0.055, 0.060, 0.22), 0, False),
        ("Thigh_R",    (0.10, 0, 0.69),   (0.072, 0.075, 0.21), 0, False),
        ("Shin_R",     (0.10, 0, 0.26),   (0.055, 0.060, 0.22), 0, False),
    ]
    if cfg.get("coat"):
        parts.append(("Hips", (0, 0, 0.78), (0.19, 0.14, 0.18), 0, False))

    for bn, c, rad, mat_idx, is_sph in parts:
        before = len(bm.verts)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0) if is_sph else bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.85, radius2=1.0, depth=2.0)
        for v in ret["verts"]:
            v.co.x = (v.co.x * rad[0] + c[0]) * s
            v.co.y = (v.co.y * rad[1] + c[1]) * s
            v.co.z = (v.co.z * rad[2] + c[2]) * s
        for f in set(f for v in ret["verts"] for f in v.link_faces):
            f.material_index = mat_idx
            f.smooth = True
        bm.verts.ensure_lookup_table()
        for idx in range(before, len(bm.verts)):
            vert_to_bone.append((idx, bn))

    bm.to_mesh(mesh)
    bm.free()
    for b in arm_obj.data.bones:
        obj.vertex_groups.new(name=b.name)
    for v_idx, bn in vert_to_bone:
        obj.vertex_groups[bn].add([v_idx], 1.0, "REPLACE")
    obj.parent = arm_obj
    obj.modifiers.new("Armature", "ARMATURE").object = arm_obj
    attach_accessories(arm_obj, cfg, is_mpfb=False)
    print(f"[FALLBACK ORGÂNICO] {name} gerado")
    return arm_obj


def build_creature_metaball(name: str, cfg: dict) -> bpy.types.Object:
    s = cfg["scale"]
    mball = bpy.data.metaballs.new(f"{name}_MB")
    mball.resolution = 0.08 * s
    mb_obj = bpy.data.objects.new(f"{name}_MBObj", mball)
    bpy.context.collection.objects.link(mb_obj)

    if cfg["quadruped"]:
        pts = [
            ((0, -0.35, 0.55), 0.24), ((0, 0.0, 0.58), 0.26), ((0, 0.45, 0.65), 0.22),
            ((0, 0.72, 0.72), 0.17), ((-0.18, 0.35, 0.28), 0.11), ((0.18, 0.35, 0.28), 0.11),
            ((-0.18, -0.35, 0.28), 0.11), ((0.18, -0.35, 0.28), 0.11),
        ]
    else:
        pts = [
            ((0, 0, 0.95), 0.20), ((0, -0.05, 1.32), 0.26), ((0, -0.14, 1.68), 0.16),
            ((-0.26, -0.08, 1.35), 0.10), ((0.26, -0.08, 1.35), 0.10),
            ((-0.14, 0.02, 0.55), 0.11), ((0.14, 0.02, 0.55), 0.11),
        ]
    for co, r in pts:
        el = mball.elements.new()
        el.co, el.radius = Vector(co) * s, r * s

    bpy.context.view_layer.objects.active = mb_obj
    mb_obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    mesh_obj = bpy.context.active_object
    mesh_obj.name = f"{name}_Mesh"
    mesh_obj.data.materials.append(make_mat(f"M_{name}", cfg["color"], 0.62))

    arm_data = bpy.data.armatures.new("CreatureRig")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    root = arm_data.edit_bones.new("Hips")
    root.head, root.tail = (0, 0, 0.6 * s), (0, 0, 1.0 * s)
    spine = arm_data.edit_bones.new("Spine")
    spine.head, spine.tail = (0, 0, 1.0 * s), (0, 0, 1.5 * s)
    spine.parent = root
    bpy.ops.object.mode_set(mode="OBJECT")

    vg = mesh_obj.vertex_groups.new(name="Hips")
    vg.add(list(range(len(mesh_obj.data.vertices))), 1.0, "REPLACE")
    mesh_obj.parent = arm_obj
    mesh_obj.modifiers.new("Armature", "ARMATURE").object = arm_obj
    print(f"[METABALL CREATURE OK] {name}")
    return arm_obj


def resolve_bone(arm_obj: bpy.types.Object, candidates: tuple[str, ...]) -> str | None:
    names = {b.name.lower(): b.name for b in arm_obj.pose.bones}
    for c in candidates:
        if c.lower() in names:
            return names[c.lower()]
    return None


def bake_animations(arm_obj: bpy.types.Object) -> None:
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    b_hips = resolve_bone(arm_obj, ("Hips", "pelvis", "root"))
    b_spine = resolve_bone(arm_obj, ("Spine", "spine_01", "spine_02"))
    b_arm_l = resolve_bone(arm_obj, ("UpperArm_L", "upperarm_l"))
    b_arm_r = resolve_bone(arm_obj, ("UpperArm_R", "upperarm_r"))
    b_larm_r = resolve_bone(arm_obj, ("LowerArm_R", "lowerarm_r"))
    b_thigh_l = resolve_bone(arm_obj, ("Thigh_L", "thigh_l"))
    b_thigh_r = resolve_bone(arm_obj, ("Thigh_R", "thigh_r"))
    b_shin_l = resolve_bone(arm_obj, ("Shin_L", "calf_l"))
    b_shin_r = resolve_bone(arm_obj, ("Shin_R", "calf_r"))

    def make_action(act_name: str, fn, length: int) -> None:
        act = bpy.data.actions.new(act_name)
        arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        for f in range(1, length + 2):
            t = (f - 1) / float(length)
            rot_map, hz = fn(t)
            for pb in arm_obj.pose.bones:
                pb.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
                if pb.name == b_hips:
                    pb.location = (0.0, 0.0, hz)
                    pb.keyframe_insert(data_path="location", frame=f)
                if pb.name in rot_map:
                    rx, ry, rz = rot_map[pb.name]
                    pb.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ")
                pb.keyframe_insert(data_path="rotation_euler", frame=f)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = act_name
        track.strips.new(act_name, 1, act)
        arm_obj.animation_data.action = None

    def put(m: dict, bn: str | None, rot: tuple[float, float, float]) -> None:
        if bn:
            m[bn] = rot

    def idle_fn(t: float):
        m = {}
        put(m, b_spine, (math.sin(t * 2 * math.pi) * 2.5, 0, 0))
        return m, 0.0

    def walk_fn(t: float):
        m, s, c = {}, math.sin(t * 2 * math.pi), math.cos(t * 2 * math.pi)
        put(m, b_thigh_l, (s * 30.0, 0, 0)); put(m, b_thigh_r, (-s * 30.0, 0, 0))
        put(m, b_shin_l, (max(0.0, -c) * 26.0, 0, 0)); put(m, b_shin_r, (max(0.0, c) * 26.0, 0, 0))
        put(m, b_arm_l, (-s * 20.0, 0, 0)); put(m, b_arm_r, (s * 20.0, 0, 0))
        return m, abs(s) * 0.03

    def run_fn(t: float):
        m, s, c = {}, math.sin(t * 2 * math.pi), math.cos(t * 2 * math.pi)
        put(m, b_spine, (15.0, 0, 0))
        put(m, b_thigh_l, (s * 48.0, 0, 0)); put(m, b_thigh_r, (-s * 48.0, 0, 0))
        put(m, b_shin_l, (max(0.0, -c) * 45.0, 0, 0)); put(m, b_shin_r, (max(0.0, c) * 45.0, 0, 0))
        put(m, b_arm_l, (-s * 38.0, 0, 0)); put(m, b_arm_r, (s * 38.0, 0, 0))
        return m, abs(s) * 0.06

    def crouch_fn(t: float):
        m = {}
        put(m, b_spine, (22.0, 0, 0))
        put(m, b_thigh_l, (-52.0, 0, 0)); put(m, b_shin_l, (62.0, 0, 0))
        put(m, b_thigh_r, (-52.0, 0, 0)); put(m, b_shin_r, (62.0, 0, 0))
        return m, -0.26

    def aim_fn(t: float):
        m = {}
        put(m, b_arm_r, (-78.0, 0, 0)); put(m, b_larm_r, (-16.0, 0, 0))
        return m, 0.0

    def limp_fn(t: float):
        m, s = {}, math.sin(t * 2 * math.pi)
        put(m, b_spine, (9.0, 0, s * 7.5))
        put(m, b_thigh_l, (s * 14.0, 0, 0)); put(m, b_thigh_r, (-s * 26.0, 0, 0))
        return m, -0.05 + s * 0.04

    def attack_fn(t: float):
        m, s = {}, math.sin(t * math.pi)
        put(m, b_spine, (-15.0 + s * 35.0, 0, 0))
        put(m, b_arm_l, (-s * 95.0, 0, 0)); put(m, b_arm_r, (-s * 95.0, 0, 0))
        return m, s * 0.05

    for act_name, fn, frames in (
        ("Idle", idle_fn, 24), ("Walk", walk_fn, 24), ("Run", run_fn, 16),
        ("Crouch", crouch_fn, 12), ("Aim_Flashlight", aim_fn, 12),
        ("Inspect", aim_fn, 12), ("Injured_Limp", limp_fn, 24), ("Attack", attack_fn, 12),
    ):
        make_action(act_name, fn, frames)
    bpy.ops.object.mode_set(mode="OBJECT")


def export_fbx(out_path: str) -> None:
    """Personagens/criaturas exportam em FBX: o GLB deste rig sai com binding deformado
    no reimport (provado no Spike 01.0 — ver PATCH-UPDATE [SPIKE-01.0]/FBX); o FBX nao.
    Cenarios/kits estaticos continuam GLB pelos seus proprios exportadores."""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=os.path.abspath(out_path), use_selection=False, apply_unit_scale=True,
        bake_space_transform=True, object_types={"ARMATURE", "MESH"},
        use_mesh_modifiers=True, add_leaf_bones=False, armature_nodetype="NULL",
        mesh_smooth_type="FACE", use_tspace=True, primary_bone_axis="Y", secondary_bone_axis="X",
        bake_anim=True, bake_anim_use_nla_strips=True, bake_anim_use_all_bones=True,
        bake_anim_step=1, path_mode="COPY",
    )
    print(f"[CHAR FBX OK] {out_path}")


export_glb = export_fbx  # compat: scripts antigos do Sprint-01 chamavam export_glb


def main() -> None:
    args = parse_args()
    all_keys = list(HUMAN_PRESETS.keys()) + list(CREATURE_PRESETS.keys())
    targets = all_keys if args.preset == "all" else [args.preset]
    for key in targets:
        clear_scene()
        if key in HUMAN_PRESETS:
            arm_obj = try_build_mpfb2_human(key, HUMAN_PRESETS[key])
            if arm_obj is None:
                arm_obj = build_organic_sculpt_human(key, HUMAN_PRESETS[key])
        elif key in CREATURE_PRESETS:
            arm_obj = build_creature_metaball(key, CREATURE_PRESETS[key])
        else:
            raise ValueError(f"Preset desconhecido: {key}")
        bake_animations(arm_obj)
        export_fbx(os.path.join(args.out, f"{key}.fbx"))


if __name__ == "__main__":
    main()
```

---

## 7. `tools/gen_audio.py` — ÁUDIO ALGORÍTMICO (15 `.OGG` BASE + 7 CUES DE TRILHA NO §10.3 + NYQUIST AUDACITY)

```python
#!/usr/bin/env python3
"""
tools/gen_audio.py
Uso:
  python tools/gen_audio.py --all --out assets/audio
"""
import argparse
import os
import shutil
import subprocess
import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100


def save_audio(samples: np.ndarray, out_dir: str, rel_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.join(out_dir, rel_path)), exist_ok=True)
    peak = float(np.max(np.abs(samples)))
    if peak > 0.0:
        samples = samples / max(peak, 1.0) * 0.88
    pcm16 = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    wav_path = os.path.join(out_dir, f"{rel_path}.wav")
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm16.tobytes())
    if shutil.which("ffmpeg"):
        ogg_path = os.path.join(out_dir, f"{rel_path}.ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-c:a", "libvorbis", "-q:a", "4", ogg_path], check=True)
        os.remove(wav_path)
        print(f"[OGG OK] {ogg_path}")
    else:
        print(f"[WAV OK] {wav_path}")


def lowpass(sig: np.ndarray, cutoff: float) -> np.ndarray:
    c = float(np.mean(cutoff)) if isinstance(cutoff, np.ndarray) else float(cutoff)
    b, a = butter(3, min(c / (SR * 0.5), 0.95), btype="low")
    return lfilter(b, a, sig)


def bandpass(sig: np.ndarray, low: float, high: float) -> np.ndarray:
    b, a = butter(2, [max(float(low) / (SR * 0.5), 0.001), min(float(high) / (SR * 0.5), 0.95)], btype="band")
    return lfilter(b, a, sig)


def gen_drone_mist(duration: float = 16.0) -> np.ndarray:
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.125 * t)
    sig = 0.5 * np.sin(2 * np.pi * 36.71 * t) + 0.3 * np.sin(2 * np.pi * 55.0 * t + 0.4 * np.sin(2 * np.pi * 0.25 * t)) + 0.2 * np.sin(2 * np.pi * 116.54 * t) * lfo
    wind_raw = np.random.default_rng(7).normal(0, 0.25, len(t))
    wind = lowpass(wind_raw, 180.0) * (1.0 - lfo) + lowpass(wind_raw, 460.0) * lfo
    fade = int(SR * 0.5)
    env = np.ones_like(t); env[:fade] = np.linspace(0, 1, fade); env[-fade:] = np.linspace(1, 0, fade)
    return (sig + wind) * env


def gen_tension_chase(duration: float = 8.0) -> np.ndarray:
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    beat = (t * (135.0 / 60.0)) % 1.0
    kick = np.sin(2 * np.pi * (42.0 + 90.0 * np.exp(-beat * 25.0)) * t) * np.exp(-beat * 14.0)
    metallic = bandpass(np.random.default_rng(99).normal(0, 0.35, len(t)), 600.0, 2200.0) * np.exp(-((t * 4.5) % 1.0) * 10.0)
    return 0.75 * kick + 0.4 * metallic


def gen_lab_hum(duration: float = 10.0) -> np.ndarray:
    t = np.linspace(0, duration, int(SR * duration), endpoint=False)
    hum = 0.4 * np.sin(2 * np.pi * 60.0 * t) + 0.25 * np.sin(2 * np.pi * 120.0 * t) + 0.15 * np.sin(2 * np.pi * 180.0 * t)
    clicks = (np.random.default_rng(13).random(len(t)) > 0.9997).astype(np.float32) * 0.6
    return lowpass(hum, 450.0) + bandpass(clicks, 1200.0, 4500.0)


def gen_footstep(surface: str) -> np.ndarray:
    dur = 0.22
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    noise = np.random.default_rng({"wood": 10, "water": 20, "gravel": 30, "metal": 40}[surface]).normal(0, 1.0, len(t))
    env = np.exp(-t * (28.0 if surface != "water" else 14.0))
    if surface == "wood":
        return (lowpass(noise, 550.0) + 0.5 * np.sin(2 * np.pi * 110.0 * t)) * env
    if surface == "water":
        return bandpass(noise, 500.0, 3200.0) * env
    if surface == "metal":
        return (bandpass(noise, 900.0, 3600.0) + np.sin(2 * np.pi * 340.0 * t) * 0.45) * np.exp(-t * 19.0)
    return bandpass(noise, 700.0, 2800.0) * env


def gen_cough() -> np.ndarray:
    t = np.linspace(0, 0.55, int(SR * 0.55), endpoint=False)
    burst = np.exp(-((t - 0.1) ** 2) / 0.004) + 0.8 * np.exp(-((t - 0.32) ** 2) / 0.005)
    return bandpass((np.random.default_rng(33).normal(0, 1.0, len(t)) + 0.4 * np.sin(2 * np.pi * 135.0 * t)) * burst, 300.0, 1800.0)


def gen_creak_floor() -> np.ndarray:
    dur = 0.75
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 160.0 + 70.0 * np.sin(2 * np.pi * 2.5 * t)
    pulses = np.sign(np.sin(2 * np.pi * 38.0 * t + 3.0 * np.sin(2 * np.pi * 6.0 * t)))
    return bandpass(pulses * np.sin(2 * np.pi * freq * t), 220.0, 1600.0) * np.sin(np.pi * t / dur)


def gen_fire_crackle() -> np.ndarray:
    dur = 2.0
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(88)
    pops = (rng.random(len(t)) > 0.996).astype(np.float32) * rng.uniform(0.3, 1.0, len(t))
    return lowpass(rng.normal(0, 0.22, len(t)), 420.0) + bandpass(pops, 1100.0, 4800.0)


def gen_camera_flash() -> np.ndarray:
    t = np.linspace(0, 0.35, int(SR * 0.35), endpoint=False)
    return np.random.default_rng(55).normal(0, 1.0, len(t)) * np.exp(-t * 95.0) + np.sin(2 * np.pi * (1800.0 + 3500.0 * t) * t) * 0.25 * np.exp(-t * 6.0)


def gen_radio_static() -> np.ndarray:
    t = np.linspace(0, 0.9, int(SR * 0.9), endpoint=False)
    return np.sin(2 * np.pi * 1450.0 * t) * np.exp(-t * 16.0) * 0.4 + bandpass(np.random.default_rng(64).normal(0, 0.8, len(t)), 500.0, 3200.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 9.0 * t))


def gen_forum_ping() -> np.ndarray:
    t = np.linspace(0, 0.28, int(SR * 0.28), endpoint=False)
    return (np.sin(2 * np.pi * 880.0 * t) * np.exp(-t * 18.0) + np.sin(2 * np.pi * 1320.0 * t) * np.exp(-np.maximum(t - 0.08, 0.0) * 20.0) * (t > 0.08)) * 0.6


def gen_monster_growl() -> np.ndarray:
    dur = 1.4
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    carrier = np.sin(2 * np.pi * 68.0 * t + np.sin(2 * np.pi * 24.0 * t) * 2.8)
    breath = lowpass(np.random.default_rng(77).normal(0, 0.5, len(t)), 900.0)
    return lowpass(carrier + breath, 1100.0) * (np.sin(np.pi * t / dur) ** 0.6)


def gen_heartbeat() -> np.ndarray:
    t = np.linspace(0, 0.85, int(SR * 0.85), endpoint=False)
    return np.exp(-((t - 0.12) ** 2) / 0.0018) * np.sin(2 * np.pi * 52.0 * t) + 0.75 * np.exp(-((t - 0.30) ** 2) / 0.0015) * np.sin(2 * np.pi * 46.0 * t)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=str, default="assets/audio")
    args = parser.parse_args()
    bank = {
        "music/music_serra_mist": gen_drone_mist(),
        "music/music_tension_chase": gen_tension_chase(),
        "music/music_lab_hum": gen_lab_hum(),
        "sfx/sfx_footstep_wood": gen_footstep("wood"),
        "sfx/sfx_footstep_water": gen_footstep("water"),
        "sfx/sfx_footstep_gravel": gen_footstep("gravel"),
        "sfx/sfx_footstep_metal": gen_footstep("metal"),
        "sfx/sfx_cough": gen_cough(),
        "sfx/sfx_creak_floor": gen_creak_floor(),
        "sfx/sfx_fire_crackle": gen_fire_crackle(),
        "sfx/sfx_camera_flash": gen_camera_flash(),
        "sfx/sfx_radio_static": gen_radio_static(),
        "sfx/sfx_forum_ping": gen_forum_ping(),
        "sfx/sfx_monster_growl": gen_monster_growl(),
        "sfx/sfx_heartbeat": gen_heartbeat(),
    }
    for rel_path, samples in bank.items():
        save_audio(samples, args.out, rel_path)


if __name__ == "__main__":
    main()
```

### Macro Nyquist Opcional para Audacity (Eco de Galeria + Rádio)
```lisp
(let* ((filtered (highpass2 (lowpass2 *track* 2400) 320))
       (distorted (clip (mult filtered 1.8) 0.75))
       (echo1 (mult (at 0.14 distorted) 0.35))
       (echo2 (mult (at 0.29 distorted) 0.18)))
  (sum distorted echo1 echo2))
```

---

## 8. PACOTE DE SHADERS GODOT 4.8 (`gl_compatibility` — CARTOON NOIR)

### 8.0. DIRETRIZ ATUAL (2026-12-16) — Par canônico `uuh_noir_*` (semi-realista Graphic Novel)
> Substitui a tentativa cartoon exagerada (diretriz completa: `CEREBRO/SPECS_ARTE.md`). Os shaders 8.1/8.2 abaixo ficam como legado dos kits/cenas já montados; personagens novos usam o par novo.

* `assets/shaders/uuh_noir_toon.gdshader` — Half-Lambert/Toon + Rim (`diffuse_toon`/`specular_toon`, `gl_compatibility`): uniforms `albedo_texture`, `roughness_texture` (`hint_roughness_r`), `normal_texture`, `albedo_tint`, `shadow_color/threshold/smoothness` (**`shadow_smoothness` 0.10–0.18**), `rim_color/intensity/threshold/smoothness`, `roughness_multiplier`, `specular_intensity`.
* `assets/shaders/uuh_noir_outline.gdshader` — inverted hull (`cull_front`, `unshaded`), uniform `outline_width` (**0.0015–0.004** conforme a escala; default do arquivo `0.0025`), ligado como **`next_pass`** do `ShaderMaterial` principal.
* Aplicação em lote: `scripts/apply_uuh_noir_material.gd` (@tool — anexar à cena, exports `shadow_smoothness`/`shadow_threshold`/`rim_intensity`/`outline_width`, botão "Aplicar UUH Noir"; varre `MeshInstance3D`, copia albedo/roughness/normal/tint dos `StandardMaterial3D` originais e aplica via `set_surface_override_material`).

### 8.1. `assets/shaders/toon_comic_noir.gdshader` (Preto Absoluto + Bandas *Wolf Among Us* + Rim Neon/Tropical) — legado
```glsl
shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 tint_color : source_color = vec4(1.0);
uniform vec4 shadow_tint : source_color = vec4(0.015, 0.015, 0.025, 1.0);
uniform vec4 rim_color : source_color = vec4(0.08, 0.90, 0.78, 1.0);
uniform float rim_power : hint_range(1.0, 8.0) = 3.8;
uniform float rim_strength : hint_range(0.0, 1.5) = 0.42;
uniform float shade_threshold : hint_range(-0.5, 0.5) = 0.06;

void fragment() {
    vec4 tex = texture(albedo_tex, UV);
    ALBEDO = tex.rgb * tint_color.rgb;
}

void light() {
    float ndl = dot(NORMAL, LIGHT);
    float band1 = smoothstep(shade_threshold - 0.03, shade_threshold + 0.03, ndl * ATTENUATION);
    float band2 = smoothstep(0.55, 0.62, ndl * ATTENUATION) * 0.22;
    vec3 lit = mix(shadow_tint.rgb, ALBEDO * (0.88 + band2), band1);
    float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
    DIFFUSE_LIGHT += lit * LIGHT_COLOR + rim_color.rgb * fresnel * rim_strength * ATTENUATION;
}
```

### 8.2. `assets/shaders/outline_inverted_hull.gdshader` (Traço Fino Europeu `0.008`)
```glsl
shader_type spatial;
render_mode cull_front, unshaded;

uniform vec4 outline_color : source_color = vec4(0.01, 0.01, 0.015, 1.0);
uniform float outline_width : hint_range(0.002, 0.03) = 0.008;

void vertex() {
    VERTEX += NORMAL * outline_width;
}

void fragment() {
    ALBEDO = outline_color.rgb;
}
```

### 8.3. `assets/shaders/flashlight_cone.gdshader`
```glsl
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;

uniform vec4 beam_color : source_color = vec4(1.0, 0.92, 0.78, 0.15);
uniform float fade_power : hint_range(0.5, 4.0) = 1.8;

void fragment() {
    float fresnel = pow(abs(dot(NORMAL, VIEW)), fade_power);
    float dist_fade = clamp(1.0 - UV.y, 0.0, 1.0);
    float dust = 0.85 + 0.15 * sin(UV.y * 18.0 - TIME * 1.4) * cos(UV.x * 12.0 + TIME * 0.7);
    ALBEDO = beam_color.rgb;
    ALPHA = beam_color.a * fresnel * dist_fade * dust;
}
```

### 8.4. `assets/shaders/murky_water.gdshader`
```glsl
shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform vec4 deep_color : source_color = vec4(0.03, 0.08, 0.07, 0.92);
uniform vec4 foam_color : source_color = vec4(0.12, 0.28, 0.22, 0.95);
uniform float speed = 0.6;

void fragment() {
    float w1 = sin(UV.x * 28.0 + TIME * speed) * cos(UV.y * 24.0 - TIME * speed * 0.8);
    float w2 = sin((UV.x + UV.y) * 18.0 - TIME * speed * 1.3);
    ALBEDO = mix(deep_color.rgb, foam_color.rgb, clamp((w1 + w2) * 0.18 + 0.2, 0.0, 1.0));
    ROUGHNESS = 0.14;
    METALLIC = 0.15;
    ALPHA = 0.90;
}
```

---

## 9. `tools/run_pipeline.py` — ORQUESTRADOR CLI COMPLETO

```python
#!/usr/bin/env python3
"""
tools/run_pipeline.py
Uso:
  python tools/run_pipeline.py --blender blender --step all
"""
import argparse
import shutil
import subprocess
import sys


def run(cmd: list[str]) -> None:
    print(f"[EXEC] {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", type=str, default="blender")
    parser.add_argument("--step", type=str, default="all", choices=["all", "textures", "terrain", "flora", "architecture", "characters", "audio"])
    args = parser.parse_args()

    if args.step in ("all", "textures"):
        run([sys.executable, "tools/gen_textures.py", "--all", "--out", "assets/textures"])
    if args.step in ("all", "terrain"):
        run([sys.executable, "tools/gen_terrain.py", "--all", "--out", "assets/terrain"])
    if args.step in ("all", "audio"):
        run([sys.executable, "tools/gen_audio.py", "--all", "--out", "assets/audio"])

    if args.step in ("all", "flora", "architecture", "characters"):
        if not shutil.which(args.blender):
            raise FileNotFoundError(f"Blender não encontrado: {args.blender}")
    if args.step in ("all", "flora"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_flora.py", "--", "--out", "assets/models/flora", "--tex", "assets/textures"])
    if args.step in ("all", "architecture"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_architecture.py", "--", "--kit", "all", "--out", "assets/models/kits", "--tex", "assets/textures"])
    if args.step in ("all", "characters"):
        run([args.blender, "-b", "--python-exit-code", "1", "-P", "tools/gen_characters.py", "--", "--preset", "all", "--out", "assets/models/characters"])

    print("[PIPELINE UUH COMPLETO COM SUCESSO]")


if __name__ == "__main__":
    main()
```

---

## 10. ADENDO LOTE B/C — PRODUÇÃO PARA AS 30 TRILHAS (assets, variantes, áudio +7 e validador)

> Este adendo **não reescreve** as Seções 1–9: ele lista só o que as trilhas detalhadas (`TRILHAS.MD`) e os troféus (`GDD.MD` §7) exigem a mais. Ordem de leitura: `TRILHAS.MD` (trilha ativa) → este adendo → a seção-base correspondente (§5 arquitetura, §6 personagens, §7 áudio).

### 10.1 Arquitetura — novos módulos de POI (sobre os 5 kits existentes)
Adicionar funções em `tools/gen_architecture.py` (mesmo padrão BMesh/headless das Seções 5 — sem tocar nos kits já definidos):
| Módulo novo | Serve às trilhas | Destino no jogo |
|---|---|---|
| `gen_cemetery_church_kit()` — cemitério, igreja gótica, mausoléus e cripta sob a igreja | TR-01 (covas 337/09), TR-20 (torre sineira), TR-29 (parente serra) | `assets/models/kits/cemiterio_igreja/` |
| `gen_library_interior()` — estantes/arquivo da Biblioteca | TR-02/03/08/11/17 (registros) | parte do kit `cidade_osasco` (interior) |
| `gen_transport_hub_kit()` — rodoviária + shopping (casca + estacionamento) | TR-01 (fofoca), TR-11 (terminais), TR-17/24 (chegada) | `…/kits/rodoviaria_shopping/` |
| `gen_school_kit()` — escola desativada (salas, secretaria, escadaria, telhado) | TR-22 | `…/kits/escola_vazia/` |
| `gen_drivein_kit()` — tela, sanitários, cabine | TR-23 (tambor lacrado) | `…/kits/drivein/` |
| `gen_confiscated_house()` — imóvel de 2 cômodos c/ sensores | TR-13 | `…/kits/casa_confiscada/` |
| `gen_hunter_cabins_kit()` — Cabana Norte, Bunker NE, Cabana Sul, Bunker da Encosta (interiores mínimos) | TR-04, TR-25, TR-03 | `…/kits/cabanas_bunkers/` |
| `gen_watchtower_kit()` — torre de vigia da Usina (cabine, escotilha, alavanca) | TR-19, TR-10, TR-27 | parte do kit `usina_atlantica` |
| `gen_ghost_station_kit()` — plataforma selada, poço de elevador, estação-museu, estação de manutenção | TR-28 | `…/kits/estacoes_fantasma/` |
| `gen_infirmary_modules()` — enfermaria, maternidade, sala de amostras, ala selada, darkroom | TR-30, TR-21, TR-14 | módulos do kit `usina_atlantica` (estrato 2) |
| `gen_underground_cinema()` — sala de cinema/bar subterrâneo | TR-16 | módulo do kit `galeria_catacumba` |
Dimensões/posições: sempre do `mapa-level-design-tapera.json` (célula = 50 m no mundo; nas cenas Z01–Z05, escala local com o `mapa_id` gravado no nó — nunca reconstruir o mundo 5×5 km contínuo).

### 10.2 Personagens — variantes por trilha (sobre a base MPFB2 da §6)
* **Facções (5):** sem modelos únicos — bases NPC existentes com **paleta de roupa + prop de arma** por facção: Tigres (streetwear + peças orientais, katana/facão), Sindicato (macacão industrial pesado, pé-de-cabra/marreta), Coletes Cinzas (corta-vento cinza-chumbo/preto, taser/cassetete), Ouroboros (terno escuro reforçado, pistola silenciada), Filhos do Velho Mundo (sobretudo/capuz/máscara ritual, adaga/besta). Novos parâmetros em `gen_characters.py`: `faction_palette`, `faction_prop`.
* **Bosses/criaturas nomeadas:** Joaquim Gonzalez (vampiro boss + variante morador vampirizado p/ TR-02), Karim mutante (silhueta humanoide curvada — reusar a base de criatura mais alta, postura nova), Povo-Anfíbio e jacaré gigante (já no bestiário-base; aqui só a **variante solitária/tímida** dos esgotos via parâmetro de comportamento, não modelo novo).
* **Fantasmas (6 arquétipos):** 1 base espectral reutilizável + shader de transparência; a diferença é comportamento/áudio (`GhostActor` do Adendo C07.2), não modelo novo por tipo. O `Visual` usa o material transparente existente com pulso de opacidade.
* **Serial Killer:** 2 silhuetas mascaradas (dia = NPC comum sem máscara; noite = máscara bizarra) sobre a base civil — nenhum modelo exclusivo.
* **Máscaras especiais animais (21 variantes da tabela §4.4):** **estágio 1 (demo):** 1 silhueta-base por personagem com troca de paleta/prop (a **Máscara de Raposa** da Kitsune ganha modelo próprio — é item de desbloqueio, §3.3); **estágio 2 (pós-demo):** modelos próprios por alinhamento, priorizando Anúbis (Samir, TR-01). Todos ≤ 8k tris (regra da §6).
* **Registro de licenças de assets (obrigatório — créditos do jogo):** pack-base `makehuman_system_assets` = **CC0**; cabelo `elvs_that_80s_babe_hair` (pack `hair02`) = **CC-BY de Elvaerwyn** (crédito obrigatório nos créditos do jogo e aqui); qualquer asset novo entra primeiro nesta lista com autor+licença antes de ser usado em preset.

### 10.3 Áudio — +7 cues de trilha (banco 15 → 22 `.ogg`)
Adicionar ao `gen_audio.py` (mesma síntese/DSP da §7, sem quebrar os 15 atuais): `marteladas_fantasma` (ritmo de bancada, loop interrompível), `respiracao_ansiosa` (loop de estado), `batimento_panico` (loop de camada), `sino_matriz`, `sino_escola` (sínteses metálicas distintas), `latidos_gravados` (latido + falante bandlimited), `chuva_galeria` (ruído filtrado c/ eco de galeria). Destino `assets/audio/sfx/`; o `AudioDirector` registra as chaves (Adendo C09.3). **Contagem:** ao gerar, atualizar `15 .ogg` → `22 .ogg` em `ESCOPO-GAME.MD`, `STATUS.MD` §3 e cabeçalhos dos Sprints 01/09 na mesma mudança.

### 10.3b Áudio v2 — híbrido procedural + ACE-Step 1.5 via MCP (opcional, com gate de viabilidade)
> **Duas vias, uma só pasta de destino final (`assets/audio/`):** a **Via A (canônica, determinística)** é o procedural da §7 expandido (loops seamless com crossfade de renderização 2×, stems de música sintetizada — pad menor detunado, pulso já existente, motivo dedilhado tipo Karplus-Strong e sinos FM — e a biblioteca de clima: goteiras, rajadas de vento, fauna distante sintetizada, portas/metais por ressonadores, pano, sussurros espectrais por formantes sem palavras e stingers dissonantes). A **Via B (opcional, faixas-herói)** usa geração musical por IA local via MCP conforme a pesquisa do Mestre: **ACE-Step 1.5** (modelo open-source; servidores MCP comunitários como ACE-Step Studio MCP / SongForge-MCP / AceDeck MCP via stdio — este último encaixa no OpenCode) para gerar variações por bioma/estado (menu, cidade-exploração, tensão, perseguição) salvando WAVs-fonte que entram em `assets/audio/music_ai/` **depois** de tratados (corte de loop + crossfade e normalização no Audacity, já instalado; export OGG). **Gate S0.6b antes de adotar a Via B:** gerar 1 faixa dark-ambient de ~30 s **nesta máquina** (i5-1235U, 16 GB, Iris Xe **sem CUDA** — CPU via GGUF/`acestep.cpp` deve ser lenta; rodar em lote noturno é aceitável se a qualidade compensar), medir tempo/tamanho e **conferir a licença do modelo e do servidor** antes de qualquer uso comercial; se reprovar em tempo/licença/qualidade, fica só a Via A. **Fora de escopo p/ este jogo:** 8-Bit Music MCP (estética chiptune incompatível com o noir), Mirli/Soundbox (pede GPU intermediária) e REAPER MCP (sem REAPER instalado — o papel de mix/master fica com o Audacity). O `AudioDirector` v2 (Adendo C09.6 do Sprint-09) consome as duas vias igual: stems procs/AI viram streams nomeados por bioma+estado, com crossfade entre estados.

### 10.4 Props e documentos de trilha (baixo custo, alto retorno)
Props simples (caixa de metal/cápsula, martelo entalhado, câmera Hi-8/VHS, cofre pequeno de porão, tambor lacrado, lanterna de água) reusam os kits existentes com material novo. **Documentos** (cartas, diários, bilhetes, manifestos, prontuários) **não são textura de imagem**: o texto vive no `LoreDocument.body_text` (Sprint-03) redigido na época certa (`TRILHAS.MD` regra 5); a textura é só papel timbrado/carimbo por era — 4 variantes de papel em `gen_textures.py` (arcaico, datilografado, técnico-militar c/ carimbo, administrativo).

### 10.5 Validador de links (`tools/validate_links.py` — novo, seguro p/ implementador)
Script Python puro (só stdlib) que lê `TRILHAS.MD`, `GDD.MD` e `mapa-level-design-tapera.json` e falha se: (1) um `mapa_id`/coordenada citado numa ficha não existir no JSON; (2) um ID de troféu `TRNN-NN` estiver duplicado ou fora da §7 do GDD; (3) uma `clue_flag` citada em `TRILHAS.MD` não existir em nenhuma linha da §7; (4) uma trilha `detalhada` tiver <3 sub-tramas. **Não lê** `ADAPTACAO-CASOS.MD` nem a base de casos (revisão de nomes reais é ato de autoria, na aprovação da trilha — `TRILHAS.MD` regra 7).