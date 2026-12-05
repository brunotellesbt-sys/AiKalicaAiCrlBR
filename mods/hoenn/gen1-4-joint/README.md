# Candidata conjunta Gen 1–4

A montagem da parte 2 produz Normal e Hard para a homologação da IA 5. Cada edição reúne a creche, a Pokédex e a Frontier do #143, o protagonista persistente do #150, os recifes e a iluminação do #147, a prisão Galactic, o S.S. Tidal e a praça do #151 e o capítulo de Porygon e Arceus do #153. As entradas são exatamente os GBAs do #154, já na `main` em `6a41a387`. O patch desta pasta acrescenta o capítulo aos dois binários da IA 2. [Manifesto com os hashes completos](validation.json) · [Plano de integração](../../../Aqui/IA1-INTEGRACAO-GEN1-4.md)

A comparação byte a byte com as duas ROMs do #154 localizou as mudanças nos ponteiros de eventos e scripts de dois mapas, o Centro Pokémon de Sootopolis e a Creation Cave, e no espaço livre usado pelo capítulo. Os três intervalos do GBA são `[0x150825c, 0x1508264)`, `[0x150e558, 0x150e560)` e `[0x1ff0000, 0x1ff1066)`. [Provas de jogo e baterias](../../../Aqui/ia5-homologacao/README.md)

## Gerar as ROMs e os símbolos

Na raiz de um checkout desta revisão, execute com Python 3. A pasta de saída deve ser nova.

```sh
python3 mods/hoenn/gen1-4-joint/build.py /tmp/journey-gen1-4
```

A pasta recebe `Pokemon-Journey-Gen1-4-Normal.gba`, `Pokemon-Journey-Gen1-4-Hard.gba` e um arquivo `.elf` com o mesmo nome de cada edição. A ferramenta reconstrói a cadeia até o #154 a partir dos arquivos versionados, confere cada BPS e verifica os 17 intervalos aprovados do Atlas. Quem já tiver as duas ROMs do #154 pode indicar a pasta com `--parents`.

| Edição | SHA-256 do GBA |
| --- | --- |
| Normal | `7c04ba73375454fff65d07d11ee07404458ced2b7a79e5167e4989b0f58acbb3` |
| Hard | `2fa4a9a68e445d24101f0c467317203f9935d76f616cbd9080bd2721b6aef6d8` |

## Remontar o capítulo do #153 no #154

O ELF nativo original corresponde ao preparador do #150 na revisão `4806b2bf`. Os dez layouts dos recifes avançaram `0x168` em relação à primeira câmera costeira. Os eventos do pós-jogo tiveram seus endereços conferidos pelos símbolos do ELF. A rotina das celas deslocou-se `0x118` em relação ao #143, enquanto a tabela de mapas deslocou-se `0x110`. O capítulo de Porygon resolve os eventos originais a partir da tabela desta compilação, em `0x09516c90`. [Preparador do protagonista](../../../tools/hoenn/prepare_persistent_avatar.py) · [Reparos do pós-jogo](../../../tools/hoenn/prepare_gen1_4_postgame_repairs.py)

```sh
python3 mods/hoenn/gen1-4-joint/build.py /tmp/journey-recompilada --rebuild
```

Essa segunda forma remonta os eventos e o texto de Porygon com as ferramentas GNU do host (`as`, `ld`, `nm` e `objcopy`). O #154 fornece o binário de partida e documenta como recompilar a costa e os reparos de campanha. [Montagem do #154](../avatar-coast-campaign/README.md) Os dois caminhos produziram GBAs e ELFs idênticos. O modelo comprimido contém os símbolos e metadados do ELF original. A montagem preenche os segmentos com os bytes de cada edição e acrescenta uma seção para a extensão do cartucho. Os símbolos herdados identificam as rotinas e os mapas originais. Os acréscimos após a linkedição ficam em `.journey.final`. A extração independente com GNU objcopy reproduziu cada GBA integralmente.

```sh
arm-none-eabi-objcopy -O binary /tmp/journey-gen1-4/Pokemon-Journey-Gen1-4-Hard.elf /tmp/journey-elf-hard.gba
cmp /tmp/journey-elf-hard.gba /tmp/journey-gen1-4/Pokemon-Journey-Gen1-4-Hard.gba
```
