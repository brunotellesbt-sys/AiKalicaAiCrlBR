# Revisão dos 73 registros de treinadores

**[Atualização após o #371](../quarto/README.md)** · Nove integrantes passam a conservar a alternativa no nível de liberação do golpe histórico. A tabela abaixo descreve a montagem original do #371.

[Decisão por ocorrência](decisoes.tsv) · [Limites e alternativas](../../../../mods/hoenn/gen1-4-niveis-legado/niveis.tsv) · [Antes e depois](../../../../docs/design/niveis-legado/README.md)

A lista tinha **384 ocorrências por edição**. A mesma combinação pode aparecer em vários níveis. Cada linha registra o número do treinador, posição na equipe, nível do jogador e do adversário, origem do golpe e decisão. A tabela de decisões é comum a Normal e Hard. Os arquivos brutos das duas ROMs ficam separados.

| Decisão | Quantidade | Critério |
| --- | ---: | --- |
| Trocar abaixo do nível | 39 | O golpe só aparece na referência histórica em nível superior ao sorteado. A alternativa é compatível por máquina ou tutor. |
| Preservar por nível | 266 | A espécie ou uma pré-evolução já atingiu o nível da fonte histórica. |
| Preservar por Sketch | 60 | Smeargle copiou e usou os 16 golpes, inclusive Dizzy Punch. |
| Preservar pela evolução | 17 | Victreebel pode receber Acid, Stun Spore, Wrap e Slam de sua linhagem. A regra de Nicolas no nível 47 continua valendo. |
| Preservar como transferência | 2 | Starmie de Paul, registro 3052 no nível 37 ou 99, tem Bubble Beam com marca `7V`. A fonte não fixa um nível. |

O verificador anterior consulta só o repertório direto. Ele ainda sinaliza as 345 ocorrências mantidas. A nova classificação explica cada uma sem desligar a consulta. A marca de transferência de Starmie indica uma origem histórica. Não demonstramos uma transferência jogável em Journey. Uma origem nas gerações anteriores também não garante que o golpe esteja disponível em Scarlet e Violet.

## Como decidir

Usamos a primeira fonte explícita por nível na ordem da [tabela de origens](../manuais/origens.tsv), da geração mais recente para a mais antiga. Por exemplo, para Magnemite com Sonic Boom, `8V` registra transferência e `7L17` indica aprendizado no nível 17. Para Victreebel usamos o menor nível na [linhagem de geração 9](../manuais/linhagem-248.tsv), incluindo o nível 47 de Bellsprout para Slam. A regra de troca vale só para os registros identificados e para o nível do próprio adversário.

Em cada versão, o mGBA recria as equipes dos 1.740 registros nos níveis 6, 40 e 100 do jogador. As 39 trocas atingem 32 registros e 15 combinações de espécie e golpe. Foram 36 no primeiro cenário e três no segundo. O cenário no nível 100 permaneceu igual.

A varredura adicional fixa um sorteio por treinador e varia o nível do jogador de 1 a 100 para os 73 registros. Nessas 7.300 equipes por edição, há 559 substituições em 18 combinações. O total inclui repetições e não deve ser somado à primeira amostra. O verificador compara cada integrante, nível, posição, golpe e PP nas duas montagens, confirma que o golpe original volta a aparecer e procura golpes repetidos ou perda de todos os ataques de dano. Outros sorteios não foram esgotados.

## Efeitos observados nas duas edições

[Normal](interacoes-Normal.json) · [Hard](interacoes-Hard.json)

Os 19 cenários partem de uma batalha controlada e medem HP, estágios e PP depois do turno. Os valores de HP abaixo usam máximo de 500.

| Ação | Resultado |
| --- | --- |
| Fire Punch | Rough Skin descontou 62 HP e Rocky Helmet, 83. Juntos descontaram 145. Punching Glove e Magic Guard evitaram o dano ao usuário, cada um em seu teste. |
| Surf | Pressure cobrou dois PP. Water Absorb curou 125 HP. Mold Breaker permitiu dano e Ability Shield restaurou a absorção. |
| Bulldoze | A velocidade caiu um estágio. Clear Body, Covert Cloak e Shield Dust impediram a queda sem bloquear o dano. |
| Round e Aura Sphere | Soundproof bloqueou Round. Bulletproof bloqueou Aura Sphere. Os controles sem as imunidades sofreram dano. |

**Sketch.** Sem golpe anterior, Sketch falhou. Após um Growl real, Smeargle copiou Growl. Para testar separadamente os 16 golpes, o roteiro troca apenas a identificação do último golpe do alvo na memória do turno anterior. Depois confere a cópia e os PP tanto em batalha quanto na equipe. No turno seguinte, o jogador escolhe o golpe copiado pelo menu, com precisão do usuário aumentada para o teste. Há controles de Protect contra Tackle, Fake Out fora do primeiro turno, recuo de Double-Edge, desmaio por Self-Destruct e duração de Fly, Dig, Dive e Bounce. Isso isola o mecanismo de cópia e o uso subsequente. O teste não simula 16 encontros completos com os respectivos doadores nem a montagem de quatro cópias consecutivas no mesmo Smeargle.

**Evoluções.** A rotina nativa compara dez espécies com oito pedras, incluindo 15 resultados positivos e 65 incompatibilidades. Um caso percorre a bolsa, a animação, a recusa de Leaf Storm e o Continue. Weepinbell no nível 54 foi preparado com os quatro golpes da linhagem. Após a evolução a Victreebel, os quatro golpes e PP permaneceram, a Leaf Stone foi consumida e a Water Stone ficou na bolsa. Esse ensaio comprova retenção. Os limites de aprendizado vêm das fontes, sem simular uma campanha para cada nível.

## Reproduzir

Conferência dos registros guardados, só com a biblioteca padrão de Python.

```bash
python3 tools/hoenn/test_gen1_4_niveis_legado.py
```

Para repetir no mGBA com Pillow, libmgba-dev e compilador C, execute na raiz. Os scripts recuperam as duas versões da ROM por BPS e trabalham em cópias dos saves de 24 insígnias.

```bash
set -eu
d=Aqui/ia5-camaras-e-treino/golpes/legado
out=$(mktemp -d)
cc -O2 -shared -fPIC "$d/../estado.c" -o "$out/estado.so" -lmgba
for ed in Normal Hard; do
  python3 -B "$d/ensaiar_legado.py" "$out/estado.so" "$ed" "$out"
done
python3 -B "$d/interacoes.py" "$out/estado.so" "$out"
python3 -BS "$d/conferir_legado.py" "$out"
python3 tools/antes_depois.py "$out/comparacao.png" --par "$out/antes-Normal.png" "$out/depois-Normal.png"
```
