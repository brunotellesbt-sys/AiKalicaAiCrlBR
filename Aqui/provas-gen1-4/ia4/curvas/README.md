# As duas curvas da praia · Gen 1–4

[Normal e Hard](../../../../roms/README.md) · [Montagem e BPS](../../../../mods/hoenn/gen1-4-curvas-praia/README.md) · [Capturas e resultados](mgba.zip)

## A caverna da foto

A Moon-Dream Cave fica em Five Island, no mapa 92.36. O protótipo visto na foto tinha quinas de rocha tocando a água. Os [ajustes anteriores](../fachadas/README.md) já deixaram 222 casas de areia conectadas. O panorama do #228 e os dois panoramas desta revisão coincidem pixel a pixel. A porta fica em (20, 17). É possível caminhar atrás da rocha, passar pelos dois cantos e voltar à frente.

![Ilha inteira de Five Island com a faixa de areia atrás da Moon-Dream](moon-dream.png)

## Onde ainda havia uma falha

A primeira linha mostra o #228 e a segunda mostra a correção. A coluna esquerda é o noroeste da Cave00 e a direita é o nordeste. Observe o encontro das linhas de espuma nos três degraus de cada lado. A ampliação é de 5×, sem interpolação.

![Cave00 com os cantos interrompidos em cima e as curvas completas embaixo](curvas.png)

O teste de circulação aceitava areia lisa no canto porque ela permite caminhar. Agora o [teste de terreno](../../../../tools/hoenn/test_gen1_4_curvas.py) examina as duas diagonais nos 18 mapas, rejeita cantos trocados e confirma a faixa de areia junto à rocha. A Cave00 até a Cave07 e a Cave14 receberam seis peças de canto cada uma. As outras nove mantiveram os blocos originais.

## O que foi conferido nas duas edições

- **Imagem.** O mGBA 0.10.5 percorreu as nove ilhas e Five Island com a mesma fase da maré. A câmera muda de posição para mostrar o piso coberto pelo personagem. Os panoramas da Normal e da Hard têm os mesmos pixels. Na comparação com o #228 as únicas casas com pixels diferentes são as 54 percorridas no teste de cantos.
- **Cantos e divisas.** Em cada lado foi gravado um save no #228. A nova ROM abriu os 18 saves por edição, percorreu os cantos e repetiu o Continue após gravar no menu. As 11 travessias de ida e volta conferem também a faixa do mapa vizinho carregada em memória. Três das peças modificadas aparecem nessa faixa.
- **Campanha.** Os testes reaproveitam as baterias de 24 insígnias do projeto e preparam posições de partida. Os percursos usam os controles do emulador sem limitador. A regressão usa o #210 para exercitar a retomada do terreno antigo nas 18 praias, inclusive no mar. As visitas cobrem 14 vestíbulos e 41 salas. Os testes de encontro preparam uma Master Ball, conferem o bloqueio com 23 insígnias, capturam Cresselia e Darkrai nas duas ordens e Shaymin separadamente, salvam e voltam à praia. Os marcadores de AREA continuam em (182, 72) e (68, 14).
- **Player.** O [teste local](../../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) abriu as cinco edições. Os dois downloads Gen 1–4 e os arquivos da montagem estática coincidiram com a raiz de `roms/`. A [publicação do #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49172428775) foi conferida separadamente por download e comparação dos bytes.
- **Lavender em teste separado.** O [ensaio](lavender.py) recompõe a proposta do #224 em cópias temporárias do #228 e desta revisão. Confere o mesmo terreno nas duas ordens de montagem, as cartas e a divisa de 96.6. Os panoramas de controle são obtidos no mesmo horário do jogo para evitar comparar dia com noite. [Registro](lavender.json). As ROMs distribuídas mantêm as portas atuais. A migração dos saves, o GPS, os encontros e a AREA da proposta ainda dependem da integração das frentes.

## Repetir

Com Python 3.11 ou superior, sem `-O`, e Pillow, a partir da raiz do repositório, `python3 Aqui/provas-gen1-4/ia4/curvas/provas.py` verifica o pacote, os resultados e as duas imagens deste guia.

Para repetir no emulador use também um compilador C, libmgba-dev 0.10.5, binutils ARM e o repositório completo. Defina `BASE210` como a pasta com `Normal.gba` e `Hard.gba` da [entrada do #213](../fachadas/README.md). Os comandos de empacotamento atualizam as provas locais. Evite atravessar uma mudança de iluminação do jogo entre as capturas de controle e de teste.

```sh
set -eu
f=Aqui/provas-gen1-4/ia4/curvas
out=$(mktemp -d)
mkdir "$out/base"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/bridge.so"
for ed in Normal Hard; do
    name=Pokemon-Journey-Gen1-4-$ed.gba
    git show "6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593:roms/$name" > "$out/base/$name"
    bash "$f/reproduzir.sh" "$ed" "$out/base" "$BASE210" "$out/bridge.so" "$out"
done
python3 "$f/provas.py" --pack "$out"
python3 "$f/lavender.py" "$out/base" "$out/bridge.so" "$out/lavender.json"
```
