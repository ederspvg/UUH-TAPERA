# Ficha Técnica Verificável — CLARA-LOPEZ

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 9/9 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `9× hm08` · Malhas-fonte suspeitas: `1`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | CLARA-LOPEZ |
| **Código do Projeto** | `proj_1798153159168` |
| **Gênero do Modelo** | **Mulher** (`female`) · MPFB2 `Gender = 0.00` |
| **Altura Total** | 1.70 m (170 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `realistic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#E2BC9F` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#3A3E45` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-24T23:13:41.670Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#FF0000` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#FF0000` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Strawberry Cloud Hair
- **Código (MakeHuman NID):** `2808`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** Cortu
- **Licença:** CC0
- **Estatísticas da Malha-Fonte (`.obj`):** `479` vértices · `288` faces · `576` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.17, 1.51] (Δ2.68) · Y:[4.98, 8.03] (Δ3.05) · Z:[-0.81, 1.40] (Δ2.21)
  - **Arestas (`.obj`):** mediana `0.3567` · máxima `0.7405` (`2.08×` mediana) · **`0.93%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#36003D` (Tint Multiplicativo)
- **Média do Difuso Original:** `#B17E71` · RGB `[0.696, 0.494, 0.442]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0.304, 0, 0.542]` → `Color(0.304, 0.000, 0.542, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/2808
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/430573009/strawberry_cloud.mhclo · SHA-256: `1e621daaa55ef9ee0f7e71561d1ac50ca88b7a2b3d61b62004af9a97813d4d55`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/133376541/strawberry_cloud.obj · SHA-256: `f7ba38267df948580f200d0b3018bd22b37005682a1a3b69cf6cb1b238cadf33`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1854134646/strawberry_cloud.mhmat · SHA-256: `fc2ea104095ac973228f9cc7b050722b3486cfda8aa2f098810160afa42f90b5`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/859626758/strawberry_cloud_diff.png · SHA-256: `f2e518683de468eba5b9506bc3395c10db95f7f068b144a6f6199f926166c887`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Cabelo / Penteado | Strawberry Cloud Hair | `2808` | `hm08` | **Encaixe OK ✓** | regular | Cortu | CC0 | `576` | `#36003D` | `[0.304, 0, 0.542]` |
| Blusa / Camisa | Turtleneck Halter Top | `1642` | `hm08` | **Encaixe OK ✓** | regular | MargaretToigo | CC0 | `5504` | `#8B0000` | `[0.754, 0, 0]` |
| Acessório | Septum Ring | `1230` | `hm08` | **Encaixe OK ✓** | regular | EWS | CC0 | `192` | `#CCCCCC` | `[1, 1, 1]` |
| Acessório | Hoop Earrings | `1242` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | EWS | CC0 | `544` | `#CCB590` | `[1, 1, 1]` |
| Acessório | spike collar | `971` | `hm08` | **Encaixe OK ✓** | regular | punkduck | CC-BY | `4232` | `#FFFFFF` | `[3.655, 3.662, 3.668]` |
| Calçado / Botas | T-Bar | `2801` | `hm08` | **Encaixe OK ✓** | regular | Cortu | CC0 | `704` | `#181B22` | `[1.711, 2.647, 3.333]` |
| Roupa Íntima | [LINGERIE] Stockings Black Fishnet Large | `296` | `hm08` | **Encaixe OK ✓** | regular | V0rT3X | CC0 | `2088` | `#181B22` | `[0.997, 1.122, 1.412]` |
| Casaco / Jaqueta | Elvs Long Cardigan1 | `1958` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `10227` | `#181B22` | `[0.221, 1.016, 1.348]` |
| Calça / Saia | Jean Shorts | `2800` | `hm08` | **Encaixe OK ✓** | regular | Cortu | CC0 | `500` | `#121417` | `[0.443, 0.417, 0.37]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Blusa / Camisa — Turtleneck Halter Top (`NID: 1642`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.31×0.45×0.24 m` · aresta med `1.10 cm` · máx `2.36 cm` · `>2×med: 0.02%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** MargaretToigo · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2875` vértices · `2752` faces · `5504` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.54, 1.54] (Δ3.08) · Y:[1.63, 5.91] (Δ4.28) · Z:[-0.65, 1.66] (Δ2.31)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0889` · máxima `0.1786` (`2.01×` mediana) · **`0.09%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#8B0000` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.84` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_1642_albedo.png`
- **Média do Difuso Original:** `#B87BB2` · RGB `[0.723, 0.484, 0.699]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.754, 0, 0]` → Godot: `Color(0.754, 0.000, 0.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1642
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/2002867793/turtleneck_halter.mhclo
  - **SHA-256 (`.mhclo`):** `f9768a84dabe755ef6b50ca2e1763f2cbedc7e09ce4133bd2520c2430832582e`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1083503650/turtleneck_halter.obj
  - **SHA-256 (`.obj`):** `de2bb66a761c74b90f4f289d244b5c49a566c7755f8fb7281a3c5e2c1d0ad64c`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/104657252/turtleneck_halter.mhmat
  - **SHA-256 (`.mhmat`):** `faaf69214ad10fd23fe2ebbb07a886999f86a8fc6775ae00629ba5605307987c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/644764274/ShadesTex-PINK.png
  - **SHA-256 (difuso):** `cd981ab28ff1916e168f64c7933a82a022fae670b6b301f0c307a1807f4a7b3a`

#### Acessório — Septum Ring (`NID: 1230`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.01×0.02×0.00 m` · aresta med `0.18 cm` · máx `0.29 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** EWS · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `96` vértices · `96` faces · `192` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.06, 0.06] (Δ0.12) · Y:[6.34, 6.48] (Δ0.14) · Z:[1.48, 1.49] (Δ0.01)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0112` · máxima `0.0198` (`1.77×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#CCCCCC` (Tint Multiplicativo)
- **Média do Difuso Original:** `#CCCCCC` · RGB `[0.8, 0.8, 0.8]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[1, 1, 1]` → Godot: `Color(1.000, 1.000, 1.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1230
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/379424665/septum_ring.mhclo
  - **SHA-256 (`.mhclo`):** `6e7d50dcd5741e7a9b818a17a4900a68d7db9a7758578c1f192e7599dfd632cc`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/1859724619/septum_ring.obj
  - **SHA-256 (`.obj`):** `98b058658974400475a5064752d421d91eb69ea6c7cfd8331a1c440e25f55354`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/905805634/septum_ring.mhmat
  - **SHA-256 (`.mhmat`):** `47d1956ecc76e65a702d0bd31903579f904ecd2b1a98f705058be694f22b941e`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/567187796/metal.jpg
  - **SHA-256 (difuso):** `8bcc309d13e24637329194321e4d9bb3094886027894e499013f2d2874d14182`

#### Acessório — Hoop Earrings (`NID: 1242`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.16×0.09×0.09 m` · aresta med `0.81 cm` · máx `0.89 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** EWS · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 47.1% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `272` vértices · `272` faces · `544` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.74, 0.74] (Δ1.49) · Y:[5.59, 6.42] (Δ0.83) · Z:[0.06, 0.89] (Δ0.83)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0208` · máxima `0.0815` (`3.92×` mediana) · **`47.06%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#CCB590` (Tint Multiplicativo)
- **Média do Difuso Original:** `#CCB590` · RGB `[0.8, 0.71, 0.565]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[1, 1, 1]` → Godot: `Color(1.000, 1.000, 1.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1242
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/1885010384/hoop_earrings.mhclo
  - **SHA-256 (`.mhclo`):** `ac5396a40504460b01e940e6b1624b6e92db1e92b71eb0b8e4b09f57c77013be`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/1047057108/hoop_earrings.obj
  - **SHA-256 (`.obj`):** `632929a607a79c06fc5a19d50837f0d5cdd85b3af6ea941541a9a6005470129e`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/550865272/hoop_earrings.mhmat
  - **SHA-256 (`.mhmat`):** `2b30ecbb8ce33d74a61a2533a793b0da8bc49331f0bab707fd3212eeeee97283`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2834/545244052/metal.jpg
  - **SHA-256 (difuso):** `8bcc309d13e24637329194321e4d9bb3094886027894e499013f2d2874d14182`

#### Acessório — spike collar (`NID: 971`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.15×0.06×0.12 m` · aresta med `0.46 cm` · máx `2.05 cm` · `>2×med: 8.98%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** punkduck · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2319` vértices · `2116` faces · `4232` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.78, 0.76] (Δ1.55) · Y:[5.27, 5.80] (Δ0.53) · Z:[-0.35, 0.96] (Δ1.31)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0403` · máxima `0.2026` (`5.03×` mediana) · **`9.72%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FFFFFF` (Tint Multiplicativo)
- **Média do Difuso Original:** `#464646` · RGB `[0.274, 0.273, 0.273]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[3.655, 3.662, 3.668]` → Godot: `Color(3.655, 3.662, 3.668, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/971
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/523538118/spike_collar.mhclo
  - **SHA-256 (`.mhclo`):** `9b770ba804134b588304c838c65214830f21ec5ab0c68e8f77c2e032bc3e1563`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/446253731/spike_collar.obj
  - **SHA-256 (`.obj`):** `d4b4f6515c485dd4568e2a50ff385b9a4663f5d6a092fbb4d1c882214b66802d`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/359377086/spike_collar.mhmat
  - **SHA-256 (`.mhmat`):** `65b3bff1ce34321be0aa902bee147a315bbfb7f7f6154562cc661db5d18d4546`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/60929444/spike_collar.png
  - **SHA-256 (difuso):** `9b10ca31a9d9b272ef62ea5fbb550838517dd47107dceb5f8b476d007946dca5`

