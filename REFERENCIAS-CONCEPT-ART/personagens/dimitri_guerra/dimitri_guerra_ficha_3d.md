# Ficha Técnica Verificável — DIMITRI-GUERRA

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> [!WARNING]
> **⚠ DISTORÇÃO VISÍVEL NO PREVIEW 3D (3 de 6 peças):** As peças abaixo apresentaram distorção geométrica ao aplicar o fit baricêntrico `.mhclo` no viewport 3D (mantidas por escolha manual do usuário):
> - **Hairstyle Curly 2 (alpha 7 adaptation)** (`NID: 477` · basemesh informativo: `hm08`): Malha esticada no encaixe (aresta máx 22.5 cm · 5.9× mediana) · 15.4% das arestas > 2× mediana após fit (malha irregular)
> - **Elvs Male Trench Coat1** (`NID: 1815` · basemesh informativo: `hm08`): 17.0% das arestas > 2× mediana após fit (malha irregular)
> - **Elvs Male trouser with Chain1** (`NID: 1805` · basemesh informativo: `hm08`): Malha esticada no encaixe (aresta máx 7.1 cm · 30.3× mediana) · 36.0% das arestas > 2× mediana após fit (malha irregular)

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | DIMITRI-GUERRA |
| **Código do Projeto** | `proj_1797778010029` |
| **Gênero do Modelo** | **Homem** (`male`) · MPFB2 `Gender = 1.00` |
| **Altura Total** | 1.83 m (183 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `noir_comic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#D8A988` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#22252B` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-20T17:12:29.053Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** **Sim** (materiais independentes para `eye_l` e `eye_r`)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `brown_dark_eye.png` / `brown_dark_eye.mhmat` | `#4C3628` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials02` | `gold_predator_eye.png` / `gold_predator_eye.mhmat` | `#EAB308` | `52%` | `245 px` |

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Hairstyle Curly 2 (alpha 7 adaptation)
- **Código (MakeHuman NID):** `477`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **⚠ Distorção visível no preview** — Malha esticada no encaixe (aresta máx 22.5 cm · 5.9× mediana) · 15.4% das arestas > 2× mediana após fit (malha irregular)
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — Arestas gigantes no .obj (máx 1.682 · 5.6× mediana)
- **Autor:** punkduck
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `3266` vértices · `3013` faces · `6026` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.70, 1.78] (Δ3.48) · Y:[3.52, 8.30] (Δ4.78) · Z:[-1.46, 1.97] (Δ3.44)
  - **Arestas (`.obj`):** mediana `0.3003` · máxima `1.682` (`5.6×` mediana) · **`10.64%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#928B8B` (Tint Multiplicativo)
- **Média do Difuso Original:** `#252422` · RGB `[0.143, 0.14, 0.134]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[3.993, 3.882, 4]` → `Color(3.993, 3.882, 4.000, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/477
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1674271247/curly2.mhclo · SHA-256: `da1d4bd71b937b131c5d8efc15de260b538ec09f8686bbcde818518da8fe5619`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1020309784/curly2.obj · SHA-256: `3c6e35022e4071defdc1b9a5513d91a737673f0901af0dac9d5e2f4dbc00c65e`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/980749537/curly2.mhmat · SHA-256: `0ac1e578fc4c20c7909e52135a5a917ad3b347a7cbc7bdcd67131d8458b1a492`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1066611944/curly2.png · SHA-256: `f881458e3f0b173b344fc873e3dde75099645ec35cf334dd7b3d87ebdeb5e757`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Cabelo / Penteado | Hairstyle Curly 2 (alpha 7 adaptation) | `477` | `hm08` | **⚠ Distorção visível no preview** | ⚠ malha suspeita — testar no preview | punkduck | CC-BY | `6026` | `#928B8B` | `[3.993, 3.882, 4]` |
| Casaco / Jaqueta | Elvs Male Trench Coat1 | `1815` | `hm08` | **⚠ Distorção visível no preview** | ⚠ malha suspeita — testar no preview | Elvaerwyn | CC-BY | `19924` | `#181B22` | `[0.147, 0.25, 0.459]` |
| Calça / Saia | Elvs Male trouser with Chain1 | `1805` | `hm08` | **⚠ Distorção visível no preview** | ⚠ malha suspeita — testar no preview | Elvaerwyn | CC-BY | `14484` | `#2E3440` | `[0.82, 0.885, 0.972]` |
| Calçado / Botas | Ankle Boots Male | `1743` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | MargaretToigo | CC0 | `4120` | `#4A3428` | `[0.901, 0.691, 0.58]` |
| Blusa / Camisa | Male Crude T-Shirt | `1416` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC0 | `2068` | `#E5E7EB` | `[1.386, 1.398, 1.423]` |
| Barba / Bigode | Faun beard | `2356` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC0 | `10432` | `#928B8B` | `[3.06, 4, 4]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Casaco / Jaqueta — Elvs Male Trench Coat1 (`NID: 1815`)
- **Status do Target / Encaixe no Preview 3D:** **⚠ Distorção visível no preview** — 17.0% das arestas > 2× mediana após fit (malha irregular)
  - **Métricas Pós-Fit (metros):** BBox `1.19×1.43×0.50 m` · aresta med `2.26 cm` · máx `8.65 cm` · `>2×med: 16.97%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `61`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 19.0% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `10127` vértices · `9962` faces · `19924` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-7.39, 7.40] (Δ14.78) · Y:[-6.52, 6.94] (Δ13.46) · Z:[-2.56, 1.72] (Δ4.28)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1739` · máxima `0.6236` (`3.59×` mediana) · **`19.01%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Média do Difuso Original:** `#A36C4A` · RGB `[0.639, 0.424, 0.29]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.147, 0.25, 0.459]` → Godot: `Color(0.147, 0.250, 0.459, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1815
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1210216429/mens_trench_coat_elv1.mhclo
  - **SHA-256 (`.mhclo`):** `b5786c05b0e62730199bc59d79c7d45b9be408f760bb274d6637ccaf3f03e029`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/2708597/mens_trench_coat_elv1.obj
  - **SHA-256 (`.obj`):** `de7472d3bd1eed8098d28432daf432477a742991531f6aa83877c5e83f256f99`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1771718739/mens_trench_coat_elv1.mhmat
  - **SHA-256 (`.mhmat`):** `ffb8728dc6859d33a9497e0e54ff384213710f263521ca7819cddba7afeffde5`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/333012365/trench1.jpg
  - **SHA-256 (difuso):** `e6f24008b08632d8922fcddbcd24a507ade7511e990e3fb4c92abd9f3c31fae3`

#### Calça / Saia — Elvs Male trouser with Chain1 (`NID: 1805`)
- **Status do Target / Encaixe no Preview 3D:** **⚠ Distorção visível no preview** — Malha esticada no encaixe (aresta máx 7.1 cm · 30.3× mediana) · 36.0% das arestas > 2× mediana após fit (malha irregular)
  - **Métricas Pós-Fit (metros):** BBox `0.56×1.09×0.28 m` · aresta med `0.23 cm` · máx `7.10 cm` · `>2×med: 35.97%` · penetração corpo `0.72%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — Arestas gigantes no .obj (máx 0.641 · 31.6× mediana) · 35.1% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `7505` vértices · `7242` faces · `14484` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.61, 2.73] (Δ5.35) · Y:[-8.04, 2.37] (Δ10.40) · Z:[-1.07, 1.68] (Δ2.75)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0203` · máxima `0.6408` (`31.64×` mediana) · **`35.08%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#2E3440` (Tint Multiplicativo)
