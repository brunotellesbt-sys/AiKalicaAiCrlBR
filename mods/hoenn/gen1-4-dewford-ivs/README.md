# IVs efetivos em Dewford · Gen 1–4

Aplique o BPS da sua edição à **candidata do terceiro rival do #174**. Para partir da ROM pública do #161, monte primeiro a candidata do #174 seguindo as instruções daquela entrega. O patch inclui a loja de EVs do #170. Na barraca da Rota 107 junto a Dewford, converse com o treinador em (1, 15) e escolha **Set IV to zero** ou **Restore original IV**. [Montagem do #174](../gen1-4-third-rival/README.md) · [Preços, prova da creche e saves](../../../Aqui/ia5-camaras-e-treino/ivs/README.md)

| Edição | SHA-256 da entrada do #174 | SHA-256 da saída com IVs |
| --- | --- | --- |
| [Normal.bps](Normal.bps) | `a8f660574fa05a145c65157a80740099c9bb0cbd2df53ab30997587c0afc6426` | `f862033bf613a396847a3966a97701ee7a427d5580b4488cbc64eca86cbf166e` |
| [Hard.bps](Hard.bps) | `c43c700583a8bb2bc447acf096de0350612546ac8455657a67f3c2eae8e2c98c` | `a3b065656bab35dce93452c5fffb2e64c676f945e4d1c842772c10ed5e451925` |

O montador também aceita as candidatas autenticadas da loja de EVs do #170 com ou sem a costa do #169. O manifesto registra as saídas para essas entradas. Na composição sobre o #174, os 5.212 bytes que a Good Rod realocada e o circuito do rival alteraram em relação ao #169 conservaram seu valor em cada edição. Essa verificação compara as ROMs byte a byte. Os testes de jogo deste lote cobrem Dewford, a loja da Frontier e a creche. [Manifesto](validation.json)

## Reprodução

Use Python 3 com Pillow, libmgba-dev, um compilador C e GNU Arm Embedded GCC 14.2.1 com binutils para ARM. O exemplo supõe que a entrada do #174 esteja no diretório atual. Troque Normal por Hard para a outra edição. Escolha nomes de saída novos para a ROM e o save.

```sh
mod=mods/hoenn/gen1-4-dewford-ivs
python3 "$mod/build.py" terceiro-rival-Normal.gba iv-Normal.gba
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/ivs-mgba.so
python3 "$mod/test_services.py" Normal iv-Normal.gba /tmp/ivs-mgba.so /tmp/ivs-Normal.json \
  --egg-save /tmp/ovo-Normal.sav
```

O ajuste por atributo ocupa seis bits reservados no bloco criptografado de crescimento de cada Pokémon. O cálculo de stats e a página de IVs leem o valor efetivo. A reprodução continua lendo o IV de nascimento. Restaurar limpa as marcas de treino daquele atributo. O montador verifica as instruções originais e o espaço livre antes de instalar o código. [Serviço](service.c) · [Menu](menu.s) · [Montador](build.py)
