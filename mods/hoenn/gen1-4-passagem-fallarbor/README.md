# As duas saídas da foz da Rota 114

Base do #404, commit `ec7e7bf5`. Aplique esta camada depois de `gen1-4-surf-403`. O [manifesto](manifest.json) registra os hashes da base, da saída e de cada BPS de ida e volta.

| ROM do menu | SHA-256 |
|---|---|
| Normal | `a8a34ef0fd3962e7fd696390e0a6d234a6f3113ce84cb8a13b5587c27b828d85` |
| Hard | `b970971a28482f3ae45a53091f065152322142e100668a66e6d4ce5470b32fd4` |

## Montagem

Na raiz do repositório, use o [ambiente do Porymap](../../../tools/porymap/README.md) e o compilador ARM. A pasta de entrada deve conter as duas ROMs Gen 1–4 do #404 e o `Journey-Gen1-4.zip` correspondente. Informe uma pasta nova para o resultado.

```sh
python3 mods/hoenn/gen1-4-passagem-fallarbor/montar.py entrada saida
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_passagem_fallarbor.py
```

O primeiro comando confere o projeto anterior e edita as grades no Porymap. A montagem grava as conexões, o objeto lateral, a câmera e o Continue. Reexporta o projeto a partir do novo par. Os demais comandos conferem a versão instalada no repositório.

## Compatibilidade

- A foz 96.7 mantém 63 × 32 casas e as conexões com a 114 e o canal 96.8. Este continua com 7 × 31 casas e sai em 92.69 a caminho da 115. A única ligação acrescentada é recíproca entre 96.7 e 95.67. As linhas 8 a 15 da foz dão nas linhas 17 a 24 da Sea211. A primeira acompanha a sombra da encosta. O Atlas usa as posições do #404.
- As três quinas da foz ocupam água que já tinha colisão. A última pedra do canal acompanha a coluna 6 até a curva da Coast15. A saída de quatro casas para a costa permanece livre.
- A 104 conserva as cinco saídas das linhas 45 a 49. A fileira de 93.93 e 94.16 segue até a curva da linha 67. A câmera mantém os cantos da 105 alinhados com a costa e limita a repetição de pedras a uma coluna ao sul da entrada da 115. As grades de 93.93, 94.16, 94.28, 94.79, 92.69, 105 e 115 permanecem iguais às do #404.
- A vista superior de 91.60 usa a linha 19 da Cinnabar do #402, inclusive os blocos 20 e 21. A balsa usa o objeto 6 de 37.8.
- O Continue limpa a vista antiga e repõe a balsa na lateral. Na foz e no canal, as posições válidas do #404 continuam no lugar. Para saves do primeiro #401, o jogo reposiciona quem ficou sobre terra ou pedras ou dentro de um trecho isolado. [Posições testadas](../../../Aqui/passagem-fallarbor/README.md).
- [Reservas de ROM](../../../tools/stability/addresses.json) em `[0x46DC60,0x46DF6C)` e `[0x4F1E00,0x4F1FBC)`. Os pontos de entrada da câmera e do Continue continuam encadeados.
