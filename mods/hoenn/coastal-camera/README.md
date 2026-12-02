# Recifes visíveis dos dois lados da divisa

Patch da IA 3 para Pokémon Journey Gen 1–4 Normal e Hard. A entrada é a ROM da mesma edição com a camada `dex-habitat-hints` do PR #137. Os hashes de entrada, do BPS e da saída estão em [validation.json](validation.json).

| Câmera de origem | Vizinho | Correção |
| --- | --- | --- |
| JourneyAtlasCoast02 | JourneyAtlasSea160 | Exibe o recife do vizinho na faixa lateral acima da costa. |
| JourneyAtlasCoast03 | JourneyAtlasSea461 | Usa o desenho do recife do outro banco na faixa visível. |
| JourneyAtlasCoast21 | JourneyAtlasSea474 | Usa o desenho do recife do outro banco na faixa visível. |
| Route12_Frlg | JourneyAtlasCoast23 | Resolve o recife da costa na faixa que se sobrepõe ao estaleiro. |
| JourneyAtlasCoast25 | JourneyAtlasSea081 | Exibe o recife do vizinho na faixa lateral acima da costa. |

## Aplicar

A partir da raiz do repositório, use Python 3.10 ou superior. O comando identifica a edição pelo SHA-256, verifica o BPS e cria um novo arquivo. Os nomes dos arquivos de entrada e saída são livres.

```sh
python mods/hoenn/coastal-camera/build.py Normal-com-habitats.gba Normal-com-recifes.gba
python mods/hoenn/coastal-camera/build.py Hard-com-habitats.gba Hard-com-recifes.gba
```

Para produzir a mesma saída a partir do código, acrescente `--rebuild`. A compilação de referência usa `arm-none-eabi-gcc` 12.2.1 e GNU binutils 2.40 no PATH. As duas formas de produção foram comparadas byte a byte com cada ROM usada no emulador.

## Alterações na ROM

O ponto de entrada de `DrawMetatileAt` em `0x08135a44` encaminha a coordenada ao [renderizador](source/render.c). As [dez regras](source/rules.inc) associam cada sentido a dois layouts e à posição do vizinho. Dentro do mapa, a rotina usa o desenho original. Na faixa externa, ela consulta o bloco do vizinho e desenha o recife correspondente nas faces indicadas. A água animada continua a usar os tiles carregados pela edição.

Três cópias de bancos secundários atendem quatro layouts. Coast03 e Coast21 usam uma cópia cada. Sea461 e Sea474 compartilham a terceira. Cada cópia reserva quatro tiles livres e reaproveita entradas livres de paleta. Os arquivos de 128 bytes em `source/` contêm os quatro tiles do recife efetivamente carregados em VRAM na divisa Coast03/Sea461. O primeiro tile é `0x1e2` do lado FireRed/LeafGreen e `0x1f8` do lado Hoenn. A compilação lê as cores dos respectivos bancos da ROM de entrada.

A área acrescentada ocupa 47.092 bytes a partir do offset de arquivo `0x1fd8000`. Para integrar sobre outra compilação, a IA 1 precisa resolver novamente os endereços do renderizador, dos layouts e dessa área, e retestar as travessias nas duas edições.

[Travessias, colisões e capturas antes e depois](../../../Aqui/provas-gen1-4/ia3/correcao-cameras/README.md)
