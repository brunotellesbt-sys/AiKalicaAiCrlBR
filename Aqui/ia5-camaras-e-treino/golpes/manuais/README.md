# Golpes dos treinadores da Gen 1–4 Normal e Hard

**[Revisão após o #370](../legado/README.md)** · As 384 ocorrências remanescentes de Nicolas e dos outros treinadores foram classificadas. A tabela do #248 abaixo preserva a contagem histórica.

**15/12 · [Correção após o #252](../nicolas/README.md).** O segundo integrante de Nicolas recebeu Knock Off quando é Victreebel abaixo do nível 47. A ocorrência antecipada saiu da amostra. Restam 384 em 73 registros. Os números e arquivos do #230 e do #248 abaixo preservam os resultados anteriores.

**13/12/2026 · IA 5.** Nas [duas ROMs](../../../../roms/README.md), os treinadores comuns esperam o nível de aprendizado para usar golpes que só ficariam disponíveis mais tarde. A [montagem](../../../../mods/hoenn/gen1-4-golpes-manuais/README.md) parte do [#232](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/232). Essa base já contém Harden, a progressão dos rivais e as curvas da IA 4. A proposta inicial ao fim da página registra a situação anterior.

## O que falta após o #248

**Na campanha do #248, 17 das 385 ocorrências têm uma fonte por nível numa pré-evolução de Victreebel.** Outra exige atenção ao nível. No registro 3358 de Nicolas, posição 2, o jogo gerou Victreebel com Slam nos níveis 37 e 95. Pela [referência de Scarlet e Violet usada pelo projeto](https://github.com/smogon/pokemon-showdown/tree/942cda71d14bf0618bd57991708a2e2734b6daba/data), Bellsprout aprende Slam no nível 47 e Weepinbell no 54. A linhagem explica o nível 95. O nível 37 fica abaixo das duas fontes.

**Ensaio adicional de limite no mGBA.** Variei o nível do jogador de 1 a 100 nas duas edições com o mesmo sorteio por treinador. O segundo integrante foi idêntico nas duas. Do nível 33 ao 49 do jogador, Victreebel surgiu nos níveis 30 a 46, sempre com Slam. No nível 50 do jogador, Victreebel chegou ao 47 e manteve Slam com 20 PP. Essas 100 equipes por edição são um ensaio separado das 385 ocorrências. Cada linha do [registro comum às duas edições](nicolas-248.json) guarda espécie, nível, quatro golpes e quatro valores de PP, em ordem crescente de nível do jogador.

O levantamento anterior parava na primeira espécie com qualquer fonte. Em Acid, por exemplo, encontrava `8V,7V` em Victreebel e deixava de consultar Weepinbell e Bellsprout. O [novo verificador](linhagem_248.py) percorre todas as pré-evoluções e separa os resultados por nível. A [tabela das 66 combinações](linhagem-248.tsv) mostra os registros afetados. Os totais abaixo valem por edição.

| Situação | Ocorrências | Próxima verificação |
| --- | ---: | --- |
| Golpe classificado como `Past` na referência | 286 | Revisar a substituição ou preservação de cada golpe histórico, inclusive Dizzy Punch de Smeargle. |
| Smeargle com Sketch disponível e golpe sem a restrição `nosketch` | 57 | Conferir o aprendizado e o efeito no jogo. A classificação indica apenas que o filtro da referência permite investigar a cópia. |
| Golpe atual sem fonte de geração 9 para a espécie ou suas pré-evoluções | 24 | Separar espécies ausentes das mudanças de repertório. Inclui Charm de Delcatty e Slam de Raichu. |
| Fonte de geração 9 na linhagem dentro do nível sorteado | 17 | Acid em 8 casos, Stun Spore em 6, Wrap em 2 e Slam em 1. Conferir retenção ao evoluir e compatibilidade com a regra dos treinadores. |
| Fonte da linhagem acima do nível sorteado | 1 | [Resolvida após o #252](../nicolas/README.md). A prova antiga permanece como controle. |

A primeira linha tem precedência sobre Sketch. As 385 ocorrências pertencem a 73 registros. Foram 74 com o jogador no nível 6, 154 no 40 e 157 no 100. O mGBA repetiu no #248 as 5.220 equipes, os ensaios de limite e o PWT por edição. Os três resultados coincidiram integralmente com os objetos `depois` do #230. A tabela explica fontes possíveis e preserva as 385 sinalizações da regra local. Nenhum golpe foi trocado.

Para conferir a tabela, use o primeiro comando. Para refazer a classificação, defina `data` como a pasta de fontes indicada em [Como repetir](#como-repetir). O terceiro comando usa a biblioteca compilada no mesmo guia e o par do [#248](../../habitats-234/COSTA-248.md).

```bash
p=Aqui/ia5-camaras-e-treino/golpes/manuais
python3 -BS "$p/linhagem_248.py"
python3 -BS "$p/linhagem_248.py" --dados "$data"
python3 -B "$p/linhagem_248.py" --lib "$d/estado.so" --roms roms
```

## O que mudou no #230

- A dupla de Dianne (2320) mantém Claydol. Lanturn conserva Thunderbolt e troca Earthquake por Muddy Water, que tem fonte de máquina em Scarlet e Violet (`9M`) e atinge os adversários sem acertar o parceiro.
- Owen (3055) tinha as listas de Nidorino e Nidorina invertidas. Nidorino volta a ter Leer e Horn Attack. Nidorina recebe Scratch e Bite. Ambos conservam Poison Sting e Double Kick quando disponíveis. A [referência para estas espécies](../formas/excecoes.tsv) é Sword e Shield. Horn Attack e Bite entram por nível no 36.
- A escolha considera o nível do adversário, inclusive quando o jogo o reduz. Plusle e Minun da dupla Amy e Liv usam Quick Attack nos níveis 4 e 3 enquanto Spark está bloqueado. Na primeira tentativa, seis casos perderam a única opção de dano. A regra agora prioriza um ataque de outra categoria antes de recorrer a status.
- Com outro sorteio (`0xB560` mais o registro), o Wailmer de Lucas (2536) podia ficar só com Splash no nível 1. Antes do nível 6, Wailmer não tem ataque natural disponível. O jogo usa Whirlpool, de potência 35 e permitido por máquina na [referência da geração 8](https://github.com/smogon/pokemon-showdown/blob/942cda71d14bf0618bd57991708a2e2734b6daba/data/learnsets.ts) e na ROM. Do 6 ao 11 usa Astonish. A partir do 12 mantém Water Gun. A lista original tinha Splash e Water Gun.

## Resultados por edição

O [ensaio no mGBA](ensaiar.py) usou cópias do [save da IA 2](../../../provas-ia2-gen1-4/24-insignias/) com 24 insígnias, texto FAST e execução sem limitador. Repetimos os mesmos sorteios com o #232 e com a ROM final. São 1.740 registros fora do PWT em três cenários com o jogador nos níveis 6, 40 e 100.

| Medida | #232 | Com o ajuste |
| --- | ---: | ---: |
| Equipes geradas | 5.220 | 5.220 |
| Integrantes | 12.369 | 12.369 |
| Ocorrências recusadas pela regra local de chefes | 766 | 385 |
| Registros com ao menos uma recusa | 144 | 73 |
| Metapod com Harden e 30 PP na amostra | 17 | 17 |
| Adversários do PWT com as mesmas equipes | 61 | 61 |

A [tabela de mudanças](mudancas.tsv) é idêntica entre as edições. Mudaram 234 integrantes em 119 registros. Em 63 casos faltavam opções distintas no nível sorteado e a lista ficou mais curta. Nenhum ficou sem golpe, ganhou duplicatas ou perdeu todos os ataques que causavam dano. O verificador compara espécie, nível, ordem e PP e reproduz cada escolha a partir das fontes de aprendizado e da [ordem na ROM](ordem.json).

**381 de 766 ocorrências resolvidas (49,7% da amostra).** O [levantamento de origens](origens.tsv) agrupa as três observações de cada linha da [triagem do #223](../torneio/revisar.tsv). Uma combinação pode aparecer em mais de um cenário. Das 381, 371 eram de nível futuro e 10 pertenciam às listas de Dianne e Owen. As outras 385 continuam sinalizadas. Há 315 com fonte histórica na própria espécie, 10 com fonte numa pré-evolução e 60 de Smeargle com Sketch. A fonte explica a possibilidade de aprendizado, mas a compatibilidade com as regras da campanha ainda precisa de revisão. Esses conjuntos foram preservados.

| Prova extra | Resultado | Normal | Hard |
| --- | --- | --- | --- |
| Banco completo | Mesmas espécies e níveis com os mesmos sorteios | [dados](banco-Normal.json.gz) | [dados](banco-Hard.json.gz) |
| Limites | 300 equipes de Dianne, Owen e Lucas com o jogador do nível 1 ao 100, mais 96 sorteios de Lucas cobrindo cada nível real do Wailmer de 1 a 12, 16 rivais em quatro níveis sem diferença e 100 criações de Metapod com Harden | [dados](limites-Normal.json.gz) | [dados](limites-Hard.json.gz) |
| PWT | 366 integrantes e 1.464 espaços de golpe inalterados, incluindo os PP | [dados](pwt-Normal.json.gz) | [dados](pwt-Hard.json.gz) |
| Frustration | Amizade 0, 128 e 255 resultou em 60, 30 e 1 de dano | [dados](amizade-Normal.json) | [dados](amizade-Hard.json) |

[O teste de amizade](amizade.py) lê a sexta integrante da equipe de Whitney no PWT. Lopunny tem nível 50, amizade zero e Frustration com 20 PP. Para medir dano, o teste prepara outra Lopunny no mesmo nível, fixa ataque e defesa em 100 e restaura o mesmo turno contra Mewtwo com Splash e Pressure. Cada uso consome dois PP. Esse controle isola o efeito da amizade. Acesso aos treinadores pelos mapas e vitórias contra Dianne, Owen ou Whitney não foram testados nesta rodada. Seguem pendentes selvagens, presentes, outros efeitos e a conferência das fontes oficiais.

A integração preservou os portos do #231 e as nove ilhas do #232. Em cada edição, comparei as diferenças entre os arquivos do #228 e do #232 com as diferenças entre a [primeira montagem com Wailmer](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/5a6604a9dccfdc7393f134c21f57553191ca95dd/roms) e a entrega acumulada. As 54 posições alteradas pela IA 4, com seus valores de entrada e saída, coincidiram exatamente. Os dois testes das curvas passaram com os novos arquivos.

O [navegador local](../../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) verificou Jogar e Baixar. Os dois arquivos da pasta de publicação local coincidiram byte a byte com a raiz de `roms/`. A [conferência do #230](../../../integracao-ia1-pos-228/README.md) passou. Para esta comparação histórica use em `base230` a [pasta dos GBAs do #230](../../../../mods/hoenn/gen1-4-npc-117/README.md).

## Como repetir

Na raiz do repositório, o primeiro comando de teste usa Python 3.11 ou posterior e as provas versionadas. A segunda verificação também lê os GBAs. Para isso, defina `base232` conforme a [montagem](../../../../mods/hoenn/gen1-4-golpes-manuais/README.md).

```bash
p=Aqui/ia5-camaras-e-treino/golpes/manuais
python3 -S "$p/conferir_manuais.py"
python3 -S "$p/conferir_manuais.py" --roms "$base230" --base232 "$base232"
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_*moves.py' -v
```

Para gerar novas provas em pasta separada, use Pillow, um compilador C e libmgba-dev. A sessão usou mGBA 0.10.5. Compare o conteúdo descompactado, pois o cabeçalho gzip depende do ambiente.

```bash
set -eu
d=$(mktemp -d)
cc -O2 -fPIC -shared "$p/../estado.c" -o "$d/estado.so" -lmgba
for ed in Normal Hard
do
    for suite in banco limites pwt
    do
        python3 "$p/ensaiar.py" "$d/estado.so" "$ed" "$base232" "$d" "$suite"
        f=$suite-$ed.json.gz
        cmp <(gzip -dc "$p/$f") <(gzip -dc "$d/$f")
    done
done
python3 "$p/amizade.py" "$d/estado.so" "$base230" "$d"
for ed in Normal Hard
do
    cmp "$p/amizade-$ed.json" "$d/amizade-$ed.json"
done
```

Para refazer a tabela de origens, use Node.js 24 e a pasta `data` de [Pokémon Showdown no commit fixado](https://github.com/smogon/pokemon-showdown/tree/942cda71d14bf0618bd57991708a2e2734b6daba/data). O leitor confere o tamanho e o identificador Git de `learnsets.ts`, `pokedex.ts` e `moves.ts` antes de importá-los.

```bash
python3 -S "$p/origens.py" "$data" "$d/origens.tsv"
cmp "$p/origens.tsv" "$d/origens.tsv"
```

## Proposta original antes do #228

A [triagem do #223](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/223) encontrou 766 ocorrências em 144 registros. A base dos downloads do #226 preserva as equipes de Dianne e Owen e ainda precisa do ajuste de Metapod. O [alerta #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225) exige as duas ROMs acumuladas, somas, documentação e provas no mesmo PR.

- Dianne, registro 2320. Lanturn não aprende Earthquake. A proposta é usar Muddy Water para atingir os dois adversários sem ferir Claydol numa dupla. O golpe tem fonte em Scarlet e Violet.
- Owen, registro 3055. Os repertórios estão trocados. Para Nidorino, conservar Horn Attack e Leer. Para Nidorina, Scratch e Bite. Ambos mantêm Poison Sting e Double Kick. A [referência histórica do #217](../formas/excecoes.tsv) usa a geração 8, Sword e Shield, para as duas espécies ausentes de Scarlet e Violet.
- Golpes de nível futuro. Na cópia temporária da equipe, usar golpes disponíveis no nível sorteado até que o golpe manual esteja acessível. Respeitar as fontes de máquina, reprodução e forma. Não reescrever os casos históricos sem referência direta nem os conjuntos de Smeargle. Conservar os orçamentos dos rivais do #226 e as equipes de chefes e do PWT.

O teste deve comparar os mesmos sorteios com a versão anterior, inclusive abaixo e acima dos níveis de aprendizado, e conferir os arquivos da raiz de `roms/` com o player.
