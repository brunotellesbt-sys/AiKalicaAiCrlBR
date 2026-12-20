# Rota 97 · Margens e travessia de Surf

[Antes e depois no mGBA](../../../docs/design/margens-naturais/README.md) · [Projeto](../../../Porymap/README.md) · [Hashes e BPS](manifest.json)

## Terreno

No Porymap 6.3.1, a montagem abre o projeto completo do #308, grava pelo editor e relê as 93 mudanças em `JourneyCyclingChannel` (96.12, J1837). O único arquivo de mapa alterado é `data/layouts/J1837/map.bin`. As duas margens usam peças nativas do banco primário. As copas começam em terra, em alturas diferentes, e o desenho continua na fileira de árvores visível ao sul. Uma borda estreita de terra acompanha as diagonais da água até as laterais do canal.

As 90 casas alteradas nas margens continuam bloqueadas. Nas casas (18, 75), (18, 76) e (25, 75), o contorno muda e o comportamento da água continua em `0x15`, com a mesma altura e colisão. As oito colunas de x=18 até x=25 permanecem navegáveis. A Rota 18 mantém sua grade original, assim como os eventos, encontros e conexões.

## Dois problemas reproduzidos na divisa

- **Continue.** O save guarda parte do cenário. O atualizador em `0x51EF00` aplica na ordem as substituições do #308 e as novas. A câmera em (57, 0) da Rota 18 mostra também a diagonal nordeste, além das 60 colunas do mapa. A tabela agora cobre essa parte da margem, inclusive para quem salvou no #307. Cada substituição exige o bloco antigo esperado.
- **Reinício.** Na Normal do #308, entre na Rota 18, volte e repita pela mesma coluna. A quinta travessia reiniciava a ROM. O motor mantinha quatro cópias temporárias e falhava na alocação seguinte. Os bancos primários têm endereços diferentes, mas apontam para os mesmos gráficos e paleta. A montagem confere os ponteiros e reutiliza a rotina [graphics](../gen1-4-surf-122-sevii/surf.s) com os pares de layout e banco desta divisa. A chamada em `0x1A6F50` evita a cópia redundante. Demais combinações seguem o caminho anterior. O motor continua carregando o banco secundário e as paletas.

## Reproduzir

Use as duas ROMs Gen 1–4 do #308 e o ZIP dessa mesma revisão. Os comandos abaixo partem da raiz, com Python, Pillow, GCC e libmgba-dev disponíveis.

```sh
python3 tools/porymap/instalar.py
work=$(mktemp -d)
mkdir "$work/base"
pack=mods/hoenn/gen1-4-margens-naturais
for file in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba roms/SHA256SUMS Porymap/Journey-Gen1-4.zip
do
    git show "5ca41af:$file" > "$work/base/${file##*/}"
done
python3 "$pack/montar.py" "$work/base" "$work/nova"
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
python3 "$pack/provar.py" "$work/mgba.so" "$work/nova/roms" "$work/provas"
python3 tools/porymap/migrar.py conferir
PYTHONPATH=tools/hoenn python3 -m unittest -v test_gen1_4_margens_naturais
```

O [ensaio](provar.py) carrega cópias de baterias do #307 e do #308 pelas duas perspectivas. Usa repelente para a prova e direcional desde a foto, sem teleporte. Em cada edição confere dez posições onde a margem impede desembarque, cruza e volta pelas oito colunas, mede zero buffers pendentes nas 16 passagens e salva pelo menu. O [teste](../../../tools/hoenn/test_gen1_4_margens_naturais.py) verifica os dois slots, as flags, a posição e o Surf após reiniciar. O percurso termina no ponto inicial.
