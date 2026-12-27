# Ficha Técnica Verificável — LUIZ-NERO-V1

> Documento técnico portável e verificável gerado pelo **Goblin Model Studio** para replicação determinística no pipeline **Blender 5.3 + MPFB2 + Godot 4.8 (`gl_compatibility`)**.

> [!WARNING]
> **⚠ DISTORÇÃO VISÍVEL NO PREVIEW 3D (1 de 7 peças):** As peças abaixo apresentaram distorção geométrica ao aplicar o fit baricêntrico `.mhclo` no viewport 3D (mantidas por escolha manual do usuário):
> - **Sagerfrog's Glasses 03** (`NID: 3333` · basemesh informativo: `hm08`): Malha esticada no encaixe (aresta máx 5.5 cm · 36.5× mediana) · 31.1% das arestas > 2× mediana após fit (malha irregular)

## 1. Identidade, Gênero & Base 3D

| Campo | Valor |
| :--- | :--- |
| **Nome do Personagem / Projeto** | LUIZ-NERO-V1 |
| **Código do Projeto** | `proj_1797869424415` |
| **Gênero do Modelo** | **Homem** (`male`) · MPFB2 `Gender = 1.00` |
| **Altura Total** | 1.95 m (195 cm) |
| **Família Anatômica** | Noir Graphic (The Wolf Among Us / Alan Wake / Arcane) (`noir_graphic`) |
| **Estilo de Arte** | `realistic` |
| **Pipeline Alvo** | Blender 5.3 + MPFB2 (`hm09`) + godot_4_8 (`gl_compatibility`) |
| **Malha Base 3D** | MakeHuman / MPFB2 Base Oficial (CC0 · 19.158 vértices · 53 ossos) — https://github.com/makehumancommunity/makehuman |
| **Cor da Pele** | `#E0B79B` |
| **Roupa Base (Somente Preview)** | Sem Roupa Base (Pele Pura) (`none`) · Cor `#222222` — _sem malha externa_ |
| **Exportado em (UTC)** | `2026-12-23T01:14:34.870Z` |

## 2. Olhos — Packs MPFB2 Reais & Heterocromia Calibrada por Disco

- **Heterocromia (1 olho de cada cor/textura):** Não (mesmo material em ambos os olhos)
- **Calibração do Disco da Íris:** **`52%`** do diâmetro visível do globo ocular → **`245 px`** em textura `1024×1024` (referência validada: `52%` = `245 px` com esclera visível nos cantos e pupila preto puro `#040406`).
- **URL Oficial dos Asset Packs MPFB2:** https://www.makehumancommunity.org/content/asset_packs.html

| Olho | Malha | Pack MPFB2 | Textura / `.mhmat` | Cor Alvo (Hex) | Disco Íris (%) | Diâmetro em 1024² |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Olho Esquerdo** | `eye_l` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#5A7285` | `52%` | `245 px` |
| **Olho Direito** | `eye_r` | `system_eye_materials01` | `grey_steel_eye.png` / `grey_steel_eye.mhmat` | `#5A7285` | `52%` | `245 px` |

### 2.1 Formato dos Olhos (Targets Oficiais MakeHuman CC0 — `eyes/*.target`)

- **Preset de Formato dos Olhos:** **Padrão MakeHuman** (`default`)
- _Usando formato padrão neutro do MakeHuman (todos os deltas `eyes/*.target` em `0.000`)._

## 3. Cabelo / Penteado

- **Origem:** Asset 3D MakeHuman Community (`.mhclo` + `.obj`)
- **Nome:** Elvs Maxwell Hair
- **Código (MakeHuman NID):** `1639`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Autor:** Elvaerwyn
- **Licença:** CC-BY
- **Estatísticas da Malha-Fonte (`.obj`):** `765` vértices · `1468` faces · `1468` tris
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.93, 0.90] (Δ1.83) · Y:[7.33, 9.55] (Δ2.22) · Z:[-0.50, 1.76] (Δ2.26)
  - **Arestas (`.obj`):** mediana `0.1204` · máxima `0.4053` (`3.37×` mediana) · **`9.86%` acima de 2× mediana**
- **Cor Alvo Escolhida:** `#C8A16B` (Tint Multiplicativo)
- **Média do Difuso Original:** `#7A0D0B` · RGB `[0.48, 0.051, 0.042]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint p/ Blender/Godot):** `[1.635, 4, 4]` → `Color(1.635, 4.000, 4.000, 1.0)`
- **Página Oficial (NID):** https://www.makehumancommunity.org/node/1639
- **URL `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1954181530/maxwell_hair_mh.mhclo · SHA-256: `fff6f231faf78d8b7fe83452063433325bd62dd3b0456d3eb53b1192446cedd9`
- **URL `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1800781947/maxwell_hair_mh.obj · SHA-256: `c62a26b1cf6001dd0d682acb379f1adcad988f13a938c5ec27da7a42b8a3c188`
- **URL `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/653622773/maxwell_hair_mh.mhmat · SHA-256: `dfe817b16524d809002f89b358c1ee0f819870111338bb162c6c5061df147cae`
- **URL Difuso:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1333551463/maxhairtex6.png · SHA-256: `07c371cc0e9717ff1b0c6dec3ed782e1c91d8a100160264a1a805b424673d764`

## 4. Roupas, Calçados & Acessórios MakeHuman (Target 3D, Estatísticas `.obj`, SHA-256 & Tint RGB)

### Tabela Resumo de Todos os Assets MakeHuman Equipados

| Slot | Nome | NID | Basemesh (info) | Status Target (Preview 3D) | Malha-Fonte (`.obj`) | Autor | Licença | Tris | Cor Alvo | Tint Multiplicativo RGB |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| Sobrancelhas | Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | `hm08` | **Encaixe OK ✓** | regular | WojackOWL | CC-BY | `400` | `#3D3027` | `[0.477, 0.375, 0.305]` |
| Cabelo / Penteado | Elvs Maxwell Hair | `1639` | `hm08` | **Encaixe OK ✓** | regular | Elvaerwyn | CC-BY | `1468` | `#C8A16B` | `[1.635, 4, 4]` |
| Calça / Saia | M Trousers 01 | `746` | `hm08` | **Encaixe OK ✓** | regular | Mindfront | CC-BY | `3236` | `#1F242D` | `[0.122, 0.141, 0.176]` |
| Blusa / Camisa | Male Polo Shirt | `2909` | `hm08` | **Encaixe OK ✓** | regular | namuhekam | CC0 | `4106` | `#121214` | `[0.088, 0.088, 0.098]` |
| Calçado / Botas | Ankle Boots Male | `1743` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | MargaretToigo | CC0 | `4120` | `#3A322C` | `[0.706, 0.664, 0.638]` |
| Casaco / Jaqueta | Elvs Ladies Leather Jacket | `1955` | `hm08` | **Encaixe OK ✓** | ⚠ malha suspeita — testar no preview | Elvaerwyn | CC-BY | `40577` | `#1C1C1E` | `[0.582, 0.585, 0.648]` |
| Acessório | Sagerfrog's Glasses 03 | `3333` | `hm08` | **⚠ Distorção visível no preview** | ⚠ malha suspeita — testar no preview | spamrakuen | CC0 | `3284` | `#D0E8FF` | `[1.715, 2.031, 2.308]` |

### Manifesto Completo de Target 3D, Estatísticas `.obj`, URLs, SHA-256 & Tint por Peça

#### Sobrancelhas — Stylized Eyebrows A (espessa / reta toon — low-poly 3D) (`NID: 3459`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.12×0.01×0.03 m` · aresta med `0.31 cm` · máx `0.54 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** WojackOWL · **Licença:** CC-BY · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `204` vértices · `200` faces · `400` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.05, 0.05] (Δ0.10) · Y:[1.56, 1.57] (Δ0.01) · Z:[0.12, 0.14] (Δ0.03)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0022` · máxima `0.0045` (`2.08×` mediana) · **`1.5%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#3D3027` (Tint Multiplicativo)
- **Média do Difuso Original:** `#808080` · RGB `[0.502, 0.502, 0.502]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.477, 0.375, 0.305]` → Godot: `Color(0.477, 0.375, 0.305, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3459
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/985429405/Stylized_Eyebrows.mhclo
  - **SHA-256 (`.mhclo`):** `554a58c4b9b58a06afc2325f627894e3d084a25eeea9841b9c0bbf25bf32280f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/404607995/Stylized_Eyebrows.obj
  - **SHA-256 (`.obj`):** `32a34952f11d8749fd288e8b9774b8eea554f186c58b9f85b30bb2ddc9d599f8`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/8124/190940088/Stylized_Eyebrows.mhmat
  - **SHA-256 (`.mhmat`):** `f69b61ea9f3c06e4204becabcbea4ca2ef840e11b7692b8427dc3f622072f7ff`
- **Textura Difusa:** — (material sem textura difusa externa)

#### Calça / Saia — M Trousers 01 (`NID: 746`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.57×1.13×0.25 m` · aresta med `3.16 cm` · máx `5.17 cm` · `>2×med: 0%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Mindfront · **Licença:** CC-BY · **z_depth:** `47`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `1719` vértices · `1618` faces · `3236` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.61, 2.62] (Δ5.23) · Y:[-7.66, 2.35] (Δ10.01) · Z:[-1.06, 1.41] (Δ2.48)
  - **Comprimento de Arestas (`.obj`):** mediana `0.258` · máxima `0.4541` (`1.76×` mediana) · **`0%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1F242D` (Tint Multiplicativo)
