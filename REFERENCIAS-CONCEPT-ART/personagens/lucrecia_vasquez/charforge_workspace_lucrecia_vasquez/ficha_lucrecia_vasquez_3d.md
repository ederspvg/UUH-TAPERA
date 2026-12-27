# Ficha Técnica Verificável — LUCRECIA-VASQUEZ

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> [!WARNING]
> **⚠ DISTORÇÃO VISÍVEL NO PREVIEW 3D (1 de 7 peças):** As peças abaixo apresentaram distorção geométrica ao aplicar o fit baricêntrico `.mhclo` no viewport 3D (mantidas por escolha manual do usuário):
> - **Sagerfrog's Glasses 01** (`NID: 3331` · basemesh informativo: `hm08`): 28.2% das arestas > 2× mediana após fit (malha irregular)

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | LUCRECIA-VASQUEZ |
| **Código do Projeto** | `proj_1797988563053` |
| **Gênero do Modelo** | **Mulher** (`female`) · MPFB2 `Gender = 0.00` |
| **Altura Total** | 1.73 m (173 cm) |
| **Família Anatômica** | Realista (Anatomia Natural) (`realistic`) |
| **Estilo de Arte** | `realistic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#E9C3AE` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#222222` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-23T01:42:08.013Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#520387` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#520387` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Elvs Short Daisy Hair1
- **Código (MakeHuman NID):** `1860`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** Elvaerwyn
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `2692` vértices · `3571` faces · `3571` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.34, 1.25] (Δ2.59) · Y:[5.03, 8.01] (Δ2.99) · Z:[-1.15, 1.52] (Δ2.67)
  - **Arestas (`.obj`):** mediana `0.131` · máxima `0.3735` (`2.85×` mediana) · **`6.43%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#280042` (Tint Multiplicativo)
