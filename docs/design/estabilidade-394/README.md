# Batalha 1884 e descoberta dos testes de habitats

O [PR #394](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/394) entrou na main em `96fc20bf`. Os três avisos vieram de duas falhas. A correção fica no código dos testes. As [ROMs de Gen 1–4](../../../roms/SHA256SUMS) continuam iguais às do #387, Normal `a8d264d8` e Hard `df8927e0`.

## Hoenn e Surf

Em [Hoenn (1)](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52966296673/job/163991097211), a descoberta de testes a partir de `tools/hoenn` falhou ao importar `habitats_385`. Game Stability já incluía `tools/stability` no ambiente. Agora o próprio teste localiza essa pasta a partir de seu arquivo. [Sea-routes](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52966296673/job/163997180646) reprovou na etapa que exige o sucesso dos três grupos de Hoenn. Essa exigência continua ativa.

Na raiz, reproduza a importação isolada e execute os dois casos do grupo 1.

```sh
env -u PYTHONPATH python3 -m unittest discover -s tools/hoenn -p test_gen1_4_habitats_385.py -v
```

## Game Stability

O [registro do GitHub](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/52966296720/job/163991097279) mostra a Normal ainda na luta contra Poliwag ao esgotar o prazo. Na reprodução local da sequência original, a Hard também falhou quando Swampert gastou o último PP de Rock Smash contra Psyduck. Poliwag tem Water Absorb. O teste escolhia Surf, que deixava o adversário com a vida cheia, e depois Amnesia.

No ensaio comparativo abaixo, antecipei a luta 1847 na Hard para chegar à 1884 com um PP de Rock Smash. Repeti a batalha a partir do mesmo estado do mGBA com os dois seletores. À esquerda, o seletor anterior usa Surf e esgota o prazo. À direita, o novo escolhe Ice Beam, vence e devolve o controle em Surf em 92.12, posição (22,16).

![Comando escolhido e resultado da batalha](comparacao.png)

[Golpe anterior](antes-golpe.png) · [Golpe atual](depois-golpe.png) · [Fim anterior](antes-fim.png) · [Fim atual](depois-fim.png)

O [roteiro oficial](../../../tools/stability/README.md) conserva a ordem das dez lutas, o limite de 250 iterações, a verificação de vitória e a conferência do progresso após Continue. O novo teste unitário cobre o último PP, a troca de posição dos golpes e o esgotamento de PP.

## Conferência local

Nas duas edições, o roteiro oficial completou 600 travessias em 20 divisas, 20 cancelamentos no porto, 30 aberturas de menu, dez vitórias e cinco ciclos de SAVE e Continue. A verificação de habitats percorreu 108 trajetos por edição. Passaram também os 40 testes de Game Stability e os três testes de condições de evolução do #394.

O [arquivo de provas](provas.zip) contém os relatórios de cada edição e os registros dos testes. Em `low.log`, cada escolha mostra o seletor, o número da chamada de controle, a espécie adversária, o golpe, os quatro PP de Swampert e os bytes 32 a 47 do adversário. Para Poliwag (60), o golpe 57 é Surf e o 58 é Ice Beam. A descoberta local carregou os 1.538 casos de Hoenn. A execução dos três grupos completos fica a cargo do GitHub Actions.
