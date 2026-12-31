# Apoio à IA A · 73 mapas no par Gen 1–4

[Percursos e posições](percursos.tsv) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Galeria](../../docs/design/apoio-a-percursos-385/README.md) · [Coordenação no #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8253640117)

**Os 73 mapas tiveram o percurso local confirmado em ambas as edições.** Cada edição inclui 57 sequências no mGBA, 57 gravações finais de 128 KiB e 242 capturas. Não houve travamento reproduzido. Os arquivos jogáveis e o projeto Porymap permanecem iguais.

O [levantamento do #388](../mapas-385/README.md) registrou 528 mapas percorridos no par atual, 131 sustentados por provas anteriores, sete saídas de partidas antigas e cinco registros técnicos. Este complemento retira da fila de repetição 27 IDs de `pendente_de_percurso` e 46 de `sem_par_reciproco`. A matriz original fica preservada.

### Conferência com a entrega das casas

Cruzei os IDs do [PR #392 em `4151b10d`](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4151b10d29bee1e898bdad457995097f43776b85/Aqui/casas-385/README.md) com a matriz e este lote. Os três testes das casas passaram em cópia separada. As três listas de percursos são disjuntas. O #392 entrou na base `3595a86` e as três listas foram conferidas de novo nessa base.

| Evidência por edição | IDs |
|---|---:|
| Portas e percursos dirigidos do #388 | 528 |
| Apoio desta entrega | 73 |
| Salas e quartos das 29 casas do #392 | 58 |
| **Mapas com percurso local** | **659** |
| Saídas de partidas antigas | 7 |
| Registros técnicos fora do percurso | 5 |
| **Total da matriz** | **671** |

## O que o percurso comprova

A coluna `IDs_385` identifica os mapas da fila, uma vez por ID. Em `capturas_em_ordem`, cada posição usa `grupo.número@x,y`. A coluna `flash` é o ponto gravado pelo jogo. O Continue pode levar a um local diferente, como ocorre nas Ligas.

| Situação | Verificação |
|---|---|
| Divisas, portas e escadas | Aproximação, entrada, SAVE, reinício, Continue e volta pelos botões. Confere o controle no destino e o estado do Surf. A travessia da Rota 118 começa no próprio mapa e salva na 119. |
| Dewford | A costa da Rota 106 liga (79,8) a (0,0) da ilha 76.58. O percurso antigo usava (79,9). A linha atual funciona nos dois sentidos com Surf. |
| Torre de Lavender e navios | O passo até o patamar e o comando na direção da escada são distintos. Na S.S. Anne, os encontros nas cabines foram resolvidos antes de salvar. O teste do depósito confirmou o bloqueio, obteve a chave na sala do capitão e voltou à porta. |
| Trick House e Galactic | O pergaminho abre as salas 1, 3 e 4 com o estágio correspondente preparado. A Galactic parte de uma partida com a missão concluída e usa o transporte para o salão. |
| Dotted Hole e Lost Cave | Em Dotted Hole, circuito de 35.115 até 35.120 com Continue no quarto subsolo e retorno ao início. Em Lost Cave, os 35 trechos em `detalhes.trechos` cobrem as salas 36.12 a 36.26 e o retorno por evento a Resort Gorgeous. O SAVE é no destino do evento. |
| Shoal Cave | Dois fusos separados por seis horas exercitam as marés. A maré alta usa as plantas 168 e 169 dos IDs 24.50 e 24.51, mantendo os números de sala 24.46 e 24.47. Conferidos o acesso pela Rota 125 e a porta interna em trechos distintos, com oito blocos por planta antes e depois do Continue. |
| PWT, Palácio, Tenda e concursos | Viagem com o atendente, inscrição e cancelamento do PWT, desistência no Palácio e na Tenda de Verdanturf, cinco categorias de concurso até o retorno. A equipe do PWT e do Palácio voltou intacta. O Palácio ainda abre um diálogo após o Continue. O teste encerra a fala e anda uma casa. |
| Ligas de Kanto e Hoenn | Batalha final, vitória, cerimônia e gravação automática. Após reiniciar, o Continue devolveu o controle em Pallet (38.1) e Littleroot (1.1), respectivamente. |
| Caminhão | NEW GAME sem bateria de entrada, saída do caminhão, quarto de Pallet e gravação em duas gerações da Flash. A sequência reutiliza somente os comandos iniciais do arquivo de abertura. |

O mGBA executou os quadros sem espera em tempo real. O texto estava em FAST nas gravações. As aproximações, variáveis de estágio e equipes de teste foram preparadas em cópias descartáveis. Alguns roteiros usam a mesma bateria de partida nas duas ROMs. As batalhas dirigidas usam atributos reforçados e os circuitos suspendem encontros aleatórios. As portas, as escolhas, os deslocamentos entre os pontos de prova e as gravações usam os eventos do jogo. Esta verificação local não mede dificuldade, campanha contínua, todos os caminhos de cada mapa ou duração de sessões longas.

## Verificar as provas

Cada pasta de caso contém `resultado.json`, capturas originais e uma bateria. O JSON registra a ROM, a origem da partida ou dos comandos, os estados, os botões registrados e os detalhes do evento. Os comandos de preparação e de reinício também dependem do [roteiro](provar.py). Os arquivos de teste são descartáveis. Preserve seu save pessoal.

| Edição | SHA-256 da ROM do #387 | SHA-256 do ZIP de provas |
|---|---|---|
| [Normal](../../roms/Pokemon-Journey-Gen1-4-Normal.gba) | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` | `170276c513233018e0b0d2b77af1abbb4940a473faa891c1e8f0c9483290828d` |
| [Hard](../../roms/Pokemon-Journey-Gen1-4-Hard.gba) | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` | `6a311e4705d8ca4fd13100d3545b3f12a28ba6d90e1d81ce14786826090b9664` |

A [regressão](../../tools/hoenn/test_gen1_4_percursos_385.py) confere cobertura, sequências, origem, posição, duas gerações de 15 setores, somas de verificação, equipe, insígnias, protagonista e texto. Um controle negativo troca o destino esperado e outro danifica um setor em memória.

```sh
python3 tools/hoenn/test_gen1_4_percursos_385.py -v
python3 Aqui/mapas-385/test_consolidar.py -v
python3 tools/hoenn/gen1_4_stability.py
python3 tools/porymap/migrar.py conferir
```

Para repetir em Linux, use o par indicado, Python com Pillow, compilador C e a biblioteca de desenvolvimento do mGBA 0.10.5. O relógio pode trocar a ordem das marés. A distinção é feita pelo campo `alta`, pelo número da planta e pelos blocos carregados. O segundo fuso é o controle complementar e não duplica IDs na tabela.

```sh
set -e
d=Aqui/apoio-a-percursos-385
out=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for ed in Normal Hard
do
    python3 "$d/provar.py" "$out/campo.so" "$out" "$ed"
done
python3 "$d/empacotar.py" "$out" "$out/provas"
```

Para repetir só uma parte, acrescente os nomes da primeira coluna após a edição, por exemplo `torre3 dewford`. O empacotamento requer o lote completo. Não publique uma repetição parcial como substituta dos arquivos anteriores.
