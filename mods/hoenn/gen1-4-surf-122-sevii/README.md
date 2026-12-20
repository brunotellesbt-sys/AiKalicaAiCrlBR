# Surf em Hoenn e Six Island · Gen 1–4

A **Mirage Island** fica na Rota 130. Aproxime-se pelo sul e desembarque na faixa de areia em frente à escada. A ilha permanece disponível em qualquer dia e com qualquer equipe. O Atlas identifica o ponto como **MIRAGE ISLAND - ROUTE 130**.

Na **Rota 122**, o traço azul circunda o Monte Pira. Em **Six Island**, siga para leste por Water Path. A abertura entre os recifes leva à **Rota 72**, identificada nas versões antigas como Kanto-Sevii Sea 03.

[Capturas do jogo e revisão](../../../docs/design/surf-122-sevii/README.md) · [Atlas completo](atlas.png) · [Projeto do Porymap](../../../Porymap/Journey-Gen1-4.zip)

| Edição | Base do #305 | ROM atual | Provas no mGBA |
|---|---|---|---|
| [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba) | `e2740758` | `800ee7cd` | [Normal.zip](provas/Normal.zip) |
| [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba) | `49f3a8df` | `9ad47235` | [Hard.zip](provas/Hard.zip) |

## Montagem

| Local | Mudança no Porymap 6.3.1 |
|---|---|
| Rota 122 · 0.37 · J38 | Traçado em 1× e 2×. A grade de campo e as saídas para as Rotas 121 e 123 permanecem iguais. |
| Water Path · 37.56 · J654 | Ampliação de 24 × 100 para 56 × 100 a leste. As primeiras 24 colunas e as três conexões a oeste permanecem intactas. O canal inclui cinco linhas livres em y=41–45. |
| Rota 72 · 95.95 · J1545 | Abertura em x=0, y=10–14. As conexões leste e oeste usam deslocamentos +31 e −31. |
| Rota 130 · 0.45 · J263 | A ilha do layout nativo 46 integra a grade principal. O recorte preserva as três conexões de Journey e as bordas externas da rota. |

A rotina de presença consultada pela Rota 130 e pelo observador de Pacifidlog sempre devolve verdadeiro. O evento de entrada mantém o layout 263. O GPS distingue os dois lados da Rota 122 e avança com o jogador no novo canal. Os demais pontos usam a rotina anterior.

Para atualizar uma partida, salve pelo menu do jogo e use **Continue**. O jogo descarta o trecho antigo da câmera na passagem e na ilha. Se um save em Surf coincidir com a nova ilha, a retomada ocorre na água em (41,31), diante da escada. Saves de estado do emulador podem reter o mapa antigo.

## Reprodução

Na raiz, use o par do #305 com seu SHA256SUMS em `BASE`, uma pasta temporária nova em `OUT` e a biblioteca compilada de `tools/rom_hacks/mgba_bridge.c` em `LIB`. A montagem exige Python com Pillow, Porymap 6.3.1 e os binutils arm-none-eabi.

```sh
p=mods/hoenn/gen1-4-surf-122-sevii
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$p/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
    python3 "$p/provar.py" "$LIB" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_surf_122_sevii.py'
```

O [manifesto](manifest.json) relaciona os arquivos do editor e as somas das ROMs, do Atlas e dos quatro patches BPS. As provas usam baterias em Water Path, posicionamento para iniciar cada percurso e Repel. Os deslocamentos, as travessias, o comando de Surf e o salvamento usam o controle do mGBA.
