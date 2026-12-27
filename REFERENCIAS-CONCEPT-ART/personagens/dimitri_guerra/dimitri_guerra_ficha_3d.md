# Ficha Técnica Verificável — DIMITRI-GUERRA

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> **Validação de Target/Encaixe 3D:** 9/9 peça(s) com **Encaixe OK** no preview baricêntrico `.mhclo` · Estatística de basemesh (informativa): `0× hm09`, `9× hm08` · Malhas-fonte suspeitas: `3`.

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | DIMITRI-GUERRA |
| **Código do Projeto** | `proj_1797990263819` |
| **Gênero do Modelo** | **Homem** (`male`) · MPFB2 `Gender = 1.00` |
| **Altura Total** | 1.90 m (190 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `noir_comic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#DEB396` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#1C1C1E` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-23T02:08:22.465Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** **Sim** (materiais independentes para `eye_l` e `eye_r`)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#00023D` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials02` | `amber_wolf_eye.png` / `amber_wolf_eye.mhmat` | `#D99B26` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Scalp Viking
- **Código (MakeHuman NID):** `2616`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** RehmanPolanski
- **Licença:** CC0
- **Estatísticas da Malha-Fonte (`.obj`):** `2708` vértices · `1945` faces · `3890` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.48, 0.49] (Δ0.97) · Y:[5.02, 9.38] (Δ4.36) · Z:[-0.98, 1.40] (Δ2.38)
  - **Arestas (`.obj`):** mediana `0.0846` · máxima `0.3837` (`4.53×` mediana) · **`9.31%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#1E296B` (Tint Multiplicativo)
- **Média do Difuso Original:** `#FFFFFF` · RGB `[1, 1, 1]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[0.118, 0.161, 0.42]` → `Color(0.118, 0.161, 0.420, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/2616
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/405770286/scalpviking.mhclo · SHA-256: `e85f339186a65ff2dd7744ed0e9f997ab708d5465c91576fe9a907832af02c6a`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/1704274538/scalpviking.obj · SHA-256: `be41ade427cc766e3ddfe3232cae262271a635e553cd057583f4b2b007a31fd4`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/536/1127669040/scalpviking.mhmat · SHA-256: `c6609109184607a7d057ca63be731c618ade690b91123f09cb6f3bfafde191ac`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/536/1284650444/scalpVKG.png · SHA-256: `bc7d6fc79343b9692571c57842dfbc51459d8bb14b58df65a11e72a0033412e4`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Calçado / Botas | Ankle Boots Male | `1743` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | MargaretToigo | CC0 | `4120` | `#2D221C` | `[0.548, 0.452, 0.406]` |
| Barba / Bigode | Faun beard | `2356` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC0 | `10432` | `#1E3A8A` | `[0.629, 4, 4]` |
| Cabelo / Penteado | Scalp Viking | `2616` | `hm08` | **Encaixe OK ✓** | regular | RehmanPolanski | CC0 | `3890` | `#1E296B` | `[0.118, 0.161, 0.42]` |
| Calça / Saia | M Trousers 01 | `746` | `hm08` | **Encaixe OK ✓** | regular | Mindfront | CC-BY | `3236` | `#181B22` | `[0.094, 0.106, 0.133]` |
| Acessório | male classic jeans (belt) | `1656` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | punkduck | CC-BY | `1020` | `#121212` | `[0.62, 0.809, 0.862]` |
| Casaco / Jaqueta | Harvey_VestV1 | `272` | `hm08` | **Encaixe OK ✓** | regular | callharvey3d | CC-BY | `1416` | `#5C3A21` | `[0.564, 0.356, 0.202]` |
| Blusa / Camisa | Elvs Male muscle shirt1 | `1803` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `6256` | `#1C1C1E` | `[0.315, 0.315, 0.338]` |
| Sobrancelhas | Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) | `3460` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | WojackOWL | CC-BY | `944` | `#010179` | `[0.006, 0.006, 0.676]` |
| Acessório | Powerman bracers | `3685` | `hm08` | **Encaixe OK ✓** | regular | culturalibre | CC-BY | `1120` | `#1A1A1A` | `[0.169, 0.167, 0.168]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Calçado / Botas — Ankle Boots Male (`NID: 1743`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.57×0.22×0.34 m` · aresta med `1.54 cm` · máx `6.85 cm` · `>2×med: 11.89%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** MargaretToigo · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 16.9% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `2084` vértices · `2060` faces · `4120` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.60, 2.60] (Δ5.20) · Y:[-8.33, -6.41] (Δ1.92) · Z:[-0.53, 2.47] (Δ3.00)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1112` · máxima `0.514` (`4.62×` mediana) · **`16.95%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#2D221C` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.42` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_1743_albedo.png`
- **Média do Difuso Original:** `#524B45` · RGB `[0.322, 0.295, 0.271]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.548, 0.452, 0.406]` → Godot: `Color(0.548, 0.452, 0.406, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1743
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/720949648/boots_ankle_male.mhclo
  - **SHA-256 (`.mhclo`):** `0143dbcfdac444a42af339bcc65352af8ad6d8d2519457aa1aff89a639dd554a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1391865318/boots_ankle_male.obj
  - **SHA-256 (`.obj`):** `b23f306d072e5ec89b5958242111e647a76db374a8ff219b006010ff2e504294`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1532475373/boots_ankle_male.mhmat
  - **SHA-256 (`.mhmat`):** `0731fd75bc7333f83010e64d9d5ff7441a0067bc79e3baf489f9ec7abcb47aba`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1408591338/BootsAnkleM.png
  - **SHA-256 (difuso):** `0e476df27c5ddebca2c55ce889abd46387ba405f34833de81db466d1a4b1ca5b`

