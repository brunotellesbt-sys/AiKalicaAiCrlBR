# Provas no mGBA

[Normal](Normal.zip) · [Hard](Hard.zip) · [Galeria](../../../docs/design/circuit-inicio/README.md) · [Como reproduzir](../../../mods/hoenn/gen1-4-circuit-inicio/README.md)

Cada arquivo conserva as capturas originais de 240 × 160 pixels, os dados de cada percurso e a bateria de teste criada no apartamento.

- [Partida](partida.py) usa apenas botões desde a abertura, com a sequência de Kanto arquivada em quatro-aberturas até o menu. O percurso inclui a confirmação de Circuit Town, o caminhão, o quarto, a escada antes do inicial, Oak, os presentes do pai, a descida até a rua e a volta ao 3º andar. O jogo é salvo e reaberto pelo Continue. As posições e a origem estão em partida.json.
- [Campo](campo.py) usa cópias da mesma bateria de Lilycove para posicionar a câmera nos trechos editados. O 3º andar de uma partida de outra origem foi capturado nas duas ROMs. Os PNGs desse controle são idênticos. Para comparar o apartamento no PR, o lado direito vem da nova partida em Circuit Town, na mesma posição (4,4).
- As rotinas nativas de leitura, marcação e limpeza foram exercitadas nos seis IDs. A luta completa foi contra Reed. Após a vitória e o Continue, o jogo manteve a marca de Reed. Uma bateria da versão anterior foi carregada na grama da Rota 26. O arquivo campo.json registra as versões, as coordenadas e as seis marcas.
- A galeria usa [antes_depois.py](../../../tools/antes_depois.py) sem recorte. Os pares são antes-menu e opt, antes-terceiro e oak, e os prefixos antes/depois de canal26, canal97, hoenn, pesca e pesca2.
