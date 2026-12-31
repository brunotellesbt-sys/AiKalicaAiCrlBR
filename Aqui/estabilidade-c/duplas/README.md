# Derrotas e retomadas na prisão da Galactic

Primeiro item de campanha do [#385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385). Base `ee8fda6` do #384. [Comparações](../../../docs/design/duplas-galactic/README.md) · [Montagem e hashes das ROMs](../../../mods/hoenn/gen1-4-duplas-galactic/manifest.json)

| Arquivo de provas | SHA-256 do ZIP |
|---|---|
| [Normal](Normal.zip) | `a1444470783cd7c0bd844e01a9382f929cc4ff83357bcb4213836aee41484c20` |
| [Hard](Hard.zip) | `d98fec69410a726a61067281dc4b908a347ab4389f52e5ab5ca8d9d7fff7769d` |

Cada edição começa com uma cópia de `prisao/dezoito.sav` do [#377](../README.md). O guarda e os 18 recrutas já perderam. Os ZIPs contêm o registro de botões, as fases, os participantes, os resultados e os PNGs originais em `antes/` e `depois/`. A pasta `sala/` de cada versão usa a mesma bateria `depois/luffy/navio.sav` para comparar a aproximação com a etapa 1 salva.

| Derrota preparada | Primeira luta aberta na base | Retomada pelo navio no PR | Fases da revanche |
|---|---|---|---|
| Eren contra Mars e Charon | Saturn e Jupiter | Mars e Charon | 0 até 7 |
| Luffy contra Saturn e Jupiter | Cyrus | Saturn e Jupiter | 1 até 7 |

Para provocar a derrota, o roteiro espera a formação das equipes na luta escolhida. Na cópia em memória, os dois aliados em campo ficam envenenados com 1 PS e os reservas aliados ficam com 0 PS. O motor decide a luta. Não há escrita de resultado, posição, fase, flags de vitória, oponentes ou recompensas. A revanche usa os comandos de batalha sem esse preparo. É uma prova de progressão a partir da prisão. O equilíbrio das lutas e a campanha contínua desde New Game ficam fora deste lote.

## Verificações

1. Em (15,11) da prisão 83.21, iniciar a sequência com Cyrus. Na base, parar ao abrir a batalha indevida. No PR, conferir a derrota e testar START e B ao recuperar o controle.
2. Salvar em (15,34), encerrar o núcleo do mGBA e usar Continue. Sair pelo sul, salvar no navio 24.66 em (36,3) e reiniciar novamente. A equipe voltou com PS completos e sem envenenamento. As insígnias, os pré-requisitos e os cinco bolsos permaneceram intactos.
3. Voltar pelo guarda e vencer a partir da dupla pendente. Salvar após Giratina e reiniciar. Sair e revisitar a sala. A fase permanece 7, sem NPCs do evento e com uma unidade de cada item 401, 402 e 403. O verificador lê os dois slots de cada bateria de 128 KiB, compara o anterior e confere as quantidades descriptografadas.

## Reprodução local

Na raiz, use a pasta `antes` com as duas ROMs do #384 e `depois` com o [par corrigido](../../../mods/hoenn/gen1-4-duplas-galactic/README.md). Para consultar as provas arquivadas bastam os dois últimos comandos.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/estabilidade-c/duplas/jogar_duplas.py "$ed" /tmp/mgba.so antes depois provas
done
python3 -BS tools/hoenn/test_gen1_4_duplas_galactic.py
PYTHONPATH=tools/hoenn python3 -B -m unittest tools/hoenn/test_gen1_4_estabilidade_c.py tools/hoenn/test_gen1_4_mochila.py
```

Para repetir a galeria, rode `python3 tools/antes_depois.py saida.png --par esquerda.png direita.png` com os seguintes pares da Normal.

| Imagem | Esquerda | Direita |
|---|---|---|
| eren.png | `antes/eren/desafio-luffy.png` | `depois/eren/revanche-eren.png` |
| luffy.png | `antes/luffy/desafio-cyrus.png` | `depois/luffy/revanche-luffy.png` |
| sala.png | `antes/sala/sala.png` | `depois/sala/sala.png` |
