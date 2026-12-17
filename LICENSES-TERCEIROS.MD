# LICENSES-TERCEIROS.MD — Créditos e licenças de assets de terceiros (UUH-TAPERA)

> **Escopo:** este repositório **não redistribui os packs de terceiros** (inventário e hashes em `STATUS-DEV.MD` §2.1). O que está versionado em `assets/` são **personagens gerados pelo projeto** a partir desses packs — malhas, tints, decimation e texturas derivados são listados aqui por item, com autor e licença da fonte. Se um derivado for promovido/publicado, a linha correspondente deve continuar neste arquivo.
>
> **Regra para o futuro:** redistribuir qualquer binário-fonte de pack exige anexar o **texto integral da licença original** obtido na página oficial do pack — esta nota resumida não substitui esse texto.

## Itens com obrigação de atribuição (CC-BY)

| Obra de terceiros | Autor | Licença (conforme página oficial do pack) | Onde aparece neste repositório | Modificações do projeto |
| :--- | :--- | :--- | :--- | :--- |
| Pack de cabelos `hair02_ccby.zip` | **Elvaerwyn** | **CC-BY** (atribuição obrigatória; texto integral na página oficial do pack) | Texturas de cabelo embutidas nos personagens gerados — ex.: cabelo da Clara (`clara_lopez.fbx` / `clara_lopez.fbm`, asset `elvs_that_80s_babe_hair`) | Tint de cor (ex.: roxo da Clara), decimation e mesclagem ao personagem |

Atribuição (texto para reprodução): *"Cabelo do pack hair02, de Elvaerwyn (MakeHuman Community asset packs, static.makehumancommunity.org) — CC BY, conforme a página oficial do pack. Neste projeto: tingido e decimado para a personagem."*

## Itens CC0 (domínio público dedicado — sem obrigação legal; crédito por cortesia)

| Obra de terceiros | Autor | Licença | Onde aparece neste repositório | Modificações do projeto |
| :--- | :--- | :--- | :--- | :--- |
| `makehuman_system_assets_cc0.zip` | MakeHuman Community | CC0 | Base (skins, roupas, calçados, cabelos) de Clara, Dimitri, Mamba Black e spikes — texturas derivadas em `assets/models/characters/*.fbm` | Tint multiplicativo, decimation, `skin_paint` nos spikes |
| `suits01.zip` (terno masculino) | Margaret Toigo | CC0 | **Somente spike local** (`temp_assets/spike_modeloA/`, não promovido/não versionado) | Decimation de tecido, escurecimento da gravata |
| `bodyparts05.zip` | (pack CC0 do acervo MakeHuman) | CC0 | **Somente experimentos locais** do Spike A (não versionado) | — |
| `hair01.zip` (`learning_anime_hair`) | (pack CC0 do acervo MakeHuman) | CC0 | **Somente spike local** do Spike A iter.3 (não promovido/não versionado) | Redução de volume (`hair_bulge`) |

## Ferramentas (software aberto — não são assets do jogo)

* **Blender + MPFB2 (MakeHuman):** pipeline de geração de personagens. Código-fonte e documentação oficiais em `github.com/makehumancommunity/mpfb2` e `static.makehumancommunity.org/mpfb/` (URLs lidas de `ui/weburls.py` do MPFB instalado). Asset packs oficiais: `static.makehumancommunity.org/assets/assetpacks.html`.
* **Godot Engine 4.8, GUT, Terrain3D e demais ferramentas do projeto:** regidos/licenciados nos respectivos repositórios upstream; este arquivo cobre apenas os **assets de terceiros** acima.
