# Gen 1–4 · Mata de Fallarbor

Aplicar após [o canal do #410](../gen1-4-mar-85-94/README.md). O [manifesto](manifest.json) fixa os hashes do par de entrada, das saídas e dos BPS em ambos os sentidos. [Provas de campo](../../../docs/design/mata-fallarbor/README.md).

- A oficina do Porymap 6.3.1 lê e confirma cada valor da [grade](grade.tsv). A prancheta temporária de 28 × 34 inclui o fundo da câmera. J14 continua com 20 × 28 e J29 com 100 × 20. As dez células de terreno conservam os bits de colisão e altura. J30 permanece intacto.
- Ao sul do museu, a árvore da ponta acompanha a última da 114. Os dois patamares de pedra fazem a curva antes da mata densa. Na lateral do ginásio o contorno usa metades externas de árvores. O fundo da 113 recebe o mesmo solo nas oito colunas visíveis de Fallarbor. O jogo consulta as faixas apenas onde os mapas conectados não fornecem terreno.
- O banco da 113 tinha uma definição vazia para o beiral 0x39C. A montagem verifica que nenhuma grade ou borda ligada à mesma tabela usa a posição e copia a definição local. Os dois arquivos de metatiles do ZIP refletem a mesma tabela da ROM.
- O diretório de câmeras ganha três registros em 0x46EB20. Três padrões preexistentes e suas referências mudam de lugar sem alterar seus valores. Em 0x46F780 há 24 bytes desses padrões e 16 bytes para o solo da 113. As faixas ocupam 222 bytes em 0x479300. As duas reservas anteriores mantêm suas partes ocupadas.
- J14 passa para 0x126B040, depois da grade do #410. No espaço liberado, a tabela de Continue que termina em 0x4F2FB0 recebe 24 pares de conversão de blocos nas câmeras locais e vizinhas. A conversão só toca valores antigos nas coordenadas previstas, inclusive duas copas de antes da abertura da passagem. A posição e os objetos do jogador permanecem no save.

## Reprodução

Usar uma pasta `entrada` com as duas ROMs Gen 1–4, SHA256SUMS e Journey-Gen1-4.zip da base `1ac30f0`. Usar pastas novas para a saída e para as provas. A última etapa testa as ROMs publicadas em `roms/` com a biblioteca do mGBA usada pelo projeto.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
mod=mods/hoenn/gen1-4-mata-fallarbor
python3 "$mod/montar.py" entrada saida
python3 tools/porymap/migrar.py --roms saida/roms --zip saida/Porymap/Journey-Gen1-4.zip conferir
python3 tools/porymap/migrar.py conferir
python3 tools/stability/decisoes.py
python3 -m unittest -v tools/stability/test_decisoes.py
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
python3 "$mod/provar.py" /tmp/mgba.so entrada provas
```
