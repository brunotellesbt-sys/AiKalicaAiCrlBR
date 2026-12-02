# Correção dos recifes nas câmeras do Atlas

Os cinco recifes que mudavam de desenho no PR #136 passaram a aparecer com os mesmos pixels nos dois lados da divisa, nas oito fases de animação observadas. O resultado se repetiu na volta após salvar e reabrir o jogo, tanto na Gen 1–4 Normal quanto na Hard. A comparação usa como referência as duas ROMs com a camada de habitats da Pokédex do PR #137. [Patches, código e hashes das quatro ROMs comparadas](../../../../mods/hoenn/coastal-camera/README.md)

| Trecho observado | Canto no mapa de destino (x, y) | Fases RGB em comum antes → depois, por edição |
| --- | --- | --- |
| JourneyAtlasCoast02 → JourneyAtlasSea160 | 2, 0 | 0 → 8 |
| JourneyAtlasCoast03 → JourneyAtlasSea461 | 6, 0 | 0 → 8 |
| JourneyAtlasCoast21 → JourneyAtlasSea474 | 9, 0 | 0 → 8 |
| Route12_Frlg → JourneyAtlasCoast23 | 2, 4 | 0 → 8 |
| JourneyAtlasCoast25 → JourneyAtlasSea081 | 2, 0 | 0 → 8 |

![Cinco recifes vistos de cada lado antes e depois da correção na Normal](antes-depois-Normal.png)

Cada linha mostra o mesmo trecho de 32 × 32 pixels. As colunas A e B acompanham o terreno quando o jogador cruza a divisa. A fase da água escolhida no lado B serve de referência para as colunas depois da correção. [Comparação na Hard](antes-depois-Hard.png) · [40 capturas originais de 240 × 160 pixels](telas.zip) · [Coordenadas dos recortes e hashes](telas.json)

## Percursos e colisões

Em cada edição, percorremos as 34 entradas do Atlas antes e depois do patch. Cada percurso incluiu duas divisas, SAVE pelo menu na rota externa, Continue em um novo processo e retorno à origem pelos controles. A cada parada comparamos o mesmo pedaço de terreno em 27 amostras espaçadas por sete quadros. O recorte mede 32 × 32 pixels ou, nas saídas de uma única coluna, 16 × 16.

| Resultado nos recortes das 68 divisas | Normal antes | Normal depois | Hard antes | Hard depois |
| --- | ---: | ---: | ---: | ---: |
| RGB idêntico nas oito fases | 59 | 64 | 59 | 64 |
| Desenho idêntico nas oito fases, com diferença de cor | 4 | 4 | 4 | 4 |
| Mudança de desenho | 5 | 0 | 5 | 0 |

As quatro diferenças de cor ocorrem nas entradas e saídas de Birth Island Harbor e Navel Rock Harbor. Elas aparecem entre a ida e a sessão reaberta. A causa continua em investigação. Para distinguir desenho e cor, atribuímos a cada cor seu índice de primeira aparição no recorte e comparamos o padrão resultante. [Resultados por edição, divisa e coordenada](divisas.tsv)

Comparamos também o SHA-256 da grade de blocos carregada em RAM, incluindo a faixa dos vizinhos. As grades coincidiram nos 544 pares de paradas antes e depois do patch. Em um ensaio separado nas duas ROMs corrigidas, seguramos a direção contra cada um dos 34 recifes por 60 quadros. Lemos a posição a cada quatro quadros. Em todos os 68 casos, o jogador ficou na casa de origem, entrou na casa de água ao lado pelos controles e voltou. [Registros dos percursos, SAVE e grades](travessias.json.gz) · [Posições e terrenos dos ensaios de colisão](colisoes.json.gz)

Usamos RetroArch 1.20.0, núcleo mGBA 0.10.5, fast-forward nativo sem limite e texto em FAST. Os percursos começam em cópias de save preparadas com Surf, 250 passos de Repel e nível de campo 100 para o primeiro Pokémon. A travessia, o SAVE e a volta usam os controles do jogo. O acesso desde o início da campanha fica fora desta medição.

## Tempo com fast-forward

Cronometramos 556 quadros na divisa Coast03/Sea461, com ida, espera sobre a água e volta. Cada edição iniciou as duas medições com a mesma bateria e texto em FAST. A ordem foi 1× e 4× na Normal e 4× e 1× na Hard. Nas duas edições, o tempo caiu de **9,31 s para 2,33 s**, aproximadamente 75% de redução nesse trecho. O jogador terminou na casa (4, 7) de Coast03 nas quatro medições. [Tempos, quadros e hashes dos saves de partida](velocidade.json)

## Conferência

Instale Pillow e execute, a partir da raiz do repositório, o comando abaixo. Ele recompõe o resultado RGB e o resultado de desenho a partir dos PNGs das fases, verifica as telas publicadas, compara os registros das grades e confere os 68 ensaios de colisão. [Recortes originais identificados pelo SHA-256 dos pixels](recortes.zip)

```sh
python Aqui/provas-gen1-4/ia3/correcao-cameras/verificar.py
```
