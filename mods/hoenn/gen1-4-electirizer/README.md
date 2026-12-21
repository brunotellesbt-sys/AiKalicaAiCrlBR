# Electirizer em Circuit Town

Na rua ao norte da casa de Bill, entre no prédio à direita do Poké Mart. Suba uma vez e fale com o morador à esquerda, perto da planta. Ele conta a história do apagão e oferece um Electirizer. Se a mochila estiver cheia, libere espaço e volte. Depois da entrega, ele explica como evoluir Electabuzz.

O evento reutiliza o morador 2 em (2,6) de CircuitTownEastApartments2F, mapa 96.106. A chamada ao script começa em `0x154C630`. A reserva da conversa é `[0x154C790, 0x154C900)`. O comando nativo entrega uma unidade do item 230. A flag permanente `0x03D` só é marcada após sucesso. Nenhuma posição, porta, aparência, flag de visibilidade ou referência de evento mudou. A exportação dos mapas é idêntica ao ZIP do #342.

A evolução já existe nas duas ROMs. A tabela em `0xB1B84C` define subida de nível com mínimo 30 e destino 466, Electivire. A condição em `0xB1B864` exige segurar o item 230. Não é preciso trocar com outro jogador.

## Reproduzir

A pasta de entrada deve conter as duas ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip do #342, commit `e2747548`. Execute da raiz com uma pasta de saída nova.

```sh
dir=mods/hoenn/gen1-4-electirizer
python3 "$dir/montar.py" /caminho/base342 /caminho/saida
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o /tmp/circuit-mgba.so -lmgba
python3 "$dir/provar.py" /tmp/circuit-mgba.so /caminho/base342 /caminho/saida/roms /caminho/provas
```

[Galeria](../../../docs/design/electirizer/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip)

O roteiro usa uma cópia do save e posiciona o jogador diante do morador. Na verificação de falta de espaço, outra cópia recebe o bolso cheio e depois uma vaga. A entrega, as conversas, o SAVE e o Continue usam os comandos do jogo. Os pares em `prova.json` registram a quantidade do item e a flag de entrega. A evolução foi conferida na tabela compilada, sem executar uma batalha.