#### Calçado / Botas — T-Bar (`NID: 2801`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.47×0.11×0.23 m` · aresta med `1.74 cm` · máx `5.10 cm` · `>2×med: 6.16%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Cortu · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `392` vértices · `352` faces · `704` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.20, 2.20] (Δ4.40) · Y:[-8.30, -7.30] (Δ1.00) · Z:[-0.13, 2.05] (Δ2.18)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1401` · máxima `0.3672` (`2.62×` mediana) · **`11.8%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Média do Difuso Original:** `#0E0907` · RGB `[0.055, 0.036, 0.028]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[1.711, 2.647, 3.333]` → Godot: `Color(1.711, 2.647, 3.333, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2801
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/299448491/tbar.mhclo
  - **SHA-256 (`.mhclo`):** `6379ee1c2f6f203de916ad26cd3006b6e51ae6e53bf715d54e4dfb12e1a1e04e`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/168923088/tbar.obj
  - **SHA-256 (`.obj`):** `0ce547cf67b4c024a531dce7c621296ab9e2ad93f8444c576f512426e34cb248`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1198076880/tbar.mhmat
  - **SHA-256 (`.mhmat`):** `f803bc09b6a0ccd906fd2fe4ab0bebf493fd1cb0c78f5620e5caa017b2e1574c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/923149464/tbar_diff.png
  - **SHA-256 (difuso):** `292b0c0908566378ea93cf5c45f30f732bb6ca64709235356191666472176bf5`

#### Roupa Íntima — [LINGERIE] Stockings Black Fishnet Large (`NID: 296`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.47×0.75×0.27 m` · aresta med `2.58 cm` · máx `8.38 cm` · `>2×med: 7.98%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** V0rT3X · **Licença:** CC0 · **z_depth:** `43`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1064` vértices · `1044` faces · `2088` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.23, 2.23] (Δ4.46) · Y:[-8.24, -1.23] (Δ7.01) · Z:[-0.45, 2.07] (Δ2.52)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2161` · máxima `0.6015` (`2.78×` mediana) · **`6.08%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Média do Difuso Original:** `#181818` · RGB `[0.094, 0.094, 0.094]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.997, 1.122, 1.412]` → Godot: `Color(0.997, 1.122, 1.412, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/296
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1340/181909423/stockings_fishnet_large.mhclo
  - **SHA-256 (`.mhclo`):** `f8e1e95ae18fb0087d2e54e72aaa521051c325a33cab0f2df1892457b059d4d9`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1340/454456704/stockings_fishnet_large.obj
  - **SHA-256 (`.obj`):** `f0058b4f1a406ff7495be5e6310acd8a751ad8edc97cc6ad9c7e572f0f76a72b`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1340/65574977/stockings_fishnet_large.mhmat
  - **SHA-256 (`.mhmat`):** `068d8b338b17a89083801b9e321e5c8f20db56bd9d1d47d77175d60d70de7c5d`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1340/960589539/stockings_fishnet_large.png
  - **SHA-256 (difuso):** `28fa5419585caa110e651d9125b92d296abbd510cb0cce62d51a162652f8c20a`

#### Casaco / Jaqueta — Elvs Long Cardigan1 (`NID: 1958`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.97×1.13×0.36 m` · aresta med `1.61 cm` · máx `5.49 cm` · `>2×med: 0.31%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `55`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `5289` vértices · `10227` faces · `10227` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.68, 4.69] (Δ9.38) · Y:[-5.27, 5.39] (Δ10.65) · Z:[-1.19, 2.21] (Δ3.40)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1543` · máxima `0.5579` (`3.62×` mediana) · **`0.36%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.88` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_1958_albedo.png`
- **Média do Difuso Original:** `#6D1B19` · RGB `[0.426, 0.104, 0.099]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.221, 1.016, 1.348]` → Godot: `Color(0.221, 1.016, 1.348, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1958
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1264190065/frill_openfrontshirt.mhclo
  - **SHA-256 (`.mhclo`):** `2a00cdd91b3d7df0c34826e643912244aa5945b0ddb8acd7300671e2b420a03e`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/248667314/frill_openfrontshirt.obj
  - **SHA-256 (`.obj`):** `812806e31b4b777b39c7f709e8535fadd40d0f8ba311a55b3234cb23957794d7`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1534608217/frill_openfrontshirt.mhmat
  - **SHA-256 (`.mhmat`):** `162a75c7b4165de9d4740977eea5d565d876a1c250f42bf8464d796ff60b9e3f`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1163904341/frill_openfrontshirt.png
  - **SHA-256 (difuso):** `8f2597fe8cc7c708b946b75b034b0b7ce9e15ee871673568b435c7b870dd0327`

