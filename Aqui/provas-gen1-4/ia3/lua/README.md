# IA 3 · De Lavender à praia de Moon-Dream

**Seguimento no #230.** A [IA 1 testou a transferência em cópias com índices nativos](../../../integracao-ia1-pos-228/README.md). Passaram as duas edições no GPS, nas diagonais, no habitat e na AREA. As reservas de teste mantêm a v13 fora da publicação.

**Gen 1–4 Normal e Hard, ensaio privado em 13/12/2026.** O caminho sai do porto, sobe por Sea000, vira para leste e termina em frente à caverna. A saída norte permanece fechada na v12 das campanhas do #210 e do #215.

| Na campanha, olhando para o norte | Durante a travessia na v13 | Atlas ampliado na curva |
| --- | --- | --- |
| ![Recifes na frente do jogador](capturas/antes.png) | ![Surf entre as mesmas margens](capturas/travessia-up.png) | ![Curva a leste de Lavender](capturas/curva-atlas-2x.png) |

## O que foi compilado

A [camada de fonte](../../../../tools/hoenn/prepare_lunar_beach.py) parte da [v12 dos pilotos](../pilotos/README.md) e exige o marcador original. A terceira curva evita tanto o detalhe de costa em (96,35) quanto a passagem colada em Scene000. Mantém o porto em (96,37) e acrescenta sete pontos de mar livre em 1× e 2×.

| Linha do Atlas | Novas colunas azuis |
| --- | --- |
| 36 | 96 e 97 |
| 35 | 97, 98 e 99 |
| 34 e 33 | 99 |

O novo mapa 96.6 começa em (761,241). Usa 53 × 56 casas, com 336 casas de canal e mais seis para desembarque. Os 2.968 blocos coincidem com o [piloto da IA 4](../../ia4/lavender/piloto/README.md). A montanha de 81 peças usa Cave01 e deixa 161 casas de areia. A porta (34,19) corresponde ao ponto (99,32). Sea000 conserva a ligação sul com Coast07 e a nadadora 63. Os deslocamentos da ligação nova são −7 ao norte e +7 ao sul. A tabela normal do motor desenha a água nas diagonais sem liberar a passagem pelos recifes.

**Diferença ainda aberta na margem leste.** Na ilha ampliada do #207, 22 casas de areia correspondem a (100,31) e 29 a (100,32). Esses dois pontos ainda são mar no desenho do Atlas. O GPS acompanha a posição física nos dois níveis de zoom. Conservei o desenho anterior fora dos sete pontos autorizados. A integração precisa decidir entre estender a representação da costa ou rever o contorno com a IA 4. Não deslocar o cursor, a porta ou o acesso para esconder a diferença.

| Areia e porta | Limite leste em 2× | AREA na Hard |
| --- | --- | --- |
| ![Saída na areia](capturas/praia.png) | ![Posição na borda leste](capturas/leste-atlas-2x.png) | ![Lumineon na quinta página](capturas/area.png) |

## Provas e limites

- [campanha.py](campanha.py) posiciona cópias das baterias de Surf em cinco colunas e, no caso central, no porto. O personagem percorre 14 passos ao norte no caso central. Cada partida passa por SAVE, reinicialização e Continue na campanha pública. A tentativa para o norte falha nas seis colunas por edição.
- [percurso.py](percurso.py) reabre as 12 baterias na candidata, verifica a substituição de 0x03ff por 0x112b e salva e reabre de novo. Na passagem v12 → v13, somente o cache mapView de Sea000 é limpo. As posições e o banco de flags dos 12 pares permanecem iguais. A v13 mantém a proteção contra reaplicar a migração.
- Cada edição cruza as seis colunas nos dois sentidos e tenta ultrapassar os recifes das extremidades. A coluna 3 inclui 164 passos na ilha, com uma volta de 46 passos a pé, entrada no vestíbulo, saída e retorno ao porto. Há mais cinco saves por edição, na curva em Surf, em frente à porta, nas duas quinas e depois da saída.
- Na divisa central, a câmera avançou 16 pixels por travessia. As imagens intermediárias são do oitavo pixel. Em repouso foram comparadas 120 casas, oito fases de água, gráficos, paletas e faixas sem o avatar, na aproximação, do outro lado e no retorno. O censo de 664 mapas conectados verifica layouts declarados e scripts. A inspeção dinâmica deste lote cobre a ligação nova.
- [panorama.py](panorama.py) usa 35 pares de câmeras posicionadas separadamente no mGBA. A segunda câmera mostra as casas cobertas pelo jogador na primeira. As duas imagens completas são idênticas. O percurso por controle foi registrado à parte, sem esses reposicionamentos.

[Ver panorama nativo de 848 × 896](capturas/ilha.png)

## Encontros e Pokédex

A água herda o habitat de JourneyRoute12OuterSea (76.18). A tabela de AREA preserva todos os registros da v12 e acrescenta (99,35) para Finneon e Lumineon. [O teste do menu](../pilotos/area.py) prepara a espécie vista em uma cópia da bateria de 24 insígnias. As duas espécies chegam à terceira marca da página 5, entre 131 registros. A marca aparece nos dois zooms. Wailmer continua com 32 registros em uma página.

