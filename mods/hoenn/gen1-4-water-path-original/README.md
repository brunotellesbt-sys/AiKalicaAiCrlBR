# Gen 1–4 · Retorno ao terreno original de Six Island

[Comparações](../../../docs/design/water-path-original/README.md) · [Roteiro no mGBA](../../../Aqui/ia6-kanto/water-path-original/README.md) · [Somas e arquivos](manifest.json)

A montagem começa na versão do #324 (`482f3d5f`). Para obter a referência de terreno, aplica em memória os BPS de volta do #324, #323, #322, #320 e #317. Apenas os dados relativos à extensão de Six Island e à passagem artificial de Water Path são recuperados dessa referência.

- J638 volta a apontar para a grade original de 24 × 30. A tabela de bordas perde somente as três projeções externas que dependiam da extensão.
- J654 recupera 59 células pelo Porymap 6.3.1. Os três metatiles de ponte e seus atributos voltam aos valores anteriores. As grades completas dos dois mapas conferem com a versão anterior ao #317.
- O Big Map do #306 mantém a linha azul até a Rota 72 em ambos os níveis de zoom. Permanecem os eventos do rival, as 13 fachadas, Seven Island, os textos do #318 e a camada da Ilha 5 do #320.

O [Continue](continuar.c) ocupa `0x47AA00–0x47ABFF`, dentro do espaço liberado pela grade de 24 × 40. Antes da rotina do #322, trata as posições afetadas pela retirada do canal e da extensão. A retomada em terra na trilha conserva a posição. Os testes usaram saves convencionais de bateria. Estados instantâneos do emulador não foram avaliados.

A atualização preserva a tabela de projeções do #322, retirando somente as três entradas de Six Island. O Continue chama o código do porto da Ilha 5 em `0x47B900`, que já encaminha para o #320. O Atlas conserva as correções da Rota 97 e de Kindle Road do #324.

## Montagem

Com as duas ROMs e o arquivo SHA256SUMS do #324 em BASE324, use o ambiente de [Porymap](../../../Porymap/README.md) do projeto. Os BPS desta pasta levam da base à nova edição ou de volta à base, conforme o sufixo.

```sh
python3 -B mods/hoenn/gen1-4-water-path-original/montar.py BASE324 SAIDA
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_water_path_original.py'
```

| Edição | SHA-256 |
| --- | --- |
| Normal | `41fb9713d8174a48d91405f48548fbfa620ec35660697139e2c880a3fcc8c1df` |
| Hard | `2c00bbce3abc81112beecfff486f5b74bde1c098b64477312c15bcd3f23a429f` |