#### Calça / Saia — Jean Shorts (`NID: 2800`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.37×0.23×0.23 m` · aresta med `3.10 cm` · máx `6.54 cm` · `>2×med: 0.27%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Cortu · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `285` vértices · `250` faces · `500` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.88, 1.88] (Δ3.76) · Y:[-1.04, 1.13] (Δ2.17) · Z:[-0.94, 1.42] (Δ2.36)
  - **Comprimento de Arestas (`.obj`):** mediana `0.281` · máxima `0.4842` (`1.72×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121417` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_2800_albedo.png`
- **Média do Difuso Original:** `#29303E` · RGB `[0.159, 0.188, 0.243]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.443, 0.417, 0.37]` → Godot: `Color(0.443, 0.417, 0.370, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2800
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1882157200/jean_shorts.mhclo
  - **SHA-256 (`.mhclo`):** `f26d763703d6730789df5b9818e4871665928d502b4f68762c8aa96fd3779fab`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/2040908959/jean_shorts.obj
  - **SHA-256 (`.obj`):** `b541561dbe3eef586b643a1e38e15c5bbabce0f46ed7d1f75326b9cfcfd467a1`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1380090262/jean_shorts.mhmat
  - **SHA-256 (`.mhmat`):** `91234aad335549161f166b4c9fae8322d6896469efcbf8c64d84ffd56747675c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/389029978/jean_shorts_diff.png
  - **SHA-256 (difuso):** `36c3c78d65b2b044975bce458fdd93d203e5aaf8a48b890370c02ae8321051c7`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`24.567 tris`** (`13.071` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+14.567 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Strawberry Cloud Hair | `2808` | 479 | 288 | **576** | 5.8% | Manter `1.00` (sem decimate) |
| Turtleneck Halter Top | `1642` | 2875 | 2752 | **5504** | 55.0% | `ratio = 0.37` (→ ~2036 tris) |
| Septum Ring | `1230` | 96 | 96 | **192** | 1.9% | Manter `1.00` (sem decimate) |
| Hoop Earrings | `1242` | 272 | 272 | **544** | 5.4% | Manter `1.00` (sem decimate) |
| spike collar | `971` | 2319 | 2116 | **4232** | 42.3% | `ratio = 0.37` (→ ~1566 tris) |
| T-Bar | `2801` | 392 | 352 | **704** | 7.0% | Manter `1.00` (sem decimate) |
| [LINGERIE] Stockings Black Fishnet Large | `296` | 1064 | 1044 | **2088** | 20.9% | `ratio = 0.37` (→ ~773 tris) |
| Elvs Long Cardigan1 | `1958` | 5289 | 10227 | **10227** | 102.3% | `ratio = 0.37` (→ ~3784 tris) |
| Jean Shorts | `2800` | 285 | 250 | **500** | 5.0% | Manter `1.00` (sem decimate) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

### Acessórios & Equipamentos do Projeto

| Estado | Nome | Código | Categoria | Osso | Cor Principal | Cor Detalhe | URL / Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Oculto | DSLR Camera with Tactical Flash | `acc_proj_1798153159168_0` | `weapon` | `RightHand` | `#2A2D2F` | `#121415` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Directional Shotgun Microphone | `acc_proj_1798153159168_1` | `weapon` | `UpperChest` | `#303335` | `#1C1E1F` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Crossbody Messenger Bag | `acc_proj_1798153159168_2` | `bag` | `UpperChest` | `#4A4C41` | `#2D2E27` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Utility Belt with Recorder | `acc_proj_1798153159168_3` | `holster` | `Hips` | `#2B2D2A` | `#1A1B19` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Fingerless Tactical Gloves | `acc_proj_1798153159168_4` | `bag` | `RightHand` | `#333638` | `#1C1E1F` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Pendant Necklace | `acc_proj_1798153159168_5` | `jewelry` | `Neck` | `#5E5246` | `#383129` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `female` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `0.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.7` | Macro Slider | `macrodetails-height/Height` | `0.439 (170 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.65` | Macro Slider | `macrodetails-universal/Muscle` | `0.650` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.12` | Macro Slider | `macrodetails-universal/Weight` | `0.290` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.6` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.600` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.05` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.555 (delta 0.18)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `0.9` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `-0.357` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `0.7` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `-1.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.74` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.743` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.88` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.429` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.99` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.029` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.000` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.95` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.167` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `1.04` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `0.089` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.000` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `0.9` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `-0.357` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `1` | Target (.target) | `head/head-scale-decr|incr` | `0.000` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.95` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.200` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.82` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.514` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.8` | Target (.target) | `head/head-angular-in|out` | `0.600` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `1` | Target (.target) | `chin/chin-height-decr|incr` | `0.000` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `1` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.990` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.6` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.600` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.5` | Target (.target) | `forehead/forehead-trans-forward` | `0.150` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `1.05` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `0.091` | Escala da órbita e globo ocular |
| Espaçamento dos Olhos | `eye_spacing` | `1` | Target (.target) | `eyes/l-eye-trans-in|out + r-eye-trans-in|out` | `0.000` | Distância interpupilar |
| Inclinação dos Olhos | `eye_tilt` | `0.1` | Target (.target) | `eyes/l-eye-corner1-up|down + r-eye-corner1-up|down` | `0.100` | Inclinação geral dos olhos |
| Abertura dos Olhos (MakeHuman) | `eye_opening` | `0` | Target (.target) | `eyes/l-eye-height1-decr|incr + r-eye-height1-decr|incr` | `0.000` | Negativo = olhos cerrados/estreitos; positivo = olhos abertos/arredondados |
| Arco Pálpebra Superior | `eye_upper_lid` | `0` | Target (.target) | `eyes/l-eye-height2-decr|incr + r-eye-height2-decr|incr` | `0.000` | Curvatura superior da pálpebra |
| Curva Pálpebra Inferior | `eye_lower_lid` | `0` | Target (.target) | `eyes/l-eye-height3-decr|incr + r-eye-height3-decr|incr` | `0.000` | Linha da pálpebra inferior |
| Canto Externo dos Olhos | `eye_outer_corner` | `0` | Target (.target) | `eyes/l-eye-corner1-down|up + r-eye-corner1-down|up` | `0.000` | Negativo = canto caído; positivo = olho puxado/felino |
| Canto Interno dos Olhos | `eye_inner_corner` | `0` | Target (.target) | `eyes/l-eye-corner2-down|up + r-eye-corner2-down|up` | `0.000` | Inclinação do canto nasal/lacrimal |
| Prega Epicântica (Oriental) | `eye_epicanthus` | `0` | Target (.target) | `eyes/l-eye-epicanthus-out|in + r-eye-epicanthus-out|in` | `0.000` | Positivo aplica prega epicântica autêntica MakeHuman |
| Altura da Prega Palpebral | `eye_fold_height` | `0` | Target (.target) | `eyes/l-eye-eyefold-down|up + r-eye-eyefold-down|up` | `0.000` | Negativo = pálpebra encapuzada (hooded noir); positivo = prega alta |
| Volume da Prega Palpebral | `eye_fold_shape` | `0` | Target (.target) | `eyes/l-eye-eyefold-concave|convex + r-eye-eyefold-concave|convex` | `0.000` | Negativo = côncava; positivo = convexa/pesada |
| Profundidade / Encovamento | `eye_depth` | `0` | Target (.target) | `eyes/l-eye-push1-in|out + r-eye-push1-in|out` | `0.000` | Negativo = olhos fundos/encovados; positivo = saltados |
| Bolsas / Olheiras | `eye_bags` | `0` | Target (.target) | `eyes/l-eye-bag-incr + eye-bag-out (L/R)` | `0.000` | Marcação sub-ocular e olheiras noir |
| Altura Vertical dos Olhos | `eye_vertical_pos` | `0` | Target (.target) | `eyes/l-eye-trans-down|up + r-eye-trans-down|up` | `0.000` | Deslocamento vertical da órbita ocular |
| Comprimento do Nariz | `nose_length` | `0.95` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.143` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.9` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.286` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `1` | Target (.target) | `nose/nose-hump-decr|incr` | `1.000` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `0.95` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `-0.167` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `0.85` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `-0.200` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.5` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.10` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.00` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `-52°` · Elevação `58°` · Intensidade `1.35` · Cor `#FFB86B` · Ambiente `0.24`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-24T23:13:41.670Z",
  "fit_validation_summary": {
    "total_equipped": 9,
    "fit_ok_count": 9,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 1,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 9
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 24567,
    "total_asset_verts": 13071,
    "within_budget": false,
    "suggested_decimate_ratio": 0.37
  },
  "character": {
    "project_id": "proj_1798153159168",
    "name": "CLARA-LOPEZ",
    "gender": "female",
    "gender_label_pt": "Mulher",
    "art_style": "realistic",
    "style_family": "noir_graphic",
    "target_engine": "godot_4_8",
    "base_mesh": {
      "type": "makehuman_mpfb2",
      "license": "CC0",
      "url": "https://github.com/makehumancommunity/makehuman",
      "vertices": 19158,
      "bones": 53
    }
  },
  "appearance": {
    "skin_hex": "#E2BC9F",
    "underwear_style": "none",
    "underwear_hex": "#3A3E45",
    "eyes": {
      "heterochromia": false,
      "iris_disc_pct": 52,
      "iris_disc_px_1024": 245,
      "packs_url": "https://www.makehumancommunity.org/content/asset_packs.html",
      "left": {
        "mesh": "eye_l",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#FF0000"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#FF0000"
      },
      "shape": {
        "preset": "default",
        "eye_opening": 0,
        "eye_upper_lid": 0,
        "eye_lower_lid": 0,
        "eye_outer_corner": 0,
        "eye_inner_corner": 0,
        "eye_epicanthus": 0,
        "eye_fold_height": 0,
        "eye_fold_shape": 0,
        "eye_depth": 0,
        "eye_bags": 0,
        "eye_vertical_pos": 0,
        "mpfb2_targets": []
      }
    },
    "hair": {
      "source": "makehuman_community",
      "nid": 2808,
      "name": "Strawberry Cloud Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 479,
        "faceCount": 288,
        "triCount": 576,
        "edgeCount": 752,
        "bbox": {
          "min": [
            -1.168,
            4.976,
            -0.806
          ],
          "max": [
            1.515,
            8.027,
            1.4
          ],
          "size": [
            2.684,
            3.052,
            2.207
          ]
        },
        "medianEdgeLength": 0.3567,
        "maxEdgeLength": 0.7405,
        "longEdgeRatioPct": 0.93,
        "maxToMedianRatio": 2.08,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "Cortu",
      "license": "CC0",
      "chosen_color_hex": "#36003D",
      "multiplicative_tint_rgb": [
        0.304,
        0,
        0.542
      ],
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo volumoso com textura cacheada e coloração violeta escuro acompanhada de intensos reflexos avermelhados, configurado para renderização realista PBR.",
        "baseColorHex": "#36003D",
        "secondaryColorHex": "#5A1827",
        "accentColorHex": "#991B32",
        "roughness": 0.65,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.5,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 12,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "Nenhuma estampa aplicada para este asset de cabelo.",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "Cabelo violeta escuro com reflexos vermelhos."
      },
      "exported_texture_path": "textures/mh_assets/asset_2808_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "1e621daaa55ef9ee0f7e71561d1ac50ca88b7a2b3d61b62004af9a97813d4d55",
        "obj": "f7ba38267df948580f200d0b3018bd22b37005682a1a3b69cf6cb1b238cadf33",
        "mhmat": "fc2ea104095ac973228f9cc7b050722b3486cfda8aa2f098810160afa42f90b5",
        "diffuse": "f2e518683de468eba5b9506bc3395c10db95f7f068b144a6f6199f926166c887"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2808",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/430573009/strawberry_cloud.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/133376541/strawberry_cloud.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1854134646/strawberry_cloud.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/859626758/strawberry_cloud_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/951798670/strawberry_cloud.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/951798670/strawberry_cloud.thumb"
      }
    }
  },
  "makehuman_assets": [
    {
      "nid": 2808,
      "name": "Strawberry Cloud Hair",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Cortu",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.122,
            1.395,
            -0.082
          ],
          "max": [
            0.159,
            1.718,
            0.147
          ],
          "size": [
            0.28,
            0.323,
            0.229
          ]
        },
        "fitted_median_edge_m": 0.0399,
        "fitted_max_edge_m": 0.0813,
        "fitted_long_edge_pct": 0.12,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 479,
        "faces": 288,
        "triangles": 576,
        "edges": 752,
        "bbox_obj_units": {
          "min": [
            -1.168,
            4.976,
            -0.806
          ],
          "max": [
            1.515,
            8.027,
            1.4
          ],
          "size": [
            2.684,
            3.052,
            2.207
          ]
        },
        "median_edge_length": 0.3567,
        "max_edge_length": 0.7405,
        "long_edge_ratio_pct_over_2x_median": 0.93,
        "max_to_median_ratio": 2.08,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#36003D",
      "diffuse_avg_hex": "#B17E71",
      "diffuse_avg_rgb": [
        0.696,
        0.494,
        0.442
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.304,
        0,
        0.542
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo volumoso com textura cacheada e coloração violeta escuro acompanhada de intensos reflexos avermelhados, configurado para renderização realista PBR.",
        "baseColorHex": "#36003D",
        "secondaryColorHex": "#5A1827",
        "accentColorHex": "#991B32",
        "roughness": 0.65,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.5,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 12,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "Nenhuma estampa aplicada para este asset de cabelo.",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "Cabelo violeta escuro com reflexos vermelhos."
      },
      "exported_texture_path": "textures/mh_assets/asset_2808_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "1e621daaa55ef9ee0f7e71561d1ac50ca88b7a2b3d61b62004af9a97813d4d55",
        "obj": "f7ba38267df948580f200d0b3018bd22b37005682a1a3b69cf6cb1b238cadf33",
        "mhmat": "fc2ea104095ac973228f9cc7b050722b3486cfda8aa2f098810160afa42f90b5",
        "diffuse": "f2e518683de468eba5b9506bc3395c10db95f7f068b144a6f6199f926166c887"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2808",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/430573009/strawberry_cloud.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/133376541/strawberry_cloud.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1854134646/strawberry_cloud.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/859626758/strawberry_cloud_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/951798670/strawberry_cloud.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/951798670/strawberry_cloud.thumb"
      }
    },
    {
      "nid": 1642,
      "name": "Turtleneck Halter Top",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "MargaretToigo",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.156,
            1.046,
            -0.064
          ],
          "max": [
            0.156,
            1.497,
            0.181
          ],
          "size": [
            0.311,
            0.451,
            0.244
          ]
        },
        "fitted_median_edge_m": 0.011,
        "fitted_max_edge_m": 0.0236,
        "fitted_long_edge_pct": 0.02,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2875,
        "faces": 2752,
        "triangles": 5504,
        "edges": 5628,
        "bbox_obj_units": {
          "min": [
            -1.538,
            1.628,
            -0.647
          ],
          "max": [
            1.538,
            5.907,
            1.661
          ],
          "size": [
            3.077,
            4.28,
            2.308
          ]
        },
        "median_edge_length": 0.0889,
        "max_edge_length": 0.1786,
        "long_edge_ratio_pct_over_2x_median": 0.09,
        "max_to_median_ratio": 2.01,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#8B0000",
      "diffuse_avg_hex": "#B87BB2",
      "diffuse_avg_rgb": [
        0.723,
        0.484,
        0.699
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.754,
        0,
        0
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Tecido jeans vermelho escuro com trama de sarja bem definida (denim twill) e lavagem desgastada.",
        "baseColorHex": "#8B0000",
        "secondaryColorHex": "#5A0000",
        "accentColorHex": "#B22222",
        "roughness": 0.84,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.05,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 16,
        "wearAmount": 0.45,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "tecido jeans vermelho escuro com trama de sarja e lavagem desgastada",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "tecido jeans vermelho escuro com trama de sarja e lavagem desgastada"
      },
      "exported_texture_path": "textures/mh_assets/asset_1642_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "f9768a84dabe755ef6b50ca2e1763f2cbedc7e09ce4133bd2520c2430832582e",
        "obj": "de2bb66a761c74b90f4f289d244b5c49a566c7755f8fb7281a3c5e2c1d0ad64c",
        "mhmat": "faaf69214ad10fd23fe2ebbb07a886999f86a8fc6775ae00629ba5605307987c",
        "diffuse": "cd981ab28ff1916e168f64c7933a82a022fae670b6b301f0c307a1807f4a7b3a"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1642",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/2002867793/turtleneck_halter.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1083503650/turtleneck_halter.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/104657252/turtleneck_halter.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/644764274/ShadesTex-PINK.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1924160301/turtleneck_halter.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1090339235/HalterPIC.png"
      }
    },
    {
      "nid": 1230,
      "name": "Septum Ring",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Jewelry",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "EWS",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.007,
            1.541,
            0.153
          ],
          "max": [
            0.006,
            1.557,
            0.156
          ],
          "size": [
            0.013,
            0.016,
            0.003
          ]
        },
        "fitted_median_edge_m": 0.0018,
        "fitted_max_edge_m": 0.0029,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 96,
        "faces": 96,
        "triangles": 192,
        "edges": 192,
        "bbox_obj_units": {
          "min": [
            -0.063,
            6.345,
            1.477
          ],
          "max": [
            0.059,
            6.482,
            1.487
          ],
          "size": [
            0.122,
            0.136,
            0.01
          ]
        },
        "median_edge_length": 0.0112,
        "max_edge_length": 0.0198,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.77,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#CCCCCC",
      "diffuse_avg_hex": "#CCCCCC",
      "diffuse_avg_rgb": [
        0.8,
        0.8,
        0.8
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        1,
        1,
        1
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "6e7d50dcd5741e7a9b818a17a4900a68d7db9a7758578c1f192e7599dfd632cc",
        "obj": "98b058658974400475a5064752d421d91eb69ea6c7cfd8331a1c440e25f55354",
        "mhmat": "47d1956ecc76e65a702d0bd31903579f904ecd2b1a98f705058be694f22b941e",
        "diffuse": "8bcc309d13e24637329194321e4d9bb3094886027894e499013f2d2874d14182"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1230",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/379424665/septum_ring.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/1859724619/septum_ring.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/905805634/septum_ring.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/567187796/metal.jpg",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/1649071958/septum_ring.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/85932715/septum.png"
      }
    },
    {
      "nid": 1242,
      "name": "Hoop Earrings",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Jewelry",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "EWS",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.078,
            1.462,
            0.006
          ],
          "max": [
            0.078,
            1.549,
            0.093
          ],
          "size": [
            0.156,
            0.087,
            0.087
          ]
        },
        "fitted_median_edge_m": 0.0081,
        "fitted_max_edge_m": 0.0089,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 272,
        "faces": 272,
        "triangles": 544,
        "edges": 544,
        "bbox_obj_units": {
          "min": [
            -0.743,
            5.592,
            0.058
          ],
          "max": [
            0.743,
            6.422,
            0.889
          ],
          "size": [
            1.487,
            0.831,
            0.831
          ]
        },
        "median_edge_length": 0.0208,
        "max_edge_length": 0.0815,
        "long_edge_ratio_pct_over_2x_median": 47.06,
        "max_to_median_ratio": 3.92,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "47.1% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#CCB590",
      "diffuse_avg_hex": "#CCB590",
      "diffuse_avg_rgb": [
        0.8,
        0.71,
        0.565
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        1,
        1,
        1
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "ac5396a40504460b01e940e6b1624b6e92db1e92b71eb0b8e4b09f57c77013be",
        "obj": "632929a607a79c06fc5a19d50837f0d5cdd85b3af6ea941541a9a6005470129e",
        "mhmat": "2b30ecbb8ce33d74a61a2533a793b0da8bc49331f0bab707fd3212eeeee97283",
        "diffuse": "8bcc309d13e24637329194321e4d9bb3094886027894e499013f2d2874d14182"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1242",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/1885010384/hoop_earrings.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/1047057108/hoop_earrings.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/550865272/hoop_earrings.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/545244052/metal.jpg",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/1001891520/hoop_earrings.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2834/731585437/hoops.png"
      }
    },
    {
      "nid": 971,
      "name": "spike collar",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Jewelry",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "punkduck",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.078,
            1.428,
            -0.03
          ],
          "max": [
            0.076,
            1.484,
            0.093
          ],
          "size": [
            0.155,
            0.057,
            0.123
          ]
        },
        "fitted_median_edge_m": 0.0046,
        "fitted_max_edge_m": 0.0205,
        "fitted_long_edge_pct": 8.98,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2319,
        "faces": 2116,
        "triangles": 4232,
        "edges": 4403,
        "bbox_obj_units": {
          "min": [
            -0.784,
            5.27,
            -0.348
          ],
          "max": [
            0.764,
            5.802,
            0.96
          ],
          "size": [
            1.548,
            0.532,
            1.308
          ]
        },
        "median_edge_length": 0.0403,
        "max_edge_length": 0.2026,
        "long_edge_ratio_pct_over_2x_median": 9.72,
        "max_to_median_ratio": 5.03,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FFFFFF",
      "diffuse_avg_hex": "#464646",
      "diffuse_avg_rgb": [
        0.274,
        0.273,
        0.273
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        3.655,
        3.662,
        3.668
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "9b770ba804134b588304c838c65214830f21ec5ab0c68e8f77c2e032bc3e1563",
        "obj": "d4b4f6515c485dd4568e2a50ff385b9a4663f5d6a092fbb4d1c882214b66802d",
        "mhmat": "65b3bff1ce34321be0aa902bee147a315bbfb7f7f6154562cc661db5d18d4546",
        "diffuse": "9b10ca31a9d9b272ef62ea5fbb550838517dd47107dceb5f8b476d007946dca5"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/971",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/523538118/spike_collar.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/446253731/spike_collar.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/359377086/spike_collar.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/60929444/spike_collar.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/129344182/spike_collar.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1683816832/spike_collar_example.jpg"
      }
    },
    {
      "nid": 2801,
      "name": "T-Bar",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Cortu",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.235,
            -0.013,
            -0.015
          ],
          "max": [
            0.235,
            0.094,
            0.216
          ],
          "size": [
            0.47,
            0.107,
            0.231
          ]
        },
        "fitted_median_edge_m": 0.0174,
        "fitted_max_edge_m": 0.051,
        "fitted_long_edge_pct": 6.16,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 392,
        "faces": 352,
        "triangles": 704,
        "edges": 746,
        "bbox_obj_units": {
          "min": [
            -2.203,
            -8.301,
            -0.13
          ],
          "max": [
            2.198,
            -7.301,
            2.046
          ],
          "size": [
            4.401,
            1,
            2.176
          ]
        },
        "median_edge_length": 0.1401,
        "max_edge_length": 0.3672,
        "long_edge_ratio_pct_over_2x_median": 11.8,
        "max_to_median_ratio": 2.62,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#0E0907",
      "diffuse_avg_rgb": [
        0.055,
        0.036,
        0.028
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.711,
        2.647,
        3.333
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "6379ee1c2f6f203de916ad26cd3006b6e51ae6e53bf715d54e4dfb12e1a1e04e",
        "obj": "0ce547cf67b4c024a531dce7c621296ab9e2ad93f8444c576f512426e34cb248",
        "mhmat": "f803bc09b6a0ccd906fd2fe4ab0bebf493fd1cb0c78f5620e5caa017b2e1574c",
        "diffuse": "292b0c0908566378ea93cf5c45f30f732bb6ca64709235356191666472176bf5"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2801",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/299448491/tbar.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/168923088/tbar.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1198076880/tbar.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/923149464/tbar_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/894973988/tbar.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/894973988/tbar.thumb"
      }
    },
    {
      "nid": 296,
      "name": "[LINGERIE] Stockings Black Fishnet Large",
      "slot": "underwear",
      "slot_label_pt": "Roupa Íntima",
      "raw_category": "Underwear",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "V0rT3X",
      "license": "CC0",
      "z_depth": 43,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.237,
            -0.006,
            -0.05
          ],
          "max": [
            0.237,
            0.744,
            0.217
          ],
          "size": [
            0.475,
            0.75,
            0.267
          ]
        },
        "fitted_median_edge_m": 0.0258,
        "fitted_max_edge_m": 0.0838,
        "fitted_long_edge_pct": 7.98,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1064,
        "faces": 1044,
        "triangles": 2088,
        "edges": 2106,
        "bbox_obj_units": {
          "min": [
            -2.23,
            -8.241,
            -0.451
          ],
          "max": [
            2.23,
            -1.229,
            2.066
          ],
          "size": [
            4.461,
            7.012,
            2.517
          ]
        },
        "median_edge_length": 0.2161,
        "max_edge_length": 0.6015,
        "long_edge_ratio_pct_over_2x_median": 6.08,
        "max_to_median_ratio": 2.78,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#181818",
      "diffuse_avg_rgb": [
        0.094,
        0.094,
        0.094
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.997,
        1.122,
        1.412
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "f8e1e95ae18fb0087d2e54e72aaa521051c325a33cab0f2df1892457b059d4d9",
        "obj": "f0058b4f1a406ff7495be5e6310acd8a751ad8edc97cc6ad9c7e572f0f76a72b",
        "mhmat": "068d8b338b17a89083801b9e321e5c8f20db56bd9d1d47d77175d60d70de7c5d",
        "diffuse": "28fa5419585caa110e651d9125b92d296abbd510cb0cce62d51a162652f8c20a"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/296",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/181909423/stockings_fishnet_large.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/454456704/stockings_fishnet_large.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/65574977/stockings_fishnet_large.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/960589539/stockings_fishnet_large.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/828645343/stockings_fishnet_large.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1340/883961251/Lingerie_black_l.jpg"
      }
    },
    {
      "nid": 1958,
      "name": "Elvs Long Cardigan1",
      "slot": "outerwear",
      "slot_label_pt": "Casaco / Jaqueta",
      "raw_category": "Uniform/Armor",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 55,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.485,
            0.316,
            -0.127
          ],
          "max": [
            0.485,
            1.443,
            0.235
          ],
          "size": [
            0.97,
            1.127,
            0.362
          ]
        },
        "fitted_median_edge_m": 0.0161,
        "fitted_max_edge_m": 0.0549,
        "fitted_long_edge_pct": 0.31,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 5289,
        "faces": 10227,
        "triangles": 10227,
        "edges": 15517,
        "bbox_obj_units": {
          "min": [
            -4.685,
            -5.268,
            -1.185
          ],
          "max": [
            4.693,
            5.386,
            2.215
          ],
          "size": [
            9.378,
            10.654,
            3.4
          ]
        },
        "median_edge_length": 0.1543,
        "max_edge_length": 0.5579,
        "long_edge_ratio_pct_over_2x_median": 0.36,
        "max_to_median_ratio": 3.62,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#6D1B19",
      "diffuse_avg_rgb": [
        0.426,
        0.104,
        0.099
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.221,
        1.016,
        1.348
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Cardigan longo de renda preta com acabamento peludo e macio, simulando pelos pretos.",
        "baseColorHex": "#181B22",
        "secondaryColorHex": "#0A0C10",
        "accentColorHex": "#2D323E",
        "roughness": 0.88,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.85,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "Nenhum emblema customizado foi solicitado para esta peça de renda com pelos.",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "blusa de renda com pelos pretos"
      },
      "exported_texture_path": "textures/mh_assets/asset_1958_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "2a00cdd91b3d7df0c34826e643912244aa5945b0ddb8acd7300671e2b420a03e",
        "obj": "812806e31b4b777b39c7f709e8535fadd40d0f8ba311a55b3234cb23957794d7",
        "mhmat": "162a75c7b4165de9d4740977eea5d565d876a1c250f42bf8464d796ff60b9e3f",
        "diffuse": "8f2597fe8cc7c708b946b75b034b0b7ce9e15ee871673568b435c7b870dd0327"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1958",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1264190065/frill_openfrontshirt.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/248667314/frill_openfrontshirt.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1534608217/frill_openfrontshirt.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1163904341/frill_openfrontshirt.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/327288358/frill_openfrontshirt.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/991628617/sweater1_opill.png"
      }
    },
    {
      "nid": 2800,
      "name": "Jean Shorts",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Cortu",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.184,
            0.765,
            -0.094
          ],
          "max": [
            0.184,
            0.993,
            0.136
          ],
          "size": [
            0.368,
            0.227,
            0.23
          ]
        },
        "fitted_median_edge_m": 0.031,
        "fitted_max_edge_m": 0.0654,
        "fitted_long_edge_pct": 0.27,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 285,
        "faces": 250,
        "triangles": 500,
        "edges": 536,
        "bbox_obj_units": {
          "min": [
            -1.88,
            -1.042,
            -0.943
          ],
          "max": [
            1.88,
            1.129,
            1.421
          ],
          "size": [
            3.759,
            2.172,
            2.364
          ]
        },
        "median_edge_length": 0.281,
        "max_edge_length": 0.4842,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.72,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#121417",
      "diffuse_avg_hex": "#29303E",
      "diffuse_avg_rgb": [
        0.159,
        0.188,
        0.243
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.443,
        0.417,
        0.37
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Shorts jeans em tom preto com trama de sarja bem definida, lavagem desgastada e acabamento PBR fosco realista.",
        "baseColorHex": "#121417",
        "secondaryColorHex": "#21252C",
        "accentColorHex": "#3A404A",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 24,
        "wearAmount": 0.45,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "tecido jeans preto com trama de sarja e lavagem desgastada",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "tecido jeans preto com trama de sarja e lavagem desgastada"
      },
      "exported_texture_path": "textures/mh_assets/asset_2800_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "f26d763703d6730789df5b9818e4871665928d502b4f68762c8aa96fd3779fab",
        "obj": "b541561dbe3eef586b643a1e38e15c5bbabce0f46ed7d1f75326b9cfcfd467a1",
        "mhmat": "91234aad335549161f166b4c9fae8322d6896469efcbf8c64d84ffd56747675c",
        "diffuse": "36c3c78d65b2b044975bce458fdd93d203e5aaf8a48b890370c02ae8321051c7"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2800",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1882157200/jean_shorts.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/2040908959/jean_shorts.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1380090262/jean_shorts.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/389029978/jean_shorts_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1440925663/jean_shorts.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1440925663/jean_shorts.thumb"
      }
    }
  ],
  "project_accessories": [
    {
      "id": "acc_proj_1798153159168_0",
      "name": "DSLR Camera with Tactical Flash",
      "category": "weapon",
      "attach_bone": "RightHand",
      "enabled": false,
      "primary_hex": "#2A2D2F",
      "secondary_hex": "#121415",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1798153159168_1",
      "name": "Directional Shotgun Microphone",
      "category": "weapon",
      "attach_bone": "UpperChest",
      "enabled": false,
      "primary_hex": "#303335",
      "secondary_hex": "#1C1E1F",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1798153159168_2",
      "name": "Crossbody Messenger Bag",
      "category": "bag",
      "attach_bone": "UpperChest",
      "enabled": false,
      "primary_hex": "#4A4C41",
      "secondary_hex": "#2D2E27",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1798153159168_3",
      "name": "Utility Belt with Recorder",
      "category": "holster",
      "attach_bone": "Hips",
      "enabled": false,
      "primary_hex": "#2B2D2A",
      "secondary_hex": "#1A1B19",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1798153159168_4",
      "name": "Fingerless Tactical Gloves",
      "category": "bag",
      "attach_bone": "RightHand",
      "enabled": false,
      "primary_hex": "#333638",
      "secondary_hex": "#1C1E1F",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1798153159168_5",
      "name": "Pendant Necklace",
      "category": "jewelry",
      "attach_bone": "Neck",
      "enabled": false,
      "primary_hex": "#5E5246",
      "secondary_hex": "#383129",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    }
  ],
  "morphology_studio": {
    "gender": "female",
    "height_m": 1.7,
    "head_scale": 1,
    "neck_length": 1,
    "neck_thickness": 0.9,
    "shoulder_width": 0.9,
    "chest_volume": 0.7,
    "bust_volume": 0.6,
    "waist_width": 0.74,
    "hip_width": 0.88,
    "glute_volume": 0.99,
    "arm_length": 1,
    "arm_thickness": 0.95,
    "leg_length": 1.05,
    "leg_thickness": 1.04,
    "hand_scale": 1,
    "foot_scale": 1,
    "muscle_definition": 0.65,
    "body_fat": 0.12,
    "posture_slouch": 0,
    "face_width": 0.95,
    "jaw_width": 0.82,
    "jaw_sharpness": 0.8,
    "chin_length": 1,
    "cheekbone_prominence": 1,
    "cheek_hollow": 0.6,
    "brow_ridge": 0.5,
    "eye_size": 1.05,
    "eye_spacing": 1,
    "eye_tilt": 0.1,
    "eye_shape_preset": "default",
    "eye_opening": 0,
    "eye_upper_lid": 0,
    "eye_lower_lid": 0,
    "eye_outer_corner": 0,
    "eye_inner_corner": 0,
    "eye_epicanthus": 0,
    "eye_fold_height": 0,
    "eye_fold_shape": 0,
    "eye_depth": 0,
    "eye_bags": 0,
    "eye_vertical_pos": 0,
    "nose_length": 0.95,
    "nose_width": 0.9,
    "nose_bridge": 1,
    "mouth_width": 0.95,
    "lip_fullness": 0.85,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#E2BC9F",
    "hair_hex": "#421820",
    "hair_accent_hex": "#9E3838",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 1,
    "eye_left_hex": "#FF0000",
    "eye_right_hex": "#FF0000",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "grey_steel_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#3A3E45",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0,
    "eyeliner_intensity": 0.5,
    "noir_ink_crevice": 0.85
  },
  "morphology_mpfb2_map": [
    {
      "studio_key": "gender",
      "studio_value": "female",
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails/Gender (0=female, 1=male)",
      "mpfb_value": "0.00"
    },
    {
      "studio_key": "height_m",
      "studio_value": 1.7,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.439 (170 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.65,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.650"
    },
    {
      "studio_key": "body_fat",
      "studio_value": 0.12,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.290"
    },
    {
      "studio_key": "bust_volume",
      "studio_value": 0.6,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.600"
    },
    {
      "studio_key": "leg_length",
      "studio_value": 1.05,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-proportions/BodyProportions + legs/legs-scale-vert",
      "mpfb_value": "0.555 (delta 0.18)"
    },
    {
      "studio_key": "shoulder_width",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "-0.357"
    },
    {
      "studio_key": "chest_volume",
      "studio_value": 0.7,
      "status": "mpfb_target",
      "mpfb_parameter": "torso/torso-scale-horiz + torso/torso-scale-depth",
      "mpfb_value": "-1.000"
    },
    {
      "studio_key": "waist_width",
      "studio_value": 0.74,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.743"
    },
    {
      "studio_key": "hip_width",
      "studio_value": 0.88,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.429"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 0.99,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.029"
    },
    {
      "studio_key": "arm_length",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-length + lowerarm-length",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "arm_thickness",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.167"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "0.089"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "neck_length",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-vert-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "neck_thickness",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "-0.357"
    },
    {
      "studio_key": "head_scale",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "face_width",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-horiz-decr|incr",
      "mpfb_value": "-0.200"
    },
    {
      "studio_key": "jaw_width",
      "studio_value": 0.82,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-0.514"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.8,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.600"
    },
    {
      "studio_key": "chin_length",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-height-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "cheekbone_prominence",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.990"
    },
    {
      "studio_key": "cheek_hollow",
      "studio_value": 0.6,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-inner-decr + r-cheek-inner-decr",
      "mpfb_value": "-0.600"
    },
    {
      "studio_key": "brow_ridge",
      "studio_value": 0.5,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.150"
    },
    {
      "studio_key": "eye_size",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "0.091"
    },
    {
      "studio_key": "eye_spacing",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-trans-in|out + r-eye-trans-in|out",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_tilt",
      "studio_value": 0.1,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner1-up|down + r-eye-corner1-up|down",
      "mpfb_value": "0.100"
    },
    {
      "studio_key": "eye_opening",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-height1-decr|incr + r-eye-height1-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_upper_lid",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-height2-decr|incr + r-eye-height2-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_lower_lid",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-height3-decr|incr + r-eye-height3-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_outer_corner",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner1-down|up + r-eye-corner1-down|up",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_inner_corner",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner2-down|up + r-eye-corner2-down|up",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_epicanthus",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-epicanthus-out|in + r-eye-epicanthus-out|in",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_fold_height",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-eyefold-down|up + r-eye-eyefold-down|up",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_fold_shape",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-eyefold-concave|convex + r-eye-eyefold-concave|convex",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_depth",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-push1-in|out + r-eye-push1-in|out",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_bags",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-bag-incr + eye-bag-out (L/R)",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "eye_vertical_pos",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-trans-down|up + r-eye-trans-down|up",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "nose_length",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.143"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "-0.286"
    },
    {
      "studio_key": "nose_bridge",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "1.000"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "-0.167"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 0.85,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "-0.200"
    },
    {
      "studio_key": "ear_size",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-scale + r-ear-scale",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "ear_pointiness",
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-shape-pointed + r-ear-shape-pointed",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "posture_slouch",
      "studio_value": 0,
      "status": "studio_only",
      "mpfb_parameter": "— (sem target MPFB2)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "noir_ink_crevice",
      "studio_value": 0.85,
      "status": "studio_only",
      "mpfb_parameter": "— (sem target MPFB2)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "facial_hair",
      "studio_value": 0,
      "status": "studio_only",
      "mpfb_parameter": "— (usar asset .mhclo hm09 ou textura de pele)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "eyeliner_intensity",
      "studio_value": 0.5,
      "status": "studio_only",
      "mpfb_parameter": "— (overlay de textura facial)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "facial_scar",
      "studio_value": 0,
      "status": "studio_only",
      "mpfb_parameter": "— (decal/textura de pele customizada)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "underwear_style",
      "studio_value": "none",
      "status": "studio_only",
      "mpfb_parameter": "— (somente preview do estúdio)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "hair_style",
      "studio_value": "bald",
      "status": "studio_only",
      "mpfb_parameter": "— (somente preview quando sem .mhclo de cabelo)",
      "mpfb_value": "N/A"
    }
  ],
  "facial_expressions": {
    "blink": 0,
    "jaw_open": 0,
    "smile": 0,
    "frown_anger": 0.1,
    "brow_tension": 0.35,
    "surprise": 0,
    "sneer": 0
  },
  "godot_noir_shader": {
    "preset_id": "noir_wolf_among_us",
    "preset_name": "2D Noir HQ (The Wolf Among Us)",
    "renderer": "gl_compatibility",
    "shader_path": "res://shaders/uuh_noir_toon.gdshader",
    "outline_shader_path": "res://shaders/uuh_noir_outline.gdshader",
    "uniforms": {
      "bands": 3,
      "shadow_threshold": 0.44,
      "shadow_smoothness": 0.06,
      "shadow_color_hex": "#2A3A54",
      "rim_color_hex": "#93C5FD",
      "rim_intensity": 0.36,
      "rim_power": 3.2,
      "hatch_density": 20,
      "hatch_strength": 0.32,
      "hatch_fade_start": 2.5,
      "hatch_fade_end": 9.5,
      "outline_thickness": 0.011,
      "outline_color_hex": "#121318",
      "specular_strength": 0.25,
      "preserve_dark_blacks": 1,
      "black_luma_ceiling": 0.085
    },
    "studio_uniforms": {
      "bands": 3,
      "outlineThickness": 0.011,
      "outlineColor": "#121318",
      "shadowTint": "#2A3A54",
      "rimIntensity": 0.36,
      "rimColor": "#93C5FD",
      "hatchDensity": 20,
      "hatchStrength": 0.32,
      "halftoneScale": 0,
      "quantizeSteps": 0,
      "specularStrength": 0.25
    }
  },
  "studio_extras": {
    "selected_kit_index": 0,
    "kit_garment_colors": {},
    "lighting_mood": "noir_night",
    "viewport_brightness": 1.12,
    "sculpt_deltas": {}
  },
  "scene_light": {
    "azimuthDeg": -52,
    "elevationDeg": 58,
    "intensity": 1.35,
    "color": "#FFB86B",
    "ambientIntensity": 0.24,
    "showLampGizmo": true
  },
  "animations": {
    "active_clip": "Idle_Breathing",
    "active_makehuman_bvh": null,
    "export_clips": [
      "Idle_Breathing",
      "Walk_Cycle",
      "Run_Cycle",
      "Sprint_Panic_Flee",
      "Crouch_Idle",
      "Crouch_Walk",
      "Jump_Action",
      "Combat_Roll",
      "Climb_Ladder",
      "Climb_Wall_Ledge",
      "Swim_Surface_Freestyle",
      "Dive_Underwater_Swim",
      "Combat_Ready",
      "Melee_Punch_Combo",
      "Pistol_Aim_Shoot",
      "Rifle_Aim_Shoot",
      "Blade_Slash_Combo",
      "Drive_Car_Steer",
      "Photo_Camera_Shoot",
      "Smartphone_Inspect",
      "Flashlight_Search"
    ]
  }
}
```

## 10. Shader Noir 2D-in-3D para Godot 4.8 (`gl_compatibility`)

> Preset ativo no estúdio: **2D Noir HQ (The Wolf Among Us)** (`noir_wolf_among_us`) · Compatível com **Godot 4.8 (`gl_compatibility`)**, com bandas quantizadas posterizadas, rim light colorido, hachura opcional com fade de distância, guards de textura ausente e preservação estrita de pretos/pupilas (`preserve_dark_blacks = 1.0`).

### Uniforms Atuais do Preset

| Uniform | Valor Atual | Papel no Pipeline |
| :--- | :--- | :--- |
| `bands` | `3` | Quantidade de bandas posterizadas de luz/sombra |
| `shadow_threshold` | `0.44` | Limiar de corte entre luz e sombra |
| `shadow_smoothness` | `0.06` | Suavidade da transição da borda de sombra |
| `shadow_color` | `#2A3A54` | Tint frio/noir da área sombreada |
| `rim_color` / `rim_intensity` | `#93C5FD` · `0.36` | Recorte de silhueta Fresnel colorido |
| `hatch_strength` / `hatch_density` | `0.32` · `20` | Hachura de nanquim na sombra (com fade `2.5m..9.5m`) |
| `outline_thickness` / `outline_color` | `0.011` · `#121318` | Contorno inverted-hull no `next_pass` |
| `preserve_dark_blacks` / `black_luma_ceiling` | `1` · `0.085` | Impede que pupilas (#040406) e pretos profundos lavem ou acinzentem |

### Código-Fonte Completo — `res://shaders/uuh_noir_toon.gdshader`

```gdshader
shader_type spatial;
// Godot 4.8 — Compatível com renderer gl_compatibility (OpenGL 3.3 / WebGL2)
// Estilo: Noir 2D-in-3D (The Wolf Among Us / UUH) com preservação de pretos e pupilas
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_toon, specular_toon;

// --- Texturas opcionais (com guards para ausência de mapa) ---
uniform bool use_albedo_tex = true;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec4 albedo_tint : source_color = vec4(1.0, 1.0, 1.0, 1.0);

uniform bool use_roughness_tex = false;
uniform sampler2D roughness_tex : filter_linear_mipmap, hint_default_white;
uniform float roughness_value : hint_range(0.05, 1.0) = 0.82;

uniform bool use_normal_tex = false;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap;
uniform float normal_scale : hint_range(0.0, 2.0) = 0.75;

// --- Quantização Noir (posterize) & Sombra ---
uniform float bands : hint_range(2.0, 5.0, 1.0) = 3.0;
uniform float shadow_threshold : hint_range(0.05, 0.95) = 0.440;
uniform float shadow_smoothness : hint_range(0.005, 0.25) = 0.060;
uniform vec3 shadow_color : source_color = vec3(0.165, 0.227, 0.329);
uniform float shadow_mix_strength : hint_range(0.0, 1.0) = 0.72;

// --- Rim Light Colorido ---
uniform vec3 rim_color : source_color = vec3(0.576, 0.773, 0.992);
uniform float rim_intensity : hint_range(0.0, 1.5) = 0.360;
uniform float rim_power : hint_range(1.2, 6.0) = 3.20;

// --- Hachura / Linhas de Nanquim (com atenuação por distância) ---
uniform float hatch_strength : hint_range(0.0, 1.0) = 0.320;
uniform float hatch_density : hint_range(4.0, 48.0) = 20.00;
uniform float hatch_fade_start : hint_range(0.5, 15.0) = 2.50;
uniform float hatch_fade_end : hint_range(2.0, 30.0) = 9.50;
uniform vec3 ink_color : source_color = vec3(0.024, 0.027, 0.039);

// --- Especular & Preservação Estrita de Pretos (Pupilas / Traços Escuros) ---
uniform float specular_strength : hint_range(0.0, 1.5) = 0.250;
uniform float preserve_dark_blacks : hint_range(0.0, 1.0) = 1.00;
uniform float black_luma_ceiling : hint_range(0.02, 0.20) = 0.085;

varying float v_cam_dist;
varying float v_dark_mask;

void vertex() {
    vec4 mv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
    v_cam_dist = length(mv.xyz);
}

void fragment() {
    vec3 base_rgb = albedo_tint.rgb;
    float base_alpha = albedo_tint.a;
    if (use_albedo_tex) {
        vec4 tex = texture(albedo_tex, UV);
        base_rgb *= tex.rgb;
        base_alpha *= tex.a;
    }

    // Detecta pixels muito escuros (pupilas #040406, delineado, preto absoluto)
    // para que rim light / shadow tint nunca "lavem" ou acinzentem o preto.
    float luma = dot(base_rgb, vec3(0.2126, 0.7152, 0.0722));
    v_dark_mask = 1.0 - smoothstep(black_luma_ceiling * 0.35, black_luma_ceiling, luma);

    ALBEDO = base_rgb;
    ALPHA = base_alpha;
    METALLIC = 0.0;
    ROUGHNESS = use_roughness_tex
        ? clamp(texture(roughness_tex, UV).g * roughness_value, 0.05, 1.0)
        : roughness_value;

    if (use_normal_tex) {
        NORMAL_MAP = texture(normal_tex, UV).rgb;
        NORMAL_MAP_DEPTH = normal_scale;
    }
}

void light() {
    float ndotl_raw = dot(NORMAL, LIGHT) * 0.5 + 0.5;
    float lit_signal = clamp(ndotl_raw * ATTENUATION, 0.0, 1.0);

    // Transição principal de sombra + bandas posterizadas quantizadas
    float primary_band = smoothstep(
        shadow_threshold - shadow_smoothness,
        shadow_threshold + shadow_smoothness,
        lit_signal
    );
    float posterized = floor(lit_signal * bands) / max(1.0, bands - 1.0);
    float band_factor = clamp(mix(primary_band, posterized, 0.55), 0.0, 1.0);

    // Sombra colorida preservando pretos profundos (não lava pupilas nem roupas pretas)
    float dark_guard = 1.0 - (v_dark_mask * preserve_dark_blacks);
    vec3 tinted_shadow = mix(ALBEDO * 0.38, ALBEDO * shadow_color * 1.45, shadow_mix_strength * dark_guard);
    vec3 lit_albedo = ALBEDO * LIGHT_COLOR;
    vec3 cel_col = mix(tinted_shadow, lit_albedo, band_factor);

    // Hachura / linhas de nanquim apenas na sombra e atenuadas pela distância da câmera
    if (hatch_strength > 0.001) {
        float dist_fade = 1.0 - smoothstep(hatch_fade_start, max(hatch_fade_start + 0.1, hatch_fade_end), v_cam_dist);
        float diag_a = sin((SCREEN_UV.x + SCREEN_UV.y) * hatch_density * 28.0);
        float diag_b = sin((SCREEN_UV.x - SCREEN_UV.y) * hatch_density * 28.0);
        float mid_shadow = 1.0 - smoothstep(shadow_threshold * 0.45, shadow_threshold + 0.08, lit_signal);
        float deep_shadow = 1.0 - smoothstep(0.05, shadow_threshold * 0.65, lit_signal);
        float hatch_lines =
            smoothstep(0.45, 0.78, diag_a) * mid_shadow * 0.65 +
            smoothstep(0.55, 0.85, diag_b) * deep_shadow * 0.85;
        float ink_factor = clamp(hatch_lines * hatch_strength * dist_fade, 0.0, 0.85);
        cel_col = mix(cel_col, ink_color, ink_factor);
    }

    // Rim light colorido na silhueta (suprimido em pixels de pupila/preto puro)
    float fresnel = pow(1.0 - max(0.0, dot(NORMAL, VIEW)), rim_power);
    float rim_cut = smoothstep(0.40, 0.62, fresnel) * smoothstep(0.15, 0.75, lit_signal + 0.25);
    vec3 rim_contrib = rim_color * rim_cut * rim_intensity * 0.50 * dark_guard;

    // Especular toon discreto (preserva brilho nítido no olho sem acinzentar a pupila)
    vec3 H = normalize(LIGHT + VIEW);
    float spec = pow(max(0.0, dot(NORMAL, H)), mix(48.0, 12.0, ROUGHNESS));
    float spec_cut = smoothstep(0.65, 0.76, spec) * specular_strength * ATTENUATION;

    DIFFUSE_LIGHT += cel_col + rim_contrib;
    SPECULAR_LIGHT += LIGHT_COLOR * spec_cut * 0.35;
}
```

### Contorno (`next_pass`) — `res://shaders/uuh_noir_outline.gdshader`

```gdshader
shader_type spatial;
// Godot 4.8 gl_compatibility — Pass de Contorno Noir (anexar como next_pass)
render_mode unshaded, cull_front, depth_draw_opaque;

uniform float outline_thickness : hint_range(0.0, 0.035) = 0.0110;
uniform vec3 outline_color : source_color = vec3(0.071, 0.075, 0.094);
uniform float distance_compensation : hint_range(0.0, 1.0) = 0.25;

void vertex() {
    float cam_dist = length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
    float scale_factor = mix(1.0, clamp(cam_dist * 0.45, 0.5, 2.2), distance_compensation);
    VERTEX += NORMAL * outline_thickness * scale_factor;
}

void fragment() {
    ALBEDO = outline_color;
}
```

### Exemplo de Instanciação no Godot 4.8 (Material + Parâmetros)

```gdscript
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em clara_lopez
extends Node3D

@export var toon_shader: Shader = preload("res://shaders/uuh_noir_toon.gdshader")
@export var outline_shader: Shader = preload("res://shaders/uuh_noir_outline.gdshader")

func apply_noir_material(mesh_instance: MeshInstance3D, surface_idx: int, diffuse_tex: Texture2D, tint_rgb: Color, is_eye := false) -> void:
    var mat := ShaderMaterial.new()
    mat.shader = toon_shader

    # Textura difusa opcional (com guard seguro quando null)
    mat.set_shader_parameter("use_albedo_tex", diffuse_tex != null)
    if diffuse_tex != null:
        mat.set_shader_parameter("albedo_tex", diffuse_tex)
    mat.set_shader_parameter("albedo_tint", tint_rgb)

    # Preset Noir atual exportado pelo Goblin Model Studio
    mat.set_shader_parameter("bands", 3.0)
    mat.set_shader_parameter("shadow_threshold", 0.440)
    mat.set_shader_parameter("shadow_smoothness", 0.060)
    mat.set_shader_parameter("shadow_color", Color(0.165, 0.227, 0.329, 1.0))
    mat.set_shader_parameter("rim_color", Color(0.576, 0.773, 0.992, 1.0))
    mat.set_shader_parameter("rim_intensity", 0.360)
    mat.set_shader_parameter("hatch_density", 20.00)
    mat.set_shader_parameter("hatch_strength", 0.0 if is_eye else 0.320)
    mat.set_shader_parameter("specular_strength", 0.75 if is_eye else 0.250)
    mat.set_shader_parameter("preserve_dark_blacks", 1.00)
    mat.set_shader_parameter("black_luma_ceiling", 0.085)

    # Contorno invertido (next_pass) — desativado nos olhos para não borrar a esclera
    if not is_eye and 0.0110 > 0.0:
        var outline_mat := ShaderMaterial.new()
        outline_mat.shader = outline_shader
        outline_mat.set_shader_parameter("outline_thickness", 0.0110)
        outline_mat.set_shader_parameter("outline_color", Color(0.071, 0.075, 0.094, 1.0))
        mat.next_pass = outline_mat

    mesh_instance.set_surface_override_material(surface_idx, mat)
```
