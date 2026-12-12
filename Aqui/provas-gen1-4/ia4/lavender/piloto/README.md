# Moon-Dream Cave ao norte de Lavender

O primeiro protótipo permitia entrar, mas a rocha acabava em dois quadrados sobre o mar. Faltava a praia nos cantos noroeste e nordeste. A revisão usa as 81 partes da montanha do mapa 92.36 e as faces externas com fundo de areia do banco costeiro. O contorno tem 161 casas de areia conectadas. Há pelo menos duas casas de terra entre cada parte da montanha e o mar, inclusive nas diagonais.

| Protótipo descartado | Normal | Hard |
| --- | --- | --- |
| ![Laterais cortadas](prototipo-descartado.png) | ![Frente na Normal](Normal/frente.png) | ![Frente na Hard](Hard/frente.png) |
| Canto noroeste | ![Noroeste na Normal](Normal/noroeste.png) | ![Noroeste na Hard](Hard/noroeste.png) |
| Canto nordeste | ![Nordeste na Normal](Normal/nordeste.png) | ![Nordeste na Hard](Hard/nordeste.png) |
| Parte de trás | ![Norte na Normal](Normal/norte.png) | ![Norte na Hard](Hard/norte.png) |

[Panorama da ilha na Normal](Normal/panorama.png) · [Panorama da ilha na Hard](Hard/panorama.png) · [Mapa completo na Normal](Normal/mapa.png) · [Mapa completo na Hard](Hard/mapa.png)

As telas individuais são capturas do mGBA. Os panoramas juntam vistas nativas na mesma fase da maré. A posição do jogador em cada recorte recebe a imagem da mesma casa vista de outro ponto. As duas imagens de defeitos são de protótipos intermediários, anteriores às composições abaixo.

## O que o teste cobre

- O programa lê o terreno já montado e verifica os cantos da montanha, o contorno e o acesso às 161 casas. Quatro controles negativos simulam uma peça errada e uma falha de areia em cada canto superior. O teste deve recusar os quatro casos.
- O jogador usa Surf em Lavender Port, passa a oeste da nadadora e cruza o canal pela curva do #199. São 56 passos entre a divisa e a última linha de água, mais o desembarque. O jogo salva e reabre no mar, em terra e durante uma volta de 46 passos pela areia. As duas retomadas do circuito ficam nos cantos noroeste e nordeste.
- O jogador entra pela praia, salva no vestíbulo e captura Cresselia e Darkrai. A outra ordem começa no mesmo save do vestíbulo. Após cada captura o jogo salva, reabre e confere a ausência do ator e o progresso da outra sala. A saída leva à areia. Nas duas ordens o jogador volta com Surf até pisar no mesmo ponto do porto.
- A outra partida começa diante da antiga Moon-Dream Cave, em 92.36. A porta abre a Gratitude Grotto. O jogador captura Shaymin, salva, retoma e sai para essa ilha. O teste abre a Pokédex pelo menu e confere AREA das três espécies. A bateria com sete insígnias de Hoenn e oito de Kanto recebe a mensagem de bloqueio nos três encontros.
- As seis baterias antigas com capturas, três por edição, conservam posição, captura e saída após duas retomadas. O código compara os 2.352 blocos dos quatro interiores com a campanha, incluindo colisão, altura, comportamento e camada de desenho.
- Em Cerulean Cave 1F, a bateria do #200 conserva na memória a antiga escada de Shaymin em (5, 6). O ajuste de Continue troca somente essa casa se ela ainda contiver a escada. Outra escada em (1, 7) usa a mesma peça. O teste compara as 920 casas, pisa na posição liberada, salva de novo e percorre as escadas para o subsolo e para o segundo andar. A partida da torre de Lavender também sai do patamar, chega à rua, salva e entra novamente.

| Provas | Normal | Hard |
| --- | --- | --- |
| Trajeto | [Porto](Normal/porto.png) · [Curva](Normal/curva.png) · [Saída da caverna](Normal/saida.png) · [Volta](Normal/volta.png) | [Porto](Hard/porto.png) · [Curva](Hard/curva.png) · [Saída da caverna](Hard/saida.png) · [Volta](Hard/volta.png) |
| Entrada e jardim | [Moon-Dream](Normal/vestibulo.png) · [Gratitude](Normal/jardim.png) | [Moon-Dream](Hard/vestibulo.png) · [Gratitude](Hard/jardim.png) |
| AREA | [Cresselia](Normal/488-area.png) · [Darkrai](Normal/491-area.png) · [Shaymin](Normal/492-area.png) | [Cresselia](Hard/488-area.png) · [Darkrai](Hard/491-area.png) · [Shaymin](Hard/492-area.png) |
| Cerulean | [Antes](Normal/cerulean-antes.png) · [Depois](Normal/cerulean-depois.png) · [Escada preservada](Normal/cerulean-volta.png) | [Antes](Hard/cerulean-antes.png) · [Depois](Hard/cerulean-depois.png) · [Escada preservada](Hard/cerulean-volta.png) |
| Resultados | [Partidas e hashes](Normal/resultado.json) · [Câmeras](Normal/cameras.json) | [Partidas e hashes](Hard/resultado.json) · [Câmeras](Hard/cameras.json) |

