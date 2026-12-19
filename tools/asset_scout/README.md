# Asset Scout — catálogo local de assets MPFB/MakeHuman

App local mínimo para **mapear e encontrar assets** do acervo MakeHuman/MPFB
instalado na máquina e ranquear candidatos parecidos com uma folha de referência —
sem depender de memória de nomes de pasta.

## Rodar

```powershell
python tools/asset_scout/scout.py --port 8765
# abra http://127.0.0.1:8765
```

- Raiz padrão: dados do MPFB (`%APPDATA%\Blender Foundation\...\mpfb\data`).
- Raízes extras (packs novos, dados do MakeHuman standalone):
  `--root CAMINHO` (repetível) ou variável `ASSET_SCOUT_ROOTS` (`;`-separada no Windows).
- Categorias indexadas: `hair`, `clothes`, `eyebrows`, `eyelashes`, `eyes`,
  `skins`, `teeth`, `tongue` (pastas com `.thumb`/`.mhclo`/`.mhmat`).

## Busca por referência (requer chave)

Defina **só no ambiente da sessão** (nunca em arquivo do repo):

```powershell
$env:GOOGLE_API_KEY = "<sua chave>"
python tools/asset_scout/scout.py
```

Com a chave, envie a imagem da folha no campo próprio: o Gemini Vision recebe a
referência + montagens rotuladas das miniaturas (máx. 96 candidatos com thumb) e
devolve, por categoria, o ranking com justificativa — saída pronta para virar
preset em `tools/gen_characters.py`. Sem chave: busca textual/galeria apenas.

## Limites honestos

- Só enxerga o que está **instalado em disco** nas raízes indexadas (packs não
  baixados não aparecem — baixar pack oficial é passo separado, com licença/atenção
  ao Spike A descartado).
- O ranking do Gemini é consulta visual sobre miniaturas: shortlist, não verdade —
  confirmar sempre no render do personagem (Portão B).
- Servidor em `127.0.0.1` apenas; nenhum dado sai além das imagens enviadas ao Gemini.