- **Média do Difuso Original:** `#966C59` · RGB `[0.59, 0.423, 0.35]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0.266, 0, 0.739]` → `Color(0.266, 0.000, 0.739, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/1860
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/654624071/elvs_short_daisyh1.mhclo · SHA-256: `dd6bb3ddc018ce9a99618f5ea547e56d4ea3cfbe335c017aaeeeac71977f4754`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/420382550/elvs_short_daisyh1.obj · SHA-256: `1efa3a6654ca2fa3cabad70540b7f438a8e543569b2c05ca0bb328715dbe3bc7`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/221970595/elvs_short_daisyh1.mhmat · SHA-256: `b833decb13d5e313f428e939b2310a1bb0c9e125e84dfb8631552d826cdf7c02`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/268116654/daisyhair1.png · SHA-256: `a434a5b22dfaf8e658742ce1e91a531e4e626a868731c37fb04c2fcb60d3ae9c`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Sobrancelhas | Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC-BY | `400` | `#280042` | `[0.313, 0, 0.516]` |
| Cabelo / Penteado | Elvs Short Daisy Hair1 | `1860` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `3571` | `#280042` | `[0.266, 0, 0.739]` |
| Blusa / Camisa | Sleeveless Shirt | `440` | `hm08` | **Encaixe OK ✓** | regular | punkduck | CC-BY | `3136` | `#F3B3C3` | `[1.048, 0.774, 0.831]` |
| Calça / Saia | Elvs Male Boho bottom1 | `1809` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `2332` | `#0E001F` | `[0.428, 0, 1.005]` |
| Luvas | MMA/Fighting gloves | `95` | `hm08` | **Encaixe OK ✓** | regular | learning | CC0 | `4392` | `#1A2536` | `[0.167, 0.242, 0.234]` |
| Calçado / Botas | Shoes Monk Strap male | `622` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | Mindfront | CC-BY | `13332` | `#121212` | `[0.113, 0.195, 0.423]` |
| Acessório | Sagerfrog's Glasses 01 | `3331` | `hm08` | **⚠ Distorção visível no preview** | ⚠ malha suspeita — testar no preview | spamrakuen | CC0 | `1284` | `#FFC0CB` | `[2.103, 1.681, 1.837]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Sobrancelhas — Stylized Eyebrows A (espessa / reta toon — low-poly 3D) (`NID: 3459`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.11×0.02×0.03 m` · aresta med `0.33 cm` · máx `0.57 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `204` vértices · `200` faces · `400` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.10) · Y:[1.56, 1.57] (Δ0.01) · Z:[0.12, 0.14] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0022` · máxima `0.0045` (`2.08×` mediana) · **`1.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#280042` (Tint Multiplicativo)
- **Média do Difuso Original:** `#808080` · RGB `[0.502, 0.502, 0.502]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.313, 0, 0.516]` → Godot: `Color(0.313, 0.000, 0.516, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3459
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo
  - **SHA-256 (`.mhclo`):** `554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj
  - **SHA-256 (`.obj`):** `32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat
  - **SHA-256 (`.mhmat`):** `f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Blusa / Camisa — Sleeveless Shirt (`NID: 440`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.31×0.57×0.24 m` · aresta med `1.77 cm` · máx `6.28 cm` · `>2×med: 2.57%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** punkduck · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1657` vértices · `1568` faces · `3136` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.50, 1.50] (Δ3.01) · Y:[0.35, 5.71] (Δ5.36) · Z:[-0.65, 1.67] (Δ2.32)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1522` · máxima `0.5931` (`3.9×` mediana) · **`1.96%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#F3B3C3` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.82` · Metálico `0.00` · Emblema `FOCUS MONSTER` (back_center) · PNG gerado: `textures/mh_assets/asset_440_albedo.png`
- **Média do Difuso Original:** `#E8E7EB` · RGB `[0.909, 0.907, 0.92]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[1.048, 0.774, 0.831]` → Godot: `Color(1.048, 0.774, 0.831, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/440
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1858632351/sleeveless.mhclo
  - **SHA-256 (`.mhclo`):** `3c0760583eaa28a7eaa53987b9ebd489594195abaf5d22a8462915da170b9e66`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/136046795/sleeveless.obj
  - **SHA-256 (`.obj`):** `2a710fd6bbad9fb10b5399c21c6f71c238b5b75d53da6bb6969a0c2db67c6c23`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/88616659/sleeveless.mhmat
  - **SHA-256 (`.mhmat`):** `85dadbf707209db61127bdd234b1c23c100e1803ff6fecca20e19200bc26b1af`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/90858468/sleeveless.png
  - **SHA-256 (difuso):** `85cbc2133bc3600c70f10c4df261bbdece28ddcac28e0af390094274fc0c829e`

#### Calça / Saia — Elvs Male Boho bottom1 (`NID: 1809`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.55×1.02×0.25 m` · aresta med `3.38 cm` · máx `7.54 cm` · `>2×med: 0.6%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1201` vértices · `1166` faces · `2332` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.84, 2.84] (Δ5.69) · Y:[-7.97, 2.20] (Δ10.17) · Z:[-1.07, 1.48] (Δ2.55)
  - **Comprimento de Arestas (`.obj`):** mediana `0.3009` · máxima `0.5609` (`1.86×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#0E001F` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_1809_albedo.png`
- **Média do Difuso Original:** `#21201F` · RGB `[0.128, 0.126, 0.121]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.428, 0, 1.005]` → Godot: `Color(0.428, 0.000, 1.005, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1809
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/907319669/mens_boho_bottom1elv.mhclo
  - **SHA-256 (`.mhclo`):** `9f54162825892f95c053e0a2025ccbd5de6ae4030e6e63e970a4edc234ff9e55`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1424972980/mens_boho_bottom1elv.obj
  - **SHA-256 (`.obj`):** `7d3c77def97408d19d10bde600e7e6cd43f0da19781b6a71a328ebaed8357cd1`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/886296014/mens_boho_bottom1elv.mhmat
  - **SHA-256 (`.mhmat`):** `0fb9bb361c30e075153790d1477d6e6628a97e15087d6d339019fa4b27c70e13`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1532333533/panttex1.png
  - **SHA-256 (difuso):** `f8d408f5a03b31afa3083a6a627cba0fd2e21bbde2af4ebb0f451db364d108a0`

#### Luvas — MMA/Fighting gloves (`NID: 95`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.02×0.14×0.17 m` · aresta med `0.67 cm` · máx `2.60 cm` · `>2×med: 7.42%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** learning · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2740` vértices · `2196` faces · `4392` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.95, 4.95] (Δ9.89) · Y:[9.92, 11.23] (Δ1.31) · Z:[1.25, 2.96] (Δ1.71)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0532` · máxima `0.2473` (`4.64×` mediana) · **`7.99%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1A2536` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.82` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_95_albedo.png`
- **Média do Difuso Original:** `#9C99E6` · RGB `[0.612, 0.6, 0.903]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.167, 0.242, 0.234]` → Godot: `Color(0.167, 0.242, 0.234, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/95
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/749721997/mma_gloves.mhclo
  - **SHA-256 (`.mhclo`):** `d9941430c0a6ce1029df1526606d66a5ff1e801975939e19808c2fd1c7eca38a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/116217655/mma_gloves.obj
  - **SHA-256 (`.obj`):** `ecd6c00a8989bf20723edc0e4d83d0246983ca7d995435bdfae42100f3cd6f89`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/1762190731/mma_gloves.mhmat
  - **SHA-256 (`.mhmat`):** `d01dea42b8e358288c902f8ad0feddd025902128b478a10a40357603a5cc17eb`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/39/810511779/tex2.png
  - **SHA-256 (difuso):** `3fe00fbbd4c2937cafc40a74db67646c4d8f7f72ab95046b81ac2a4d4cfbce6d`

#### Calçado / Botas — Shoes Monk Strap male (`NID: 622`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.49×0.26×0.27 m` · aresta med `0.66 cm` · máx `5.33 cm` · `>2×med: 10.68%` · penetração corpo `0%` · tris degenerados `0.05%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Mindfront · **Licença:** CC-BY · **z_depth:** `43`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — Arestas gigantes no .obj (máx 0.521 · 9.4× mediana) · 16.4% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `6904` vértices · `6666` faces · `13332` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.52, 2.52] (Δ5.04) · Y:[-8.31, -5.95] (Δ2.36) · Z:[-0.47, 2.40] (Δ2.87)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0553` · máxima `0.5215` (`9.43×` mediana) · **`16.42%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121212` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.42` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_622_albedo.png`
- **Média do Difuso Original:** `#9F5C2B` · RGB `[0.623, 0.361, 0.167]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.113, 0.195, 0.423]` → Godot: `Color(0.113, 0.195, 0.423, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/622
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/639298423/shoes_monk_strap_male.mhclo
  - **SHA-256 (`.mhclo`):** `cd0d962441eaed2a77cebe37672ce25eef24101fbf38452847405f7668378971`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/385999061/shoes_monk_strap_male.obj
  - **SHA-256 (`.obj`):** `0b116de3452d5f3c3219c078774ba44bf7462f1d4a73511aabd4b1a11a4ed695`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/678309882/shoes_monk_strap_male.mhmat
  - **SHA-256 (`.mhmat`):** `9de413e2e934f8c1d77cdbb0abd96aea96bdb419fe7382ada0262ba328a1c450`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/599809156/Shoes_Monk_Strap.png
  - **SHA-256 (difuso):** `f762a6399aff1596092e4654cfaca9894584ea626a1809f05f6c54f311de9ab0`

#### Acessório — Sagerfrog's Glasses 01 (`NID: 3331`)
- **Status do Target / Encaixe no Preview 3D:** **⚠ Distorção visível no preview** — 28.2% das arestas > 2× mediana após fit (malha irregular)
  - **Métricas Pós-Fit (metros):** BBox `0.15×0.04×0.16 m` · aresta med `0.67 cm` · máx `4.80 cm` · `>2×med: 28.22%` · penetração corpo `0%` · tris degenerados `3.58%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** spamrakuen · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — Arestas gigantes no .obj (máx 0.420 · 16.4× mediana) · 42.5% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `660` vértices · `642` faces · `1284` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.73, 0.73] (Δ1.47) · Y:[7.07, 7.46] (Δ0.39) · Z:[0.07, 1.49] (Δ1.42)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0257` · máxima `0.4204` (`16.35×` mediana) · **`42.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FFC0CB` (Tint Multiplicativo)
- **Material / Textura IA:** `glass` · Rugosidade `0.08` · Metálico `0.05` · Transmissão `0.85` · IOR `1.52`
- **Média do Difuso Original:** `#79726E` · RGB `[0.475, 0.448, 0.433]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[2.103, 1.681, 1.837]` → Godot: `Color(2.103, 1.681, 1.837, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3331
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/1148000986/Sagerfrog's_Glasses_01.mhclo
  - **SHA-256 (`.mhclo`):** `8a99da6ffbfb1db87c1c077f3d490980cf408a3ed0267939386aa09ef64f0c48`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/1826624191/Sagerfrog's_Glasses_01.obj
  - **SHA-256 (`.obj`):** `fa28001ce1eccbc099d6bfc6898dcd05a1a0160e7816b4325bd3f4c1c1d3108c`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/1837743221/Sagerfrog's_Glasses_01.mhmat
  - **SHA-256 (`.mhmat`):** `1fc4e6a5d400ccbed43615169a23e0b471cbd57e8a60e2dcba84cda6e7b014c4`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/1881907640/Sagerfrog's_Glasses_01.png
  - **SHA-256 (difuso):** `abdffba05114cdcaa040809dbe800d54b9de17af192ea4a9efefd5537fdc102f`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`28.447 tris`** (`16.058` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+18.447 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | 204 | 200 | **400** | 4.0% | Manter `1.00` (sem decimate) |
| Elvs Short Daisy Hair1 | `1860` | 2692 | 3571 | **3571** | 35.7% | `ratio = 0.32` (→ ~1143 tris) |
| Sleeveless Shirt | `440` | 1657 | 1568 | **3136** | 31.4% | `ratio = 0.32` (→ ~1004 tris) |
| Elvs Male Boho bottom1 | `1809` | 1201 | 1166 | **2332** | 23.3% | `ratio = 0.32` (→ ~746 tris) |
| MMA/Fighting gloves | `95` | 2740 | 2196 | **4392** | 43.9% | `ratio = 0.32` (→ ~1405 tris) |
| Shoes Monk Strap male | `622` | 6904 | 6666 | **13332** | 133.3% | `ratio = 0.32` (→ ~4266 tris) |
| Sagerfrog's Glasses 01 | `3331` | 660 | 642 | **1284** | 12.8% | `ratio = 0.32` (→ ~411 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

_Nenhum acessório extra cadastrado neste projeto._

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `female` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `0.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.73` | Macro Slider | `macrodetails-height/Height` | `0.491 (173 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.28` | Macro Slider | `macrodetails-universal/Muscle` | `0.280` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.2` | Macro Slider | `macrodetails-universal/Weight` | `0.350` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.5` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.500` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.05` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.555 (delta 0.18)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `0.86` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `-0.500` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `0.7` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `-1.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.7` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.857` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.9` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.357` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.8` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.571` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.000` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.92` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.267` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `0.95` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `-0.167` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `0.98` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `-0.080` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `0.98` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `-0.080` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.000` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `0.95` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `-0.179` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `1` | Target (.target) | `head/head-scale-decr|incr` | `0.000` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.95` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.200` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.65` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-1.000` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.58` | Target (.target) | `head/head-angular-in|out` | `0.160` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `0.98` | Target (.target) | `chin/chin-height-decr|incr` | `-0.057` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.78` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.594` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.55` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.550` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.5` | Target (.target) | `forehead/forehead-trans-forward` | `0.150` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `1.08` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `0.145` | Escala da órbita e globo ocular |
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
| Comprimento do Nariz | `nose_length` | `0.92` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.229` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.9` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.286` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `1` | Target (.target) | `nose/nose-hump-decr|incr` | `1.000` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.000` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `1.05` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `0.111` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.1` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.5` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.6` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.00` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.15` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `28°` · Elevação `32°` · Intensidade `1.15` · Cor `#FFF6EA` · Ambiente `0.42`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-23T01:42:08.013Z",
  "fit_validation_summary": {
    "total_equipped": 7,
    "fit_ok_count": 6,
    "distorted_count": 1,
    "suspicious_source_mesh_count": 2,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 7
    },
    "distorted_assets": [
      {
        "nid": 3331,
        "title": "Sagerfrog's Glasses 01",
        "status": "distorcao_visivel",
        "severity": "warning",
        "reasons": [
          "28.2% das arestas > 2× mediana após fit (malha irregular)"
        ]
      }
    ]
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 28447,
    "total_asset_verts": 16058,
    "within_budget": false,
    "suggested_decimate_ratio": 0.32
  },
  "character": {
    "project_id": "proj_1797988563053",
    "name": "LUCRECIA-VASQUEZ",
    "gender": "female",
    "gender_label_pt": "Mulher",
    "art_style": "realistic",
    "style_family": "realistic",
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
    "skin_hex": "#E9C3AE",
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
        "hex": "#520387"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#520387"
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
      "nid": 1860,
      "name": "Elvs Short Daisy Hair1",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 2692,
        "faceCount": 3571,
        "triCount": 3571,
        "edgeCount": 6234,
        "bbox": {
          "min": [
            -1.337,
            5.026,
            -1.145
          ],
          "max": [
            1.25,
            8.014,
            1.522
          ],
          "size": [
            2.587,
            2.989,
            2.667
          ]
        },
        "medianEdgeLength": 0.131,
        "maxEdgeLength": 0.3735,
        "longEdgeRatioPct": 6.43,
        "maxToMedianRatio": 2.85,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "chosen_color_hex": "#280042",
      "multiplicative_tint_rgb": [
        0.266,
        0,
        0.739
      ],
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo curto lustroso em tom roxo escuro (#280042) com mechas e luzes em azul claro (#60A5FA), apresentando brilho acetinado e fios definidos.",
        "baseColorHex": "#280042",
        "secondaryColorHex": "#120021",
        "accentColorHex": "#60A5FA",
        "roughness": 0.35,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.4,
        "sheen": 0.8,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "anime_manga",
        "emblemArtBrief": "Cabelo lustroso roxo escuro com luzes azul claras",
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
        "prompt": "Cabelo lustroso roxo escuro com luzes azul claras"
      },
      "exported_texture_path": "textures/mh_assets/asset_1860_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "dd6bb3ddc018ce9a99618f5ea547e56d4ea3cfbe335c017aaeeeac71977f4754",
        "obj": "1efa3a6654ca2fa3cabad70540b7f438a8e543569b2c05ca0bb328715dbe3bc7",
        "mhmat": "b833decb13d5e313f428e939b2310a1bb0c9e125e84dfb8631552d826cdf7c02",
        "diffuse": "a434a5b22dfaf8e658742ce1e91a531e4e626a868731c37fb04c2fcb60d3ae9c"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1860",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/654624071/elvs_short_daisyh1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/420382550/elvs_short_daisyh1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/221970595/elvs_short_daisyh1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/268116654/daisyhair1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1281882371/elvs_short_daisyh1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1709012528/shortdaisy_opill.png"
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
            1.619,
            0.119
          ],
          "max": [
            0.057,
            1.638,
            0.152
          ],
          "size": [
            0.114,
            0.019,
            0.033
          ]
        },
        "fitted_median_edge_m": 0.0033,
        "fitted_max_edge_m": 0.0057,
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
      "chosen_color_hex": "#280042",
      "diffuse_avg_hex": "#808080",
      "diffuse_avg_rgb": [
        0.502,
        0.502,
        0.502
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.313,
        0,
        0.516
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
      "nid": 1860,
      "name": "Elvs Short Daisy Hair1",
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
            -0.143,
            1.428,
            -0.114
          ],
          "max": [
            0.133,
            1.747,
            0.163
          ],
          "size": [
            0.276,
            0.319,
            0.277
          ]
        },
        "fitted_median_edge_m": 0.0145,
        "fitted_max_edge_m": 0.0396,
        "fitted_long_edge_pct": 6.07,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2692,
        "faces": 3571,
        "triangles": 3571,
        "edges": 6234,
        "bbox_obj_units": {
          "min": [
            -1.337,
            5.026,
            -1.145
          ],
          "max": [
            1.25,
            8.014,
            1.522
          ],
          "size": [
            2.587,
            2.989,
            2.667
          ]
        },
        "median_edge_length": 0.131,
        "max_edge_length": 0.3735,
        "long_edge_ratio_pct_over_2x_median": 6.43,
        "max_to_median_ratio": 2.85,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#280042",
      "diffuse_avg_hex": "#966C59",
      "diffuse_avg_rgb": [
        0.59,
        0.423,
        0.35
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.266,
        0,
        0.739
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo curto lustroso em tom roxo escuro (#280042) com mechas e luzes em azul claro (#60A5FA), apresentando brilho acetinado e fios definidos.",
        "baseColorHex": "#280042",
        "secondaryColorHex": "#120021",
        "accentColorHex": "#60A5FA",
        "roughness": 0.35,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.4,
        "sheen": 0.8,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "anime_manga",
        "emblemArtBrief": "Cabelo lustroso roxo escuro com luzes azul claras",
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
        "prompt": "Cabelo lustroso roxo escuro com luzes azul claras"
      },
      "exported_texture_path": "textures/mh_assets/asset_1860_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "dd6bb3ddc018ce9a99618f5ea547e56d4ea3cfbe335c017aaeeeac71977f4754",
        "obj": "1efa3a6654ca2fa3cabad70540b7f438a8e543569b2c05ca0bb328715dbe3bc7",
        "mhmat": "b833decb13d5e313f428e939b2310a1bb0c9e125e84dfb8631552d826cdf7c02",
        "diffuse": "a434a5b22dfaf8e658742ce1e91a531e4e626a868731c37fb04c2fcb60d3ae9c"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1860",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/654624071/elvs_short_daisyh1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/420382550/elvs_short_daisyh1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/221970595/elvs_short_daisyh1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/268116654/daisyhair1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1281882371/elvs_short_daisyh1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1709012528/shortdaisy_opill.png"
      }
    },
    {
      "nid": 440,
      "name": "Sleeveless Shirt",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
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
            -0.153,
            0.93,
            -0.063
          ],
          "max": [
            0.154,
            1.503,
            0.179
          ],
          "size": [
            0.307,
            0.573,
            0.241
          ]
        },
        "fitted_median_edge_m": 0.0177,
        "fitted_max_edge_m": 0.0628,
        "fitted_long_edge_pct": 2.57,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1657,
        "faces": 1568,
        "triangles": 3136,
        "edges": 3216,
        "bbox_obj_units": {
          "min": [
            -1.503,
            0.355,
            -0.652
          ],
          "max": [
            1.503,
            5.715,
            1.67
          ],
          "size": [
            3.006,
            5.361,
            2.322
          ]
        },
        "median_edge_length": 0.1522,
        "max_edge_length": 0.5931,
        "long_edge_ratio_pct_over_2x_median": 1.96,
        "max_to_median_ratio": 3.9,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#F3B3C3",
      "diffuse_avg_hex": "#E8E7EB",
      "diffuse_avg_rgb": [
        0.909,
        0.907,
        0.92
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.048,
        0.774,
        0.831
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Camisa regata sem mangas feita em denim rosa claro desgastado, com trama twill visível, leve desbotamento e uma estampa urbana estilizada nas costas de uma câmera fotográfica com traços de monstrinho.",
        "baseColorHex": "#F3B3C3",
        "secondaryColorHex": "#D68A9E",
        "accentColorHex": "#332228",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.25,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 18,
        "wearAmount": 0.35,
        "hasCustomEmblem": true,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "A detailed streetwear graphic featuring a vintage camera transformed into a cute yet mischievous little monster character with sharp teeth on the lens bezel, bold outlines, halftone shading, and distressed screen print textures.",
        "emblemTitle": "FOCUS MONSTER",
        "emblemSubtitle": "CAPTURE THE CHAOS",
        "emblemPlacement": "back_center",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0.3,
        "emblemSvgMarkup": "<defs>\n    <!-- Gradients -->\n    <linearGradient id=\"metalGrad\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#222831\"/>\n      <stop offset=\"50%\" stop-color=\"#111318\"/>\n      <stop offset=\"100%\" stop-color=\"#090b10\"/>\n    </linearGradient>\n    <linearGradient id=\"lensGrad\" x1=\"0%\" y1=\"0%\" x2=\"0%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#ff0055\"/>\n      <stop offset=\"50%\" stop-color=\"#880022\"/>\n      <stop offset=\"100%\" stop-color=\"#090b10\"/>\n    </linearGradient>\n    <linearGradient id=\"cyanGlow\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#00f0ff\" stop-opacity=\"0.9\"/>\n      <stop offset=\"100%\" stop-color=\"#00f0ff\" stop-opacity=\"0\"/>\n    </linearGradient>\n    <linearGradient id=\"magentaGlow\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#ff0055\" stop-opacity=\"0.9\"/>\n      <stop offset=\"100%\" stop-color=\"#ff0055\" stop-opacity=\"0\"/>\n    </linearGradient>\n\n    <!-- Halftone Pattern -->\n    <pattern id=\"halftone\" x=\"0\" y=\"0\" width=\"8\" height=\"8\" patternUnits=\"userSpaceOnUse\">\n      <circle cx=\"2\" cy=\"2\" r=\"1.5\" fill=\"#090b10\" opacity=\"0.3\"/>\n      <circle cx=\"6\" cy=\"6\" r=\"1.5\" fill=\"#090b10\" opacity=\"0.3\"/>\n    </pattern>\n\n    <!-- Hazard Stripes Pattern -->\n    <pattern id=\"hazard\" x=\"0\" y=\"0\" width=\"20\" height=\"20\" patternUnits=\"userSpaceOnUse\" patternTransform=\"rotate(45)\">\n      <rect x=\"0\" y=\"0\" width=\"10\" height=\"20\" fill=\"#ffcc00\"/>\n      <rect x=\"10\" y=\"0\" width=\"10\" height=\"20\" fill=\"#090b10\"/>\n    </pattern>\n\n    <!-- Grunge / Distress Filter (Simulated via SVG primitive paths if needed, or clean vector shards) -->\n  </defs>\n\n  <!-- BACKGROUND &amp; FRAMING ELEMENTS (Techwear / Cyberpunk Grid) -->\n  <g id=\"cyber-grid\" opacity=\"0.15\">\n    <line x1=\"32\" y1=\"0\" x2=\"32\" y2=\"512\" stroke=\"#090b10\" stroke-width=\"1\" stroke-dasharray=\"4 4\"/>\n    <line x1=\"480\" y1=\"0\" x2=\"480\" y2=\"512\" stroke=\"#090b10\" stroke-width=\"1\" stroke-dasharray=\"4 4\"/>\n    <line x1=\"0\" y1=\"96\" x2=\"512\" y2=\"96\" stroke=\"#090b10\" stroke-width=\"1\"/>\n    <line x1=\"0\" y1=\"420\" x2=\"512\" y2=\"420\" stroke=\"#090b10\" stroke-width=\"1\"/>\n  </g>\n\n  <!-- Hazard Stripe Accents -->\n  <polygon points=\"40,420 80,420 60,440 20,440\" fill=\"url(#hazard)\"/>\n  <polygon points=\"472,420 432,420 452,440 492,440\" fill=\"url(#hazard)\"/>\n\n  <!-- Glitch / Offset Shadows (Cyan &amp; Magenta shifts) -->\n  <g id=\"glitch-offset\" transform=\"translate(4, -3)\" opacity=\"0.8\">\n    <!-- Camera Body Offset Silhouette -->\n    <rect x=\"120\" y=\"150\" width=\"272\" height=\"180\" rx=\"24\" fill=\"none\" stroke=\"#00f0ff\" stroke-width=\"6\"/>\n  </g>\n  <g id=\"glitch-offset-2\" transform=\"translate(-4, 3)\" opacity=\"0.8\">\n    <rect x=\"120\" y=\"150\" width=\"272\" height=\"180\" rx=\"24\" fill=\"none\" stroke=\"#ff0055\" stroke-width=\"6\"/>\n  </g>\n\n  <!-- MAIN ILLUSTRATION: MONSTER CAMERA -->\n  <g id=\"monster-camera\">\n    <!-- Camera Strap Rings -->\n    <circle cx=\"106\" cy=\"200\" r=\"10\" fill=\"#111318\" stroke=\"#090b10\" stroke-width=\"4\"/>\n    <circle cx=\"406\" cy=\"200\" r=\"10\" fill=\"#111318\" stroke=\"#090b10\" stroke-width=\"4\"/>\n    <path d=\"M106 190 L80 140 L120 140 Z\" fill=\"#090b10\"/>\n    <path d=\"M406 190 L432 140 L392 140 Z\" fill=\"#090b10\"/>\n\n    <!-- Main Body Base -->\n    <rect x=\"110\" y=\"140\" width=\"292\" height=\"200\" rx=\"28\" fill=\"url(#metalGrad)\" stroke=\"#090b10\" stroke-width=\"8\"/>\n\n    <!-- Halftone Texture Overlay on Body -->\n    <rect x=\"114\" y=\"144\" width=\"284\" height=\"192\" rx=\"24\" fill=\"url(#halftone)\" pointer-events=\"none\"/>\n\n    <!-- Top Plate Details / Dials -->\n    <path d=\"M150 140 L150 120 L220 120 L220 140 Z\" fill=\"#1f2430\" stroke=\"#090b10\" stroke-width=\"6\"/>\n    <rect x=\"310\" y=\"116\" width=\"50\" height=\"24\" rx=\"4\" fill=\"#1f2430\" stroke=\"#090b10\" stroke-width=\"6\"/>\n    <circle cx=\"335\" cy=\"116\" r=\"8\" fill=\"#ff0055\"/>\n    \n    <!-- Viewfinder / Monster Eyes (Top Center) -->\n    <rect x=\"220\" y=\"156\" width=\"72\" height=\"32\" rx=\"6\" fill=\"#090b10\"/>\n    <rect x=\"226\" y=\"162\" width=\"60\" height=\"20\" rx=\"4\" fill=\"#111318\"/>\n    <!-- Glowing Angry Eyes -->\n    <polygon points=\"236,178 250,168 260,178\" fill=\"#00f0ff\"/>\n    <polygon points=\"276,178 262,168 252,178\" fill=\"#00f0ff\"/>\n    <line x1=\"240\" y1=\"170\" x2=\"256\" y2=\"176\" stroke=\"#ff0055\" stroke-width=\"2\"/>\n    <line x1=\"272\" y1=\"170\" x2=\"256\" y2=\"176\" stroke=\"#ff0055\" stroke-width=\"2\"/>\n\n    <!-- Grip Texture Lines (Left &amp; Right sides) -->\n    <line x1=\"130\" y1=\"170\" x2=\"130\" y2=\"310\" stroke=\"#090b10\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n    <line x1=\"140\" y1=\"170\" x2=\"140\" y2=\"310\" stroke=\"#090b10\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n    <line x1=\"382\" y1=\"170\" x2=\"382\" y2=\"310\" stroke=\"#090b10\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n    <line x1=\"372\" y1=\"170\" x2=\"372\" y2=\"310\" stroke=\"#090b10\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n\n    <!-- FLASH UNIT -->\n    <rect x=\"160\" y=\"156\" width=\"48\" height=\"24\" rx=\"4\" fill=\"#090b10\"/>\n    <path d=\"M168 162 L192 162 L200 174 L160 174 Z\" fill=\"#ffcc00\" opacity=\"0.9\"/>\n    <line x1=\"170\" y1=\"168\" x2=\"190\" y2=\"168\" stroke=\"#090b10\" stroke-width=\"2\"/>\n\n    <!-- THE MONSTER LENS (Center Bezel + Sharp Teeth) -->\n    <!-- Outer Lens Ring Shading -->\n    <circle cx=\"256\" cy=\"250\" r=\"88\" fill=\"#090b10\"/>\n    <circle cx=\"256\" cy=\"250\" r=\"78\" fill=\"#1a1f2c\" stroke=\"#00f0ff\" stroke-width=\"3\"/>\n    <circle cx=\"256\" cy=\"250\" r=\"68\" fill=\"#111318\"/>\n\n    <!-- Sharp Triangle Teeth on Lens Bezel (Monster Jaw) -->\n    <g id=\"lens-teeth\" fill=\"#f5f5f5\" stroke=\"#090b10\" stroke-width=\"2\">\n      <!-- Top teeth -->\n      <polygon points=\"236,182 246,200 256,182\"/>\n      <polygon points=\"256,182 266,200 276,182\"/>\n      <!-- Bottom teeth -->\n      <polygon points=\"236,318 246,300 256,318\"/>\n      <polygon points=\"256,318 266,300 276,318\"/>\n      <!-- Left teeth -->\n      <polygon points=\"182,236 200,246 182,256\"/>\n      <!-- Right teeth -->\n      <polygon points=\"330,236 312,246 330,256\"/>\n      <!-- Diagonal teeth -->\n      <polygon points=\"202,202 218,218 206,224\"/>\n      <polygon points=\"310,202 294,218 306,224\"/>\n      <polygon points=\"202,298 218,282 206,276\"/>\n      <polygon points=\"310,298 294,282 306,276\"/>\n    </g>\n\n    <!-- Inner Lens Aperture / Eye Ball -->\n    <circle cx=\"256\" cy=\"250\" r=\"54\" fill=\"url(#lensGrad)\" stroke=\"#090b10\" stroke-width=\"4\"/>\n    <!-- Cyber Pupil / Crosshair -->\n    <circle cx=\"256\" cy=\"250\" r=\"24\" fill=\"#090b10\" stroke=\"#ff0055\" stroke-width=\"4\"/>\n    <circle cx=\"256\" cy=\"250\" r=\"8\" fill=\"#00f0ff\"/>\n    <line x1=\"256\" y1=\"210\" x2=\"256\" y2=\"290\" stroke=\"#00f0ff\" stroke-width=\"2\" opacity=\"0.7\"/>\n    <line x1=\"216\" y1=\"250\" x2=\"296\" y2=\"250\" stroke=\"#00f0ff\" stroke-width=\"2\" opacity=\"0.7\"/>\n\n    <!-- Drip / Slime Accent (Streetwear edge) -->\n    <path d=\"M220 318 C 220 338, 230 338, 230 318 Z\" fill=\"#ff0055\" stroke=\"#090b10\" stroke-width=\"2\"/>\n    <path d=\"M276 318 C 276 344, 290 344, 290 325 Z\" fill=\"#ff0055\" stroke=\"#090b10\" stroke-width=\"2\"/>\n  </g>\n\n  <!-- BRUTALIST GEOMETRIC FRAMING &amp; ACCENTS -->\n  <g id=\"framing-elements\">\n    <!-- Top-Left Corner Bracket -->\n    <path d=\"M32 70 L32 32 L96 32\" fill=\"none\" stroke=\"#090b10\" stroke-width=\"6\" stroke-linecap=\"square\"/>\n    <!-- Top-Right Corner Bracket -->\n    <path d=\"M480 70 L480 32 L416 32\" fill=\"none\" stroke=\"#090b10\" stroke-width=\"6\" stroke-linecap=\"square\"/>\n    <!-- Bottom-Left Corner Bracket -->\n    <path d=\"M32 442 L32 480 L96 480\" fill=\"none\" stroke=\"#090b10\" stroke-width=\"6\" stroke-linecap=\"square\"/>\n    <!-- Bottom-Right Corner Bracket -->\n    <path d=\"M480 442 L480 480 L416 480\" fill=\"none\" stroke=\"#090b10\" stroke-width=\"6\" stroke-linecap=\"square\"/>\n\n    <!-- Crosshair Markers -->\n    <circle cx=\"32\" cy=\"256\" r=\"4\" fill=\"#ff0055\"/>\n    <line x1=\"24\" y1=\"256\" x2=\"40\" y2=\"256\" stroke=\"#090b10\" stroke-width=\"2\"/>\n    <circle cx=\"480\" cy=\"256\" r=\"4\" fill=\"#ff0055\"/>\n    <line x1=\"472\" y1=\"256\" x2=\"488\" y2=\"256\" stroke=\"#090b10\" stroke-width=\"2\"/>\n\n    <!-- Micro Barcode &amp; Serial Number (Techwear detail) -->\n    <g transform=\"translate(160, 444)\">\n      <rect x=\"0\" y=\"0\" width=\"4\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"7\" y=\"0\" width=\"2\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"12\" y=\"0\" width=\"6\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"21\" y=\"0\" width=\"3\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"27\" y=\"0\" width=\"5\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"35\" y=\"0\" width=\"2\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"40\" y=\"0\" width=\"8\" height=\"18\" fill=\"#090b10\"/>\n      <rect x=\"51\" y=\"0\" width=\"3\" height=\"18\" fill=\"#090b10\"/>\n      <text x=\"60\" y=\"14\" font-family=\"Courier New, monospace\" font-size=\"12\" font-weight=\"bold\" fill=\"#090b10\">SYS_990//FCS</text>\n    </g>\n  </g>\n\n  <!-- BOLD TYPOGRAPHY -->\n  <g id=\"typography\">\n    <!-- SUBTITLE: CAPTURE THE CHAOS (Top Banner) -->\n    <rect x=\"146\" y=\"52\" width=\"220\" height=\"22\" fill=\"#090b10\"/>\n    <text x=\"256\" y=\"68\" font-family=\"'Arial Black', Impact, sans-serif\" font-size=\"11\" font-weight=\"bold\" fill=\"#ffcc00\" text-anchor=\"middle\" letter-spacing=\"3\">CAPTURE THE CHAOS</text>\n\n    <!-- MAIN TITLE: FOCUS MONSTER (Bottom Heavyweight) -->\n    <!-- Glitch / Shadow Duplicate behind -->\n    <text x=\"258\" y=\"402\" font-family=\"Impact, 'Arial Black', sans-serif\" font-size=\"46\" font-style=\"italic\" fill=\"#00f0ff\" text-anchor=\"middle\" letter-spacing=\"2\">FOCUS MONSTER</text>\n    <text x=\"254\" y=\"398\" font-family=\"Impact, 'Arial Black', sans-serif\" font-size=\"46\" font-style=\"italic\" fill=\"#ff0055\" text-anchor=\"middle\" letter-spacing=\"2\">FOCUS MONSTER</text>\n    <!-- Primary Main Text -->\n    <text x=\"256\" y=\"400\" font-family=\"Impact, 'Arial Black', sans-serif\" font-size=\"46\" font-style=\"italic\" fill=\"#090b10\" text-anchor=\"middle\" letter-spacing=\"2\">FOCUS MONSTER</text>\n  </g>\n\n  <!-- FOREGROUND VECTORED DISTRESS / SLASH ACCENTS -->\n  <path d=\"M80 100 L110 80\" stroke=\"#ff0055\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n  <path d=\"M420 410 L440 390\" stroke=\"#00f0ff\" stroke-width=\"4\" stroke-linecap=\"round\"/>\n  <polygon points=\"90,360 100,350 105,365\" fill=\"#090b10\"/>\n  <polygon points=\"410,140 425,135 420,150\" fill=\"#090b10\"/>",
        "mode": "ai_generated",
        "prompt": "Camiseta jeans rosa claro desgastada, com logo de máquina fotográfica com cara de monstrinho"
      },
      "exported_texture_path": "textures/mh_assets/asset_440_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "3c0760583eaa28a7eaa53987b9ebd489594195abaf5d22a8462915da170b9e66",
        "obj": "2a710fd6bbad9fb10b5399c21c6f71c238b5b75d53da6bb6969a0c2db67c6c23",
        "mhmat": "85dadbf707209db61127bdd234b1c23c100e1803ff6fecca20e19200bc26b1af",
        "diffuse": "85cbc2133bc3600c70f10c4df261bbdece28ddcac28e0af390094274fc0c829e"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/440",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1858632351/sleeveless.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/136046795/sleeveless.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/88616659/sleeveless.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/90858468/sleeveless.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1000765993/sleeveless.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1855288714/sleeveless_example.jpg"
      }
    },
    {
      "nid": 1809,
      "name": "Elvs Male Boho bottom1",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 47,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.274,
            0.007,
            -0.102
          ],
          "max": [
            0.274,
            1.031,
            0.151
          ],
          "size": [
            0.549,
            1.024,
            0.253
          ]
        },
        "fitted_median_edge_m": 0.0338,
        "fitted_max_edge_m": 0.0754,
        "fitted_long_edge_pct": 0.6,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1201,
        "faces": 1166,
        "triangles": 2332,
        "edges": 2368,
        "bbox_obj_units": {
          "min": [
            -2.843,
            -7.974,
            -1.071
          ],
          "max": [
            2.843,
            2.199,
            1.479
          ],
          "size": [
            5.686,
            10.173,
            2.55
          ]
        },
        "median_edge_length": 0.3009,
        "max_edge_length": 0.5609,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.86,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#0E001F",
      "diffuse_avg_hex": "#21201F",
      "diffuse_avg_rgb": [
        0.128,
        0.126,
        0.121
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.428,
        0,
        1.005
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Calça social bicolor com listras verticais em preto e roxo escuro, acabamento em tecido alfaiataria fosco de alta qualidade PBR.",
        "baseColorHex": "#0E001F",
        "secondaryColorHex": "#121212",
        "accentColorHex": "#4A154B",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.15,
        "doubleSide": true,
        "weavePattern": "pinstripe",
        "patternScale": 16,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "Nenhum emblema customizado necessário para esta peça social de alfaiataria.",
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
        "prompt": "calça social bicolor: preta e roxo, com listras verticais"
      },
      "exported_texture_path": "textures/mh_assets/asset_1809_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "9f54162825892f95c053e0a2025ccbd5de6ae4030e6e63e970a4edc234ff9e55",
        "obj": "7d3c77def97408d19d10bde600e7e6cd43f0da19781b6a71a328ebaed8357cd1",
        "mhmat": "0fb9bb361c30e075153790d1477d6e6628a97e15087d6d339019fa4b27c70e13",
        "diffuse": "f8d408f5a03b31afa3083a6a627cba0fd2e21bbde2af4ebb0f451db364d108a0"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1809",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/907319669/mens_boho_bottom1elv.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1424972980/mens_boho_bottom1elv.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/886296014/mens_boho_bottom1elv.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1532333533/panttex1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/37353261/mens_boho_bottom1elv.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/2126213639/boho_opill.png"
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
            -0.51,
            0.971,
            0.122
          ],
          "max": [
            0.51,
            1.111,
            0.293
          ],
          "size": [
            1.019,
            0.14,
            0.17
          ]
        },
        "fitted_median_edge_m": 0.0067,
        "fitted_max_edge_m": 0.026,
        "fitted_long_edge_pct": 7.42,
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
      "chosen_color_hex": "#1A2536",
      "diffuse_avg_hex": "#9C99E6",
      "diffuse_avg_rgb": [
        0.612,
        0.6,
        0.903
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.167,
        0.242,
        0.234
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Luvas de luta em tecido denim escuro resistente, simulando a trama clássica de sarja azul índigo profundo com costuras reforçadas.",
        "baseColorHex": "#1A2536",
        "secondaryColorHex": "#0D131C",
        "accentColorHex": "#2D3E55",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 16,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "jeans escuro",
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
        "prompt": "jeans escuro"
      },
      "exported_texture_path": "textures/mh_assets/asset_95_albedo.png",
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
      "nid": 622,
      "name": "Shoes Monk Strap male",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Mindfront",
      "license": "CC-BY",
      "z_depth": 43,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.244,
            -0.025,
            -0.034
          ],
          "max": [
            0.244,
            0.235,
            0.232
          ],
          "size": [
            0.488,
            0.26,
            0.267
          ]
        },
        "fitted_median_edge_m": 0.0066,
        "fitted_max_edge_m": 0.0533,
        "fitted_long_edge_pct": 10.68,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0.05,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 6904,
        "faces": 6666,
        "triangles": 13332,
        "edges": 13560,
        "bbox_obj_units": {
          "min": [
            -2.521,
            -8.31,
            -0.466
          ],
          "max": [
            2.521,
            -5.952,
            2.399
          ],
          "size": [
            5.043,
            2.358,
            2.865
          ]
        },
        "median_edge_length": 0.0553,
        "max_edge_length": 0.5215,
        "long_edge_ratio_pct_over_2x_median": 16.42,
        "max_to_median_ratio": 9.43,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "Arestas gigantes no .obj (máx 0.521 · 9.4× mediana)",
          "16.4% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#121212",
      "diffuse_avg_hex": "#9F5C2B",
      "diffuse_avg_rgb": [
        0.623,
        0.361,
        0.167
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.113,
        0.195,
        0.423
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Couro preto clássico para calçados com textura de grão sutil, acabamento semi-fosco e reflexos controlados típicos de sapatos formais e elegantes.",
        "baseColorHex": "#121212",
        "secondaryColorHex": "#0A0A0A",
        "accentColorHex": "#262626",
        "roughness": 0.42,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.25,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 16,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "couro preto de sapato",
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
        "prompt": "couro preto de sapato"
      },
      "exported_texture_path": "textures/mh_assets/asset_622_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "cd0d962441eaed2a77cebe37672ce25eef24101fbf38452847405f7668378971",
        "obj": "0b116de3452d5f3c3219c078774ba44bf7462f1d4a73511aabd4b1a11a4ed695",
        "mhmat": "9de413e2e934f8c1d77cdbb0abd96aea96bdb419fe7382ada0262ba328a1c450",
        "diffuse": "f762a6399aff1596092e4654cfaca9894584ea626a1809f05f6c54f311de9ab0"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/622",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/639298423/shoes_monk_strap_male.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/385999061/shoes_monk_strap_male.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/678309882/shoes_monk_strap_male.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/599809156/Shoes_Monk_Strap.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1845028337/shoes_monk_strap_male.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1036019278/Shoes_Monk_Strap_PIC.png"
      }
    },
    {
      "nid": 3331,
      "name": "Sagerfrog's Glasses 01",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Accessory",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "spamrakuen",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "distorcao_visivel",
        "label_pt": "⚠ Distorção visível no preview",
        "severity": "warning",
        "reasons": [
          "28.2% das arestas > 2× mediana após fit (malha irregular)"
        ],
        "fitted_bbox_m": {
          "min": [
            -0.078,
            1.591,
            -0.001
          ],
          "max": [
            0.078,
            1.632,
            0.159
          ],
          "size": [
            0.155,
            0.041,
            0.16
          ]
        },
        "fitted_median_edge_m": 0.0067,
        "fitted_max_edge_m": 0.048,
        "fitted_long_edge_pct": 28.22,
        "penetration_pct": 0,
        "degenerate_tri_pct": 3.58,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 660,
        "faces": 642,
        "triangles": 1284,
        "edges": 1294,
        "bbox_obj_units": {
          "min": [
            -0.733,
            7.071,
            0.068
          ],
          "max": [
            0.733,
            7.464,
            1.488
          ],
          "size": [
            1.465,
            0.393,
            1.42
          ]
        },
        "median_edge_length": 0.0257,
        "max_edge_length": 0.4204,
        "long_edge_ratio_pct_over_2x_median": 42.5,
        "max_to_median_ratio": 16.35,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "Arestas gigantes no .obj (máx 0.420 · 16.4× mediana)",
          "42.5% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#FFC0CB",
      "diffuse_avg_hex": "#79726E",
      "diffuse_avg_rgb": [
        0.475,
        0.448,
        0.433
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        2.103,
        1.681,
        1.837
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "glass",
        "summaryPt": "Material de vidro transparente com transmissão luminosa e leves reflexos em tom rosa, adequado para lentes de óculos.",
        "baseColorHex": "#FFC0CB",
        "secondaryColorHex": "#FFE4E1",
        "accentColorHex": "#FF69B4",
        "roughness": 0.08,
        "metalness": 0.05,
        "transmission": 0.85,
        "ior": 1.52,
        "opacity": 0.45,
        "clearcoat": 1,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "tinted_glass_gradient",
        "patternScale": 10,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "No custom emblem needed for clear optical lenses.",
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
        "prompt": "vidro transparente com leves reflexos rosas"
      },
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "8a99da6ffbfb1db87c1c077f3d490980cf408a3ed0267939386aa09ef64f0c48",
        "obj": "fa28001ce1eccbc099d6bfc6898dcd05a1a0160e7816b4325bd3f4c1c1d3108c",
        "mhmat": "1fc4e6a5d400ccbed43615169a23e0b471cbd57e8a60e2dcba84cda6e7b014c4",
        "diffuse": "abdffba05114cdcaa040809dbe800d54b9de17af192ea4a9efefd5537fdc102f"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3331",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1148000986/Sagerfrog's_Glasses_01.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1826624191/Sagerfrog's_Glasses_01.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1837743221/Sagerfrog's_Glasses_01.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1881907640/Sagerfrog's_Glasses_01.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1074100673/thumb01.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1144418402/01.png"
      }
    }
  ],
  "project_accessories": [],
  "morphology_studio": {
    "gender": "female",
    "height_m": 1.73,
    "head_scale": 1,
    "neck_length": 1,
    "neck_thickness": 0.95,
    "shoulder_width": 0.86,
    "chest_volume": 0.7,
    "bust_volume": 0.5,
    "waist_width": 0.7,
    "hip_width": 0.9,
    "glute_volume": 0.8,
    "arm_length": 1,
    "arm_thickness": 0.92,
    "leg_length": 1.05,
    "leg_thickness": 0.95,
    "hand_scale": 0.98,
    "foot_scale": 0.98,
    "muscle_definition": 0.28,
    "body_fat": 0.2,
    "posture_slouch": 0.1,
    "face_width": 0.95,
    "jaw_width": 0.65,
    "jaw_sharpness": 0.58,
    "chin_length": 0.98,
    "cheekbone_prominence": 0.78,
    "cheek_hollow": 0.55,
    "brow_ridge": 0.5,
    "eye_size": 1.08,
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
    "nose_length": 0.92,
    "nose_width": 0.9,
    "nose_bridge": 1,
    "mouth_width": 1,
    "lip_fullness": 1.05,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#E9C3AE",
    "hair_hex": "#4C1C22",
    "hair_accent_hex": "#6E2833",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 1.1,
    "eye_left_hex": "#520387",
    "eye_right_hex": "#520387",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "grey_steel_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#222222",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0,
    "eyeliner_intensity": 0.6,
    "noir_ink_crevice": 0.5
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
      "studio_value": 1.73,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.491 (173 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.28,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.280"
    },
    {
      "studio_key": "body_fat",
      "studio_value": 0.2,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.350"
    },
    {
      "studio_key": "bust_volume",
      "studio_value": 0.5,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.500"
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
      "studio_value": 0.86,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "-0.500"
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
      "studio_value": 0.7,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.857"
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
      "studio_value": 0.8,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.571"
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
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.267"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "-0.167"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "-0.080"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "-0.080"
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
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "-0.179"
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
      "studio_value": 0.65,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-1.000"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.58,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.160"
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
      "studio_value": 0.78,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.594"
    },
    {
      "studio_key": "cheek_hollow",
      "studio_value": 0.55,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-inner-decr + r-cheek-inner-decr",
      "mpfb_value": "-0.550"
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
      "studio_value": 1.08,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "0.145"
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
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.229"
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
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "0.000"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "0.111"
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
      "studio_value": 0.5,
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
      "studio_value": 0.6,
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
    "smile": 0.15,
    "frown_anger": 0,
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em lucrecia_vasquez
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