## Divisa marítima

A primeira travessia também revelou [recifes extras nas diagonais](recifes-descartado.png). O piloto usa uma cena temporária ausente da tabela de desenho do Atlas. Na câmera da praia, o jogo repetia o fundo de recifes ao lado das oito colunas de Sea000. A rotina [diagonal.s](diagonal.s) desenha a água somente nessas duas faixas indefinidas. O restante segue o renderizador da campanha. A grade, as colisões e as bordas físicas ficam intactas.

O teste de câmera passa de sul para norte e volta. Compara o endereço do layout ativo com o declarado, as mesmas 120 posições da grade e, em oito fases da água, os gráficos de recife na VRAM, as paletas e os pixels de duas faixas de 128 pixels de altura fora dos personagens. O teste de saves antigos cruza nos dois sentidos em cada uma das seis colunas navegáveis, depois de salvar na borda norte de Sea000 no #200.

[Antes de cruzar](Normal/camera-sul.png) · [Após cruzar](Normal/camera-norte.png) · [Retorno](Normal/camera-retorno.png)

## Integração com as IAs 3, 5 e 1

A prova é privada. A campanha do #200 recebe o BPS de AREA do #202 da mesma edição, validado pelo manifesto. Os testes usam uma cena temporária 99.1. A montagem reserva espaço na cópia em memória e grava a ROM em diretório temporário. Não há alteração no player, nas ROMs públicas nem nos arquivos da IA 3.

- A ilha maior usa 53 × 56 casas a partir de (761, 241). A porta local é (34, 19). A mudança de origem conserva as posições globais do #199, a porta (795, 260), o retorno (795, 261), a areia (795, 263) e a água (795, 264). O encaixe sul usa as colunas 8 a 13 da linha 55.
- [costa_teste.py](costa_teste.py) contém a montagem da praia e a ligação provisória. A IA 3 pode aproveitar o desenho de `island` na cena definitiva. É preciso registrar o trecho nas tabelas do Atlas, conferir os dois zooms e repetir a prova da divisa com o renderizador definitivo. O contorno temporário de câmera deve sair quando o Atlas reconhecer o novo mapa.
- [cavernas.py](cavernas.py) recebe o mapa, o índice e as coordenadas da porta de chegada. A função `relocate` exige que a praia já leve ao vestíbulo 83.5. Ela ajusta as saídas, a escada antiga, os nomes e somente os três registros de AREA do piloto. Os dois encontros lunares apontam para (99, 32) e Shaymin para (182, 72). A IA 5 pode repetir a auditoria completa de AREA depois de fixar o mapa.
- A IA 1 ainda precisa compor e validar as versões definitivas. A prova não cobre viagem rápida, fuga por item, o encontro de Mewtwo, variantes de nocaute ou a campanha completa.

## Segunda rodada sobre a candidata de Surf v12

A [revisão 6cfb589 do #205](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/205) já contém a paginação do #202. O programa reconhece os dois hashes de entrada e aplica o piloto diretamente. Os resultados desta rodada ficam separados. A bateria da divisa e a de Cerulean são gravadas na v12 antes da modificação. As baterias das três salas continuam sendo as antigas, anteriores a Lavender.

| Edição | SHA-256 da cópia de teste | Provas |
| --- | --- | --- |
| Normal | `a7dee81d161c47657813290c22ddb461da2fc009029e98d457502f2294ed125b` | [Partidas](v12/Normal/resultado.json) · [Câmeras](v12/Normal/cameras.json) · [Ilha](v12/Normal/panorama.png) |
| Hard | `1da32e670297969d7286dedb6ec7743a8604b051ef601a588d4152e672fab75b` | [Partidas](v12/Hard/resultado.json) · [Câmeras](v12/Hard/cameras.json) · [Ilha](v12/Hard/panorama.png) |

As duas edições repetiram o circuito, as seis travessias de saves antigos por edição, a conferência das oito fases da água, os encontros, os bloqueios, os marcadores e os testes de Continue. A mudança de luz entre as rodadas altera as cores das capturas externas. O contorno permanece igual.

## Repetição

Use o checkout completo, Python 3.11 ou superior sem otimização, Pillow, binutils ARM 2.40, compilador C e libmgba-dev 0.10.5. A execução sem limite de quadros usa cópias descartáveis. O programa prepara posições iniciais e fornece uma Master Ball por captura na cópia de teste. A travessia, o circuito a pé, a entrada, as batalhas, as saídas e a abertura do menu usam os comandos do jogo. Os panoramas e os ensaios isolados de portas, de bloqueios e de divisa posicionam o personagem diretamente.

```sh
set -eu
p=Aqui/provas-gen1-4/ia4/lavender/piloto
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/ia4-bridge.so
for ed in Normal Hard; do
    python "$p/teste.py" "$ed" "$CAMPANHA200/$ed.gba" /tmp/ia4-bridge.so /tmp/provas-lunares
    python "$p/cameras.py" "$ed" "$CAMPANHA200/$ed.gba" /tmp/ia4-bridge.so /tmp/provas-lunares
done
```

Para repetir a segunda rodada, substitua o arquivo de entrada pela ROM já montada do #205 e use um diretório de saída separado. Os dois programas verificam a identidade da ROM.
