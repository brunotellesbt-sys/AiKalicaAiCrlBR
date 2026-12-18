# Câmera de Celadon · mata na borda

[Imagens antes e depois](../../../Aqui/ia5-camaras-e-treino/mata-celadon/README.md) · [ROMs](../../../roms/README.md) · [Hashes e BPS](manifest.json)

Esta etapa vem após [gen1-4-patio-celadon](../gen1-4-patio-celadon/README.md). As entradas do #286 são Normal `3c69e936` e Hard `52b6b5e3`. Os patches por edição geram Normal `dbb04e9f` e Hard `097da55f`. Os arquivos com sufixo `-volta` recuperam o par do #286.

Em J487, o Porymap 6.3.1 confirma a mata na última linha. A borda de 2 × 2 usa os blocos 1C, 1D, 14 e 15 em hexadecimal. Ao incluir a ligação com o canal, a busca de terreno vizinho passou a devolver água em 224 posições ao sul e 189 a oeste.

A [rotina de 36 bytes](mata.s) em `0x4F3580` recebe a chamada em `0x15178A`, após o tratamento da Rota 114. Em Celadon, para células indefinidas, segue para a leitura nativa da borda em `0x15170A`. As conexões reais já estão na grade nesse ponto. Para qualquer outro layout, executa as duas instruções originais. Nenhum dado de mapa, script, save ou colisão foi alterado.

## Reproduzir

Na raiz do repositório, com Python, as dependências do Porymap, binutils para ARM, libmgba e Unicorn 2, execute os comandos abaixo. A montagem gera o ZIP a partir das ROMs e compara as exportações. O arquivo permanece idêntico ao do #286.

```sh
tmp=$(mktemp -d)
git archive 6007ae67 roms/SHA256SUMS 'roms/Pokemon-Journey-Gen1-4-*.gba' | tar -x -C "$tmp"
python3 mods/hoenn/gen1-4-mata-celadon/montar.py "$tmp/roms" "$tmp/saida"
cmp "$tmp/saida/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
python3 tools/porymap/migrar.py --roms "$tmp/saida/roms" conferir
ia5=Aqui/ia5-camaras-e-treino
cc -O2 -shared -fPIC "$ia5/golpes/estado.c" -lmgba -o "$tmp/estado.so"
for ed in Normal Hard
do
  IA5_ROMS="$tmp/saida/roms" python3 "$ia5/mata-celadon/prova.py" "$tmp/estado.so" "$ed" "$tmp/roms" "$tmp/provas"
done
python3 "$ia5/mata-celadon/borda.py" "$tmp/estado.so" "$tmp/borda.json"
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_mata_celadon.py' -v
```
