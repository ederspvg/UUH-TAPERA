# Ficha Técnica Verificável — MAMBA-BLACK

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 8/8 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `8× hm08` · Malhas-fonte suspeitas: `0`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | MAMBA-BLACK |
| **Código do Projeto** | `proj_1797618534868` |
| **Gênero do Modelo** | **Homem** (`male`) · MPFB2 `Gender = 1.00` |
| **Altura Total** | 1.81 m (181 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `realistic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#563425` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#2C2D30` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-21T01:45:35.127Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `hazel_earth_eye.png` / `hazel_earth_eye.mhmat` | `#6E7246` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `hazel_earth_eye.png` / `hazel_earth_eye.mhmat` | `#6E7246` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Elvs Braided Rows1
- **Código (MakeHuman NID):** `1659`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** Elvaerwyn
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `21742` vértices · `20464` faces · `40928` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.79, 0.80] (Δ1.59) · Y:[5.54, 7.98] (Δ2.44) · Z:[-0.61, 1.37] (Δ1.98)
  - **Arestas (`.obj`):** mediana `0.0198` · máxima `0.11` (`5.57×` mediana) · **`8.14%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#002E10` (Tint Multiplicativo)
- **Média do Difuso Original:** `#341B1E` · RGB `[0.203, 0.104, 0.118]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0, 1.735, 0.532]` → `Color(0.000, 1.735, 0.532, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/1659
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/98033347/cornrowsofelv5.mhclo · SHA-256: `67d7125acf45a370709527efce6a61a128e6a0e66416971a33fdbfb8980d41bc`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/893251425/cornrowsofelv5.obj · SHA-256: `e2959b6e9b4e263dbf588c4b0308cb5f9843b4fd0be5e67719e338f3133174c0`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/870012101/cornrowsofelv5.mhmat · SHA-256: `85a350cb866bd65b7d3f510b9c47f8ebac895f720a8d9bfbca8f8806e7b1cd96`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/622947539/mh_cornrowstex1.png · SHA-256: `f23aea7a2b04c1030319fc6fb5e39f0d9c588d23d6f604526551a4975af3fe8f`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Sobrancelhas | Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC-BY | `400` | `#1D1715` | `[0.227, 0.18, 0.164]` |
| Cabelo / Penteado | Elvs Braided Rows1 | `1659` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `40928` | `#002E10` | `[0, 1.735, 0.532]` |
| Calça / Saia | Elvs Zombie killer Jeans | `2686` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `5881` | `#181B22` | `[0.977, 0.914, 0.796]` |
| Calçado / Botas | N'Varr boot | `249` | `hm08` | **Encaixe OK ✓** | regular | learning | CC0 | `5224` | `#0D1400` | `[0.35, 1.961, 0]` |
| Luvas | MMA/Fighting gloves | `95` | `hm08` | **Encaixe OK ✓** | regular | learning | CC0 | `4392` | `#181B22` | `[0.154, 0.176, 0.148]` |
| Acessório | Septum Ring | `1230` | `hm08` | **Encaixe OK ✓** | regular | EWS | CC0 | `192` | `#CCCCCC` | `[1, 1, 1]` |
| Acessório | Basic Earring Solo | `3665` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC0 | `576` | `#FFFFFF` | `[1, 1, 1]` |
| Blusa / Camisa | Tank Top 01 | `341` | `hm08` | **Encaixe OK ✓** | regular | Mindfront | CC-BY | `1672` | `#002411` | `[0, 2.49, 1.38]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Sobrancelhas — Stylized Eyebrows A (espessa / reta toon — low-poly 3D) (`NID: 3459`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.11×0.02×0.03 m` · aresta med `0.32 cm` · máx `0.51 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `204` vértices · `200` faces · `400` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.10) · Y:[1.56, 1.57] (Δ0.01) · Z:[0.12, 0.14] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0022` · máxima `0.0045` (`2.08×` mediana) · **`1.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1D1715` (Tint Multiplicativo)
- **Média do Difuso Original:** `#808080` · RGB `[0.502, 0.502, 0.502]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.227, 0.18, 0.164]` → Godot: `Color(0.227, 0.180, 0.164, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3459
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo
  - **SHA-256 (`.mhclo`):** `554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj
  - **SHA-256 (`.obj`):** `32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat
  - **SHA-256 (`.mhmat`):** `f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Calça / Saia — Elvs Zombie killer Jeans (`NID: 2686`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.50×0.81×0.24 m` · aresta med `1.77 cm` · máx `5.28 cm` · `>2×med: 1.35%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2979` vértices · `5881` faces · `5881` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.17, 2.18] (Δ4.35) · Y:[-5.53, 1.11] (Δ6.63) · Z:[-0.96, 1.44] (Δ2.40)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1609` · máxima `0.3472` (`2.16×` mediana) · **`0.01%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Média do Difuso Original:** `#191E2B` · RGB `[0.096, 0.116, 0.168]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.977, 0.914, 0.796]` → Godot: `Color(0.977, 0.914, 0.796, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2686
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1211812308/elvs_zombiekiller_pant1.mhclo
  - **SHA-256 (`.mhclo`):** `fc9bb22ba3eef09372af307763ed1e131d6100d9a2b4bc2e536ddbaa677d6bc5`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1141683403/elvs_zombiekiller_pant1.obj
  - **SHA-256 (`.obj`):** `ff78f943f15919bd41e7db26166ffa8569408657e0294c45d5f66a125f9314d4`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1642430607/elvs_zombiekiller_pant1.mhmat
  - **SHA-256 (`.mhmat`):** `8a29f538ecba08a4af4dc57ff15652407729d73c338e9518196dae490f178f8e`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/765059674/panttexture3.png
  - **SHA-256 (difuso):** `f05ff027c8a569c3e38465a7282535db40b23dad42a5168935990c748bcb2388`

#### Calçado / Botas — N'Varr boot (`NID: 249`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.55×0.55×0.34 m` · aresta med `1.65 cm` · máx `6.03 cm` · `>2×med: 9.67%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** learning · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2720` vértices · `2612` faces · `5224` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.85, 2.85] (Δ5.70) · Y:[-8.49, -3.79] (Δ4.70) · Z:[-0.81, 2.20] (Δ3.02)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1355` · máxima `0.572` (`4.22×` mediana) · **`2.69%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#0D1400` (Tint Multiplicativo)
- **Média do Difuso Original:** `#250684` · RGB `[0.146, 0.024, 0.519]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.35, 1.961, 0]` → Godot: `Color(0.350, 1.961, 0.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/249
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/2141657043/nvarrboot.mhclo
  - **SHA-256 (`.mhclo`):** `756c5aa798f11ad043cd6a3e2bab7682c6e7812fed37f5c869105a5a29e9e641`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/150155863/nvarrboot.obj
  - **SHA-256 (`.obj`):** `45b377911c1428e1cb5ba3a51525894ad1bd13ce1363aed8eb26fe47a3010618`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/1588115281/nvarrboot.mhmat
  - **SHA-256 (`.mhmat`):** `9d989df106912908cabbd14caa9a990444ce9a95f5a54bfccfaf796b243ff4f7`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/39/30980878/nvarrtex3.png
  - **SHA-256 (difuso):** `b2c7e5773e372673aabb107011715e48f755c69c429190a173841babda9795c7`

#### Luvas — MMA/Fighting gloves (`NID: 95`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.20×0.16×0.21 m` · aresta med `0.77 cm` · máx `3.02 cm` · `>2×med: 8.03%` · penetração corpo `0%` · tris degenerados `0%`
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

#### Acessório — Septum Ring (`NID: 1230`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.02×0.01×0.00 m` · aresta med `0.18 cm` · máx `0.45 cm` · `>2×med: 2.08%` · penetração corpo `0%` · tris degenerados `0%`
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

#### Acessório — Basic Earring Solo (`NID: 3665`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.01×0.01×0.01 m` · aresta med `0.11 cm` · máx `0.66 cm` · `>2×med: 3.94%` · penetração corpo `0%` · tris degenerados `0.35%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `288` vértices · `288` faces · `576` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[0.07, 0.08] (Δ0.01) · Y:[1.50, 1.51] (Δ0.01) · Z:[0.04, 0.06] (Δ0.01)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0013` · máxima `0.0016` (`1.25×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FFFFFF` (Tint Multiplicativo)
- **Média do Difuso Original:** `#FFFFFF` · RGB `[1, 1, 1]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[1, 1, 1]` → Godot: `Color(1.000, 1.000, 1.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3665
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/1196611778/Basic_Earring_Solo.mhclo
  - **SHA-256 (`.mhclo`):** `1afb3e09689110afaa39b93f22dd5c6988b9e7b679686e941865c0690cf4d1a5`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/536988923/Basic_Earring_Solo.obj
  - **SHA-256 (`.obj`):** `a48c54b00c4ed9854ba73f35a0c846a5dc8cb82b60ff6a19c17dd44cab1575e8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/1011269126/Basic_Earring_Solo.mhmat
  - **SHA-256 (`.mhmat`):** `5b2ec926800df7f70c83ae1afb5bc9baa03de53063e9e847d07344c05fdcfdd0`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Blusa / Camisa — Tank Top 01 (`NID: 341`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.37×0.55×0.26 m` · aresta med `2.46 cm` · máx `4.87 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Mindfront · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `903` vértices · `836` faces · `1672` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.83, 1.84] (Δ3.67) · Y:[0.91, 5.80] (Δ4.89) · Z:[-0.94, 1.66] (Δ2.59)
  - **Comprimento de Arestas (`.obj`):** mediana `0.207` · máxima `0.3698` (`1.79×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#002411` (Tint Multiplicativo)
- **Média do Difuso Original:** `#0E0E0C` · RGB `[0.053, 0.057, 0.048]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0, 2.49, 1.38]` → Godot: `Color(0.000, 2.490, 1.380, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/341
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1006410394/tank_top_01.mhclo
  - **SHA-256 (`.mhclo`):** `1336b272f47f52527a95a925962541827658f6bcee3d7d989d52088d575e37b4`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1650856836/tank_top_01.obj
  - **SHA-256 (`.obj`):** `049ee97e142be8207ee853a5f94d10e68f5ef14b5462142e910073554b6e74dc`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1510252124/tank_top_01.mhmat
  - **SHA-256 (`.mhmat`):** `518dc01689948205b20588aa1e142c5028e16d8635c5e71e6213b462f793501c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/784388553/Tank_Top_01.png
  - **SHA-256 (difuso):** `1422431566ca30919c355405e2c2b23627e9024eb09bfbb96330ad94e0b4d091`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`59.265 tris`** (`31.672` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+49.265 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | 204 | 200 | **400** | 4.0% | Manter `1.00` (sem decimate) |
| Elvs Braided Rows1 | `1659` | 21742 | 20464 | **40928** | 409.3% | `ratio = 0.16` (→ ~6548 tris) |
| Elvs Zombie killer Jeans | `2686` | 2979 | 5881 | **5881** | 58.8% | `ratio = 0.16` (→ ~941 tris) |
| N'Varr boot | `249` | 2720 | 2612 | **5224** | 52.2% | `ratio = 0.16` (→ ~836 tris) |
| MMA/Fighting gloves | `95` | 2740 | 2196 | **4392** | 43.9% | `ratio = 0.16` (→ ~703 tris) |
| Septum Ring | `1230` | 96 | 96 | **192** | 1.9% | Manter `1.00` (sem decimate) |
| Basic Earring Solo | `3665` | 288 | 288 | **576** | 5.8% | Manter `1.00` (sem decimate) |
| Tank Top 01 | `341` | 903 | 836 | **1672** | 16.7% | `ratio = 0.16` (→ ~268 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

### Kit Conceitual Selecionado: BLACK MAMBA - CASUAL OUTFIT KIT (`kit_proj_1797618534868_1`)

| Peça | Código | Slot | Cor Principal | Cor Secundária | Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Graphic T-Shirt | `torso_tee` | `torso` | `#E5E3D8` | `#3A3A3A` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Zip-Up Hoodie Jacket | `outerwear_hoodie` | `outerwear` | `#2F3B4C` | `#1F2631` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Cargo Pants | `legs_cargos` | `legs` | `#43525D` | `#2E3841` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Retro Sneakers | `footwear_sneakers` | `footwear` | `#DCDCDC` | `#B33939` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |

### Acessórios & Equipamentos do Projeto

| Estado | Nome | Código | Categoria | Osso | Cor Principal | Cor Detalhe | URL / Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Oculto | Black Mamba Mask | `acc_proj_1797618534868_1` | `headgear` | `Head` | `#2A2D34` | `#62584D` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Static Audio Mask | `acc_proj_1797618534868_2` | `headgear` | `Head` | `#5E5B56` | `#C49A45` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Atlantic Spirit Mask | `acc_proj_1797618534868_3` | `headgear` | `Head` | `#8C947C` | `#BFA67E` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `male` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `1.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.81` | Macro Slider | `macrodetails-height/Height` | `0.632 (181 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.82` | Macro Slider | `macrodetails-universal/Muscle` | `0.820` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.1` | Macro Slider | `macrodetails-universal/Weight` | `0.275` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.02` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.000` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.02` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.522 (delta 0.07)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `1.14` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `0.333` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `1` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `0.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.86` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.400` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.9` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.357` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.9` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.286` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.000` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `1.08` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `0.178` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `1.04` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `0.089` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.000` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `1.05` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `0.125` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `0.99` | Target (.target) | `head/head-scale-decr|incr` | `-0.045` | Escala global do crânio |
| Largura do Rosto | `face_width` | `1` | Target (.target) | `head/head-scale-horiz-decr|incr` | `0.000` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.87` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.371` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.62` | Target (.target) | `head/head-angular-in|out` | `0.240` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `1` | Target (.target) | `chin/chin-height-decr|incr` | `0.000` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.64` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.342` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.6` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.600` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.52` | Target (.target) | `forehead/forehead-trans-forward` | `0.180` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `0.98` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `-0.057` | Escala da órbita e globo ocular |
| Espaçamento dos Olhos | `eye_spacing` | `1` | Target (.target) | `eyes/l-eye-trans-in|out + r-eye-trans-in|out` | `0.000` | Distância interpupilar |
| Inclinação dos Olhos | `eye_tilt` | `0` | Target (.target) | `eyes/l-eye-corner1-up|down + r-eye-corner1-up|down` | `0.000` | Inclinação geral dos olhos |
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
| Comprimento do Nariz | `nose_length` | `0.89` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.314` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `1.39` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `0.812` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `0.7` | Target (.target) | `nose/nose-hump-decr|incr` | `0.400` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.000` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `1.45` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `1.000` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0.5` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.10` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.00` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `28°` · Elevação `32°` · Intensidade `1.15` · Cor `#FFF6EA` · Ambiente `0.42`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-21T01:45:35.127Z",
  "fit_validation_summary": {
    "total_equipped": 8,
    "fit_ok_count": 8,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 0,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 8
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 59265,
    "total_asset_verts": 31672,
    "within_budget": false,
    "suggested_decimate_ratio": 0.16
  },
  "character": {
    "project_id": "proj_1797618534868",
    "name": "MAMBA-BLACK",
    "gender": "male",
    "gender_label_pt": "Homem",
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
    "skin_hex": "#563425",
    "underwear_style": "none",
    "underwear_hex": "#2C2D30",
    "eyes": {
      "heterochromia": false,
      "iris_disc_pct": 52,
      "iris_disc_px_1024": 245,
      "packs_url": "https://www.makehumancommunity.org/content/asset_packs.html",
      "left": {
        "mesh": "eye_l",
        "pack": "system_eye_materials01",
        "texture": "hazel_earth_eye.png",
        "mhmat": "hazel_earth_eye.mhmat",
        "hex": "#6E7246"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "hazel_earth_eye.png",
        "mhmat": "hazel_earth_eye.mhmat",
        "hex": "#6E7246"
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
      "nid": 1659,
      "name": "Elvs Braided Rows1",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 21742,
        "faceCount": 20464,
        "triCount": 40928,
        "edgeCount": 42205,
        "bbox": {
          "min": [
            -0.793,
            5.538,
            -0.607
          ],
          "max": [
            0.795,
            7.976,
            1.368
          ],
          "size": [
            1.588,
            2.438,
            1.975
          ]
        },
        "medianEdgeLength": 0.0198,
        "maxEdgeLength": 0.11,
        "longEdgeRatioPct": 8.14,
        "maxToMedianRatio": 5.57,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "chosen_color_hex": "#002E10",
      "multiplicative_tint_rgb": [
        0,
        1.735,
        0.532
      ],
      "file_hashes_sha256": {
        "mhclo": "67d7125acf45a370709527efce6a61a128e6a0e66416971a33fdbfb8980d41bc",
        "obj": "e2959b6e9b4e263dbf588c4b0308cb5f9843b4fd0be5e67719e338f3133174c0",
        "mhmat": "85a350cb866bd65b7d3f510b9c47f8ebac895f720a8d9bfbca8f8806e7b1cd96",
        "diffuse": "f23aea7a2b04c1030319fc6fb5e39f0d9c588d23d6f604526551a4975af3fe8f"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1659",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/98033347/cornrowsofelv5.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/893251425/cornrowsofelv5.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/870012101/cornrowsofelv5.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/622947539/mh_cornrowstex1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/150238036/cornrowsofelv5.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1071681198/cornrows_opill.png"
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
            -0.057,
            1.7,
            0.136
          ],
          "max": [
            0.057,
            1.716,
            0.163
          ],
          "size": [
            0.114,
            0.017,
            0.027
          ]
        },
        "fitted_median_edge_m": 0.0032,
        "fitted_max_edge_m": 0.0051,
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
      "chosen_color_hex": "#1D1715",
      "diffuse_avg_hex": "#808080",
      "diffuse_avg_rgb": [
        0.502,
        0.502,
        0.502
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.227,
        0.18,
        0.164
      ],
      "use_original_texture": false,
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
      "nid": 1659,
      "name": "Elvs Braided Rows1",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 57,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.087,
            1.557,
            -0.066
          ],
          "max": [
            0.087,
            1.824,
            0.164
          ],
          "size": [
            0.174,
            0.267,
            0.23
          ]
        },
        "fitted_median_edge_m": 0.003,
        "fitted_max_edge_m": 0.014,
        "fitted_long_edge_pct": 5.28,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 21742,
        "faces": 20464,
        "triangles": 40928,
        "edges": 42205,
        "bbox_obj_units": {
          "min": [
            -0.793,
            5.538,
            -0.607
          ],
          "max": [
            0.795,
            7.976,
            1.368
          ],
          "size": [
            1.588,
            2.438,
            1.975
          ]
        },
        "median_edge_length": 0.0198,
        "max_edge_length": 0.11,
        "long_edge_ratio_pct_over_2x_median": 8.14,
        "max_to_median_ratio": 5.57,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#002E10",
      "diffuse_avg_hex": "#341B1E",
      "diffuse_avg_rgb": [
        0.203,
        0.104,
        0.118
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0,
        1.735,
        0.532
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "67d7125acf45a370709527efce6a61a128e6a0e66416971a33fdbfb8980d41bc",
        "obj": "e2959b6e9b4e263dbf588c4b0308cb5f9843b4fd0be5e67719e338f3133174c0",
        "mhmat": "85a350cb866bd65b7d3f510b9c47f8ebac895f720a8d9bfbca8f8806e7b1cd96",
        "diffuse": "f23aea7a2b04c1030319fc6fb5e39f0d9c588d23d6f604526551a4975af3fe8f"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1659",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/98033347/cornrowsofelv5.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/893251425/cornrowsofelv5.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/870012101/cornrowsofelv5.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/622947539/mh_cornrowstex1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/150238036/cornrowsofelv5.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1071681198/cornrows_opill.png"
      }
    },
    {
      "nid": 2686,
      "name": "Elvs Zombie killer Jeans",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.25,
            0.294,
            -0.097
          ],
          "max": [
            0.251,
            1.104,
            0.14
          ],
          "size": [
            0.5,
            0.811,
            0.237
          ]
        },
        "fitted_median_edge_m": 0.0177,
        "fitted_max_edge_m": 0.0528,
        "fitted_long_edge_pct": 1.35,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2979,
        "faces": 5881,
        "triangles": 5881,
        "edges": 8865,
        "bbox_obj_units": {
          "min": [
            -2.171,
            -5.527,
            -0.958
          ],
          "max": [
            2.182,
            1.108,
            1.437
          ],
          "size": [
            4.353,
            6.635,
            2.395
          ]
        },
        "median_edge_length": 0.1609,
        "max_edge_length": 0.3472,
        "long_edge_ratio_pct_over_2x_median": 0.01,
        "max_to_median_ratio": 2.16,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#191E2B",
      "diffuse_avg_rgb": [
        0.096,
        0.116,
        0.168
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.977,
        0.914,
        0.796
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "fc9bb22ba3eef09372af307763ed1e131d6100d9a2b4bc2e536ddbaa677d6bc5",
        "obj": "ff78f943f15919bd41e7db26166ffa8569408657e0294c45d5f66a125f9314d4",
        "mhmat": "8a29f538ecba08a4af4dc57ff15652407729d73c338e9518196dae490f178f8e",
        "diffuse": "f05ff027c8a569c3e38465a7282535db40b23dad42a5168935990c748bcb2388"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2686",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1211812308/elvs_zombiekiller_pant1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1141683403/elvs_zombiekiller_pant1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1642430607/elvs_zombiekiller_pant1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/765059674/panttexture3.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/367584462/elvs_zombiekiller_pant1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1139784537/opillzombiekiller.png"
      }
    },
    {
      "nid": 249,
      "name": "N'Varr boot",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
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
            -0.274,
            -0.034,
            -0.084
          ],
          "max": [
            0.274,
            0.517,
            0.256
          ],
          "size": [
            0.547,
            0.551,
            0.34
          ]
        },
        "fitted_median_edge_m": 0.0165,
        "fitted_max_edge_m": 0.0603,
        "fitted_long_edge_pct": 9.67,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2720,
        "faces": 2612,
        "triangles": 5224,
        "edges": 5350,
        "bbox_obj_units": {
          "min": [
            -2.847,
            -8.492,
            -0.814
          ],
          "max": [
            2.848,
            -3.79,
            2.204
          ],
          "size": [
            5.695,
            4.702,
            3.017
          ]
        },
        "median_edge_length": 0.1355,
        "max_edge_length": 0.572,
        "long_edge_ratio_pct_over_2x_median": 2.69,
        "max_to_median_ratio": 4.22,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#0D1400",
      "diffuse_avg_hex": "#250684",
      "diffuse_avg_rgb": [
        0.146,
        0.024,
        0.519
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.35,
        1.961,
        0
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "756c5aa798f11ad043cd6a3e2bab7682c6e7812fed37f5c869105a5a29e9e641",
        "obj": "45b377911c1428e1cb5ba3a51525894ad1bd13ce1363aed8eb26fe47a3010618",
        "mhmat": "9d989df106912908cabbd14caa9a990444ce9a95f5a54bfccfaf796b243ff4f7",
        "diffuse": "b2c7e5773e372673aabb107011715e48f755c69c429190a173841babda9795c7"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/249",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/2141657043/nvarrboot.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/150155863/nvarrboot.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/1588115281/nvarrboot.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/30980878/nvarrtex3.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/488875957/nvarrboot.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/39/427014252/preview.png"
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
            -0.6,
            1.017,
            0.152
          ],
          "max": [
            0.6,
            1.178,
            0.36
          ],
          "size": [
            1.201,
            0.161,
            0.209
          ]
        },
        "fitted_median_edge_m": 0.0077,
        "fitted_max_edge_m": 0.0302,
        "fitted_long_edge_pct": 8.03,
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
            -0.008,
            1.645,
            0.166
          ],
          "max": [
            0.008,
            1.659,
            0.17
          ],
          "size": [
            0.016,
            0.014,
            0.004
          ]
        },
        "fitted_median_edge_m": 0.0018,
        "fitted_max_edge_m": 0.0045,
        "fitted_long_edge_pct": 2.08,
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
      "nid": 3665,
      "name": "Basic Earring Solo",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Unsorted/other",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "WojackOWL",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            0.073,
            1.65,
            0.05
          ],
          "max": [
            0.079,
            1.66,
            0.06
          ],
          "size": [
            0.006,
            0.01,
            0.01
          ]
        },
        "fitted_median_edge_m": 0.0011,
        "fitted_max_edge_m": 0.0066,
        "fitted_long_edge_pct": 3.94,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0.35,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 288,
        "faces": 288,
        "triangles": 576,
        "edges": 576,
        "bbox_obj_units": {
          "min": [
            0.069,
            1.503,
            0.045
          ],
          "max": [
            0.076,
            1.514,
            0.055
          ],
          "size": [
            0.007,
            0.012,
            0.01
          ]
        },
        "median_edge_length": 0.0013,
        "max_edge_length": 0.0016,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.25,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FFFFFF",
      "diffuse_avg_hex": "#FFFFFF",
      "diffuse_avg_rgb": [
        1,
        1,
        1
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        1,
        1,
        1
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "1afb3e09689110afaa39b93f22dd5c6988b9e7b679686e941865c0690cf4d1a5",
        "obj": "a48c54b00c4ed9854ba73f35a0c846a5dc8cb82b60ff6a19c17dd44cab1575e8",
        "mhmat": "5b2ec926800df7f70c83ae1afb5bc9baa03de53063e9e847d07344c05fdcfdd0",
        "diffuse": null
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3665",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1196611778/Basic_Earring_Solo.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/536988923/Basic_Earring_Solo.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1011269126/Basic_Earring_Solo.mhmat",
        "diffuseUrl": "",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1571140820/Basic_Earring_Solo.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1742311383/Screenshot_20250624_090230.png"
      }
    },
    {
      "nid": 341,
      "name": "Tank Top 01",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Mindfront",
      "license": "CC-BY",
      "z_depth": 47,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.184,
            1.002,
            -0.101
          ],
          "max": [
            0.184,
            1.556,
            0.16
          ],
          "size": [
            0.367,
            0.554,
            0.261
          ]
        },
        "fitted_median_edge_m": 0.0246,
        "fitted_max_edge_m": 0.0487,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 903,
        "faces": 836,
        "triangles": 1672,
        "edges": 1741,
        "bbox_obj_units": {
          "min": [
            -1.831,
            0.91,
            -0.937
          ],
          "max": [
            1.837,
            5.802,
            1.657
          ],
          "size": [
            3.669,
            4.892,
            2.594
          ]
        },
        "median_edge_length": 0.207,
        "max_edge_length": 0.3698,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.79,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#002411",
      "diffuse_avg_hex": "#0E0E0C",
      "diffuse_avg_rgb": [
        0.053,
        0.057,
        0.048
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0,
        2.49,
        1.38
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "1336b272f47f52527a95a925962541827658f6bcee3d7d989d52088d575e37b4",
        "obj": "049ee97e142be8207ee853a5f94d10e68f5ef14b5462142e910073554b6e74dc",
        "mhmat": "518dc01689948205b20588aa1e142c5028e16d8635c5e71e6213b462f793501c",
        "diffuse": "1422431566ca30919c355405e2c2b23627e9024eb09bfbb96330ad94e0b4d091"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/341",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1006410394/tank_top_01.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1650856836/tank_top_01.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1510252124/tank_top_01.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/784388553/Tank_Top_01.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/2003542196/tank_top_01.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1413463206/Tank_Top_01_PIC.png"
      }
    }
  ],
  "project_accessories": [
    {
      "id": "acc_proj_1797618534868_1",
      "name": "Black Mamba Mask",
      "category": "headgear",
      "attach_bone": "Head",
      "enabled": false,
      "primary_hex": "#2A2D34",
      "secondary_hex": "#62584D",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797618534868_2",
      "name": "Static Audio Mask",
      "category": "headgear",
      "attach_bone": "Head",
      "enabled": false,
      "primary_hex": "#5E5B56",
      "secondary_hex": "#C49A45",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797618534868_3",
      "name": "Atlantic Spirit Mask",
      "category": "headgear",
      "attach_bone": "Head",
      "enabled": false,
      "primary_hex": "#8C947C",
      "secondary_hex": "#BFA67E",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    }
  ],
  "morphology_studio": {
    "gender": "male",
    "height_m": 1.81,
    "head_scale": 0.99,
    "neck_length": 1,
    "neck_thickness": 1.05,
    "shoulder_width": 1.14,
    "chest_volume": 1,
    "bust_volume": 0.02,
    "waist_width": 0.86,
    "hip_width": 0.9,
    "glute_volume": 0.9,
    "arm_length": 1,
    "arm_thickness": 1.08,
    "leg_length": 1.02,
    "leg_thickness": 1.04,
    "hand_scale": 1,
    "foot_scale": 1,
    "muscle_definition": 0.82,
    "body_fat": 0.1,
    "posture_slouch": 0,
    "face_width": 1,
    "jaw_width": 0.87,
    "jaw_sharpness": 0.62,
    "chin_length": 1,
    "cheekbone_prominence": 0.64,
    "cheek_hollow": 0.6,
    "brow_ridge": 0.52,
    "eye_size": 0.98,
    "eye_spacing": 1,
    "eye_tilt": 0,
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
    "nose_length": 0.89,
    "nose_width": 1.39,
    "nose_bridge": 0.7,
    "mouth_width": 1,
    "lip_fullness": 1.45,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#563425",
    "hair_hex": "#1D1715",
    "hair_accent_hex": "#2E2421",
    "hair_style": "bald",
    "hair_volume": 1.1,
    "eye_left_hex": "#6E7246",
    "eye_right_hex": "#6E7246",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "hazel_earth_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "hazel_earth_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#2C2D30",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0.5,
    "eyeliner_intensity": 0,
    "noir_ink_crevice": 0.85
  },
  "morphology_mpfb2_map": [
    {
      "studio_key": "gender",
      "studio_value": "male",
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails/Gender (0=female, 1=male)",
      "mpfb_value": "1.00"
    },
    {
      "studio_key": "height_m",
      "studio_value": 1.81,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.632 (181 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.82,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.820"
    },
    {
      "studio_key": "body_fat",
      "studio_value": 0.1,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.275"
    },
    {
      "studio_key": "bust_volume",
      "studio_value": 0.02,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "leg_length",
      "studio_value": 1.02,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-proportions/BodyProportions + legs/legs-scale-vert",
      "mpfb_value": "0.522 (delta 0.07)"
    },
    {
      "studio_key": "shoulder_width",
      "studio_value": 1.14,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "0.333"
    },
    {
      "studio_key": "chest_volume",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "torso/torso-scale-horiz + torso/torso-scale-depth",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "waist_width",
      "studio_value": 0.86,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.400"
    },
    {
      "studio_key": "hip_width",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.357"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.286"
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
      "studio_value": 1.08,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "0.178"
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
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "0.125"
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
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-horiz-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "jaw_width",
      "studio_value": 0.87,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-0.371"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.62,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.240"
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
      "studio_value": 0.64,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.342"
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
      "studio_value": 0.52,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.180"
    },
    {
      "studio_key": "eye_size",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "-0.057"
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
      "studio_value": 0,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner1-up|down + r-eye-corner1-up|down",
      "mpfb_value": "0.000"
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
      "studio_value": 0.89,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.314"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 1.39,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "0.812"
    },
    {
      "studio_key": "nose_bridge",
      "studio_value": 0.7,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "0.400"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 1.45,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "1.000"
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
      "studio_value": 0.5,
      "status": "studio_only",
      "mpfb_parameter": "— (usar asset .mhclo hm09 ou textura de pele)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "eyeliner_intensity",
      "studio_value": 0,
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
    "azimuthDeg": 28,
    "elevationDeg": 32,
    "intensity": 1.15,
    "color": "#FFF6EA",
    "ambientIntensity": 0.42,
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em mamba_black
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