[O ensaio de batalhas](encontros.py) é independente desse menu. A bateria inicial da Route106 tem uma insígnia em cada banco regional e recebe uma colocação de teste sobre a água. A prova tardia reabre o save da curva com oito em cada banco e deixa acabar os 198 passos de Repel. Nos quatro casos, o jogador encontra a espécie nadando dentro de (99,35), escolhe RUN até a fuga e recupera o controle em Surf. Não foi testada captura. Os registros [Normal](encontros/Normal.json) e [Hard](encontros/Hard.json) incluem os passos, o último comando e o hash das capturas de tela.

| Finneon | Lumineon |
| --- | --- |
| ![Encontro na Normal](encontros/Normal-456.png) | ![Encontro na Hard](encontros/Hard-457.png) |

## Compatibilidade com a atualização do #215

Depois da entrada do #215 na branch principal, repeti as seis travessias por edição com um Continue intermediário. Os 12 saves do #210 foram abertos na campanha do #215, que ainda bloqueia o passo ao norte. Salvei pelo menu, reiniciei no #215 e levei a bateria à v13 privada. Cada personagem atravessou, salvou na primeira linha de água da praia, reabriu a partida e voltou à coluna original. O banco de flags permaneceu igual nos três saves de cada percurso. A comparação cobre a troca de versão em Sea000. O teste não incorpora o tutor, as fachadas ou Pallet à compilação privada.

O [arquivo adicional de 24 baterias](compatibilidade.zip) tem SHA-256 `ff8748fa4e07de0f8d40d95017705634210c258c2cdb653f9b7ebabe598e5ead`. Para conferir o material preservado, execute `python3 Aqui/provas-gen1-4/ia3/lua/compatibilidade.py`. Para repetir o ensaio, informe a fonte privada, a pasta dos jogos do #215, os perfis, a biblioteca e um ZIP de saída novo.

```sh
python3 "$d/compatibilidade.py" "$V13" "$GAMES215" "$ROMS161" "$BRIDGE" "$OUT/compatibilidade.zip"
```

## Integração ainda necessária

**Não publicar esta montagem.** A porta usa o vestíbulo 83.5. [retorno.py](retorno.py) muda apenas a saída 0 desse interior para testar o retorno à nova praia. A entrada antiga em Cave13 ainda existe nessa fonte. A IA 4 deve substituir a saída de teste pela mudança completa de interiores, portas antigas e saves. A IA 5 deve conferir as localizações definitivas de Cresselia, Darkrai e Shaymin. A IA 1 deve conciliar a versão de geometria e as demais camadas de campanha, recompilar e repetir as provas nas ROMs resultantes. A fonte privada não inclui automaticamente as alterações binárias da campanha. O linker usou 33.407.312 dos 33.554.432 bytes disponíveis.

| Arquivo | SHA-256 |
| --- | --- |
| Normal pública de origem | `03ff6b09761377b9cabb92402a733b8ec349f25430c85e170d7f44bf722ab29e` |
| Hard pública de origem | `c2326a1d85ec7b32cb9f8753e23f46405cbe4e9fed4ae0f19ee88228f30381d9` |
| Normal privada | `035d4dd16e840959b4c24e1e241c60afc9621277e33303aa2889fa218b37169b` |
| Hard privada | `0f44ee68f061fd43381e6656529e7c292c5ffa62d68d1951d6d79f2474b9e890` |
| ELF comum | `0542ade43bc3df79a41538f36527f66b653408225bce9eab964b9d5439a74d7a` |
| Marcador da praia | `c351fd74edabfcef5020fd3784ac4e2a4345f553bf6762554db6137dcb637525` |
| [Provas, incluindo 34 baterias](provas.zip) | `d230b172935e8e8bdd776262fde99d3e8a663d05db4383d9b58cfcf631691a06` |

## Reprodução

Use o ambiente dos [pilotos](../pilotos/README.md#reprodução-e-integração), com a fonte V12 original, as ROMs do #161 para os perfis, a biblioteca mGBA e o diretório de jogos do Pages do #210 em GAMES. V13 e OUT devem ser diretórios novos. Um novo ensaio pode variar com o relógio e a sorte das batalhas. Guardar a saída separadamente.

```sh
set -eu
export PYTHONPATH="$PWD/tools/hoenn"
d=Aqui/provas-gen1-4/ia3/lua
mkdir "$V13" "$OUT"
cp -a "$V12/." "$V13/"
python3 tools/hoenn/prepare_lunar_beach.py "$V13"
python3 "$d/retorno.py" "$V13"
make -C "$V13" -j4
mkdir "$OUT/provas"
python3 tools/hoenn/audit_neighbor_layouts.py --source "$V13" --output "$OUT/provas/layouts.json"
for ed in Normal Hard; do
    p="$OUT/provas/$ed"
    python3 "$d/campanha.py" "$GAMES/Pokemon-Journey-Gen1-4-$ed.gba" "$BRIDGE" "$ed" "$p"
    python3 "$d/percurso.py" "$V13" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" "$p"
    python3 "$d/panorama.py" "$V13" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" "$p"
    python3 "$d/../pilotos/area.py" "$V13" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" 13 "$p/area"
    python3 "$d/encontros.py" "$V13" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" "$p" "$OUT/encontros"
done
python3 "$d/empacotar.py" "$V13" "$V12/src/data/journey_world_map.h" "$OUT/provas" "$OUT/provas.zip"
python3 -m unittest discover -s tools/hoenn -p test_lunar_beach.py -v
```

O último comando valida as evidências preservadas do repositório. A execução nova passa pelas verificações internas dos próprios gravadores.
