# Ficha Técnica Verificável — RAIMUNDO-SILVA

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 6/6 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `6× hm08` · Malhas-fonte suspeitas: `1`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | RAIMUNDO-SILVA |
| **Código do Projeto** | `proj_1797822062170` |
| **Gênero do Modelo** | **Homem** (`male`) · MPFB2 `Gender = 1.00` |
| **Altura Total** | 1.65 m (165 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `eastern_anime` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#D8A88A` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#2B2D31` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-21T03:23:56.567Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** **Sim** (materiais independentes para `eye_l` e `eye_r`)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#000000` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials02` | `amber_wolf_eye.png` / `amber_wolf_eye.mhmat` | `#3D0000` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Hair_male_spiky
- **Código (MakeHuman NID):** `575`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** grinsegold
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `1151` vértices · `721` faces · `1442` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.05, 1.01] (Δ2.06) · Y:[6.63, 8.80] (Δ2.17) · Z:[-0.68, 1.79] (Δ2.47)
  - **Arestas (`.obj`):** mediana `0.1778` · máxima `0.6309` (`3.55×` mediana) · **`9.57%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#009DFF` (Tint Multiplicativo)
- **Média do Difuso Original:** `#B4B4B4` · RGB `[0.704, 0.704, 0.704]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0, 0.874, 1.42]` → `Color(0.000, 0.874, 1.420, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/575
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1168/333307232/spiky.mhclo · SHA-256: `0a0154d40b3fd2159e995273c9e91ac4a1e20001e5a42a1335ca75f9e567cc92`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1168/1068376294/spiky.obj · SHA-256: `ac368dcd27f4f653b04481ae8f14b86cae7185bd875f6b37b54ab42a91300d64`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1168/813933211/spiky.mhmat · SHA-256: `c0eb272b441423bba04b6d2c70aa55cbd366f97bcebbad7ba713bde4dd123922`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/1168/1548754878/hair_alpha.png · SHA-256: `807e328dc8509db26b95ba9acea439c3bbad0ab70a980daa1c0fc44267558f13`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Sobrancelhas | Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) | `3460` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | WojackOWL | CC-BY | `944` | `#009DFF` | `[0, 0.877, 1.425]` |
| Cabelo / Penteado | Hair_male_spiky | `575` | `hm08` | **Encaixe OK ✓** | regular | grinsegold | CC-BY | `1442` | `#009DFF` | `[0, 0.874, 1.42]` |
| Calçado / Botas | Running Shoes 01 | `570` | `hm08` | **Encaixe OK ✓** | regular | punkduck | CC-BY | `2792` | `#FF7B0F` | `[2.624, 1.306, 0.175]` |
| Luvas | MMA/Fighting gloves | `95` | `hm08` | **Encaixe OK ✓** | regular | learning | CC0 | `4392` | `#1E3A5F` | `[0.192, 0.379, 0.412]` |
| Calça / Saia | Pants Viking | `2618` | `hm08` | **Encaixe OK ✓** | regular | RehmanPolanski | CC0 | `2544` | `#1E3A5F` | `[0.363, 0.996, 2.37]` |
| Blusa / Camisa | Male Polo Shirt | `2909` | `hm08` | **Encaixe OK ✓** | regular | namuhekam | CC0 | `4106` | `#FF7B0F` | `[1.757, 0.847, 0.103]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Sobrancelhas — Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) (`NID: 3460`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.10×0.02×0.03 m` · aresta med `0.25 cm` · máx `0.54 cm` · `>2×med: 0.99%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 23.8% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `476` vértices · `472` faces · `944` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.11) · Y:[1.56, 1.57] (Δ0.02) · Z:[0.12, 0.15] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0017` · máxima `0.0051` (`2.97×` mediana) · **`23.83%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#009DFF` (Tint Multiplicativo)
- **Média do Difuso Original:** `#B3B3B3` · RGB `[0.702, 0.702, 0.702]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0, 0.877, 1.425]` → Godot: `Color(0.000, 0.877, 1.425, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3460
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/574756910/Stylized_Eyebrows_B.mhclo
  - **SHA-256 (`.mhclo`):** `c7e0490e56e98db03005d2593e16fbd2d1936b9b80a42a4548540df346b64141`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/123205648/Stylized_Eyebrows_B.obj
  - **SHA-256 (`.obj`):** `2d5449e498d5c6b0c1c629fb4f253338dfbc772c5c4621af241bfc02817b388b`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/1995427886/Stylized_Eyebrows_B.mhmat
  - **SHA-256 (`.mhmat`):** `d59b5a512fe657984d46012bda7f01ddf6ec3668c837fd327150a0d4d847c9ef`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Calçado / Botas — Running Shoes 01 (`NID: 570`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.48×0.10×0.27 m` · aresta med `1.18 cm` · máx `5.79 cm` · `>2×med: 8.48%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** punkduck · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1630` vértices · `1396` faces · `2792` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.20, 2.20] (Δ4.41) · Y:[-8.34, -7.36] (Δ0.98) · Z:[-0.15, 2.15] (Δ2.30)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0883` · máxima `0.4715` (`5.34×` mediana) · **`11.01%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FF7B0F` (Tint Multiplicativo)
- **Média do Difuso Original:** `#615E56` · RGB `[0.381, 0.369, 0.336]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[2.624, 1.306, 0.175]` → Godot: `Color(2.624, 1.306, 0.175, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/570
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/343234628/runningshoes.mhclo
  - **SHA-256 (`.mhclo`):** `ad3dcfb7fed727847d80ebe4db0fd08f6018b11756b35877dfa7e13abcd5eb8b`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1690298693/runningshoes.obj
  - **SHA-256 (`.obj`):** `ea9db289317a240c671d8bbee68a4b63d1ac75968139601ece4dcd8ad141501f`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/66437691/runningshoes.mhmat
  - **SHA-256 (`.mhmat`):** `741d0ac35b7264753e3297ae23b9422f3604875b79b58b42bde1abb15cb176b7`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/455492077/runningshoes.png
  - **SHA-256 (difuso):** `cb62a590f95aa5277ef6037900b5ec41a5f5b245ae0531183c4682ca8f9d88e1`

