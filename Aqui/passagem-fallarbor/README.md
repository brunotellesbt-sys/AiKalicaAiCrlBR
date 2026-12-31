# Provas da passagem de Fallarbor

[Normal](Normal.zip) e [Hard](Hard.zip) contêm os registros de movimento, capturas a 240 × 160 e baterias de teste. Em `viagem.json`, os campos `rom_sha256` e `parent_sha256` identificam os cartuchos usados. [Mapas inteiros](mapas.zip) reúne 12 vistas por edição antes e depois e os dois relatórios de estabilidade. Os panoramas servem para revisar o desenho. As capturas de passos mostram a câmera durante o jogo.

## Percursos

- A partir de 0.29 (0,17), 11 passos a oeste, 40 ao norte, 101 a leste e 26 ao norte até 37.8 (7,19). Volta na ordem inversa. Cada passo confere a posição, Surf, controle e liberação de memória temporária. SAVE e Continue nos passos 21, 178 e 356. O Atlas mostra a foz em (23,66), a curva em (21,65) e o encontro com o mar em (20,65) nas duas escalas.
- Travessias nos dois sentidos nas saídas sul e leste do porto, nos dois acessos da praia, na curva e na ilhota. No píer, o avatar chega em Surf a (10,18), desembarca em (10,17), sobe até (10,16) e volta à água com Surf.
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
python3 Aqui/provas-gen1-4/ia3/rota114/visao.py /tmp/ponte.so vistas 96.7 96.8 37.8 91.82 91.60 0.19 93.93 94.16 94.28 92.2 92.69 0.29
```

Cada cenário usa uma cópia da bateria de 24 insígnias. A preparação posiciona o avatar e usa Repel. No percurso longo, os dois nadadores estão marcados como enfrentados. No ensaio separado do píer, Surf é equipado na equipe de teste. Os deslocamentos são feitos pelos controles. Esses testes não cobrem uma campanha nova nem o aparelho do jogador.
