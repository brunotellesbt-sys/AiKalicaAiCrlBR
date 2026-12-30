# Itens do trio de Sinnoh na Gen 1–4

A camada parte do [PR #369](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/369) e altera os prêmios da missão Galactic na Normal e na Hard. A [tabela de formas](../../../docs/formas-origin.md) distingue os dois conjuntos oficiais. As novas entregas usam os itens da quarta geração, que nesta campanha também ativam a forma Origin.

| Entrega | Pokémon | Item entregue agora | Item anterior |
|---|---|---|---|
| Eren | Dialga | Adamant Orb (401) | Adamant Crystal (792) |
| Luffy | Palkia | Lustrous Orb (402) | Lustrous Globe (794) |
| Cyrus | Giratina | Griseous Orb (403) | Griseous Core (793) |

A missão entrega um de cada Orb, em vez de entregar o conjunto moderno. Mantivemos os nomes, efeitos e identificadores dos seis itens. Quem já recebeu o conjunto moderno continua com ele. Quem terminou a missão não recebe outra rodada de prêmios. A alteração respeita as etapas de entrega já concluídas. As instruções de verificação de espaço e retorno ao diálogo são as mesmas.

A mochila passa a mostrar MysticTicket (729) e AuroraTicket (730), como nas falas do porto para Navel Rock e Birth Island. Os destinos e controles de embarque não mudaram.

## Montagem

Use uma cópia de `roms/` do #369 com o respectivo `SHA256SUMS`. A saída deve apontar para um diretório novo. Os patches `-volta.bps` recuperam o par do #369. O [manifesto](manifest.json) contém os hashes das duas direções.

```sh
python3 mods/hoenn/gen1-4-itens-galactic/montar.py caminho/roms-369 caminho/saida
python3 -BS tools/hoenn/test_gen1_4_itens_galactic.py
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/gen1_4_stability.py
```

O teste desfaz a camada, recompõe a ROM e confere cada entrega contra o nome da mochila. Restaurar apenas as três mensagens, os três identificadores de recompensa e os dois textos dos bilhetes recupera todos os bytes do par anterior. O ZIP do Porymap exportado após a alteração é idêntico ao do #369.

[Provas no mGBA e revisão dos outros itens](../../../docs/design/itens-galactic/README.md)