- **Média do Difuso Original:** `#383B42` · RGB `[0.22, 0.23, 0.258]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.82, 0.885, 0.972]` → Godot: `Color(0.820, 0.885, 0.972, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1805
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/2028500718/mens_trouser_f_elv_chr.mhclo
  - **SHA-256 (`.mhclo`):** `013e4d633a0a1656a376c418f109e0fa0cde360692142019359d023dc4289fe8`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/453919178/mens_trouser_f_elv_chr.obj
  - **SHA-256 (`.obj`):** `b3ab3bea10f967564e3fa5e4975abfd5d9f8782dc920d59f7530cf4405b3a499`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1533486617/mens_trouser_f_elv_chr.mhmat
  - **SHA-256 (`.mhmat`):** `ded7fcf4644dddc10d3c5019a8b56890889b422f22d1a4b1edef5a411e2fd955`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1261520033/trousertex3.png
  - **SHA-256 (difuso):** `27d38060e8ff3f0e35c4d1b462c77065f36257cb05d21f0eb6bbdabf83bd1b92`

#### Calçado / Botas — Ankle Boots Male (`NID: 1743`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.55×0.21×0.32 m` · aresta med `1.46 cm` · máx `6.48 cm` · `>2×med: 11.62%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** MargaretToigo · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 16.9% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `2084` vértices · `2060` faces · `4120` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.60, 2.60] (Δ5.20) · Y:[-8.33, -6.41] (Δ1.92) · Z:[-0.53, 2.47] (Δ3.00)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1112` · máxima `0.514` (`4.62×` mediana) · **`16.95%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#4A3428` (Tint Multiplicativo)
- **Média do Difuso Original:** `#524B45` · RGB `[0.322, 0.295, 0.271]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.901, 0.691, 0.58]` → Godot: `Color(0.901, 0.691, 0.580, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1743
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/720949648/boots_ankle_male.mhclo
  - **SHA-256 (`.mhclo`):** `0143dbcfdac444a42af339bcc65352af8ad6d8d2519457aa1aff89a639dd554a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1391865318/boots_ankle_male.obj
  - **SHA-256 (`.obj`):** `b23f306d072e5ec89b5958242111e647a76db374a8ff219b006010ff2e504294`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1532475373/boots_ankle_male.mhmat
  - **SHA-256 (`.mhmat`):** `0731fd75bc7333f83010e64d9d5ff7441a0067bc79e3baf489f9ec7abcb47aba`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1408591338/BootsAnkleM.png
  - **SHA-256 (difuso):** `0e476df27c5ddebca2c55ce889abd46387ba405f34833de81db466d1a4b1ca5b`

