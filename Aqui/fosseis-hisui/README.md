# PR #398 · Provas dos fósseis de Hisui

[Guia e comparações](../../docs/design/fosseis-hisui/README.md) · [Montagem](../../mods/hoenn/gen1-4-fosseis-hisui/README.md)

| Edição | Capturas originais, comandos, equipes e Flash | Habitats |
|---|---|---|
| Normal | [Três casos](Normal.zip) | [108 trajetos](habitats-Normal.json) |
| Hard | [Três casos](Hard.zip) | [108 trajetos](habitats-Hard.json) |
| Normal antes dos fósseis | [Museu](base-Normal.zip) e [Seafoam](../familias-a-385/campo-Normal.zip) | [Camada anterior](../familias-a-385/estabilidade/habitats-Normal.json) |

As partidas partem de cópias de `prisao/dezoito.sav` da [bateria de estabilidade](../estabilidade-c/). Cada caso salva e volta pelo Continue. A regressão confere o slot anterior, a equipe, o inventário e as assinaturas dos dois arquivos de jogo.

- **Museu** · A preparação posiciona o jogador diante do cientista de Pewter, com Swampert e três fósseis antigos. O piloto abre a lista antes e depois de acrescentar uma unidade de cada item novo pela função da mochila. Cancela sem gastar, restaura Sneasel, Qwilfish, Voltorb e Growlithe de Hisui e termina com o Helix Fossil. As escolhas são feitas por botões. Cada restauração consome apenas o item escolhido. A edição anterior restaura só Omanyte.
- **Estoque** · Chamar a restauração diretamente sem o fóssil falha para as quatro receitas. Depois a mochila recebe 999 unidades de cada e recusa a milésima.
- **Seafoam** · A preparação repete a primeira versão do #398, na posição (18,11) do primeiro andar, a pé, com zero a cinco insígnias. A espécie é sorteada em campo. O piloto captura o Sneasel comum com a Master Ball. A tabela completa das três fases e os sorteios do mGBA também são conferidos. A amostra não mede a frequência dos encontros.

## Repetição

Na raiz do projeto, com libmgba-dev e Pillow. Use pastas de saída novas. Para o comparativo, coloque em `/tmp/familias` a Normal de `1e5bd2d`.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
d=Aqui/fosseis-hisui
python3 "$d/provar.py" Normal /tmp/mgba.so /tmp/antes --base --roms /tmp/familias
for ed in Normal Hard; do
  python3 "$d/provar.py" "$ed" /tmp/mgba.so /tmp/depois
  python3 tools/stability/habitats_385.py /tmp/mgba.so "$ed" /tmp/habitats
done
python3 -B tools/hoenn/test_gen1_4_fosseis_hisui.py
```