- **Material / Textura IA:** `denim` · Rugosidade `0.85` · Metálico `0.00` · PNG gerado: `textures/mh_assets/asset_746_albedo.png`
- **Média do Difuso Original:** `#FFFFFF` · RGB `[1, 1, 1]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.122, 0.141, 0.176]` → Godot: `Color(0.122, 0.141, 0.176, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/746
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/2087198175/m_trousers_01.mhclo
  - **SHA-256 (`.mhclo`):** `8b0e1764cfe03d03eeec9d3a89326df99d446c0842f52c3def5c0f23dfe3d30f`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1010496328/m_trousers_01.obj
  - **SHA-256 (`.obj`):** `8866ae70637c11d6944738e50819609096749a4acb7d3ccef6533cc029607121`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/851739405/m_trousers_01.mhmat
  - **SHA-256 (`.mhmat`):** `cc339e7c4094594264b4761f4ff7154e8c5e94c2d33529e355be6f68e2ab9d10`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1422/1050913196/M_Trousers_01.png
  - **SHA-256 (difuso):** `não disponível`

#### Blusa / Camisa — Male Polo Shirt (`NID: 2909`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.82×0.68×0.30 m` · aresta med `2.61 cm` · máx `8.47 cm` · `>2×med: 3.15%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** namuhekam · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **regular**
- **Estatísticas da Malha-Fonte (`.obj`):** `2189` vértices · `2053` faces · `4106` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-3.42, 3.42] (Δ6.84) · Y:[0.64, 6.77] (Δ6.14) · Z:[-1.14, 1.60] (Δ2.74)
  - **Comprimento de Arestas (`.obj`):** mediana `0.2004` · máxima `0.6242` (`3.11×` mediana) · **`3.8%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#121214` (Tint Multiplicativo)
- **Material / Textura IA:** `cloth` · Rugosidade `0.85` · Metálico `0.00` · Emblema `FANTASMAS CORROMPIDOS` (chest_center) · PNG gerado: `textures/mh_assets/asset_2909_albedo.png`
- **Média do Difuso Original:** `#CCCCCC` · RGB `[0.8, 0.8, 0.8]` (fonte: `mhmat_diffuse_color`)
- **Multiplicador RGB (Tint):** `[0.088, 0.088, 0.098]` → Godot: `Color(0.088, 0.088, 0.098, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/2909
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/706596724/Polo_t-shirt.mhclo
  - **SHA-256 (`.mhclo`):** `1639239b0d6d16ef2ca98f1f5af1af447d1e9e6950cd0fad9ecf774fa597434b`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/1847474554/Polo_t-shirt.obj
  - **SHA-256 (`.obj`):** `aaee5f49077a8bacb8b1077910e4b9cc7946d587c75e367273f4ecaf94abd627`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/487786859/Polo_t-shirt.mhmat
  - **SHA-256 (`.mhmat`):** `fb47735dab1f3aacf39b9aea7e9c8343ea47c39f8a13fab559ba505b7c28356c`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/4402/585503850/Polo_Base_Color.png
  - **SHA-256 (difuso):** `não disponível`

#### Calçado / Botas — Ankle Boots Male (`NID: 1743`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `0.59×0.22×0.34 m` · aresta med `1.54 cm` · máx `6.83 cm` · `>2×med: 11.72%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** MargaretToigo · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 16.9% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `2084` vértices · `2060` faces · `4120` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-2.60, 2.60] (Δ5.20) · Y:[-8.33, -6.41] (Δ1.92) · Z:[-0.53, 2.47] (Δ3.00)
  - **Comprimento de Arestas (`.obj`):** mediana `0.1112` · máxima `0.514` (`4.62×` mediana) · **`16.95%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#3A322C` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.85` · Metálico `0.02` · PNG gerado: `textures/mh_assets/asset_1743_albedo.png`
- **Média do Difuso Original:** `#524B45` · RGB `[0.322, 0.295, 0.271]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.706, 0.664, 0.638]` → Godot: `Color(0.706, 0.664, 0.638, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1743
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/720949648/boots_ankle_male.mhclo
  - **SHA-256 (`.mhclo`):** `0143dbcfdac444a42af339bcc65352af8ad6d8d2519457aa1aff89a639dd554a`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1391865318/boots_ankle_male.obj
  - **SHA-256 (`.obj`):** `b23f306d072e5ec89b5958242111e647a76db374a8ff219b006010ff2e504294`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1532475373/boots_ankle_male.mhmat
  - **SHA-256 (`.mhmat`):** `0731fd75bc7333f83010e64d9d5ff7441a0067bc79e3baf489f9ec7abcb47aba`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/1968/1408591338/BootsAnkleM.png
  - **SHA-256 (difuso):** `0e476df27c5ddebca2c55ce889abd46387ba405f34833de81db466d1a4b1ca5b`

#### Casaco / Jaqueta — Elvs Ladies Leather Jacket (`NID: 1955`)
- **Status do Target / Encaixe no Preview 3D:** **Encaixe OK ✓**
  - **Métricas Pós-Fit (metros):** BBox `1.23×0.63×0.45 m` · aresta med `0.91 cm` · máx `7.69 cm` · `>2×med: 13.03%` · penetração corpo `0%` · tris degenerados `0%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** Elvaerwyn · **Licença:** CC-BY · **z_depth:** `56`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — 12.1% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `20607` vértices · `40577` faces · `40577` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-4.63, 4.58] (Δ9.22) · Y:[0.49, 5.97] (Δ5.48) · Z:[-0.86, 2.18] (Δ3.04)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0711` · máxima `0.3709` (`5.22×` mediana) · **`12.13%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#1C1C1E` (Tint Multiplicativo)
- **Material / Textura IA:** `leather` · Rugosidade `0.48` · Metálico `0.05` · Emblema `GHOST RIDER` (sleeve_right) · PNG gerado: `textures/mh_assets/asset_1955_albedo.png`
- **Média do Difuso Original:** `#30302E` · RGB `[0.189, 0.188, 0.182]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[0.582, 0.585, 0.648]` → Godot: `Color(0.582, 0.585, 0.648, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/1955
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1902698254/elvs_leatherjacket.mhclo
  - **SHA-256 (`.mhclo`):** `46d463067d99f50b7f11dfcdae1d773dd28d30ff1862d11d83840ff8596b32b1`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1936364465/elvs_leatherjacket.obj
  - **SHA-256 (`.obj`):** `30cbd23a06f938f8ab71927da6ff5a4a81dd70d765cefcda475ce58ddba47919`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/1371385497/elvs_leatherjacket.mhmat
  - **SHA-256 (`.mhmat`):** `ea77eb7d6a7a3b880af5193a2fe7274e8eac86a487d024d7b892b16ff9f432b9`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/2512/108010250/elvs_leatherjacket.png
  - **SHA-256 (difuso):** `2fe30672f1595229780ecc9998c4ff94d3a830ff24df23fa944a5fb52bed0165`

#### Acessório — Sagerfrog's Glasses 03 (`NID: 3333`)
- **Status do Target / Encaixe no Preview 3D:** **⚠ Distorção visível no preview** — Malha esticada no encaixe (aresta máx 5.5 cm · 36.5× mediana) · 31.1% das arestas > 2× mediana após fit (malha irregular)
  - **Métricas Pós-Fit (metros):** BBox `0.17×0.04×0.15 m` · aresta med `0.15 cm` · máx `5.49 cm` · `>2×med: 31.13%` · penetração corpo `0%` · tris degenerados `0.33%`
- **Basemesh (selo informativo `.mhclo`):** `hm08`
- **Autor:** spamrakuen · **Licença:** CC0 · **z_depth:** `50`
- **Qualidade da Malha-Fonte (`.obj`):** **⚠ malha suspeita — testar no preview** — Arestas gigantes no .obj (máx 0.449 · 49.4× mediana) · 32.6% das arestas > 2× a mediana (malha irregular)
- **Estatísticas da Malha-Fonte (`.obj`):** `1664` vértices · `1642` faces · `3284` triângulos
  - **BBox (X/Y/Z em unidades `.obj`):** X:[-0.74, 0.74] (Δ1.49) · Y:[7.13, 7.44] (Δ0.31) · Z:[0.19, 1.44] (Δ1.25)
  - **Comprimento de Arestas (`.obj`):** mediana `0.0091` · máxima `0.4495` (`49.38×` mediana) · **`32.58%` de arestas acima de 2× a mediana**
- **Cor Alvo Escolhida:** `#D0E8FF` (Tint Multiplicativo)
- **Material / Textura IA:** `glass` · Rugosidade `0.05` · Metálico `0.05` · Transmissão `0.88` · IOR `1.52`
- **Média do Difuso Original:** `#79726E` · RGB `[0.475, 0.448, 0.433]` (fonte: `png_pixels`)
- **Multiplicador RGB (Tint):** `[1.715, 2.031, 2.308]` → Godot: `Color(1.715, 2.031, 2.308, 1.0)`
- **Página NID:** https://www.makehumancommunity.org/node/3333
- **Arquivo `.mhclo`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/1168914150/Sagerfrog's_Glasses_03.mhclo
  - **SHA-256 (`.mhclo`):** `9408fcc519593efdb7970471a1b178cb271b4b76ce64e97a088efad034cd035c`
- **Arquivo `.obj`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/985354819/Sagerfrog's_Glasses_03.obj
  - **SHA-256 (`.obj`):** `28fc0e1b6ae17c20c2cccba4f634695dea1855cb9b4bfb316bc4e0e87d3a4f1f`
- **Arquivo `.mhmat`:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/2145159935/Sagerfrog's_Glasses_03.mhmat
  - **SHA-256 (`.mhmat`):** `ea2b72c4205413cd696f54fb70244df1d340129994a9c6bcb27af53ea3252759`
- **Textura Difusa:** http://files.makehumancommunity.org/sites/default/files/clothes/6454/374961352/Sagerfrog's_Glasses_03.png
  - **SHA-256 (difuso):** `abdffba05114cdcaa040809dbe800d54b9de17af192ea4a9efefd5537fdc102f`

## 5. Orçamento de Polígonos (Teto Godot 4.8: 10.000 tris)

- **Total de Triângulos (Peças MakeHuman Equipadas):** **`57.191 tris`** (`29.232` vértices)
- **Status do Orçamento:** **⚠ ACIMA DO TETO (+47.191 tris)** — aplicar modificador `Decimate (Collapse)` no Blender 5.3 antes de exportar o `.glb`.

