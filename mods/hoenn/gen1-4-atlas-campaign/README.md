# Gen 1–4 com a campanha integrada e o Atlas do #158

A Normal e a Hard reúnem o protagonista persistente, a Pokédex e Phione, os recifes, os reparos da prisão e do S.S. Tidal e o capítulo de Porygon e Arceus. As duas também usam os seis cortes de rotas do #158, os dois níveis de zoom e o resgate de partidas antigas nos trechos fechados. O player mantém o nome da edição para o Continue. [Jogar e baixar](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [SHA-256 dos dois GBAs e dos patches](validation.json)

| Edição | SHA-256 da ROM que Play e Download devem entregar |
| --- | --- |
| Normal | `ad3729f5383d0980598b719c719aaba6e6566636a86da1b85a195713b0712d3a` |
| Hard | `c696cdd3eb2e71ba93625e15d1e8d35e9ab7855f981abf1f41b144da947ea8f2` |

## Reprodução

O empacotador verifica a ROM do Atlas da edição, reproduz a campanha homologada e aplica o BPS deste diretório. A reconstrução independente usa o ELF da mesma edição do #155/#156 para localizar os mapas e as duas cópias dos gráficos. Ela copia os blocos identificados pelo manifesto do #158, inclusive as cinco correções de AREA, e ajusta a consulta aos 708 novos destinos de migração. Saves na versão 9 consultam os destinos acrescentados. A partir da versão 10, o jogo prossegue direto à restauração dos objetos. [Campanha e ELF](../gen1-4-joint/README.md) · [Atlas aprovado](../atlas-approved-routes/README.md)

Com Python 3 e GNU Arm Binutils no PATH, estes comandos remontam e testam a Normal a partir da raiz do repositório. A pasta `/tmp/journey` contém o par GBA/ELF do #155.

```sh
name=Pokemon-Journey-Gen1-4-Normal
python3 mods/hoenn/gen1-4-atlas-campaign/build.py Normal \
  "/tmp/journey/$name.gba" "/tmp/journey/$name.elf" \
  "roms/atlas-ABE-HJK/$name.gba" "/tmp/$name.gba"
python3 mods/hoenn/gen1-4-atlas-campaign/validate_routes.py \
  /tmp/mgba-bridge.so "/tmp/$name.gba" /tmp/normal-rotas.json
```

O teste usa a ponte de mGBA usada pelo teste do capítulo, com as funções `start`, `frames`, `load_save` e `export_save`. As seis retomadas por edição começam nos três saves de geometria 9 do #158. Na parte de navegação, o teste posiciona o jogador no início de cada trecho, marca os nadadores como já derrotados na cópia e suprime encontros aleatórios. O percurso usa os controles e o avanço sem limitador. As nove barreiras bloquearam a passagem. Nos três desvios, foram 408 passos por edição, ida e volta, com oito travessias de divisa e desembarque a pé na ilha A. O teste compara os metatiles visíveis nas duas câmeras.

O capítulo passou pelo bloqueio anterior à Galactic e pelas duas situações da captura de Arceus. As quatro baterias do #157 preservaram o quarteto no PC e o epílogo. Os saves da cela, do PWT e do teclado antigo também reabriram. O teste de navegador iniciou cada edição e comparou os bytes lidos por Play e pelo clique em Download das duas Gen 1–4. [Normal](Normal-native.json) · [Hard](Hard-native.json) · [Navegador](../versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json)

A IA 6 reproduziu uma pendência de campanha na Normal quando Tate e Liza são vencidos antes de Matt. O diagnóstico e o save de reprodução estão no [PR #159](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/159).
