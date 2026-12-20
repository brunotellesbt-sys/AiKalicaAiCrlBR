# Diálogos em inglês na Gen 1–4

A [lista de textos](english.tsv) contém 63 registros da Normal e da Hard. Cada linha traz o endereço hexadecimal na ROM, o tamanho original em bytes sem o terminador e o texto em inglês. A barra vertical separa linhas e o sinal ¶ avança a página. A pista dos viajantes recebe o nome em `{STR_VAR_1}` e o destino em `{STR_VAR_2}`.

A [montagem](montar.py) exige o SHA-256 da [base do #316](../gen1-4-divisas-mar/manifest.json), confere o fim de cada texto e preserva a ordem dos comandos de página, linha e variável. Os espaços livres recebem `0xFF`. A posição dos textos, o tamanho das ROMs, os scripts e as tabelas de eventos permanecem iguais. O player aplica esta etapa depois de `gen1-4-divisas-mar`. As versões históricas mantêm seus próprios textos para que suas provas continuem reproduzíveis.

## Como reproduzir

Na raiz do repositório, com Python 3.11 ou posterior e Pillow, execute os comandos abaixo. A pasta temporária recebe as duas ROMs de entrada do commit de integração do #316 e as somas da mesma versão.

```sh
tmp=$(mktemp -d)
mkdir "$tmp/base"
for name in Pokemon-Journey-Gen1-4-Normal.gba Pokemon-Journey-Gen1-4-Hard.gba SHA256SUMS
do
  git show "d6cc6be263e8cad13e055c7d16d0e7ca19ac1796:roms/$name" > "$tmp/base/$name"
done
python3 mods/hoenn/gen1-4-dialogos-ingles/montar.py "$tmp/base" "$tmp/build"
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_dialogos_ingles.py
python3 tools/hoenn/gen1_4_downloads.py
```

A montagem confere a exportação dos mapas com o ZIP vigente, gera as ROMs em `build/roms` e grava os BPS de ida e volta em `build/montagem`. Compare os resultados com o [manifesto](manifest.json). O ZIP gerado serve apenas para conferência nesta edição de texto.

[Provas no mGBA e alcance dos testes](../../../Aqui/ia5-camaras-e-treino/dialogos-ingles/README.md)
