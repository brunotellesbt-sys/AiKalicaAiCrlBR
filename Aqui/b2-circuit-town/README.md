# Circuit Town · Percurso da B2 no mGBA

[Normal](Normal.zip) · [Hard](Hard.zip) · [Comparações](../../docs/design/circuit-town-b2/README.md) · [Roteiro executável](../../mods/hoenn/gen1-4-circuit-atlas/provar.py)

Cada ZIP guarda os PNGs originais, as duas baterias do lado leste e `campo.json` com os hashes e as posições observadas. A esquerda das comparações corresponde ao #340. A direita inclui a B2.

1. Usamos uma bateria de teste em FAST. Preparamos os pontos de partida em (42,8), (51,5) e (64,10), com a treinadora que vigia a divisa já vencida. A travessia, as portas, as viagens e os menus foram operados pelos botões do mGBA.
2. Caminhamos de x=42 até 43 e voltamos para 42. Em cada lado, salvamos, reiniciamos e usamos Continue. Um passo para o norte em x=42 não abriu a faixa. A bateria do #340 também reabriu na vila na versão nova.
3. Abrimos o Atlas nos dois lados, nos dois interiores e após a volta de barco. Conferimos o cursor em 1× e 2×, deslocamos a seleção de um lado ao outro e recentralizamos com SELECT. Ao fechar, a posição de campo permaneceu a mesma. Os registros do Atlas indicam índice do jogador, índice selecionado, x e y do cursor, x e y do jogador e zoom (0 ou 1).
4. Saímos de Sea Cottage em (51,5) e do terminal em (64,10). Embarcamos para Pallet, escolhemos CIRCUIT TOWN na volta e desembarcamos no terminal 76.48 em (16,13). As duas pernas tiveram animação. Voltamos a pé ao cais.

Para repetir com a biblioteca de [mgba_bridge.c](../../tools/rom_hacks/mgba_bridge.c), use a pasta de ROMs do #340 e a dupla da B2.

```sh
for ed in Normal Hard; do
  python3 mods/hoenn/gen1-4-circuit-atlas/provar.py /tmp/mgba.so /tmp/base340/roms roms /tmp/provas "$ed"
done
```

A revisão cobre as transições editadas. A preparação dos pontos iniciais não comprova uma campanha completa.
