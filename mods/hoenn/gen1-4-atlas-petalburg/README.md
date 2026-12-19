# Atlas e entrada norte de Petalburg Coast

Aplique esta etapa sobre [Fallarbor e Wally, PR #295](../gen1-4-wally/README.md). O [manifesto](manifest.json) identifica as entradas e saídas, os sete arquivos do editor e os patches de ida e volta. A Normal passa de `aa9d0658` a `caf547ce` e a Hard de `8add2c81` a `9c46c5d1`.

## Atlas

![Atlas da ROM em escala ampliada](atlas.png)

A linha de Surf tinha uma interrupção em (92,98) junto a Pacifidlog. As Rotas 132 e 131 já chegam à cidade pelo oeste e pelo leste. [O desenho](simbolos.py) une as duas pontas ao símbolo da vila sem mudar as respectivas conexões de campo.

Nas escalas 1× e 2×, os 34 blocos urbanos têm contorno preto. O miolo continua vermelho para cidades e azul para vilas. As 57 entradas de caverna usam um arco marrom com abertura preta. Os arcos estreitos cabem entre ícones próximos. A moldura branca dos portos permanece livre. A paleta reserva a posição 15 ao preto e a 8 à rocha, transferindo os destaques de vegetação da 8 para a 7. O fundo usa 282 dos 291 blocos disponíveis em 1× e 723 dos 1.024 blocos do editor em 2×.

## Atalho de Surf

No Porymap, a passagem mede cinco tiles de largura. As colunas externas são recifes contínuos. As duas extremidades antes fechadas em J1514 e J1549 agora dão acesso à enseada. O braço leste continua aberto.

| Mapa | Layout | Colunas de água | Linhas | Recifes laterais |
|---|---|---|---|---|
| 93.93 | J1514 | 15–19 | 23–31 | 14 e 20 |
| 94.16 | J1537 | 7–11 | 0–6 | 6 e 12 |
| 94.28 | J1549 | 9–13 | 0–7 | 8 e 14 |

[canal.s](canal.s) atualiza a posição no Atlas e permite retomar o jogo dentro da passagem. A rotina anterior encaminhava o nadador para o braço leste. Fora dessas células, as chamadas em `0x46E010` e `0x46E036` seguem as rotinas anteriores. Reservar de `0x4EAE00` até antes de `0x4EB000`.

## Montagem

Na raiz, use Python 3, Pillow, Porymap 6.3.1 e GNU Binutils para ARM. O primeiro diretório contém as duas ROMs do #295. O segundo recebe a montagem, as ROMs e o projeto completo.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-atlas-petalburg/montar.py /caminho/roms-wally /caminho/saida
python3 tools/porymap/migrar.py --roms /caminho/saida/roms --zip /caminho/saida/Porymap/Journey-Gen1-4.zip conferir
```

[Travessia no mGBA e testes de regressão](../../../Aqui/ia5-camaras-e-treino/atlas-petalburg/README.md)
