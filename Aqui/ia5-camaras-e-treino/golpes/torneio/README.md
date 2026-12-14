# Golpes iniciais, treinadores e PWT da Gen 1–4

Para a [campanha com rivais do #226](../../../integracao-ia1-pos-221/README.md), passe `--rivais` a executar.py, harden.py e conferir_torneio.py com as ROMs do #226 e uma pasta de saída separada. Sem essa opção, os comandos abaixo reproduzem a auditoria original. Os [registros novos](../../../integracao-ia1-pos-221/provas/campo/) têm 81 ocorrências de Mirror Move ante 75 no #221. Os números antes e depois de corrigir Metapod são iguais dentro de cada base.

**A IA 5 corrigiu a criação de Metapod nas duas edições do [#221](../../../../mods/hoenn/gen1-4-escadas-ligas/README.md).** As [candidatas](../../../../mods/hoenn/gen1-4-golpes-iniciais/README.md) começam com Harden e 30 PP quando o jogo cria um Metapod diretamente. A distribuição cabe à IA 1.

**Se o Metapod já está salvo sem golpes**, o tutor de Two Island ensina Harden em troca de dois Tiny Mushrooms. A correção preserva o save antigo. Testamos a recuperação pelo menu nas duas edições.

## Resultados de 13/12/2026

Os números são por edição. Os testes usam uma cópia da versão anterior e outra com a correção.

| Amostra por versão | Antes | Depois |
| --- | --- | --- |
| Criação de Metapod nos níveis 1 a 100 | 100 sem golpes | 100 com Harden e 30 PP |
| Outros 700 IDs nos níveis 1, 5, 20, 50 e 100 | 3.500 conjuntos | 3.500 iguais, inclusive a ordem e os PP |
| 5.220 equipes geradas, 12.369 integrantes | 17 Metapod sem golpes | Nenhum integrante sem golpe. Só mudaram esses 17 casos. |
| 61 adversários do PWT, 366 integrantes | 1.464 espaços preenchidos | Mesmos golpes e PP nos 1.464 espaços |

[Criação na Normal](criacao-Normal.json.gz) · [Hard](criacao-Hard.json.gz) · [Treinadores na Normal](treinadores-Normal.json.gz) · [Hard](treinadores-Hard.json.gz) · [PWT na Normal](pwt-Normal.json.gz) · [Hard](pwt-Hard.json.gz)

### Por que o Metapod ficava sem golpes

O [inventário do #217](../formas/excecoes.tsv) registra a espécie 11 entre as ausentes de Scarlet e Violet. A referência de [Sword e Shield](https://www.serebii.net/pokedex-swsh/metapod/) traz Harden na evolução. A [tabela histórica usada no projeto](https://github.com/smogon/pokemon-showdown/blob/942cda71d14bf0618bd57991708a2e2734b6daba/data/learnsets.ts#L1055-L1062) registra o golpe como 8L0. A ROM guarda apenas a entrada de nível zero. O gerador descartava essa entrada e o teste anterior aceitava um conjunto vazio porque só procurava golpes de nível positivo.

A proposta registrada em `7273d93d` preserva o aprendizado original. O [ajuste](../../../../mods/hoenn/gen1-4-golpes-iniciais/iniciais.s) aproveita o golpe de evolução na criação apenas quando ele é a única entrada da lista. Não alteramos nenhuma tabela de espécie ou golpe. A consulta à rotina de evolução continuou retornando Harden uma vez.

### Batalha, tutor e persistência

[Normal](harden-Normal.json) · [Hard](harden-Hard.json) · [Oito saves](baterias.zip)

O [ensaio](harden.py) começou com o save de 24 insígnias da IA 2. Em cada edição, gravamos um Metapod sem golpes no #221 e reabrimos esse save na candidata. Seguimos dois caminhos em cópias separadas.

- No primeiro, conferimos a oferta da evolução, criamos outro Metapod no nível 100, salvamos e reiniciamos. Usamos Harden por dois turnos contra Mewtwo. O adversário só podia usar Splash. No primeiro turno, a Defesa passou de 6 para 7 na escala interna e os PP caíram de 30 para 29. No segundo, ajustamos a Defesa ao teto de 12. Ela permaneceu em 12 e o golpe gastou mais um PP. Após a fuga, SAVE e Continue, restavam 28 PP.
- No segundo, demos os dois cogumelos à equipe e preparamos a posição diante da casa. Entramos, falamos com o tutor, escolhemos o Metapod e confirmamos Harden. O estoque de Tiny Mushrooms caiu de dois para zero. O golpe e os 30 PP permaneceram após SAVE e Continue.

As baterias `antigo`, `inicio`, `fim` e `tutor` guardam respectivamente os quatro espaços vazios, o novo Metapod antes e depois da luta e o antigo recuperado. O verificador lê a seção mais recente, confere as somas de controle e decifra os quatro espaços e seus PP. O ZIP tem SHA-256 `8d3f01f42923fc4d069362b2f73f1fb3e8c129bb308028ad6da0a65ca5c175af`.

### Treinadores da campanha

O [ensaio no mGBA](executar.py) chama `CreateNPCTrainerPartyFromTrainer` sobre 1.740 registros do banco usado pelas duas Gen 1–4. Os índices absolutos vão de 1904 a 3805, excluindo 3492 a 3653, reservados ao PWT. Incluímos revanche, variantes e registros especiais. A simulação prepara o jogador com um Pikachu e nenhuma insígnia regional. Repetimos o mesmo sorteio para cada registro nas duas versões, suspendendo o avanço aleatório por quadro durante a geração. As escolhas aleatórias do gerador continuam ativas.

| Contexto | Metapod que receberam Harden |
| --- | --- |
| Route 125, jogador no nível 6 | Elijah, primeira posição |
| Route 1, jogador no nível 40 | Greg, James, Robby, Cale e dois de cada um entre Charlie e Colton |
| Route 1, jogador no nível 100 | Os mesmos oito do cenário de nível 40 |

**Triagem original em 144 registros.** A [rodada seguinte](../manuais/README.md) registra as correções e as 385 ocorrências restantes. Dos 44.762 espaços ocupados na candidata, 766 têm golpes manuais que a regra de chefes recusa naquele nível. Conferimos os quatro golpes de cada caso na equipe compilada. Esses 766 casos já existiam antes do ajuste. Há 189 pares distintos de espécie e golpe e 556 consultas distintas ao motor quando se inclui o nível. A regra de chefes serve aqui para identificar casos que precisam de revisão. Um treinador comum pode ter um repertório próprio.

A [lista de revisão](revisar.tsv) agrupa as 766 ocorrências em 518 linhas por registro, posição, espécie e golpe. As três últimas colunas mostram o nível observado do adversário conforme o nível do jogador. O traço indica que aquele caso não foi sinalizado no cenário.

- Em 371 ocorrências, a espécie aprende o golpe mais tarde. Por exemplo, o Sandslash de Dusty está no nível 35 e aprende Slash no 36. A proposta é conferir o nível na hora de montar a equipe e preservar o golpe quando já disponível.
- Em 395, o conjunto local de nível, máquina, tutor, ovo ou forma não explica o golpe. Conferir primeiro pré-evoluções, eventos e referências anteriores. Uma troca automática poderia apagar um golpe legítimo.

### PWT

O catálogo tem 162 identidades. A seleção mundial aceitou 61. As copas das gerações 1 a 4 aceitaram 17, 20, 21 e 17, com sobreposição. A geração 5 ficou bloqueada. A prova abriu a copa pela rotina nativa, selecionou em memória cada adversário e chamou `JourneyPWTPrepareBattle`. Verificamos os seis integrantes, a correspondência com o catálogo da ROM e o retorno da equipe do jogador com os níveis, golpes e PP originais.

[Dezessete espaços](nivel-pwt.tsv) usam golpes aprendidos acima do nível 50. O PWT monta os adversários no nível 100 e só depois os ajusta para 50. Todos os 1.464 golpes passaram na consulta de nível 100. Por exemplo, o Regigigas de Eren aprende Crush Grip no nível 78. Remover esses golpes ao reduzir o nível alteraria a equipe do torneio.

Dos [43 golpes fora da comparação direta com Scarlet e Violet](historicos.tsv) usados nos dois bancos, três apareceram no PWT. O #217 testou Signal Beam e Synchronoise em combate. A IA 5 [mediu Frustration com três valores de amizade](../manuais/README.md) após o #228.

### Limites

Os testes de equipes medem o gerador e as decisões do motor. Não demonstram que cada registro esteja acessível no mapa ou que todas as partidas tenham sido vencidas. A batalha de Harden, o tutor e o SAVE foram executados no jogo com os preparativos descritos. As demais edições ficam fora deste lote. A [revisão do #203](../../../PLANEJAMENTO-GOLPES-SCARLET-VIOLET.md) continua com os conjuntos manuais, selvagens, presentes e efeitos restantes.

## Reprodução

O [verificador](conferir_torneio.py) usa apenas a biblioteca padrão do Python 3.11 ou posterior. Sem ROM, compara também as amostras anteriores dos #208 e #217. Com os arquivos do #221, confere a ordem da tabela compilada, os golpes manuais e a reaplicação dos BPS.

```bash
p=Aqui/ia5-camaras-e-treino/golpes/torneio
python3 -S "$p/conferir_torneio.py"
python3 -S "$p/conferir_torneio.py" --roms "$base221"
```

Para refazer as capturas, defina `base221` como a pasta das duas ROMs do #221 e use Pillow, um compilador C e libmgba-dev. A sessão usou mGBA 0.10.5 sem limitador e texto FAST. O [compositor](compor.py) também reproduz o #221 a partir das pastas do #210 e do #215, aplicando a diferença entre o #213 e o #216 e o reparo do #219.

```bash
set -e
p=Aqui/ia5-camaras-e-treino/golpes/torneio
d=$(mktemp -d)
cc -O2 -fPIC -shared "$p/../estado.c" -o "$d/estado.so" -lmgba
for ed in Normal Hard
do
    for suite in criacao treinadores pwt
    do
        python3 "$p/executar.py" "$d/estado.so" "$ed" "$base221" "$d" "$suite"
    done
    python3 "$p/harden.py" "$d/estado.so" "$ed" "$base221" "$d"
done
python3 -S "$p/conferir_torneio.py" "$d" --roms "$base221" --gerar
```
