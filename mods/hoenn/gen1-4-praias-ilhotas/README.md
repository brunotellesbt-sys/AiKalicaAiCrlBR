# Praias e vegetação do Atlas

Aplicar depois de [gen1-4-ilhotas](../gen1-4-ilhotas/README.md), com as ROMs do #302. O [manifesto](manifest.json) identifica o par de entrada, as 18 grades e os patches reversíveis. [Comparações e testes no mGBA](../../../Aqui/ia6-kanto/ilhotas/README.md).

A [montagem](montar.py) usa os quadrantes de 8×8 da paleta 5 para ligar areia e relva baixa. Somente a grama alta mantém o comportamento de encontro. A curva interna usa o quadrante de espuma 0x1AD. A curva externa usa 0x1AC. Os blocos compostos ocupam posições vazias a partir de 0x2E1 no banco compartilhado e 0x35A no banco de 91.32. As imagens, paletas, tabelas de espécie, eventos e conexões originais permanecem intactos.

O Porymap 6.3.1 aplica as 379 mudanças. A exportação após a montagem precisa coincidir com o projeto editado. O [Continue](continuar.c) usa a entrada do #302 em 0x478180 e uma tabela conjunta em 0x478580, com limite exclusivo 0x47B000. Primeiro aplica a conversão antiga de areia em grama e depois a revisão. Em 90.64, o bloco central de água no cache distingue um save de Surf antigo de um novo a pé. A revisão preserva o canal ao sul e todas as pedras.

## Reprodução

Na raiz do projeto, BASE aponta para a pasta com o par do #302 e SHA256SUMS. LIB aponta para a biblioteca de teste do mGBA usada pelo roteiro da Sea 31.

```bash
python3 tools/porymap/instalar.py
d=$(mktemp -d)
python3 mods/hoenn/gen1-4-praias-ilhotas/montar.py "$BASE" "$d/par"
for ed in Normal Hard; do
    TZ=Pacific/Honolulu python3 Aqui/ia6-kanto/ilhotas/campo.py "$LIB" "$BASE" "$d/par/roms" "$d/campo" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_praias_ilhotas.py
```
