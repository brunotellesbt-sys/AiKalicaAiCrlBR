# Ginásios extras da Gen 1–4

[Galeria com as oito plantas](../../../docs/design/ginasios-unicos/README.md) · [ROMs](../../../roms/README.md) · [SHA-256 e arquivos alterados](manifest.json) · [Provas Normal](provas/Normal.zip) · [Provas Hard](provas/Hard.zip)

Da porta até o líder há um caminho por sala. A trilha mais clara indica a direção principal. Nas quatro paradas, há espaço para os treinadores se aproximarem pelos lados. Cada área de treino termina na própria parada. O guia fica num recuo do saguão.

| Gen 1–4 | Base do #344 | ROM com as oito salas | Volta para a base |
| --- | --- | --- | --- |
| [Normal](Normal.bps) | `1d8832fd` | `950047e2` | [BPS inverso](Normal-volta.bps) |
| [Hard](Hard.bps) | `b3988a79` | `9d94fc79` | [BPS inverso](Hard-volta.bps) |

## Como continuar uma partida

Guarde uma cópia do arquivo `.sav` e use **Continue** no menu do jogo. Quem salvou dentro de uma das oito salas antigas volta ao saguão do mesmo ginásio. Isso evita reaparecer sobre obstáculos. As vitórias e recompensas continuam registradas. Depois de salvar de novo, a posição exata volta a valer. Estados instantâneos do emulador não passam pela migração.

O código anterior em `0x4E7800` usa a posição horizontal do guia para reconhecer a planta salva. Em 87.0–87.7 o guia passou de quatro para duas casas à direita do centro. [O montador](montar.py) ajusta a tabela e a restauração do guia na memória. Nos outros mapas a rotina continua chamando a de `0x4EE400`.

## O que foi conferido

- [Percursos](percursos.py) mantém as saídas, as dimensões e o local dos líderes. Da porta dupla até o líder, o conjunto das casas transitáveis é conexo e sem ciclos. Cada campo de visão de seis casas cruza o caminho uma vez, na terceira casa. A remoção de qualquer ponto do trajeto interrompe a ligação. Os testes também simulam um atalho indevido.
- [Cenários](cenarios.py) desenha as peças dos oito bancos secundários exclusivos. Cada sala usa uma faixa de `0x6000` bytes a partir de `0x122C000`, até `0x125BFFF` no conjunto. O exportador verifica o uso anterior da faixa. As peças de saída foram preservadas. O projeto Porymap tem 48 arquivos alterados, oito grades J920–J927, oito mapas de eventos e quatro arquivos de arte por banco.
- [Regressão](../../../tools/hoenn/test_gen1_4_ginasios.py) lê os dois cartuchos, decodifica os pixels de cada bloco novo, cruza arte, colisão e altura, recompõe o resultado e confere os BPS nos dois sentidos. Compara os eventos, os terrenos e os bancos gráficos das 18 salas dos 16 ginásios clássicos com a base. Os testes da planta anterior continuam exercitando a última versão que a usava.
- [Partidas](provar.py) reutiliza as baterias de campanha do [ensaio do #235](../../../Aqui/provas-gen1-4/ia4/plantas-235/README.md). Em cópias descartáveis, posiciona o jogador diante da entrada, reabre os duelos e reforça a equipe para acelerar as batalhas. O objetivo é verificar a travessia, os eventos e a retomada. Não mede a dificuldade das equipes.
- As pastas `antes` e `legado` mostram a migração de pontos onde o piso virou obstáculo. O teste compara o progresso e cada bloco que o mGBA carregou. Em `depois`, entra pela porta, vence quatro treinadores e o líder e refaz o caminho para sair. Há SAVE, reinício e Continue após a segunda luta e depois da saída, com verificação das vitórias e recompensas. Os arquivos usam o índice final do mapa, de 0 a 7.

## Reprodução

Use Python 3.12, Pillow, a biblioteca de desenvolvimento do mGBA e o [ambiente do Porymap](../../../tools/porymap/README.md). Na raiz do repositório, com o commit do #344 disponível localmente, use uma pasta temporária nova.

```bash
set -e
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
mod=mods/hoenn/gen1-4-ginasios
work=$(mktemp -d)
base=$work/base
out=$work/resultado
mkdir "$base"
ref=d4b6a9da9ec3882b0943b50ffd9e9c71c8c6a99e
git show "$ref:roms/SHA256SUMS" > "$base/SHA256SUMS"
git show "$ref:Porymap/Journey-Gen1-4.zip" > "$base/Journey-Gen1-4.zip"
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  git show "$ref:roms/$name" > "$base/$name"
done
python3 "$mod/montar.py" "$base" "$out"
python3 tools/porymap/migrar.py --roms "$out/roms" --zip "$out/Porymap/Journey-Gen1-4.zip" conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_ginasios.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_plantas.py
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$work/bridge.so"
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  python3 "$mod/provar.py" "$ed" "$base/$name" "$work/bridge.so" "$work/provas" antes
  for modo in legado depois; do
    python3 "$mod/provar.py" "$ed" "$out/roms/$name" "$work/bridge.so" "$work/provas" "$modo"
  done
  (cd "$work/provas/$ed" && python3 -m zipfile -c "$work/$ed.zip" antes legado depois inicio.sav)
done
python3 "$mod/galeria.py" "$work/galeria"
```

A galeria usa as provas versionadas na pasta `provas`. Os panoramas representam o terreno do cartucho. A câmera do mGBA mostra os personagens em jogo.
