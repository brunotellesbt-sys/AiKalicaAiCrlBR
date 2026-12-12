# Interiores de Moon-Dream Cave e Gratitude Grotto

Aplique o BPS da edição à ROM pública Gen 1–4 do #161. A candidata reúne a composição de campanha do #183, os quatro interiores e a correção do Continue nas câmaras. A entrada marítima futura depende da costa da IA 3. A campanha do #183 ainda aguarda a integração da migração costeira v11. [Campanha de origem](../gen1-4-rival-team-fix/README.md) · [Mapas e testes](../../../Aqui/provas-gen1-4/ia4/camaras/interiores/README.md)

| Patch | SHA-256 da saída |
| --- | --- |
| [Normal](Normal-interiores.bps) | `c939de9b2007caed906e2594a22bff7447c45d2fd312ee30972712167111851d` |
| [Hard](Hard-interiores.bps) | `513f0b240864c36b8cd939637399afaaf9809dcc6142d5d4751021530866748d` |

O manifesto registra os hashes das entradas públicas, das bases compostas do #183, dos BPS e das saídas. Os dois BPS foram reaplicados às entradas públicas, com conferência byte a byte. [Manifesto](interiores.json)

## Reprodução

A montagem em Python parte da variante `campanha` do #183 e usa GNU Arm binutils. Os testes usam Python com Pillow, um compilador C e libmgba-dev. Os comandos partem da raiz, com as duas cópias públicas em `publico/`. Os patches intermediários e as ROMs de teste vão para diretórios locais.

```bash
python tools/hoenn/build_gen1_4_rival_team_fix.py --public publico --out /tmp/ia4-patches --candidate-roms /tmp/ia4-campanha
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o /tmp/ia4-mgba.so -lmgba
base=Aqui/provas-gen1-4/ia4/camaras
for ed in Normal Hard; do
    nome="Pokemon-Journey-Gen1-4-$ed.gba"
    origem="/tmp/ia4-campanha/$nome"
    rom="/tmp/ia4-interiores-$ed.gba"
    saida="/tmp/ia4-provas/$ed"
    python mods/hoenn/gen1-4-fiery-victory/interiores.py "$ed" "$origem" "$rom"
    python "$base/interiores_teste.py" "$ed" "$origem" "$rom" /tmp/ia4-mgba.so "$saida"
    python "$base/cache_teste.py" "$ed" "publico/$nome" "$origem" "$rom" /tmp/ia4-mgba.so "$saida"
    python "$base/panoramas.py" "$ed" "$rom" /tmp/ia4-mgba.so "$saida"
done
```

## Posições para a integração

- Os bancos privados reutilizam os gráficos nativos e separam as cores das salas 83.5, 97.15, 97.16 e 98.44. As definições locais usam o espaço livre após os dados de Jirachi. As paletas e os cabeçalhos passam por verificação de espaço livre. [Montagem e offsets](interiores.py)
- A chamada em `0x151292` dentro de `InitMapFromSavedGame` passa por `0x4E9F80` e continua em `InitMapLayoutData`. Só os mapas 83.5, 98.31, 98.33 e 98.44 descartam a cópia de `mapView` em memória. A sala 98.44 troca o clima salvo 6 por 0. O código de restauração do protagonista e do terceiro rival do #178 roda antes dessa etapa. [Rotina de Continue](interiores-continue.s)
