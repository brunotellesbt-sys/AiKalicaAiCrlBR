# Surf da Rota 85 até a 94

[Comparações e baterias das duas edições](../../../docs/design/mar-85-94/README.md) · [Blocos do Porymap](grade.tsv) · [SHA-256 das bases e dos BPS](manifest.json) · [Atlas](atlas.png)

O trecho fotografado no fim da 85 ocupa J1490. A posição física original era (1110,696) com 28 × 34 casas. Coast04, J1525, começa em (1129,752). O motor consulta a posição no Atlas físico antes de atravessar a borda. Remover as pedras e acrescentar as conexões sem preencher as 22 linhas intermediárias ainda deixava as duas margens intransponíveis.

## Terreno e gráficos

- J1490 passa a 28 × 56. A grade ocupa 0x126A400. A faixa 23 do índice espacial inclui o retângulo 369, aproveitando os dois bytes de alinhamento anteriores à tabela de intervalos. O nadador, a ilhota, os acessos do norte e as coordenadas de saves anteriores ficam onde estavam.
- O canal parte de x=11–16, vira nove casas para leste e chega em x=20–25. As colunas 1–6 de Coast04 recebem esse canal, com deslocamentos +19 e −19. As células usam 1170 para Surf e 15F9 para o recife. A montagem conserva as conexões anteriores e a ordem de busca.
- J1490 usa o banco de Ever Grande para mostrar as flores da encosta. As seis definições da ilhota usam apenas arte e paletas primárias. A montagem reaproveita suas posições vazias no banco de chegada e confere que nenhuma grade anterior as utiliza. A câmera do canto sudoeste lê o próprio J9, inclusive depois de Continue. O ajuste de desenho alcança apenas o fundo indefinido.
- O Big Map completa a coluna 141 das linhas 89 a 93 em 1× e 2×. O ícone da cidade fica intacto. O GPS da 85 chama o do #408 para os demais mapas. Coast04 passa a exibir o mesmo nome da Sea405, Rota 94. O Continue mantém o tratamento do #407 e renova a janela salva nas proximidades da passagem.

## Reprodução

Usar Porymap 6.3.1, GNU binutils para ARM, Pillow e libmgba-dev. Em `entrada`, reunir o par Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip da revisão `59dc0b93`. Usar pastas novas para a saída e para as provas. Os testes de campo abaixo leem os downloads finais do repositório.

```sh
mod=mods/hoenn/gen1-4-mar-85-94
python3 "$mod/montar.py" entrada saida
for ed in Normal Hard
do
    cmp "saida/roms/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/stability/decisoes.py
python3 -m unittest tools/stability/test_decisoes.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 "$mod/provar.py" /tmp/mgba.so entrada provas
python3 tools/stability/campo_decisoes.py /tmp/mgba.so campo
```