#### Blusa / Camisa — Male Crude T-Shirt (`NID: 1416`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.67×0.55×0.29 m` · aresta med `2.78 cm` · máx `6.67 cm` · `>2×med: 1.68%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1095` vértices · `1034` faces · `2068` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.82, 2.82] (Δ5.64) · Y:[1.43, 6.70] (Δ5.27) · Z:[-0.95, 1.55] (Δ2.50)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2224` · máxima `0.5742` (`2.58×` mediana) · **`1.55%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#E5E7EB` (Tint Multiplicativo)
- **Média do Difuso Original:** `#A5A5A5` · RGB `[0.648, 0.648, 0.648]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[1.386, 1.398, 1.423]` → Godot: `Color(1.386, 1.398, 1.423, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1416
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/2033440468/crude_male_shirt.mhclo
  - **SHA-256 (`.mhclo`):** `64dd3e6e2fbba39cc792854e0ae3e2c4829a37fa4e4b690f463c2956476294da`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/625014045/crude_male_shirt.obj
  - **SHA-256 (`.obj`):** `3389b981a826396213cce2e69f40b3d9eca6cdfadcfcbee2774acb1dfb322fa7`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/127542452/crude_male_shirt.mhmat
  - **SHA-256 (`.mhmat`):** `4e456f7b85ff3023b2ec3b4ed58b0ccceac621f3a02f4887d04eaa2a781b229a`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1503043568/crude_male_tex.png
  - **SHA-256 (difuso):** `0704c69ec9ebaf4a9ab0ba04a103a9350939971ca8222f130f4e3defecdc2231`

#### Barba / Bigode — Faun beard (`NID: 2356`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.14×0.09×0.11 m` · aresta med `0.23 cm` · máx `1.07 cm` · `>2×med: 3.01%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `5218` vértices · `5216` faces · `10432` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.67, 0.67] (Δ1.34) · Y:[6.90, 7.77] (Δ0.87) · Z:[0.55, 1.59] (Δ1.04)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0199` · máxima `0.1021` (`5.12×` mediana) · **`2.78%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#928B8B` (Tint Multiplicativo)
- **Média do Difuso Original:** `#300900` · RGB `[0.187, 0.034, 0]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[3.06, 4, 4]` → Godot: `Color(3.060, 4.000, 4.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2356
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1599606850/faun_beard.mhclo
  - **SHA-256 (`.mhclo`):** `a13f5810f1dbf6c18146a1107758bb6b4fd10b9cac1c8106afea43bd384bca0a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1565254240/faun_beard.obj
  - **SHA-256 (`.obj`):** `a4724d225b813d31aa98846541cff8002e7c4d311ecd6abcc83ef4fcc3141084`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1528772984/faun_beard.mhmat
  - **SHA-256 (`.mhmat`):** `c070de4e8bcc0bcdbdcca35d9503d1d7378bf9aeeef69b67a9c7d7878027bba4`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/22363408/brown.png
  - **SHA-256 (difuso):** `74e9328fc5dc5149c3cb3b0deac362a6cc15738bd81fd9a053f14debcaa28543`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`57.054 tris`** (`29.295` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+47.054 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Hairstyle Curly 2 (alpha 7 adaptation) | `477` | 3266 | 3013 | **6026** | 60.3% | `ratio = 0.16` (→ ~964 tris) |
| Elvs Male Trench Coat1 | `1815` | 10127 | 9962 | **19924** | 199.2% | `ratio = 0.16` (→ ~3188 tris) |
| Elvs Male trouser with Chain1 | `1805` | 7505 | 7242 | **14484** | 144.8% | `ratio = 0.16` (→ ~2317 tris) |
| Ankle Boots Male | `1743` | 2084 | 2060 | **4120** | 41.2% | `ratio = 0.16` (→ ~659 tris) |
| Male Crude T-Shirt | `1416` | 1095 | 1034 | **2068** | 20.7% | `ratio = 0.16` (→ ~331 tris) |
| Faun beard | `2356` | 5218 | 5216 | **10432** | 104.3% | `ratio = 0.16` (→ ~1669 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

### Kit Conceitual Selecionado: Dimitri Guerra - Outfit Kit: Urbex Investigator (`kit_proj_1797778010029_1`)

| Peça | Código | Slot | Cor Principal | Cor Secundária | Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Shearling-Lined Leather Jacket | `g_outer` | `outerwear` | `#302F2D` | `#E6DECB` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Henley Shirt with Tie | `g_torso` | `torso` | `#E8E6DF` | `#2C2A29` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Cargo Pants with Knee Pads | `g_legs` | `legs` | `#6B5D4D` | `#383129` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Utility Belt with Pouch | `g_belt` | `belt` | `#523C2D` | `#2B2A29` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Hand Wraps / Bandages | `g_gloves` | `gloves` | `#D6CCB8` | `#B5AA94` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |
| Combat Boots | `g_boots` | `footwear` | `#38322C` | `#1F1C18` | **sem malha — apenas nome/cor** (substituir por `.mhclo` hm09 na Seção 4) |

### Acessórios & Equipamentos do Projeto

| Estado | Nome | Código | Categoria | Osso | Cor Principal | Cor Detalhe | URL / Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Oculto | Heavy Tactical Flashlight | `acc_proj_1797778010029_1` | `weapon` | `RightHand` | `#2B2B2B` | `#1A1A1A` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Climbing Carabiners & Harness | `acc_proj_1797778010029_2` | `bag` | `Hips` | `#63665A` | `#3E4235` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | EMF/EVP Detector Box | `acc_proj_1797778010029_3` | `bag` | `UpperChest` | `#2C2D2C` | `#141514` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Combat Wraps & Gloves | `acc_proj_1797778010029_4` | `bag` | `LeftHand` | `#D3C8B5` | `#3D3D3D` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Drop-Leg Holster & Pouches | `acc_proj_1797778010029_5` | `holster` | `Hips` | `#4A453C` | `#2C2822` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Rugged Hunting Knife & Sheath | `acc_proj_1797778010029_6` | `weapon` | `Hips` | `#8C5830` | `#2E251A` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `male` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `1.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.83` | Macro Slider | `macrodetails-height/Height` | `0.667 (183 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.84` | Macro Slider | `macrodetails-universal/Muscle` | `0.840` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.1` | Macro Slider | `macrodetails-universal/Weight` | `0.275` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.02` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.000` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.02` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.522 (delta 0.07)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `1.32` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `0.762` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `1.34` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `0.756` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.88` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.343` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.92` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.286` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `1.13` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `0.289` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.04` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.160` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `1.34` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `0.756` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `1.32` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `0.711` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1.04` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.073` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1.02` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.040` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1.02` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.057` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `1.12` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `0.300` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `0.99` | Target (.target) | `head/head-scale-decr|incr` | `-0.045` | Escala global do crânio |
| Largura do Rosto | `face_width` | `1.02` | Target (.target) | `head/head-scale-horiz-decr|incr` | `0.057` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `1.04` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `0.089` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.84` | Target (.target) | `head/head-angular-in|out` | `0.680` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `1` | Target (.target) | `chin/chin-height-decr|incr` | `0.000` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.85` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.720` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.65` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.650` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.88` | Target (.target) | `forehead/forehead-trans-forward` | `0.720` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `0.94` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `-0.171` | Escala da órbita e globo ocular |
| Espaçamento dos Olhos | `eye_spacing` | `1` | Target (.target) | `eyes/l-eye-trans-in|out + r-eye-trans-in|out` | `0.000` | Distância interpupilar |
| Inclinação dos Olhos | `eye_tilt` | `0.05` | Target (.target) | `eyes/l-eye-corner1-up|down + r-eye-corner1-up|down` | `0.050` | Inclinação do canto externo |
| Comprimento do Nariz | `nose_length` | `1.21` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `0.437` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `1.05` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `0.104` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `1` | Target (.target) | `nose/nose-hump-decr|incr` | `1.000` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1.14` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.400` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `0.9` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `-0.133` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1.09` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.164` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0.4` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.400` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.15` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.82` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0.35` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.2` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Boca Aberta `0.10` · Sorriso `0.00` · Raiva/Tensão `0.95` · Susto `0.00` · Sorriso Irônico `0.04`
- **Iluminação da Cena (Preview):** Azimute `-52°` · Elevação `58°` · Intensidade `1.35` · Cor `#FFB86B` · Ambiente `0.24`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-20T17:12:29.053Z",
  "fit_validation_summary": {
    "total_equipped": 6,
    "fit_ok_count": 3,
    "distorted_count": 3,
    "suspicious_source_mesh_count": 4,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 6
    },
    "distorted_assets": [
      {
        "nid": 477,
        "title": "Hairstyle Curly 2 (alpha 7 adaptation)",
        "status": "distorcao_visivel",
        "severity": "warning",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 22.5 cm · 5.9× mediana)",
          "15.4% das arestas > 2× mediana após fit (malha irregular)"
        ]
      },
      {
        "nid": 1815,
        "title": "Elvs Male Trench Coat1",
        "status": "distorcao_visivel",
        "severity": "warning",
        "reasons": [
          "17.0% das arestas > 2× mediana após fit (malha irregular)"
        ]
      },
      {
        "nid": 1805,
        "title": "Elvs Male trouser with Chain1",
        "status": "distorcao_visivel",
        "severity": "severe",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 7.1 cm · 30.3× mediana)",
          "36.0% das arestas > 2× mediana após fit (malha irregular)"
        ]
      }
    ]
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 57054,
    "total_asset_verts": 29295,
    "within_budget": false,
    "suggested_decimate_ratio": 0.16
  },
  "character": {
    "project_id": "proj_1797778010029",
    "name": "DIMITRI-GUERRA",
    "gender": "male",
    "gender_label_pt": "Homem",
    "art_style": "noir_comic",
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
    "skin_hex": "#D8A988",
    "underwear_style": "none",
    "underwear_hex": "#22252B",
    "eyes": {
      "heterochromia": true,
      "iris_disc_pct": 52,
      "iris_disc_px_1024": 245,
      "packs_url": "https://www.makehumancommunity.org/content/asset_packs.html",
      "left": {
        "mesh": "eye_l",
        "pack": "system_eye_materials01",
        "texture": "brown_dark_eye.png",
        "mhmat": "brown_dark_eye.mhmat",
        "hex": "#4C3628"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials02",
        "texture": "gold_predator_eye.png",
        "mhmat": "gold_predator_eye.mhmat",
        "hex": "#EAB308"
      }
    },
    "hair": {
      "source": "makehuman_community",
      "nid": 477,
      "name": "Hairstyle Curly 2 (alpha 7 adaptation)",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "distorcao_visivel",
      "target_fit_reasons": [
        "Malha esticada no encaixe (aresta máx 22.5 cm · 5.9× mediana)",
        "15.4% das arestas > 2× mediana após fit (malha irregular)"
      ],
      "source_mesh_stats": {
        "vertexCount": 3266,
        "faceCount": 3013,
        "triCount": 6026,
        "edgeCount": 6278,
        "bbox": {
          "min": [
            -1.698,
            3.519,
            -1.462
          ],
          "max": [
            1.777,
            8.3,
            1.974
          ],
          "size": [
            3.475,
            4.781,
            3.436
          ]
        },
        "medianEdgeLength": 0.3003,
        "maxEdgeLength": 1.682,
        "longEdgeRatioPct": 10.64,
        "maxToMedianRatio": 5.6,
        "isSuspiciousSourceMesh": true,
        "suspiciousReasons": [
          "Arestas gigantes no .obj (máx 1.682 · 5.6× mediana)"
        ]
      },
      "author": "punkduck",
      "license": "CC-BY",
      "chosen_color_hex": "#928B8B",
      "multiplicative_tint_rgb": [
        3.993,
        3.882,
        4
      ],
      "file_hashes_sha256": {
        "mhclo": "da1d4bd71b937b131c5d8efc15de260b538ec09f8686bbcde818518da8fe5619",
        "obj": "3c6e35022e4071defdc1b9a5513d91a737673f0901af0dac9d5e2f4dbc00c65e",
        "mhmat": "0ac1e578fc4c20c7909e52135a5a917ad3b347a7cbc7bdcd67131d8458b1a492",
        "diffuse": "f881458e3f0b173b344fc873e3dde75099645ec35cf334dd7b3d87ebdeb5e757"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/477",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1674271247/curly2.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1020309784/curly2.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/980749537/curly2.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1066611944/curly2.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1935937385/curly2.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1683638081/curly2_example.jpg"
      }
    }
  },
  "makehuman_assets": [
    {
      "nid": 477,
      "name": "Hairstyle Curly 2 (alpha 7 adaptation)",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "punkduck",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "distorcao_visivel",
        "label_pt": "⚠ Distorção visível no preview",
        "severity": "warning",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 22.5 cm · 5.9× mediana)",
          "15.4% das arestas > 2× mediana após fit (malha irregular)"
        ],
        "fitted_bbox_m": {
          "min": [
            -0.233,
            1.345,
            -0.204
          ],
          "max": [
            0.244,
            1.88,
            0.238
          ],
          "size": [
            0.477,
            0.535,
            0.442
          ]
        },
        "fitted_median_edge_m": 0.0379,
        "fitted_max_edge_m": 0.2249,
        "fitted_long_edge_pct": 15.43,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 3266,
        "faces": 3013,
        "triangles": 6026,
        "edges": 6278,
        "bbox_obj_units": {
          "min": [
            -1.698,
            3.519,
            -1.462
          ],
          "max": [
            1.777,
            8.3,
            1.974
          ],
          "size": [
            3.475,
            4.781,
            3.436
          ]
        },
        "median_edge_length": 0.3003,
        "max_edge_length": 1.682,
        "long_edge_ratio_pct_over_2x_median": 10.64,
        "max_to_median_ratio": 5.6,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "Arestas gigantes no .obj (máx 1.682 · 5.6× mediana)"
        ]
      },
      "chosen_color_hex": "#928B8B",
      "diffuse_avg_hex": "#252422",
      "diffuse_avg_rgb": [
        0.143,
        0.14,
        0.134
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        3.993,
        3.882,
        4
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "da1d4bd71b937b131c5d8efc15de260b538ec09f8686bbcde818518da8fe5619",
        "obj": "3c6e35022e4071defdc1b9a5513d91a737673f0901af0dac9d5e2f4dbc00c65e",
        "mhmat": "0ac1e578fc4c20c7909e52135a5a917ad3b347a7cbc7bdcd67131d8458b1a492",
        "diffuse": "f881458e3f0b173b344fc873e3dde75099645ec35cf334dd7b3d87ebdeb5e757"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/477",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1674271247/curly2.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1020309784/curly2.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/980749537/curly2.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1066611944/curly2.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1935937385/curly2.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1683638081/curly2_example.jpg"
      }
    },
    {
      "nid": 1815,
      "name": "Elvs Male Trench Coat1",
      "slot": "outerwear",
      "slot_label_pt": "Casaco / Jaqueta",
      "raw_category": "Uniform/Armor",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 61,
      "target_fit_preview": {
        "status": "distorcao_visivel",
        "label_pt": "⚠ Distorção visível no preview",
        "severity": "warning",
        "reasons": [
          "17.0% das arestas > 2× mediana após fit (malha irregular)"
        ],
        "fitted_bbox_m": {
          "min": [
            -0.593,
            0.18,
            -0.204
          ],
          "max": [
            0.594,
            1.606,
            0.293
          ],
          "size": [
            1.187,
            1.425,
            0.498
          ]
        },
        "fitted_median_edge_m": 0.0226,
        "fitted_max_edge_m": 0.0865,
        "fitted_long_edge_pct": 16.97,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 10127,
        "faces": 9962,
        "triangles": 19924,
        "edges": 20139,
        "bbox_obj_units": {
          "min": [
            -7.387,
            -6.516,
            -2.564
          ],
          "max": [
            7.396,
            6.94,
            1.715
          ],
          "size": [
            14.782,
            13.456,
            4.28
          ]
        },
        "median_edge_length": 0.1739,
        "max_edge_length": 0.6236,
        "long_edge_ratio_pct_over_2x_median": 19.01,
        "max_to_median_ratio": 3.59,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "19.0% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#A36C4A",
      "diffuse_avg_rgb": [
        0.639,
        0.424,
        0.29
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.147,
        0.25,
        0.459
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "b5786c05b0e62730199bc59d79c7d45b9be408f760bb274d6637ccaf3f03e029",
        "obj": "de7472d3bd1eed8098d28432daf432477a742991531f6aa83877c5e83f256f99",
        "mhmat": "ffb8728dc6859d33a9497e0e54ff384213710f263521ca7819cddba7afeffde5",
        "diffuse": "e6f24008b08632d8922fcddbcd24a507ade7511e990e3fb4c92abd9f3c31fae3"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1815",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1210216429/mens_trench_coat_elv1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/2708597/mens_trench_coat_elv1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1771718739/mens_trench_coat_elv1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/333012365/trench1.jpg",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1521959737/mens_trench_coat_elv1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/54362174/opill.png"
      }
    },
    {
      "nid": 1805,
      "name": "Elvs Male trouser with Chain1",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 47,
      "target_fit_preview": {
        "status": "distorcao_visivel",
        "label_pt": "⚠ Distorção visível no preview",
        "severity": "severe",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 7.1 cm · 30.3× mediana)",
          "36.0% das arestas > 2× mediana após fit (malha irregular)"
        ],
        "fitted_bbox_m": {
          "min": [
            -0.275,
            0.015,
            -0.11
          ],
          "max": [
            0.287,
            1.103,
            0.166
          ],
          "size": [
            0.562,
            1.088,
            0.276
          ]
        },
        "fitted_median_edge_m": 0.0023,
        "fitted_max_edge_m": 0.071,
        "fitted_long_edge_pct": 35.97,
        "penetration_pct": 0.72,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 7505,
        "faces": 7242,
        "triangles": 14484,
        "edges": 14842,
        "bbox_obj_units": {
          "min": [
            -2.614,
            -8.037,
            -1.074
          ],
          "max": [
            2.733,
            2.367,
            1.681
          ],
          "size": [
            5.347,
            10.404,
            2.755
          ]
        },
        "median_edge_length": 0.0203,
        "max_edge_length": 0.6408,
        "long_edge_ratio_pct_over_2x_median": 35.08,
        "max_to_median_ratio": 31.64,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "Arestas gigantes no .obj (máx 0.641 · 31.6× mediana)",
          "35.1% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#2E3440",
      "diffuse_avg_hex": "#383B42",
      "diffuse_avg_rgb": [
        0.22,
        0.23,
        0.258
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.82,
        0.885,
        0.972
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "013e4d633a0a1656a376c418f109e0fa0cde360692142019359d023dc4289fe8",
        "obj": "b3ab3bea10f967564e3fa5e4975abfd5d9f8782dc920d59f7530cf4405b3a499",
        "mhmat": "ded7fcf4644dddc10d3c5019a8b56890889b422f22d1a4b1edef5a411e2fd955",
        "diffuse": "27d38060e8ff3f0e35c4d1b462c77065f36257cb05d21f0eb6bbdabf83bd1b92"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1805",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/2028500718/mens_trouser_f_elv_chr.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/453919178/mens_trouser_f_elv_chr.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1533486617/mens_trouser_f_elv_chr.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1261520033/trousertex3.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/259526897/mens_trouser_f_elv_chr.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1857707711/trouseropill.png"
      }
    },
    {
      "nid": 1743,
      "name": "Ankle Boots Male",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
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
            -0.275,
            -0.018,
            -0.057
          ],
          "max": [
            0.275,
            0.189,
            0.261
          ],
          "size": [
            0.55,
            0.207,
            0.319
          ]
        },
        "fitted_median_edge_m": 0.0146,
        "fitted_max_edge_m": 0.0648,
        "fitted_long_edge_pct": 11.62,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2084,
        "faces": 2060,
        "triangles": 4120,
        "edges": 4142,
        "bbox_obj_units": {
          "min": [
            -2.598,
            -8.329,
            -0.529
          ],
          "max": [
            2.598,
            -6.412,
            2.47
          ],
          "size": [
            5.195,
            1.917,
            2.999
          ]
        },
        "median_edge_length": 0.1112,
        "max_edge_length": 0.514,
        "long_edge_ratio_pct_over_2x_median": 16.95,
        "max_to_median_ratio": 4.62,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "16.9% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#4A3428",
      "diffuse_avg_hex": "#524B45",
      "diffuse_avg_rgb": [
        0.322,
        0.295,
        0.271
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.901,
        0.691,
        0.58
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "0143dbcfdac444a42af339bcc65352af8ad6d8d2519457aa1aff89a639dd554a",
        "obj": "b23f306d072e5ec89b5958242111e647a76db374a8ff219b006010ff2e504294",
        "mhmat": "0731fd75bc7333f83010e64d9d5ff7441a0067bc79e3baf489f9ec7abcb47aba",
        "diffuse": "0e476df27c5ddebca2c55ce889abd46387ba405f34833de81db466d1a4b1ca5b"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1743",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/720949648/boots_ankle_male.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1391865318/boots_ankle_male.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1532475373/boots_ankle_male.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1408591338/BootsAnkleM.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/484875862/boots_ankle_male.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1968/1453876008/BootsAnkleM-PIC.png"
      }
    },
    {
      "nid": 1416,
      "name": "Male Crude T-Shirt",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.334,
            1.008,
            -0.118
          ],
          "max": [
            0.334,
            1.561,
            0.176
          ],
          "size": [
            0.667,
            0.553,
            0.294
          ]
        },
        "fitted_median_edge_m": 0.0278,
        "fitted_max_edge_m": 0.0667,
        "fitted_long_edge_pct": 1.68,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1095,
        "faces": 1034,
        "triangles": 2068,
        "edges": 2131,
        "bbox_obj_units": {
          "min": [
            -2.82,
            1.431,
            -0.947
          ],
          "max": [
            2.819,
            6.699,
            1.549
          ],
          "size": [
            5.639,
            5.268,
            2.496
          ]
        },
        "median_edge_length": 0.2224,
        "max_edge_length": 0.5742,
        "long_edge_ratio_pct_over_2x_median": 1.55,
        "max_to_median_ratio": 2.58,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#E5E7EB",
      "diffuse_avg_hex": "#A5A5A5",
      "diffuse_avg_rgb": [
        0.648,
        0.648,
        0.648
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.386,
        1.398,
        1.423
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "64dd3e6e2fbba39cc792854e0ae3e2c4829a37fa4e4b690f463c2956476294da",
        "obj": "3389b981a826396213cce2e69f40b3d9eca6cdfadcfcbee2774acb1dfb322fa7",
        "mhmat": "4e456f7b85ff3023b2ec3b4ed58b0ccceac621f3a02f4887d04eaa2a781b229a",
        "diffuse": "0704c69ec9ebaf4a9ab0ba04a103a9350939971ca8222f130f4e3defecdc2231"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1416",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/2033440468/crude_male_shirt.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/625014045/crude_male_shirt.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/127542452/crude_male_shirt.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1503043568/crude_male_tex.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1178135610/crude_male_shirt.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1149444689/crude_male_tshirt_opill.png"
      }
    },
    {
      "nid": 2356,
      "name": "Faun beard",
      "slot": "facial_hair",
      "slot_label_pt": "Barba / Bigode",
      "raw_category": "Facialhair",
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
            -0.07,
            1.58,
            0.057
          ],
          "max": [
            0.07,
            1.669,
            0.166
          ],
          "size": [
            0.139,
            0.089,
            0.109
          ]
        },
        "fitted_median_edge_m": 0.0023,
        "fitted_max_edge_m": 0.0107,
        "fitted_long_edge_pct": 3.01,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 5218,
        "faces": 5216,
        "triangles": 10432,
        "edges": 10432,
        "bbox_obj_units": {
          "min": [
            -0.672,
            6.897,
            0.548
          ],
          "max": [
            0.67,
            7.767,
            1.587
          ],
          "size": [
            1.342,
            0.869,
            1.039
          ]
        },
        "median_edge_length": 0.0199,
        "max_edge_length": 0.1021,
        "long_edge_ratio_pct_over_2x_median": 2.78,
        "max_to_median_ratio": 5.12,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#928B8B",
      "diffuse_avg_hex": "#300900",
      "diffuse_avg_rgb": [
        0.187,
        0.034,
        0
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        3.06,
        4,
        4
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "a13f5810f1dbf6c18146a1107758bb6b4fd10b9cac1c8106afea43bd384bca0a",
        "obj": "a4724d225b813d31aa98846541cff8002e7c4d311ecd6abcc83ef4fcc3141084",
        "mhmat": "c070de4e8bcc0bcdbdcca35d9503d1d7378bf9aeeef69b67a9c7d7878027bba4",
        "diffuse": "74e9328fc5dc5149c3cb3b0deac362a6cc15738bd81fd9a053f14debcaa28543"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2356",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1599606850/faun_beard.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1565254240/faun_beard.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1528772984/faun_beard.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/22363408/brown.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1732117612/faun_beard.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1046042903/faun beard.png"
      }
    }
  ],
  "project_accessories": [
    {
      "id": "acc_proj_1797778010029_1",
      "name": "Heavy Tactical Flashlight",
      "category": "weapon",
      "attach_bone": "RightHand",
      "enabled": false,
      "primary_hex": "#2B2B2B",
      "secondary_hex": "#1A1A1A",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797778010029_2",
      "name": "Climbing Carabiners & Harness",
      "category": "bag",
      "attach_bone": "Hips",
      "enabled": false,
      "primary_hex": "#63665A",
      "secondary_hex": "#3E4235",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797778010029_3",
      "name": "EMF/EVP Detector Box",
      "category": "bag",
      "attach_bone": "UpperChest",
      "enabled": false,
      "primary_hex": "#2C2D2C",
      "secondary_hex": "#141514",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797778010029_4",
      "name": "Combat Wraps & Gloves",
      "category": "bag",
      "attach_bone": "LeftHand",
      "enabled": false,
      "primary_hex": "#D3C8B5",
      "secondary_hex": "#3D3D3D",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797778010029_5",
      "name": "Drop-Leg Holster & Pouches",
      "category": "holster",
      "attach_bone": "Hips",
      "enabled": false,
      "primary_hex": "#4A453C",
      "secondary_hex": "#2C2822",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    },
    {
      "id": "acc_proj_1797778010029_6",
      "name": "Rugged Hunting Knife & Sheath",
      "category": "weapon",
      "attach_bone": "Hips",
      "enabled": false,
      "primary_hex": "#8C5830",
      "secondary_hex": "#2E251A",
      "mesh_url": null,
      "mesh_status": "sem malha — apenas nome/cor"
    }
  ],
  "morphology_studio": {
    "gender": "male",
    "height_m": 1.83,
    "head_scale": 0.99,
    "neck_length": 1.02,
    "neck_thickness": 1.12,
    "shoulder_width": 1.32,
    "chest_volume": 1.34,
    "bust_volume": 0.02,
    "waist_width": 0.88,
    "hip_width": 0.92,
    "glute_volume": 1.13,
    "arm_length": 1.04,
    "arm_thickness": 1.34,
    "leg_length": 1.02,
    "leg_thickness": 1.32,
    "hand_scale": 1.04,
    "foot_scale": 1.02,
    "muscle_definition": 0.84,
    "body_fat": 0.1,
    "posture_slouch": 0.15,
    "face_width": 1.02,
    "jaw_width": 1.04,
    "jaw_sharpness": 0.84,
    "chin_length": 1,
    "cheekbone_prominence": 0.85,
    "cheek_hollow": 0.65,
    "brow_ridge": 0.88,
    "eye_size": 0.94,
    "eye_spacing": 1,
    "eye_tilt": 0.05,
    "nose_length": 1.21,
    "nose_width": 1.05,
    "nose_bridge": 1,
    "mouth_width": 1.14,
    "lip_fullness": 0.9,
    "ear_size": 1.09,
    "ear_pointiness": 0.4,
    "skin_hex": "#D8A988",
    "hair_hex": "#281F1A",
    "hair_accent_hex": "#40352E",
    "hair_style": "bald",
    "hair_volume": 1.05,
    "eye_left_hex": "#4C3628",
    "eye_right_hex": "#EAB308",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "brown_dark_eye.png",
    "eye_right_pack": "system_eye_materials02",
    "eye_right_texture": "gold_predator_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#22252B",
    "underwear_style": "none",
    "facial_scar": 0.85,
    "facial_hair": 0.35,
    "eyeliner_intensity": 0.2,
    "noir_ink_crevice": 0.82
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
      "studio_value": 1.83,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.667 (183 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.84,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.840"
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
      "studio_value": 1.32,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "0.762"
    },
    {
      "studio_key": "chest_volume",
      "studio_value": 1.34,
      "status": "mpfb_target",
      "mpfb_parameter": "torso/torso-scale-horiz + torso/torso-scale-depth",
      "mpfb_value": "0.756"
    },
    {
      "studio_key": "waist_width",
      "studio_value": 0.88,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.343"
    },
    {
      "studio_key": "hip_width",
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.286"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 1.13,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "0.289"
    },
    {
      "studio_key": "arm_length",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-length + lowerarm-length",
      "mpfb_value": "0.160"
    },
    {
      "studio_key": "arm_thickness",
      "studio_value": 1.34,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "0.756"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 1.32,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "0.711"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "0.073"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "0.040"
    },
    {
      "studio_key": "neck_length",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-vert-decr|incr",
      "mpfb_value": "0.057"
    },
    {
      "studio_key": "neck_thickness",
      "studio_value": 1.12,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "0.300"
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
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-horiz-decr|incr",
      "mpfb_value": "0.057"
    },
    {
      "studio_key": "jaw_width",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "0.089"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.84,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.680"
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
      "studio_value": 0.85,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.720"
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
      "studio_value": 0.88,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.720"
    },
    {
      "studio_key": "eye_size",
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "-0.171"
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
      "studio_key": "nose_length",
      "studio_value": 1.21,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "0.437"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "0.104"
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
      "studio_value": 1.14,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "0.400"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "-0.133"
    },
    {
      "studio_key": "ear_size",
      "studio_value": 1.09,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-scale + r-ear-scale",
      "mpfb_value": "0.164"
    },
    {
      "studio_key": "ear_pointiness",
      "studio_value": 0.4,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-shape-pointed + r-ear-shape-pointed",
      "mpfb_value": "0.400"
    },
    {
      "studio_key": "posture_slouch",
      "studio_value": 0.15,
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
      "studio_value": 0.35,
      "status": "studio_only",
      "mpfb_parameter": "— (usar asset .mhclo hm09 ou textura de pele)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "eyeliner_intensity",
      "studio_value": 0.2,
      "status": "studio_only",
      "mpfb_parameter": "— (overlay de textura facial)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "facial_scar",
      "studio_value": 0.85,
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
    "jaw_open": 0.1,
    "smile": 0,
    "frown_anger": 0.95,
    "surprise": 0,
    "sneer": 0.04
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
      "shadow_color_hex": "#31022F",
      "rim_color_hex": "#895893",
      "rim_intensity": 0.36,
      "rim_power": 3.2,
      "hatch_density": 20,
      "hatch_strength": 0.32,
      "hatch_fade_start": 2.5,
      "hatch_fade_end": 9.5,
      "outline_thickness": 0.011,
      "outline_color_hex": "#22002E",
      "specular_strength": 0.25,
      "preserve_dark_blacks": 1,
      "black_luma_ceiling": 0.085
    }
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
| `shadow_color` | `#31022F` | Tint frio/noir da área sombreada |
| `rim_color` / `rim_intensity` | `#895893` · `0.36` | Recorte de silhueta Fresnel colorido |
| `hatch_strength` / `hatch_density` | `0.32` · `20` | Hachura de nanquim na sombra (com fade `2.5m..9.5m`) |
| `outline_thickness` / `outline_color` | `0.011` · `#22002E` | Contorno inverted-hull no `next_pass` |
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
uniform vec3 shadow_color : source_color = vec3(0.192, 0.008, 0.184);
uniform float shadow_mix_strength : hint_range(0.0, 1.0) = 0.72;

// --- Rim Light Colorido ---
uniform vec3 rim_color : source_color = vec3(0.537, 0.345, 0.576);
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
uniform vec3 outline_color : source_color = vec3(0.133, 0.000, 0.180);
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em dimitri_guerra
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
    mat.set_shader_parameter("shadow_color", Color(0.192, 0.008, 0.184, 1.0))
    mat.set_shader_parameter("rim_color", Color(0.537, 0.345, 0.576, 1.0))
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
        outline_mat.set_shader_parameter("outline_color", Color(0.133, 0.000, 0.180, 1.0))
        mat.next_pass = outline_mat

    mesh_instance.set_surface_override_material(surface_idx, mat)
```