| Peça | NID | Vértices | Faces | Triângulos | % do Teto (10k) | Decimate Sugerido (Blender) |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| Stylized Eyebrows A (espessa / reta toon — low-poly 3D) | `3459` | 204 | 200 | **400** | 4.0% | Manter `1.00` (sem decimate) |
| Elvs Maxwell Hair | `1639` | 765 | 1468 | **1468** | 14.7% | `ratio = 0.16` (→ ~235 tris) |
| M Trousers 01 | `746` | 1719 | 1618 | **3236** | 32.4% | `ratio = 0.16` (→ ~518 tris) |
| Male Polo Shirt | `2909` | 2189 | 2053 | **4106** | 41.1% | `ratio = 0.16` (→ ~657 tris) |
| Ankle Boots Male | `1743` | 2084 | 2060 | **4120** | 41.2% | `ratio = 0.16` (→ ~659 tris) |
| Elvs Ladies Leather Jacket | `1955` | 20607 | 40577 | **40577** | 405.8% | `ratio = 0.16` (→ ~6492 tris) |
| Sagerfrog's Glasses 03 | `3333` | 1664 | 1642 | **3284** | 32.8% | `ratio = 0.16` (→ ~525 tris) |

## 6. Kits de Roupa & Acessórios do Projeto (Status de Malha)

> Regra de transparência do pipeline: todo item procedural do estúdio sem arquivo `.obj`/`.glb`/`.mhclo` externo é explicitamente marcado como **`sem malha — apenas nome/cor`** para evitar peças fantasmas no gerador.

_Nenhum acessório extra cadastrado neste projeto._

## 7. Morfologia Mapeada para o MPFB2 (Correspondência Real vs Decorativo)

### 7.1 Parâmetros Replicáveis no MPFB2 (`macrodetails` + Targets Anatômicos/Faciais)

| Parâmetro | Chave no Estúdio | Valor Estúdio | Tipo MPFB2 | Parâmetro / Target Real no MPFB2 | Valor MPFB2 Sugerido | Observação |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Gênero Anatômico | `gender` | `male` | Macro Slider | `macrodetails/Gender (0=female, 1=male)` | `1.00` | Slider macro principal do MPFB2 (hm09) |
| Altura Total (m) | `height_m` | `1.95` | Macro Slider | `macrodetails-height/Height` | `0.877 (195 cm)` | Mapeamento linear 1.45m..2.02m -> 0.0..1.0 no MPFB2 |
| Musculatura / Definição | `muscle_definition` | `0.82` | Macro Slider | `macrodetails-universal/Muscle` | `0.820` | Correspondência direta 1:1 com slider Muscle do MPFB2 |
| Peso / Gordura Corporal | `body_fat` | `0.14` | Macro Slider | `macrodetails-universal/Weight` | `0.305` | 0.50 = peso neutro MPFB2; ajustado com base em body_fat |
| Peito / Busto | `bust_volume` | `0.02` | Macro Slider | `breast/BreastSize (somente feminino)` | `0.000` | Aplicado quando gender=female; mantido em 0.0 para male |
| Comprimento das Pernas | `leg_length` | `1.12` | Macro Slider | `macrodetails-proportions/BodyProportions + legs/legs-scale-vert` | `0.632 (delta 0.43)` | Controla proporção torso/pernas no MPFB2 |
| Largura dos Ombros | `shoulder_width` | `1.22` | Target (.target) | `shoulders/shoulders-dist-decr|incr` | `0.524` | Negativo aplica decr, positivo aplica incr |
| Volume do Tórax | `chest_volume` | `1.1` | Target (.target) | `torso/torso-scale-horiz + torso/torso-scale-depth` | `0.222` | Expande/contrai caixa torácica |
| Largura da Cintura | `waist_width` | `0.88` | Target (.target) | `stomach/stomach-waist-decr|incr` | `-0.343` | Afina ou alarga a linha da cintura |
| Largura do Quadril | `hip_width` | `0.9` | Target (.target) | `hip/hip-scale-horiz-decr|incr` | `-0.357` | Ajuste horizontal da bacia |
| Volume dos Glúteos | `glute_volume` | `0.85` | Target (.target) | `buttocks/buttocks-volume-decr|incr` | `-0.429` | Projeção posterior dos glúteos |
| Comprimento dos Braços | `arm_length` | `1.08` | Target (.target) | `armslegs/upperarm-length + lowerarm-length` | `0.320` | Dividir igualmente entre upperarm e lowerarm |
| Espessura dos Braços | `arm_thickness` | `0.96` | Target (.target) | `armslegs/upperarm-scale-depth + lowerarm-scale-depth` | `-0.133` | Volume muscular/gordura dos braços |
| Espessura das Pernas | `leg_thickness` | `0.94` | Target (.target) | `armslegs/upperleg-scale-depth + lowerleg-scale-depth` | `-0.200` | Volume de coxas e panturrilhas |
| Tamanho das Mãos | `hand_scale` | `1.05` | Target (.target) | `armslegs/l-hand-scale + r-hand-scale` | `0.091` | Aplicar simetricamente em esquerda e direita |
| Tamanho dos Pés | `foot_scale` | `1.04` | Target (.target) | `armslegs/l-foot-scale + r-foot-scale` | `0.080` | Aplicar simetricamente em esquerda e direita |
| Comprimento do Pescoço | `neck_length` | `1.04` | Target (.target) | `neck/neck-scale-vert-decr|incr` | `0.114` | Altura cervical |
| Espessura do Pescoço | `neck_thickness` | `1.02` | Target (.target) | `neck/neck-scale-horiz + neck-scale-depth` | `0.050` | Diâmetro do pescoço |
| Escala da Cabeça | `head_scale` | `0.98` | Target (.target) | `head/head-scale-decr|incr` | `-0.091` | Escala global do crânio |
| Largura do Rosto | `face_width` | `0.96` | Target (.target) | `head/head-scale-horiz-decr|incr` | `-0.160` | Largura facial total |
| Largura do Maxilar | `jaw_width` | `1.12` | Target (.target) | `chin/chin-jaw-width-decr|incr` | `0.267` | Largura da mandíbula inferior |
| Angulosidade do Maxilar | `jaw_sharpness` | `0.88` | Target (.target) | `head/head-angular-in|out` | `0.760` | 0.5 = neutro; >0.5 rosto mais angular/quadrado |
| Comprimento do Queixo | `chin_length` | `1.02` | Target (.target) | `chin/chin-height-decr|incr` | `0.044` | Altura vertical do queixo |
| Maçã do Rosto | `cheekbone_prominence` | `1` | Target (.target) | `cheek/l-cheek-bones-decr|incr + r-cheek-bones` | `0.990` | Proeminência zigomática |
| Bochecha Funda (Noir) | `cheek_hollow` | `0.65` | Target (.target) | `cheek/l-cheek-inner-decr + r-cheek-inner-decr` | `-0.650` | Escava a região sub-zigomática |
| Arcada Superciliar | `brow_ridge` | `0.95` | Target (.target) | `forehead/forehead-trans-forward` | `0.825` | Projeção da testa/arcada |
| Tamanho dos Olhos | `eye_size` | `0.94` | Target (.target) | `eyes/l-eye-scale + r-eye-scale` | `-0.171` | Escala da órbita e globo ocular |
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
| Comprimento do Nariz | `nose_length` | `1.06` | Target (.target) | `nose/nose-scale-vert-decr|incr` | `0.125` | Altura vertical do nariz |
| Largura do Nariz | `nose_width` | `0.96` | Target (.target) | `nose/nose-scale-horiz-decr|incr` | `-0.114` | Largura das narinas |
| Ponte Nasal | `nose_bridge` | `1` | Target (.target) | `nose/nose-hump-decr|incr` | `1.000` | Curvatura/projeção do dorso nasal |
| Largura da Boca | `mouth_width` | `1` | Target (.target) | `mouth/mouth-scale-horiz-decr|incr` | `0.000` | Comprimento horizontal dos lábios |
| Volume dos Lábios | `lip_fullness` | `0.9` | Target (.target) | `mouth/mouth-upperlip-volume + mouth-lowerlip-volume` | `-0.133` | Espessura dos lábios superior e inferior |
| Tamanho das Orelhas | `ear_size` | `1` | Target (.target) | `ears/l-ear-scale + r-ear-scale` | `0.000` | Escala simétrica das orelhas |
| Orelha Pontuda | `ear_pointiness` | `0` | Target (.target) | `ears/l-ear-shape-pointed + r-ear-shape-pointed` | `0.000` | Deformação élfica/pontuda no topo da hélice |

### 7.2 Chaves Apenas Decorativas no Preview (Sem Correspondente Direto no MPFB2)

| Parâmetro | Chave no Estúdio | Valor | Status no Pipeline | Como Tratar no Blender/Godot |
| :--- | :--- | :--- | :--- | :--- |
| Postura / Curvatura | `posture_slouch` | `0.2` | **Decorativo (sem target MPFB2)** | Decorativo no preview; no Blender/Godot replicar via pose de Spine/Chest no Rig |
| Nanquim / Cavidades Noir | `noir_ink_crevice` | `0.85` | **Decorativo (sem target MPFB2)** | Somente preview/shader (bake de AO ou textura de pele no Blender) |
| Sombreamento de Barba (2D) | `facial_hair` | `0.1` | **Decorativo (sem target MPFB2)** | Somente preview; não gera malha no MPFB2 |
| Delineado Noir dos Olhos | `eyeliner_intensity` | `0.1` | **Decorativo (sem target MPFB2)** | Somente preview; replicar na textura difusa facial ou pack de maquiagem |
| Cicatriz Facial (Garras) | `facial_scar` | `0` | **Decorativo (sem target MPFB2)** | Somente preview; pintar no albedo/normal da cabeça no Blender |
| Roupa Íntima Base (Preview) | `underwear_style` | `none` | **Decorativo (sem target MPFB2)** | No MPFB2 usar peças reais .mhclo hm09 |
| Cabelo Procedural do Estúdio | `hair_style` | `bald` | **Decorativo (sem target MPFB2)** | Para replicar no MPFB2, equipar asset .mhclo hm09 de cabelo na aba Roupas |

## 8. Expressões Faciais, Iluminação & Animações

