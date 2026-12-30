# Preservar o banco gráfico da mochila

A IA A identificou na [issue #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376) que a área aparentemente vazia em 0x1FDA800 pertence ao banco de 16 KiB iniciado em 0x1FD8000. O ponteiro em 0x1FDC204 confirma o uso. A montagem do #379 muda o arquivo `data/tilesets/secondary/s10b9050x1fdc200/tiles.png`.

Este passo reproduz a transferência reservada pela IA A. Preserva os quatro bytes do retorno em 0x10D67C e usa apenas os 544 bytes seguintes da rotina de decoração desativada. Ajusta quatro ponteiros e o literal interno. O banco gráfico volta a coincidir integralmente com o #378. Executar **uma única realocação** sobre o #379. Em integrações com outra camada de realocação, conferir o [manifesto](manifest.json) e reaplicar apenas os passos seguintes sobre o mesmo par.

[Montagem das duas camadas](../gen1-4-visao-surf/README.md) · [Teste do banco e dos dois slots de SAVE](../../../tools/stability/test_monitor.py) · [Normal](../../../Aqui/estabilidade-b/mochila/Normal.zip) · [Hard](../../../Aqui/estabilidade-b/mochila/Hard.zip)

Para repetir as interações, usar `python3 Aqui/mochila/provar.py Normal /tmp/mgba.so base378 roms saida` e repetir com Hard. O teste compara os cinco bolsos após as recompensas da Galactic, o preenchimento e a retirada. Os registros de loja verificam a compra até 999 e a recusa no limite sem cobrar outra vez.