#### Luvas — MMA/Fighting gloves (`NID: 95`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.07×0.14×0.19 m` · aresta med `0.70 cm` · máx `2.75 cm` · `>2×med: 8.11%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** learning · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2740` vértices · `2196` faces · `4392` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.95, 4.95] (Δ9.89) · Y:[9.92, 11.23] (Δ1.31) · Z:[1.25, 2.96] (Δ1.71)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0532` · máxima `0.2473` (`4.64×` mediana) · **`7.99%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1E3A5F` (Tint Multiplicativo)
- **Média do Difuso Original:** `#9C99E6` · RGB `[0.612, 0.6, 0.903]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.192, 0.379, 0.412]` → Godot: `Color(0.192, 0.379, 0.412, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/95
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/749721997/mma_gloves.mhclo
  - **SHA-256 (`.mhclo`):** `d9941430c0a6ce1029df1526606d66a5ff1e801975939e19808c2fd1c7eca38a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/116217655/mma_gloves.obj
  - **SHA-256 (`.obj`):** `ecd6c00a8989bf20723edc0e4d83d0246983ca7d995435bdfae42100f3cd6f89`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/39/1762190731/mma_gloves.mhmat
  - **SHA-256 (`.mhmat`):** `d01dea42b8e358288c902f8ad0feddd025902128b478a10a40357603a5cc17eb`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/39/810511779/tex2.png
  - **SHA-256 (difuso):** `3fe00fbbd4c2937cafc40a74db67646c4d8f7f72ab95046b81ac2a4d4cfbce6d`

