# Gen 1–4 · Retorno ao terreno original de Six Island

[Comparações](../../../docs/design/water-path-original/README.md) · [Roteiro no mGBA](../../../Aqui/ia6-kanto/water-path-original/README.md) · [Somas e arquivos](manifest.json)

A montagem começa na versão do #320 (`eb0797e4`). Para obter a referência de terreno, aplica em memória os BPS de volta do #320 e do #317. Apenas os dados relativos à extensão de Six Island e à passagem artificial de Water Path são recuperados dessa referência.

- J638 volta a apontar para a grade original de 24 × 30. A tabela de bordas perde somente as três projeções externas que dependiam da extensão.
- J654 recupera 59 células pelo Porymap 6.3.1. Os três metatiles de ponte e seus atributos voltam aos valores anteriores. As grades completas dos dois mapas conferem com a versão anterior ao #317.
- O Big Map do #306 mantém a linha azul até a Rota 72 em ambos os níveis de zoom. Permanecem os eventos do rival, as 13 fachadas, Seven Island, os textos do #318 e a camada da Ilha 5 do #320.

O [Continue](continuar.c) ocupa `0x47AA00–0x47ABFF`, dentro do espaço liberado pela grade de 24 × 40. Antes da rotina do #320, trata as posições afetadas pela retirada do canal e da extensão. A retomada em terra na trilha conserva a posição. Os testes usaram saves convencionais de bateria. Estados instantâneos do emulador não foram avaliados.

## Montagem

Com as duas ROMs e o arquivo SHA256SUMS do #320 em BASE320, use o ambiente de [Porymap](../../../Porymap/README.md) do projeto. Os BPS desta pasta levam da base à nova edição ou de volta à base, conforme o sufixo.

```sh
python3 -B mods/hoenn/gen1-4-water-path-original/montar.py BASE320 SAIDA
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_water_path_original.py'
```

| Edição | SHA-256 |
| --- | --- |
| Normal | `744b04d12552b9ad872a8f9d5dce3ce6a8dbe99cbe28984e154f18166506e59d` |
| Hard | `b9ac0728d9c08d04bc2d5a34dd4ef3dac27d7cbba7d4eeeb2e49f2e4d96954d3` |
