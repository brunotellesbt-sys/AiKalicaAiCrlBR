# As duas saídas da foz da Rota 114

Base do #400, commit `b8aef0a6`. Aplique esta camada depois de `gen1-4-mordida`. O [manifesto](manifest.json) registra os hashes da base, da saída e de cada BPS de ida e volta.

| ROM do menu | SHA-256 |
|---|---|
| Normal | `20e7de3793e5d2e1dbc6ebdffa3180d1fe116779d871b8085bc531a8a8d9a6c1` |
| Hard | `21f5339bbf753dd7b1bcc1555fe827a08d4f8b0bbfd68fa62aeb6ad5e3172d3f` |

## Montagem

Na raiz do repositório, use o [ambiente do Porymap](../../../tools/porymap/README.md) e o compilador ARM. A pasta de entrada deve conter as duas ROMs Gen 1–4 do #400 e o `Journey-Gen1-4.zip` correspondente. Informe uma pasta nova para o resultado.

```sh
python3 mods/hoenn/gen1-4-passagem-fallarbor/montar.py entrada saida
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_passagem_fallarbor.py
```

O primeiro comando confere o projeto anterior e edita as grades no Porymap. A montagem grava as conexões, o objeto lateral, a câmera e o Continue. Reexporta o projeto a partir do novo par. Os demais comandos conferem a versão instalada no repositório.

## Compatibilidade

- A foz 96.7 mantém 63 × 32 casas e as conexões com a 114 e o canal 96.8. Este continua com 7 × 31 casas e sai em 92.69 a caminho da 115. A única ligação acrescentada é recíproca entre 96.7 e 95.67. As linhas 8 a 15 da foz dão nas linhas 17 a 24 da Sea211. A primeira acompanha a sombra da encosta. O Atlas usa as posições do #400.
- A Rota 104 conserva a entrada das linhas 45 a 49. Retirar a fileira repetida das linhas 50 a 65 deixa visível a original de 93.93 e 94.16. A câmera acompanha a curva até o encontro com o contorno da praia. As grades de 93.93, 94.16 e 94.28 são idênticas às do #400.
- A linha 19 de Cinnabar fornece a vista superior de 91.60. A balsa usa o objeto 6 de 37.8. Ao integrar o #402, conferir se as mudanças da cidade também aparecem nessa borda.
- O Continue limpa a vista antiga e repõe a balsa na lateral. Na foz e no canal, as posições válidas do #400 continuam no lugar. Para saves do primeiro #401, o jogo reposiciona quem ficou sobre terra ou pedras ou dentro de um trecho isolado. [Posições testadas](../../../Aqui/passagem-fallarbor/README.md).
- [Reservas de ROM](../../../tools/stability/addresses.json) em `[0x46DC60,0x46DFF0)` e `[0x4F1E00,0x4F1E84)`. Os pontos de entrada da câmera e do Continue continuam encadeados.
