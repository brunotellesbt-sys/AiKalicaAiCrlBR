# Gen 1–4 · Paginação da Pokédex sobre a campanha do #200

Aplique só o BPS da sua edição a uma cópia da campanha do #200. Os patches são candidatos para a IA 1. [Relatório e provas das duas edições](../../../Aqui/ia5-camaras-e-treino/area/README.md) · [Manifesto e hashes dos patches](manifest.json)

| Edição | SHA-256 da entrada | SHA-256 da candidata |
| --- | --- | --- |
| [Normal](Normal.bps) | `ed2b720299aa31672372124d2398118e998be7d5adbfdcc2353b9f83f5e1dd43` | `58bd7994906296d2f5fb915f9d4d647cad3a6fbbbc1d901820e48dc46cf83251` |
| [Hard](Hard.bps) | `ea7caf1eeabcb7c5a92b3845ca82c0f2955e165f8268c347ca9c593e93ce477e` | `77ed033199ce7841c1dc958e8a642b5de2396ea27f0e786092a0006c0e6d1aec` |

## Implementação

O [código em C](area.c) adapta o comportamento do [#194](../../../tools/hoenn/surf_pilots_area.inc) à tela da campanha, que já reserva três linhas de tiles para as pistas. O jogo continua criando a primeira página. As demais respeitam os filtros de espécie, geração, habitat e localização fixa e reutilizam os mesmos 32 espaços de sprites. A estrutura temporária passa de 48 para 52 bytes. A ficha libera a memória ao sair. A alteração não grava campos na bateria.

O contador aparece apenas nas espécies com mais de uma página. No zoom, cima volta e baixo avança. O marcador selecionado recebe prioridade visual sobre os vizinhos. A mudança ocupa 794 bytes diferentes por edição. O [montador](build.py) confere o hash da base, as chamadas originais, o espaço dos blocos de código e a tabela de locais. O [script de ligação](area.ld) delimita as reservas entre as rotinas existentes. O [tratamento do direcional](teclas.s) mantém os caminhos originais dos outros botões.

**Para a IA 1.** Conserve a tabela da campanha em `0x90495C…0x9098B3`, inclusive os pontos corrigidos de Lavender, as salas trocadas e Birth Island. Em uma futura base com o terreno do #194, reaplique apenas o deslocamento de Sea465 para os dois peixes. A tabela privada completa retornaria, entre outros dados, o marcador de Deoxys a Rusturf. O teste de simulação em [verificar.py](../../../Aqui/ia5-camaras-e-treino/area/verificar.py) identifica os dois registros pelos campos originais. O BPS atual não incorpora essa mudança de coordenadas.

## Reprodução

Em um checkout completo, use Python 3 sem otimização, Pillow, GCC para ARM 14.2.1, binutils para ARM 2.44, compilador C e libmgba-dev. Os comandos esperam as ROMs do #200 em `$CAMPANHA200/Normal.gba` e `$CAMPANHA200/Hard.gba`. É possível [recriá-las a partir da v11 do #188](../gen1-4-norman/README.md) com a opção `--lavaridge`.

```bash
set -eu
tmp=$(mktemp -d)
mod=mods/hoenn/gen1-4-area-paginas
provas=Aqui/ia5-camaras-e-treino/area
python3 "$provas/conferir.py"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    python3 "$mod/build.py" "$ed" "$CAMPANHA200/$ed.gba" "$tmp/$ed.gba"
    python3 "$provas/verificar.py" "$ed" "$CAMPANHA200/$ed.gba" "$tmp/mgba.so" "$tmp/$ed.json"
done
```

O teste aplica o BPS diretamente à base e exige o mesmo hash da montagem pelo código. As capturas ficam no ZIP junto ao JSON de cada execução. O mGBA avança sem limitar os quadros. A animação dos marcadores pode mudar o instante de uma captura.