#### Barba / Bigode — Faun beard (`NID: 2356`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.14×0.09×0.11 m` · aresta med `0.23 cm` · máx `1.10 cm` · `>2×med: 3.03%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `5218` vértices · `5216` faces · `10432` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.67, 0.67] (Δ1.34) · Y:[6.90, 7.77] (Δ0.87) · Z:[0.55, 1.59] (Δ1.04)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0199` · máxima `0.1021` (`5.12×` mediana) · **`2.78%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1E3A8A` (Tint Multiplicativo)
- **Material / Textura IA:** `hair` · Rugosidade `0.45` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_2356_albedo.png`
- **Média do Difuso Original:** `#300900` · RGB `[0.187, 0.034, 0]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.629, 4, 4]` → Godot: `Color(0.629, 4.000, 4.000, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2356
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1599606850/faun_beard.mhclo
  - **SHA-256 (`.mhclo`):** `a13f5810f1dbf6c18146a1107758bb6b4fd10b9cac1c8106afea43bd384bca0a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1565254240/faun_beard.obj
  - **SHA-256 (`.obj`):** `a4724d225b813d31aa98846541cff8002e7c4d311ecd6abcc83ef4fcc3141084`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1528772984/faun_beard.mhmat
  - **SHA-256 (`.mhmat`):** `c070de4e8bcc0bcdbdcca35d9503d1d7378bf9aeeef69b67a9c7d7878027bba4`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/22363408/brown.png
  - **SHA-256 (difuso):** `74e9328fc5dc5149c3cb3b0deac362a6cc15738bd81fd9a053f14debcaa28543`

#### Calça / Saia — M Trousers 01 (`NID: 746`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.59×1.08×0.27 m` · aresta med `3.23 cm` · máx `6.05 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Mindfront · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1719` vértices · `1618` faces · `3236` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.61, 2.62] (Δ5.23) · Y:[-7.66, 2.35] (Δ10.01) · Z:[-1.06, 1.41] (Δ2.48)
  - **Comprimento de Arestas (`.obj`):** mediana `0.258` · máxima `0.4541` (`1.76×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#181B22` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_746_albedo.png`
- **Média do Difuso Original:** `#FFFFFF` · RGB `[1, 1, 1]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.094, 0.106, 0.133]` → Godot: `Color(0.094, 0.106, 0.133, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/746
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/2087198175/m_trousers_01.mhclo
  - **SHA-256 (`.mhclo`):** `8b0e1764cfe03d03eeec9d3a89326df99d446c0842f52c3def5c0f23dfe3d30f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1010496328/m_trousers_01.obj
  - **SHA-256 (`.obj`):** `8866ae70637c11d6944738e50819609096749a4acb7d3ccef6533cc029607121`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/851739405/m_trousers_01.mhmat
  - **SHA-256 (`.mhmat`):** `cc339e7c4094594264b4761f4ff7154e8c5e94c2d33529e355be6f68e2ab9d10`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1050913196/M_Trousers_01.png
  - **SHA-256 (difuso):** `não disponível`

#### Acessório — male classic jeans (belt) (`NID: 1656`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.36×0.08×0.26 m` · aresta med `2.02 cm` · máx `4.72 cm` · `>2×med: 2.48%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** punkduck · **Licença:** CC-BY · **z_depth:** `54`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 36.4% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `518` vértices · `510` faces · `1020` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.65, 1.65] (Δ3.30) · Y:[1.65, 2.47] (Δ0.82) · Z:[-0.80, 1.59] (Δ2.39)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1032` · máxima `0.4297` (`4.17×` mediana) · **`36.36%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121212` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.45` · Metálico `0.05` · PNG gerado: `textures/mh_assets/asset_1656_albedo.png`
- **Média do Difuso Original:** `#1D1615` · RGB `[0.114, 0.087, 0.082]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.62, 0.809, 0.862]` → Godot: `Color(0.620, 0.809, 0.862, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1656
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/128518754/belt4-male-cjeans.mhclo
  - **SHA-256 (`.mhclo`):** `ec60d037c75e2a357f0718c0e33d2039566f3d2db5d0e66f57523a2672799044`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1213608841/belt4-male-cjeans.obj
  - **SHA-256 (`.obj`):** `cab11861dfe4255516b2832ba8b07427dde64a9c59ad10f17e6ac50a9d6ee748`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1079791359/belt4-male-cjeans.mhmat
  - **SHA-256 (`.mhmat`):** `d47caecdd4902aad262889410910e2df9f539c68c47f666ae0ad5b67a314ba57`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1665/1085658777/belt4-male-cjeans.png
  - **SHA-256 (difuso):** `603ed5f950ce2a5bfb618008063bbec05ea3d783a74141cb6d21d1e135d99898`

#### Casaco / Jaqueta — Harvey_VestV1 (`NID: 272`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.50×0.63×0.32 m` · aresta med `3.06 cm` · máx `7.42 cm` · `>2×med: 0.54%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** callharvey3d · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `783` vértices · `708` faces · `1416` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-1.98, 1.98] (Δ3.96) · Y:[0.43, 5.92] (Δ5.49) · Z:[-0.75, 1.70] (Δ2.45)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2073` · máxima `0.4777` (`2.3×` mediana) · **`0.54%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#5C3A21` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.48` · Metálico `0.04` · PNG gerado: `textures/mh_assets/asset_272_albedo.png`
- **Média do Difuso Original:** `#A3A3A3` · RGB `[0.639, 0.639, 0.639]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.564, 0.356, 0.202]` → Godot: `Color(0.564, 0.356, 0.202, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/272
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1256/336261267/harvey_vestv1.mhclo
  - **SHA-256 (`.mhclo`):** `669a7ef40746a45cc6cdfce266d6dfcfcf71f8cdb94481b3d1445030451517dd`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1256/2143802751/harvey_vestv1.obj
  - **SHA-256 (`.obj`):** `dfce9bd2674f7eeadba8bf62483ad500aa0db852c52a825c72a7c95ec0e42e71`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1256/1283563574/harvey_vestv1.mhmat
  - **SHA-256 (`.mhmat`):** `65be44d45006dc395e960beb8df4f495df20ceb39c65c264342486fefb13ceee`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1256/1253442657/vest.png
  - **SHA-256 (difuso):** `e9d04110ace3ce132a6184c5e3af080d46cbe2f4b52d5275a29f369078b17b88`

#### Blusa / Camisa — Elvs Male muscle shirt1 (`NID: 1803`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.57×0.52×0.30 m` · aresta med `1.60 cm` · máx `4.80 cm` · `>2×med: 0.34%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `3236` vértices · `3128` faces · `6256` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.24, 2.24] (Δ4.48) · Y:[2.18, 6.88] (Δ4.71) · Z:[-0.90, 1.54] (Δ2.44)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1166` · máxima `0.3147` (`2.7×` mediana) · **`0.57%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1C1C1E` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_1803_albedo.png`
- **Média do Difuso Original:** `#595959` · RGB `[0.348, 0.348, 0.348]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.315, 0.315, 0.338]` → Godot: `Color(0.315, 0.315, 0.338, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1803
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1913970404/mens_tanks_elvmuscle1f.mhclo
  - **SHA-256 (`.mhclo`):** `c3d9a9d34b1a6f53aca668654d660ecefd2f0669691a2671d0a3689573c562b3`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/661652708/mens_tanks_elvmuscle1f.obj
  - **SHA-256 (`.obj`):** `a305c255dccc1cd28ceb797b6262b3e1a5f61774324b0a6b2f240bf75502f913`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1409131938/mens_tanks_elvmuscle1f.mhmat
  - **SHA-256 (`.mhmat`):** `aa3b24f2f022c1e949d4916ffead0d80203647b2c70d5afb2841891efe34e0b9`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/389336348/toptex1.png
  - **SHA-256 (difuso):** `b1a28ecd914d9ee0b9aeba4fdf8e90f0feb686ba12760cacada0baa773c5f6ad`

#### Sobrancelhas — Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) (`NID: 3460`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.12×0.01×0.03 m` · aresta med `0.26 cm` · máx `0.60 cm` · `>2×med: 3.46%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 23.8% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `476` vértices · `472` faces · `944` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.11) · Y:[1.56, 1.57] (Δ0.02) · Z:[0.12, 0.15] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0017` · máxima `0.0051` (`2.97×` mediana) · **`23.83%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#010179` (Tint Multiplicativo)
- **Média do Difuso Original:** `#B3B3B3` · RGB `[0.702, 0.702, 0.702]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.006, 0.006, 0.676]` → Godot: `Color(0.006, 0.006, 0.676, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3460
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/574756910/Stylized_Eyebrows_B.mhclo
  - **SHA-256 (`.mhclo`):** `c7e0490e56e98db03005d2593e16fbd2d1936b9b80a42a4548540df346b64141`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/123205648/Stylized_Eyebrows_B.obj
  - **SHA-256 (`.obj`):** `2d5449e498d5c6b0c1c629fb4f253338dfbc772c5c4621af241bfc02817b388b`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/1995427886/Stylized_Eyebrows_B.mhmat
  - **SHA-256 (`.mhmat`):** `d59b5a512fe657984d46012bda7f01ddf6ec3668c837fd327150a0d4d847c9ef`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Acessório — Powerman bracers (`NID: 3685`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.23×0.12×0.13 m` · aresta med `1.43 cm` · máx `3.55 cm` · `>2×med: 6.9%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** culturalibre · **Licença:** CC-BY · **z_depth:** `70`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `560` vértices · `560` faces · `1120` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-5.24, 5.24] (Δ10.48) · Y:[2.32, 3.33] (Δ1.01) · Z:[1.27, 2.42] (Δ1.14)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1` · máxima `0.2786` (`2.79×` mediana) · **`10.36%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1A1A1A` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.82` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_3685_albedo.png`
- **Média do Difuso Original:** `#9A9C9B` · RGB `[0.604, 0.612, 0.608]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.169, 0.167, 0.168]` → Godot: `Color(0.169, 0.167, 0.168, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3685
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/888928748/powerman_bracers.mhclo
  - **SHA-256 (`.mhclo`):** `f9d62778680fc7263ff013ce0151f7964c00928bff1428d0853bf63bcd7254c2`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/1322992541/powerman_bracers.obj
  - **SHA-256 (`.obj`):** `1ea0e894701ce17ce43d2098113ed6c8a541c2fa67f719c21d7e641ae5542001`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/2132076899/powerman_bracers.mhmat
  - **SHA-256 (`.mhmat`):** `800f113435de4d7a9d219170849563fee6e31a15d5d8ac3beae853454e758234`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4881/432837341/powerman_bracers.png
  - **SHA-256 (difuso):** `e53be942981fa1163f10acd1bea853e8764aa68e2b2eaf771b71abc094578c71`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`32.434 tris`** (`17.302` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+22.434 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Ankle Boots Male | `1743` | 2084 | 2060 | **4120** | 41.2% | `ratio = 0.28` (→ ~1154 tris) |
| Faun beard | `2356` | 5218 | 5216 | **10432** | 104.3% | `ratio = 0.28` (→ ~2921 tris) |
| Scalp Viking | `2616` | 2708 | 1945 | **3890** | 38.9% | `ratio = 0.28` (→ ~1089 tris) |
| M Trousers 01 | `746` | 1719 | 1618 | **3236** | 32.4% | `ratio = 0.28` (→ ~906 tris) |
| male classic jeans (belt) | `1656` | 518 | 510 | **1020** | 10.2% | Manter `1.00` (sem decimate) |
| Harvey_VestV1 | `272` | 783 | 708 | **1416** | 14.2% | `ratio = 0.28` (→ ~396 tris) |
| Elvs Male muscle shirt1 | `1803` | 3236 | 3128 | **6256** | 62.6% | `ratio = 0.28` (→ ~1752 tris) |
| Stylized Eyebrows B (expressiva / angular toon — low-poly 3D) | `3460` | 476 | 472 | **944** | 9.4% | Manter `1.00` (sem decimate) |
| Powerman bracers | `3685` | 560 | 560 | **1120** | 11.2% | Manter `1.00` (sem decimate) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

### Acessórios & Equipamentos do Projeto

| Estado | Nome | Código | Categoria | Osso | Cor Principal | Cor Detalhe | URL / Fonte de Malha |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Oculto | Heavy Tactical Flashlight | `acc_proj_1797990263819_0` | `weapon` | `RightHand` | `#2B2B2B` | `#1A1A1A` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Climbing Carabiners & Harness | `acc_proj_1797990263819_1` | `bag` | `Hips` | `#63665A` | `#3E4235` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | EMF/EVP Detector Box | `acc_proj_1797990263819_2` | `bag` | `UpperChest` | `#2C2D2C` | `#141514` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Combat Wraps & Gloves | `acc_proj_1797990263819_3` | `bag` | `LeftHand` | `#D3C8B5` | `#3D3D3D` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Drop-Leg Holster & Pouches | `acc_proj_1797990263819_4` | `holster` | `Hips` | `#4A453C` | `#2C2822` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |
| Oculto | Rugged Hunting Knife & Sheath | `acc_proj_1797990263819_5` | `weapon` | `Hips` | `#8C5830` | `#2E251A` | **sem malha — apenas nome/cor** (placeholder procedural no preview) |

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `male` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `1.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.9` | Macro Slider | `macrodetails-height/Height` | `0.789 (190 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.92` | Macro Slider | `macrodetails-universal/Muscle` | `0.920` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.16` | Macro Slider | `macrodetails-universal/Weight` | `0.320` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.02` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.000` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.02` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.522 (delta 0.07)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `1.3` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `0.714` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `1.22` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `0.489` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.98` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.057` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `1.02` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `0.048` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.95` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.143` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.05` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.200` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `1.15` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `0.333` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `1.12` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `0.267` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1.08` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.145` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1.05` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.100` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.000` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `1.18` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `0.450` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `0.97` | Target (.target) | `head/head-scale-decr|incr` | `-0.136` | Escala global do crânio |
| Largura do Rosto | `face_width` | `1.05` | Target (.target) | `head/head-scale-horiz-decr|incr` | `0.143` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `0.97` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `-0.086` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.88` | Target (.target) | `head/head-angular-in|out` | `0.760` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `1.02` | Target (.target) | `chin/chin-height-decr|incr` | `0.044` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `0.78` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.594` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.74` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.740` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `1` | Target (.target) | `forehead/forehead-trans-forward` | `0.900` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `0.95` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `-0.143` | Escala da órbita e globo ocular |
| Espaçamento dos Olhos | `eye_spacing` | `1` | Target (.target) | `eyes/l-eye-trans-in|out + r-eye-trans-in|out` | `0.000` | Distância interpupilar |
| Inclinação dos Olhos | `eye_tilt` | `-0.6` | Target (.target) | `eyes/l-eye-corner1-up|down + r-eye-corner1-up|down` | `-0.600` | Inclinação geral dos olhos |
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
| Comprimento do Nariz | `nose_length` | `1.35` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `0.729` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.95` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.143` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `0.78` | Target (.target) | `nose/nose-hump-decr|incr` | `0.560` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1.05` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.143` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `1.21` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `0.467` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1.05` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.091` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0.28` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.280` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.2` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0.9` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.2` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0.75` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.15` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.95` · Boca Aberta `0.10` · Sorriso Irônico `0.00` · Sorriso `0.00` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `-52°` · Elevação `58°` · Intensidade `1.35` · Cor `#FFB86B` · Ambiente `0.24`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-23T02:08:22.465Z",
  "fit_validation_summary": {
    "total_equipped": 9,
    "fit_ok_count": 9,
    "distorted_count": 0,
    "suspicious_source_mesh_count": 3,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 9
    },
    "distorted_assets": []
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 32434,
    "total_asset_verts": 17302,
    "within_budget": false,
    "suggested_decimate_ratio": 0.28
  },
  "character": {
    "project_id": "proj_1797990263819",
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
    "skin_hex": "#DEB396",
    "underwear_style": "none",
    "underwear_hex": "#1C1C1E",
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
        "hex": "#00023D"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials02",
        "texture": "amber_wolf_eye.png",
        "mhmat": "amber_wolf_eye.mhmat",
        "hex": "#D99B26"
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
      "nid": 2616,
      "name": "Scalp Viking",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 2708,
        "faceCount": 1945,
        "triCount": 3890,
        "edgeCount": 4598,
        "bbox": {
          "min": [
            -0.481,
            5.022,
            -0.983
          ],
          "max": [
            0.487,
            9.377,
            1.398
          ],
          "size": [
            0.968,
            4.355,
            2.381
          ]
        },
        "medianEdgeLength": 0.0846,
        "maxEdgeLength": 0.3837,
        "longEdgeRatioPct": 9.31,
        "maxToMedianRatio": 4.53,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "RehmanPolanski",
      "license": "CC0",
      "chosen_color_hex": "#1E296B",
      "multiplicative_tint_rgb": [
        0.118,
        0.161,
        0.42
      ],
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo Viking trançado com coloração azul vibrante e reflexos roxos intensos, mantendo o acabamento PBR de fios capilares e detalhes de amarrações em couro.",
        "baseColorHex": "#1E296B",
        "secondaryColorHex": "#10163B",
        "accentColorHex": "#6D28D9",
        "roughness": 0.55,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.7,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "cabelo azul com reflexos roxos",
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
        "prompt": "cabelo azul com reflexos roxos"
      },
      "exported_texture_path": "textures/mh_assets/asset_2616_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "e85f339186a65ff2dd7744ed0e9f997ab708d5465c91576fe9a907832af02c6a",
        "obj": "be41ade427cc766e3ddfe3232cae262271a635e553cd057583f4b2b007a31fd4",
        "mhmat": "c6609109184607a7d057ca63be731c618ade690b91123f09cb6f3bfafde191ac",
        "diffuse": "bc7d6fc79343b9692571c57842dfbc51459d8bb14b58df65a11e72a0033412e4"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2616",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/405770286/scalpviking.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1704274538/scalpviking.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1127669040/scalpviking.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1284650444/scalpVKG.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/177889609/scalpviking.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1017244926/scalpVKG.jpg"
      }
    }
  },
  "makehuman_assets": [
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
            -0.287,
            -0.019,
            -0.06
          ],
          "max": [
            0.287,
            0.198,
            0.276
          ],
          "size": [
            0.574,
            0.217,
            0.336
          ]
        },
        "fitted_median_edge_m": 0.0154,
        "fitted_max_edge_m": 0.0685,
        "fitted_long_edge_pct": 11.89,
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
      "chosen_color_hex": "#2D221C",
      "diffuse_avg_hex": "#524B45",
      "diffuse_avg_rgb": [
        0.322,
        0.295,
        0.271
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.548,
        0.452,
        0.406
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Couro escuro de bota com granulação natural, acabamento acetinado com leve camada de verniz PBR e desgaste sutil.",
        "baseColorHex": "#2D221C",
        "secondaryColorHex": "#1A1310",
        "accentColorHex": "#4A3428",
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
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "Nenhum emblema aplicado para este calçado de couro escuro.",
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
        "prompt": "couro de bota escuro"
      },
      "exported_texture_path": "textures/mh_assets/asset_1743_albedo.png",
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
            -0.072,
            1.642,
            0.059
          ],
          "max": [
            0.072,
            1.736,
            0.172
          ],
          "size": [
            0.144,
            0.094,
            0.113
          ]
        },
        "fitted_median_edge_m": 0.0023,
        "fitted_max_edge_m": 0.011,
        "fitted_long_edge_pct": 3.03,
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
      "chosen_color_hex": "#1E3A8A",
      "diffuse_avg_hex": "#300900",
      "diffuse_avg_rgb": [
        0.187,
        0.034,
        0
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.629,
        4,
        4
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Barba estilizada de fauno com coloração em cabelo azul vibrante e reflexos roxos profundos, configurada com propriedades PBR otimizadas para fios.",
        "baseColorHex": "#1E3A8A",
        "secondaryColorHex": "#0A0B2E",
        "accentColorHex": "#7E22CE",
        "roughness": 0.45,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.5,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "cabelo azul com reflexos roxos",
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
        "prompt": "cabelo azul com reflexos roxos"
      },
      "exported_texture_path": "textures/mh_assets/asset_2356_albedo.png",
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
    },
    {
      "nid": 2616,
      "name": "Scalp Viking",
      "slot": "hair",
      "slot_label_pt": "Cabelo / Penteado",
      "raw_category": "Hair",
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
            -0.052,
            1.43,
            -0.12
          ],
          "max": [
            0.053,
            1.909,
            0.165
          ],
          "size": [
            0.105,
            0.479,
            0.285
          ]
        },
        "fitted_median_edge_m": 0.0106,
        "fitted_max_edge_m": 0.0441,
        "fitted_long_edge_pct": 12.17,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 2708,
        "faces": 1945,
        "triangles": 3890,
        "edges": 4598,
        "bbox_obj_units": {
          "min": [
            -0.481,
            5.022,
            -0.983
          ],
          "max": [
            0.487,
            9.377,
            1.398
          ],
          "size": [
            0.968,
            4.355,
            2.381
          ]
        },
        "median_edge_length": 0.0846,
        "max_edge_length": 0.3837,
        "long_edge_ratio_pct_over_2x_median": 9.31,
        "max_to_median_ratio": 4.53,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#1E296B",
      "diffuse_avg_hex": "#FFFFFF",
      "diffuse_avg_rgb": [
        1,
        1,
        1
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.118,
        0.161,
        0.42
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo Viking trançado com coloração azul vibrante e reflexos roxos intensos, mantendo o acabamento PBR de fios capilares e detalhes de amarrações em couro.",
        "baseColorHex": "#1E296B",
        "secondaryColorHex": "#10163B",
        "accentColorHex": "#6D28D9",
        "roughness": 0.55,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.1,
        "sheen": 0.7,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 16,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "cabelo azul com reflexos roxos",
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
        "prompt": "cabelo azul com reflexos roxos"
      },
      "exported_texture_path": "textures/mh_assets/asset_2616_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "e85f339186a65ff2dd7744ed0e9f997ab708d5465c91576fe9a907832af02c6a",
        "obj": "be41ade427cc766e3ddfe3232cae262271a635e553cd057583f4b2b007a31fd4",
        "mhmat": "c6609109184607a7d057ca63be731c618ade690b91123f09cb6f3bfafde191ac",
        "diffuse": "bc7d6fc79343b9692571c57842dfbc51459d8bb14b58df65a11e72a0033412e4"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/2616",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/405770286/scalpviking.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1704274538/scalpviking.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1127669040/scalpviking.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1284650444/scalpVKG.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/177889609/scalpviking.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/536/1017244926/scalpVKG.jpg"
      }
    },
    {
      "nid": 746,
      "name": "M Trousers 01",
      "slot": "bottom",
      "slot_label_pt": "Calça / Saia",
      "raw_category": "Pants",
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
            -0.293,
            0.059,
            -0.111
          ],
          "max": [
            0.293,
            1.144,
            0.159
          ],
          "size": [
            0.586,
            1.085,
            0.27
          ]
        },
        "fitted_median_edge_m": 0.0323,
        "fitted_max_edge_m": 0.0605,
        "fitted_long_edge_pct": 0,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1719,
        "faces": 1618,
        "triangles": 3236,
        "edges": 3333,
        "bbox_obj_units": {
          "min": [
            -2.606,
            -7.657,
            -1.064
          ],
          "max": [
            2.621,
            2.351,
            1.413
          ],
          "size": [
            5.226,
            10.008,
            2.477
          ]
        },
        "median_edge_length": 0.258,
        "max_edge_length": 0.4541,
        "long_edge_ratio_pct_over_2x_median": 0,
        "max_to_median_ratio": 1.76,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#181B22",
      "diffuse_avg_hex": "#FFFFFF",
      "diffuse_avg_rgb": [
        1,
        1,
        1
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.094,
        0.106,
        0.133
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Calça jeans escura desgastada com efeito estonado, costuras reforçadas e aspecto autêntico de uso prolongado.",
        "baseColorHex": "#181B22",
        "secondaryColorHex": "#2D3440",
        "accentColorHex": "#4A5568",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 16,
        "wearAmount": 0.65,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "Nenhuma estampa aplicada, focando no acabamento em denim escuro desgastado.",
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
        "prompt": "jeans escuro desgastado"
      },
      "exported_texture_path": "textures/mh_assets/asset_746_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "8b0e1764cfe03d03eeec9d3a89326df99d446c0842f52c3def5c0f23dfe3d30f",
        "obj": "8866ae70637c11d6944738e50819609096749a4acb7d3ccef6533cc029607121",
        "mhmat": "cc339e7c4094594264b4761f4ff7154e8c5e94c2d33529e355be6f68e2ab9d10",
        "diffuse": null
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/746",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/2087198175/m_trousers_01.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1010496328/m_trousers_01.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/851739405/m_trousers_01.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1050913196/M_Trousers_01.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/582678707/m_trousers_01.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1422/1538124875/M_Trousers_01_PIC.png"
      }
    },
    {
      "nid": 1656,
      "name": "male classic jeans (belt)",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Accessory",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "punkduck",
      "license": "CC-BY",
      "z_depth": 54,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.183,
            1.078,
            -0.087
          ],
          "max": [
            0.183,
            1.157,
            0.169
          ],
          "size": [
            0.365,
            0.079,
            0.256
          ]
        },
        "fitted_median_edge_m": 0.0202,
        "fitted_max_edge_m": 0.0472,
        "fitted_long_edge_pct": 2.48,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 518,
        "faces": 510,
        "triangles": 1020,
        "edges": 1023,
        "bbox_obj_units": {
          "min": [
            -1.648,
            1.653,
            -0.795
          ],
          "max": [
            1.648,
            2.471,
            1.593
          ],
          "size": [
            3.296,
            0.818,
            2.388
          ]
        },
        "median_edge_length": 0.1032,
        "max_edge_length": 0.4297,
        "long_edge_ratio_pct_over_2x_median": 36.36,
        "max_to_median_ratio": 4.17,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "36.4% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#121212",
      "diffuse_avg_hex": "#1D1615",
      "diffuse_avg_rgb": [
        0.114,
        0.087,
        0.082
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.62,
        0.809,
        0.862
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Couro preto clássico para cinto com textura de grão de couro natural e leve brilho acetinado.",
        "baseColorHex": "#121212",
        "secondaryColorHex": "#0A0A0A",
        "accentColorHex": "#333333",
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
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "couro de cinto preto",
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
        "prompt": "couro de cinto preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_1656_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "ec60d037c75e2a357f0718c0e33d2039566f3d2db5d0e66f57523a2672799044",
        "obj": "cab11861dfe4255516b2832ba8b07427dde64a9c59ad10f17e6ac50a9d6ee748",
        "mhmat": "d47caecdd4902aad262889410910e2df9f539c68c47f666ae0ad5b67a314ba57",
        "diffuse": "603ed5f950ce2a5bfb618008063bbec05ea3d783a74141cb6d21d1e135d99898"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1656",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/128518754/belt4-male-cjeans.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1213608841/belt4-male-cjeans.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1079791359/belt4-male-cjeans.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1085658777/belt4-male-cjeans.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1430462064/belt4-male-cjeans.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1665/1808453952/belt4-male-cjeans-example.jpg"
      }
    },
    {
      "nid": 272,
      "name": "Harvey_VestV1",
      "slot": "outerwear",
      "slot_label_pt": "Casaco / Jaqueta",
      "raw_category": "Shirt/T-shirt/Sweater",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "callharvey3d",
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
            1.016,
            -0.131
          ],
          "max": [
            0.249,
            1.649,
            0.19
          ],
          "size": [
            0.499,
            0.633,
            0.32
          ]
        },
        "fitted_median_edge_m": 0.0306,
        "fitted_max_edge_m": 0.0742,
        "fitted_long_edge_pct": 0.54,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 783,
        "faces": 708,
        "triangles": 1416,
        "edges": 1492,
        "bbox_obj_units": {
          "min": [
            -1.982,
            0.43,
            -0.746
          ],
          "max": [
            1.982,
            5.916,
            1.701
          ],
          "size": [
            3.964,
            5.486,
            2.447
          ]
        },
        "median_edge_length": 0.2073,
        "max_edge_length": 0.4777,
        "long_edge_ratio_pct_over_2x_median": 0.54,
        "max_to_median_ratio": 2.3,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#5C3A21",
      "diffuse_avg_hex": "#A3A3A3",
      "diffuse_avg_rgb": [
        0.639,
        0.639,
        0.639
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.564,
        0.356,
        0.202
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Couro marrom desgastado com textura de grão natural, acabamento envelhecido e reflexos sutis de verniz para jaqueta rústica de personagem.",
        "baseColorHex": "#5C3A21",
        "secondaryColorHex": "#3A2213",
        "accentColorHex": "#8C5830",
        "roughness": 0.48,
        "metalness": 0.04,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.25,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 16,
        "wearAmount": 0.45,
        "hasCustomEmblem": false,
        "emblemArtStyle": "emblem_patch",
        "emblemArtBrief": "couro marrom  desgastadi para jaqueta",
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
        "prompt": "couro marrom  desgastadi para jaqueta"
      },
      "exported_texture_path": "textures/mh_assets/asset_272_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "669a7ef40746a45cc6cdfce266d6dfcfcf71f8cdb94481b3d1445030451517dd",
        "obj": "dfce9bd2674f7eeadba8bf62483ad500aa0db852c52a825c72a7c95ec0e42e71",
        "mhmat": "65be44d45006dc395e960beb8df4f495df20ceb39c65c264342486fefb13ceee",
        "diffuse": "e9d04110ace3ce132a6184c5e3af080d46cbe2f4b52d5275a29f369078b17b88"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/272",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/336261267/harvey_vestv1.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/2143802751/harvey_vestv1.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/1283563574/harvey_vestv1.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/1253442657/vest.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/1728945038/Harvey_VestV1.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/1256/540207158/HarveyVestV1.png"
      }
    },
    {
      "nid": 1803,
      "name": "Elvs Male muscle shirt1",
      "slot": "top",
      "slot_label_pt": "Blusa / Camisa",
      "raw_category": "Shirt/T-shirt/Sweater",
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
            -0.285,
            1.126,
            -0.117
          ],
          "max": [
            0.286,
            1.641,
            0.179
          ],
          "size": [
            0.571,
            0.515,
            0.296
          ]
        },
        "fitted_median_edge_m": 0.016,
        "fitted_max_edge_m": 0.048,
        "fitted_long_edge_pct": 0.34,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 3236,
        "faces": 3128,
        "triangles": 6256,
        "edges": 6366,
        "bbox_obj_units": {
          "min": [
            -2.238,
            2.176,
            -0.903
          ],
          "max": [
            2.239,
            6.885,
            1.538
          ],
          "size": [
            4.477,
            4.709,
            2.441
          ]
        },
        "median_edge_length": 0.1166,
        "max_edge_length": 0.3147,
        "long_edge_ratio_pct_over_2x_median": 0.57,
        "max_to_median_ratio": 2.7,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#1C1C1E",
      "diffuse_avg_hex": "#595959",
      "diffuse_avg_rgb": [
        0.348,
        0.348,
        0.348
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.315,
        0.315,
        0.338
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Camiseta justa de malha com padrão de camuflagem de manchas de jaguar preto para caça, apresentando alta resistência e estilo tático.",
        "baseColorHex": "#1C1C1E",
        "secondaryColorHex": "#2C2C2E",
        "accentColorHex": "#0A0A0A",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.3,
        "doubleSide": true,
        "weavePattern": "camo",
        "patternScale": 18,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemArtStyle": "streetwear_cyberpunk",
        "emblemArtBrief": "camiseta de caça com padrão de manchas de jaguar preto",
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
        "prompt": "camiseta de caça com padrão de manchas de jaguar preto"
      },
      "exported_texture_path": "textures/mh_assets/asset_1803_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "c3d9a9d34b1a6f53aca668654d660ecefd2f0669691a2671d0a3689573c562b3",
        "obj": "a305c255dccc1cd28ceb797b6262b3e1a5f61774324b0a6b2f240bf75502f913",
        "mhmat": "aa3b24f2f022c1e949d4916ffead0d80203647b2c70d5afb2841891efe34e0b9",
        "diffuse": "b1a28ecd914d9ee0b9aeba4fdf8e90f0feb686ba12760cacada0baa773c5f6ad"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1803",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1913970404/mens_tanks_elvmuscle1f.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/661652708/mens_tanks_elvmuscle1f.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1409131938/mens_tanks_elvmuscle1f.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/389336348/toptex1.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1871732268/mens_tanks_elvmuscle1f.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/408511394/tankopill.png"
      }
    },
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
            -0.06,
            1.785,
            0.142
          ],
          "max": [
            0.06,
            1.799,
            0.171
          ],
          "size": [
            0.12,
            0.014,
            0.029
          ]
        },
        "fitted_median_edge_m": 0.0026,
        "fitted_max_edge_m": 0.006,
        "fitted_long_edge_pct": 3.46,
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
      "chosen_color_hex": "#010179",
      "diffuse_avg_hex": "#B3B3B3",
      "diffuse_avg_rgb": [
        0.702,
        0.702,
        0.702
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.006,
        0.006,
        0.676
      ],
      "use_original_texture": false,
      "material_spec": null,
      "exported_texture_path": null,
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
      "nid": 3685,
      "name": "Powerman bracers",
      "slot": "accessory",
      "slot_label_pt": "Acessório",
      "raw_category": "Accessory",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "culturalibre",
      "license": "CC-BY",
      "z_depth": 70,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.613,
            1.134,
            0.138
          ],
          "max": [
            0.613,
            1.251,
            0.27
          ],
          "size": [
            1.227,
            0.117,
            0.132
          ]
        },
        "fitted_median_edge_m": 0.0143,
        "fitted_max_edge_m": 0.0355,
        "fitted_long_edge_pct": 6.9,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 560,
        "faces": 560,
        "triangles": 1120,
        "edges": 1120,
        "bbox_obj_units": {
          "min": [
            -5.241,
            2.317,
            1.272
          ],
          "max": [
            5.241,
            3.325,
            2.416
          ],
          "size": [
            10.481,
            1.008,
            1.144
          ]
        },
        "median_edge_length": 0.1,
        "max_edge_length": 0.2786,
        "long_edge_ratio_pct_over_2x_median": 10.36,
        "max_to_median_ratio": 2.79,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#1A1A1A",
      "diffuse_avg_hex": "#9A9C9B",
      "diffuse_avg_rgb": [
        0.604,
        0.612,
        0.608
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.169,
        0.167,
        0.168
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Braceletes de tecido preto com listras brancas estilo esportivo/streetwear, simulando tecido de malha com trama de algodão e alta opacidade.",
        "baseColorHex": "#1A1A1A",
        "secondaryColorHex": "#FFFFFF",
        "accentColorHex": "#FFFFFF",
        "roughness": 0.82,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.35,
        "doubleSide": true,
        "weavePattern": "knit_rib",
        "patternScale": 12,
        "wearAmount": 0.1,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "faixas de pano preto com listras brancas",
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 45,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "faixas de pano preto com listras brancas"
      },
      "exported_texture_path": "textures/mh_assets/asset_3685_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "f9d62778680fc7263ff013ce0151f7964c00928bff1428d0853bf63bcd7254c2",
        "obj": "1ea0e894701ce17ce43d2098113ed6c8a541c2fa67f719c21d7e641ae5542001",
        "mhmat": "800f113435de4d7a9d219170849563fee6e31a15d5d8ac3beae853454e758234",
        "diffuse": "e53be942981fa1163f10acd1bea853e8764aa68e2b2eaf771b71abc094578c71"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3685",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/888928748/powerman_bracers.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1322992541/powerman_bracers.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/2132076899/powerman_bracers.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/432837341/powerman_bracers.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/1251769918/powerman_bracers.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/4881/149346138/powerman_bracers image.png"
      }
    }
  ],
  "project_accessories": [
    {
      "id": "acc_proj_1797990263819_0",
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
      "id": "acc_proj_1797990263819_1",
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
      "id": "acc_proj_1797990263819_2",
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
      "id": "acc_proj_1797990263819_3",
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
      "id": "acc_proj_1797990263819_4",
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
      "id": "acc_proj_1797990263819_5",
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
    "height_m": 1.9,
    "head_scale": 0.97,
    "neck_length": 1,
    "neck_thickness": 1.18,
    "shoulder_width": 1.3,
    "chest_volume": 1.22,
    "bust_volume": 0.02,
    "waist_width": 0.98,
    "hip_width": 1.02,
    "glute_volume": 0.95,
    "arm_length": 1.05,
    "arm_thickness": 1.15,
    "leg_length": 1.02,
    "leg_thickness": 1.12,
    "hand_scale": 1.08,
    "foot_scale": 1.05,
    "muscle_definition": 0.92,
    "body_fat": 0.16,
    "posture_slouch": 0.2,
    "face_width": 1.05,
    "jaw_width": 0.97,
    "jaw_sharpness": 0.88,
    "chin_length": 1.02,
    "cheekbone_prominence": 0.78,
    "cheek_hollow": 0.74,
    "brow_ridge": 1,
    "eye_size": 0.95,
    "eye_spacing": 1,
    "eye_tilt": -0.6,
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
    "nose_length": 1.35,
    "nose_width": 0.95,
    "nose_bridge": 0.78,
    "mouth_width": 1.05,
    "lip_fullness": 1.21,
    "ear_size": 1.05,
    "ear_pointiness": 0.28,
    "skin_hex": "#DEB396",
    "hair_hex": "#201B18",
    "hair_accent_hex": "#3A332F",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 1.05,
    "eye_left_hex": "#00023D",
    "eye_right_hex": "#D99B26",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials02",
    "eye_right_texture": "amber_wolf_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#1C1C1E",
    "underwear_style": "none",
    "facial_scar": 0.75,
    "facial_hair": 0.9,
    "eyeliner_intensity": 0.2,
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
      "studio_value": 1.9,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.789 (190 cm)"
    },
    {
      "studio_key": "muscle_definition",
      "studio_value": 0.92,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Muscle",
      "mpfb_value": "0.920"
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
      "studio_value": 1.3,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "0.714"
    },
    {
      "studio_key": "chest_volume",
      "studio_value": 1.22,
      "status": "mpfb_target",
      "mpfb_parameter": "torso/torso-scale-horiz + torso/torso-scale-depth",
      "mpfb_value": "0.489"
    },
    {
      "studio_key": "waist_width",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "stomach/stomach-waist-decr|incr",
      "mpfb_value": "-0.057"
    },
    {
      "studio_key": "hip_width",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "0.048"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.143"
    },
    {
      "studio_key": "arm_length",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-length + lowerarm-length",
      "mpfb_value": "0.200"
    },
    {
      "studio_key": "arm_thickness",
      "studio_value": 1.15,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "0.333"
    },
    {
      "studio_key": "leg_thickness",
      "studio_value": 1.12,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperleg-scale-depth + lowerleg-scale-depth",
      "mpfb_value": "0.267"
    },
    {
      "studio_key": "hand_scale",
      "studio_value": 1.08,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "0.145"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "0.100"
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
      "studio_value": 1.18,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "0.450"
    },
    {
      "studio_key": "head_scale",
      "studio_value": 0.97,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-decr|incr",
      "mpfb_value": "-0.136"
    },
    {
      "studio_key": "face_width",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-horiz-decr|incr",
      "mpfb_value": "0.143"
    },
    {
      "studio_key": "jaw_width",
      "studio_value": 0.97,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "-0.086"
    },
    {
      "studio_key": "jaw_sharpness",
      "studio_value": 0.88,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-angular-in|out",
      "mpfb_value": "0.760"
    },
    {
      "studio_key": "chin_length",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-height-decr|incr",
      "mpfb_value": "0.044"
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
      "studio_value": 0.74,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-inner-decr + r-cheek-inner-decr",
      "mpfb_value": "-0.740"
    },
    {
      "studio_key": "brow_ridge",
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.900"
    },
    {
      "studio_key": "eye_size",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-scale + r-eye-scale",
      "mpfb_value": "-0.143"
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
      "studio_value": -0.6,
      "status": "mpfb_target",
      "mpfb_parameter": "eyes/l-eye-corner1-up|down + r-eye-corner1-up|down",
      "mpfb_value": "-0.600"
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
      "studio_value": 1.35,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "0.729"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "-0.143"
    },
    {
      "studio_key": "nose_bridge",
      "studio_value": 0.78,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-hump-decr|incr",
      "mpfb_value": "0.560"
    },
    {
      "studio_key": "mouth_width",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-scale-horiz-decr|incr",
      "mpfb_value": "0.143"
    },
    {
      "studio_key": "lip_fullness",
      "studio_value": 1.21,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "0.467"
    },
    {
      "studio_key": "ear_size",
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-scale + r-ear-scale",
      "mpfb_value": "0.091"
    },
    {
      "studio_key": "ear_pointiness",
      "studio_value": 0.28,
      "status": "mpfb_target",
      "mpfb_parameter": "ears/l-ear-shape-pointed + r-ear-shape-pointed",
      "mpfb_value": "0.280"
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
      "studio_value": 0.85,
      "status": "studio_only",
      "mpfb_parameter": "— (sem target MPFB2)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "facial_hair",
      "studio_value": 0.9,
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
      "studio_value": 0.75,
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
    "blink": 0.15,
    "jaw_open": 0.1,
    "smile": 0,
    "frown_anger": 0.95,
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
      "shadow_color_hex": "#1A2438",
      "rim_color_hex": "#895893",
      "rim_intensity": 0.72,
      "rim_power": 3.2,
      "hatch_density": 14,
      "hatch_strength": 0.32,
      "hatch_fade_start": 2.5,
      "hatch_fade_end": 9.5,
      "outline_thickness": 0.035,
      "outline_color_hex": "#22002E",
      "specular_strength": 0.25,
      "preserve_dark_blacks": 1,
      "black_luma_ceiling": 0.085
    },
    "studio_uniforms": {
      "bands": 3,
      "outlineThickness": 2.2,
      "outlineColor": "#22002E",
      "shadowTint": "#1A2438",
      "rimIntensity": 0.72,
      "rimColor": "#895893",
      "hatchDensity": 14,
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
| `shadow_color` | `#1A2438` | Tint frio/noir da área sombreada |
| `rim_color` / `rim_intensity` | `#895893` · `0.72` | Recorte de silhueta Fresnel colorido |
| `hatch_strength` / `hatch_density` | `0.32` · `14` | Hachura de nanquim na sombra (com fade `2.5m..9.5m`) |
| `outline_thickness` / `outline_color` | `0.035` · `#22002E` | Contorno inverted-hull no `next_pass` |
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
uniform vec3 shadow_color : source_color = vec3(0.102, 0.141, 0.220);
uniform float shadow_mix_strength : hint_range(0.0, 1.0) = 0.72;

// --- Rim Light Colorido ---
uniform vec3 rim_color : source_color = vec3(0.537, 0.345, 0.576);
uniform float rim_intensity : hint_range(0.0, 1.5) = 0.720;
uniform float rim_power : hint_range(1.2, 6.0) = 3.20;

// --- Hachura / Linhas de Nanquim (com atenuação por distância) ---
uniform float hatch_strength : hint_range(0.0, 1.0) = 0.320;
uniform float hatch_density : hint_range(4.0, 48.0) = 14.00;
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

uniform float outline_thickness : hint_range(0.0, 0.035) = 0.0350;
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
    mat.set_shader_parameter("shadow_color", Color(0.102, 0.141, 0.220, 1.0))
    mat.set_shader_parameter("rim_color", Color(0.537, 0.345, 0.576, 1.0))
    mat.set_shader_parameter("rim_intensity", 0.720)
    mat.set_shader_parameter("hatch_density", 14.00)
    mat.set_shader_parameter("hatch_strength", 0.0 if is_eye else 0.320)
    mat.set_shader_parameter("specular_strength", 0.75 if is_eye else 0.250)
    mat.set_shader_parameter("preserve_dark_blacks", 1.00)
    mat.set_shader_parameter("black_luma_ceiling", 0.085)

    # Contorno invertido (next_pass) — desativado nos olhos para não borrar a esclera
    if not is_eye and 0.0350 > 0.0:
        var outline_mat := ShaderMaterial.new()
        outline_mat.shader = outline_shader
        outline_mat.set_shader_parameter("outline_thickness", 0.0350)
        outline_mat.set_shader_parameter("outline_color", Color(0.133, 0.000, 0.180, 1.0))
        mat.next_pass = outline_mat

    mesh_instance.set_surface_override_material(surface_idx, mat)
```
