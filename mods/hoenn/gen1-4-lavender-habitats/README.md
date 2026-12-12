# Pokédex de Lavender · Gen 1–4 Normal e Hard

O recorte da costa retirou as faixas de Surf, mas a AREA ainda desenhava quatro pontos antigos para Wailmer e outros quatro para Wailord. Este módulo corrige **oito registros por edição** na tabela nativa. O terreno, a arte do Atlas, os scripts e a distribuição de encontros permanecem iguais. [Provas no mGBA e comparativo por mapa](../../../Aqui/ia5-camaras-e-treino/lavender/README.md)

## Aplicação na campanha

Os arquivos [Normal.bps](Normal.bps) e [Hard.bps](Hard.bps) partem da composição **campanha do #183**. Para partir dos downloads do #161, gere primeiro a campanha conforme os comandos abaixo. As edições públicas continuam sob responsabilidade da IA 1.

| Edição | SHA-256 de entrada do BPS | SHA-256 após corrigir a AREA |
| --- | --- | --- |
| Normal | `a3578a3e09018082a15d49b6086866e7461f3ca1e519bb000c97fa4b0462787a` | `51a86eb39d2185afeccf419f2b64a1524f623f7b73a45049055bd1c39269b648` |
| Hard | `3f0c045031ef59f0c91ad4640c6923c644347aeb87952820e104067e21d26e51` | `b40ad8a7ec421ac94e24c31e31c2561a189dde801b351764c711897053c27b94` |

Para quem já usa os [interiores do #184](../gen1-4-fiery-victory/interiores.md), aplique somente [Normal-interiores.bps](Normal-interiores.bps) ou [Hard-interiores.bps](Hard-interiores.bps) sobre a respectiva candidata. O resultado começa por `78bbb408` na Normal e `e079768b` na Hard. Escolha um único patch conforme a edição e a base.

O [montador](build.py) também aceita os hashes das composições #178, #179 sobre #178, #182 com travas e #184 com interiores em `8074c42`. O [manifesto](validation.json) fixa as entradas e saídas para cada perfil. A migração v11 dos saves do #180 ainda precisa entrar na compilação conjunta. Ao integrar em outra base, compare a tabela e repita as provas antes de registrar um novo hash.

## Como reproduzir

Use um checkout completo, Python 3 com Pillow, compilador C e libmgba-dev. Na raiz do repositório, defina `PUBLIC` como a pasta que contém as duas ROMs públicas do #161 com os nomes originais. Use os comandos abaixo para gerar as duas candidatas e rodar as provas. O montador cria arquivos novos e recusa sobrescrever um existente.

```bash
set -eu
tmp=$(mktemp -d)
python3 tools/hoenn/build_gen1_4_rival_team_fix.py --public "$PUBLIC" \
  --out "$tmp/patches" --candidate-roms "$tmp/campanha"
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
  base="$tmp/campanha/Pokemon-Journey-Gen1-4-$ed.gba"
  python3 mods/hoenn/gen1-4-lavender-habitats/build.py "$ed" "$base" "$tmp/$ed.gba"
  python3 Aqui/ia5-camaras-e-treino/lavender/provas.py "$ed" "$base" "$tmp/$ed.gba" \
    "$tmp/mgba.so" "$tmp/$ed.json"
  python3 Aqui/ia5-camaras-e-treino/lavender/liga.py "$ed" "$tmp/$ed.gba" \
    "$tmp/mgba.so" "$tmp/liga-$ed.json"
done
```

Para testar só um trecho, acrescente `--case area`, `surf`, `ferry`, `captures` ou `retry` ao comando de provas. Para repetir a conferência sobre os interiores, substitua a base pela candidata correspondente do [#184](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/184), gere outra saída com o montador e use `--profile 184-interiores --case area`.

## Limite da alteração

O leitor compara a espécie em uma tabela de tamanho fixo. Seis registros antigos ficam vazios, com espécie zero. Os outros dois conservam espécie, mapa e limite de geração e mudam apenas a coordenada vertical. O total é de **44 bytes diferentes** em cada ROM do #183. O montador confere a projeção das casas sobre o Atlas, exclui o fundo, as duas enseadas isoladas e as posições dos nadadores movidos. Também rejeita um novo ponto que já exista para a espécie. Os relatórios por mapa contam as casas com o tile de água após essas exclusões. A prova de encontro por movimento cobre o novo ponto em Scene021.