#### Calça / Saia — Pants Viking (`NID: 2618`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.47×0.83×0.21 m` · aresta med `2.69 cm` · máx `6.73 cm` · `>2×med: 2.7%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** RehmanPolanski · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1312` vértices · `1272` faces · `2544` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.52, 2.63] (Δ5.15) · Y:[-6.80, 1.87] (Δ8.68) · Z:[-1.00, 1.42] (Δ2.42)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2624` · máxima `0.6479` (`2.47×` mediana) · **`3.09%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1E3A5F` (Tint Multiplicativo)
- **Média do Difuso Original:** `#533A28` · RGB `[0.325, 0.228, 0.157]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.363, 0.996, 2.37]` → Godot: `Color(0.363, 0.996, 2.370, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2618
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/1863088465/pantsviking.mhclo
  - **SHA-256 (`.mhclo`):** `2afe050edefda93d4e47a58b31e6e65a14ac09e0d466d9debcacbe376f956c0f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/79332797/pantsviking.obj
  - **SHA-256 (`.obj`):** `44644ac6aeec9cb56fbfd77225eaa8b02613b2587cd809fe6f3755bef7e2d709`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/411945089/pantsviking.mhmat
  - **SHA-256 (`.mhmat`):** `a4e8f761f524b7a3f6d0aaa37ece5a88282e05c424071c018473bbc81922d7ee`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/536/568121941/PantsViking.png
  - **SHA-256 (difuso):** `15b5d55a6f6b8f6d42bda782aa2db93cb7d17c88e6a13fb1a52cbcbf6d4b34e6`

#### Blusa / Camisa — Male Polo Shirt (`NID: 2909`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.66×0.59×0.24 m` · aresta med `2.14 cm` · máx `7.06 cm` · `>2×med: 3.47%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** namuhekam · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2189` vértices · `2053` faces · `4106` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-3.42, 3.42] (Δ6.84) · Y:[0.64, 6.77] (Δ6.14) · Z:[-1.14, 1.60] (Δ2.74)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2004` · máxima `0.6242` (`3.11×` mediana) · **`3.8%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#FF7B0F` (Tint Multiplicativo)
- **Média do Difuso Original:** `#919191` · RGB `[0.569, 0.569, 0.569]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[1.757, 0.847, 0.103]` → Godot: `Color(1.757, 0.847, 0.103, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2909
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/706596724/Polo_t-shirt.mhclo
  - **SHA-256 (`.mhclo`):** `1639239b0d6d16ef2ca98f1f5af1af447d1e9e6950cd0fad9ecf774fa597434b`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/1847474554/Polo_t-shirt.obj
  - **SHA-256 (`.obj`):** `aaee5f49077a8bacb8b1077910e4b9cc7946d587c75e367273f4ecaf94abd627`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/487786859/Polo_t-shirt.mhmat
  - **SHA-256 (`.mhmat`):** `fb47735dab1f3aacf39b9aea7e9c8343ea47c39f8a13fab559ba505b7c28356c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/585503850/Polo_Base_Color.png
  - **SHA-256 (difuso):** `d8e74dbcc3e79227dd7f6d8b1e0ed6c614eb11d4dc3cfeb935222783c23ae64b`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`16.220 tris`** (`9.498` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+6.220 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) | `3460` | 476 | 472 | **944** | 9.4% | Manter `1.00` (sem decimate) |
