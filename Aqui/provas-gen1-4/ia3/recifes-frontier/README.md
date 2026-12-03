# Recifes e portos na candidata com Phione, Frontier e Pokédex

Comparamos as ROMs Normal e Hard do PR #143 com as mesmas edições após aplicar as correções de câmera e de luz dos portos. Cada travessia foi feita nos dois sentidos, com SAVE na rota externa e Continue em um novo processo do emulador. [Patches e hashes de cada edição](../../../../mods/hoenn/coastal-frontier/README.md)

| Divisas observadas por edição | Antes | Depois |
| --- | --- | --- |
| 68 divisas das 34 entradas de madrugada | 59 com RGB idêntico, 4 com mudança de cor e 5 com mudança de desenho | 68 com RGB idêntico |
| 14 divisas das sete entradas revisitadas ao meio-dia | 9 com RGB idêntico e 5 com mudança de desenho | 14 com RGB idêntico |

“RGB idêntico” corresponde às oito fases do recorte na aproximação, após atravessar e no retorno. A comparação de desenho permite renomear as cores de um para um e compara a disposição dos pixels.

![Nove divisas comparadas antes e depois do patch na edição Normal](Normal.png)

Coast02, Coast03, Coast21, Coast23 e Coast25 mostram o recife observado em duas câmeras durante a ida. Para cada uma das duas divisas de Coast01 e Coast11, as colunas A e B mostram a mesma casa na ida e no retorno depois de reabrir o jogo. As colunas “Depois” usam uma fase da água que coincide nas duas observações. [Comparação na Hard](Hard.png) · [Tabela com os mapas e as coordenadas dos recortes](divisas.tsv)

## Percursos no emulador

- Rodamos a Gen 1–4 Normal e a Hard no RetroArch 1.20.0 com núcleo mGBA 0.10.5, fast-forward nativo e texto em FAST. Usamos cópias de bateria com Surf no início da rota, 250 passos de Repel e o primeiro Pokémon no nível de campo 100. O relógio local foi calibrado por edição e período. Os horários registrados em cada parada vêm da RAM do jogo.
- Em cada uma das oito paradas por rota, coletamos 27 amostras separadas por sete quadros. O recorte acompanha a mesma área de 32 × 32 pixels ou de 16 × 16 nas saídas de uma coluna. A grade de blocos carregada em RAM, a posição, o tipo de mapa e o clima coincidiram nos 656 pares de paradas comparados antes e depois. Nas outras 27 entradas de madrugada, os recortes mantiveram também os conjuntos de pixels da base.
- Testamos a colisão dos 34 recifes separadamente em cada ROM final. Segurar a direção contra o recife por 60 quadros manteve o jogador na casa inicial nas 15 leituras. O jogador navegou para a água adjacente e voltou à origem em todos os 68 testes. [Colisões, terreno e coordenadas](colisoes.json.gz)

## Tempo de travessia com fast-forward

Cronometramos a ida e a volta na divisa Coast03/Sea461 das candidatas finais. Com texto em FAST, foram 556 quadros e retorno à mesma casa em todas as medições. Na Normal, o fast-forward 4× reduziu o tempo de 9,31 s para 2,33 s. Na Hard, reduziu de 9,31 s para 2,35 s. A ordem das velocidades foi invertida na Hard. [Tempos e hashes dos saves iniciais](velocidade.json)

## Saves de chegada à Frontier

Em cada edição abrimos dois saves originais do PR #143, um da viagem com 18 insígnias e outro do serviço regular. Na ROM de origem e na candidata, os quatro saves permitiram gravar novamente e reabrir na casa (20, 71) de Battle Frontier Outside West. Os contadores passaram de 33 para 34 e de 37 para 38, respectivamente.

Na Hard, o quinto Pokémon da equipe do serviço regular apresentou a mesma atualização de Pokérus na ROM de origem e na candidata. O valor decifrado passou de `0x23` para `0x22`, com atualização do checksum. Os demais bytes da equipe coincidiram com os do save inicial. O teste cobre a retomada no cais. A saída para a praça e o PWT tem uma correção própria da IA 2 no PR #145. [Oito ensaios, hashes e alterações no save](frontier.json)

## Conferência

O arquivo de telas inclui 72 capturas originais das divisas e 16 do cais da Frontier, antes e depois do Continue. O índice vincula cada tela de divisa à parada, ao quadro, ao recorte e ao hash RGB. [Telas de 240 × 160 pixels](telas.zip) · [Índice das capturas](indice-telas.json.gz) · [Recortes individuais](recortes.zip) · [Registros dos 164 percursos](percursos.json.gz)

O verificador usa Python e Pillow. Execute a partir da raiz do repositório.

```sh
python Aqui/provas-gen1-4/ia3/recifes-frontier/verificar.py
```
