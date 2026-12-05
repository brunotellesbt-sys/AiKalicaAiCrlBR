# Gen 1–4 com a campanha integrada e o Atlas do #158

A Normal e a Hard reúnem o protagonista persistente, a Pokédex e Phione, os recifes, os reparos da prisão e do S.S. Tidal e o capítulo de Porygon e Arceus. As duas também usam os seis cortes de rotas do #158, os dois níveis de zoom e o resgate de partidas antigas nos trechos fechados. O player mantém o nome da edição para o Continue. [Jogar e baixar](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [SHA-256 dos dois GBAs e dos patches](validation.json)

| Edição | SHA-256 da ROM que Play e Download devem entregar |
| --- | --- |
| Normal | `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` |
| Hard | `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5` |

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

## Matt no esconderijo Aqua

Vencer Tate e Liza antes de Matt fazia o ginásio retirar a Equipe Aqua enquanto o submarino ainda estava no B2F. Agora a retirada exige a vitória no ginásio e a fuga do submarino. Quem salvou dentro do B2F com esse bloqueio pode usar Continue e falar com Matt no mesmo lugar. A sala recupera os personagens próximos quando a partida já registra o roubo em Slateport e ainda aguarda a fuga. [Save original com 22 insígnias e diagnóstico da IA 6](../../../Aqui/ia6-kanto/provas-percurso/crise/README.md)

Na Normal e na Hard, o mesmo save do #159 abriu com Matt e o submarino visíveis. A luta pelos controles acionou a fuga. Salvei, reiniciei o mGBA e voltei à sala. Matt e o submarino continuaram ausentes e as 22 insígnias foram preservadas. Para verificar a ordem inversa, o teste prepara uma cópia sem a vitória do ginásio, joga o combate e executa a instrução de retirada usada pelo ginásio. Também verifica a sala antes do roubo. [Save após Matt na Normal](provas-matt/normal-depois-de-matt.sav) · [Save na Hard](provas-matt/hard-depois-de-matt.sav)

Para repetir na Normal, execute o comando abaixo. O teste grava uma cópia da bateria após a fuga no diretório indicado. A opção `--before` reproduz o bloqueio nas candidatas anteriores deste PR, identificadas na seção `matt.antes` dos relatórios por edição.

```sh
python3 mods/hoenn/gen1-4-atlas-campaign/validate_matt.py \
  /tmp/mgba-bridge.so /tmp/Pokemon-Journey-Gen1-4-Normal.gba /tmp/matt-normal
```