| Hair_male_spiky | `575` | 1151 | 721 | **1442** | 14.4% | `ratio = 0.57` (→ ~822 tris) |
| Running Shoes 01 | `570` | 1630 | 1396 | **2792** | 27.9% | `ratio = 0.57` (→ ~1591 tris) |
| MMA/Fighting gloves | `95` | 2740 | 2196 | **4392** | 43.9% | `ratio = 0.57` (→ ~2503 tris) |
| Pants Viking | `2618` | 1312 | 1272 | **2544** | 25.4% | `ratio = 0.57` (→ ~1450 tris) |
| Male Polo Shirt | `2909` | 2189 | 2053 | **4106** | 41.1% | `ratio = 0.57` (→ ~2340 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

_Nenhum acessório extra cadastrado neste projeto._

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `male` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `1.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.65` | Macro Slider | `macrodetails-height/Height` | `0.351 (165 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.68` | Macro Slider | `macrodetails-universal/Muscle` | `0.680` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.12` | Macro Slider | `macrodetails-universal/Weight` | `0.290` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.02` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.000` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.04` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.544 (delta 0.14)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `1.04` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `0.095` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `0.7` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `-1.000` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.84` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.457` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.9` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.357` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.65` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-1.000` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.02` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.080` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.92` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.267` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `0.94` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `-0.200` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.000` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1.02` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.057` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `0.96` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `-0.143` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `1` | Target (.target) | `head/head-scale-decr|incr` | `0.000` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.96` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.160` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.92` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.229` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.78` | Target (.target) | `head/head-angular-in|out` | `0.560` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `0.83` | Target (.target) | `chin/chin-height-decr|incr` | `-0.486` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.76` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.558` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.55` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.550` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.46` | Target (.target) | `forehead/forehead-trans-forward` | `0.090` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `1.02` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `0.036` | Escala da órbita e globo ocular |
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
| Comprimento do Nariz | `nose_length` | `0.85` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `-0.429` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.83` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.486` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `0.68` | Target (.target) | `nose/nose-hump-decr|incr` | `0.360` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `0.98` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `-0.067` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `0.96` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `-0.053` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.1` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.75` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0.2` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.10` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.05` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `28°` · Elevação `32°` · Intensidade `1.15` · Cor `#FFF6EA` · Ambiente `0.42`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-21T03:23:56.567Z",
  "fit_validation_summary": {
    "total_equipped": 6,
    "fit_ok_count": 6,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 1,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 6
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 16220,
    "total_asset_verts": 9498,
    "within_budget": false,
    "suggested_decimate_ratio": 0.57
  },
  "character": {
    "project_id": "proj_1797822062170",
    "name": "RAIMUNDO-SILVA",
    "gender": "male",
    "gender_label_pt": "Homem",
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
    "underwear_hex": "#2B2D31",
    "eyes": {
      "heterochromia": true,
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
        "pack": "system_eye_materials02",
        "texture": "amber_wolf_eye.png",
        "mhmat": "amber_wolf_eye.mhmat",
        "hex": "#3D0000"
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
      "nid": 575,
      "name": "Hair_male_spiky",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 1151,
        "faceCount": 721,
        "triCount": 1442,
        "edgeCount": 1860,
        "bbox": {
          "min": [
            -1.05,
            6.63,
            -0.68
          ],
          "max": [
            1.011,
            8.798,
            1.792
          ],
          "size": [
            2.061,
            2.168,
            2.472
          ]
        },
        "medianEdgeLength": 0.1778,
        "maxEdgeLength": 0.6309,
        "longEdgeRatioPct": 9.57,
        "maxToMedianRatio": 3.55,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "grinsegold",
      "license": "CC-BY",
      "chosen_color_hex": "#009DFF",
      "multiplicative_tint_rgb": [
        0,
        0.874,
        1.42
      ],
      "file_hashes_sha256": {
        "mhclo": "0a0154d40b3fd2159e995273c9e91ac4a1e20001e5a42a1335ca75f9e567cc92",
        "obj": "ac368dcd27f4f653b04481ae8f14b86cae7185bd875f6b37b54ab42a91300d64",
        "mhmat": "c0eb272b441423bba04b6d2c70aa55cbd366f97bcebbad7ba713bde4dd123922",
        "diffuse": "807e328dc8509db26b95ba9acea439c3bbad0ab70a980daa1c0fc44267558f13"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/575",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/333307232/spiky.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1068376294/spiky.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/813933211/spiky.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1548754878/hair_alpha.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1593377276/spiky.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1923284992/Cycles_Shader.png"
      }
    }
  },
  "makehuman_assets": [
    {
      "nid": 3460,
      "name": "Stylized Eyebrows B (expressiva / angular toon — low-poly 3D)",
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
            -0.053,
            1.549,
            0.123
          ],
          "max": [
            0.052,
            1.568,
            0.148
          ],
          "size": [
            0.105,
            0.019,
            0.025
          ]
        },
        "fitted_median_edge_m": 0.0025,
        "fitted_max_edge_m": 0.0054,
        "fitted_long_edge_pct": 0.99,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 476,
        "faces": 472,
        "triangles": 944,
        "edges": 944,
        "bbox_obj_units": {
          "min": [
            -0.054,
            1.556,
            0.12
          ],
          "max": [
            0.053,
            1.574,
            0.146
          ],
          "size": [
            0.107,
            0.018,
            0.026
          ]
        },
        "median_edge_length": 0.0017,
        "max_edge_length": 0.0051,
        "long_edge_ratio_pct_over_2x_median": 23.83,
        "max_to_median_ratio": 2.97,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "23.8% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#009DFF",
      "diffuse_avg_hex": "#B3B3B3",
      "diffuse_avg_rgb": [
        0.702,
        0.702,
        0.702
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0,
        0.877,
        1.425
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "c7e0490e56e98db03005d2593e16fbd2d1936b9b80a42a4548540df346b64141",
        "obj": "2d5449e498d5c6b0c1c629fb4f253338dfbc772c5c4621af241bfc02817b388b",
        "mhmat": "d59b5a512fe657984d46012bda7f01ddf6ec3668c837fd327150a0d4d847c9ef",
        "diffuse": null
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3460",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/574756910/Stylized_Eyebrows_B.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/123205648/Stylized_Eyebrows_B.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1995427886/Stylized_Eyebrows_B.mhmat",
        "diffuseUrl": "",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/1790457797/Stylized_Eyebrows_B.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/8124/372050239/Screenshot_20231115_103520.png"
      }
    },
    {
      "nid": 575,
      "name": "Hair_male_spiky",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "grinsegold",
      "license": "CC-BY",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.093,
            1.48,
            -0.066
          ],
          "max": [
            0.089,
            1.681,
            0.171
          ],
          "size": [
            0.182,
            0.2,
            0.238
          ]
        },
        "fitted_median_edge_m": 0.0203,
        "fitted_max_edge_m": 0.0643,
        "fitted_long_edge_pct": 6.56,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1151,
        "faces": 721,
        "triangles": 1442,
        "edges": 1860,
        "bbox_obj_units": {
          "min": [
            -1.05,
            6.63,
            -0.68
          ],
          "max": [
            1.011,
            8.798,
            1.792
          ],
          "size": [
            2.061,
            2.168,
            2.472
          ]
        },
        "median_edge_length": 0.1778,
        "max_edge_length": 0.6309,
        "long_edge_ratio_pct_over_2x_median": 9.57,
        "max_to_median_ratio": 3.55,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#009DFF",
      "diffuse_avg_hex": "#B4B4B4",
      "diffuse_avg_rgb": [
        0.704,
        0.704,
        0.704
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0,
        0.874,
        1.42
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "0a0154d40b3fd2159e995273c9e91ac4a1e20001e5a42a1335ca75f9e567cc92",
        "obj": "ac368dcd27f4f653b04481ae8f14b86cae7185bd875f6b37b54ab42a91300d64",
        "mhmat": "c0eb272b441423bba04b6d2c70aa55cbd366f97bcebbad7ba713bde4dd123922",
        "diffuse": "807e328dc8509db26b95ba9acea439c3bbad0ab70a980daa1c0fc44267558f13"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/575",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/333307232/spiky.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1068376294/spiky.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/813933211/spiky.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1548754878/hair_alpha.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1593377276/spiky.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1168/1923284992/Cycles_Shader.png"
      }
    },
    {
      "nid": 570,
      "name": "Running Shoes 01",
      "slot": "footwear",
      "slot_label_pt": "Calçado / Botas",
      "raw_category": "Shoes/Boots/Socks",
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
            -0.242,
            -0.022,
            -0.044
          ],
          "max": [
            0.242,
            0.082,
            0.22
          ],
          "size": [
            0.483,
            0.104,
            0.265
          ]
        },
        "fitted_median_edge_m": 0.0118,
        "fitted_max_edge_m": 0.0579,
        "fitted_long_edge_pct": 8.48,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1630,
        "faces": 1396,
        "triangles": 2792,
        "edges": 2998,
        "bbox_obj_units": {
          "min": [
            -2.204,
            -8.336,
            -0.154
          ],
          "max": [
            2.204,
            -7.359,
            2.149
          ],
          "size": [
            4.408,
            0.977,
            2.302
          ]
        },
        "median_edge_length": 0.0883,
        "max_edge_length": 0.4715,
        "long_edge_ratio_pct_over_2x_median": 11.01,
        "max_to_median_ratio": 5.34,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FF7B0F",
      "diffuse_avg_hex": "#615E56",
      "diffuse_avg_rgb": [
        0.381,
        0.369,
        0.336
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        2.624,
        1.306,
        0.175
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "ad3dcfb7fed727847d80ebe4db0fd08f6018b11756b35877dfa7e13abcd5eb8b",
        "obj": "ea9db289317a240c671d8bbee68a4b63d1ac75968139601ece4dcd8ad141501f",
        "mhmat": "741d0ac35b7264753e3297ae23b9422f3604875b79b58b42bde1abb15cb176b7",
        "diffuse": "cb62a590f95aa5277ef6037900b5ec41a5f5b245ae0531183c4682ca8f9d88e1"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/570",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/343234628/runningshoes.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1690298693/runningshoes.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/66437691/runningshoes.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/455492077/runningshoes.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1479145259/runningshoes.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/284483107/runningshoes_example.jpg"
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
            -0.537,
            0.926,
            0.142
          ],
          "max": [
            0.537,
            1.069,
            0.329
          ],
          "size": [
            1.074,
            0.143,
            0.187
          ]
        },
        "fitted_median_edge_m": 0.007,
        "fitted_max_edge_m": 0.0275,
        "fitted_long_edge_pct": 8.11,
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
      "chosen_color_hex": "#1E3A5F",
      "diffuse_avg_hex": "#9C99E6",
      "diffuse_avg_rgb": [
        0.612,
        0.6,
        0.903
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.192,
        0.379,
        0.412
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
      "nid": 2618,
      "name": "Pants Viking",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "RehmanPolanski",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.231,
            0.129,
            -0.08
          ],
          "max": [
            0.241,
            0.956,
            0.129
          ],
          "size": [
            0.472,
            0.827,
            0.208
          ]
        },
        "fitted_median_edge_m": 0.0269,
        "fitted_max_edge_m": 0.0673,
        "fitted_long_edge_pct": 2.7,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1312,
        "faces": 1272,
        "triangles": 2544,
        "edges": 2585,
        "bbox_obj_units": {
          "min": [
            -2.521,
            -6.805,
            -1.002
          ],
          "max": [
            2.629,
            1.871,
            1.417
          ],
          "size": [
            5.15,
            8.676,
            2.419
          ]
        },
        "median_edge_length": 0.2624,
        "max_edge_length": 0.6479,
        "long_edge_ratio_pct_over_2x_median": 3.09,
        "max_to_median_ratio": 2.47,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#1E3A5F",
      "diffuse_avg_hex": "#533A28",
      "diffuse_avg_rgb": [
        0.325,
        0.228,
        0.157
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.363,
        0.996,
        2.37
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "2afe050edefda93d4e47a58b31e6e65a14ac09e0d466d9debcacbe376f956c0f",
        "obj": "44644ac6aeec9cb56fbfd77225eaa8b02613b2587cd809fe6f3755bef7e2d709",
        "mhmat": "a4e8f761f524b7a3f6d0aaa37ece5a88282e05c424071c018473bbc81922d7ee",
        "diffuse": "15b5d55a6f6b8f6d42bda782aa2db93cb7d17c88e6a13fb1a52cbcbf6d4b34e6"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2618",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1863088465/pantsviking.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/79332797/pantsviking.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/411945089/pantsviking.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/568121941/PantsViking.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/275241052/pantsviking.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1964982229/PantsViking.jpg"
      }
    },
    {
      "nid": 2909,
      "name": "Male Polo Shirt",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "namuhekam",
      "license": "CC0",
      "z_depth": 50,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.328,
            0.85,
            -0.094
          ],
          "max": [
            0.328,
            1.435,
            0.144
          ],
          "size": [
            0.657,
            0.586,
            0.238
          ]
        },
        "fitted_median_edge_m": 0.0214,
        "fitted_max_edge_m": 0.0706,
        "fitted_long_edge_pct": 3.47,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2189,
        "faces": 2053,
        "triangles": 4106,
        "edges": 4240,
        "bbox_obj_units": {
          "min": [
            -3.421,
            0.636,
            -1.137
          ],
          "max": [
            3.421,
            6.774,
            1.604
          ],
          "size": [
            6.842,
            6.138,
            2.741
          ]
        },
        "median_edge_length": 0.2004,
        "max_edge_length": 0.6242,
        "long_edge_ratio_pct_over_2x_median": 3.8,
        "max_to_median_ratio": 3.11,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#FF7B0F",
      "diffuse_avg_hex": "#919191",
      "diffuse_avg_rgb": [
        0.569,
        0.569,
        0.569
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.757,
        0.847,
        0.103
      ],
      "use_original_texture": false,
      "file_hashes_sha256": {
        "mhclo": "1639239b0d6d16ef2ca98f1f5af1af447d1e9e6950cd0fad9ecf774fa597434b",
        "obj": "aaee5f49077a8bacb8b1077910e4b9cc7946d587c75e367273f4ecaf94abd627",
        "mhmat": "fb47735dab1f3aacf39b9aea7e9c8343ea47c39f8a13fab559ba505b7c28356c",
        "diffuse": "d8e74dbcc3e79227dd7f6d8b1e0ed6c614eb11d4dc3cfeb935222783c23ae64b"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2909",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/706596724/Polo_t-shirt.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/1847474554/Polo_t-shirt.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/487786859/Polo_t-shirt.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/585503850/Polo_Base_Color.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/1161393644/grab_2021-06-16_17.30.33.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4402/110103094/polo.png"
      }
    }
  ],
  "project_accessories": [],
  "morphology_studio": {
    "gender": "male",
    "height_m": 1.65,
    "head_scale": 1,
    "neck_length": 1.02,
    "neck_thickness": 0.96,
    "shoulder_width": 1.04,
    "chest_volume": 0.7,
    "bust_volume": 0.02,
    "waist_width": 0.84,
    "hip_width": 0.9,
    "glute_volume": 0.65,
    "arm_length": 1.02,
    "arm_thickness": 0.92,
    "leg_length": 1.04,
    "leg_thickness": 0.94,
    "hand_scale": 1,
    "foot_scale": 1,
    "muscle_definition": 0.68,
    "body_fat": 0.12,
    "posture_slouch": 0.1,
    "face_width": 0.96,
    "jaw_width": 0.92,
    "jaw_sharpness": 0.78,
    "chin_length": 0.83,
    "cheekbone_prominence": 0.76,
    "cheek_hollow": 0.55,
    "brow_ridge": 0.46,
    "eye_size": 1.02,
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
    "nose_length": 0.85,
    "nose_width": 0.83,
    "nose_bridge": 0.68,
    "mouth_width": 0.98,
    "lip_fullness": 0.96,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#D8A88A",
    "hair_hex": "#3E271C",
    "hair_accent_hex": "#5A3A28",
    "hair_style": "bald",
    "hair_volume": 1.05,
    "eye_left_hex": "#000000",
    "eye_right_hex": "#3d0000",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials02",
    "eye_right_texture": "amber_wolf_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#2B2D31",
    "underwear_style": "none",
    "facial_scar": 0.2,
    "facial_hair": 0,
    "eyeliner_intensity": 0,
    "noir_ink_crevice": 0.75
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
      "studio_value": 1.65,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.351 (165 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.68,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.680"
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
      "studio_value": 0.02,
      "status": "mpfb_macro",
      "mpfb_parameter": "breast/BreastSize (somente feminino)",
      "mpfb_value": "0.000"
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
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "0.095"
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
      "studio_value": 0.84,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.457"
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
      "studio_value": 0.65,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-1.000"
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
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.267"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 0.94,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "-0.200"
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
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-vert-decr|incr",
      "mpfb_value": "0.057"
    },
    {
      "studio_key": "neck_thickness",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "-0.143"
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
      "studio_value": 0.92,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-0.229"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.78,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.560"
    },
    {
      "studio_key": "chin_length",
      "studio_value": 0.83,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-height-decr|incr",
      "mpfb_value": "-0.486"
    },
    {
      "studio_key": "cheekbone_prominence",
      "studio_value": 0.76,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.558"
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
      "studio_value": 0.46,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.090"
    },
    {
      "studio_key": "eye_size",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "0.036"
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
      "studio_value": 0.85,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "-0.429"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 0.83,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "-0.486"
    },
    {
      "studio_key": "nose_bridge",
      "studio_value": 0.68,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "0.360"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "-0.067"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "-0.053"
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
      "studio_value": 0.75,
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
      "studio_value": 0,
      "status": "studio_only",
      "mpfb_parameter": "— (overlay de textura facial)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "facial_scar",
      "studio_value": 0.2,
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em raimundo_silva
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
