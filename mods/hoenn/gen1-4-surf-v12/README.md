# Gen 1–4 · Surf v12 e Pokédex

A v12 reúne os [três trechos do #194](../../../Aqui/provas-gen1-4/ia3/pilotos/README.md) e a [paginação do #202](../gen1-4-area-paginas/README.md) na campanha do #200. A distribuição inclui as duas mudanças. Se for aplicar o patch manualmente, use uma cópia da ROM original do #200 e **apenas o BPS desta pasta** da mesma edição.

| Edição | Entrada do #200 | SHA-256 da v12 |
| --- | --- | --- |
| [Normal](Normal.bps) | `ed2b7202…` | `49eeadd5be02cf277c85abad3bcb11dceed1e02e90b9acf8bc434fa755f787b4` |
| [Hard](Hard.bps) | `ea7caf1e…` | `86ac1d6aa82c932b6ceac3a3e47e03c0f461e4cd3db2a6fce505e066e0d75224` |

[Manifesto completo](manifest.json) · [Atlas](mapa.png) · [Baterias de teste antes e depois](native/saves.zip)

## Como retomar a partida

Guarde uma cópia do arquivo `.sav`. Use **Continue** dentro do jogo. O estado instantâneo do emulador pode restaurar o mapa antigo. Se o personagem estava em uma faixa retirada, o jogo o leva em Surf a uma faixa aberta. Salve pelo menu na nova versão.

| Trecho | Casas retiradas | Destino local | Passos de ida e volta | Divisas | Barreiras testadas |
| --- | ---: | --- | ---: | ---: | ---: |
| Faixa paralela | 132 | Sea124 (12, 2) | 88 | 4 | 3 |
| Trecho largo | 360 | Sea243 (20, 4) | 126 | 4 | 3 |
| Ponta do recife | 48 | Sea469 (4, 4) | 66 | 4 | 1 |

Na Pokédex, abra **AREA** de Finneon ou Lumineon e use cima e baixo para mudar de página. Com **A** para ampliar, as setas passam pelos marcadores individuais. Cada espécie tem 130 registros em cinco páginas. O registro 99 aponta para o canal aberto de Sea465 em (178, 99).

## O que foi testado em cada edição

- [Migração e percursos](native/percursos.json). O mGBA reabriu três saves do #191 no #200, gravou as baterias pelo menu e retomou cada uma na v12. O jogo preservou os 872 bytes de flags após salvar e abrir novamente. Os trajetos usam os controles do emulador.
- [Cobertura da rotina da ROM](native/lookup.json). O ensaio chamou a rotina de migração em memória para as 540 casas retiradas e as 1.448 casas navegáveis preservadas nos oito mapas. Também conferiu as 577 casas novas de cenário. A cobertura por posição usa chamadas diretas. Os três percursos acima usam partidas completas de teste.
- [Compatibilidade e Atlas](native/legacy.json). As 18 partidas das versões 9 e 10 conservaram seus destinos. A memória de vídeo do Atlas no menu e na Pokédex coincidiu com o desenho esperado nas duas escalas e após voltar ao mapa geral.
- [Pokédex](native/pokedex.json). A contagem das 493 espécies soma 975 registros consultáveis. Os dois peixes passaram por todas as páginas e por 130 seleções em cada sentido no zoom. Foram preservados os rodapés de 16 espécies de controle, incluindo as pistas de habitat e de reprodução.
- [Encontros e câmaras](native/field.json). Finneon apareceu com cinco insígnias e Lumineon com doze. O ensaio preparou a posição e a fase em cópias temporárias e navegou até o encontro. A paleta de Darkrai carregada pelo mGBA coincidiu com a do #200. Os saves antigos de Cresselia, Darkrai e Shaymin permitiram retornar ao exterior.

## Montagem

O montador autentica a base e o BPS do #202. Reconstitui os oito mapas e as quatro matrizes gráficas do #194, compara os hashes e mantém a tabela da campanha. Somente as duas coordenadas X de Sea465 mudam na AREA. A paginação já vem do #202. O mapa ampliado do site deriva dos tiles da ROM.

A busca de resgate consulta 48 intervalos novos. Abaixo da v11, a rotina anterior continua disponível. A tabela de cenário cresceu de 5.572 para 5.596 intervalos e cruzaria em 76 bytes a paleta de Darkrai. Os 512 bytes da paleta foram copiados para `0x1FFEC50` e o único ponteiro foi atualizado. Essa área e o código em `0x1FFE450` ocupam parte do antigo banco de gráficos aposentado na v11. O montador autentica os bytes disponíveis antes de escrever.

A nova curva ao norte de Lavender e a mudança da entrada da Moon-Dream Cave ficam fora destes três recortes.

## Reprodução

Use Python 3.11 ou superior, Pillow, binutils para ARM e a ponte do mGBA do projeto. Na raiz do repositório, aponte `BASE` para os dois GBAs do #200 com os nomes originais. Use uma pasta de saída separada. Os testes usam cópias de partidas, avanço sem espera entre quadros e preparação de estados. O relógio do emulador pode mudar o hash de um novo save.

```sh
set -eu
mod=mods/hoenn/gen1-4-surf-v12
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
python3 -B "$mod/build.py" "$BASE" "$tmp/games"
for file in Normal.bps Hard.bps manifest.json mapa.png; do
    cmp "$tmp/games/$file" "$mod/$file"
done
python3 -B "$mod/surf.py" "$BASE" "$tmp/games" "$tmp/mgba.so" "$tmp/surf"
python3 -B "$mod/legacy.py" "$tmp/games" "$tmp/mgba.so" "$tmp/legacy.json"
for test in test_lookup field pokedex; do
    python3 -B "$mod/$test.py" "$BASE" "$tmp/games" "$tmp/mgba.so" "$tmp/$test.json"
done
```
