# IA 6 · Golpes graduais no primeiro desafio e nos reencontros

**O jogador conseguiu usar um golpe em todas as 48 tentativas com o ajuste.** Na mesma amostra do #221, conseguiu em 38. O total de vitórias passou de 5 para 15. A Normal ainda teve 12 derrotas em 12 tentativas com o inicial sozinho.

[Regra e patches](../../../mods/hoenn/gen1-4-rivais-golpes/README.md) · [48 comparações](duelos.tsv) · [Provas Normal](Normal.zip) · [Provas Hard](Hard.zip) · [Saves de origem](../iniciais/README.md)

| Edição e equipe | Usou golpe no #221 | Usou golpe no ajuste | Venceu no #221 | Venceu no ajuste |
| --- | ---: | ---: | ---: | ---: |
| Normal · inicial | 8/12 | 12/12 | 0/12 | 0/12 |
| Normal · com captura | 8/12 | 12/12 | 2/12 | 7/12 |
| Hard · inicial | 10/12 | 12/12 | 1/12 | 3/12 |
| Hard · com captura | 12/12 | 12/12 | 2/12 | 5/12 |

## O que foi comparado

Em cada edição, Red enfrentou Leaf na Rota 22 e May na Rota 103 com os três iniciais locais, sozinho e com uma captura da rota. Os 24 saves são os mesmos do #222. Esta rodada inclui uma nova passagem completa no #221 para igualar os sorteios com a candidata.

Usei avanço rápido no mGBA, texto FAST e supressão de encontros selvagens durante a caminhada. No gatilho, fixei a semente do sorteio das equipes e suspendi o avanço aleatório por quadro até o anúncio. A partir do anúncio, reativei o avanço e usei o primeiro ou o terceiro golpe, restaurando o mesmo estado entre as duas escolhas. A reserva usou a primeira posição. Os ataques, os atributos e os PS ficaram sob controle do jogo. Duas lutas longas exigiram mais tempo no controlador e terminaram com as sementes originais.

A [tabela](duelos.tsv) informa a semente de cada comparação. A coluna de ação indica uma mensagem de uso de golpe do jogador, registrada em intervalos de 50 quadros. A métrica conta golpes que falharam ou erraram e pode omitir mensagens breves. As duas escolhas de um mesmo encontro compartilham a equipe sorteada. A amostra descreve os saves de Red com essas estratégias. Os resultados de Normal e Hard vieram de sorteios distintos.

Nos ZIPs, cada pasta da tabela contém `base` e `patch`. Os prefixos `a-` e `b-` identificam a primeira e a terceira posição. O JSON conserva os comandos, os times, os PS finais, os indicadores de história e a volta ao campo. Em caso de vitória, o evento avançou. Após derrota, Red voltou ao Centro Pokémon com o desafio pendente.

## Outras etapas e controles

O [ensaio do gerador](gerar.py) iniciou o mGBA em uma cópia do primeiro save de Viridian do #222. Para cada geração, restaurou a mesma memória inicial, preparou um nível de referência 5 ou 40 e chamou a rotina nativa de equipes. Restaurar a memória entre casos eliminou diferenças residuais nos bytes de preenchimento que apareceram em uma primeira execução contínua.

- Foram 157 registros por edição e por nível. Os 55 alvos são 39 registros das regiões e 16 dos portos. Os 102 controles incluem os encontros tardios, os 12 reencontros, homônimos do outro banco, os 16 líderes originais, equipes de Liga, Wally, Eren e Luffy.
- Nas **628 comparações** do #221 com a candidata, os controles ficaram idênticos byte a byte. Nos alvos, o verificador exige a mesma equipe e todos os mesmos bytes de cada Pokémon fora dos golpes, PP e soma de controle. Confere cada posição com a [referência extraída da ROM](referencia.json) e o repertório competitivo original.
- Repeti as 628 gerações com o ajuste de Metapod do #223 e a transferência experimental da Moon-Dream do #224. Todas coincidiram com a candidata dos rivais. A [montagem](compor.py) confere a aplicação em ordens diferentes. O resultado privado começa em `55e184ba` na Normal e `71ee1275` na Hard.
- O teste em C verifica o seletor nos 3.806 endereços de treinador dos dois bancos e confere a remoção de duplicatas. Isso cobre a exclusão de treinadores do PWT. As lutas completas por controle foram as da abertura. O ensaio das demais etapas exercita a criação das equipes, sem refazer a campanha ou as copas.

## Reprodução

Com Python 3.11 ou posterior e um compilador C, execute na raiz

```sh
set -eu
p=Aqui/ia6-kanto/golpes-rivais
python3 -B tools/hoenn/test_gen1_4_rival_moves.py
python3 -BS "$p/conferir_golpes.py" --tsv | diff -u "$p/duelos.tsv" -
```

Para repetir as gerações em um checkout completo, use libmgba-dev 0.10.5, Pillow e a cadeia ARM do [montador](../../../mods/hoenn/gen1-4-rivais-golpes/README.md). O segundo bloco usa a pasta `base221` com os GBAs originais. As saídas de geração são JSON comprimido. A conferência dos duelos usa os registros gravados e dispensa o emulador.

```sh
set -eu
p=Aqui/ia6-kanto/golpes-rivais
d=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/ia5-camaras-e-treino/golpes/estado.c -lmgba -o "$d/estado.so"
python3 -BS mods/hoenn/gen1-4-rivais-golpes/montar_rivais.py "$base221" "$d/patch"
python3 -B "$p/compor.py" "$base221" "$d/joint"
python3 -BS "$p/referencia.py" "$base221" | diff -u "$p/referencia.json" -
for ed in Normal Hard
do
    for tipo in base patch joint
    do
        pasta="$d/$tipo"
        if [ "$tipo" = base ]; then pasta="$base221"; fi
        python3 -BS "$p/gerar.py" "$d/estado.so" "$pasta" "$ed" "$d/$tipo-$ed.gz"
        unzip -p "$p/$ed.zip" "$tipo.json.gz" | gzip -dc > "$d/ref"
        gzip -dc "$d/$tipo-$ed.gz" | cmp - "$d/ref"
    done
done
```
