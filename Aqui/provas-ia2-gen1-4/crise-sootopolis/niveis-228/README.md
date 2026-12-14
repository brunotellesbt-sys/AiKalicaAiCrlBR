# IA 2 · Eren e Luffy com níveis próximos

**O controle venceu 8 de 24 lutas na Normal e 4 de 24 na Hard.** As quatro diferenças favoreceram a Normal. Duas ocorreram na Rota 112 contra Eren. As outras foram na Rota 13 e em Water Path contra Luffy. Em 16 pares houve derrota nas duas edições e em quatro houve vitória nas duas.

[Planilha por sorteio](duelos.tsv) · [Somas das provas](SHA256SUMS) · [ROMs do #228 e viagens de campanha](../ilhas-228/README.md)

| Insígnias | Encontro e arquivo das duas edições | Níveis do jogador | Vitórias na Normal | Vitórias na Hard |
| ---: | --- | --- | ---: | ---: |
| 1 | [Eren 1, Rota 4](1551.zip) | 9–10 | 2/3 | 2/3 |
| 2 | [Luffy 1, Rota 106](1557.zip) | 13–14 | 0/3 | 0/3 |
| 5 | [Eren 2, Rota 112](1552.zip) | 18–20 | 3/3 | 1/3 |
| 7 | [Luffy 2, Rota 13](1558.zip) | 21–23 | 2/3 | 1/3 |
| 11 | [Luffy 3, convés do Abandoned Ship](1559.zip) | 25–27 | 0/3 | 0/3 |
| 13 | [Eren 3, Rota 17](1553.zip) | 27–29 | 0/3 | 0/3 |
| 15 | [Luffy 4, Water Path](1560.zip) | 29–31 | 1/3 | 0/3 |
| 20 | [Eren 4, Rota 123](1554.zip) | 34–36 | 0/3 | 0/3 |

## Onde repetir primeiro

Na Rota 106, a última escolha de golpe da equipe na Normal ainda tinha Solrock como alvo nos três sorteios. No convés, a última escolha na Normal teve Snorlax como alvo nas três tentativas. Vale repetir esses dois trechos com outro inicial, trocas deliberadas e itens de cura. A diferença entre as edições também merece um teste maior na Rota 112. Três sorteios e uma estratégia fixa por local deixam em aberto a dificuldade para uma pessoa jogando.

A [partida anterior](../../../IA2-DIARIO-GEN1-4.md) usava Surf cedo. Para conferir o efeito do golpe, repeti os dois primeiros encontros com uma única troca no Mudkip. Substituí Water Gun por Surf com 15 PP na mesma posição em memória. O verificador exige o mesmo grupo antes da troca, o mesmo adversário em cada edição, a nova lista de golpes e a escolha de Surf no primeiro turno. Os 12 duelos adicionais ficam fora dos totais da tabela.

- [Eren 1 com Surf](1551-surf.zip) manteve as mesmas duas vitórias em três tentativas por edição.
- [Luffy 1 com Surf](1557-surf.zip) passou de zero para uma vitória na Normal e permaneceu com zero na Hard. A única mudança ocorreu com Solrock 10 e Lotad 9, na semente 123.

## Como foi feito

Usei mGBA 0.10.5 sem limitador e texto FAST. Cada teste abre uma cópia da mesma bateria de campanha na Normal e na Hard. O script lê as insígnias e as vitórias anteriores, preserva esses dados e atravessa a porta ou a divisa pelos controles. Na sétima insígnia, parte do ZIP Normal A da campanha v11 e usa posicionamento antes da divisa. O registro final só admite o novo bit da vitória se o jogador venceu.

Os níveis são hipóteses de teste. Para controlar a diferença entre o líder e os reservas, o jogo gerou em memória Mudkip e Paras nos dois primeiros marcos. Do quinto em diante, juntei as famílias de Gulpin, Venonat, Ekans e Drifloon e considerei as evoluções por nível. A diferença máxima foi de dois níveis. Cada ensaio começou com PS completos e os golpes da criação. As gravações originais permaneceram intactas. Os oito ensaios partem de momentos distintos e não acompanham o treinamento de uma única equipe.

Para cada uma das sementes 123, 456 e 789, comparei entre Normal e Hard o SHA-256 dos 600 bytes do grupo, os integrantes, os golpes, a origem, as espécies e os níveis adversários. Em Cerulean, os testes iniciais mostraram que preparar a semente antes de limpar o grupo ainda permitia variação na equipe. O teste final reinicia a sequência antes de cada criação nesse local e antes do duelo já na Rota 4. O avanço aleatório por quadro volta no primeiro menu de batalha. A escolha de golpes segue a mesma regra nas duas edições. Não há cura voluntária nem trocas táticas. As listas de comandos mostram as escolhas do controle. Um desmaio pode impedir a execução do ataque escolhido.

## Reprodução

A partir de `crise-sootopolis`, com Python e Pillow, execute `python3 conferir_niveis.py` e `(cd niveis-228 && sha256sum -c SHA256SUMS)`. Os dez ZIPs guardam as 180 telas, as equipes, as entradas e os resultados dos 60 duelos. O [teste negativo](../test_provas.py) rejeita diferenças no grupo, nos níveis adversários ou nos PS do controle de Surf.

Para repetir no emulador, defina `base228` com o caminho absoluto da pasta dos GBAs do #228, conforme o [guia de reconstrução](../../../../mods/hoenn/gen1-4-golpes-manuais/README.md). Use uma cópia separada do repositório. A opção final substitui os arquivos de prova locais somente depois das comparações.

```sh
set -eu
out=$(mktemp -d)
cc -O2 -shared -fPIC ../rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for ed in Normal Hard
do
    for s in 123 456 789
    do
        python3 niveis.py --roms "$base228" "$ed" "$out/campo.so" "$out" "$s"
        python3 niveis.py --roms "$base228" --surf "$ed" "$out/campo.so" "$out" "$s"
    done
done
python3 conferir_niveis.py --empacotar "$out"
```
