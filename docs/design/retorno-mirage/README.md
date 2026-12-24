# Rotas 90, 129 e 130

À esquerda está a versão do #350. À direita está a correção. Capturas do mGBA com ampliação de 2× sem suavização.

[Detalhes e reprodução](../../../mods/hoenn/gen1-4-retorno-mirage/README.md) · [Originais da Normal](../../../mods/hoenn/gen1-4-retorno-mirage/provas/Normal.zip) · [Originais da Hard](../../../mods/hoenn/gen1-4-retorno-mirage/provas/Hard.zip)

## Rota 90

Na primeira linha, o jogador pode voltar à esquerda pelo braço das cavernas. Na segunda, as pedras fecham o limite sul após a sexta faixa livre.

![Passagem oeste e recife sul na Normal](rota-90.png)

## Rota 129

A saída do sudeste encontra a passagem superior da Rota 90. A linha de pedras abaixo separa as duas saídas.

![Acesso à Rota 90 pela Rota 129 na Normal](rota-129.png)

## Rota 130

Rodney envia Magikarp. O menu aparece no lugar do texto corrompido. A primeira linha mostra a Normal e a segunda mostra a Hard. O nível de Magikarp é sorteado em cada encontro.

![Batalha contra Rodney nas duas edições](rodney.png)

## Prevenção de novos travamentos após o #351

O jogo já incorpora as correções acima. As verificações de publicação mantêm os mesmos arquivos de jogo e a mesma imagem na tela. Os dois riscos têm origens distintas.

| Sintoma | Causa identificada | Proteção |
| --- | --- | --- |
| Texto repetido antes do menu de batalha | A tabela de falas opcionais apontava para uma área usada pelos gráficos dos ginásios. | O #351 eliminou essa leitura das duas rotinas compartilhadas. A verificação das ROMs finais rejeita a reativação acidental dessas leituras. |
| Tela azul ao ampliar o mapa | O zoom solicitava um bloco contíguo de 12.576 bytes. | O #290 separou memória fixa para o estado e o zoom. A verificação confere as chamadas, os endereços, os tamanhos e a saída do mapa. |

O [verificador de publicação](../../../tools/hoenn/gen1_4_stability.py) também lê 1.972 fichas por edição, incluindo os 64 nadadores e os seis pescadores adicionais. Verifica o fim dos nomes, a quantidade de integrantes, o endereço das equipes e os campos de espécie vazios. Se a organização da memória mudar, revise essas referências junto com o código da ROM.

### Resultado no mGBA

Depois da abordagem de Rodney e da vitória, abrimos o mapa, ampliamos e voltamos ao Surf oito vezes em cada edição. A medição percorreu os blocos livres do jogo a cada saída. O jogador voltou à mesma posição e conseguiu se mover.

| Edição | Ciclos | Memória livre após cada saída | Maior bloco livre | Registro |
| --- | ---: | ---: | ---: | --- |
| Normal `2c7c4f98` | 8 | 104.224 bytes | 104.224 bytes | [PNG e run.json](../../../mods/hoenn/gen1-4-retorno-mirage/provas/estabilidade-Normal.zip) |
| Hard `d78df0ee` | 8 | 104.224 bytes | 104.224 bytes | [PNG e run.json](../../../mods/hoenn/gen1-4-retorno-mirage/provas/estabilidade-Hard.zip) |

O roteiro usa a preparação de teste descrita na [montagem](../../../mods/hoenn/gen1-4-retorno-mirage/README.md). O teste de batalha cobre Rodney. A consulta às demais fichas foi feita nos dados das ROMs. Outras cenas, equipes e sessões prolongadas podem revelar problemas diferentes.

### Reproduzir

A partir da raiz, com Pillow e os cabeçalhos de mGBA disponíveis, execute

```sh
python3 tools/hoenn/gen1_4_stability.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_stability.py
tmp=$(mktemp -d)
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 mods/hoenn/gen1-4-retorno-mirage/provar.py "$tmp/mgba.so" roms "$tmp/provas" "$ed" depois 8
done
```
