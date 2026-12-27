# Ficha Técnica Verificável — KITSUBE-999

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 11/11 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `11× hm08` · Malhas-fonte suspeitas: `1`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | KITSUBE-999 |
| **Código do Projeto** | `proj_1798154142618` |
| **Gênero do Modelo** | **Mulher** (`female`) · MPFB2 `Gender = 0.00` |
| **Altura Total** | 1.68 m (168 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `eastern_anime` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#D8A88A` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#2C2C30` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-24T23:29:14.907Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#000000` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#000000` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Straight Bangs
- **Código (MakeHuman NID):** `2810`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** Cortu
- **Licença:** CC0
- **Estatísticas da Malha-Fonte (`.obj`):** `848` vértices · `564` faces · `1128` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.89, 0.89] (Δ1.77) · Y:[5.23, 7.95] (Δ2.71) · Z:[-0.57, 1.49] (Δ2.05)
  - **Arestas (`.obj`):** mediana `0.2003` · máxima `0.823` (`4.11×` mediana) · **`7.49%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#000000` (Tint Multiplicativo)
- **Média do Difuso Original:** `#2F273B` · RGB `[0.186, 0.152, 0.231]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0, 0, 0]` → `Color(0.000, 0.000, 0.000, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/2810
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1740776942/straight_bangs.mhclo · SHA-256: `64ad5941c9380d507a6cd7c8c8f42a348f36f116b1fc5ccebd4f72e5e279ccda`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/507042649/straight_bangs.obj · SHA-256: `947428e271fa06c74bf5cb635e7779a37ac7e38c00313235473429b34d744287`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/957849198/straight_bangs.mhmat · SHA-256: `ba267539c63fd7410e9c76a189391bb077daac6d27afadc256071839aa68aeb4`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/352592950/straight_bangs_diff.png · SHA-256: `a191c260f7e659560c2b03de410c4df636688575e5944c4b4b8fc336f39e47f7`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Sobrancelhas | Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC-BY | `400` | `#FFFFFF` | `[1.992, 1.992, 1.992]` |
| Calçado / Botas | Floppy Overknee Shoes | `2803` | `hm08` | **Encaixe OK ✓** | regular | Cortu | CC0 | `3128` | `#121212` | `[0.525, 0.775, 0.854]` |
| Luvas | MMA/Fighting gloves | `95` | `hm08` | **Encaixe OK ✓** | regular | learning | CC0 | `4392` | `#181B22` | `[0.154, 0.176, 0.148]` |
| Cabelo / Penteado | Straight Bangs | `2810` | `hm08` | **Encaixe OK ✓** | regular | Cortu | CC0 | `1128` | `#000000` | `[0, 0, 0]` |
| Acessório | Heroine cowl 1 | `2047` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC-BY | `16212` | `#B91C1C` | `[4, 2.745, 2.745]` |
| Calça / Saia | Jogging_Pants_2 | `3116` | `hm08` | **Encaixe OK ✓** | regular | joachip | CC0 | `3448` | `#121418` | `[0.071, 0.078, 0.094]` |
| Chapéu / Capuz | Heroine mask 3 | `3376` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC-BY | `1564` | `#B91C1C` | `[4, 2.745, 2.745]` |
| Casaco / Jaqueta | "Assassins Creed Jacket" | `245` | `hm08` | **Encaixe OK ✓** | regular | o4saken | CC0 | `8068` | `#000000` | `[0, 0, 0]` |
| Acessório | Hero belt 1 | `2112` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC0 | `1112` | `#121212` | `[0.1, 1.387, 1.387]` |
| Barba / Bigode | Jade_Mask | `3148` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | JALdMIC | CC-BY | `1292` | `#B91C1C` | `[2.438, 0.193, 0.846]` |
| Blusa / Camisa | tube top funky colors | `975` | `hm08` | **Encaixe OK ✓** | regular | skalldyrssuppe | CC0 | `2912` | `#121212` | `[0.179, 0.18, 0.153]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Sobrancelhas — Stylized Eyebrows A (espessa / reta toon — low-poly 3D) (`NID: 3459`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.11×0.02×0.03 m` · aresta med `0.32 cm` · máx `0.55 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `204` vértices · `200` faces · `400` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.10) · Y:[1.56, 1.57] (Δ0.01) · Z:[0.12, 0.14] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0022` · máxima `0.0045` (`2.08×` mediana) · **`1.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FFFFFF` (Tint Multiplicativo)
- **Média do Difuso Original:** `#808080` · RGB `[0.502, 0.502, 0.502]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[1.992, 1.992, 1.992]` → Godot: `Color(1.992, 1.992, 1.992, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3459
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo
  - **SHA-256 (`.mhclo`):** `554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj
  - **SHA-256 (`.obj`):** `32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat
  - **SHA-256 (`.mhmat`):** `f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Calçado / Botas — Floppy Overknee Shoes (`NID: 2803`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.47×0.60×0.26 m` · aresta med `1.84 cm` · máx `5.95 cm` · `>2×med: 9.34%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Cortu · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1586` vértices · `1564` faces · `3128` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.26, 2.26] (Δ4.52) · Y:[-8.33, -2.57] (Δ5.76) · Z:[-0.46, 2.07] (Δ2.52)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1555` · máxima `0.4841` (`3.11×` mediana) · **`7.31%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121212` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.45` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_2803_albedo.png`
- **Média do Difuso Original:** `#221715` · RGB `[0.135, 0.091, 0.083]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.525, 0.775, 0.854]` → Godot: `Color(0.525, 0.775, 0.854, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2803
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1852998971/floppy_overknee_shoe.mhclo
  - **SHA-256 (`.mhclo`):** `847421d4ba77173ccdda43474797d1c09a7123ae2b0cb482919e4b1c50287134`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/189872066/floppy_overknee_shoe.obj
  - **SHA-256 (`.obj`):** `be1359b7cad1750d509d79cb33d016ed1611ef3bdd16ca5a72e630f8a285a76c`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1282506656/floppy_overknee_shoe.mhmat
  - **SHA-256 (`.mhmat`):** `3e73704772d2f57a9ccd62a01e24aa3325a4e2b4fdb25f3da54ef5ca4e2a48f3`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4298/1251977354/floppy_overknee_shoe_diff.png
  - **SHA-256 (difuso):** `97b69480fc4f9ac5b85e1983f93cfc1e293fbb5c8ba1f5c394ece0d561bf8399`

#### Luvas — MMA/Fighting gloves (`NID: 95`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.01×0.14×0.17 m` · aresta med `0.64 cm` · máx `2.51 cm` · `>2×med: 7.45%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** learning · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2740` vértices · `2196` faces · `4392` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.95, 4.95] (Δ9.89) · Y:[9.92, 11.23] (Δ1.31) · Z:[1.25, 2.96] (Δ1.71)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0532` · máxima `0.2473` (`4.64×` mediana) · **`7.99%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Média do Difuso Original:** `#9C99E6` · RGB `[0.612, 0.6, 0.903]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.154, 0.176, 0.148]` → Godot: `Color(0.154, 0.176, 0.148, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/95
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/749721997/mma_gloves.mhclo
  - **SHA-256 (`.mhclo`):** `d9941430c0a6ce1029df1526606d66a5ff1e801975939e19808c2fd1c7eca38a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/116217655/mma_gloves.obj
  - **SHA-256 (`.obj`):** `ecd6c00a8989bf20723edc0e4d83d0246983ca7d995435bdfae42100f3cd6f89`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/1762190731/mma_gloves.mhmat
  - **SHA-256 (`.mhmat`):** `d01dea42b8e358288c902f8ad0feddd025902128b478a10a40357603a5cc17eb`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/39/810511779/tex2.png
  - **SHA-256 (difuso):** `3fe00fbbd4c2937cafc40a74db67646c4d8f7f72ab95046b81ac2a4d4cfbce6d`

