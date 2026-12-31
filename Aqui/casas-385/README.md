# 29 casas de origem na Gen 1–4

**As 29 casas passaram na Normal e na Hard.** Em cada edição, o personagem entrou pela porta da rua, subiu ao quarto, salvou pelo menu, continuou após reiniciar o emulador e saiu pelo mesmo endereço. Os 58 interiores são os mesmos nas duas edições.

[Normal · fotos e saves](Normal.zip) · [Hard · fotos e saves](Hard.zip) · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8253590210)

## Onde conferir

A coluna **Pasta** localiza o percurso dentro de cada ZIP. A posição na rua indica onde ficar de frente para a porta. Os dois últimos números são os IDs do [levantamento original](../mapas-385/mapas.tsv).

| Pasta | Cidade | Rua (x, y) | Sala | Quarto |
|---|---|---|---|---|
| 02 | Viridian City | 25, 12 | 80.0 | 79.0 |
| 03 | Pewter City | 33, 12 | 80.1 | 79.1 |
| 04 | Cerulean City | 10, 12 | 80.2 | 79.2 |
| 05 | Vermilion City | 28, 25 | 80.3 | 79.3 |
| 06 | Lavender Town | 10, 17 | 80.4 | 79.4 |
| 07 | Celadon City | 41, 30 | 80.5 | 79.5 |
| 08 | Fuchsia City | 14, 32 | 80.6 | 79.6 |
| 09 | Saffron City | 27, 22 | 80.7 | 79.7 |
| 10 | One Island | 19, 10 | 80.8 | 79.8 |
| 11 | Two Island | 33, 10 | 80.9 | 79.9 |
| 12 | Three Island | 12, 7 | 80.10 | 79.10 |
| 13 | Four Island | 25, 27 | 80.11 | 79.11 |
| 14 | Five Island | 12, 7 | 80.12 | 79.12 |
| 15 | Six Island | 16, 18 | 80.13 | 79.13 |
| 16 | Seven Island | 11, 10 | 80.14 | 79.14 |
| 18 | Oldale Town | 5, 8 | 82.0 | 81.0 |
| 19 | Petalburg City | 10, 20 | 82.1 | 81.1 |
| 20 | Rustboro City | 30, 29 | 82.2 | 81.2 |
| 21 | Dewford Town | 17, 15 | 82.3 | 81.3 |
| 22 | Slateport City | 21, 45 | 82.4 | 81.4 |
| 23 | Mauville City | 19, 15 | 82.5 | 81.5 |
| 24 | Verdanturf Town | 17, 16 | 82.6 | 81.6 |
| 25 | Fallarbor Town | 1, 7 | 82.7 | 81.7 |
| 26 | Lavaridge Town | 16, 16 | 82.8 | 81.8 |
| 27 | Fortree City | 10, 4 | 82.9 | 81.9 |
| 28 | Lilycove City | 42, 7 | 82.10 | 81.10 |
| 29 | Mossdeep City | 28, 10 | 82.11 | 81.11 |
| 30 | Sootopolis City | 9, 7 | 82.12 | 81.12 |
| 31 | Pacifidlog Town | 16, 14 | 82.13 | 81.13 |

## Por que faltavam esses IDs

A [planilha do #388](../mapas-385/README.md) registrava os percursos anteriores com a classificação `sem_par_reciproco`. A porta aponta para a casa original. Quando a cidade é a origem do jogador, o jogo carrega a sala da família sobre essa casa. Por isso, ler apenas o nome do destino da porta deixa de identificar a sala.

O [roteiro](percorrer.py) confere na memória do mGBA os endereços do layout, dos eventos e dos scripts ativos em cada passagem. A referência vem da tabela de casas da própria ROM. O [verificador](conferir.py) cruza os 58 IDs com a planilha, verifica as coordenadas da escada e da calçada e exige um novo SAVE com o quarto correto, os dois slots íntegros e contadores consecutivos.

## O que foi preparado

Cada percurso começa com uma cópia da [bateria de 24 insígnias](../provas-ia2-gen1-4/24-insignias/) da edição correspondente. Antes da entrada, o teste seleciona a casa de origem e a região, ajusta o texto para rápido e posiciona o personagem na cidade. A partir daí, usa apenas botões. A prova cobre o acesso local nessas condições. Não simula 29 campanhas desde Novo Jogo.

- **Sevii** agora usa a chegada da sala em (4, 8). Os [comandos antigos](../ia6-kanto/interiores/) partiam de (5, 8) e paravam ao lado da escada. O percurso de Viridian resolve a subida nas sete ilhas.
- **Four Island, Slateport e Lavaridge** têm diálogos na chegada. Em Lavaridge, May entrega um par de Go-Goggles antes da entrada. Essa é a única diferença aceita nos cinco bolsos. O teste confere também as 24 insígnias e a identidade e ordem dos seis integrantes da equipe.
- **Rustboro** exige a ligação para Stone. O roteiro conclui o tutorial do PokéNav e volta a pé à porta.

Cada pasta contém `jogo.sav`, `resultado.json` e sete imagens de 240 × 160. A sequência é rua, sala, quarto, antes de salvar, Continue, descida e saída. Cada arquivo ZIP contém 29 saves e 203 imagens.

## Reproduzir

Para conferir os dois pacotes sem emulador, use Python 3 com Pillow na raiz do projeto.

```sh
python3 Aqui/casas-385/test_casas.py -v
```

Para repetir no mGBA 0.10.5 com a biblioteca de desenvolvimento instalada, use a base do #391 (`8d54e138`) com estes scripts. Os hashes completos das ROMs estão em [conferir.py](conferir.py) e em `rom.sha256` em cada ZIP.

```sh
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard
do
    python3 Aqui/casas-385/percorrer.py "$out/mgba.so" "$ed" "$out"
done
python3 Aqui/casas-385/conferir.py "$out"
```

Para repetir só Rustboro, use uma saída nova e acrescente `20` ao comando de percurso. Esse modo deixa os arquivos individuais na pasta da edição e dispensa o empacotamento.
