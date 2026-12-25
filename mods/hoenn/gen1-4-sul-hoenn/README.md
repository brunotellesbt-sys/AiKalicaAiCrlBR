# Surf no sul de Hoenn

Gen 1–4 · [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) `87e2652d` · [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) `ca257193` · [Comparações](../../../docs/design/sul-hoenn/README.md) · [Atlas](atlas.png)

## Três trechos

- **Rota 128 e Ever Grande**. Na primeira foto, o quadrado vermelho está no mar logo acima do traço curto da 128. Retiramos a ligação horizontal criada no #332, entre a direita de J44 e a esquerda de J9. A linha desaparece em 1× e 2×, o GPS retorna à vertical e os recifes fecham as duas pontas. Permanecem a 128, Dive e os acessos a Ever Grande pelo sul e pelo leste.
- **Rota 90**. Entre 94.27 e 94.25 o jogador atravessa J1573, uma coluna com seis passagens. Após o #351, quatro projeções da câmera ainda convertiam o terreno para o banco de Kanto. Isso mostrava flores sobre os recifes. A conversão agora preserva o banco de Hoenn nesses lados. A leitura dos espaços sem bloco (`0x3FF`) desenha água só nessa grade. As bordas norte e sul deixam de mostrar fragmentos quadriculados. O acesso às cavernas continua aberto.
- **Rotas 131 e 130**. Em J319, a partir da posição da terceira foto (29,36), ainda é possível descer até a linha 38. Um recife agora fecha o desvio na linha 39. J263 e J1570 fecham as outras duas pontas. Entre Pacifidlog e Mirage Island, o Atlas mostra o caminho superior. Os cinco mapas da antiga Rota 42 (95.96 e 94.56–59) ficam sem conexões, nome de entrada ou área selecionável própria. Os IDs foram mantidos para ler saves antigos. Os nadadores de 94.56 e 94.58 passam à 131 (39,28) e à 130 (17,26) com seus scripts originais.

## Compatibilidade e montagem

Aplicar depois de `gen1-4-pesca` (#355). O projeto do Porymap e as duas ROMs usam a mesma [grade de alterações](grade.tsv). O [manifesto](manifest.json) contém os hashes da base, dos patches nos dois sentidos e do Atlas. Os blocos reservados para o código e os objetos começam em `0x51FD40` e `0x154C900`.

Ao escolher Continue, um save no desvio retirado reaparece na 131 (29,36). Um save sobre um recife novo volta à água na própria rota ou em Ever Grande. O teste usa oito baterias da base por edição, inclusive uma na passagem da 90 que deve conservar a posição. Use o save do menu do jogo. Estados instantâneos do emulador não passam por essa rotina.

## Reproduzir

Use a raiz do repositório. Em `BASE355`, reúna as duas ROMs Gen 1–4 e o SHA256SUMS de `roms/` do #355, além de `Porymap/Journey-Gen1-4.zip` da mesma revisão, diretamente na pasta. A montagem usa Porymap 6.3.1 e os binutils para ARM. O teste de jogo requer Pillow e a biblioteca de desenvolvimento do mGBA.

```sh
m=mods/hoenn/gen1-4-sul-hoenn
tmp=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$m/montar.py" "$BASE355" "$tmp/final"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_stability.py
PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_sul_hoenn
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "roms/Pokemon-Journey-Gen1-4-$ed.gba" "$tmp/final/roms/Pokemon-Journey-Gen1-4-$ed.gba"
    python3 "$m/provar.py" "$tmp/mgba.so" "$BASE355" roms "$tmp/provas" "$ed"
done
```

Os [testes de conectividade](../../../tools/hoenn/test_gen1_4_sul_hoenn.py) percorrem células livres na altura de Surf, respeitam os deslocamentos das divisas e evitam as posições iniciais de NPCs. Verificam o acesso da foto da 131 até Pacifidlog, a caverna de 94.88 e a costa de Ever Grande. O [roteiro do emulador](provar.py) posiciona o jogador no início de cada trecho, usa texto rápido e repelente e atravessa as divisas com o direcional. O percurso integral entre os destinos foi verificado pela grade. As capturas mostram as passagens e os limites efetivamente testados no mGBA.
