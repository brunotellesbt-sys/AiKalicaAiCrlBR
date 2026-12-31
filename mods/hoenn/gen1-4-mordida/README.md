# Gen 1–4 · Pesca e evolução fixa

Aplicar depois de `gen1-4-inicio-cinnabar` do #399. [Manifesto](manifest.json) · [Regra para o jogador](../../../docs/design/mordida/README.md) · [mGBA](../../../Aqui/mordida/README.md).

| Edição | Base | Resultado |
|---|---|---|
| Normal | `2a49eca6` | `5fb94685` |
| Hard | `9b38145c` | `95235909` |

`montar.py` valida a base por SHA-256, altera quatro intervalos e testa os BPS nos dois sentidos. Para reconstruir, execute `python3 mods/hoenn/gen1-4-mordida/montar.py /tmp/base399 /tmp/saida-nova`. A primeira pasta contém as duas ROMs de entrada. A segunda deve ser nova. Com GNU binutils para ARM, `sh mods/hoenn/gen1-4-mordida/compilar.sh` reproduz o hexadecimal de `CODE` a partir de `pesca.s`.

- Em `0x153164`, a verificação de pesca chama `0x1795A0` após validar a tabela de encontros. O código mantém o sorteio inclusivo de 1 a 100 em r6 e chama o ajuste do habitat uma vez. A taxa final tem piso de 34. Duas falhas anteriores elevam uma nova falha a 100.
- A antiga variável `0x404E` agora guarda `0xF1` e `0xF2` para uma ou duas falhas. Os valores anteriores de 0 a 3 equivalem a zero falhas. Uma mordida grava zero. Reservar essa variável para pesca. Não foi alterado o formato do save.
- `JourneyEvolutionRegion` em `0x17959C` retorna a região padrão apenas para condições de evolução. Não lê o contador, não muda a localização do jogador e não reescreve Pokémon existentes. A rotina curta libera o restante dos 64 bytes para a pesca.
- O script compartilhado em `0x3F0549` salta para `0x083F0575`. Os dois textos obsoletos em `0x3F05AF` saíram. A confirmação do golpe permanece. As tabelas de evolução, o mundo no Porymap, as edições Gen 1–9 e as fontes históricas não mudaram.
