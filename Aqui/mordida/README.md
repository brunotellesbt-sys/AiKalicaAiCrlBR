# Apoio A · Provas de pesca e evoluções

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparações](../../docs/design/mordida/README.md) · [Fontes e BPS](../../mods/hoenn/gen1-4-mordida/README.md)

Cada ZIP contém os PNGs originais, `resumo.json` com hashes e resultados e `depois/duas.sav`, uma cópia de teste após a segunda falha. A base é o #399, commit `27642709`. Foram usados mGBA 0.10.5 e texto rápido. Nenhum save pessoal foi modificado.

| Verificação nas duas edições | Resultado |
|---|---|
| Terceiro lançamento com a mesma semente adversa na foz, mapa 96.7, posição (23,15) | Na base, três falhas com cada vara. Na nova ROM, duas falhas e uma mordida com cada uma. Um toque em A inicia a sequência de batalha. |
| Old Rod → Good Rod → salvar no menu → reiniciar → Continue → Super Rod | O contador voltou com duas falhas. A Super Rod deu mordida e o contador voltou a zero. |
| Taxa baixa com sorteios conhecidos | 35 falhou, 34 mordeu e zerou a série. Após mais duas falhas, 100 mordeu e o próximo 35 voltou a falhar. |
| Laboratórios de Pallet e Littleroot | O tutor oferece o golpe imediatamente. Recusar com B devolve o controle sem alterar a variável. |
| Seis destinos de evolução | Com opções antigas simuladas, a base retornou os destinos regionais. A correção retornou os seis destinos comuns. |
| Quatro evoluções sem item e 14 com item | Conferidos níveis 35 e 36, nível 29 equipado, nível 30 sem item e nível 30 equipado, conforme o grupo. |

## Como reproduzir

Use a raiz do repositório, Python com Pillow, libmgba e seu pacote de desenvolvimento. Coloque o par original do #399 na pasta indicada em `BASE` e o par desta camada em `roms/`. Use uma pasta de saída nova.

```sh
gcc -O2 -fPIC -shared Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o /tmp/mgba.so
BASE=/tmp/base399
python3 Aqui/mordida/provar_mordida.py /tmp/mgba.so "$BASE" /tmp/prova-mordida
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_mordida.py
```

O roteiro prepara o mapa, a mochila, o registro da vara e uma variável legada em cópias descartáveis. Fixa a semente antes de SELECT para reproduzir a falha, sem forçar o resultado da pesca. A troca da vara usa o campo de registro na RAM. O jogo executa os lançamentos, diálogos, batalhas até o menu de ações e a gravação pelo menu. O teste da taxa e a consulta de destinos usam as rotinas nativas em memória. Estes últimos verificam o resultado calculado pelo jogo, sem repetir as animações de cada evolução. A prova cobre uma foz e os dois laboratórios. Não é uma jornada completa nem uma estimativa estatística.
