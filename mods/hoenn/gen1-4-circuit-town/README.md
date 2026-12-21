# Circuit Town · B1

A partir da Rota 25, siga para leste até a vila. O terminal azul à esquerda da casa do Bill abre o PC de armazenamento. Fique em (45,5), olhe para cima e aperte A. A placa em (48,4) apresenta Circuit Town em inglês e conserva a mensagem de Sea Cottage na segunda página. O caminho de pedra acompanha o jardim e termina no cais.

[Imagens antes e depois](../../../docs/design/circuit-town/README.md) · [Grade](grade.tsv) · [Uso de memória](memoria.json) · [Hashes das ROMs e dos patches](manifest.json) · [Provas Normal](provas/Normal.zip) · [Provas Hard](provas/Hard.zip)

## Integração

O #338 definiu a divisão. A B2 assumiu o Atlas, os nomes de viagem e a transição de localização no #339. Esta camada parte das ROMs do #337 preservadas pelos dois avisos. O ID externo continua 37.44, J516, com 72 × 20 casas. A vila começa em x=43. A casa do Bill e o terminal do porto continuam em 62.0 e 76.48. A B1 preserva as duas portas, as tabelas de objetos e conexões, a orientação do barco, a água, a borda e a câmera.

O Porymap 6.3.1 recebe o banco preparado e uma luminária de referência que declara o último bloco válido. A API do editor faz as outras 57 mudanças. A montagem lê de volta cada palavra, exporta os dois jogos e compara os arquivos com o projeto. O ZIP final muda apenas J516 e três arquivos do banco secundário. A placa usa o mesmo evento e um novo ponteiro de texto, fora da grade.

## Espaço ocupado

| Recurso | Alteração |
|---|---|
| Gráficos em `0x1549000` | 18 quadrantes de 8 × 8 anteriormente vazios. Dados comprimidos de 3.778 para 4.063 bytes, com 33 bytes livres no bloco de 4 KiB. |
| Metatiles em `0x154A000` | 18 blocos novos, 288 bytes. Os 168 originais permanecem iguais. |
| Atributos em `0x154AC00` | Tabela reposicionada dentro da mesma reserva. Acréscimo de 72 bytes. |
| Placa em `0x154AF00` | 76 bytes com as duas páginas em inglês. |
| Memória de execução | Mesmo tamanho de grade, paletas, gráficos descomprimidos e lista de eventos. O PC usa o comportamento nativo 0x83. Nenhuma rotina por quadro, área de save ou alocação de RAM adicionada. |

O aumento líquido dos dados acima é de 721 bytes dentro das reservas de Cerulean. Cada arquivo GBA continua com 33.554.432 bytes. Os endereços usados pelo Atlas após a retirada das Secret Bases ficam intactos. A montagem recusa quadrantes usados por qualquer um dos seis mapas que compartilham o banco. Os cinco outros terrenos não mudaram.

## Reproduzir

Na raiz do repositório, use uma pasta nova para a saída. `BASE` deve conter as duas ROMs do #337 e seu SHA256SUMS. O comando do mGBA requer os cabeçalhos e a biblioteca de desenvolvimento do emulador.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
B1=mods/hoenn/gen1-4-circuit-town
python3 "$B1/montar.py" "$BASE" circuito
python3 tools/porymap/migrar.py conferir
python3 tools/porymap/revisar_tiles.py conferir 37.44 --area 39 0 71 19 \
  --roms circuito/roms --projeto circuito/Porymap/Journey-Gen1-4.zip \
  --saida revisao-circuito --exigir-limpo
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_circuit_town.py
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o circuito/mgba.so -lmgba
python3 "$B1/provar.py" circuito/mgba.so "$BASE" circuito/roms circuito/provas
```

A prova usa uma bateria de campanha como ponto de partida. O roteiro posiciona o jogador para os recortes e marca o treinador de (42,5) como vencido só na bateria de teste. As entradas, saídas, interações, a gravação pelo menu e o retorno pelo Continue usam os comandos do jogo. O teste de Surf começa na água e verifica o desembarque no deque. Não testa viagens a outros portos nem o Atlas da B2.
