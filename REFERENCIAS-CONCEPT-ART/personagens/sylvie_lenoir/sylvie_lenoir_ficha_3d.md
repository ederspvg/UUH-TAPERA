# Ficha Técnica Verificável — SYLVIE-LENOIR

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 6/6 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `6× hm08` · Malhas-fonte suspeitas: `2`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | SYLVIE-LENOIR |
| **Código do Projeto** | `proj_1798137964836` |
| **Gênero do Modelo** | **Mulher** (`female`) · MPFB2 `Gender = 0.00` |
| **Altura Total** | 1.80 m (180 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `realistic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#6C3419` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#222222` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-24T22:54:45.521Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#03FC13` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#03FC13` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Hairstyle Curly (alpha 7 adaptation)
- **Código (MakeHuman NID):** `480`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 12.4% das arestas > 2× a mediana (malha irregular)
- **Autor:** punkduck
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `6068` vértices · `5652` faces · `11304` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.62, 1.61] (Δ3.23) · Y:[3.78, 8.18] (Δ4.40) · Z:[-1.28, 1.54] (Δ2.82)
  - **Arestas (`.obj`):** mediana `0.1429` · máxima `0.648` (`4.53×` mediana) · **`12.45%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#E0E0E0` (Tint Multiplicativo)
- **Média do Difuso Original:** `#0F0F0F` · RGB `[0.059, 0.059, 0.059]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[4, 4, 4]` → `Color(4.000, 4.000, 4.000, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/480
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/508650366/curly.mhclo · SHA-256: `76f4c7e13dcf79328e6212dadb415006a94c1e2e77c1f573e991e36e8216ecb7`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/985234755/curly.obj · SHA-256: `b1d2ba744f259b27aa1b55cd73e5982420357d1be29443a86823bc369a97a996`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/165773261/curly.mhmat · SHA-256: `ee4b10b1c60731073e5d4f185183ae5564e9b726d6186d4602205550c34c06bc`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1257785492/curly.png · SHA-256: `4274e9148fc88a95f42bc702ab9ce6020be4b069a1ce6ef938cfb6be3b433db9`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Blusa / Camisa | Asymmetric Tunic and Sash | `409` | `hm08` | **Encaixe OK ✓** | regular | DredNicolson | CC-BY | `4256` | `#7BB290` | `[0.603, 0.873, 0.706]` |
| Sobrancelhas | Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC-BY | `400` | `#2C1D11` | `[0.344, 0.227, 0.133]` |
| Calçado / Botas | Male boots | `2548` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC0 | `30768` | `#8B5A2B` | `[2.298, 2.126, 2.336]` |
| Calça / Saia | Riding Breeches | `1565` | `hm08` | **Encaixe OK ✓** | regular | punkduck | CC-BY | `3994` | `#FF6600` | `[4, 2.423, 0]` |
| Acessório | CL spiral bracelets | `3022` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | culturalibre | CC-BY | `4096` | `#C0C0C0` | `[2.637, 2.896, 4]` |
| Cabelo / Penteado | Hairstyle Curly (alpha 7 adaptation) | `480` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | punkduck | CC-BY | `11304` | `#E0E0E0` | `[4, 4, 4]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Blusa / Camisa — Asymmetric Tunic and Sash (`NID: 409`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.41×0.70×0.31 m` · aresta med `2.14 cm` · máx `5.79 cm` · `>2×med: 3.71%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** DredNicolson · **Licença:** CC-BY · **z_depth:** `52`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2223` vértices · `2128` faces · `4256` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.69, 2.11] (Δ3.80) · Y:[-0.93, 5.38] (Δ6.31) · Z:[-1.08, 1.69] (Δ2.76)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1716` · máxima `0.4925` (`2.87×` mediana) · **`4.18%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#7BB290` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.82` · Metálico `0.00` · Emblema `DRAGON FIRE` (all_over) · PNG gerado: `textures/mh_assets/asset_409_albedo.png`
- **Média do Difuso Original:** `#CCCCCC` · RGB `[0.8, 0.8, 0.8]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.603, 0.873, 0.706]` → Godot: `Color(0.603, 0.873, 0.706, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/409
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1652/1207698672/asymmetric_tunic_and_sash.mhclo
  - **SHA-256 (`.mhclo`):** `30c04197c19f6fb7915de0a49ad980ed5208b3e58c498ed04248ad21306d668c`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1652/784726167/asymmetric_tunic_and_sash.obj
  - **SHA-256 (`.obj`):** `3ec22a4c4c13e14d2740b1da932da1e0d899fdabdf204086b23b411569c345d0`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1652/393418548/asymmetric_tunic_and_sash.mhmat
  - **SHA-256 (`.mhmat`):** `cc1cb4cfbd21f585c4641b18094ad5546bd0edd17352a48cc87ec419a72fdf2f`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1652/2020433672/Asymmetric_Tunic_and_Sash_diff.jpg
  - **SHA-256 (difuso):** `81c26578ca67f5933d37e071d2540c858c2c673ff11e846a109ef3324df531fc`

#### Sobrancelhas — Stylized Eyebrows A (espessa / reta toon — low-poly 3D) (`NID: 3459`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.12×0.02×0.03 m` · aresta med `0.34 cm` · máx `0.59 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `204` vértices · `200` faces · `400` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.10) · Y:[1.56, 1.57] (Δ0.01) · Z:[0.12, 0.14] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0022` · máxima `0.0045` (`2.08×` mediana) · **`1.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#2C1D11` (Tint Multiplicativo)
- **Material / Textura IA:** `hair` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_3459_albedo.png`
- **Média do Difuso Original:** `#808080` · RGB `[0.502, 0.502, 0.502]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.344, 0.227, 0.133]` → Godot: `Color(0.344, 0.227, 0.133, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3459
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo
  - **SHA-256 (`.mhclo`):** `554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj
  - **SHA-256 (`.obj`):** `32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat
  - **SHA-256 (`.mhmat`):** `f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Calçado / Botas — Male boots (`NID: 2548`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.52×0.41×0.29 m` · aresta med `0.81 cm` · máx `4.27 cm` · `>2×med: 6.68%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC0 · **z_depth:** `70`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `15308` vértices · `15384` faces · `30768` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.61, 2.61] (Δ5.22) · Y:[-8.29, -4.25] (Δ4.03) · Z:[-0.81, 2.37] (Δ3.18)
  - **Comprimento de Arestas (`.obj`):** mediana `0.069` · máxima `0.3733` (`5.41×` mediana) · **`9.91%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#8B5A2B` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.65` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_2548_albedo.png`
