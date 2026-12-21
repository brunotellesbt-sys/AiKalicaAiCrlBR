# Circuit Town · B2

[Divisão das frentes](../../../AVISO-CIRCUIT-TOWN.txt) · [Antes e depois](../../../docs/design/circuit-town-b2/README.md) · [Provas](../../../Aqui/b2-circuit-town/README.md) · [SHA-256](manifest.json)

Aplique `gen1-4-circuit-atlas` após a [B1 do #340](../gen1-4-circuit-town/README.md). As duas ROMs mantêm 32 MiB. A Gen 1–9 e a TESTE ficam fora da montagem.

| Local | Nome ao jogar | Ponto do Atlas |
|---|---|---|
| 37.44, x de 0 a 42 | ROUTE 25 | (79,6), jogador entre x=78 e 80 |
| 37.44, x de 43 a 71 | CIRCUIT TOWN | (83,6) |
| Casa do Bill, 62.0 e terminal, 76.48 | CIRCUIT TOWN | (83,6) |
| Cerulean City, 37.3 | CERULEAN CITY | (76,14), preservado |

O [código](circuit.s) usa 62.0 como chave de consulta da vila. O mapa real, a seção 125 e os destinos de viagem continuam os mesmos. A faixa usa o passo concluído para distinguir 42 → 43 de 43 → 42. Andar na vertical junto à divisa não repete o aviso. O SAVE consulta a mesma divisão. O Atlas inclui o símbolo azul da vila antes da marca branca do cais em ambas as escalas.

O destino em `0x451CEF` tinha 27 referências antes da integração. A viagem mantém a ordem das opções e o mesmo desembarque. A busca nas duas edições não encontrou outra fala ou placa com o nome antigo do porto. A placa da B1 em (48,4) já apresenta Circuit Town e Sea Cottage. A referência a Cerulean Cape e as indicações de Cerulean City permanecem.

## Espaço e compatibilidade

- A montagem verifica os hashes de entrada, as instruções substituídas, os bytes zerados e a ausência de ponteiros para as reservas. O ponto de 12 bytes em `0x4E5E28` ocupa parte da folga deixada pela Rota 97. O código usa 244 bytes em `0x4EC280–0x4EC373`, após os atendentes e antes de `0x4EC488`.
- São 256 bytes reservados e 391 bytes diferentes por ROM contando as substituições e os gráficos. Cada BPS ocupa 580 bytes. As rotinas usam registradores e até 8 bytes de pilha própria por chamada. A faixa e os menus reutilizam as funções do jogo. Não há RAM persistente nova, variável de save ou rotina por quadro.
- No Porymap, apenas `graphics/journey/atlas1.png`, `atlas2.bin` e `atlas2.png` mudam. O marcador cobre 25 pixels em 1× e 100 em 2×. O banco de 1× mantém 282 blocos distintos. O de 2× passa de 723 a 724 no mesmo espaço. O [Atlas dos downloads](atlas.png) é extraído da ROM.
- Preserve a praça, as portas, o PC e os bancos da B1, incluindo `0x154AC00` e `0x154AF00`. O ZIP não altera nenhum outro arquivo. A grade J516, os eventos de Bill e o acesso ao cais permanecem com a B1.

## Reprodução

Use as ROMs de `631a4df` com seu SHA256SUMS como entrada, Python com Pillow e GNU Arm binutils. A camada publicada também permite obter a base com `parent` e reaplicar com `install`.

```sh
python3 mods/hoenn/gen1-4-circuit-atlas/montar.py /tmp/base340/roms /tmp/b2
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_circuit*.py'
```

O montador gera as duas ROMs, as somas, os patches reversíveis, o ZIP e o PNG do Atlas. O projeto final deve conter os mesmos 11.663 arquivos exportados das duas ROMs.