- **Expressões Faciais:** Piscar `0.00` · Tensão Sobrancelhas `0.35` · Raiva/Testa Franzida `0.25` · Boca Aberta `0.00` · Sorriso Irônico `0.00` · Sorriso `0.15` · Surpresa `0.00`
- **Iluminação da Cena (Preview):** Azimute `82°` · Elevação `45°` · Intensidade `1.25` · Cor `#7DD3FC` · Ambiente `0.28`
- **Animação Ativa no Viewport:** `Idle_Breathing`
- **Clipes Selecionados para Exportação (21):** `Idle_Breathing`, `Walk_Cycle`, `Run_Cycle`, `Sprint_Panic_Flee`, `Crouch_Idle`, `Crouch_Walk`, `Jump_Action`, `Combat_Roll`, `Climb_Ladder`, `Climb_Wall_Ledge`, `Swim_Surface_Freestyle`, `Dive_Underwater_Swim`, `Combat_Ready`, `Melee_Punch_Combo`, `Pistol_Aim_Shoot`, `Rifle_Aim_Shoot`, `Blade_Slash_Combo`, `Drive_Car_Steer`, `Photo_Camera_Shoot`, `Smartphone_Inspect`, `Flashlight_Search`

## 9. Dados Estruturados (JSON Schema 2.1 para Importação Automática)

