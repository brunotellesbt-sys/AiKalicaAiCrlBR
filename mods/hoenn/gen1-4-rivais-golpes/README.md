# Gen 1–4 · Progressão dos golpes dos rivais

A [distribuição atual](../../../roms/README.md) inclui também o [Harden de Metapod](../gen1-4-golpes-iniciais/README.md) e os [golpes dos treinadores](../gen1-4-golpes-manuais/README.md). Os BPS desta pasta reproduzem a etapa dos rivais sobre o #221. A IA 1 [comparou os 628 casos](../../../Aqui/integracao-ia1-pos-221/README.md) após a integração.

**Incluído nas [duas ROMs da revisão](../../../roms/README.md).** As duas edições começam com golpes de nível. A primeira luta da Rota 22, por exemplo, pode ter um Pidgey de nível 6 com Tackle e Sand Attack. Na campanha do #221 esse Pidgey usava Sky Attack, Double-Edge, Brave Bird e Roost.

Para reconstruir, aplique uma vez o BPS da edição correta em uma cópia do [#221](../gen1-4-escadas-ligas/manifest.json). Guarde o save original e entre por Continue. O ajuste vale ao montar a equipe. Um estado instantâneo já em batalha conserva o repertório antigo.

| Patch | SHA-256 de entrada, início | SHA-256 do resultado |
| --- | --- | --- |
| [Normal](Normal.bps) | `a889b106` | `51239ba9d2a9813686cf383d7f8a5b8c1b6883281c09fc375469d7c2c3d0bd96` |
| [Hard](Hard.bps) | `f2491fe4` | `65899419baf21f06f01563afe3b7827114f9a3c18648e0cdd19067c249c127cd` |

[Hashes completos](manifest.json) · [ROMs desta revisão](../../../roms/README.md) · [96 duelos, controles e testes de equipes](../../../Aqui/ia6-kanto/golpes-rivais/README.md)

## Regra por encontro

O limite vale **por Pokémon**. A posição do encontro na história define a etapa. A regra acompanha a equipe do local nas duas regiões, inclusive quando muda o personagem que interpreta o rival. O duelo opcional de Rustboro tem sua própria etapa. Pular uma luta opcional mantém a etapa prevista no próximo local.

| Golpes competitivos | Kanto | Hoenn | Terceiro rival, por vitórias anteriores |
| --- | --- | --- | --- |
| Nenhum | Laboratório de Oak e primeira Rota 22 | Rota 103 | 0 |
| Até 1 | Cerulean | Rustboro | 1 |
| Até 2 | S.S. Anne | Rota 110 | 2 |
| Até 3 | Pokémon Tower | Rota 119 | 3 |
| Conjunto completo | Silph e segunda Rota 22 | Lilycove | Reencontros após a 19ª, 20ª e 21ª insígnias |

O laboratório está coberto caso o roteiro use seus registros. A campanha testada leva à Rota 22. Nos quatro portos, a ordem das visitas continua livre. A derrota permite repetir a mesma etapa. A regra usa os registros existentes e dispensa dados novos no save.

A [rotina](progressao.c) pede os golpes iniciais ao próprio jogo, com a espécie e o nível sorteados. Nas etapas intermediárias, conserva os primeiros golpes da seleção competitiva até o limite e completa as posições com os golpes naturais mais recentes, sem repetir. O jogo atribui os PP. O algoritmo de decisão, os IVs, os EVs, os itens e os níveis permanecem iguais. A Hard mantém os IVs perfeitos dos oponentes importantes. Ginásios, Liga, chefes, Wally, Eren, Luffy e PWT seguem a seleção original.

## Montagem

O [gerador](montar_rivais.py) confere a entrada, a chamada de atribuição de golpes, o gerador da equipe e a lista dos 57 rivais nativos. O desvio de oito bytes em `0x080873D8` usa a cópia local de TrainerMon em r5 e o ponteiro do treinador em [r7+36]. O código de 724 bytes em `0x084E7000` retorna em `0x080873E0`, antes da regra de Solrock e da aplicação dos atributos. A seleção usa o endereço inteiro do treinador para separar os dois bancos. O estado persistente e os dados das equipes na ROM ficam intactos.

Use Python 3.11 ou mais recente, GCC ARM 12.2.1 e binutils ARM. A variável `base221` aponta para a pasta com as duas entradas chamadas `Pokemon-Journey-Gen1-4-{Normal,Hard}.gba`.

```sh
set -eu
m=mods/hoenn/gen1-4-rivais-golpes
d=$(mktemp -d)
python3 -BS "$m/montar_rivais.py" "$base221" "$d/ajuste"
for arquivo in Normal.bps Hard.bps manifest.json
do
    cmp "$d/ajuste/$arquivo" "$m/$arquivo"
done
python3 -B tools/hoenn/test_gen1_4_rival_moves.py
```

Para integrar com as mudanças do #223 e do #224, use `attach` com as verificações do montador. O BPS isolado exige o #221. O teste da praia usa a geometria privada da IA 4 e fica fora destes arquivos.
