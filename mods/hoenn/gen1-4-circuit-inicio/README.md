# Circuit Town como cidade inicial

[Antes e depois](../../../docs/design/circuit-inicio/README.md) · [Provas de jogo](../../../Aqui/ia6-kanto/circuit-inicio/README.md) · [Manifesto](manifest.json)

A décima opção de Kanto é Circuit Town. O jogador mora no 3º andar do prédio oeste, à esquerda do Centro Pokémon. O caminhão chega em (5,12) e a porta fica em (5,10) na rua norte. O morador que entrega o Electirizer continua no 2º andar do prédio leste.

## Origem e apartamento

- [inicio.py](inicio.py) e [inicio.s](inicio.s) mantêm a ordem das 31 origens salvas. Apenas o índice local 9 de Kanto escolhe a origem 32. O mesmo índice em Sevii ainda corresponde a Knot Isle. A confirmação, o professor, os iniciais e o retorno ao Centro de Circuit Town usam os dados da nova casa.
- A escada do 2º andar continua levando a 96.104. Para a origem 32 o jogo carrega a sala de 96.108, J170. O Porymap recebeu seis blocos em x=11–13 e y=0–1 para a porta do quarto 96.109. A porta à esquerda volta para 96.103. Falar com Oak libera a saída.
- Para os outros jogadores, 96.104 continua usando J435 com os dois moradores do #342. A sala e o quarto aparecem como mapas separados no editor. A rua e os dois prédios originais têm as mesmas grades e eventos da base.

## Faixas de grama e pescadores

[contornos.py](contornos.py) usa as [coordenadas do #336](../gen1-4-ilhotas-surf/ilhas.tsv) para escolher cada quadrante de 8 × 8 pelo contato horizontal, vertical e diagonal com a grama. A troca preserva a espuma na orla. A antiga borda sul 0x31E6 passa a ter o comportamento de areia dos demais contornos. Os 1.888 blocos retocados em 64 mapas conservam a elevação e a colisão. As 97 ilhotas mantêm os 1.210 blocos de grama alta e as tabelas de encontros anteriores. [vista.s](vista.s) aplica as mesmas trocas ao carregar a área de um save anterior.

As únicas seis ilhotas com mais de 180 casas internas livres receberam [pescadores](pescadores.py). Há três casas de areia desimpedidas na direção do olhar. Cada treinador usa uma equipe de pescador da própria edição, com nome, diálogo e vitória próprios.

| Pescador | Mapa | Posição | Área interna | ID | Marca |
|---|---|---|---:|---:|---|
| Reed | 90.39 | (10,21) | 193 | 1967 | 0x1058 |
| Gus | 90.42 | (25,16) | 183 | 1968 | 0x1059 |
| Cole | 91.86 | (6,14) | 209 | 1969 | 0x105A |
| Otis | 92.76 | (27,15) | 209 | 1970 | 0x105B |
| Len | 93.87 | (13,13) | 196 | 1971 | 0x105C |
| Dale | 95.27 | (8,20) | 183 | 1972 | 0x105D |

## Reprodução sobre o PR #343

Use Porymap 6.3.1, GNU Arm binutils, Python com Pillow e libmgba-dev. Os BPS de ida e volta têm hashes no manifesto. Os scripts de prova escrevem somente na pasta temporária. Execute na raiz com Bash.

```bash
set -e
python3 tools/porymap/instalar.py
dir=mods/hoenn/gen1-4-circuit-inicio
proof=Aqui/ia6-kanto/circuit-inicio
work=$(mktemp -d)
mkdir "$work/base"
for file in Pokemon-Journey-Gen1-4-{Normal,Hard}.gba SHA256SUMS; do
    git show "05aca4ea:roms/$file" > "$work/base/$file"
done
git show 05aca4ea:Porymap/Journey-Gen1-4.zip > "$work/base/Journey-Gen1-4.zip"
python3 "$dir/montar.py" "$work/base" "$work/saida"
cmp "$work/saida/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "$work/saida/roms/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
    for script in partida campo; do
        python3 "$proof/$script.py" "$work/mgba.so" "$work/base" roms "$work/provas" "$ed"
    done
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
(cd tools/hoenn && python3 -m unittest test_gen1_4_circuit_inicio test_gen1_4_ilhotas_surf test_gen1_4_circuit_town test_gen1_4_circuit_atlas)
```