```json
{
  "schema_version": "2.1",
  "pipeline_target": "Blender 5.3 + MPFB2 + Godot 4.8 (gl_compatibility)",
  "exported_at": "2026-12-23T01:14:34.870Z",
  "fit_validation_summary": {
    "total_equipped": 7,
    "fit_ok_count": 6,
    "distorted_count": 1,
    "suspicious_source_mesh_count": 3,
    "basemesh_stats_informational": {
      "hm09": 0,
      "hm08": 7
    },
    "distorted_assets": [
      {
        "nid": 3333,
        "title": "Sagerfrog's Glasses 03",
        "status": "distorcao_visivel",
        "severity": "severe",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 5.5 cm · 36.5× mediana)",
          "31.1% das arestas > 2× mediana após fit (malha irregular)"
        ]
      }
    ]
  },
  "polygon_budget": {
    "ceiling_tris": 10000,
    "total_asset_tris": 57191,
    "total_asset_verts": 29232,
    "within_budget": false,
    "suggested_decimate_ratio": 0.16
  },
  "character": {
    "project_id": "proj_1797869424415",
    "name": "LUIZ-NERO-V1",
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
    "skin_hex": "#E0B79B",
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
        "hex": "#5A7285"
      },
      "right": {
        "mesh": "eye_r",
        "pack": "system_eye_materials01",
        "texture": "grey_steel_eye.png",
        "mhmat": "grey_steel_eye.mhmat",
        "hex": "#5A7285"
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
      "nid": 1639,
      "name": "Elvs Maxwell Hair",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "target_fit_status": "encaixe_ok",
      "target_fit_reasons": [],
      "source_mesh_stats": {
        "vertexCount": 765,
        "faceCount": 1468,
        "triCount": 1468,
        "edgeCount": 2232,
        "bbox": {
          "min": [
            -0.926,
            7.332,
            -0.502
          ],
          "max": [
            0.901,
            9.551,
            1.756
          ],
          "size": [
            1.828,
            2.219,
            2.258
          ]
        },
        "medianEdgeLength": 0.1204,
        "maxEdgeLength": 0.4053,
        "longEdgeRatioPct": 9.86,
        "maxToMedianRatio": 3.37,
        "isSuspiciousSourceMesh": false,
        "suspiciousReasons": []
      },
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "chosen_color_hex": "#C8A16B",
      "multiplicative_tint_rgb": [
        1.635,
        4,
        4
      ],
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo castanho claro quase loiro com mechas e luzes avermelhadas e alaranjadas, simulando fios estriados com brilho suave e efeito PBR otimizado.",
        "baseColorHex": "#C8A16B",
        "secondaryColorHex": "#8C3B14",
        "accentColorHex": "#E06D28",
        "roughness": 0.65,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.2,
        "sheen": 0.75,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 32,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 0.5,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "CABELO CASTANHO CLARO QUASE LOIRO COM LUZES AVERMELHADAS E ALARANJADAS"
      },
      "exported_texture_path": "textures/mh_assets/asset_1639_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "fff6f231faf78d8b7fe83452063433325bd62dd3b0456d3eb53b1192446cedd9",
        "obj": "c62a26b1cf6001dd0d682acb379f1adcad988f13a938c5ec27da7a42b8a3c188",
        "mhmat": "dfe817b16524d809002f89b358c1ee0f819870111338bb162c6c5061df147cae",
        "diffuse": "07c371cc0e9717ff1b0c6dec3ed782e1c91d8a100160264a1a805b424673d764"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1639",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1954181530/maxwell_hair_mh.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1800781947/maxwell_hair_mh.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/653622773/maxwell_hair_mh.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1333551463/maxhairtex6.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1194764791/maxwell_hair_mh.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1832310824/maxh_opill.png"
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
            -0.059,
            1.834,
            0.143
          ],
          "max": [
            0.06,
            1.847,
            0.171
          ],
          "size": [
            0.119,
            0.013,
            0.028
          ]
        },
        "fitted_median_edge_m": 0.0031,
        "fitted_max_edge_m": 0.0054,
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
      "chosen_color_hex": "#3D3027",
      "diffuse_avg_hex": "#808080",
      "diffuse_avg_rgb": [
        0.502,
        0.502,
        0.502
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.477,
        0.375,
        0.305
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
      "nid": 1639,
      "name": "Elvs Maxwell Hair",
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
            -0.1,
            1.729,
            -0.062
          ],
          "max": [
            0.098,
            1.978,
            0.204
          ],
          "size": [
            0.198,
            0.249,
            0.266
          ]
        },
        "fitted_median_edge_m": 0.0135,
        "fitted_max_edge_m": 0.046,
        "fitted_long_edge_pct": 10.49,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 765,
        "faces": 1468,
        "triangles": 1468,
        "edges": 2232,
        "bbox_obj_units": {
          "min": [
            -0.926,
            7.332,
            -0.502
          ],
          "max": [
            0.901,
            9.551,
            1.756
          ],
          "size": [
            1.828,
            2.219,
            2.258
          ]
        },
        "median_edge_length": 0.1204,
        "max_edge_length": 0.4053,
        "long_edge_ratio_pct_over_2x_median": 9.86,
        "max_to_median_ratio": 3.37,
        "is_suspicious_source_mesh": false,
        "suspicious_badge": null,
        "suspicious_reasons": []
      },
      "chosen_color_hex": "#C8A16B",
      "diffuse_avg_hex": "#7A0D0B",
      "diffuse_avg_rgb": [
        0.48,
        0.051,
        0.042
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.635,
        4,
        4
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "hair",
        "summaryPt": "Cabelo castanho claro quase loiro com mechas e luzes avermelhadas e alaranjadas, simulando fios estriados com brilho suave e efeito PBR otimizado.",
        "baseColorHex": "#C8A16B",
        "secondaryColorHex": "#8C3B14",
        "accentColorHex": "#E06D28",
        "roughness": 0.65,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.2,
        "sheen": 0.75,
        "doubleSide": true,
        "weavePattern": "hair_strands",
        "patternScale": 32,
        "wearAmount": 0.05,
        "hasCustomEmblem": false,
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 0.5,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "CABELO CASTANHO CLARO QUASE LOIRO COM LUZES AVERMELHADAS E ALARANJADAS"
      },
      "exported_texture_path": "textures/mh_assets/asset_1639_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "fff6f231faf78d8b7fe83452063433325bd62dd3b0456d3eb53b1192446cedd9",
        "obj": "c62a26b1cf6001dd0d682acb379f1adcad988f13a938c5ec27da7a42b8a3c188",
        "mhmat": "dfe817b16524d809002f89b358c1ee0f819870111338bb162c6c5061df147cae",
        "diffuse": "07c371cc0e9717ff1b0c6dec3ed782e1c91d8a100160264a1a805b424673d764"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1639",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1954181530/maxwell_hair_mh.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1800781947/maxwell_hair_mh.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/653622773/maxwell_hair_mh.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1333551463/maxhairtex6.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1194764791/maxwell_hair_mh.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1832310824/maxh_opill.png"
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
            -0.283,
            0.059,
            -0.102
          ],
          "max": [
            0.286,
            1.189,
            0.146
          ],
          "size": [
            0.569,
            1.13,
            0.249
          ]
        },
        "fitted_median_edge_m": 0.0316,
        "fitted_max_edge_m": 0.0517,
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
      "chosen_color_hex": "#1F242D",
      "diffuse_avg_hex": "#FFFFFF",
      "diffuse_avg_rgb": [
        1,
        1,
        1
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.122,
        0.141,
        0.176
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "denim",
        "summaryPt": "Calça jeans escura desgastada com efeito estonado e textura twill fiel ao asset MakeHuman.",
        "baseColorHex": "#1F242D",
        "secondaryColorHex": "#2D3542",
        "accentColorHex": "#DAA520",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.15,
        "doubleSide": true,
        "weavePattern": "denim_twill",
        "patternScale": 24,
        "wearAmount": 0.65,
        "hasCustomEmblem": false,
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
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
            -0.409,
            1.019,
            -0.116
          ],
          "max": [
            0.409,
            1.701,
            0.185
          ],
          "size": [
            0.818,
            0.682,
            0.301
          ]
        },
        "fitted_median_edge_m": 0.0261,
        "fitted_max_edge_m": 0.0847,
        "fitted_long_edge_pct": 3.15,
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
      "chosen_color_hex": "#121214",
      "diffuse_avg_hex": "#CCCCCC",
      "diffuse_avg_rgb": [
        0.8,
        0.8,
        0.8
      ],
      "diffuse_avg_source": "mhmat_diffuse_color",
      "multiplicative_tint_rgb": [
        0.088,
        0.088,
        0.098
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "cloth",
        "summaryPt": "Camiseta polo masculina de algodão preto com trama fina (cotton_weave) e estampa frontal centralizada de banda de rock no estilo rock_metal, apresentando uma caveira fantasmagórica branca com efeitos grunge e desgastes sutis de silkscreen.",
        "baseColorHex": "#121214",
        "secondaryColorHex": "#1E1F24",
        "accentColorHex": "#EAEAEA",
        "roughness": 0.85,
        "metalness": 0,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0,
        "sheen": 0.35,
        "doubleSide": true,
        "weavePattern": "cotton_weave",
        "patternScale": 18,
        "wearAmount": 0.15,
        "hasCustomEmblem": true,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "A gritty and aggressive heavy metal concert t-shirt graphic featuring a glowing spectral white phantom skull dissolving into sharp ink splatters and distressed gothic typography for 'FANTASMAS CORROMPIDOS'. High contrast cracked silkscreen print aesthetic with heavy vintage distressing.",
        "emblemTitle": "FANTASMAS CORROMPIDOS",
        "emblemSubtitle": "HEAVY METAL",
        "emblemPlacement": "chest_center",
        "emblemScale": 1.55,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0.3,
        "emblemSvgMarkup": "<defs>\n    <linearGradient id=\"boneGrad\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#FFFFFF\"/>\n      <stop offset=\"50%\" stop-color=\"#E2E8F0\"/>\n      <stop offset=\"100%\" stop-color=\"#94A3B8\"/>\n    </linearGradient>\n    <linearGradient id=\"metalGrad\" x1=\"0%\" y1=\"0%\" x2=\"0%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#F1F5F9\"/>\n      <stop offset=\"50%\" stop-color=\"#CBD5E1\"/>\n      <stop offset=\"100%\" stop-color=\"#475569\"/>\n    </linearGradient>\n    <radialGradient id=\"ghostGlow\" cx=\"50%\" cy=\"50%\" r=\"50%\">\n      <stop offset=\"0%\" stop-color=\"#38BDF8\" stop-opacity=\"0.6\"/>\n      <stop offset=\"50%\" stop-color=\"#0284C7\" stop-opacity=\"0.2\"/>\n      <stop offset=\"100%\" stop-color=\"#0F172A\" stop-opacity=\"0\"/>\n    </radialGradient>\n    <radialGradient id=\"eyeGlow\" cx=\"50%\" cy=\"50%\" r=\"50%\">\n      <stop offset=\"0%\" stop-color=\"#38BDF8\"/>\n      <stop offset=\"60%\" stop-color=\"#0284C7\"/>\n      <stop offset=\"100%\" stop-color=\"#0F172A\" stop-opacity=\"0\"/>\n    </radialGradient>\n  </defs>\n\n  <!-- Ambient Spectral Glow Behind Skull -->\n  <circle cx=\"256\" cy=\"220\" r=\"140\" fill=\"url(#ghostGlow)\" />\n\n  <!-- Grunge &amp; Ink Splatters (Background Layer) -->\n  <g fill=\"#1E293B\" opacity=\"0.8\">\n    <path d=\"M120 180 Q100 130 150 110 T200 150 Z\" />\n    <path d=\"M380 200 Q410 150 360 120 T310 170 Z\" />\n    <circle cx=\"160\" cy=\"260\" r=\"12\" />\n    <circle cx=\"340\" cy=\"280\" r=\"8\" />\n    <circle cx=\"210\" cy=\"380\" r=\"15\" />\n    <circle cx=\"290\" cy=\"370\" r=\"10\" />\n  </g>\n  \n  <g fill=\"#334155\" opacity=\"0.6\">\n    <path d=\"M100 240 L80 220 L110 210 Z\" />\n    <path d=\"M410 250 L430 230 L400 220 Z\" />\n    <path d=\"M180 340 L150 380 L200 360 Z\" />\n    <path d=\"M330 350 L360 390 L310 370 Z\" />\n  </g>\n\n  <!-- Sharp Thorns / Spikes Framing -->\n  <g fill=\"#64748B\">\n    <polygon points=\"150,140 140,90 165,130\" />\n    <polygon points=\"362,140 372,90 347,130\" />\n    <polygon points=\"120,200 80,180 130,190\" />\n    <polygon points=\"392,200 432,180 382,190\" />\n    <polygon points=\"140,280 90,300 135,270\" />\n    <polygon points=\"372,280 422,300 377,270\" />\n  </g>\n\n  <!-- Spectral Phantom Skull (Main Graphic) -->\n  <g id=\"phantom-skull\">\n    <!-- Cracks &amp; Lower Dissolve Wisps -->\n    <path d=\"M220,330 L235,360 L225,390 L240,420\" stroke=\"#0F172A\" stroke-width=\"6\" fill=\"none\" stroke-linecap=\"round\"/>\n    <path d=\"M292,330 L277,360 L287,390 L272,420\" stroke=\"#0F172A\" stroke-width=\"6\" fill=\"none\" stroke-linecap=\"round\"/>\n    \n    <!-- Main Cranium -->\n    <path d=\"M192 120 \n             Q256 90 320 120 \n             Q360 150 352 210 \n             Q348 260 320 290\n             Q310 320 292 330\n             L280 300\n             Q256 320 232 300\n             L220 330\n             Q202 320 192 290\n             Q164 260 160 210\n             Q152 150 192 120 Z\" \n          fill=\"url(#boneGrad)\" stroke=\"#0F172A\" stroke-width=\"5\" stroke-linejoin=\"round\"/>\n\n    <!-- Cranial Cracks -->\n    <path d=\"M256 95 L250 140 L230 155 L245 170\" fill=\"none\" stroke=\"#0F172A\" stroke-width=\"3\"/>\n    <path d=\"M310 130 L290 160 L305 180\" fill=\"none\" stroke=\"#0F172A\" stroke-width=\"2.5\"/>\n    <path d=\"M200 140 L215 175 L200 190\" fill=\"none\" stroke=\"#0F172A\" stroke-width=\"2.5\"/>\n\n    <!-- Eye Sockets (Deep &amp; Aggressive with Glowing Void) -->\n    <ellipse cx=\"216\" cy=\"205\" rx=\"26\" ry=\"32\" fill=\"#0F172A\" transform=\"rotate(-10 216 205)\"/>\n    <ellipse cx=\"296\" cy=\"205\" rx=\"26\" ry=\"32\" fill=\"#0F172A\" transform=\"rotate(10 296 205)\"/>\n    <circle cx=\"216\" cy=\"205\" r=\"14\" fill=\"url(#eyeGlow)\"/>\n    <circle cx=\"296\" cy=\"205\" r=\"14\" fill=\"url(#eyeGlow)\"/>\n\n    <!-- Nasal Cavity (Inverted Spade / Sharp Angular) -->\n    <path d=\"M256 225 L240 270 Q256 280 272 270 Z\" fill=\"#0F172A\"/>\n\n    <!-- Jaw &amp; Teeth Line -->\n    <path d=\"M205 285 Q256 310 307 285 L300 320 Q256 340 212 320 Z\" fill=\"#CBD5E1\" stroke=\"#0F172A\" stroke-width=\"4\"/>\n    <!-- Teeth Dividers -->\n    <line x1=\"236\" y1=\"290\" x2=\"234\" y2=\"322\" stroke=\"#0F172A\" stroke-width=\"3\"/>\n    <line x1=\"256\" y1=\"293\" x2=\"256\" y2=\"326\" stroke=\"#0F172A\" stroke-width=\"3\"/>\n    <line x1=\"276\" y1=\"290\" x2=\"278\" y2=\"322\" stroke=\"#0F172A\" stroke-width=\"3\"/>\n\n    <!-- Dissolving Spectral Wisps &amp; Ink Splatters at Bottom -->\n    <path d=\"M192 310 Q170 350 180 390 Q150 410 130 380 Q160 340 180 320 Z\" fill=\"#F8FAFC\" opacity=\"0.9\"/>\n    <path d=\"M320 310 Q342 350 332 390 Q362 410 382 380 Q352 340 332 320 Z\" fill=\"#F8FAFC\" opacity=\"0.9\"/>\n    <path d=\"M220 335 Q200 380 230 430 Q210 450 190 410 Q210 370 215 340 Z\" fill=\"#94A3B8\"/>\n    <path d=\"M292 335 Q312 380 282 430 Q302 450 322 410 Q302 370 297 340 Z\" fill=\"#94A3B8\"/>\n  </g>\n\n  <!-- Foreground Ink Drips &amp; Splatters -->\n  <g fill=\"#F8FAFC\">\n    <path d=\"M245 425 C245 435 235 440 235 450 C235 460 255 460 255 450 C255 440 245 435 245 425 Z\" />\n    <path d=\"M267 435 C267 443 260 447 260 455 C260 463 274 463 274 455 C274 447 267 443 267 435 Z\" />\n    <circle cx=\"210\" cy=\"395\" r=\"5\" />\n    <circle cx=\"302\" cy=\"395\" r=\"4\" />\n    <circle cx=\"256\" cy=\"470\" r=\"3\" />\n  </g>\n\n  <!-- TYPOGRAPHY SECTION -->\n  <g id=\"typography\">\n    \n    <!-- SUBTITLE: HEAVY METAL -->\n    <text x=\"256\" y=\"58\" \n          font-family=\"'Impact', 'Arial Black', sans-serif\" \n          font-size=\"24\" \n          font-weight=\"900\" \n          fill=\"#38BDF8\" \n          letter-spacing=\"8\" \n          text-anchor=\"middle\"\n          stroke=\"#0F172A\"\n          stroke-width=\"1.5\">HEAVY METAL</text>\n\n    <!-- MAIN TITLE TOP: FANTASMAS (Arched &amp; Distressed) -->\n    <path id=\"archPath\" d=\"M 60,110 Q 256,20 452,110\" fill=\"none\" />\n    <text font-family=\"'Impact', 'Arial Black', sans-serif\" \n          font-size=\"46\" \n          font-weight=\"900\" \n          fill=\"url(#metalGrad)\" \n          letter-spacing=\"5\"\n          stroke=\"#0F172A\"\n          stroke-width=\"3\"\n          text-anchor=\"middle\">\n      <textPath href=\"#archPath\" startOffset=\"50%\">FANTASMAS</textPath>\n    </text>\n\n    <!-- MAIN TITLE BOTTOM: CORROMPIDOS (Heavy Block Display) -->\n    <g transform=\"translate(0, 480)\">\n      <!-- Drop shadow / outline rect for punchy contrast -->\n      <rect x=\"42\" y=\"-36\" width=\"428\" height=\"48\" fill=\"#0F172A\" rx=\"4\"/>\n      <rect x=\"40\" y=\"-38\" width=\"432\" height=\"48\" fill=\"none\" stroke=\"#F8FAFC\" stroke-width=\"2\" rx=\"4\"/>\n      \n      <text x=\"256\" y=\"0\" \n            font-family=\"'Impact', 'Arial Black', sans-serif\" \n            font-size=\"42\" \n            font-weight=\"900\" \n            fill=\"url(#boneGrad)\" \n            letter-spacing=\"6\" \n            text-anchor=\"middle\"\n            stroke=\"#0F172A\"\n            stroke-width=\"1\">CORROMPIDOS</text>\n    </g>\n\n  </g>\n\n  <!-- Grunge Scratch Accents Overlay -->\n  <g stroke=\"#0F172A\" stroke-width=\"2\" opacity=\"0.7\" stroke-linecap=\"round\">\n    <line x1=\"80\" y1=\"130\" x2=\"110\" y2=\"120\" />\n    <line x1=\"400\" y1=\"125\" x2=\"430\" y2=\"135\" />\n    <line x1=\"95\" y1=\"380\" x2=\"125\" y2=\"370\" />\n    <line x1=\"385\" y1=\"375\" x2=\"415\" y2=\"385\" />\n    <line x1=\"220\" y1=\"485\" x2=\"240\" y2=\"495\" />\n    <line x1=\"272\" y1=\"495\" x2=\"292\" y2=\"485\" />\n  </g>",
        "mode": "ai_generated",
        "prompt": "Camiseta de algodão preto com arte de banda de rock FANTASMAS CORROMPIDOS mostrando uma caveira fantasmagórica branca."
      },
      "exported_texture_path": "textures/mh_assets/asset_2909_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "1639239b0d6d16ef2ca98f1f5af1af447d1e9e6950cd0fad9ecf774fa597434b",
        "obj": "aaee5f49077a8bacb8b1077910e4b9cc7946d587c75e367273f4ecaf94abd627",
        "mhmat": "fb47735dab1f3aacf39b9aea7e9c8343ea47c39f8a13fab559ba505b7c28356c",
        "diffuse": null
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
            -0.294,
            -0.019,
            -0.06
          ],
          "max": [
            0.294,
            0.2,
            0.276
          ],
          "size": [
            0.588,
            0.219,
            0.336
          ]
        },
        "fitted_median_edge_m": 0.0154,
        "fitted_max_edge_m": 0.0683,
        "fitted_long_edge_pct": 11.72,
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
      "chosen_color_hex": "#3A322C",
      "diffuse_avg_hex": "#524B45",
      "diffuse_avg_rgb": [
        0.322,
        0.295,
        0.271
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.706,
        0.664,
        0.638
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Material de couro camurça escuro (suede) de alta qualidade para as botas, com grão texturizado fosco e toque aveludado.",
        "baseColorHex": "#3A322C",
        "secondaryColorHex": "#251E1A",
        "accentColorHex": "#5A4E46",
        "roughness": 0.85,
        "metalness": 0.02,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.05,
        "sheen": 0.35,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 18,
        "wearAmount": 0.15,
        "hasCustomEmblem": false,
        "emblemTitle": "",
        "emblemSubtitle": "",
        "emblemPlacement": "none",
        "emblemScale": 1,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemSvgMarkup": "",
        "mode": "ai_generated",
        "prompt": "couro escuro de bota de couro camurça"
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
      "nid": 1955,
      "name": "Elvs Ladies Leather Jacket",
      "slot": "outerwear",
      "slot_label_pt": "Casaco / Jaqueta",
      "raw_category": "Uniform/Armor",
      "basemesh": "hm08",
      "raw_basemesh": "hm08",
      "author": "Elvaerwyn",
      "license": "CC-BY",
      "z_depth": 56,
      "target_fit_preview": {
        "status": "encaixe_ok",
        "label_pt": "Encaixe OK ✓",
        "severity": "ok",
        "reasons": [],
        "fitted_bbox_m": {
          "min": [
            -0.615,
            1.105,
            -0.147
          ],
          "max": [
            0.611,
            1.73,
            0.301
          ],
          "size": [
            1.226,
            0.625,
            0.447
          ]
        },
        "fitted_median_edge_m": 0.0091,
        "fitted_max_edge_m": 0.0769,
        "fitted_long_edge_pct": 13.03,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 20607,
        "faces": 40577,
        "triangles": 40577,
        "edges": 61164,
        "bbox_obj_units": {
          "min": [
            -4.635,
            0.495,
            -0.865
          ],
          "max": [
            4.584,
            5.975,
            2.176
          ],
          "size": [
            9.219,
            5.481,
            3.041
          ]
        },
        "median_edge_length": 0.0711,
        "max_edge_length": 0.3709,
        "long_edge_ratio_pct_over_2x_median": 12.13,
        "max_to_median_ratio": 5.22,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "12.1% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#1C1C1E",
      "diffuse_avg_hex": "#30302E",
      "diffuse_avg_rgb": [
        0.189,
        0.188,
        0.182
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        0.582,
        0.585,
        0.648
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "leather",
        "summaryPt": "Jaqueta de couro preta desgastada em estilo motociclista vintage com estampa de caveira fantasma de banda de rock na manga esquerda.",
        "baseColorHex": "#1C1C1E",
        "secondaryColorHex": "#2C2C2E",
        "accentColorHex": "#E53935",
        "roughness": 0.48,
        "metalness": 0.05,
        "transmission": 0,
        "ior": 1.5,
        "opacity": 1,
        "clearcoat": 0.25,
        "sheen": 0.1,
        "doubleSide": true,
        "weavePattern": "leather_grain",
        "patternScale": 16,
        "wearAmount": 0.65,
        "hasCustomEmblem": true,
        "emblemArtStyle": "rock_metal",
        "emblemArtBrief": "An aggressive rock metal graphic featuring a glowing phantom skull surrounded by spiked motorcycle chains and distressed grunge typography, rendered in high-contrast white and blood red inks.",
        "emblemTitle": "GHOST RIDER",
        "emblemSubtitle": "HELL BOUND",
        "emblemPlacement": "sleeve_right",
        "emblemScale": 0.75,
        "emblemRotationDeg": 0,
        "emblemAutoAlignUv": true,
        "emblemFlipX": false,
        "emblemBlendMode": "screenprint",
        "emblemDistress": 0.35,
        "emblemSvgMarkup": "<defs>\n    <!-- Gradients -->\n    <linearGradient id=\"redGrad\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#FF1744\" />\n      <stop offset=\"50%\" stop-color=\"#D50000\" />\n      <stop offset=\"100%\" stop-color=\"#5B0000\" />\n    </linearGradient>\n\n    <linearGradient id=\"boneGrad\" x1=\"0%\" y1=\"0%\" x2=\"0%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#FFFFFF\" />\n      <stop offset=\"60%\" stop-color=\"#E2E8F0\" />\n      <stop offset=\"100%\" stop-color=\"#64748B\" />\n    </linearGradient>\n\n    <linearGradient id=\"metalGrad\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"0%\">\n      <stop offset=\"0%\" stop-color=\"#94A3B8\" />\n      <stop offset=\"50%\" stop-color=\"#F8FAFC\" />\n      <stop offset=\"100%\" stop-color=\"#475569\" />\n    </linearGradient>\n\n    <linearGradient id=\"leatherGrad\" x1=\"0%\" y1=\"0%\" x2=\"0%\" y2=\"100%\">\n      <stop offset=\"0%\" stop-color=\"#2C2C2E\" />\n      <stop offset=\"50%\" stop-color=\"#1C1C1E\" />\n      <stop offset=\"100%\" stop-color=\"#0F0F10\" />\n    </linearGradient>\n\n    <radialGradient id=\"redGlow\" cx=\"50%\" cy=\"50%\" r=\"50%\">\n      <stop offset=\"0%\" stop-color=\"#FF1744\" stop-opacity=\"0.8\" />\n      <stop offset=\"50%\" stop-color=\"#B71C1C\" stop-opacity=\"0.4\" />\n      <stop offset=\"100%\" stop-color=\"#000000\" stop-opacity=\"0\" />\n    </radialGradient>\n\n    <!-- Grunge Texture Pattern -->\n    <pattern id=\"grunge\" width=\"40\" height=\"40\" patternUnits=\"userSpaceOnUse\">\n      <path d=\"M5 5h2v2H5zM15 25h3v3h-3zM30 10h2v2h-2zM20 35h2v2h-2z\" fill=\"#FFFFFF\" fill-opacity=\"0.05\" />\n      <path d=\"M10 15l2 2-2 2zM35 30l3 1-1 3z\" fill=\"#000000\" fill-opacity=\"0.2\" />\n    </pattern>\n\n    <!-- Filters -->\n    <filter id=\"glow\" x=\"-20%\" y=\"-20%\" width=\"140%\" height=\"140%\">\n      <feGaussianBlur stdDeviation=\"6\" result=\"blur\" />\n      <feComposite in=\"SourceGraphic\" in2=\"blur\" operator=\"over\" />\n    </filter>\n  </defs>\n\n  <!-- Background Glow &amp; Grunge Base -->\n  <circle cx=\"256\" cy=\"256\" r=\"210\" fill=\"url(#redGlow)\" />\n  <rect x=\"0\" y=\"0\" width=\"512\" height=\"512\" fill=\"url(#grunge)\" pointer-events=\"none\" />\n\n  <!-- Leather Jacket Collar &amp; Shoulders Base -->\n  <g id=\"leather-jacket\" stroke=\"#111\" stroke-width=\"3\">\n    <!-- Left Shoulder &amp; Lapel -->\n    <path d=\"M 60 480 L 90 350 L 150 320 L 190 380 L 140 480 Z\" fill=\"url(#leatherGrad)\" />\n    <path d=\"M 90 350 L 150 320 L 130 270 L 80 300 Z\" fill=\"#222\" />\n    <!-- Right Shoulder &amp; Lapel -->\n    <path d=\"M 452 480 L 422 350 L 362 320 L 322 380 L 372 480 Z\" fill=\"url(#leatherGrad)\" />\n    <path d=\"M 422 350 L 362 320 L 382 270 L 432 300 Z\" fill=\"#222\" />\n    <!-- Jacket Zippers / Studs Accents -->\n    <circle cx=\"105\" cy=\"380\" r=\"4\" fill=\"url(#metalGrad)\" />\n    <circle cx=\"105\" cy=\"410\" r=\"4\" fill=\"url(#metalGrad)\" />\n    <circle cx=\"407\" cy=\"380\" r=\"4\" fill=\"url(#metalGrad)\" />\n    <circle cx=\"407\" cy=\"410\" r=\"4\" fill=\"url(#metalGrad)\" />\n  </g>\n\n  <!-- Spiked Motorcycle Chains (Background Frame Arc) -->\n  <g id=\"chains\" stroke=\"url(#metalGrad)\" stroke-width=\"6\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\">\n    <!-- Chain loops behind skull -->\n    <path d=\"M 120 200 C 120 100, 392 100, 392 200 C 392 300, 320 400, 256 420 C 192 400, 120 300, 120 200 Z\" stroke-dasharray=\"14 8\" />\n    <!-- Spikes along chain -->\n    <polygon points=\"120,160 105,155 118,150\" fill=\"url(#metalGrad)\" />\n    <polygon points=\"170,110 165,95 178,102\" fill=\"url(#metalGrad)\" />\n    <polygon points=\"256,90 256,72 264,88\" fill=\"url(#metalGrad)\" />\n    <polygon points=\"342,110 347,95 334,102\" fill=\"url(#metalGrad)\" />\n    <polygon points=\"392,160 407,155 394,150\" fill=\"url(#metalGrad)\" />\n  </g>\n\n  <!-- Phantom Skull &amp; Ethereal Flames -->\n  <g id=\"phantom-skull\" filter=\"url(#glow)\">\n    <!-- Ghostly Aura / Back Flames -->\n    <path d=\"M 256 120 C 210 120, 180 150, 180 210 C 180 260, 200 290, 210 330 C 220 370, 240 380, 256 390 C 272 380, 292 370, 302 330 C 312 290, 332 260, 332 210 C 332 150, 302 120, 256 120 Z\" fill=\"url(#redGrad)\" opacity=\"0.85\" />\n    \n    <!-- Main Skull Bone Structure -->\n    <path d=\"M 256 140 C 200 140, 175 175, 175 230 C 175 270, 195 290, 205 320 C 212 340, 215 365, 230 375 L 282 375 C 297 365, 300 340, 307 320 C 317 290, 337 270, 337 230 C 337 175, 312 140, 256 140 Z\" fill=\"url(#boneGrad)\" stroke=\"#111\" stroke-width=\"4\" />\n\n    <!-- Skull Cracks &amp; Worn Details -->\n    <path d=\"M 256 140 L 252 185 L 262 205 L 250 220\" stroke=\"#334155\" stroke-width=\"2.5\" fill=\"none\" />\n    <path d=\"M 195 210 L 210 218 L 202 230\" stroke=\"#334155\" stroke-width=\"2\" fill=\"none\" />\n    <path d=\"M 317 210 L 302 218 L 310 230\" stroke=\"#334155\" stroke-width=\"2\" fill=\"none\" />\n\n    <!-- Eye Sockets (Deep Void with Red Glowing Cores) -->\n    <path d=\"M 215 200 C 200 200, 195 220, 210 245 C 225 245, 235 220, 220 200 Z\" fill=\"#0A0A0A\" />\n    <circle cx=\"215\" cy=\"223\" r=\"7\" fill=\"#FF1744\" />\n    <path d=\"M 297 200 C 312 200, 317 220, 302 245 C 287 245, 277 220, 292 200 Z\" fill=\"#0A0A0A\" />\n    <circle cx=\"297\" cy=\"223\" r=\"7\" fill=\"#FF1744\" />\n\n    <!-- Nasal Cavity -->\n    <path d=\"M 256 250 C 248 250, 244 270, 250 285 L 262 285 C 268 270, 264 250, 256 250 Z\" fill=\"#0A0A0A\" />\n\n    <!-- Jaw &amp; Teeth -->\n    <path d=\"M 218 310 L 294 310 L 288 365 C 275 372, 237 372, 224 365 Z\" fill=\"#CBD5E1\" stroke=\"#334155\" stroke-width=\"2\" />\n    <!-- Teeth Dividers -->\n    <line x1=\"256\" y1=\"310\" x2=\"256\" y2=\"350\" stroke=\"#0F172A\" stroke-width=\"3\" />\n    <line x1=\"238\" y1=\"310\" x2=\"238\" y2=\"345\" stroke=\"#0F172A\" stroke-width=\"2\" />\n    <line x1=\"274\" y1=\"310\" x2=\"274\" y2=\"345\" stroke=\"#0F172A\" stroke-width=\"2\" />\n    <line x1=\"222\" y1=\"315\" x2=\"222\" y2=\"338\" stroke=\"#0F172A\" stroke-width=\"2\" />\n    <line x1=\"290\" y1=\"315\" x2=\"290\" y2=\"338\" stroke=\"#0F172A\" stroke-width=\"2\" />\n  </g>\n\n  <!-- Worn Leather Jacket Collar Overlay (Foreground framing) -->\n  <g id=\"jacket-collar-front\" stroke=\"#0F0F10\" stroke-width=\"2\">\n    <!-- Left Lapel fold -->\n    <path d=\"M 150 320 L 190 380 L 120 460 L 70 420 Z\" fill=\"url(#leatherGrad)\" />\n    <path d=\"M 150 320 L 120 460 L 135 455 Z\" fill=\"#1C1C1E\" />\n    <!-- Right Lapel fold -->\n    <path d=\"M 362 320 L 322 380 L 392 460 L 442 420 Z\" fill=\"url(#leatherGrad)\" />\n    <path d=\"M 362 320 L 392 460 L 377 455 Z\" fill=\"#1C1C1E\" />\n  </g>\n\n  <!-- Distressed Grunge Typography &amp; Banners -->\n  <g id=\"typography\">\n    <!-- Main Title: GHOST RIDER -->\n    <text x=\"256\" y=\"72\" \n          font-family=\"'Impact', 'Arial Black', sans-serif\" \n          font-size=\"52\" \n          font-weight=\"900\" \n          font-style=\"italic\" \n          letter-spacing=\"4\" \n          text-anchor=\"middle\" \n          fill=\"url(#metalGrad)\" \n          stroke=\"#000000\" \n          stroke-width=\"5\" \n          paint-order=\"stroke fill\"\n          filter=\"url(#glow)\">GHOST RIDER</text>\n\n    <!-- Inner Red Highlight on Main Title -->\n    <text x=\"256\" y=\"70\" \n          font-family=\"'Impact', 'Arial Black', sans-serif\" \n          font-size=\"52\" \n          font-weight=\"900\" \n          font-style=\"italic\" \n          letter-spacing=\"4\" \n          text-anchor=\"middle\" \n          fill=\"url(#redGrad)\">GHOST RIDER</text>\n\n    <!-- Subtitle Banner / Background Plate -->\n    <path d=\"M 140 450 L 372 450 L 352 485 L 160 485 Z\" fill=\"#000000\" stroke=\"#FF1744\" stroke-width=\"2\" />\n\n    <!-- Subtitle: HELL BOUND -->\n    <text x=\"256\" y=\"476\" \n          font-family=\"'Impact', 'Arial Black', sans-serif\" \n          font-size=\"26\" \n          font-weight=\"bold\" \n          letter-spacing=\"6\" \n          text-anchor=\"middle\" \n          fill=\"#F8FAFC\" \n          stroke=\"#1C1C1E\" \n          stroke-width=\"2\">HELL BOUND</text>\n  </g>\n\n  <!-- Blood Splatters &amp; Grunge Accents -->\n  <g id=\"splatters\" fill=\"url(#redGrad)\">\n    <circle cx=\"160\" cy=\"180\" r=\"4\" />\n    <circle cx=\"145\" cy=\"190\" r=\"2\" />\n    <circle cx=\"355\" cy=\"175\" r=\"5\" />\n    <circle cx=\"370\" cy=\"195\" r=\"3\" />\n    <path d=\"M 210 90 Q 215 100 205 110 Z\" />\n    <path d=\"M 302 90 Q 297 100 307 110 Z\" />\n    <circle cx=\"256\" cy=\"425\" r=\"3\" />\n    <circle cx=\"240\" cy=\"435\" r=\"2\" />\n    <circle cx=\"272\" cy=\"435\" r=\"2.5\" />\n  </g>",
        "mode": "ai_generated",
        "prompt": "jaqueta de couro desgastada com caveira fantasma da banda de rock",
        "emblemOffsetX": 0,
        "emblemOffsetY": 0
      },
      "exported_texture_path": "textures/mh_assets/asset_1955_albedo.png",
      "file_hashes_sha256": {
        "mhclo": "46d463067d99f50b7f11dfcdae1d773dd28d30ff1862d11d83840ff8596b32b1",
        "obj": "30cbd23a06f938f8ab71927da6ff5a4a81dd70d765cefcda475ce58ddba47919",
        "mhmat": "ea77eb7d6a7a3b880af5193a2fe7274e8eac86a487d024d7b892b16ff9f432b9",
        "diffuse": "2fe30672f1595229780ecc9998c4ff94d3a830ff24df23fa944a5fb52bed0165"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/1955",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1902698254/elvs_leatherjacket.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1936364465/elvs_leatherjacket.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1371385497/elvs_leatherjacket.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/108010250/elvs_leatherjacket.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/1438861180/elvs_leatherjacket.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/2512/262357609/jacket_opill.png"
      }
    },
    {
      "nid": 3333,
      "name": "Sagerfrog's Glasses 03",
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
        "severity": "severe",
        "reasons": [
          "Malha esticada no encaixe (aresta máx 5.5 cm · 36.5× mediana)",
          "31.1% das arestas > 2× mediana após fit (malha irregular)"
        ],
        "fitted_bbox_m": {
          "min": [
            -0.083,
            1.806,
            0.018
          ],
          "max": [
            0.083,
            1.843,
            0.171
          ],
          "size": [
            0.166,
            0.037,
            0.153
          ]
        },
        "fitted_median_edge_m": 0.0015,
        "fitted_max_edge_m": 0.0549,
        "fitted_long_edge_pct": 31.13,
        "penetration_pct": 0,
        "degenerate_tri_pct": 0.33,
        "out_of_bounds_m": 0
      },
      "source_mesh_stats": {
        "vertices": 1664,
        "faces": 1642,
        "triangles": 3284,
        "edges": 3284,
        "bbox_obj_units": {
          "min": [
            -0.743,
            7.135,
            0.194
          ],
          "max": [
            0.743,
            7.442,
            1.442
          ],
          "size": [
            1.487,
            0.307,
            1.248
          ]
        },
        "median_edge_length": 0.0091,
        "max_edge_length": 0.4495,
        "long_edge_ratio_pct_over_2x_median": 32.58,
        "max_to_median_ratio": 49.38,
        "is_suspicious_source_mesh": true,
        "suspicious_badge": "malha suspeita — testar no preview",
        "suspicious_reasons": [
          "Arestas gigantes no .obj (máx 0.449 · 49.4× mediana)",
          "32.6% das arestas > 2× a mediana (malha irregular)"
        ]
      },
      "chosen_color_hex": "#D0E8FF",
      "diffuse_avg_hex": "#79726E",
      "diffuse_avg_rgb": [
        0.475,
        0.448,
        0.433
      ],
      "diffuse_avg_source": "png_pixels",
      "multiplicative_tint_rgb": [
        1.715,
        2.031,
        2.308
      ],
      "use_original_texture": false,
      "material_spec": {
        "materialClass": "glass",
        "summaryPt": "Vidro de óculos transparente com leve reflexo azulado, seguindo as propriedades PBR para lentes de grau com alto índice de refração e tratamento antirreflexo.",
        "baseColorHex": "#D0E8FF",
        "secondaryColorHex": "#A0C8F0",
        "accentColorHex": "#FFFFFF",
        "roughness": 0.05,
        "metalness": 0.05,
        "transmission": 0.88,
        "ior": 1.52,
        "opacity": 0.45,
        "clearcoat": 1,
        "sheen": 0,
        "doubleSide": true,
        "weavePattern": "tinted_glass_gradient",
        "patternScale": 12,
        "wearAmount": 0,
        "hasCustomEmblem": false,
        "emblemArtStyle": "typography_slogan",
        "emblemArtBrief": "vidro  de óculos com leve reflexo azulado",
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
        "prompt": "vidro  de óculos com leve reflexo azulado"
      },
      "exported_texture_path": null,
      "file_hashes_sha256": {
        "mhclo": "9408fcc519593efdb7970471a1b178cb271b4b76ce64e97a088efad034cd035c",
        "obj": "28fc0e1b6ae17c20c2cccba4f634695dea1855cb9b4bfb316bc4e0e87d3a4f1f",
        "mhmat": "ea2b72c4205413cd696f54fb70244df1d340129994a9c6bcb27af53ea3252759",
        "diffuse": "abdffba05114cdcaa040809dbe800d54b9de17af192ea4a9efefd5537fdc102f"
      },
      "urls": {
        "pageUrl": "https://www.makehumancommunity.org/node/3333",
        "mhcloUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1168914150/Sagerfrog's_Glasses_03.mhclo",
        "objUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/985354819/Sagerfrog's_Glasses_03.obj",
        "mhmatUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/2145159935/Sagerfrog's_Glasses_03.mhmat",
        "diffuseUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/374961352/Sagerfrog's_Glasses_03.png",
        "thumbUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/1318422012/thumb03.thumb",
        "renderUrl": "http://files.makehumancommunity.org/sites/default/files/clothes/6454/535481153/03.png"
      }
    }
  ],
  "project_accessories": [],
  "morphology_studio": {
    "gender": "male",
    "height_m": 1.95,
    "head_scale": 0.98,
    "neck_length": 1.04,
    "neck_thickness": 1.02,
    "shoulder_width": 1.22,
    "chest_volume": 1.1,
    "bust_volume": 0.02,
    "waist_width": 0.88,
    "hip_width": 0.9,
    "glute_volume": 0.85,
    "arm_length": 1.08,
    "arm_thickness": 0.96,
    "leg_length": 1.12,
    "leg_thickness": 0.94,
    "hand_scale": 1.05,
    "foot_scale": 1.04,
    "muscle_definition": 0.82,
    "body_fat": 0.14,
    "posture_slouch": 0.2,
    "face_width": 0.96,
    "jaw_width": 1.12,
    "jaw_sharpness": 0.88,
    "chin_length": 1.02,
    "cheekbone_prominence": 1,
    "cheek_hollow": 0.65,
    "brow_ridge": 0.95,
    "eye_size": 0.94,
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
    "nose_length": 1.06,
    "nose_width": 0.96,
    "nose_bridge": 1,
    "mouth_width": 1,
    "lip_fullness": 0.9,
    "ear_size": 1,
    "ear_pointiness": 0,
    "skin_hex": "#E0B79B",
    "hair_hex": "#30221C",
    "hair_accent_hex": "#3E332D",
    "hair_highlight_pattern": "mechas",
    "hair_highlight_intensity": 0.75,
    "hair_style": "bald",
    "hair_volume": 1,
    "eye_left_hex": "#5A7285",
    "eye_right_hex": "#5A7285",
    "eye_left_pack": "system_eye_materials01",
    "eye_left_texture": "grey_steel_eye.png",
    "eye_right_pack": "system_eye_materials01",
    "eye_right_texture": "grey_steel_eye.png",
    "eye_iris_disc_pct": 52,
    "underwear_hex": "#222222",
    "underwear_style": "none",
    "facial_scar": 0,
    "facial_hair": 0.1,
    "eyeliner_intensity": 0.1,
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
      "studio_value": 1.95,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-height/Height",
      "mpfb_value": "0.877 (195 cm)"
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
      "studio_value": 0.14,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-universal/Weight",
      "mpfb_value": "0.305"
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
      "studio_value": 1.12,
      "status": "mpfb_macro",
      "mpfb_parameter": "macrodetails-proportions/BodyProportions + legs/legs-scale-vert",
      "mpfb_value": "0.632 (delta 0.43)"
    },
    {
      "studio_key": "shoulder_width",
      "studio_value": 1.22,
      "status": "mpfb_target",
      "mpfb_parameter": "shoulders/shoulders-dist-decr|incr",
      "mpfb_value": "0.524"
    },
    {
      "studio_key": "chest_volume",
      "studio_value": 1.1,
      "status": "mpfb_target",
      "mpfb_parameter": "torso/torso-scale-horiz + torso/torso-scale-depth",
      "mpfb_value": "0.222"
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
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "hip/hip-scale-horiz-decr|incr",
      "mpfb_value": "-0.357"
    },
    {
      "studio_key": "glute_volume",
      "studio_value": 0.85,
      "status": "mpfb_target",
      "mpfb_parameter": "buttocks/buttocks-volume-decr|incr",
      "mpfb_value": "-0.429"
    },
    {
      "studio_key": "arm_length",
      "studio_value": 1.08,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-length + lowerarm-length",
      "mpfb_value": "0.320"
    },
    {
      "studio_key": "arm_thickness",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/upperarm-scale-depth + lowerarm-scale-depth",
      "mpfb_value": "-0.133"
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
      "studio_value": 1.05,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-hand-scale + r-hand-scale",
      "mpfb_value": "0.091"
    },
    {
      "studio_key": "foot_scale",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "armslegs/l-foot-scale + r-foot-scale",
      "mpfb_value": "0.080"
    },
    {
      "studio_key": "neck_length",
      "studio_value": 1.04,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-vert-decr|incr",
      "mpfb_value": "0.114"
    },
    {
      "studio_key": "neck_thickness",
      "studio_value": 1.02,
      "status": "mpfb_target",
      "mpfb_parameter": "neck/neck-scale-horiz + neck-scale-depth",
      "mpfb_value": "0.050"
    },
    {
      "studio_key": "head_scale",
      "studio_value": 0.98,
      "status": "mpfb_target",
      "mpfb_parameter": "head/head-scale-decr|incr",
      "mpfb_value": "-0.091"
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
      "studio_value": 1.12,
      "status": "mpfb_target",
      "mpfb_parameter": "chin/chin-jaw-width-decr|incr",
      "mpfb_value": "0.267"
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
      "studio_value": 1,
      "status": "mpfb_target",
      "mpfb_parameter": "cheek/l-cheek-bones-decr|incr + r-cheek-bones",
      "mpfb_value": "0.990"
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
      "studio_value": 0.95,
      "status": "mpfb_target",
      "mpfb_parameter": "forehead/forehead-trans-forward",
      "mpfb_value": "0.825"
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
      "studio_value": 1.06,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-vert-decr|incr",
      "mpfb_value": "0.125"
    },
    {
      "studio_key": "nose_width",
      "studio_value": 0.96,
      "status": "mpfb_target",
      "mpfb_parameter": "nose/nose-scale-horiz-decr|incr",
      "mpfb_value": "-0.114"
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
      "studio_value": 0.9,
      "status": "mpfb_target",
      "mpfb_parameter": "mouth/mouth-upperlip-volume + mouth-lowerlip-volume",
      "mpfb_value": "-0.133"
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
      "studio_value": 0.1,
      "status": "studio_only",
      "mpfb_parameter": "— (usar asset .mhclo hm09 ou textura de pele)",
      "mpfb_value": "N/A"
    },
    {
      "studio_key": "eyeliner_intensity",
      "studio_value": 0.1,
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
    "frown_anger": 0.25,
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
    "azimuthDeg": 82,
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
# Exemplo Godot 4.8 (GDScript) — Aplicar uuh_noir_toon.gdshader + contorno em luiz_nero_v1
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
