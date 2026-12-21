# Circuit Town · Acabamento sobre o #347

[Comparações](../../../docs/design/circuit-acabamento/README.md) · [Manifesto](manifest.json) · [Roteiro de captura](../../../Aqui/ia6-kanto/circuit-acabamento/provar.py)

O [montador](montar.py) altera apenas a grade J432 da rua norte e dois objetos da sala da família em 96.108. No Porymap 6.3.1, a parede substitui a faixa sobre as portas em (5,9) e (29,9). A base ocupa as laterais da entrada em y=10. As portas animadas, seus destinos e a passagem em frente continuam iguais. O acabamento traseiro do Centro usa os cinco blocos 0x317B a 0x317F em x=12–16, y=6.

No 3º andar do prédio oeste, Oak fica em (9,3) e a bolsa em (8,4), sobre a mesa. O percurso no mGBA inicia a partida pelo menu e abre a seleção de iniciais a partir de (8,3). Nas fachadas, o roteiro posiciona o jogador nos mesmos pontos nas duas versões.

Para reproduzir, coloque as duas ROMs Gen 1–4 do commit 87fce2b9, SHA256SUMS e Journey-Gen1-4.zip na pasta indicada por BASE. Use uma pasta nova em OUT e a biblioteca compilada de tools/rom_hacks/mgba_bridge.c em PONTE.

```bash
python3 mods/hoenn/gen1-4-circuit-acabamento/montar.py "$BASE" "$OUT"
for ed in Normal Hard; do
    python3 Aqui/ia6-kanto/circuit-acabamento/provar.py "$PONTE" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
```
