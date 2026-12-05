# Creation Cave e Porygon nas duas ordens

Na candidata do PR #156, as duas ordens permitem concluir o capítulo de Porygon e capturar Dialga, Palkia, Giratina e Arceus. Executei quatro percursos no mGBA 0.10.5, dois na Normal e dois na Hard. Parti em cada edição de duas cópias da mesma bateria costeira com 24 insígnias, Galactic concluída, quatro Master Balls, Repel e Dive. O manifesto identifica as ROMs, a origem e cada bateria de chegada. [Resultados por percurso](resultados.json)

| Ordem jogada | O que aconteceu | Save Normal | Save Hard |
| --- | --- | --- | --- |
| Porygon primeiro | Resolvi o teclado em Sootopolis e reabri o epílogo. Voltei ao salão da Creation Cave, entrei nas quatro câmaras, capturei os quatro lendários e salvei no salão. | [Creation Cave](normal-porygon-primeiro.sav) | [Creation Cave](hard-porygon-primeiro.sav) |
| Capturas primeiro | Cheguei da costa com Surf e Dive e capturei o quarteto. Reabri a partida, joguei o capítulo de Porygon e salvei depois do teclado. | [Centro de Sootopolis](normal-capturas-primeiro.sav) | [Centro de Sootopolis](hard-capturas-primeiro.sav) |

Usei atalhos de posição para começar os trechos de Porygon e para voltar ao salão após o epílogo. Joguei as quatro entradas de câmara, as batalhas e a escolha das Master Balls pelos controles. Cada captura consumiu uma bola. Depois de fechar o emulador e dar Continue, cada bateria manteve Red, as 24 insígnias, os seis membros da equipe, os quatro registros de espécie no PC e a etapa 8 de Porygon. Ao revisitar as câmaras, os quatro encontros continuaram encerrados. [Captura de Arceus após o epílogo na Normal](normal-arceus.png) · [Captura na Hard](hard-arceus.png)

O menu do jogo indicava texto FAST em ambas as edições. A partir do mesmo estado anterior à confirmação da Master Ball de Arceus, repeti os mesmos 600 quadros a 1× e sem limitador. Na Normal o tempo de relógio caiu de 10,046 s para 0,466 s, e na Hard de 10,046 s para 0,432 s. O quadro final foi idêntico entre as velocidades em cada edição. Os tempos medem esse trecho nesta máquina.

## Repetir o Continue das quatro baterias

Gere as ROMs com o instalador do #156 e compile a ponte do mGBA conforme o roteiro de Porygon. Na raiz do repositório, execute uma vez para cada edição. O verificador reconhece a ROM pelo SHA-256, autentica as duas baterias, lê as espécies dos registros do PC e abre cada partida em um processo de emulação reinicializado. [Instalador das ROMs](../../../mods/hoenn/porygon-campaign/README.md) · [Compilação da ponte](../../../mods/hoenn/porygon-prayer/README.md)

```sh
python3 Aqui/provas-ia2-gen1-4/creation-porygon/conferir.py /tmp/porygon-mgba.so Campanha-Normal.gba
python3 Aqui/provas-ia2-gen1-4/creation-porygon/conferir.py /tmp/porygon-mgba.so Campanha-Hard.gba
```
