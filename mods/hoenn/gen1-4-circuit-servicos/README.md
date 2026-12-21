# Circuit Town · Rua ao norte da praça

[Galeria](../../../docs/design/circuit-servicos/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

Siga para o norte entre a casa do Bill e o canal do porto. A calçada passa pela abertura na cerca e chega à rua das quatro portas. Cada apartamento tem dois moradores. As conversas tratam do trabalho no porto, da iluminação da praça, do PC do Bill e dos dois lagos.

| Da esquerda para a direita | Porta na rua | Mapas do grupo 96 | Atendimento ou moradores |
|---|---|---|---|
| Prédio oeste | (5,10) | 102 a 104 | 3 andares, 6 pessoas |
| Centro Pokémon | (14,10) | 99 e 100 | Enfermeira, PC e piso superior |
| Poké Mart | (23,10) | 101 | Balcão de Kanto |
| Prédio leste | (29,10) | 105 a 107 | 3 andares, 6 pessoas |

## Integração com a praça e a B2

A praça não comportava as quatro fachadas sem ocupar a casa, os lagos ou o porto. Por isso a rua usa uma grade contígua de 36 × 18. A conexão norte de 37.44, J516, tem deslocamento 36 e a volta em 96.98, J432, tem deslocamento −36. As duas colunas do passeio passam de x=56–57 para x=20–21. Não há teleporte, outro destino de balsa ou novo ponto no Atlas. O PC, o item em (58,6), Bill e a embarcação mantêm suas posições. A abertura substitui um trecho da cerca e uma árvore, com novas árvores ao longo da rua.

O projeto do Porymap usa J433 a J438 para os apartamentos. Os serviços têm eventos e saídas próprios e usam as plantas de 41.3, 41.4 e 41.7. As fachadas aproveitam o banco da praça com cinco blocos de parede em 0x33A–0x33E. Os interiores e a rua mantêm o ponto 1224 em (83,6) nas duas escalas do Atlas e o nome CIRCUIT TOWN no SAVE. Ao carregar uma partida na faixa da praça, a janela de terreno gravada é recarregada para a cerca antiga não bloquear o caminho.

O Centro registra o destino 43 ao entrar. O retorno usa (14,11) na rua e (7,4) diante da enfermeira. Os 42 registros anteriores continuam na mesma ordem. A exportação do Porymap acompanha os ponteiros nativos das tabelas tanto na base quanto na edição ampliada.

Reservas da camada, com fim exclusivo, em offsets da ROM de 32 MiB.

| Uso | Começo | Fim |
|---|---|---|
| Localização e recarga da vista | 0x4EC380 | 0x4EC488 |
| Novas entradas do grupo 96 | 0x153F188 | 0x153F1B0 |
| Cabeçalhos e plantas | 0x1548300 | 0x1548FD4 |
| Eventos, conexões e retorno | 0x154BE00 | 0x154C790 |

## Reproduzir na raiz do repositório

Use a instalação padrão do [Porymap 6.3.1](../../../tools/porymap/README.md), GNU Arm binutils, Python com Pillow e o desenvolvimento do mGBA. A base é a B2 do #341 em `c838162a`. O montador prepara as tabelas, envia as grades ao editor, aplica as alterações nas duas ROMs e compara a nova exportação com o projeto salvo. O [manifesto](manifest.json) relaciona os arquivos e hashes dos BPS de ida e volta.

```sh
dir=mods/hoenn/gen1-4-circuit-servicos
work=$(mktemp -d)
mkdir "$work/base"
for file in Pokemon-Journey-Gen1-4-{Normal,Hard}.gba SHA256SUMS; do
    git show "c838162a:roms/$file" > "$work/base/$file"
done
git show c838162a:Porymap/Journey-Gen1-4.zip > "$work/base/Journey-Gen1-4.zip"
python3 "$dir/montar.py" "$work/base" "$work/saida"
python3 tools/porymap/migrar.py --roms "$work/saida/roms" --zip "$work/saida/Porymap/Journey-Gen1-4.zip" conferir
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard; do
    cmp "$work/saida/roms/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
    python3 "$dir/provar.py" "$work/mgba.so" "$work/base" roms "$work/provas" "$ed"
done
```

Os testes usam cópias descartáveis das baterias do repositório. O roteiro prepara posições iniciais, HP e a chamada à rotina de derrota. A travessia da praça, as quatro portas, as escadas, as conversas, a compra, a cura e o SAVE usam os botões do emulador. A rotina de derrota foi acionada diretamente, sem combate. O teste do segundo piso do Centro cobre a ida e a volta pela escada. A comunicação entre jogadores ficou fora do teste.

Cada arquivo de provas contém 70 capturas nativas, quatro baterias e o registro de posições, saldo, quantidade de Poké Bolas, HP, localização no Atlas e hashes das ROMs. Use a bateria anterior com a ROM nova para verificar a abertura na cerca após Continue.
