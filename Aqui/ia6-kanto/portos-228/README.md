# IA 6 · Derrota e revanche nos quatro portos

O ensaio desta página é histórico. A [repetição após o #240](../chamada-portos/README.md) usa o atendente para chamar o rival, com outras ROMs e novos registros.

**[Alerta permanente #238 · caso 16](../../alerta-visual-234/README.md#16--rival-em-vários-lugares-com-leaf).** Com Leaf em Kanto, Brendan oferecia o mesmo primeiro duelo nos quatro portos. O #243 passou a exigir a chamada na balsa. [Estado da revisão após o #250](../torre-four/README.md). A IA 6 deve garantir um único local ativo por personagem e etapa, inclusive entre cenas nativas e portos. Preservar a escolha da ordem, as quatro vitórias, a revanche e o Continue. Conferir os quatro protagonistas, as regiões de início e os saves antigos nas duas edições.

**Perder preservou as vitórias anteriores.** A entrada do ginásio continuou bloqueada nas 16 derrotas. Depois de salvar e voltar pelo Continue, foi possível vencer no mesmo porto em todos os casos. Nos 12 casos em que ainda havia outro porto disponível, também testei vencer nele a partir do mesmo save de derrota. Só o porto vencido recebeu crédito. O ginásio abriu nas 28 vitórias.

## Qual é o próximo duelo?

Os números de vitórias são cumulativos. A ordem das cidades abaixo descreve os saves de teste. O jogador pode escolher qualquer porto que ainda não venceu.

| Próxima insígnia | Vitórias exigidas | Entrada testada | Ordem A | Ordem B | Pokémon da rival |
| --- | --- | --- | --- | --- | --- |
| 7ª | 1 | Candice em Slateport | Slateport | Vermilion | 2 |
| 11ª | 2 | Escada do laboratório de Oak em Pallet | One Island | Lavender Port | 2 |
| 15ª | 3 | Winona em Fortree | Vermilion | Slateport | 3 |
| 18ª | 4 | Juan em Sootopolis | Lavender Port | One Island | 4 |

Em cada linha das duas ordens, testei a derrota e a revanche no porto indicado. Para a alternativa, recarreguei o save da derrota e venci no porto da linha seguinte na mesma coluna. Por exemplo, antes da 15ª insígnia na ordem B, Red já tinha vencido em Vermilion e Lavender. Depois de perder em Slateport, pôde vencer lá ou em One Island. Em ambos os casos enfrentou a terceira equipe da Leaf. Antes da 18ª insígnia só restava um porto.

### Quando Scott aparece em Slateport

| Cena ao chegar | Convite após a cena | Fortree depois da derrota | Após a revanche |
| --- | --- | --- | --- |
| ![Scott conversa sobre a Equipe Aqua](scott.png) | ![Leaf oferece o terceiro duelo](convite.png) | ![A porta ainda indica Slateport](fortree.png) | ![Red dentro do ginásio](entrada.png) |

Na ordem B, com 14 insígnias, a conversa do Scott começou antes do terceiro duelo nas duas edições. Avance a conversa até o fim e volte a falar com a rival. O primeiro teste automático encerrava a espera cedo demais. Ao concluir a cena pelos controles, a variável `0x40D2` passou de 1 para 2 e a luta começou. A escada de Oak também exige dois comandos para a direita a partir da casa à esquerda. O primeiro alcança o topo e o segundo tenta descer.

## O que foi medido

- Usei as [ROMs do #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593/roms) no mGBA com avanço rápido e texto FAST. Os [downloads do Pages](publicacao-228.json) coincidiram byte a byte com a Normal `37d8fa0f` e a Hard `1c5db7d2`. O PR acrescenta testes e guias. As ROMs e suas somas permanecem as do #228.
- Parti de 16 cópias independentes da [campanha v11 da IA 2](../../provas-ia2-gen1-4/campanha-v11/), com Red de Hoenn. Para provocar a derrota, deixei apenas Paras com 1 HP e recalculei a soma do setor. O jogo levou a equipe ao Centro Pokémon de Dewford e a curou. As novas tentativas usaram o save gravado pelo menu, sem reforçar a equipe.
- Reposicionei o personagem nos acessos e nos portos. Usei os controles para as conversas, entradas, lutas, SAVE e Continue após reiniciar o emulador. Conferi 32 bloqueios, 28 entradas, 44 retomadas e os golpes e PP de 116 integrantes das equipes de Leaf. O contador avançou apenas nas vitórias. As insígnias e os marcadores dos reencontros e de Porygon permaneceram iguais.
- A amostra cobre quatro entradas e duas ordens de campanha em cada dificuldade. As derrotas foram induzidas. Ainda faltam trajetos contínuos, equipes de níveis próximos e as demais entradas nesta versão. Os [testes do #226](../portos-226/README.md) usaram quatro protagonistas com 17 insígnias.

## Como conferir

[Normal](Normal.zip) · [Hard](Hard.zip) · [Verificador](conferir_revanche.py)

Cada ZIP contém os 22 saves de pós-batalha da edição, as capturas e o arquivo `mgba.json` com comandos, estados, dados de batalha e hashes. A letra identifica a ordem e o número identifica a linha da tabela. Para jogar a partir da derrota em Slateport do exemplo, faça backup do seu save e abra uma cópia de `B3/derrota.sav` no mGBA com a ROM correspondente. O Continue começa no Centro Pokémon.

Na raiz do repositório, execute o verificador com Python 3.11 ou superior. Ele reconstrói o início com os saves da IA 2, confere os registros, os setores das baterias e os golpes nas ROMs. O comando não executa o emulador. Como a pasta de downloads já inclui Lavender, extraia os dois arquivos do #228 em uma pasta separada.

```sh
set -eu
base228=$(mktemp -d)
for ed in Normal Hard; do
  file=Pokemon-Journey-Gen1-4-$ed.gba
  git show "6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593:roms/$file" > "$base228/$file"
done
python3 -B Aqui/ia6-kanto/portos-228/conferir_revanche.py --roms "$base228"
```
