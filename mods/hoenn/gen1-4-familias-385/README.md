# Gen 1–4 · Famílias do #398

Aplique esta camada depois de [pedras-385](../gen1-4-pedras-385/README.md). Os arquivos de entrada são as duas ROMs do #396, na pasta indicada como primeiro argumento. Use uma pasta de saída separada.

```sh
python3 mods/hoenn/gen1-4-familias-385/montar.py /tmp/base-396 /tmp/familias
python3 -B tools/hoenn/test_gen1_4_familias_385.py
```

O [manifesto](manifest.json) identifica as entradas, saídas e os BPS de ida e volta. A regressão compara a montagem direta e a aplicação do BPS, desfaz a camada e exige a base idêntica byte por byte.

- Os seis pontos do seletor de evolução usam uma lista de 16 IDs internos para 15 destinos, incluindo as duas formas de Dudunsparce. Os demais IDs seguem o filtro original. O limite geral de 493 permanece.
- O intervalo de ROM de `0x4EAD80` até `0x4EAE00` exclusivo guarda o seletor e a lista de golpes de Stantler. A partir de `0x4EADC0`, a lista mantém Take Down e insere Psyshield Bash no mesmo nível.
- A rotina `JourneyAquaticSpecies` conserva as verificações dos tipos e as nove exceções antigas. Somente os IDs 986 e 1405 foram acrescentados. Os grupos de encontros, mapas, marcadores de AREA e o projeto Porymap permanecem iguais.
- A assinatura dessa rotina e a reserva do seletor ficam em [addresses.json](../../../tools/stability/addresses.json). O teste negativo da mochila transplanta apenas o banco gráfico antigo para a ROM atual, isolando o defeito que deve detectar.

[Guia das evoluções](../../../docs/design/familias-385/README.md) · [Provas no mGBA](../../../Aqui/familias-a-385/README.md)