#### Acessório — Heroine cowl 1 (`NID: 2047`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.17×0.26×0.09 m` · aresta med `0.26 cm` · máx `0.48 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `8107` vértices · `8106` faces · `16212` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.86, 0.88] (Δ1.74) · Y:[6.12, 8.57] (Δ2.46) · Z:[0.79, 1.65] (Δ0.85)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0237` · máxima `0.0455` (`1.92×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#B91C1C` (Tint Multiplicativo)
- **Material / Textura IA:** `metal` · Rugosidade `0.18` · Metálico `0.95` · PNG gerado: `textures/mh_assets/asset_2047_albedo.png`
- **Média do Difuso Original:** `#000000` · RGB `[0, 0, 0]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[4, 2.745, 2.745]` → Godot: `Color(4.000, 2.745, 2.745, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2047
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1664824483/heroine_cowl_1.mhclo
  - **SHA-256 (`.mhclo`):** `d611534996badf199ae9b3750c7ccfbd19dc14cc4a6656c42027bd497c43914e`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1387288906/heroine_cowl_1.obj
  - **SHA-256 (`.obj`):** `026fa0682eb1dd517b3b993627911c767e10d88844f2c7dd322543decaa9bd35`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1967009528/heroine_cowl_1.mhmat
  - **SHA-256 (`.mhmat`):** `672b4e5deffe23cdf55988e51a6dfd9ce24c70ef5862de0d9465f0b4d674828b`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/69094448/black.png
  - **SHA-256 (difuso):** `c022bea17268b7d6111dd42a341fb7ce1e6fa9bf88242f332c2494c4ba0bb8dc`

#### Calça / Saia — Jogging_Pants_2 (`NID: 3116`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.44×0.92×0.23 m` · aresta med `2.29 cm` · máx `5.87 cm` · `>2×med: 4.06%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** joachip · **Licença:** CC0 · **z_depth:** `25`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1764` vértices · `1724` faces · `3448` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.66, 0.66] (Δ1.32) · Y:[-0.33, 0.17] (Δ0.50) · Z:[-0.13, 0.35] (Δ0.48)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0201` · máxima `0.0557` (`2.77×` mediana) · **`2.49%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121418` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.82` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_3116_albedo.png`
- **Média do Difuso Original:** `#FFFFFF` · RGB `[1, 1, 1]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.071, 0.078, 0.094]` → Godot: `Color(0.071, 0.078, 0.094, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3116
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/7237/1152725483/Jogging_Pants_2.mhclo
  - **SHA-256 (`.mhclo`):** `74cf4a7f402f923d8481a0ebd322f3c3b709f6f741ad4b17b504bdbea57dd171`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/7237/136058435/Jogging_Pants_2.obj
  - **SHA-256 (`.obj`):** `1b5530d340ff205390d87c80d26e40af58ae355118d899ec8105b23e25e049dd`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/7237/1775546287/Jogging_Pants_2.mhmat
  - **SHA-256 (`.mhmat`):** `3b9f6aa85798179b2df8c05c20ede2e8969aa6b31a7b62867df041a56531a5bc`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/7237/351569933/Jogging_Pants_2_diffuse.jpg
  - **SHA-256 (difuso):** `8bd01f7aa106a8f787d9ce1a3db6e094c9d7e2e32f1966c8577905d170279a70`

#### Chapéu / Capuz — Heroine mask 3 (`NID: 3376`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.14×0.10×0.06 m` · aresta med `0.55 cm` · máx `1.73 cm` · `>2×med: 3.84%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `780` vértices · `782` faces · `1564` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.65, 0.65] (Δ1.29) · Y:[6.34, 7.25] (Δ0.91) · Z:[0.86, 1.46] (Δ0.60)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0439` · máxima `0.1388` (`3.16×` mediana) · **`7.29%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#B91C1C` (Tint Multiplicativo)
- **Material / Textura IA:** `metal` · Rugosidade `0.18` · Metálico `0.95` · PNG gerado: `textures/mh_assets/asset_3376_albedo.png`
- **Média do Difuso Original:** `#000000` · RGB `[0, 0, 0]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[4, 2.745, 2.745]` → Godot: `Color(4.000, 2.745, 2.745, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3376
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/880267213/heroine_mask_3.mhclo
  - **SHA-256 (`.mhclo`):** `8d1c6f8556dcb9a44b06836f8713a9325a644362de6d6af170d90a7749478e54`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1299688356/heroine_mask_3.obj
  - **SHA-256 (`.obj`):** `348c39f353497a78a6cfbbabd34f93e302a6dfb73a8d7ea4137e5e7fb6b58c49`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1391565054/heroine_mask_3.mhmat
  - **SHA-256 (`.mhmat`):** `d33da1f34450ec48457aaa7a5ab766d19b5059b3b90794129a6da791c5b36936`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1453049350/heroine_mask_3.png
  - **SHA-256 (difuso):** `72ac5e9f328060fae3ae3a02811d6243f18d25a265242e8a752fac6d22d2e7d4`

#### Casaco / Jaqueta — "Assassins Creed Jacket" (`NID: 245`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.95×1.19×0.37 m` · aresta med `2.04 cm` · máx `10.47 cm` · `>2×med: 9.18%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** o4saken · **Licença:** CC0 · **z_depth:** `61`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `4134` vértices · `4034` faces · `8068` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-5.26, 5.26] (Δ10.51) · Y:[-2.00, 9.49] (Δ11.49) · Z:[-1.72, 2.51] (Δ4.22)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1826` · máxima `0.8625` (`4.72×` mediana) · **`10.73%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#000000` (Tint Multiplicativo)
- **Média do Difuso Original:** `#BCADAA` · RGB `[0.736, 0.679, 0.668]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0, 0, 0]` → Godot: `Color(0.000, 0.000, 0.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/245
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/726/93269067/assassins.mhclo
  - **SHA-256 (`.mhclo`):** `e4315246bf5e33d11caac82d4dd1a5bf92c7612d302123383631ab29080a061f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/726/527306783/assassins.obj
  - **SHA-256 (`.obj`):** `d770e92a7399eb0558bd2a12f55d9e0de138c09bc0df30f70f4a001fe8115a85`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/726/1108385487/assassins.mhmat
  - **SHA-256 (`.mhmat`):** `c11186031b1c45d20087223ed555e40228309f426b51100f972055a09511fa4b`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/726/1775695816/JACKETDIFUSE.png
  - **SHA-256 (difuso):** `ddfd241604facac7bb7b7ff2796e14b02fdc3c9bc5876831a6f22fd325c2ffd4`

