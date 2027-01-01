# Provas da passagem de Fallarbor

[Normal](Normal.zip) e [Hard](Hard.zip) contêm os registros de movimento, capturas a 240 × 160 e baterias de teste. Em `viagem.json`, os campos `rom_sha256` e `parent_sha256` identificam os cartuchos usados. [Mapas inteiros](mapas.zip) reúne 13 vistas por edição antes e depois e os dois relatórios de estabilidade. Os panoramas servem para revisar o desenho. As capturas de passos mostram a câmera durante o jogo.

## Percursos

- Saída e retorno em 0.29 (0,17). O percurso `norte` vai até Cinnabar em 37.8 (7,19) pela Sea211. São 302 passos por sentido, com SAVE e Continue nos passos 68, 302 e 604. O percurso `sul` usa 96.8 e 92.69 até a Rota 115 em 0.30 (5,35). São 131 passos por sentido, com SAVE e Continue nos passos 117, 131 e 262. A volta percorre as mesmas coordenadas em ordem inversa. Cada passo confere posição, Surf, controle e liberação dos buffers. O teste confere a posição do Atlas em sete pontos com e sem zoom.
- Travessias nos dois sentidos nas saídas sul e leste do porto, na entrada da praia, na foz, na curva e na ilhota. No píer, o avatar chega em Surf a (10,18), desembarca em (10,17), sobe até (10,16) e volta à água com Surf.
- [Saves da primeira versão do #401](primeira.zip) vieram de `62cf6d28`. Cada edição inclui sete pares e um arquivo `posicoes.json` com origem e destino. A posição (14,9) da foz continua válida. No mesmo mapa, (14,6) volta a ser encosta e o Continue coloca o nadador em (5,11). A posição (31,26) em 93.93 volta a ter uma pedra e o nadador retoma em (30,26).
- Seis baterias criadas na base do #400 por edição. Os pares `*-antes.sav` e `*-depois.sav` comprovam a migração, o slot anterior, a posição do ator, a equipe, os cinco bolsos, as flags e as variáveis. Os arquivos `*-retorno.png` mostram o segundo Continue. Para uma partida pessoal, use o arquivo .sav do próprio jogador. Estados rápidos do emulador não foram testados.

## Reprodução

Com a [montagem](../../mods/hoenn/gen1-4-passagem-fallarbor/README.md) e a pasta de entrada do #400, execute da raiz em Linux com libmgba-dev e Pillow. Use uma pasta de saída nova.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/ponte.so
export PYTHONPATH=tools/hoenn:tools/stability
for ed in Normal Hard
do
  python3 mods/hoenn/gen1-4-passagem-fallarbor/viajar.py /tmp/ponte.so entrada roms "$ed" provas
  python3 tools/stability/run.py /tmp/ponte.so "$ed" estabilidade
done
python3 Aqui/provas-gen1-4/ia3/rota114/visao.py /tmp/ponte.so vistas 96.7 96.8 37.8 91.82 91.60 0.19 93.93 94.16 94.28 95.67 95.72 92.69 0.29
```

Cada cenário usa uma cópia da bateria de 24 insígnias. A preparação posiciona o avatar e usa Repel. A bateria de teste marca o nadador 1533 como enfrentado antes do primeiro passo. O comando de viagem usa a base do #400. O teste de regressão também lê os saves da primeira versão do PR. No ensaio separado do píer, Surf é equipado na equipe de teste. Os deslocamentos são feitos pelos controles. Esses testes não cobrem uma campanha nova nem o aparelho do jogador.
