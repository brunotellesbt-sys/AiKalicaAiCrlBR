# Rota 114 · Conferência do #264 e preservação do ensaio da IA 3

**Registro histórico do [#264](../../../../provas-ia2-gen1-4/foz/README.md).** O [Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50031929563) publicou o commit `88d713d1`. Os [arquivos públicos](pages-264.json) coincidiram byte a byte com Normal `cf732c4d`, Hard `73610dd5` e o Atlas Gen 1–4. O #265 preserva a ligação e aplica a [correção da câmera](../divisas/README.md) depois desses arquivos. Para sair da água abaixo da cachoeira, desça uma casa na extremidade oeste, vire à esquerda e contorne as pedras até o canal.

## O que foi conferido no par publicado

As duas soluções partiram do cartão de insígnias do #263. As duas usam o número 96.7, o endereço do Continue em `0x4F3900` e parte da mesma região de memória. A versão publicada tem 96.7 de 63 × 32, o canal 96.8 e a saída em 92.69. A alternativa da IA 3 tem 96.7 de 22 × 31 e sai em 92.74. Combinar as duas invalidaria a posição de quem salvou na foz. Não carregar baterias experimentais do ZIP em uma ROM de download.

O [teste de retorno](../../../../../tools/hoenn/test_foz_114.py) só aceita passos de Surf com volta pela direção oposta. Na base #263 o rio fica isolado. No par publicado, desde (0,16) da Rota 114, o menor caminho leva **136 passos até (5,35) da Rota 115** e **422 até (9,18) de Cinnabar**. O teste lê as grades, sem abrir áreas concluídas no emulador. A tabela mostra as distâncias desde cada saída, proibindo voltar ao canal para usar outra passagem.

| Saída em 92.69 | Até a Rota 115 | Até Cinnabar |
| --- | ---: | ---: |
| (2,0) | 15 | 299 |
| (3,0) | 14 | 300 |
| (4,0) | 13 | 301 |
| (5,0) | 12 | 302 |

O teste também recusa instalar uma solução sobre a outra, aplicar a reversão trocada ou aceitar uma sala cujo cabeçalho aponte para a grade errada. As provas de controle, salvamento e pesca válidas para a entrega estão no [registro da IA 2](../../../../provas-ia2-gen1-4/foz/README.md).

## Ensaio arquivado da IA 3

Os quadros, baterias e números abaixo correspondem exclusivamente ao [ensaio original](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/880df7e12f8b53c6ba360a9b8adc4610b4482015), Normal `78333025` e Hard `a537fb50`. O [protótipo](prototipo/README.md) está isolado da cadeia de montagem e do player.

| Margem do rio | Entrada da foz | Saída sul |
| --- | --- | --- |
| ![Rio na Normal](rio.png) | ![Depois da divisa na Normal](foz.png) | ![Entre recifes na Hard](saida.png) |

## Por que o traçado mudou

O [piloto da IA 2](../../../../provas-ia2-gen1-4/piloto-rio-114/FAIXA.md) prolongava Sea211. Em 162 de 192 casas o GPS saía do azul. No [primeiro ensaio da IA 3](../piloto/README.md), nenhuma das 362 casas de água coincidia com a rota desenhada. As duas propostas ficam arquivadas.

A nova curva alcança a água já desenhada em (14–16,77). São **159 casas de Surf conectadas**, todas sobre o azul nas duas escalas. Os 533 retângulos antigos e a arte do Atlas estão intactos. O marcador de 96.7 usa uma coluna de Atlas a cada oito casas e fica na mesma linha. O teste compara as quatro passagens possíveis com a posição calculada pela tabela do vizinho, inclusive as três colunas da saída sul.

Na Rota 114 a boca vira para sul na linha 18. As colunas 0 e 1 marcam (16,77) e a 2 marca (17,77), no símbolo terrestre da própria rota. Essa casa anterior do rio mantém a coluna do trecho de cima para evitar que o ponto ande na diagonal. O total de 159 cobre exclusivamente a água do mapa novo.

| Atlas 1× | Atlas 2× |
| --- | --- |
| ![Posição 15,77 em escala simples](gps-11-atlas-1x.png) | ![Mesma posição ampliada](gps-11-atlas-2x.png) |

## O que foi executado

- Cada edição partiu de quatro baterias. Duas vêm do #253, com zero insígnias e Squirtle de nível 5 com e sem Waterfall. As outras duas vêm do #254, com 24 insígnias. A viagem começa e termina em 0.29 (0,16). O controle só passa pela boca editada do rio, por 96.7 e pela primeira casa da nova ligação em 92.74 (24,0).
- Foram oito viagens completas, 512 passos, 32 mudanças de mapa e 48 salvamentos pelo menu com reinício e Continue. A cada etapa a bateria anterior precisa sobreviver no outro slot. O teste valida os setores, a sequência, as coordenadas, o Surf, os comandos e os pixels do marcador. Há 416 capturas do Atlas nas viagens completas.
- Em cada divisa, a câmera acompanha a mesma textura em seis quadros. O teste exige deslocamento progressivo de 16 pixels. Em sete posições por viagem foram registradas oito amostras da água. A troca de banco e a altura são conferidas no percurso pelas leituras de layout, grade e movimento.
- A Normal teve um [encontro com Chinchou](chinchou.png) no trecho iniciado no passo 12, sem Waterfall. Essa tentativa foi interrompida na batalha e preservada. O percurso recomeçou da mesma bateria. A prova não cobre o resultado da luta nem todas as espécies, varas e indicações da Pokédex.
- O número de passos até os pontos de referência em Cinnabar (317) e na Rota 115 (51), a partir de (1,18), foi obtido só pelo grafo de Surf recíproco das ROMs. As áreas prontas ficaram fora do percurso no emulador. A entrada sul foi atravessada pelo centro. As duas casas laterais foram conferidas pelos dados da ROM.

## Panoramas da área nova

O panorama usa posicionamento assistido para reunir a área inteira. As viagens de controle e salvamento foram feitas em sessões independentes.

| [Normal](Normal.png) | [Hard](Hard.png) |
| --- | --- |
| ![Foz na Normal](Normal.png) | ![Foz na Hard](Hard.png) |

## Como conferir os dois conjuntos de provas

Na raiz do projeto, com Python, Pillow e um compilador C, executar o comando abaixo. Os testes recuperam a base comum em memória, reconstituem o ensaio e conferem os registros dos dois pares. Não escrevem em `roms/` nem iniciam viagens no emulador.

```sh
python3 -m unittest discover -s tools/hoenn -p 'test*foz*.py' -v
```

Em [campo.zip](campo.zip), a chave `files` de cada registro indica os anexos em `blobs/<sha256>`. Os scripts [campo.py](campo.py), [panorama_foz.py](panorama_foz.py) e [arquivar.py](arquivar.py) registram como as provas antigas foram obtidas. Os dois primeiros consultam apenas o manifesto do ensaio.
