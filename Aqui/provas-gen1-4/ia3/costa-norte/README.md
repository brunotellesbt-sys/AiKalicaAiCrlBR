# Cinnabar e a costa depois de Lavender Norte

**Registro histórico do #256.** O [#257](../../../../mods/hoenn/gen1-4-recuo/README.md) recuou o terminal. Os percursos desta página antecedem a orientação de trabalhar somente em locais editados. O [teste local da foz](../rota114/piloto/README.md) substitui a viagem longa para o trabalho atual da IA 3.

A IA 3 repetiu as viagens em 16/12/2026 sobre o [merge #256](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/commit/1d7b7f4706acf5b8beb29659a09ccdce6379845f). [Provas do mGBA](provas.zip) · [Verificador independente](../../../../tools/hoenn/test_cinnabar_route21.py) · [Teste do player público](pages-256.json)

| Edição Gen 1–4 | SHA-256 da ROM aberta no mGBA e baixada pelo player |
| --- | --- |
| Normal | `a8fa108fe83d1930b3fa9af034178fa59a6e4b4714f8df5a4f5f00746f9d023c` |
| Hard | `5ce7c5d74f7e3793af9300ab8093138503b5bc5cbdcc0a1933a7176bfc21f0bf` |

## O caminho pelo norte

De (19,49) da Rota 21, desci até o telhado do ginásio de Cinnabar. Testei as seis casas de x=17 a 22 pelo lado da água. O telhado bloqueou o passo para sul em todas. As cinco primeiras também permitiram atravessar para norte e voltar. Em x=22 o passo para norte ficou bloqueado. Em (21,49) da Rota 21 a célula `0x01E0` tem altura zero e manteve Surf ao reabrir o jogo. A exceção no leitor exige essa palavra e essa posição.

| Norte do ginásio | Borda da Rota 21 | Ao sul do porto |
| --- | --- | --- |
| ![Continue no canal](telhado-continue.png) | ![Continue em 21,49](borda-continue.png) | ![Continue no mar](sul-continue.png) |

Contornei a ilha pelo oeste, passei por baixo do cais e fui até o mar 91.82. Voltei pelo mesmo caminho até o ponto de partida. Foram **126 passos de Surf, 16 trocas de mapa e cinco salvamentos pelo menu por edição**. Para cada troca, o teste acompanha uma região fixa do cenário em seis capturas de 240 × 160. A busca precisa encontrar um único deslocamento, avançar na direção da travessia e terminar em 16 pixels. A área medida evita a caixa da chamada. A prova de rolagem cobre trechos do ginásio, da mansão e do cais. Outras animações e todas as bordas da ilha ainda exigem revisão própria.

| Em (8,15) por cima do cais | Em (8,15) por baixo do cais |
| --- | --- |
| ![A pé na altura 3](pe-apoio.png) | ![Surf na altura 1](cais-continue.png) |

A palavra é `0xF3F9` nos dois percursos. Recuperar o personagem só pela coordenada apagaria um dos modos válidos. O [panorama da ilha](cinnabar.png) veio de uma sessão assistida separada. Os trajetos começaram por Continue sobre cópias dos saves de teste. Os registros distinguem a preparação anterior dessas partidas dos comandos de jogo usados nesta rodada.

## Alcance dos registros

O ZIP reúne 120 baterias novas, 1.080 imagens e os registros das duas edições. Cada coluna de contagem abaixo soma Normal e Hard.

| Diretório | Saves gerados | Alcance |
| --- | ---: | --- |
| campo | 16 | Rota 21, Cinnabar e as seis baterias da IA 2 na Rota 114. Descida da cachoeira em x=11 e quatro bloqueios a oeste. |
| ports | 36 | Pousadas antigas de Pallet, Cinnabar e Lavender, terminais, circulação em dois níveis e retorno. |
| path e cross | 36 | Retomadas em Water Path, novo SAVE, reinício e percursos nos dois sentidos. |
| replay | 32 | 24 baterias do #253. A partida marítima repetiu 624 passos e 34 travessias por edição incluindo os dois zooms. |
| west | 0 | Controle negativo da ligação do rio nas quatro partidas sem insígnias. |
| maps | 0 | Nove panoramas por edição, separados dos trajetos. |

**Caso 10 em aberto no jogo distribuído.** A água de baixo da Rota 114 continua sem saída a oeste. Os percursos no mar começaram em outra partida. Os quatro testes do diretório west falharam como registrado em west.log. Conservar essa comparação ao testar o [experimento de ligação](../rota114/piloto/README.md).

As cinco edições abriram no Chromium local e no [Pages](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/). O teste registrou o arquivo carregado, a identidade e a exportação de estado de cada jogo. A campanha Gen 1–4 baixada coincidiu com os dois arquivos de roms/. O teste de navegador cobre a inicialização. As viagens foram executadas no mGBA nativo.

## Repetição

Na raiz do #256 com os scripts desta revisão, configure BRIDGE para a biblioteca mGBA e reserve um diretório novo. Mantenha a cópia original das partidas.

```bash
i=Aqui/provas-gen1-4/ia3
d=$(mktemp -d)
export PYTHONPATH="$PWD/tools/hoenn"
python3 "$i/costa-norte/campo.py" "$BRIDGE" roms "$d/campo"
python3 "$i/portos-234/portos.py" "$BRIDGE" "$d/ports" --pallet-248
python3 "$i/water-path/reabrir.py" "$BRIDGE" "$d/path" --margem-248
python3 "$i/candidata-248/cruzar.py" "$BRIDGE" roms "$d/path" "$d/cross"
python3 "$i/rota114/retomar.py" "$BRIDGE" roms mods/hoenn/gen1-4-lavender-norte/manifest.json "$d/replay" mods/hoenn/gen1-4-{costa-234,fallarbor}/manifest.json
python3 "$i/rota114/visao.py" "$BRIDGE" "$d/maps" 37.40 37.8 91.82 0.29 0.30 95.67 37.0 76.17 37.56
python3 -m unittest discover -s tools/hoenn -p test_cinnabar_route21.py -v
```

Rodar separadamente o controle abaixo. Na base #256 sai com código 1. A candidata precisa completar a viagem para superar esse controle. O empacotador exige um arquivo de destino novo.

```bash
python3 "$i/rota114/ligacao.py" "$BRIDGE" roms "$d/west" >"$d/west.log" 2>&1
cat "$d/west.log"
python3 "$i/costa-norte/arquivar.py" "$d" "$d/provas.zip"
```