- **Média do Difuso Original:** `#3C2A12` · RGB `[0.237, 0.166, 0.072]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[2.298, 2.126, 2.336]` → Godot: `Color(2.298, 2.126, 2.336, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2548
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/408543495/male_boots.mhclo
  - **SHA-256 (`.mhclo`):** `a22e7c3725a69ef5fc1267cad8622082e445b7d194d4cd0b253be6bc809d925f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/680624921/male_boots.obj
  - **SHA-256 (`.obj`):** `6901f0cef7c0ae8eeeaf476b1a77e2b93fa3fe66d111627911cc914c3633711a`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1022006880/male_boots.mhmat
  - **SHA-256 (`.mhmat`):** `5190e2e5aeb3ec3ac2139f13279f02eeda8d20fcd294d616b67ccb16b9eeff26`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/527320341/boot.png
  - **SHA-256 (difuso):** `43846dcf912b3f72bfff3e26aec04013f4bfcfb4238f5187f46358c262849116`

#### Calça / Saia — Riding Breeches (`NID: 1565`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.47×0.98×0.25 m` · aresta med `2.30 cm` · máx `6.21 cm` · `>2×med: 4.66%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** punkduck · **Licença:** CC-BY · **z_depth:** `40`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2096` vértices · `1997` faces · `3994` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.17, 2.17] (Δ4.33) · Y:[-7.25, 1.39] (Δ8.63) · Z:[-0.94, 1.51] (Δ2.45)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1945` · máxima `0.4891` (`2.51×` mediana) · **`2.59%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FF6600` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.82` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_1565_albedo.png`
- **Média do Difuso Original:** `#2B2A27` · RGB `[0.168, 0.165, 0.154]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[4, 2.423, 0]` → Godot: `Color(4.000, 2.423, 0.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1565
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/657296911/riding_breeches.mhclo
  - **SHA-256 (`.mhclo`):** `47ee5d48310e9cf214234877e3ceb0f0fc8a2b3dae147e5358e5f61c695893d6`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1014308334/riding_breeches.obj
  - **SHA-256 (`.obj`):** `94b1d9469232daea0f5bfab4f19554108f0d0ed7cb214f1c78f57d0838c1ed1b`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/891438985/riding_breeches.mhmat
  - **SHA-256 (`.mhmat`):** `302f109fa6ff258be4837156f4aab06af1911f67b90b28b2269c20e11aa56ab3`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/2118755857/riding_breeches.png
  - **SHA-256 (difuso):** `461d47596febd55db71c1836c332dc1addd4f225511e6d3258288bbdd7f603ee`

#### Acessório — CL spiral bracelets (`NID: 3022`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.98×0.11×0.09 m` · aresta med `0.67 cm` · máx `0.99 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0.05%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 27.8% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `2052` vértices · `2048` faces · `4096` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.47, 4.47] (Δ8.94) · Y:[1.45, 2.44] (Δ0.99) · Z:[0.81, 1.67] (Δ0.85)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0368` · máxima `0.0902` (`2.45×` mediana) · **`27.83%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#C0C0C0` (Tint Multiplicativo)
- **Material / Textura IA:** `metal` · Rugosidade `0.22` · Metálico `0.95` · PNG gerado: `textures/mh_assets/asset_3022_albedo.png`
- **Média do Difuso Original:** `#494218` · RGB `[0.285, 0.26, 0.094]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[2.637, 2.896, 4]` → Godot: `Color(2.637, 2.896, 4.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3022
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1443826006/cl_spiral_bracelets.mhclo
  - **SHA-256 (`.mhclo`):** `e57491a3d313816f5c07bc1d442cc0f887244d5c928b9487326190bb2b517534`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/111005278/cl_spiral_bracelets.obj
  - **SHA-256 (`.obj`):** `129fde26e7688138ac58d1713c575b8f8abe51925e10bca5fa99c9e9a60e8907`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1080059915/cl_spiral_bracelets.mhmat
  - **SHA-256 (`.mhmat`):** `a0abbea739a2d81ac59e5bb99b919bf3ba3b6e5ab2c61c4afdbe5dcb65c28064`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/874170712/bracelet.png
  - **SHA-256 (difuso):** `4ce0633b2e3eddc365853e3037e4e12804558396257415adbf1cc12fa76643f1`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`54.818 tris`** (`27.951` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+44.818 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Asymmetric Tunic and Sash | `409` | 2223 | 2128 | **4256** | 42.6% | `ratio = 0.17` (→ ~724 tris) |
| Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | 204 | 200 | **400** | 4.0% | Manter `1.00` (sem decimate) |
| Male boots | `2548` | 15308 | 15384 | **30768** | 307.7% | `ratio = 0.17` (→ ~5231 tris) |
| Riding Breeches | `1565` | 2096 | 1997 | **3994** | 39.9% | `ratio = 0.17` (→ ~679 tris) |
| CL spiral bracelets | `3022` | 2052 | 2048 | **4096** | 41.0% | `ratio = 0.17` (→ ~696 tris) |
| Hairstyle Curly (alpha 7 adaptation) | `480` | 6068 | 5652 | **11304** | 113.0% | `ratio = 0.17` (→ ~1922 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

_Nenhum acessório extra cadastrado neste projeto._

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `female` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `0.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.8` | Macro Slider | `macrodetails-height/Height` | `0.614 (180 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.48` | Macro Slider | `macrodetails-universal/Muscle` | `0.480` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.16` | Macro Slider | `macrodetails-universal/Weight` | `0.320` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.65` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.650` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.06` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.566 (delta 0.21)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `0.92` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `-0.286` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `0.7` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `-1.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.72` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.800` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.95` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.179` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.82` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.514` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.02` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.080` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.9` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.333` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `0.92` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `-0.267` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `0.95` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `-0.200` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `0.96` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `-0.160` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1.05` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.143` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `0.92` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `-0.286` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `0.99` | Target (.target) | `head/head-scale-decr|incr` | `-0.045` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.96` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.160` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.84` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.457` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.8` | Target (.target) | `head/head-angular-in|out` | `0.600` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `0.95` | Target (.target) | `chin/chin-height-decr|incr` | `-0.143` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.85` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.720` | Proeminência zigomática |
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
| Comprimento do Nariz | `nose_length` | `0.98` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.057` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `1.08` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `0.167` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `0.95` | Target (.target) | `nose/nose-hump-decr|incr` | `0.900` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1.04` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.114` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `1.25` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `0.556` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `0.98` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `-0.057` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.2` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.8` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.7` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.10` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.35` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `-52°` · Elevação `58°` · Intensidade `1.35` · Cor `#FFB86B` · Ambiente `0.24`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-24T22:54:45.521Z",
  "fit_validation_summary": {
    "total_equipped": 6,
    "fit_ok_count": 6,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 2,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 6
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 54818,
    "total_asset_verts": 27951,
    "within_budget": false,
    "suggested_decimate_ratio": 0.17
  },
  "character": {
    "project_id": "proj_1798137964836",
    "name": "SYLVIE-LENOIR",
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
    "skin_hex": "#6C3419",
    "underwear_style": "none",
    "underwear_hex": "#222222",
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
        "hex": "#03FC13"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#03FC13"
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
      "nid": 480,
      "name": "Hairstyle Curly (alpha 7 adaptation)",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 6068,
        "faceCount": 5652,
        "triCount": 11304,
        "edgeCount": 11720,
        "bbox": {
          "min": [
            -1.619,
            3.777,
            -1.281
          ],
          "max": [
            1.612,
            8.175,
            1.541
          ],
          "size": [
            3.231,
            4.398,
            2.821
          ]
        },
        "medianEdgeLength": 0.1429,
        "maxEdgeLength": 0.648,
        "longEdgeRatioPct": 12.45,
        "maxToMedianRatio": 4.53,
        "isSuspiciousSourceMesh": true,
        "suspiciousReasons": [
          "12.4% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "author": "punkduck",
      "license": "CC-BY",
      "chosen_color_hex": "#E0E0E0",
      "multiplicative_tint_rgb": [
        4,
        4,
        4
      ],
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo cacheado longo com acabamento prateado brilhante e reflexos brancos intensos.",
        "baseColorHex": "#E0E0E0",
        "secondaryColorHex": "#9E9E9E",
        "accentColorHex": "#FFFFFF",
        "roughness": 0.35,
        "metalness": 0.1,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.5,
        "sheen": 0.8,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "prateado com reflexos brancos",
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
        "prompt": "prateado com reflexos brancos"
      },
      "exported_texture_path": "textures/mh_assets/asset_480_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "76f4c7e13dcf79328e6212dadb415006a94c1e2e77c1f573e991e36e8216ecb7",
        "obj": "b1d2ba744f259b27aa1b55cd73e5982420357d1be29443a86823bc369a97a996",
        "mhmat": "ee4b10b1c60731073e5d4f185183ae5564e9b726d6186d4602205550c34c06bc",
        "diffuse": "4274e9148fc88a95f42bc702ab9ce6020be4b069a1ce6ef938cfb6be3b433db9"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/480",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/508650366/curly.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/985234755/curly.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/165773261/curly.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1257785492/curly.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/265694099/curly.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1927162203/curly_example.jpg"
      }
    }
  },
  "makehuman_assets": [
    {
      "nid": 409,
      "name": "Asymmetric Tunic and Sash",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "DredNicolson",
      "license": "CC-BY",
      "z_depth": 52,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.18,
            0.825,
            -0.115
          ],
          "max": [
            0.229,
            1.524,
            0.196
          ],
          "size": [
            0.409,
            0.7,
            0.311
          ]
        },
        "fitted_median_edge_m": 0.0214,
        "fitted_max_edge_m": 0.0579,
        "fitted_long_edge_pct": 3.71,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2223,
        "faces": 2128,
        "triangles": 4256,
        "edges": 4353,
        "bbox_obj_units": {
          "min": [
            -1.692,
            -0.929,
            -1.078
          ],
          "max": [
            2.112,
            5.385,
            1.685
          ],
          "size": [
            3.804,
            6.314,
            2.764
          ]
        },
        "median_edge_length": 0.1716,
        "max_edge_length": 0.4925,
        "long_edge_ratio_pct_over_2x_median": 4.18,
        "max_to_median_ratio": 2.87,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#7BB290",
      "diffuse_avg_hex": "#CCCCCC",
      "diffuse_avg_rgb": [
        0.8,
        0.8,
        0.8
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.603,
        0.873,
        0.706
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Túnica feminina assimétrica em tecido de algodão verde claro com estampa all_over de dragão vermelho alado cuspindo fogo em estilo streetwear cyberpunk.",
        "baseColorHex": "#7BB290",
        "secondaryColorHex": "#4A7A5D",
        "accentColorHex": "#D9381E",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.35,
        "doubleSide": true,
        "weavePattern": "cotton_weave",
        "patternScale": 16,
        "wearAmount": 0.15,
        "hasCustomEmblem": true,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "An aggressive, detailed streetwear cyberpunk graphic featuring a fierce winged red dragon breathing neon-tinted fire, integrated with sharp glitch lines and urban motifs repeating all over the asymmetric tunic.",
        "emblemTitle": "DRAGON FIRE",
        "emblemSubtitle": "CYBERNETIC",
        "emblemPlacement": "all_over",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0.1,
        "emblemSvgMarkup": "<defs>\n    <!-- Gradients -->\n    <linearGradient id=\"dragonRed\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#FF2A2A\"/>\n      <stop offset=\"50%\" stop-color=\"#D9381E\"/>\n      <stop offset=\"100%\" stop-color=\"#690B0B\"/>\n    </linearGradient>\n    <linearGradient id=\"fireGrad\" x1=\"0%\" y1=\"100%\" x2=\"0%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#090B10\"/>\n      <stop offset=\"30%\" stop-color=\"#FF4500\"/>\n      <stop offset=\"70%\" stop-color=\"#FFDD00\"/>\n      <stop offset=\"100%\" stop-color=\"#00FFFF\"/>\n    </linearGradient>\n    <linearGradient id=\"darkMetal\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#161B22\"/>\n      <stop offset=\"100%\" stop-color=\"#090B10\"/>\n    </linearGradient>\n    <linearGradient id=\"cyanNeon\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#00FFFF\"/>\n      <stop offset=\"100%\" stop-color=\"#008080\"/>\n    </linearGradient>\n    <linearGradient id=\"magentaGlitch\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#FF00FF\"/>\n      <stop offset=\"100%\" stop-color=\"#800080\"/>\n    </linearGradient>\n\n    <!-- Hazard Striping Pattern -->\n    <pattern id=\"hazard\" width=\"20\" height=\"20\" patternTransform=\"rotate(45 0 0)\" patternUnits=\"userSpaceOnUse\">\n      <rect x=\"0\" y=\"0\" width=\"10\" height=\"20\" fill=\"#D9381E\"/>\n      <rect x=\"10\" y=\"0\" width=\"10\" height=\"20\" fill=\"#090B10\"/>\n    </pattern>\n\n    <!-- Halftone Screen Pattern -->\n    <pattern id=\"dotScreen\" width=\"6\" height=\"6\" patternUnits=\"userSpaceOnUse\">\n      <circle cx=\"3\" cy=\"3\" r=\"1.2\" fill=\"#090B10\" opacity=\"0.3\"/>\n    </pattern>\n\n    <!-- Glow Filter -->\n    <filter id=\"neonGlow\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n      <feGaussianBlur stdDeviation=\"4\" result=\"blur\"/>\n      <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\"/>\n    </filter>\n  </defs>\n\n  <!-- BACKGROUND FRAME / BRUTALIST GEOMETRY -->\n  <g id=\"frame-geometry\">\n    <!-- Hazard Banner Base -->\n    <polygon points=\"56,36 456,36 476,76 36,76\" fill=\"url(#hazard)\" stroke=\"#090B10\" stroke-width=\"4\"/>\n    <rect x=\"56\" y=\"76\" width=\"400\" height=\"380\" fill=\"#090B10\" opacity=\"0.85\" stroke=\"#4A7A5D\" stroke-width=\"3\"/>\n    \n    <!-- Halftone Texture Overlay inside frame -->\n    <rect x=\"56\" y=\"76\" width=\"400\" height=\"380\" fill=\"url(#dotScreen)\"/>\n\n    <!-- Tech Corners -->\n    <path d=\"M40 20 L80 20 L80 32 L52 32 L52 60 L40 60 Z\" fill=\"#D9381E\"/>\n    <path d=\"M472 20 L432 20 L432 32 L460 32 L460 60 L472 60 Z\" fill=\"#D9381E\"/>\n    <path d=\"M40 472 L80 472 L80 460 L52 460 L52 432 L40 432 Z\" fill=\"#090B10\"/>\n    <path d=\"M472 472 L432 472 L432 460 L460 460 L460 432 L472 432 Z\" fill=\"#090B10\"/>\n    \n    <!-- Crosshair Accents -->\n    <circle cx=\"56\" cy=\"256\" r=\"6\" fill=\"none\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    <line x1=\"50\" y1=\"256\" x2=\"62\" y2=\"256\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    <line x1=\"56\" y1=\"250\" x2=\"56\" y2=\"262\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    \n    <circle cx=\"456\" cy=\"256\" r=\"6\" fill=\"none\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    <line x1=\"450\" y1=\"256\" x2=\"462\" y2=\"256\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    <line x1=\"456\" y1=\"250\" x2=\"456\" y2=\"262\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n  </g>\n\n  <!-- GLITCH OFFSET SHADOWS (BACK LAYER) -->\n  <g id=\"glitch-offset\" transform=\"translate(4, -4)\" opacity=\"0.7\">\n    <path d=\"M256,110 L340,160 L380,240 L310,290 L340,360 L256,320 L172,360 L202,290 L132,240 L172,160 Z\" fill=\"#FF00FF\"/>\n  </g>\n  <g id=\"glitch-offset-2\" transform=\"translate(-4, 4)\" opacity=\"0.7\">\n    <path d=\"M256,110 L340,160 L380,240 L310,290 L340,360 L256,320 L172,360 L202,290 L132,240 L172,160 Z\" fill=\"#00FFFF\"/>\n  </g>\n\n  <!-- DRAGON WINGS &amp; BODY SILHOUETTE -->\n  <g id=\"dragon-body\" stroke=\"#090B10\" stroke-width=\"5\" stroke-linejoin=\"round\">\n    <!-- Left Wing -->\n    <path d=\"M220,200 L110,120 L80,180 L140,240 L90,290 L170,280 L200,240 Z\" fill=\"url(#darkMetal)\"/>\n    <path d=\"M110,120 L140,240 M80,180 L170,280\" stroke=\"#D9381E\" stroke-width=\"3\"/>\n    \n    <!-- Right Wing -->\n    <path d=\"M292,200 L402,120 L432,180 L372,240 L422,290 L342,280 L312,240 Z\" fill=\"url(#darkMetal)\"/>\n    <path d=\"M402,120 L372,240 M432,180 L342,280\" stroke=\"#D9381E\" stroke-width=\"3\"/>\n\n    <!-- Dragon Torso &amp; Tail -->\n    <path d=\"M210,220 L256,180 L302,220 L320,330 L256,370 L192,330 Z\" fill=\"url(#dragonRed)\"/>\n    \n    <!-- Cybernetic Armor Plates on Chest -->\n    <polygon points=\"256,210 280,250 256,290 232,250\" fill=\"#090B10\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n    <line x1=\"256\" y1=\"210\" x2=\"256\" y2=\"290\" stroke=\"#00FFFF\" stroke-width=\"2\"/>\n\n    <!-- Dragon Neck &amp; Head -->\n    <path d=\"M230,190 L256,120 L282,190 Z\" fill=\"url(#dragonRed)\"/>\n    <!-- Horns -->\n    <path d=\"M240,130 L210,80 L235,110 Z\" fill=\"#090B10\" stroke=\"#D9381E\" stroke-width=\"2\"/>\n    <path d=\"M272,130 L302,80 L277,110 Z\" fill=\"#090B10\" stroke=\"#D9381E\" stroke-width=\"2\"/>\n    \n    <!-- Cyber Visor Eye -->\n    <polygon points=\"238,135 274,135 268,145 244,145\" fill=\"#00FFFF\" filter=\"url(#neonGlow)\"/>\n\n    <!-- Mechanical Maw (Open) -->\n    <path d=\"M236,155 L256,175 L276,155 L266,155 L256,165 L246,155 Z\" fill=\"#090B10\" stroke=\"#FF4500\" stroke-width=\"2\"/>\n  </g>\n\n  <!-- FIRE BREATH &amp; ENERGY BLAST -->\n  <g id=\"dragon-fire\" filter=\"url(#neonGlow)\">\n    <path d=\"M256,170 C240,230 180,270 140,340 C190,320 220,350 256,410 C292,350 322,320 372,340 C332,270 272,230 256,170 Z\" fill=\"url(#fireGrad)\" opacity=\"0.95\"/>\n    <path d=\"M256,200 C248,250 210,280 180,320 C220,300 240,320 256,370 C272,320 292,300 332,320 C302,280 264,250 256,200 Z\" fill=\"#00FFFF\" opacity=\"0.7\"/>\n  </g>\n\n  <!-- TECHWEAR / CYBERNETIC CIRCUIT LINES -->\n  <g id=\"circuit-overlays\" stroke=\"#00FFFF\" stroke-width=\"1.5\" fill=\"none\">\n    <polyline points=\"90,100 130,100 150,120 180,120\"/>\n    <polyline points=\"422,100 382,100 362,120 332,120\"/>\n    <circle cx=\"180\" cy=\"120\" r=\"3\" fill=\"#00FFFF\"/>\n    <circle cx=\"332\" cy=\"120\" r=\"3\" fill=\"#00FFFF\"/>\n    \n    <line x1=\"100\" y1=\"400\" x2=\"160\" y2=\"400\"/>\n    <line x1=\"120\" y1=\"405\" x2=\"140\" y2=\"405\" stroke=\"#FF00FF\" stroke-width=\"3\"/>\n    \n    <line x1=\"412\" y1=\"400\" x2=\"352\" y2=\"400\"/>\n    <line x1=\"392\" y1=\"405\" x2=\"372\" y2=\"405\" stroke=\"#FF00FF\" stroke-width=\"3\"/>\n  </g>\n\n  <!-- BARCODE &amp; MICRO SERIAL BLOCKS -->\n  <g id=\"micro-code\" fill=\"#090B10\">\n    <rect x=\"70\" y=\"415\" width=\"4\" height=\"16\"/>\n    <rect x=\"76\" y=\"415\" width=\"2\" height=\"16\"/>\n    <rect x=\"81\" y=\"415\" width=\"6\" height=\"16\"/>\n    <rect x=\"89\" y=\"415\" width=\"3\" height=\"16\"/>\n    <rect x=\"95\" y=\"415\" width=\"5\" height=\"16\"/>\n    <rect x=\"103\" y=\"415\" width=\"2\" height=\"16\"/>\n    \n    <rect x=\"390\" y=\"415\" width=\"3\" height=\"16\"/>\n    <rect x=\"395\" y=\"415\" width=\"6\" height=\"16\"/>\n    <rect x=\"403\" y=\"415\" width=\"2\" height=\"16\"/>\n    <rect x=\"408\" y=\"415\" width=\"4\" height=\"16\"/>\n    <rect x=\"415\" y=\"415\" width=\"5\" height=\"16\"/>\n    <rect x=\"422\" y=\"415\" width=\"2\" height=\"16\"/>\n  </g>\n\n  <!-- SUBTITLE BANNER -->\n  <g id=\"subtitle-banner\">\n    <polygon points=\"156,412 356,412 366,432 146,432\" fill=\"#090B10\" stroke=\"#00FFFF\" stroke-width=\"1.5\"/>\n    <text x=\"256\" y=\"427\" font-family=\"'Courier New', monospace\" font-size=\"12\" font-weight=\"bold\" fill=\"#00FFFF\" text-anchor=\"middle\" letter-spacing=\"4\">CYBERNETIC_UNIT//V.4</text>\n  </g>\n\n  <!-- MAIN BOLD TYPOGRAPHY: \"DRAGON FIRE\" -->\n  <g id=\"main-title\">\n    <!-- Drop Shadow / Glitch layers -->\n    <text x=\"260\" y=\"474\" font-family=\"'Impact', 'Arial Black', sans-serif\" font-size=\"52\" font-weight=\"900\" fill=\"#FF00FF\" text-anchor=\"middle\" letter-spacing=\"6\" transform=\"skewX(-10)\">DRAGON FIRE</text>\n    <text x=\"252\" y=\"470\" font-family=\"'Impact', 'Arial Black', sans-serif\" font-size=\"52\" font-weight=\"900\" fill=\"#00FFFF\" text-anchor=\"middle\" letter-spacing=\"6\" transform=\"skewX(-10)\">DRAGON FIRE</text>\n    <!-- Main Black &amp; Red Text -->\n    <text x=\"256\" y=\"472\" font-family=\"'Impact', 'Arial Black', sans-serif\" font-size=\"52\" font-weight=\"900\" fill=\"#D9381E\" stroke=\"#090B10\" stroke-width=\"3\" text-anchor=\"middle\" letter-spacing=\"6\" transform=\"skewX(-10)\">DRAGON FIRE</text>\n  </g>\n\n  <!-- TOP ACCENT DECAL (NEO-TOKYO STAMP) -->\n  <g id=\"top-decal\">\n    <rect x=\"216\" y=\"42\" width=\"80\" height=\"18\" fill=\"#090B10\" stroke=\"#D9381E\" stroke-width=\"2\"/>\n    <text x=\"256\" y=\"55\" font-family=\"'Arial Black', sans-serif\" font-size=\"10\" fill=\"#FF4500\" text-anchor=\"middle\" letter-spacing=\"2\">NEO.TOKYO</text>\n  </g>",
        "mode": "ai_generated",
        "prompt": "light green fabric, winged red dragon breathing fire"
      },
      "exported_texture_path": "textures/mh_assets/asset_409_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "30c04197c19f6fb7915de0a49ad980ed5208b3e58c498ed04248ad21306d668c",
        "obj": "3ec22a4c4c13e14d2740b1da932da1e0d899fdabdf204086b23b411569c345d0",
        "mhmat": "cc1cb4cfbd21f585c4641b18094ad5546bd0edd17352a48cc87ec419a72fdf2f",
        "diffuse": "81c26578ca67f5933d37e071d2540c858c2c673ff11e846a109ef3324df531fc"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/409",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/1207698672/asymmetric_tunic_and_sash.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/784726167/asymmetric_tunic_and_sash.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/393418548/asymmetric_tunic_and_sash.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/2020433672/Asymmetric_Tunic_and_Sash_diff.jpg",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/977435724/asymmetric_tunic_and_sash.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1652/2106985039/Asymmetric_Tunic_and_Sash-scrn.jpg"
      }
    },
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
            -0.058,
            1.685,
            0.123
          ],
          "max": [
            0.059,
            1.704,
            0.157
          ],
          "size": [
            0.117,
            0.019,
            0.034
          ]
        },
        "fitted_median_edge_m": 0.0034,
        "fitted_max_edge_m": 0.0059,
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
      "chosen_color_hex": "#2C1D11",
      "diffuse_avg_hex": "#808080",
      "diffuse_avg_rgb": [
        0.502,
        0.502,
        0.502
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.344,
        0.227,
        0.133
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Sobrancelhas estilizadas em low-poly 3D configuradas com tom castanho escuro, textura de fios foscos e acabamento natural.",
        "baseColorHex": "#2C1D11",
        "secondaryColorHex": "#1A1009",
        "accentColorHex": "#3D2718",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.35,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "castanho escuro",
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
        "prompt": "castanho escuro"
      },
      "exported_texture_path": "textures/mh_assets/asset_3459_albedo.png",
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
      "nid": 2548,
      "name": "Male boots",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "culturalibre",
      "license": "CC0",
      "z_depth": 70,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.259,
            -0.019,
            -0.054
          ],
          "max": [
            0.259,
            0.388,
            0.239
          ],
          "size": [
            0.518,
            0.407,
            0.293
          ]
        },
        "fitted_median_edge_m": 0.0081,
        "fitted_max_edge_m": 0.0427,
        "fitted_long_edge_pct": 6.68,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 15308,
        "faces": 15384,
        "triangles": 30768,
        "edges": 30688,
        "bbox_obj_units": {
          "min": [
            -2.608,
            -8.286,
            -0.809
          ],
          "max": [
            2.608,
            -4.255,
            2.369
          ],
          "size": [
            5.216,
            4.03,
            3.178
          ]
        },
        "median_edge_length": 0.069,
        "max_edge_length": 0.3733,
        "long_edge_ratio_pct_over_2x_median": 9.91,
        "max_to_median_ratio": 5.41,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#8B5A2B",
      "diffuse_avg_hex": "#3C2A12",
      "diffuse_avg_rgb": [
        0.237,
        0.166,
        0.072
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        2.298,
        2.126,
        2.336
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Botas masculinas em couro natural marrom camurça com acabamento fosco e leve textura granular.",
        "baseColorHex": "#8B5A2B",
        "secondaryColorHex": "#5C3A21",
        "accentColorHex": "#3D2314",
        "roughness": 0.65,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.2,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 18,
        "wearAmount": 0.25,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "couro natural marrom camurça",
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
        "prompt": "couro natural marrom camurça"
      },
      "exported_texture_path": "textures/mh_assets/asset_2548_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "a22e7c3725a69ef5fc1267cad8622082e445b7d194d4cd0b253be6bc809d925f",
        "obj": "6901f0cef7c0ae8eeeaf476b1a77e2b93fa3fe66d111627911cc914c3633711a",
        "mhmat": "5190e2e5aeb3ec3ac2139f13279f02eeda8d20fcd294d616b67ccb16b9eeff26",
        "diffuse": "43846dcf912b3f72bfff3e26aec04013f4bfcfb4238f5187f46358c262849116"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2548",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/408543495/male_boots.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/680624921/male_boots.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1022006880/male_boots.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/527320341/boot.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1175953551/male_boots.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/2023737338/male boots image.png"
      }
    },
    {
      "nid": 1565,
      "name": "Riding Breeches",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "punkduck",
      "license": "CC-BY",
      "z_depth": 40,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.236,
            0.1,
            -0.097
          ],
          "max": [
            0.236,
            1.081,
            0.152
          ],
          "size": [
            0.473,
            0.98,
            0.249
          ]
        },
        "fitted_median_edge_m": 0.023,
        "fitted_max_edge_m": 0.0621,
        "fitted_long_edge_pct": 4.66,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2096,
        "faces": 1997,
        "triangles": 3994,
        "edges": 4093,
        "bbox_obj_units": {
          "min": [
            -2.166,
            -7.249,
            -0.937
          ],
          "max": [
            2.166,
            1.385,
            1.514
          ],
          "size": [
            4.332,
            8.635,
            2.451
          ]
        },
        "median_edge_length": 0.1945,
        "max_edge_length": 0.4891,
        "long_edge_ratio_pct_over_2x_median": 2.59,
        "max_to_median_ratio": 2.51,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FF6600",
      "diffuse_avg_hex": "#2B2A27",
      "diffuse_avg_rgb": [
        0.168,
        0.165,
        0.154
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        4,
        2.423,
        0
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Tecido de malha elastano tipo legging na cor laranja vibrante com listras verticais verdes nas laterais, acabamento fosco com leve brilho sheen e toque esportivo.",
        "baseColorHex": "#FF6600",
        "secondaryColorHex": "#123812",
        "accentColorHex": "#2ECC71",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.45,
        "doubleSide": true,
        "weavePattern": "pinstripe",
        "patternScale": 12,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "tecido de calça legging na cor laranja com listras de cor verde",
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
        "prompt": "tecido de calça legging na cor laranja com listras de cor verde"
      },
      "exported_texture_path": "textures/mh_assets/asset_1565_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "47ee5d48310e9cf214234877e3ceb0f0fc8a2b3dae147e5358e5f61c695893d6",
        "obj": "94b1d9469232daea0f5bfab4f19554108f0d0ed7cb214f1c78f57d0838c1ed1b",
        "mhmat": "302f109fa6ff258be4837156f4aab06af1911f67b90b28b2269c20e11aa56ab3",
        "diffuse": "461d47596febd55db71c1836c332dc1addd4f225511e6d3258288bbdd7f603ee"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1565",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/657296911/riding_breeches.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1014308334/riding_breeches.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/891438985/riding_breeches.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/2118755857/riding_breeches.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/975871733/riding_breeches.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/660317246/riding_breeches_ex.jpg"
      }
    },
    {
      "nid": 3022,
      "name": "CL spiral bracelets",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Jewelry",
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
            -0.488,
            1.088,
            0.091
          ],
          "max": [
            0.488,
            1.194,
            0.185
          ],
          "size": [
            0.977,
            0.106,
            0.093
          ]
        },
        "fitted_median_edge_m": 0.0067,
        "fitted_max_edge_m": 0.0099,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0.05,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2052,
        "faces": 2048,
        "triangles": 4096,
        "edges": 4096,
        "bbox_obj_units": {
          "min": [
            -4.471,
            1.454,
            0.81
          ],
          "max": [
            4.471,
            2.445,
            1.665
          ],
          "size": [
            8.942,
            0.991,
            0.855
          ]
        },
        "median_edge_length": 0.0368,
        "max_edge_length": 0.0902,
        "long_edge_ratio_pct_over_2x_median": 27.83,
        "max_to_median_ratio": 2.45,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "27.8% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#C0C0C0",
      "diffuse_avg_hex": "#494218",
      "diffuse_avg_rgb": [
        0.285,
        0.26,
        0.094
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        2.637,
        2.896,
        4
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "metal",
        "summaryPt": "Material metálico de prata brilhante com acabamento escovado refinado, ideal para acessórios de joalheria como braceletes espirais.",
        "baseColorHex": "#C0C0C0",
        "secondaryColorHex": "#808080",
        "accentColorHex": "#E8E8E8",
        "roughness": 0.22,
        "metalness": 0.95,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.3,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "brushed_metal",
        "patternScale": 16,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "prata",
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
        "prompt": "prata"
      },
      "exported_texture_path": "textures/mh_assets/asset_3022_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "e57491a3d313816f5c07bc1d442cc0f887244d5c928b9487326190bb2b517534",
        "obj": "129fde26e7688138ac58d1713c575b8f8abe51925e10bca5fa99c9e9a60e8907",
        "mhmat": "a0abbea739a2d81ac59e5bb99b919bf3ba3b6e5ab2c61c4afdbe5dcb65c28064",
        "diffuse": "4ce0633b2e3eddc365853e3037e4e12804558396257415adbf1cc12fa76643f1"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3022",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1443826006/cl_spiral_bracelets.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/111005278/cl_spiral_bracelets.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1080059915/cl_spiral_bracelets.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/874170712/bracelet.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/210508577/cl_spiral_bracelets.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1296950341/cl spiral bracelets image.png"
      }
    },
    {
      "nid": 480,
      "name": "Hairstyle Curly (alpha 7 adaptation)",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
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
            -0.168,
            1.343,
            -0.134
          ],
          "max": [
            0.172,
            1.835,
            0.163
          ],
          "size": [
            0.34,
            0.492,
            0.297
          ]
        },
        "fitted_median_edge_m": 0.0219,
        "fitted_max_edge_m": 0.0814,
        "fitted_long_edge_pct": 7.57,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 6068,
        "faces": 5652,
        "triangles": 11304,
        "edges": 11720,
        "bbox_obj_units": {
          "min": [
            -1.619,
            3.777,
            -1.281
          ],
          "max": [
            1.612,
            8.175,
            1.541
          ],
          "size": [
            3.231,
            4.398,
            2.821
          ]
        },
        "median_edge_length": 0.1429,
        "max_edge_length": 0.648,
        "long_edge_ratio_pct_over_2x_median": 12.45,
        "max_to_median_ratio": 4.53,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "12.4% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#E0E0E0",
      "diffuse_avg_hex": "#0F0F0F",
      "diffuse_avg_rgb": [
        0.059,
        0.059,
        0.059
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        4,
        4,
        4
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo cacheado longo com acabamento prateado brilhante e reflexos brancos intensos.",
        "baseColorHex": "#E0E0E0",
        "secondaryColorHex": "#9E9E9E",
        "accentColorHex": "#FFFFFF",
        "roughness": 0.35,
        "metalness": 0.1,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.5,
        "sheen": 0.8,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "prateado com reflexos brancos",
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
        "prompt": "prateado com reflexos brancos"
      },
      "exported_texture_path": "textures/mh_assets/asset_480_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "76f4c7e13dcf79328e6212dadb415006a94c1e2e77c1f573e991e36e8216ecb7",
        "obj": "b1d2ba744f259b27aa1b55cd73e5982420357d1be29443a86823bc369a97a996",
        "mhmat": "ee4b10b1c60731073e5d4f185183ae5564e9b726d6186d4602205550c34c06bc",
        "diffuse": "4274e9148fc88a95f42bc702ab9ce6020be4b069a1ce6ef938cfb6be3b433db9"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/480",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/508650366/curly.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/985234755/curly.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/165773261/curly.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1257785492/curly.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/265694099/curly.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1927162203/curly_example.jpg"
      }
    }
  ],
  "project_accessories": [],
  "morphology_studio": {
    "gender": "female",
    "height_m": 1.8,
    "head_scale": 0.99,
    "neck_length": 1.05,
    "neck_thickness": 0.92,
    "shoulder_width": 0.92,
    "chest_volume": 0.7,
    "bust_volume": 0.65,
    "waist_width": 0.72,
    "hip_width": 0.95,
    "glute_volume": 0.82,
    "arm_length": 1.02,
    "arm_thickness": 0.9,
    "leg_length": 1.06,
    "leg_thickness": 0.92,
    "hand_scale": 0.95,
    "foot_scale": 0.96,
    "muscle_definition": 0.48,
    "body_fat": 0.16,
    "posture_slouch": 0.2,
    "face_width": 0.96,
    "jaw_width": 0.84,
    "jaw_sharpness": 0.8,
    "chin_length": 0.95,
    "cheekbone_prominence": 0.85,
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
    "nose_length": 0.98,
    "nose_width": 1.08,
    "nose_bridge": 0.95,
    "mouth_width": 1.04,
    "lip_fullness": 1.25,
    "ear_size": 0.98,
    "ear_pointiness": 0,
    "skin_hex": "#6c3419",
    "hair_hex": "#1B1716",
    "hair_accent_hex": "#3E332D",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 0.85,
    "eye_left_hex": "#03fc13",
    "eye_right_hex": "#03fc13",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "grey_steel_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#222222",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0,
    "eyeliner_intensity": 0.7,
    "noir_ink_crevice": 0.8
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
      "studio_value": 1.8,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.614 (180 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.48,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.480"
    },
    {
      "studio_key": "body_fat",
      "studio_value": 0.16,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.320"
    },
    {
      "studio_key": "bust_volume",
      "studio_value": 0.65,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.650"
    },
    {
      "studio_key": "leg_length",
      "studio_value": 1.06,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-proportions/BodyProportions + legs/legs-scale-vert",
      "mpfb_value": "0.566 (delta 0.21)"
    },
    {
      "studio_key": "shoulder_width",
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "-0.286"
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
      "studio_value": 0.72,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.800"
    },
    {
      "studio_key": "hip_width",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.179"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 0.82,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.514"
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
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.333"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "-0.267"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "-0.200"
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
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-vert-decr|incr",
      "mpfb_value": "0.143"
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
      "studio_value": 0.99,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-decr|incr",
      "mpfb_value": "-0.045"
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
      "studio_value": 0.84,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-0.457"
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
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-height-decr|incr",
      "mpfb_value": "-0.143"
    },
    {
      "studio_key": "cheekbone_prominence",
      "studio_value": 0.85,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.720"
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
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.057"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 1.08,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "0.167"
    },
    {
      "studio_key": "nose_bridge",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "0.900"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "0.114"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 1.25,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "0.556"
    },
    {
      "studio_key": "ear_size",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-scale + r-ear-scale",
      "mpfb_value": "-0.057"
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
      "studio_value": 0.2,
      "status": "studio_only",
      "mpfb_parameter": "— (sem target MPFB2)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "noir_ink_crevice",
      "studio_value": 0.8,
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
      "studio_value": 0.7,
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
    "smile": 0.35,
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
    "lighting_mood": "studio",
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em sylvie_lenoir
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
