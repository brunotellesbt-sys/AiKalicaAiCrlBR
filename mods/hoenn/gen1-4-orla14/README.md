# Rota 14 e fundos dos portos de Birth e Navel

[Antes e depois por edição](../../../docs/design/orla14/README.md) · [Alterações de J505](porymap.json) · [Hashes e patches reversíveis](manifest.json)

Partir da camada [reencontro único](../gen1-4-reencontro-unico/manifest.json) do #366. O projeto do Porymap 6.3.1 recebeu 22 alterações em 37.32, x=16–22, y=56–59. A montagem compara o projeto exportado antes e depois e exige que só mude `data/layouts/J505/map.bin`. Os testes comparam os bits de altura e colisão das 22 casas.

A área que aparece além da grade vem do leitor do #360. Os mapas conectados têm prioridade. O leitor só completa as partes de fora ou as casas sem mapa vizinho. Sea080, Coast26 e Sea085 usam a posição da Rota 14 para compor o mesmo cenário.

O diretório em `0x46E960` passa de 39 para 45 entradas, com sentinela em `0x46EAC8`. Os seis padrões 2×2 deslocados ocupam o início da faixa antiga de Sea080 e mantêm suas referências. As faixas novas vão de `0x479700` a `0x4799F3`. Em J717 o desvio em `0x46E8D0` usa a chave de conexões de 36.58 para distinguir o porto de Birth do de Navel. Nas outras áreas a busca segue pelo endereço do layout. Ao estender essa tabela, preserve o leitor e reposicione os padrões atingidos pela extensão do índice.

## Provas

| Lote | Normal | Hard | Fotos por edição |
|---|---|---|---|
| Rota 14 antes | [ZIP](provas/antes/Normal.zip) | [ZIP](provas/antes/Hard.zip) | 48 |
| Rota 14 depois e Continue | [ZIP](provas/Normal.zip) | [ZIP](provas/Hard.zip) | 48 |
| Kanto e Sevii | [ZIP](provas/campo/Normal.zip) | [ZIP](provas/campo/Hard.zip) | 187 |
| Ilhas antes | [ZIP](provas/antes/ilhas/Normal.zip) | [ZIP](provas/antes/ilhas/Hard.zip) | 98 |
| Ilhas depois | [ZIP](provas/ilhas/Normal.zip) | [ZIP](provas/ilhas/Hard.zip) | 98 |

Cada edição tem 333 capturas da versão nova. O teste de campo começa pelo Continue de `oeste.sav` do #367. O roteiro posiciona o jogador no início de cada trecho, usa texto rápido, repelente e treinadores vencidos em memória. Os deslocamentos usam o direcional do mGBA. Cada passo verifica grupo, mapa, coordenadas, controle e modo de locomoção. Os ajustes do ensaio ficam fora das ROMs. Os arquivos `trajeto.json` e `campo.json` registram a ROM e as fotos de cada trecho. As gravações pelo menu e os reinícios ficam no lote da Rota 14.

## Reproduzir

Na raiz da revisão, com o Porymap configurado, Pillow e mGBA 0.10 disponíveis, use o par e o ZIP do #366 na mesma pasta de entrada.

```sh
p=mods/hoenn/gen1-4-orla14
out=$(mktemp -d)
mkdir "$out/base"
for ed in Normal Hard; do
  f=Pokemon-Journey-Gen1-4-$ed.gba
  git show e0d6781065250dedbaa230c20d6f581ecc64148c:roms/$f > "$out/base/$f"
done
git show e0d6781065250dedbaa230c20d6f581ecc64148c:Porymap/Journey-Gen1-4.zip > "$out/base/Journey-Gen1-4.zip"
git show e0d6781065250dedbaa230c20d6f581ecc64148c:roms/SHA256SUMS > "$out/base/SHA256SUMS"
python3 "$p/montar.py" "$out/base" "$out/final"
python3 tools/porymap/migrar.py --roms "$out/final/roms" --zip "$out/final/Porymap/Journey-Gen1-4.zip" conferir
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
  python3 Aqui/revisao-surf-a/provar.py "$out/mgba.so" "$out/final/roms" "$ed" "$out/rota"
  python3 "$p/provar.py" "$out/mgba.so" "$out/final/roms" "$ed" "$out/campo"
  python3 "$p/provar.py" "$out/mgba.so" "$out/final/roms" "$ed" "$out/ilhas" navel sea524 scene038 birth-cais birth
done
PYTHONPATH=tools/hoenn:tools/porymap python3 -m unittest test_gen1_4_orla14
python3 Aqui/revisao-surf-a/atlas.py
```
