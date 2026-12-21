# Passagens atrás de telhados, copas e toldo

Na Gen 1–4 Normal e Hard, a imagem que cobre o personagem já existia. A montagem de algumas áreas editadas bloqueou a fileira inteira junto com a parede ou o tronco. [Antes e depois](../../../docs/design/passagens-l2/README.md). O Porymap 6.3.1 gravou a passagem somente na faixa superior acessível. As 258 casas conservam os identificadores dos desenhos. O piso acompanha o entorno em 205 casas a pé (inclusive o patamar de Ever Grande) e 53 com Surf. Portas, paredes, bases das árvores, placas, personagens, tamanho dos prédios e conexões permanecem no lugar.

## Limites

Os índices abaixo correspondem aos arquivos das [provas no mGBA](../../../Aqui/provas-ia2-gen1-4/telhados/README.md). A lista exata de grupo, mapa, coluna, linha, largura e elevação está em [ROWS](montar.py).

| Índices | Faixas em 26 mapas editados |
| --- | --- |
| 00–06 | Ginásios de Slateport, Lilycove, Ever Grande, Fallarbor, Lavender e ilhas 3 e 6 |
| 07–23 | 17 prédios portuários em Mossdeep, Sootopolis, Rota 104, Dewford, Pallet, Cinnabar, ilhas 1 a 7, rotas 19 e 25, Lavender e Celadon |
| 24 | Ginásio de Cinnabar |
| 25 | Toldo da banca na Rota 107 |
| 26–37 | 19 árvores em Pallet |
| 38–39 | 10 árvores em Fallarbor e uma na Rota 113 |
| 40–47 | 15 árvores na Rota 114 |

O ginásio de Cinnabar continua com seis colunas por quatro linhas em J489, de (17,1) a (22,4). A passagem acompanha a margem em y=1. A água em y=0, a porta (20,4), o gatilho (20,5), a placa (22,5) e a cobertura permanecem. Nos quatro blocos 0x281 a 0x284, a faixa que aparecia com pedra e água sob o beiral agora usa o mesmo chão da margem vizinha. A frente dos blocos foi preservada.

Nos sete portos com água, os blocos sob os beirais usam o comportamento do mar local. A montagem recusa qualquer uso externo desses blocos ou dos de Cinnabar, inclusive em bordas compartilhadas. As copas sobre água da Rota 114 já tinham o comportamento correto. Ficam fora da edição os fundos de mata, os enfeites inacessíveis da Rota 97 e as duas casas isoladas entre o Mart de Pallet e os troncos em (0–1,21).

## Compatibilidade e montagem

A base é o par do #326, commit `b6e4440`. Os BPS de ida e volta e os hashes estão no [manifesto](manifest.json). A rotina de Continue mantém a tabela anterior em 0x520000 e consulta a segunda em 0x154B100 através do ponteiro em 0x51EE28. Reservar de 0x154B000 até 0x154BFFF no fim da área de moradias, após a tabela da L1. Corrige só palavras antigas que coincidam com as coordenadas na janela salva, sem reposicionar o jogador. Para retomar, use o save do jogo (.sav) pelo menu Continue. O teste não cobre estados instantâneos do emulador.

Na raiz, com Python 3, Pillow, GCC, libmgba-dev, binutils-arm-none-eabi e as dependências do [Porymap](../../../tools/porymap/README.md), execute em Bash com espaço para os arquivos temporários.

```bash
set -e
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=tools/hoenn:tools/porymap
pack=mods/hoenn/gen1-4-telhados
work=$(mktemp -d)
mkdir "$work/base"
for f in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba roms/SHA256SUMS Porymap/Journey-Gen1-4.zip
do
    git show "b6e4440:$f" > "$work/base/${f##*/}"
done
python3 "$pack/montar.py" "$work/base" "$work/nova"
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 "$pack/provar.py" "$work/mgba.so" "$work/base" "$work/nova/roms" "$work/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 -m unittest -v test_gen1_4_telhados
(cd roms && sha256sum -c SHA256SUMS)
```

Para reconstruir a distribuição atual a partir das bases congeladas, use `python3 tools/hoenn/gen1_4_downloads.py`. Essa etapa aplica a cadeia de patches e dispensa reinstalar o editor.
