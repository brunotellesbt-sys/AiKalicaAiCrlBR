# IA C · Galactic e compatibilidade de saves

O [segundo lote de evoluções do #385](condicoes/README.md) acrescenta 73 casos por edição com golpes, amizade, horário, beleza, atributos, personalidade, sexo e itens.

O [lote de evoluções do #385](evolucoes/README.md) usa cópias independentes das baterias desta frente. Foram 40 casos de menu, SAVE e Continue em cada edição.

A [continuação do #385](duplas/README.md) usa as baterias com os 18 recrutas vencidos para testar derrota com Eren e Luffy, retorno, Continue e revanche em ambas as edições.

Primeiro lote do [aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376). Base `550bdbe690cc4cee9b9ed4b5346299fd41f19938` (#375). Nenhuma falha de progresso foi reproduzida neste percurso. As ROMs permaneceram iguais.

| Gen 1–4 | SHA-256 da ROM | Registros, baterias e 66 PNGs por edição |
|---|---|---|
| Normal | `059372395268c96e7554d88c1ea2409a25d0856d9a27bab5be66e15456af7c92` | [Normal.zip](Normal.zip) |
| Hard | `c801a0ba94d6e1322bd2d516d9a0581df4ff1bdc10881897f03e2df30f857196` | [Hard.zip](Hard.zip) |

[Galeria](../../docs/design/estabilidade-c/README.md) · [Roteiro do mGBA](provar.py) · [Auditoria automática](../../tools/hoenn/test_gen1_4_estabilidade_c.py)

## O que foi jogado

Em cada edição usamos cópias de duas baterias da [campanha antiga](../provas-ia2-gen1-4/crise-sootopolis/). A versão do mapa passou de 11 para 13 ao carregar. As 24 insígnias, os seis membros da equipe e os cinco bolsos foram conferidos contra a Flash.

- `A/galactic.sav` em `galactic/{edição}.zip` já tinha a missão concluída. A revisita conservou os itens 792, 794 e 793, sem dar as Orbs novamente.
- `A/prisao.sav` em `seletiva/{edição}.zip` começa nas celas com o guarda derrotado e 18 recrutas pendentes. Cyrus exigiu a vitória sobre todos eles. O primeiro recruta venceu a luta preparada. O jogador voltou ao Centro Pokémon, salvou e venceu o mesmo adversário após Continue.
- Os recrutas 1570 a 1579 foram derrotados sem recarregar o jogo entre as dez lutas. Após cada duelo, START abriu o menu e B devolveu o controle na mesma posição. Repetimos essa verificação na derrota, nas outras oito vitórias e após a sequência final.
- Com 17 vitórias, Cyrus continuou bloqueado. Saímos das celas pelo sul, salvamos no navio e voltamos pela porta. O último recruta continuava disponível. Depois dele, as duas duplas, Cyrus e Giratina levaram a missão da etapa 0 à 7. Uma Adamant Orb, uma Lustrous Orb e uma Griseous Orb permaneceram na mochila após o reinício e a nova visita.

São 23 batalhas em cada edição. O final encadeia quatro delas antes de devolver o controle. Os cinco reinícios abaixo usaram SAVE, encerramento do núcleo do emulador e Continue da bateria de 128 KiB. O arquivo anterior deve sobreviver como cópia de segurança no outro slot da Flash.

| Arquivo em `prisao/` | Mapa e posição | Vitórias sobre recrutas | Etapa |
|---|---|---:|---:|
| centro.sav | 3/1 (7, 5) | 0 | 0 |
| dez.sav | 83/21 (15, 34) | 10 | 0 |
| pausa.sav | 24/66 (36, 3) | 17 | 0 |
| dezoito.sav | 83/21 (15, 34) | 18 | 0 |
| premios.sav | 83/21 (15, 11) | 18 | 7 |

O `resultado.json` de cada cenário registra origem, ROM, botões, posições preparadas e capturas. Nos cinco marcos há uma leitura antes do SAVE e outra após Continue. O teste compara as leituras com os setores da Flash, verifica as somas de ambos os slots e confere a sequência de gravações. Há controles negativos com uma alteração no setor da equipe em cada slot e com a décima vitória removida do registro.

## Repetir

Na raiz do projeto, o primeiro comando audita as duas provas arquivadas na versão do #375. Ele usa apenas a biblioteca padrão do Python e os arquivos do repositório.

```sh
python3 -BS tools/hoenn/test_gen1_4_estabilidade_c.py -v
```

Para o check da IA B sobre as ROMs atuais, executar os dois comandos de campo e exigir sucesso de ambos. Usamos mGBA 0.10.5 sem limite de quadros, texto rápido, Pillow e a biblioteca de desenvolvimento do mGBA. O diretório de saída deve ser novo. Para uma candidata, acrescentar `--roms caminho/da/pasta` em cada chamada.

```sh
set -eu
saida=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$saida/mgba.so" -lmgba
timeout 660 python3 Aqui/estabilidade-c/provar.py Normal "$saida/mgba.so" "$saida"
timeout 660 python3 Aqui/estabilidade-c/provar.py Hard "$saida/mgba.so" "$saida"
```

O roteiro verifica o ZIP ao terminar. Se falhar, preserve a pasta da edição com o registro parcial e a última tela disponível. Saída interrompida, ROM ausente ou falta de prova impedem aprovação. A auditoria dos arquivos históricos sozinha não certifica outra ROM.

## Limites e integração

A preparação usa o posicionamento de teste já existente para os recrutas, a cura e alguns retornos ao navio. Antes da primeira derrota, somente o segundo membro da equipe fica com 1 PS. A luta, a cura, o diálogo, os prêmios, a saída com um recruta pendente e a volta após Continue usam os comandos do jogo. Nenhum resultado, item ou bit da missão é injetado. Os testes não cobrem o caminho inteiro entre cabines, a derrota nas duplas finais, a mochila cheia ou outras missões.

Para o registro da IA B, a prova lê a variável 0x40FE, as dependências 0x409B e 0x40E5, a seletiva 0x1050, as flags 0x500 + 1570 a 1588 e as máscaras de insígnias nos grupos 0xB5D, 0x1AB0 e 0x1040. Usa a equipe em 0x020365CC e os ponteiros dos bolsos em 0x02006B74. O ensaio não reserva espaço novo em ROM ou RAM. A instrumentação contínua de memória e a ligação ao Game Stability ficam com a IA B.
