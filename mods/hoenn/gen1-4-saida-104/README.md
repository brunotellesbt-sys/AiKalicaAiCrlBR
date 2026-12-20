# Rota 104, Rota 97 e Vermilion · Gen 1–4

[Como chegar, imagens e baterias](../../../Aqui/provas-gen1-4/ia3/saida-104/README.md) · [Projeto Porymap](../../../Porymap/Journey-Gen1-4.zip) · [Manifesto e hashes dos BPS](manifest.json)

O braço de Surf já existia em JourneyAtlasSea393. O #307 deixava um recife contínuo na frente do barco, uma coluna de água com colisão atrás dele e outro recife na ponta do braço. Faltavam as conexões físicas entre os mapas.

| Mapa e layout | Células abertas no Porymap 6.3.1 | Nova conexão |
|---|---|---|
| Route104, 0.19, J20 | x=0 e 1, y=45 a 49 | Esquerda, deslocamento +27 |
| JourneyAtlasSea393, 93.93, J1514 | x=31, y=18 a 22 | Direita, deslocamento −27 |

O editor gravou e releu 15 células de água livre `0x1170`. A [montagem](montar.py) acrescenta as conexões ao fim das listas do projeto e das duas ROMs. O contador no catálogo passa de 1.744 para 1.746. A reexportação confere 11.485 arquivos, 2.030 mapas, 1.739 layouts e 10.155 eventos. O barco da Rota 104, seus eventos, os outros acessos de Hoenn e a arte do Atlas permanecem como no #307. As cinco linhas livres formam a única abertura de J20 a oeste.

[O código Thumb](passagem.s) mantém o GPS em (19,94) nas três colunas da boca da Rota 104. Fora desse retângulo chama a projeção anterior. As conexões ocupam a área livre a partir de `0x51ec00` e as rotinas, de `0x51ed00`. O instalador confere o conteúdo de origem antes de gravar. No Continue, se a janela salva de 15×14 ainda guarda o recife antigo em x=1, y=45 a 49 da Rota 104, o jogo descarta apenas o cache de visão e recompõe o cenário. O jogador mantém sua posição e o fluxo anterior de restauração continua ativo. A prova do lado de Petalburg também cobre o carregamento do SAVE do #307.

Na [volta da Rota 38](../../../Aqui/provas-gen1-4/ia3/saida-104/README.md), o motor usa um buffer circular de 16 colunas para uma tela de 15. Durante o passo para a direita, ainda há pixels da coluna antiga na tela. A rotina em `0x51ee80`, chamada em `0x135d24`, preserva essa coluna ao passar de J1514 para J20. Ela identifica o layout anterior e o atual e o ponto de retorno de CameraUpdate. A atualização normal da próxima coluna permanece ativa, sem gravar na VRAM ou na grade de colisão.

## [Rota 97 e Vermilion](../../../Aqui/provas-gen1-4/ia3/recifes-vermilion/README.md)

A [edição da costa](recifes.py) muda outras duas grades no mesmo projeto do Porymap. Em J1837 são 154 alterações, incluindo 94 pedras no lado externo da curva, a praia e a mata ao sul. O desenho das pedras saltava até duas colunas de uma linha para outra. Agora cada degrau da curva toca o seguinte por uma face. Nenhuma célula navegável da Rota 97 foi fechada.

Em J486 são 309 alterações. A barreira encosta nas bases dos dois faróis em y=33, nas colunas 0–19 e 27–47. A água de fundo ao sul fica isolada. O acesso central ao terminal permanece aberto. A tabela de atualização da janela salva começa em `0x51ef00` e usa a rotina da montagem mar-aberto. Ela trata também as faixas copiadas dos vizinhos.

Para um SAVE anterior em Surf no trecho fechado, o Continue escolhe água livre na linha 32, no mesmo lado do cais. O destino fica entre x=7 e 19, 27 e 32 ou 37 e 40. Assim, a janela de 15×14 cabe inteira no mapa e o jogador evita o barco. O jogo sincroniza a posição no SAVE e nos objetos do jogador, depois recompõe a janela a partir da grade de J486. A correção só se aplica no mapa 37.5 em y=33 a 38 com altura de água. Um SAVE posterior em y=32 fica fora do gatilho.

| Edição | SHA-256 da ROM |
|---|---|
| [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba) | `dd6fbadf80750fecf74072a92727f2e3f6f9db8c4636e305932b4567ee7c9844` |
| [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba) | `28f81109d89166a5f5ea367c4e024cbcd697f6e601de4d32802d021a2994bfa7` |

## Reprodução a partir do #307

Na raiz do repositório, use Python com Pillow, Porymap 6.3.1, GNU binutils para ARM e a biblioteca de desenvolvimento do mGBA. A montagem usa os binários congelados do commit indicado. Não exige um ELF substituto. Guarde o diretório temporário para comparar os resultados.

```bash
set -eu
base=02b3b35506d2121a4916e8cbe9d3e4a676e202fc
dir=$(mktemp -d)
mkdir "$dir/base"
for f in Pokemon-Journey-Gen1-4-Normal.gba Pokemon-Journey-Gen1-4-Hard.gba SHA256SUMS; do
    git show "$base:roms/$f" > "$dir/base/$f"
done
git show "$base:Porymap/Journey-Gen1-4.zip" > "$dir/base/Journey-Gen1-4.zip"
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-saida-104/montar.py "$dir/base" "$dir/nova"
python3 tools/porymap/migrar.py --roms "$dir/nova/roms" --zip "$dir/nova/Porymap/Journey-Gen1-4.zip" conferir
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$dir/mgba.so" -lmgba
prova=Aqui/provas-gen1-4/ia3/saida-104
for ed in Normal Hard; do
    python3 "$prova/campo.py" "$dir/mgba.so" "$dir/base" "$dir/nova/roms" "$dir/provas" "$ed"
    python3 "$prova/mapa.py" "$dir/mgba.so" "$dir/nova/roms" "$dir/provas" "$ed"
    kanto=Aqui/provas-gen1-4/ia3/recifes-vermilion
    for fase in antes depois; do
        python3 "$kanto/campo.py" "$dir/mgba.so" "$dir/base" "$dir/nova/roms" "$dir/kanto" "$ed" "$fase"
    done
done
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_recifes_vermilion.py -v
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_saida_104.py -v
```
