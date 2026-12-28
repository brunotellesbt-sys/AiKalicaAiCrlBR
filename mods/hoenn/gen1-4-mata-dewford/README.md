# Mata de Dewford e Granite Cave

A atualização parte do #358 e produz a Gen 1–4 Normal `24ae6799` e Hard `8b219531`. Veja as [comparações do mGBA](../../../docs/design/mata-dewford/README.md) e os [hashes completos](manifest.json).

## Onde a imagem se quebrava

A Rota 106 acaba na linha 19. A câmera da rota desenhava mar além dessa linha, inclusive debaixo da montanha e das árvores. A câmera de Dewford desenhava mata no mesmo espaço. Na última linha também havia um bloco de mar com colisão em (59, 19), bem abaixo de uma árvore.

No Porymap, o bloco `0x1570` deu lugar a uma copa com colisão, `0x0639`, como a de (60, 19). Essa é a única alteração da grade. O desenho do fundo depende da câmera do jogo. O filtro em [mata.s](mata.s) só trata a faixa sul do layout J22 a partir da linha 20. Nas colunas 27–39, ele continua as faces verticais da encosta. Nas colunas 40–59, desenha a mata do banco compartilhado com Dewford. A partir da coluna 60 começa a conexão real com a cidade. O limite de Surf, os caminhos e as conexões permanecem iguais.

A consulta direta e a projeção do fundo passam pela mesma rotina antes de chamar o filtro de mar do #299. A reserva usada fica entre o fim desse filtro e o código da Sea31. O Continue do #358 já renova a janela salva da 106 e da cidade.

## Reprodução

Use as duas ROMs, SHA256SUMS e Journey-Gen1-4.zip do #358 em uma mesma pasta. A montagem usa Porymap 6.3.1 e GNU Arm Embedded Binutils. A prova usa a biblioteca de tools/rom_hacks/mgba_bridge.c e a bateria de Lilycove das provas do projeto. O roteiro posiciona o jogador no início de cada trecho e usa os comandos do jogo na travessia, na caverna e ao salvar.

```sh
mod=mods/hoenn/gen1-4-mata-dewford
python3 "$mod/montar.py" "$BASE" "$SAIDA"
python3 "$mod/provar.py" "$LIB_MGBA" "$BASE" "$SAIDA/roms" "$PROVAS" Normal
python3 "$mod/provar.py" "$LIB_MGBA" "$BASE" "$SAIDA/roms" "$PROVAS" Hard
python3 tools/hoenn/test_gen1_4_mata_dewford.py
python3 tools/porymap/migrar.py conferir
```
