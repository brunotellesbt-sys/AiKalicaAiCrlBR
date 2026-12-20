# Gen 1–4 · Portos, ilhas e marcos do rival

> **Histórico do #317.** A [restauração de Six Island e Water Path](../../../docs/design/water-path-original/README.md) retirou a extensão do cais, o canal e a ponte descritos abaixo. O traço do Big Map permanece.

[Antes e depois](../../../docs/design/acabamento-portos/README.md) · [mGBA e regressões](../../../Aqui/ia6-kanto/acabamento-portos/README.md) · [Manifesto e somas](manifest.json) · [Porymap](../../../Porymap/README.md)

## Montagem

Use os dois arquivos Gen 1–4 e o SHA256SUMS de roms/ do #318 em uma pasta de entrada. A base de referência é 9bb9ed08. Com Python, Pillow e a cadeia ARM GCC disponíveis, execute na raiz do projeto e indique uma pasta de saída nova.

```sh
python3 tools/porymap/instalar.py
python3 -B mods/hoenn/gen1-4-acabamento-portos/montar.py /tmp/base318 /tmp/portos
python3 -B tools/porymap/migrar.py conferir
python3 -B tools/hoenn/gen1_4_downloads.py
```

O gerador produz roms/, Porymap/ e montagem/. Os dois últimos comandos verificam os arquivos distribuídos no repositório. O montador acumulado percorre LAYERS em gen1_4_downloads.py. Os BPS de ida e volta conferem a entrada e a saída de cada edição.

## Geometria e camadas

- J638 · Six Island 37.18 passa de 24 × 30 a 24 × 40. O acréscimo fica ao sul e mantém a origem. O canal da direita leva a Water Path. A linha de pedras da esquerda continua fechada. São 77 células editadas após a ampliação.
- J654 · Water Path 37.56 recebe 59 ajustes. Os blocos 0x370–0x372 compõem a ponte em x=7–10 e y=77–79. O Surf cruza de leste a oeste. A trilha segue de norte a sul. A saída de y=41–45 para 95.95 aproveita a ligação do #306. O mapa mundial e o nome Rota 72 continuam válidos.
- J657 · Entrada de Sevault Canyon 37.59 recebe 41 ajustes. Água livre até y=8, encosta a partir de y=9 e rochas em x=23, y=2–8. As peças 0x3FB–0x3FE terminam a curva e a face leste. O evento 1 vai de (12,6) a (9,6) com o mesmo script. Na retomada de um save antigo com o jogador em (9,6), a treinadora usa (10,6).
- A revisão dos bancos inclui referências compartilhadas. Das 16 fachadas com a mesma frente, 13 tinham a faixa verde fora de lugar. O rodapé repete o fundo superior sobre água ou madeira. Cinnabar e Celadon usam a areia vizinha. Slateport 0.1 e Rota 104 0.19 têm grama real e Sootopolis 0.7 já tinha fundo azul.

A tabela do #316 em 0x479B00 preserva as 422 projeções externas e acrescenta três em Coast 30, x=7 e y=12–14. A grade fica em 0x47A400–0x47AB7F. O Continue em 0x46E036 chama 0x47AC00 e depois o Continue do #313 em 0x479500, que segue para 0x516070. O código termina antes de 0x47B000. Apenas as janelas que alcançam as margens alteradas são descartadas.

## Rival · Caso 16

O [roteiro](../../../AVISO-INICIO-E-RIVAL.txt) usa insígnias e a primeira vitória pendente na máscara 0x6D40 da bateria. A variável 0x4083 continua reservada ao Porygon. A rotina em [rival.c](rival.c) atende à criação do objeto, à conversa e aos bloqueios de ginásio. O [montador](rival.py) substitui os quatro scripts do #243 dentro de 0x4EB600–0x4EC137, preservando as entradas dos scripts das partidas antigas.

A criação do objeto em 0x12A0AC e a busca por ID em 0x12781E verificam o gráfico 0x3EFD. Os demais objetos continuam usando FlagGet. A identidade volta ao seletor original em 0x4E8454. O Continue descarta o atendente salvo fora da etapa e conserva o rival quando o encontro está ativo. O ginásio consulta a mesma etapa em 0x4EB030 e aponta porto e referência local. A batalha e o registro de vitória usam o sistema existente. A vitória retira o objeto e a colisão. A balsa mantém somente o transporte.

## Versões

| Edição | Entrada | SHA-256 final |
| --- | --- | --- |
| Normal | 8bc99789 | 490ac6d5b1c8a345e44729b5c6190bf6c543902c7cc4033bf55bf0220830c3f5 |
| Hard | 4a9bb72d | 2fb787fb6aefaa445d9f7b039ed38fe1efdf57503440ead18997322560ad2c14 |
