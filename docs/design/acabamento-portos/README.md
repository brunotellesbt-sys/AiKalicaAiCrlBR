# Portos de Kanto, Hoenn e Sevii

> **Histórico do #317.** A [restauração de Six Island e Water Path](../water-path-original/README.md) retirou a extensão do cais, o canal e a ponte descritos abaixo. O traço do Big Map permanece.

Capturas do mGBA na Normal, com [registros nas duas edições](../../../Aqui/ia6-kanto/acabamento-portos/README.md). A [montagem](../../../mods/hoenn/gen1-4-acabamento-portos/README.md) parte do #318.

## O rival aparece por conta própria

Na primeira linha, o antigo convite de One Island fica à esquerda. À direita, o jogador fala diretamente com May. A segunda linha mostra o mesmo cais antes de 14 insígnias e depois de recusar a batalha e usar Continue. A terceira traz as orientações do ginásio. A última mostra o retorno após a derrota e o ginásio aberto após a vitória.

![Convite antigo, rival por marco, instruções e revanche](rival.png)

| Insígnias | Destino em WORLD PORTS | Onde falar com o rival |
| --- | --- | --- |
| 6 | Vermilion | Lado oeste da saída do píer |
| 10 | Slateport | Saída do terminal para a cidade |
| 14 | One Island | Ponta da passarela de Treasure Beach |
| 17 | Lavender Port | Estaleiro da Rota 12, junto à entrada do terminal |

Só fica disponível o primeiro duelo pendente cujo marco já foi atingido. As vitórias de partidas antigas continuam valendo, mesmo que tenham sido em outra ordem. A balsa serve para viajar. A recusa e a derrota mantêm o encontro no mesmo local.

## Seven Island

À esquerda, a versão anterior. À direita, a treinadora em terra, o patamar completo, a faixa de água abaixo do barco sem sobreposição de pedra e o recife fechado a leste. Os barcos ficaram nas posições originais.

![Antes e depois da entrada de Sevault Canyon](seven.png)

## Lateral direita das casas de barco

De cima para baixo, Seven Island, Cinnabar, Six Island e Celadon. O detalhe verde aparecia onde a parede deixava o fundo visível. A nova coluna à direita acompanha a água ou a areia da lateral.

![Detalhes ampliados antes e depois](paredes.png)

## Novo trecho navegável de Six Island

Na primeira linha, a saída antes e depois. A partir da água à direita do cais, desça, contorne a ponta da ilha para leste, passe sob a ponte de pedra em Water Path e siga ao norte até a saída leste da Rota 72. As demais linhas mostram a passagem marítima, a travessia a pé no nível superior, a chegada à rota e o desembarque de volta no cais.

![Do cais à Rota 72 e de volta](six.png)

## Mapas completos

As imagens abaixo mostram a composição das grades com os eventos posicionados. Para conferir movimento, visibilidade durante a partida e sobreposição do jogador, use as capturas acima.

| Área | Base | Revisão |
| --- | --- | --- |
| Seven Island, cidade | [37.17](antes-37.17.png) | [37.17](depois-37.17.png) |
| Seven Island, entrada do cânion | [37.59](antes-37.59.png) | [37.59](depois-37.59.png) |
| Six Island | [37.18](antes-37.18.png) | [37.18](depois-37.18.png) |
| Water Path | [37.56](antes-37.56.png) | [37.56](depois-37.56.png) |

## Como reproduzir o formato do #317

O [aviso #319](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/319) vale para todas as IAs. Para reproduzir as comparações de Seven Island e das fachadas, extraia o [ZIP Normal](../../../Aqui/ia6-kanto/acabamento-portos/Normal.zip) em `capturas/` na raiz do projeto. Execute com Python e Pillow. Cada `--par` acrescenta uma linha, com **antes à esquerda** e **depois à direita**.

```sh
python3 tools/antes_depois.py seven.png \
  --par capturas/antes-costa-10.png capturas/depois-costa-10.png \
  --par capturas/antes-costa-16.png capturas/depois-costa-16.png \
  --par capturas/antes-costa-19.png capturas/depois-costa-19.png \
  --par capturas/antes-costa-21.png capturas/depois-costa-21.png

python3 tools/antes_depois.py paredes.png --recorte 116 30 169 78 \
  --par capturas/antes-37.17.png capturas/depois-37.17.png \
  --par capturas/antes-37.8.png capturas/depois-37.8.png \
  --par capturas/antes-37.18.png capturas/depois-37.18.png \
  --par capturas/antes-96.9.png capturas/depois-96.9.png
```

A tela inteira usa ampliação de 2×. O recorte usa 6× e recebe as coordenadas dos cantos superior esquerdo e inferior direito, excluindo a última coluna e a última linha indicadas. Os dois modos preservam os pixels e o espaço de 5 px em azul-escuro entre as capturas. Publique a montagem na descrição do PR e inclua o link da galeria.
