# Mochila · Limite de 999 por item

Aplicar depois de `gen1-4-cameras-376` (#378). [Provas](../../../Aqui/mochila/README.md) · [Galeria](../../../docs/design/mochila/README.md) · [Hashes das duas direções](manifest.json).

A consulta de espaço e a aquisição da campanha usam a soma das pilhas do tipo solicitado. A compra ou entrega precisa caber por inteiro. Cada novo tipo usa uma posição. Os cinco bolsos comportam todo o catálogo simultaneamente.

| Bolso | Tipos com nome na ROM | Posições nativas |
|---|---:|---:|
| Itens | 596 | 620 |
| Bolas | 28 | 32 |
| TMs e HMs | 104 | 110 |
| Frutas | 68 | 80 |
| Itens importantes | 75 | 96 |

Um bolso com todas as posições ocupadas só é possível com duplicatas antigas. Para entregar um item novo, `compactLegacy` reúne duas pilhas do mesmo tipo. Prefere um par de até 999. Se todos os pares ultrapassarem esse valor, preserva o menor saldo combinado que cabe nos controles do jogo. Um estoque antigo acima de 999 continua disponível para consumo e bloqueia novos acréscimos daquele tipo. Não há armazenamento extra, alteração do formato de save ou mudança na mochila da Pirâmide e no PC.

## Montagem

O código Thumb em [mochila.c](mochila.c) ocupa 544 bytes a partir de `0x1FDA800`. Os adaptadores aproveitam a antiga consulta em `0x167E34`. A chamada de aquisição em `0x1686F4` vem depois da seleção da Pirâmide. Os outros pontos ajustam a exibição e os seletores para saldos antigos. O montador verifica o hash de entrada, o catálogo, a área livre e as chamadas substituídas. Os patches de volta recuperam a ROM de origem.

Com GCC Arm Embedded 12.2 e binutils para ARM, na raiz do projeto, use uma pasta nova para a saída.

```sh
python3 mods/hoenn/gen1-4-mochila/montar.py caminho/roms-378 caminho/saida
python3 -BS tools/hoenn/test_gen1_4_mochila.py
python3 -BS tools/hoenn/gen1_4_downloads.py
python3 -BS tools/hoenn/gen1_4_stability.py
```
