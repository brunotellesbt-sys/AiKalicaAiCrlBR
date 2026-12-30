# Um só local para o rival de Pallet

[Provas da IA C](../../../Aqui/revisao-ia-c/README.md) · [Comparação](../../../docs/design/revisao-ia-c/README.md) · [ROMs](../../../roms/README.md) · [Hashes](manifest.json)

Aplique esta camada depois de [gen1-4-lendas](../gen1-4-lendas/README.md). A revisão do #363 encontrou o mesmo rival em Pallet e na Rota 19. A antiga rotina de entrada de mapa conferia o inicial e o total, sem consultar a vitória em Pallet.

[local.s](local.s) ocupa o espaço de `ReunionVisibility`, de `0x4ED10C` até `0x4ED18B` inclusive. A função só altera a flag temporária `0x1E`. O grupo e o número dos três mapas são fixos e os números são distintos. O código consulta a variável já usada pelos combates, `0x407F`. A assinatura válida é `0x6D60` nos 13 bits superiores. O bit 0 marca Pallet. O teste ignora os bits de vitória da Rota 107 e da Rota 19.

| Mapa | Posição | Condição de presença com inicial |
| --- | --- | --- |
| Pallet 37.0 | 21,24 | A partir de 19, até a mudança para a Rota 19 |
| Rota 107 0.22 | 1,5 | A partir de 20, outro rival |
| Rota 19 37.37 | 1,16 | A partir de 21 com Pallet vencida |

Nas duas edições, os blocos de presença e aproximação são `32DB/32DA` em J481 (Pallet), `3124/3124` em J23 (Rota 107) e `3340/3341` em J510 (Rota 19). Todos ficam na altura 3, sem colisão do terreno.

Em um retorno tardio, siga a indicação do guia. Se faltar Pallet, o rival espera ali. Após a última vitória, a fala do naufrágio continua na Rota 19. Os dados de batalha, os eventos dos mapas e a gravação de vitórias permanecem os mesmos. A ROM continua com 32 MiB. Nenhum novo campo de bateria ou bloco de RAM.

## Montagem

Na raiz do repositório, use Python 3, Pillow e GNU binutils para ARM. O diretório de entrada contém as duas ROMs e SHA256SUMS do #362. Use um diretório de saída novo.

```sh
python3 mods/hoenn/gen1-4-reencontro-unico/montar.py caminho/roms-base caminho/saida
python3 tools/hoenn/test_gen1_4_reencontro_unico.py
python3 tools/hoenn/gen1_4_stability.py
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
```

A montagem rejeita uma base divergente e qualquer alteração no projeto exportado. Gera ROMs, somas, projeto, manifesto e BPS de ida e volta. O ZIP do Porymap permaneceu idêntico ao publicado. O player aplica a camada por [gen1_4_downloads.py](../../../tools/hoenn/gen1_4_downloads.py).
