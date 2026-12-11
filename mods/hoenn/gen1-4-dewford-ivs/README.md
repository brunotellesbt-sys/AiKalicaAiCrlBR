# IVs efetivos em Dewford · Gen 1–4

Aplique o BPS da sua edição à **candidata do #175 com o terceiro rival**, identificada como `rivais` no manifesto de Four Island. Para partir da ROM pública do #161, monte o #174 e aplique nele o reparo de Four Island pelo comando abaixo. O patch inclui a loja de EVs do #170. Na barraca da Rota 107 junto a Dewford, converse com o treinador em (1, 15) e escolha **Set IV to zero** ou **Restore original IV**. [Reparo de Four Island](../gen1-4-four-island/README.md) · [Montagem do #174](../gen1-4-third-rival/README.md) · [Preços, prova da creche e saves](../../../Aqui/ia5-camaras-e-treino/ivs/README.md)

| Edição | SHA-256 da entrada do #175 | SHA-256 da saída com IVs |
| --- | --- | --- |
| [Normal.bps](Normal.bps) | `99699f43a4585425bef20353403fa84be3f76ed6382a00d47f4fb0f139aacf70` | `2e0d6155db060b3d0a4cb07806def17b183a30c286320e1a01bc8656cc1f8f28` |
| [Hard.bps](Hard.bps) | `87bbaf9eed7fd480b80403c430bc883ec60ce324507e8f6edc0554c72d9ddc3c` | `388de4fcc7a51b4b85824668dba36b73e20104b42acb23ce724b189678707167` |

O montador também aceita as candidatas autenticadas da loja de EVs do #170 com ou sem a costa do #169. O manifesto registra as saídas para essas entradas. Na composição atual, os 5.212 bytes que a Good Rod realocada e o circuito do rival alteraram em relação ao #169 conservaram seu valor em cada edição. Os 36 bytes do reparo de Four Island também permaneceram íntegros. A chegada por Surf, o Continue na borda oeste e a entrada por terra foram testados no mGBA com os IVs instalados. [Manifesto](validation.json)

## Bases das IAs 1, 4 e 6

O gerador também instala o balcão diretamente nas candidatas dos PRs #176 (com Four Island), #177 (Fiery Path e Victory Road) e #178 (Lavender). Use o arquivo GBA de uma dessas entregas como primeiro argumento de `build.py`. O manifesto autentica a entrada e a saída de cada edição. A comparação cobriu cada base individualmente. [Hashes de todas as composições](validation.json) · [Resultados por base](../../../Aqui/ia5-camaras-e-treino/ivs/compatibilidade.json)

A primeira versão do #179 disputava 645 bytes com os dados de Jirachi no #177 e 179 bytes com os dados dos nadadores de Lavender no #178. Agora o código e o menu usam uma faixa contínua a partir de `0x1ff1ac0`, logo depois dos três registros de nadadores. O linker limita a instalação ao fim exclusivo `0x1ff2000`. O montador exige espaço livre e verifica os bytes originais de cada instrução redirecionada.

## Reprodução

Use Python 3 com Pillow, libmgba-dev, um compilador C e GNU Arm Embedded GCC 14.2.1 com binutils para ARM. O exemplo supõe que a ROM do terceiro rival (#174) esteja no diretório atual. Troque Normal por Hard para a outra edição. Escolha nomes de saída novos para a ROM e o save.

```sh
mod=mods/hoenn/gen1-4-dewford-ivs
python3 mods/hoenn/gen1-4-four-island/build.py Normal terceiro-rival-Normal.gba four-island-Normal.gba
python3 "$mod/build.py" four-island-Normal.gba iv-Normal.gba
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/ivs-mgba.so
python3 "$mod/test_services.py" Normal iv-Normal.gba /tmp/ivs-mgba.so /tmp/ivs-Normal.json \
  --egg-save /tmp/ovo-Normal.sav
```

O ajuste por atributo ocupa seis bits reservados no bloco criptografado de crescimento de cada Pokémon. O cálculo de stats e a página de IVs leem o valor efetivo. A reprodução continua lendo o IV de nascimento. Restaurar limpa as marcas de treino daquele atributo. O montador verifica as instruções originais e o espaço livre antes de instalar o código. [Serviço](service.c) · [Menu](menu.s) · [Montador](build.py)
