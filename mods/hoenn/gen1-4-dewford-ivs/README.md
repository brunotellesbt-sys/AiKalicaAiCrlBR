# IVs efetivos em Dewford · Gen 1–4

Aplique o BPS da sua edição à **candidata do #175 com o terceiro rival**, identificada como `rivais` no manifesto de Four Island. Para partir da ROM pública do #161, monte o #174 e aplique nele o reparo de Four Island pelo comando abaixo. O patch inclui a loja de EVs do #170. Na barraca da Rota 107 junto a Dewford, converse com o treinador em (1, 15) e escolha **Set IV to zero** ou **Restore original IV**. [Reparo de Four Island](../gen1-4-four-island/README.md) · [Montagem do #174](../gen1-4-third-rival/README.md) · [Preços, prova da creche e saves](../../../Aqui/ia5-camaras-e-treino/ivs/README.md)

| Edição | SHA-256 da entrada do #175 | SHA-256 da saída com IVs |
| --- | --- | --- |
| [Normal.bps](Normal.bps) | `99699f43a4585425bef20353403fa84be3f76ed6382a00d47f4fb0f139aacf70` | `16548cf62ed91124a55b59e4078712dabb61f6adcdaed97f0ba5085061f46092` |
| [Hard.bps](Hard.bps) | `87bbaf9eed7fd480b80403c430bc883ec60ce324507e8f6edc0554c72d9ddc3c` | `6d05593bae9717c1d102a0082f35055b50a10028e928abe07c8bd23d3de96d79` |

O montador também aceita as candidatas autenticadas da loja de EVs do #170 com ou sem a costa do #169. O manifesto registra as saídas para essas entradas. Na composição atual, os 5.212 bytes que a Good Rod realocada e o circuito do rival alteraram em relação ao #169 conservaram seu valor em cada edição. Os 36 bytes do reparo de Four Island também permaneceram íntegros. A chegada por Surf, o Continue na borda oeste e a entrada por terra foram testados no mGBA com os IVs instalados. [Manifesto](validation.json)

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
