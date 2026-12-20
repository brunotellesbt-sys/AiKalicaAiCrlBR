# Ilha 5 e ponte de Vermilion

Gen 1–4 Normal `9ae76951` e Hard `10a5cb3a`, com os PRs #317 e #318. [Antes e depois](../../../docs/design/ilha5/README.md).

## O que muda na água

A costa oeste terminava três linhas acima do fim da Ilha 5. O começo do canal ao sul ocupava o espaço dos barcos. Ao mudar de mapa, o jogo carregava a água desse canal e perdia os barcos da vista.

O início de Coast 05 agora coincide com a linha 12 da ilha. A costa termina em y=19 e o canal começa logo abaixo. Os dois barcos continuam nos lugares de origem. Os mapas ao redor usam os eventos 4 e 5 da ilha com coordenadas relativas. Quem carregar um save antigo sobre a nova fileira volta à água livre ao lado, ainda em Surf.

| Trecho | Alteração no Porymap 6.3.1 |
| --- | --- |
| Ilha 5, J636 | A linha oeste termina na quina da costa. A fileira sob os barcos passa para a linha seguinte, sem pedras soltas em y=19. |
| Sea 285, Coast 05 e Sea 300, J1406, J1407 e J1421 | Saem dois blocos de 2×2 no meio da passagem. A linha de baixo começa em x=19 de Sea 300 e continua em Sea 301 e na Rota 67. |
| Resort Gorgeous e Water Labyrinth, J648 e J649 | A borda externa sinaliza o limite de Surf. O caminho de água entre os mapas continua livre. |
| Vermilion, J486 | Em (33,31) e (34,31) a madeira tem a mesma borda do trecho vizinho. Os dois blocos mantêm a colisão sob o barco. |

A câmera e o Continue usam a reserva de `0x47AE00` até antes de `0x47BA00`. A leitura de borda em `0x151786` passa pela vista da ilha e preserva a rotina do #316. A tabela em `0x479B00` tem 441 projeções. O Continue em `0x46E036` preserva a chamada do #317.

## Verificação

[Normal](provas/Normal.zip) e [Hard](provas/Hard.zip) incluem capturas, saves e o trajeto registrado em `campo.json`. Compare `bloco-antes` com `costa`, `sul-antes` com `sul-continue` e `ponte-antes` com `ponte`. A captura `linha` mostra as 15 pedras visíveis no trecho da Rota 67. O teste atravessa o canal nos dois sentidos, tenta cruzar a barreira e reabre a partida na costa.

Na raiz do repositório, com o par do #317 em `$BASE`, o Porymap e a biblioteca de campo do mGBA já instalados, execute

```sh
python3 mods/hoenn/gen1-4-ilha5/montar.py "$BASE" "$OUT"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
for ed in Normal Hard; do
  python3 mods/hoenn/gen1-4-ilha5/provar.py "$LIB" "$BASE" roms "$PROVAS" "$ed"
done
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_ilha5.py
```
