# Gen 1–4 · Retomar a partida na região correta

**Na sala de Lorelei, salvar e escolher Continue podia trocar a luta de estreia pela revanche, ou fazer o contrário.** O jogador mantinha os títulos na bateria. O jogo consultava o título de Hoenn ao decidir qual equipe de Kanto usar.

A correção da IA 2 destina-se às duas ROMs do [#215](../gen1-4-fachadas-tutor/README.md). A IA 1 integrou o reparo no #221. A [repetição nas ROMs de distribuição](../../../Aqui/provas-ia2-gen1-4/crise-sootopolis/ilhas-228/README.md) confirma as duas equipes no #226 e no #228. Os arquivos abaixo reproduzem a etapa histórica. O [manifesto](manifest.json) fixa o SHA-256 de cada entrada, BPS e saída.

| Edição | Base do #215 | BPS | Candidata |
| --- | --- | --- | --- |
| Normal | `c12ace17eaf5` | [Normal.bps](Normal.bps) | `b0da81dc5b44` |
| Hard | `80b6999de498` | [Hard.bps](Hard.bps) | `e0f73ed5eb15` |

## Como reproduzir

Abra a [bateria Normal](../../../Aqui/provas-ia2-gen1-4/crise-sootopolis/lorelei-publica/Normal.zip) ou a [Hard](../../../Aqui/provas-ia2-gen1-4/crise-sootopolis/lorelei-publica/Hard.zip). Extraia `A/entrada.sav` e depois `B/entrada.sav`, sempre em cópias separadas. Para cada uma, use o mesmo arquivo na base e na candidata. Escolha Continue, avance uma casa para cima e fale com Lorelei. A identificação do treinador e a terceira espécie da equipe distinguem as lutas. A primeira fala sozinha é insuficiente.

| Único título ao entrar | Pela porta no #215 | Ao reiniciar no #215 | Ao reiniciar na candidata |
| --- | --- | --- | --- |
| A · Hoenn | Estreia 1164 | Revanche 1470 | Estreia 1164 |
| B · Kanto | Revanche 1470 | Estreia 1164 | Revanche 1470 |

O primeiro time traz Slowpoke na terceira posição. A revanche traz Swinub. Nas duas edições, a comparação usa quatro baterias de campanha e doze batalhas. [Controles, telas e percurso até os dois títulos](../../../Aqui/provas-ia2-gen1-4/crise-sootopolis/DUAS-LIGAS.md).

## Por que acontecia

A entrada normal lê a seção geográfica e atualiza `isFrlg`. O Continue copiava o cabeçalho do mapa e recuperava o layout salvo sem recompor esse byte em RAM. Assim, depois de reiniciar em 35.75, a seção já era 137 e o seletor ainda era zero. A consulta de `FLAG_IS_CHAMPION` usava `0xB75` em vez de `0x1AC2`.

A [rotina Thumb](continue.s) ocupa os 42 bytes de `0x1A7FF8` a `0x1A8021` nas duas ROMs. Reutiliza `Overworld_GetMapHeaderByGroupAndId`, incluindo a seleção da casa da família. Lê o byte 20 do cabeçalho, reconhece as faixas inclusivas 88–191 e 209–212 usadas na entrada por porta e grava o resultado em `0x030067D1`. Preserva em `r0` o cabeçalho e em `r7` o endereço do ponteiro do save. A cópia original prossegue em `0x081A8022` e mantém o layout que estava gravado. A alteração dispensa migração e preserva os mapas, as equipes dos treinadores e os dados do jogador.

## Reproduzir a montagem e a regressão

Na pasta deste documento, defina `GAMES` como o diretório com os dois arquivos `Pokemon-Journey-Gen1-4-{Normal,Hard}.gba` do #215. O script valida os arquivos de entrada e reaplica cada BPS para comparar o resultado. A compilação do trecho Thumb serve para conferir os bytes incluídos no gerador.

```sh
set -eu
out=$(mktemp -d)
python3 regiao.py "$GAMES" "$out"
for f in Normal.bps Hard.bps manifest.json
do
    cmp "$f" "$out/$f"
done
arm-none-eabi-as -o "$out/c.o" continue.s
arm-none-eabi-ld -Ttext=0x081a7ff8 -e resume -o "$out/c.elf" "$out/c.o"
arm-none-eabi-objcopy -j .text -O binary "$out/c.elf" "$out/c.bin"
python3 -c 'from regiao import NEW,Path,sys; assert Path(sys.argv[1]).read_bytes()[:42] == NEW' "$out/c.bin"
```

Com mGBA 0.10.5 e Pillow, o comando seguinte reabre as 117 baterias da [rodada de mapas](../../../Aqui/provas-ia2-gen1-4/rodada-144/README.md) de cada edição. Em cada uma confere o hash do SAV de origem, a posição, o mapa, a seção do cabeçalho na ROM e em RAM, o seletor, o personagem, a equipe, as insígnias, o texto FAST e a liberação dos controles.

```sh
cc -O2 -shared -fPIC ../../../Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for ed in Normal Hard
do
    python3 retomar.py "$ed" "$GAMES/Pokemon-Journey-Gen1-4-$ed.gba" "$out/campo.so" > "$out/$ed.json"
    cmp "$ed.json" "$out/$ed.json"
done
```

Cada linha da lista `retomadas` contém o arquivo original, a seção e o valor de `isFrlg`. Por edição são 111 mapas distintos mais seis partidas com a insígnia da outra região. Os casos adicionais de seções 209, 210, 211 e 212 usam cópias separadas das quatro partidas com dois títulos. Os testes de retomada cobrem esse conjunto de mapas. A caminhada de ida e volta dos 111 mapas foi documentada na rodada de origem.
