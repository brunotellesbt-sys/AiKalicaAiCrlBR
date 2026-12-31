# Gen 1–4 · Fósseis de Hisui no PR #398

Aplicar depois de [famílias](../gen1-4-familias-385/README.md). O primeiro argumento aponta para a pasta das ROMs intermediárias do commit `1e5bd2d`. O segundo recebe as ROMs finais, os quatro BPS e o [manifesto](manifest.json).

```sh
python3 mods/hoenn/gen1-4-fosseis-hisui/montar.py /tmp/familias /tmp/fosseis
python3 -B tools/hoenn/test_gen1_4_fosseis_hisui.py
```

- A tabela de itens mantém o tamanho. Os registros vazios 686–689 recebem as propriedades do Helix Fossil, com nomes, descrições e desenhos próprios de 24 × 24. Os quatro ficam em Items e admitem 999 unidades cada.
- O museu preserva as 15 receitas originais e o filtro de geração. Para as quatro adicionais, o menu consulta a mochila. Os IDs de espécie são 993, 995, 998 e 999. A rotina de restauração continua responsável por verificar e consumir o item e entregar o Pokémon.
- As áreas de ROM `[0x4E94B0, 0x4E9800)` e `[0x4E9BE0, 0x4E9F80)` e os registros dos itens estão no [registro de endereços](../../../tools/stability/addresses.json).
- Na tabela de encontros em `0x8EF034`, as chaves 58, 59, 100, 101, 211, 215 e 461 passam a sortear só as formas comuns nas três fases. Qwilfish comum permanece Qwilfish nas fases avançadas. As evoluções dos exemplares restaurados ou já capturados seguem as regras do #398.
- A região em `FOSSILS` documenta a futura entrega. Preservar a divisão de Kanto e Hoenn até a escolha dos locais. Nenhuma loja, recompensa, posição ou personagem foi criado.

[Guia e imagens](../../../docs/design/fosseis-hisui/README.md) · [Prova com mGBA](../../../Aqui/fosseis-hisui/README.md)
