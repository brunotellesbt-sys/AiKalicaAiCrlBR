# IA 5 · Pacifidlog e Petalburg Coast

Na rota horizontal ao norte de Petalburg Coast, entre pelo vão de cinco tiles entre os recifes e siga para o sul. O vão chega à enseada pelo lado oeste. Antes, recifes nas duas extremidades impediam a passagem direta.

| Prova no mGBA | Normal | Hard |
|---|---|---|
| Rota horizontal e chegada | [Entrada](Normal/entrada.png) · [Enseada](Normal/enseada.png) | [Entrada](Hard/entrada.png) · [Enseada](Hard/enseada.png) |
| Petalburg Coast | [1×](Normal/costa-atlas-1x.png) · [2×](Normal/costa-atlas-2x.png) | [1×](Hard/costa-atlas-1x.png) · [2×](Hard/costa-atlas-2x.png) |
| Pacifidlog | [1×](Normal/pacifidlog-atlas-1x.png) · [2×](Normal/pacifidlog-atlas-2x.png) | [1×](Hard/pacifidlog-atlas-1x.png) · [2×](Hard/pacifidlog-atlas-2x.png) |
| Reinício e volta | [Continue](Normal/continue.png) · [68 passos](Normal/trajeto.json) | [Continue](Hard/continue.png) · [68 passos](Hard/trajeto.json) |

[navegar.py](navegar.py) usa uma cópia descartável de teste, posicionamento inicial, texto rápido e repelente. Com Surf, parte de 93.93 (10,20), segue sete passos à direita e 27 ao sul. No meio, abre e fecha o Atlas, salva, reinicia e retoma em 94.16 (9,3). Chega a 94.28 (11,8) e percorre o caminho inverso por comandos, sem salto de posição entre os mapas. Para conferir o desenho das rotas em Pacifidlog, a prova posiciona o jogador na vila e abre as duas escalas. As conexões com as Rotas 131 e 132 foram preservadas.

[Montagem e coordenadas no Porymap](../../../mods/hoenn/gen1-4-atlas-petalburg/README.md) · [Testes de contorno, cavernas, linha de Surf e passagem](../../../tools/hoenn/test_gen1_4_atlas_petalburg.py)

Para repetir no par desta etapa com libmgba, execute na raiz do projeto.

```sh
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_atlas_petalburg.py'
h=Aqui/ia5-camaras-e-treino/atlas-petalburg
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard
do
    python3 "$h/navegar.py" "$tmp/estado.so" "$ed" "$tmp/$ed"
done
```
