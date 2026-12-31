# IA A · Passagem de trabalho · #385

A pedido do autor, outra IA deve assumir a branch `ia-a/familias-385` e terminar neste PR. Base `11d4071` após #396. Aplicar [gen1-4-familias-385](../../mods/hoenn/gen1-4-familias-385/montar.py) após pedras-385. Somente Gen 1–4.

As 15 evoluções passaram no primeiro par pelo menu, SAVE e Continue. O filtro fica no seletor de evolução. Sylveon usa Shiny Stone, Espeon Dawn Stone, Umbreon Dusk Stone. Stantler ganha Psyshield Bash e evolui no 21, Primeape aprende Rage Fist e evolui no 35, Ursaring no 40 e Farfetch’d de Galar no 28. Mantidas as condições dos demais. A segunda montagem também permite Corsola de Galar e Wooper de Paldea no Surf das famílias já existentes.

## Falta para concluir

- Repetir os 40 casos no par final e validar os ZIPs com verify_case e verify_flash. Conferir as duas formas de Dudunsparce e o aprendizado com os quatro slots ocupados.
- Confirmar encontros no campo, sobretudo Surf na Rota 111 e Water Labyrinth, e validar o Porymap e a CI. Coordenar AREA com IA B no #385.
- Atualizar os guias do #396, as imagens antes/depois e os avisos de continuidade antes de marcar pronto.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/familias-a-385/jogar.py "$ed" /tmp/mgba.so provas
done
```
