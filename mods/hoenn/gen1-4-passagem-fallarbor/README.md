# Curva norte da Rota 114

Base do #400, commit `b8aef0a6`. Aplique esta camada depois de `gen1-4-mordida`. O [manifesto](manifest.json) registra os hashes da base, da saída e de cada BPS de ida e volta.

| ROM do menu | SHA-256 |
|---|---|
| Normal | `d7bfbf186c09a76886ad967edaf8c929a123838f4086c585456038c865c234fd` |
| Hard | `7ba716a0756cb8f1145ca07b1ca462212b0ab682fd32320f38aafdadbf6e85dc` |

## Montagem

Na raiz do repositório, use o [ambiente do Porymap](../../../tools/porymap/README.md) e o compilador ARM. A pasta de entrada deve conter as duas ROMs Gen 1–4 do #400 e o `Journey-Gen1-4.zip` correspondente. Informe uma pasta nova para o resultado.

```sh
python3 mods/hoenn/gen1-4-passagem-fallarbor/montar.py entrada saida
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_passagem_fallarbor.py
```

O primeiro comando confere o projeto anterior e edita as grades no Porymap. A montagem grava as conexões, o objeto lateral, a câmera, o GPS e o Continue. Reexporta o projeto a partir do novo par. Os demais comandos conferem a versão instalada no repositório.

## Compatibilidade

- A foz 96.7 liga 0.29 a 96.8. O canal 96.8 usa as colunas 2 a 6 de 92.2. O retorno por 92.69 foi fechado na junção antiga. Os IDs de mapa foram mantidos.
- A enseada liga 0.19 a 93.93 nas linhas 50 a 58 e a 94.16 nas linhas 59 a 65. O acesso à ilha de 94.28 permanece aberto.
- Em 37.8, 91.82 e 91.60, o casco tem a mesma posição relativa. A cópia lateral aponta para o objeto 6 de 37.8. A linha 19 do porto alimenta a borda de 91.60.
- O Continue conserva casas ainda válidas. Uma posição agora bloqueada na foz volta a (14,9). O fim antigo do canal volta à linha 23, a saída fechada de 92.69 à linha 1 e a borda de 91.60 à linha 2. As vistas antigas das áreas afetadas são descartadas. A balsa também é restaurada antes do primeiro movimento.
- Reservas em [addresses.json](../../../tools/stability/addresses.json). Código em `[0x46DC60,0x46DFFC)` e dados em `[0x4F1E00,0x4F1ECC)`. As chamadas anteriores de câmera, Atlas e Continue estão encadeadas.

[Provas e reprodução](../../../Aqui/passagem-fallarbor/README.md)
