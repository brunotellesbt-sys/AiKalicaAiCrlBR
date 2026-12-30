# Capítulos lendários da Gen 1–4

[Onde começar e imagens](../../../docs/design/lendas/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Arquivos e SHA-256](manifest.json)

Aplique `gen1-4-lendas` depois de `gen1-4-mata-lago` (#361) nas duas edições. Os BPS de ida e volta conferem os hashes da entrada, do patch e da saída. Para jogar, use as [ROMs prontas](../../../roms/README.md).

## Progresso

| Variável | Capítulo | Valores gravados |
| --- | --- | --- |
| 0x4076 | Amália | 0x3101 memorial, 0x3102 corda solta, 0x3103 resgate |
| 0x4077 | Heatran | 0x3201 inscrição, 0x3202 pegadas, 0x3203 placa colocada |
| 0x4078 | Lia | 0x3300 + bits 1, 2, 4 das três bolsas, 0x3308 depoimento concluído |
| 0x4079 | Latias e Latios | 0x3401 desenhos alinhados. A entrega usa as marcas do Eon Ticket. |
| 0x407A | Laboratório | 0x3501 armadilha, 0x3502 resgate, 0x3503 visita à caverna, 0x3504 despedida |

As antigas variáveis de estado das Rotas 123 a 127 estavam livres. Só valores identificados com o capítulo valem como progresso. As falas e os encontros principais, o início da partida e as regras dos ginásios permanecem independentes. Em um save antigo aberto no próprio local, saia e entre de novo se precisar recarregar os personagens.

[capitulos.py](capitulos.py) define falas, condições e posições. Os 16 novos objetos usam 13 mapas. As coordenadas passam por `patch_events` e a exportação comum do Porymap. Os blocos, conexões, saídas e eventos anteriores ficam no lugar. A visita ao primeiro andar de Cerulean Cave chama a transição original após verificar o resgate.

[cenas.c](cenas.c) usa os nomes e gráficos da [matriz de protagonistas](../../../Aqui/roteiros-gen1-4/README.md#protagonista-e-três-rivais). As aparições usam identificadores locais 225 a 229 e terminam antes de liberar o controle. Na Treasure Beach (37.46), Amália fica em (15,20) e o faroleiro em (24,23). O marinheiro no porto da Ilha 1 só dá a direção da praia. O bote do resgate desaparece ao devolver o controle. A corrida e a defesa de Golem são cenas dirigidas com falas e sons. O encontro de captura em Magma Heart continua separado. Se Heatran já saiu, o montanhista reconta o que aconteceu.

A filha do cartógrafo está na areia em (64,17) na cidade de Lilycove (0.5). Pai e filha verificam a Liga de Hoenn e a notícia da mãe. A menina registra a solução dos desenhos na praia e o pai entrega o bilhete no porto (13.10). O Eon Ticket usa a permissão 0xBA9, a apresentação 0x1AE e o registro de distribuição de Oldale em 0x403F. A escolha de cor e as regras atuais dos encontros permanecem. A marinheira verifica o resgate antes de oferecer o Old Sea Map, com 0xBCC e 0x1B0. As duas entregas verificam bolsa e PC e permitem nova tentativa quando falta espaço. Mossdeep troca apenas o ponteiro de texto do cientista. O AuroraTicket continua no evento original.

## Reprodução

O intervalo de ROM [0x125C000, 0x1269000) pertence à tabela de falas de treinador desativada no #352. A montagem valida o espaço vazio na base e a proteção contra sobreposição das equipes. O código nativo começa em 0x125C000, os scripts em 0x125C400 e os vetores de objetos em 0x1264000.

Com o compilador ARM do projeto, as ROMs do #361 e seu SHA256SUMS em `$BASE`, escolha uma pasta nova em `$OUT`. A biblioteca `$MGBA` é a ponte de testes do projeto. Execute na raiz.

```sh
MOD=mods/hoenn/gen1-4-lendas
python3 "$MOD/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
  python3 "$MOD/provar.py" "$MGBA" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
python3 "$MOD/galeria.py" "$OUT/provas"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/gen1_4_stability.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_lendas.py'
```

## Alcance das provas

[provar.py](provar.py) parte da bateria A de Lilycove do #228. O roteiro posiciona a equipe diante de cada interação, controla chamadas alheias à cena, prepara espaço na bolsa e varia os protagonistas na cópia de teste. As escolhas, os dois saves pelo menu, o Continue, a entrega dos itens e as três travessias de barco usam o jogo. Entre as travessias o roteiro reposiciona a equipe em Lilycove.

As três ordens de visita por edição cobrem as seis permutações. O roteiro reinicia somente a variável de Lia entre ordens. A Normal visita a caverna antes de buscar o mapa e a Hard inverte as duas etapas. As provas registram o mapa e os gráficos das aparições e verificam a ausência de personagens temporários nas conversas dos dois portos. As conferências incluem a recusa inicial, repetição de uma pista, bolsa cheia, repetição de entregas e os nomes e gráficos dos três rivais com cada protagonista. O percurso começa em uma partida avançada e termina nos desembarques. A prova não percorre uma campanha nova, todas as combinações de capturas anteriores ou o interior das três ilhas.