#### Acessório — Hero belt 1 (`NID: 2112`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.29×0.11×0.19 m` · aresta med `1.91 cm` · máx `4.15 cm` · `>2×med: 0.3%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `556` vértices · `556` faces · `1112` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.62, 1.62] (Δ3.24) · Y:[1.95, 2.99] (Δ1.05) · Z:[-0.68, 1.54] (Δ2.22)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1663` · máxima `0.3068` (`1.84×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121212` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.45` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_2112_albedo.png`
- **Média do Difuso Original:** `#B40D0D` · RGB `[0.706, 0.051, 0.051]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.1, 1.387, 1.387]` → Godot: `Color(0.100, 1.387, 1.387, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2112
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1335826916/hero_belt_1.mhclo
  - **SHA-256 (`.mhclo`):** `dd1ae79703d93084ca97d38615f3d01e4938c4fcc794619f35a7a7ac8834435a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/959946675/hero_belt_1.obj
  - **SHA-256 (`.obj`):** `55c59b1dbe18d8a881bf8f4809313cf3efa0d660cefa90d20fbe262c7ffc1b3f`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/690538742/hero_belt_1.mhmat
  - **SHA-256 (`.mhmat`):** `2f25e12c11bd1ccd6f0ed16a13432e23dd4a449a6e9c90541d5385018e341e8c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/44049462/red.png
  - **SHA-256 (difuso):** `86df8f431cace4a2038bb7af2f9702d4f636161d36f02f4194a2b840f31a8579`

#### Barba / Bigode — Jade_Mask (`NID: 3148`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.14×0.10×0.10 m` · aresta med `0.52 cm` · máx `1.82 cm` · `>2×med: 7.74%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** JALdMIC · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — BBox fora do espaço do corpo (X:[-0.7,0.7] Y:[14.4,15.3] Z:[0.7,1.6])
- **Estatísticas da Malha-Fonte (`.obj`):** `680` vértices · `646` faces · `1292` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.67, 0.67] (Δ1.34) · Y:[14.36, 15.33] (Δ0.97) · Z:[0.71, 1.61] (Δ0.89)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0443` · máxima `0.169` (`3.81×` mediana) · **`9.13%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#B91C1C` (Tint Multiplicativo)
- **Material / Textura IA:** `metal` · Rugosidade `0.18` · Metálico `0.95` · PNG gerado: `textures/mh_assets/asset_3148_albedo.png`
- **Média do Difuso Original:** `#4C9121` · RGB `[0.298, 0.569, 0.13]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[2.438, 0.193, 0.846]` → Godot: `Color(2.438, 0.193, 0.846, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3148
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/6992/1332108043/jade_mask.mhclo
  - **SHA-256 (`.mhclo`):** `36fa007dddcd90007c39042094872a635c59c68484d8dc2221e45f3f73be21c2`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/6992/1937304275/jade_mask.obj
  - **SHA-256 (`.obj`):** `8ffa1cd951a340b0c935342ab82d2f76ebbed0a7654e7cd700b8713cdcda2200`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/6992/1420196080/jade_mask.mhmat
  - **SHA-256 (`.mhmat`):** `2302fa7d36053617e18ade459483415c2ee6704db6d1e5f0a14267742f9816dd`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/6992/2070417876/jade_mask.png
  - **SHA-256 (difuso):** `ed52f2ffe5c30a61bda202e2e4c75008494db3909efbe6b91f6ae1b8f67dcdc4`

#### Blusa / Camisa — tube top funky colors (`NID: 975`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.30×0.27×0.22 m` · aresta med `1.76 cm` · máx `3.53 cm` · `>2×med: 0.05%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** skalldyrssuppe · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1456` vértices · `1456` faces · `2912` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.24, 1.24] (Δ2.47) · Y:[0.04, 2.05] (Δ2.01) · Z:[-0.69, 1.25] (Δ1.94)
  - **Comprimento de Arestas (`.obj`):** mediana `0.131` · máxima `0.2503` (`1.91×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121212` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.85` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_975_albedo.png`
- **Média do Difuso Original:** `#656476` · RGB `[0.394, 0.392, 0.463]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.179, 0.18, 0.153]` → Godot: `Color(0.179, 0.180, 0.153, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/975
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2587/266469820/tube_top.mhclo
  - **SHA-256 (`.mhclo`):** `99f193451b32a6640b8114439fa6051a7e36832068d933f87156b215ea030a93`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2587/1219621249/tube_top.obj
  - **SHA-256 (`.obj`):** `d1e8a972011ce8f26a5897be48556f7affeb896fe5875b2658b0820db7701656`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2587/921795094/tube_top.mhmat
  - **SHA-256 (`.mhmat`):** `ed5f6a50742abee855d457f7616f6b88f564180743860e8d1ddfffeb02112264`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2587/1115445722/tube_top_diff.png
  - **SHA-256 (difuso):** `aa964af2a43c0b9986978e601c23b4ec66f52601148ea75a6247e20e245e5dca`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`43.656 tris`** (`22.855` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+33.656 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | 204 | 200 | **400** | 4.0% | Manter `1.00` (sem decimate) |
| Floppy Overknee Shoes | `2803` | 1586 | 1564 | **3128** | 31.3% | `ratio = 0.21` (→ ~657 tris) |
| MMA/Fighting gloves | `95` | 2740 | 2196 | **4392** | 43.9% | `ratio = 0.21` (→ ~922 tris) |
| Straight Bangs | `2810` | 848 | 564 | **1128** | 11.3% | Manter `1.00` (sem decimate) |
| Heroine cowl 1 | `2047` | 8107 | 8106 | **16212** | 162.1% | `ratio = 0.21` (→ ~3405 tris) |
| Jogging_Pants_2 | `3116` | 1764 | 1724 | **3448** | 34.5% | `ratio = 0.21` (→ ~724 tris) |
| Heroine mask 3 | `3376` | 780 | 782 | **1564** | 15.6% | `ratio = 0.21` (→ ~328 tris) |
| "Assassins Creed Jacket" | `245` | 4134 | 4034 | **8068** | 80.7% | `ratio = 0.21` (→ ~1694 tris) |
| Hero belt 1 | `2112` | 556 | 556 | **1112** | 11.1% | Manter `1.00` (sem decimate) |
| Jade_Mask | `3148` | 680 | 646 | **1292** | 12.9% | `ratio = 0.21` (→ ~271 tris) |
| tube top funky colors | `975` | 1456 | 1456 | **2912** | 29.1% | `ratio = 0.21` (→ ~612 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

_Nenhum acessório extra cadastrado neste projeto._

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `female` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `0.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.68` | Macro Slider | `macrodetails-height/Height` | `0.404 (168 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.58` | Macro Slider | `macrodetails-universal/Muscle` | `0.580` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.04` | Macro Slider | `macrodetails-universal/Weight` | `0.230` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.52` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.520` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.04` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.544 (delta 0.14)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `0.94` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `-0.214` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `0.7` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `-1.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.74` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.743` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.82` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.643` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `1.05` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `0.111` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.02` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.080` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.94` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.200` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `1.02` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `0.044` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `0.96` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `-0.160` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `0.96` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `-0.160` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.000` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `0.92` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `-0.286` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `1` | Target (.target) | `head/head-scale-decr|incr` | `0.000` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.96` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.160` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.82` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.514` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.82` | Target (.target) | `head/head-angular-in|out` | `0.640` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `0.98` | Target (.target) | `chin/chin-height-decr|incr` | `-0.057` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.9` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.810` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.65` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.650` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.5` | Target (.target) | `forehead/forehead-trans-forward` | `0.150` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `1.06` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `0.109` | Escala da órbita e globo ocular |
| Espaçamento dos Olhos | `eye_spacing` | `1` | Target (.target) | `eyes/l-eye-trans-in|out + r-eye-trans-in|out` | `0.000` | Distância interpupilar |
| Inclinação dos Olhos | `eye_tilt` | `0.05` | Target (.target) | `eyes/l-eye-corner1-up|down + r-eye-corner1-up|down` | `0.050` | Inclinação geral dos olhos |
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
| Comprimento do Nariz | `nose_length` | `0.94` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.171` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.9` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.286` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `0.96` | Target (.target) | `nose/nose-hump-decr|incr` | `0.920` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `0.94` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `-0.200` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `0.88` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `-0.160` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.1` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.82` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.20` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.05` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `-38°` · Elevação `45°` · Intensidade `1.25` · Cor `#7DD3FC` · Ambiente `0.28`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-24T23:29:14.907Z",
  "fit_validation_summary": {
    "total_equipped": 11,
    "fit_ok_count": 11,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 1,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 11
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 43656,
    "total_asset_verts": 22855,
    "within_budget": false,
    "suggested_decimate_ratio": 0.21
  },
  "character": {
    "project_id": "proj_1798154142618",
    "name": "KITSUBE-999",
    "gender": "female",
    "gender_label_pt": "Mulher",
    "art_style": "eastern_anime",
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
    "skin_hex": "#D8A88A",
    "underwear_style": "none",
    "underwear_hex": "#2C2C30",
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
        "hex": "#000000"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#000000"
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
      "nid": 2810,
      "name": "Straight Bangs",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 848,
        "faceCount": 564,
        "triCount": 1128,
        "edgeCount": 1388,
        "bbox": {
          "min": [
            -0.887,
            5.234,
            -0.566
          ],
          "max": [
            0.887,
            7.945,
            1.485
          ],
          "size": [
            1.774,
            2.711,
            2.051
          ]
        },
        "medianEdgeLength": 0.2003,
        "maxEdgeLength": 0.823,
        "longEdgeRatioPct": 7.49,
        "maxToMedianRatio": 4.11,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "Cortu",
      "license": "CC0",
      "chosen_color_hex": "#000000",
      "multiplicative_tint_rgb": [
        0,
        0,
        0
      ],
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "64ad5941c9380d507a6cd7c8c8f42a348f36f116b1fc5ccebd4f72e5e279ccda",
        "obj": "947428e271fa06c74bf5cb635e7779a37ac7e38c00313235473429b34d744287",
        "mhmat": "ba267539c63fd7410e9c76a189391bb077daac6d27afadc256071839aa68aeb4",
        "diffuse": "a191c260f7e659560c2b03de410c4df636688575e5944c4b4b8fc336f39e47f7"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2810",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1740776942/straight_bangs.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/507042649/straight_bangs.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/957849198/straight_bangs.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/352592950/straight_bangs_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/53605600/straight_bangs.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/53605600/straight_bangs.thumb"
      }
    }
  },
  "makehuman_assets": [
    {
      "nid": 3459,
      "name": "Stylized Eyebrows A (espessa / reta toon — low-poly 3D)",
      "slot": "eyebrows",
      "slot_label_pt": "Sobrancelhas",
      "raw_category": "Eyebrows",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "WojackOWL",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.055,
            1.572,
            0.116
          ],
          "max": [
            0.056,
            1.59,
            0.148
          ],
          "size": [
            0.111,
            0.018,
            0.032
          ]
        },
        "fitted_median_edge_m": 0.0032,
        "fitted_max_edge_m": 0.0055,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 204,
        "faces": 200,
        "triangles": 400,
        "edges": 400,
        "bbox_obj_units": {
          "min": [
            -0.052,
            1.557,
            0.12
          ],
          "max": [
            0.053,
            1.571,
            0.145
          ],
          "size": [
            0.105,
            0.014,
            0.025
          ]
        },
        "median_edge_length": 0.0022,
        "max_edge_length": 0.0045,
        "long_edge_ratio_pct_over_2x_median": 1.5,
        "max_to_median_ratio": 2.08,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FFFFFF",
      "diffuse_avg_hex": "#808080",
      "diffuse_avg_rgb": [
        0.502,
        0.502,
        0.502
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        1.992,
        1.992,
        1.992
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f",
        "obj": "32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8",
        "mhmat": "f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff",
        "diffuse": null
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3459",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat",
        "diffuseUrl": "",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/288556434/Stylized_Eyebrows.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1887154726/Screenshot_20231115_103106.png"
      }
    },
    {
      "nid": 2803,
      "name": "Floppy Overknee Shoes",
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
            -0.236,
            -0.016,
            -0.049
          ],
          "max": [
            0.236,
            0.588,
            0.212
          ],
          "size": [
            0.472,
            0.604,
            0.262
          ]
        },
        "fitted_median_edge_m": 0.0184,
        "fitted_max_edge_m": 0.0595,
        "fitted_long_edge_pct": 9.34,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1586,
        "faces": 1564,
        "triangles": 3128,
        "edges": 3148,
        "bbox_obj_units": {
          "min": [
            -2.259,
            -8.326,
            -0.459
          ],
          "max": [
            2.259,
            -2.57,
            2.067
          ],
          "size": [
            4.519,
            5.756,
            2.525
          ]
        },
        "median_edge_length": 0.1555,
        "max_edge_length": 0.4841,
        "long_edge_ratio_pct_over_2x_median": 7.31,
        "max_to_median_ratio": 3.11,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#121212",
      "diffuse_avg_hex": "#221715",
      "diffuse_avg_rgb": [
        0.135,
        0.091,
        0.083
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.525,
        0.775,
        0.854
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Botas altas over-the-knee confeccionadas em couro preto legítimo com granulação sutil e acabamento semi-brilho PBR.",
        "baseColorHex": "#121212",
        "secondaryColorHex": "#080808",
        "accentColorHex": "#2C2C2C",
        "roughness": 0.45,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.25,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 16,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "couro preto",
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
        "prompt": "couro preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_2803_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "847421d4ba77173ccdda43474797d1c09a7123ae2b0cb482919e4b1c50287134",
        "obj": "be1359b7cad1750d509d79cb33d016ed1611ef3bdd16ca5a72e630f8a285a76c",
        "mhmat": "3e73704772d2f57a9ccd62a01e24aa3325a4e2b4fdb25f3da54ef5ca4e2a48f3",
        "diffuse": "97b69480fc4f9ac5b85e1983f93cfc1e293fbb5c8ba1f5c394ece0d561bf8399"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2803",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1852998971/floppy_overknee_shoe.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/189872066/floppy_overknee_shoe.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1282506656/floppy_overknee_shoe.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1251977354/floppy_overknee_shoe_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/99511405/floppy_overknee_shoe.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/99511405/floppy_overknee_shoe.thumb"
      }
    },
    {
      "nid": 95,
      "name": "MMA/Fighting gloves",
      "slot": "gloves",
      "slot_label_pt": "Luvas",
      "raw_category": "Gloves",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "learning",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.505,
            0.939,
            0.12
          ],
          "max": [
            0.505,
            1.075,
            0.286
          ],
          "size": [
            1.01,
            0.136,
            0.165
          ]
        },
        "fitted_median_edge_m": 0.0064,
        "fitted_max_edge_m": 0.0251,
        "fitted_long_edge_pct": 7.45,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2740,
        "faces": 2196,
        "triangles": 4392,
        "edges": 4934,
        "bbox_obj_units": {
          "min": [
            -4.946,
            9.921,
            1.251
          ],
          "max": [
            4.946,
            11.231,
            2.96
          ],
          "size": [
            9.893,
            1.31,
            1.71
          ]
        },
        "median_edge_length": 0.0532,
        "max_edge_length": 0.2473,
        "long_edge_ratio_pct_over_2x_median": 7.99,
        "max_to_median_ratio": 4.64,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#9C99E6",
      "diffuse_avg_rgb": [
        0.612,
        0.6,
        0.903
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.154,
        0.176,
        0.148
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "d9941430c0a6ce1029df1526606d66a5ff1e801975939e19808c2fd1c7eca38a",
        "obj": "ecd6c00a8989bf20723edc0e4d83d0246983ca7d995435bdfae42100f3cd6f89",
        "mhmat": "d01dea42b8e358288c902f8ad0feddd025902128b478a10a40357603a5cc17eb",
        "diffuse": "3fe00fbbd4c2937cafc40a74db67646c4d8f7f72ab95046b81ac2a4d4cfbce6d"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/95",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/749721997/mma_gloves.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/116217655/mma_gloves.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/1762190731/mma_gloves.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/810511779/tex2.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/1742366969/mma_gloves.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/424064483/preview.png"
      }
    },
    {
      "nid": 2810,
      "name": "Straight Bangs",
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
            -0.093,
            1.405,
            -0.059
          ],
          "max": [
            0.093,
            1.689,
            0.155
          ],
          "size": [
            0.185,
            0.284,
            0.214
          ]
        },
        "fitted_median_edge_m": 0.021,
        "fitted_max_edge_m": 0.0874,
        "fitted_long_edge_pct": 9.57,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 848,
        "faces": 564,
        "triangles": 1128,
        "edges": 1388,
        "bbox_obj_units": {
          "min": [
            -0.887,
            5.234,
            -0.566
          ],
          "max": [
            0.887,
            7.945,
            1.485
          ],
          "size": [
            1.774,
            2.711,
            2.051
          ]
        },
        "median_edge_length": 0.2003,
        "max_edge_length": 0.823,
        "long_edge_ratio_pct_over_2x_median": 7.49,
        "max_to_median_ratio": 4.11,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#000000",
      "diffuse_avg_hex": "#2F273B",
      "diffuse_avg_rgb": [
        0.186,
        0.152,
        0.231
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0,
        0,
        0
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "64ad5941c9380d507a6cd7c8c8f42a348f36f116b1fc5ccebd4f72e5e279ccda",
        "obj": "947428e271fa06c74bf5cb635e7779a37ac7e38c00313235473429b34d744287",
        "mhmat": "ba267539c63fd7410e9c76a189391bb077daac6d27afadc256071839aa68aeb4",
        "diffuse": "a191c260f7e659560c2b03de410c4df636688575e5944c4b4b8fc336f39e47f7"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2810",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/1740776942/straight_bangs.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/507042649/straight_bangs.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/957849198/straight_bangs.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/352592950/straight_bangs_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/53605600/straight_bangs.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4298/53605600/straight_bangs.thumb"
      }
    },
    {
      "nid": 2047,
      "name": "Heroine cowl 1",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Accessory",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "culturalibre",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.087,
            1.451,
            0.067
          ],
          "max": [
            0.088,
            1.713,
            0.154
          ],
          "size": [
            0.175,
            0.262,
            0.087
          ]
        },
        "fitted_median_edge_m": 0.0026,
        "fitted_max_edge_m": 0.0048,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 8107,
        "faces": 8106,
        "triangles": 16212,
        "edges": 16212,
        "bbox_obj_units": {
          "min": [
            -0.865,
            6.118,
            0.792
          ],
          "max": [
            0.878,
            8.573,
            1.647
          ],
          "size": [
            1.743,
            2.455,
            0.855
          ]
        },
        "median_edge_length": 0.0237,
        "max_edge_length": 0.0455,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.92,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#B91C1C",
      "diffuse_avg_hex": "#000000",
      "diffuse_avg_rgb": [
        0,
        0,
        0
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        4,
        2.745,
        2.745
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "metal",
        "summaryPt": "Material de metal vermelho cromado altamente polido e reflexivo para a tiara da heroína cowl, com acabamento escovado refinado e alto brilho especular.",
        "baseColorHex": "#B91C1C",
        "secondaryColorHex": "#7F1D1D",
        "accentColorHex": "#EF4444",
        "roughness": 0.18,
        "metalness": 0.95,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.8,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "brushed_metal",
        "patternScale": 16,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "metal vermelho cromado",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "normal",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "metal vermelho cromado"
      },
      "exported_texture_path": "textures/mh_assets/asset_2047_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "d611534996badf199ae9b3750c7ccfbd19dc14cc4a6656c42027bd497c43914e",
        "obj": "026fa0682eb1dd517b3b993627911c767e10d88844f2c7dd322543decaa9bd35",
        "mhmat": "672b4e5deffe23cdf55988e51a6dfd9ce24c70ef5862de0d9465f0b4d674828b",
        "diffuse": "c022bea17268b7d6111dd42a341fb7ce1e6fa9bf88242f332c2494c4ba0bb8dc"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2047",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1664824483/heroine_cowl_1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1387288906/heroine_cowl_1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1967009528/heroine_cowl_1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/69094448/black.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/980063949/heroine_cowl_1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/514532346/heroine cowl 1.png"
      }
    },
    {
      "nid": 3116,
      "name": "Jogging_Pants_2",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "joachip",
      "license": "CC0",
      "z_depth": 25,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.222,
            0.092,
            -0.09
          ],
          "max": [
            0.222,
            1.014,
            0.14
          ],
          "size": [
            0.444,
            0.921,
            0.231
          ]
        },
        "fitted_median_edge_m": 0.0229,
        "fitted_max_edge_m": 0.0587,
        "fitted_long_edge_pct": 4.06,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1764,
        "faces": 1724,
        "triangles": 3448,
        "edges": 3489,
        "bbox_obj_units": {
          "min": [
            -0.659,
            -0.328,
            -0.129
          ],
          "max": [
            0.659,
            0.175,
            0.351
          ],
          "size": [
            1.319,
            0.503,
            0.48
          ]
        },
        "median_edge_length": 0.0201,
        "max_edge_length": 0.0557,
        "long_edge_ratio_pct_over_2x_median": 2.49,
        "max_to_median_ratio": 2.77,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#121418",
      "diffuse_avg_hex": "#FFFFFF",
      "diffuse_avg_rgb": [
        1,
        1,
        1
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.071,
        0.078,
        0.094
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Calça esportiva em tecido ripstop preto resistente, apresentando padrão quadriculado de alta durabilidade e acabamento técnico fosco.",
        "baseColorHex": "#121418",
        "secondaryColorHex": "#1C2028",
        "accentColorHex": "#3A4250",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.15,
        "doubleSide": true,
        "weavePattern": "carbon_fiber",
        "patternScale": 18,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "tecido ripstop preto",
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
        "prompt": "tecido ripstop preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_3116_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "74cf4a7f402f923d8481a0ebd322f3c3b709f6f741ad4b17b504bdbea57dd171",
        "obj": "1b5530d340ff205390d87c80d26e40af58ae355118d899ec8105b23e25e049dd",
        "mhmat": "3b9f6aa85798179b2df8c05c20ede2e8969aa6b31a7b62867df041a56531a5bc",
        "diffuse": "8bd01f7aa106a8f787d9ce1a3db6e094c9d7e2e32f1966c8577905d170279a70"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3116",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/1152725483/Jogging_Pants_2.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/136058435/Jogging_Pants_2.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/1775546287/Jogging_Pants_2.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/351569933/Jogging_Pants_2_diffuse.jpg",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/936225888/Jogging_Pants_2.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/7237/1398331518/Jogging_Pants_2_preview_black.jpg"
      }
    },
    {
      "nid": 3376,
      "name": "Heroine mask 3",
      "slot": "hat",
      "slot_label_pt": "Chapéu / Capuz",
      "raw_category": "Hat/Helmet",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "culturalibre",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.069,
            1.522,
            0.088
          ],
          "max": [
            0.069,
            1.616,
            0.151
          ],
          "size": [
            0.137,
            0.095,
            0.063
          ]
        },
        "fitted_median_edge_m": 0.0055,
        "fitted_max_edge_m": 0.0173,
        "fitted_long_edge_pct": 3.84,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 780,
        "faces": 782,
        "triangles": 1564,
        "edges": 1564,
        "bbox_obj_units": {
          "min": [
            -0.647,
            6.341,
            0.856
          ],
          "max": [
            0.647,
            7.247,
            1.457
          ],
          "size": [
            1.294,
            0.907,
            0.601
          ]
        },
        "median_edge_length": 0.0439,
        "max_edge_length": 0.1388,
        "long_edge_ratio_pct_over_2x_median": 7.29,
        "max_to_median_ratio": 3.16,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#B91C1C",
      "diffuse_avg_hex": "#000000",
      "diffuse_avg_rgb": [
        0,
        0,
        0
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        4,
        2.745,
        2.745
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "metal",
        "summaryPt": "Máscara heroína em metal vermelho cromado com acabamento espelhado de alta reflexão e textura escovada sutil.",
        "baseColorHex": "#B91C1C",
        "secondaryColorHex": "#7F1D1D",
        "accentColorHex": "#FCA5A5",
        "roughness": 0.18,
        "metalness": 0.95,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.8,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "brushed_metal",
        "patternScale": 16,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "metal vermelho cromado",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "normal",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "metal vermelho cromado"
      },
      "exported_texture_path": "textures/mh_assets/asset_3376_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "8d1c6f8556dcb9a44b06836f8713a9325a644362de6d6af170d90a7749478e54",
        "obj": "348c39f353497a78a6cfbbabd34f93e302a6dfb73a8d7ea4137e5e7fb6b58c49",
        "mhmat": "d33da1f34450ec48457aaa7a5ab766d19b5059b3b90794129a6da791c5b36936",
        "diffuse": "72ac5e9f328060fae3ae3a02811d6243f18d25a265242e8a752fac6d22d2e7d4"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3376",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/880267213/heroine_mask_3.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1299688356/heroine_mask_3.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1391565054/heroine_mask_3.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1453049350/heroine_mask_3.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1392360751/heroine_mask_3.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/2069154784/heroine mask 3 image.png"
      }
    },
    {
      "nid": 245,
      "name": "\"Assassins Creed Jacket\"",
      "slot": "outerwear",
      "slot_label_pt": "Casaco / Jaqueta",
      "raw_category": "Gown/Robe",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "o4saken",
      "license": "CC0",
      "z_depth": 61,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.474,
            0.507,
            -0.163
          ],
          "max": [
            0.474,
            1.7,
            0.21
          ],
          "size": [
            0.948,
            1.193,
            0.373
          ]
        },
        "fitted_median_edge_m": 0.0204,
        "fitted_max_edge_m": 0.1047,
        "fitted_long_edge_pct": 9.18,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 4134,
        "faces": 4034,
        "triangles": 8068,
        "edges": 8171,
        "bbox_obj_units": {
          "min": [
            -5.256,
            -1.998,
            -1.715
          ],
          "max": [
            5.256,
            9.493,
            2.507
          ],
          "size": [
            10.513,
            11.491,
            4.222
          ]
        },
        "median_edge_length": 0.1826,
        "max_edge_length": 0.8625,
        "long_edge_ratio_pct_over_2x_median": 10.73,
        "max_to_median_ratio": 4.72,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#000000",
      "diffuse_avg_hex": "#BCADAA",
      "diffuse_avg_rgb": [
        0.736,
        0.679,
        0.668
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0,
        0,
        0
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "e4315246bf5e33d11caac82d4dd1a5bf92c7612d302123383631ab29080a061f",
        "obj": "d770e92a7399eb0558bd2a12f55d9e0de138c09bc0df30f70f4a001fe8115a85",
        "mhmat": "c11186031b1c45d20087223ed555e40228309f426b51100f972055a09511fa4b",
        "diffuse": "ddfd241604facac7bb7b7ff2796e14b02fdc3c9bc5876831a6f22fd325c2ffd4"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/245",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/93269067/assassins.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/527306783/assassins.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/1108385487/assassins.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/1775695816/JACKETDIFUSE.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/403272682/ASSASSINRENDER.png",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/726/403272682/ASSASSINRENDER.png"
      }
    },
    {
      "nid": 2112,
      "name": "Hero belt 1",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Accessory",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "culturalibre",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.146,
            0.959,
            -0.052
          ],
          "max": [
            0.146,
            1.067,
            0.14
          ],
          "size": [
            0.293,
            0.109,
            0.192
          ]
        },
        "fitted_median_edge_m": 0.0191,
        "fitted_max_edge_m": 0.0415,
        "fitted_long_edge_pct": 0.3,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 556,
        "faces": 556,
        "triangles": 1112,
        "edges": 1112,
        "bbox_obj_units": {
          "min": [
            -1.619,
            1.948,
            -0.682
          ],
          "max": [
            1.621,
            2.994,
            1.538
          ],
          "size": [
            3.239,
            1.046,
            2.22
          ]
        },
        "median_edge_length": 0.1663,
        "max_edge_length": 0.3068,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.84,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#121212",
      "diffuse_avg_hex": "#B40D0D",
      "diffuse_avg_rgb": [
        0.706,
        0.051,
        0.051
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.1,
        1.387,
        1.387
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Cinto de utilidades estilo herói em couro preto texturizado com acabamento PBR semibrilhante e grão refinado.",
        "baseColorHex": "#121212",
        "secondaryColorHex": "#0A0A0A",
        "accentColorHex": "#262626",
        "roughness": 0.45,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.25,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 16,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "couro preto",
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
        "prompt": "couro preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_2112_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "dd1ae79703d93084ca97d38615f3d01e4938c4fcc794619f35a7a7ac8834435a",
        "obj": "55c59b1dbe18d8a881bf8f4809313cf3efa0d660cefa90d20fbe262c7ffc1b3f",
        "mhmat": "2f25e12c11bd1ccd6f0ed16a13432e23dd4a449a6e9c90541d5385018e341e8c",
        "diffuse": "86df8f431cace4a2038bb7af2f9702d4f636161d36f02f4194a2b840f31a8579"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2112",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1335826916/hero_belt_1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/959946675/hero_belt_1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/690538742/hero_belt_1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/44049462/red.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/485910167/hero_belt_1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/754209636/hero belt 1.png"
      }
    },
    {
      "nid": 3148,
      "name": "Jade_Mask",
      "slot": "facial_hair",
      "slot_label_pt": "Barba / Bigode",
      "raw_category": "Facialhair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "JALdMIC",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.069,
            1.463,
            0.07
          ],
          "max": [
            0.069,
            1.563,
            0.165
          ],
          "size": [
            0.139,
            0.099,
            0.095
          ]
        },
        "fitted_median_edge_m": 0.0052,
        "fitted_max_edge_m": 0.0182,
        "fitted_long_edge_pct": 7.74,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 680,
        "faces": 646,
        "triangles": 1292,
        "edges": 1325,
        "bbox_obj_units": {
          "min": [
            -0.668,
            14.358,
            0.715
          ],
          "max": [
            0.668,
            15.331,
            1.607
          ],
          "size": [
            1.336,
            0.974,
            0.891
          ]
        },
        "median_edge_length": 0.0443,
        "max_edge_length": 0.169,
        "long_edge_ratio_pct_over_2x_median": 9.13,
        "max_to_median_ratio": 3.81,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "BBox fora do espaço do corpo (X:[-0.7,0.7] Y:[14.4,15.3] Z:[0.7,1.6])"
        ]
      },
      "chosen_color_hex": "#B91C1C",
      "diffuse_avg_hex": "#4C9121",
      "diffuse_avg_rgb": [
        0.298,
        0.569,
        0.13
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        2.438,
        0.193,
        0.846
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "metal",
        "summaryPt": "Máscara facial estilo Jade com acabamento em metal vermelho cromado polido e reflexivo.",
        "baseColorHex": "#B91C1C",
        "secondaryColorHex": "#5A0E0E",
        "accentColorHex": "#FF4D4D",
        "roughness": 0.18,
        "metalness": 0.95,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.8,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "brushed_metal",
        "patternScale": 12,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "No emblem art required for this pure metallic material asset.",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "normal",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "metal vermelho cromado"
      },
      "exported_texture_path": "textures/mh_assets/asset_3148_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "36fa007dddcd90007c39042094872a635c59c68484d8dc2221e45f3f73be21c2",
        "obj": "8ffa1cd951a340b0c935342ab82d2f76ebbed0a7654e7cd700b8713cdcda2200",
        "mhmat": "2302fa7d36053617e18ade459483415c2ee6704db6d1e5f0a14267742f9816dd",
        "diffuse": "ed52f2ffe5c30a61bda202e2e4c75008494db3909efbe6b91f6ae1b8f67dcdc4"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3148",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/1332108043/jade_mask.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/1937304275/jade_mask.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/1420196080/jade_mask.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/2070417876/jade_mask.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/238824278/jade_mask.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6992/944704246/jade_maskpreview.png"
      }
    },
    {
      "nid": 975,
      "name": "tube top funky colors",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "skalldyrssuppe",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.148,
            1.043,
            -0.058
          ],
          "max": [
            0.148,
            1.315,
            0.165
          ],
          "size": [
            0.296,
            0.271,
            0.223
          ]
        },
        "fitted_median_edge_m": 0.0176,
        "fitted_max_edge_m": 0.0353,
        "fitted_long_edge_pct": 0.05,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1456,
        "faces": 1456,
        "triangles": 2912,
        "edges": 2912,
        "bbox_obj_units": {
          "min": [
            -1.237,
            0.043,
            -0.691
          ],
          "max": [
            1.237,
            2.054,
            1.245
          ],
          "size": [
            2.474,
            2.011,
            1.936
          ]
        },
        "median_edge_length": 0.131,
        "max_edge_length": 0.2503,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.91,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#121212",
      "diffuse_avg_hex": "#656476",
      "diffuse_avg_rgb": [
        0.394,
        0.392,
        0.463
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.179,
        0.18,
        0.153
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Tecido ripstop preto técnico e resistente com trama quadriculada característica, ideal para vestuário utilitário.",
        "baseColorHex": "#121212",
        "secondaryColorHex": "#1F1F1F",
        "accentColorHex": "#333333",
        "roughness": 0.85,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "carbon_fiber",
        "patternScale": 24,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "tecido ripstop preto",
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
        "prompt": "tecido ripstop preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_975_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "99f193451b32a6640b8114439fa6051a7e36832068d933f87156b215ea030a93",
        "obj": "d1e8a972011ce8f26a5897be48556f7affeb896fe5875b2658b0820db7701656",
        "mhmat": "ed5f6a50742abee855d457f7616f6b88f564180743860e8d1ddfffeb02112264",
        "diffuse": "aa964af2a43c0b9986978e601c23b4ec66f52601148ea75a6247e20e245e5dca"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/975",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/266469820/tube_top.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/1219621249/tube_top.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/921795094/tube_top.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/1115445722/tube_top_diff.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/1000518669/tube_top.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2587/605935561/tube.png"
      }
    }
  ],
  "project_accessories": [],
  "morphology_studio": {
    "gender": "female",
    "height_m": 1.68,
    "head_scale": 1,
    "neck_length": 1,
    "neck_thickness": 0.92,
    "shoulder_width": 0.94,
    "chest_volume": 0.7,
    "bust_volume": 0.52,
    "waist_width": 0.74,
    "hip_width": 0.82,
    "glute_volume": 1.05,
    "arm_length": 1.02,
    "arm_thickness": 0.94,
    "leg_length": 1.04,
    "leg_thickness": 1.02,
    "hand_scale": 0.96,
    "foot_scale": 0.96,
    "muscle_definition": 0.58,
    "body_fat": 0.04,
    "posture_slouch": 0.1,
    "face_width": 0.96,
    "jaw_width": 0.82,
    "jaw_sharpness": 0.82,
    "chin_length": 0.98,
    "cheekbone_prominence": 0.9,
    "cheek_hollow": 0.65,
    "brow_ridge": 0.5,
    "eye_size": 1.06,
    "eye_spacing": 1,
    "eye_tilt": 0.05,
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
    "nose_length": 0.94,
    "nose_width": 0.9,
    "nose_bridge": 0.96,
    "mouth_width": 0.94,
    "lip_fullness": 0.88,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#D8A88A",
    "hair_hex": "#1E1A1A",
    "hair_accent_hex": "#7A2E38",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 1,
    "eye_left_hex": "#000000",
    "eye_right_hex": "#000000",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "grey_steel_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#2C2C30",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0,
    "eyeliner_intensity": 0.85,
    "noir_ink_crevice": 0.82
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
      "studio_value": 1.68,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.404 (168 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.58,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.580"
    },
    {
      "studio_key": "body_fat",
      "studio_value": 0.04,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.230"
    },
    {
      "studio_key": "bust_volume",
      "studio_value": 0.52,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.520"
    },
    {
      "studio_key": "leg_length",
      "studio_value": 1.04,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-proportions/BodyProportions + legs/legs-scale-vert",
      "mpfb_value": "0.544 (delta 0.14)"
    },
    {
      "studio_key": "shoulder_width",
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "-0.214"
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
      "studio_value": 0.82,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.643"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "0.111"
    },
    {
      "studio_key": "arm_length",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-length + lowerarm-length",
      "mpfb_value": "0.080"
    },
    {
      "studio_key": "arm_thickness",
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.200"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "0.044"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "-0.160"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "-0.160"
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
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "-0.286"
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
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-horiz-decr|incr",
      "mpfb_value": "-0.160"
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
      "studio_value": 0.82,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.640"
    },
    {
      "studio_key": "chin_length",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-height-decr|incr",
      "mpfb_value": "-0.057"
    },
    {
      "studio_key": "cheekbone_prominence",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.810"
    },
    {
      "studio_key": "cheek_hollow",
      "studio_value": 0.65,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-inner-decr + r-cheek-inner-decr",
      "mpfb_value": "-0.650"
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
      "studio_value": 1.06,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "0.109"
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
      "studio_value": 0.05,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner1-up|down + r-eye-corner1-up|down",
      "mpfb_value": "0.050"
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
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.171"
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
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "0.920"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "-0.200"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 0.88,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "-0.160"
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
      "studio_value": 0.1,
      "status": "studio_only",
      "mpfb_parameter": "— (sem target MPFB2)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "noir_ink_crevice",
      "studio_value": 0.82,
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
      "studio_value": 0.85,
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
    "smile": 0.05,
    "frown_anger": 0.2,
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
    "viewport_brightness": 1.7,
    "sculpt_deltas": {}
  },
  "scene_light": {
    "azimuthDeg": -38,
    "elevationDeg": 45,
    "intensity": 1.25,
    "color": "#7DD3FC",
    "ambientIntensity": 0.28,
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em kitsube_999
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
