# Entrada da 36, cais de Cinnabar e tapetes de Blaine

Camada Gen 1–4 aplicada após [big-map-114](../gen1-4-big-map-114/README.md), na base `49023258` do #406. [Comparação no mGBA](../../../docs/design/costa-36/README.md) · [Pedido](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8306027739) · [Hashes e arquivos](manifest.json) · [Células](grade.tsv)

## Ligações e câmera

A foz 96.7 conserva a conexão com 0.29 a leste e 96.8 ao sul. A nova conexão norte usa deslocamento +31 para 92.2. A volta usa −31. As cinco colunas 51 a 55 chegam às colunas 20 a 24 da Sea202. Os dois bancos usam seus próprios blocos de água e pedra.

A Sea211 recupera a tabela de duas conexões. Sua antiga abertura lateral recebe oito pedras. A câmera da Sea236 deixa de projetar o canto da foz. O [marcador](gps.s) acompanha as colunas 22 e 23 no trecho horizontal do Big Map, na linha 65. Na margem do rio, chega a (23,66). O trecho vertical segue a projeção do Atlas. O desenho do mapa permanece intacto.

## Cinnabar

Em J489, os sete blocos de altura F tinham comportamento de ponte sobre água navegável. A passarela usa a mesma madeira de altura 3 da ponta. Vermilion mantém sua travessia inferior. O [Continue](retomar.c) chama o tratamento do #401, distingue as alturas do jogador e ajusta a posição e a câmera quando a casa antiga deixou de ser navegável.

Em J770 e J771, os vasos e a cama usam o banco privado da mansão. A [composição](tapetes.py) desenha a borda sobre o parquê antes das folhas e da cabeceira. Os dois blocos da cabeceira conservam a frente original. Três blocos novos cobrem a base e os dois cantos do tapete. Os demais vasos sobre madeira continuam usando o bloco original.

## Reprodução

Na raiz, use o [ambiente do Porymap](../../../tools/porymap/README.md), GCC e binutils para ARM, Pillow e libmgba-dev. Em `entrada`, reúna os dois arquivos Gen 1–4 do #406, o SHA256SUMS de roms/ e o Journey-Gen1-4.zip de Porymap/. Use diretórios de saída novos.

```sh
mod=mods/hoenn/gen1-4-costa-36
python3 "$mod/montar.py" entrada saida
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/stability/decisoes.py
python3 -m unittest tools/stability/test_decisoes.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard
do
    python3 "$mod/provar.py" /tmp/mgba.so entrada saida/roms provas "$ed"
done
```

O roteiro usa a bateria de 24 insígnias do projeto. As posições iniciais de cada ensaio são preparadas por script. Os caminhos usam o direcional com Repel e o nadador 1533 marcado como vencido. O teste de embarque equipa Surf na cópia descartável. As baterias de migração são gravadas no jogo anterior e abertas a frio no par final.
