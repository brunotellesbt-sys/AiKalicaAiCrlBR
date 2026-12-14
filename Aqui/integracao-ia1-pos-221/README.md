# IA 1 · Metapod após os rivais e 48 saves da campanha

**Seguimento no #230.** A [IA 1 testou a transferência em cópias com índices nativos](../integracao-ia1-pos-228/README.md). Passaram as duas edições no GPS, nas diagonais, no habitat e na AREA. As reservas de teste mantêm a v13 fora da publicação.

[Baixar Normal ou Hard](../../roms/README.md) · [Montagem e BPS para o #226](../../mods/hoenn/gen1-4-golpes-iniciais/README.md) · [Resultados do navegador no #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593/mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json)

Um Metapod criado diretamente começa com Harden e 30 PP. Se um antigo estiver sem golpe, faça uma cópia do save e leve dois Tiny Mushrooms ao tutor de Two Island. O jogo preserva o que já estava no save.

| Edição | Publicação do #221 | Publicação do #226 | #228 | Saves de teste |
| --- | --- | --- | --- | --- |
| Normal | `a889b106` | `51239ba9` | `37d8fa0f` | [24 partidas](provas/Normal.zip) |
| Hard | `f2491fe4` | `65899419` | `1c5db7d2` | [24 partidas](provas/Hard.zip) |

As conferências públicas de [#221](provas/publicacao-221.json) e [#226](provas/publicacao-226.json) registram os bytes recebidos na época. Os endereços do Pages acompanham a última publicação. No #228, o montador recompôs o #226, aplicou o BPS e comparou toda a ROM com a mudança direta da rotina e com as [somas da época](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593/roms/SHA256SUMS). O #227 corrigiu os leitores de versões antigas. A prova local de Jogar e Baixar passou depois dessa integração.

Após o merge do #228, a IA 6 [comparou os dois downloads públicos com as ROMs desta revisão](../ia6-kanto/portos-228/publicacao-228.json) e [testou as quatro travas dos portos](../ia6-kanto/portos-228/README.md).

## O que foi testado

O mGBA 0.10.5 rodou sem limite de quadros e com texto FAST. Usamos cópias com posição inicial, equipe, itens ou sorteio preparados conforme o ensaio. Os números abaixo são por edição. Eles cobrem cenários específicos da campanha.

- [Criação, combate, treinador, PWT e tutor](provas/campo/). Das 3.600 criações, só houve alteração em Metapod, nos 100 níveis. Nas 5.220 equipes de 12.369 integrantes, os 17 Metapod sem golpe receberam Harden. Os 61 adversários do PWT conservaram os 1.464 espaços. Em campo, Harden elevou a Defesa e respeitou o limite. Restaram 28 PP após SAVE e Continue. O tutor recuperou o golpe no save antigo.
- Os 314 casos da [progressão dos rivais](../ia6-kanto/golpes-rivais/README.md) ficaram idênticos aos do #226. O número de ocorrências de Mirror Move subiu de 75 no #221 para 81 no #226 e continuou em 81 após Harden. A [fila de revisão de golpes](provas/campo/revisar.tsv) permanece igual.
- [Normal](provas/retomadas-Normal.json) e [Hard](provas/retomadas-Hard.json). Abrimos cada save pelo Continue, conferimos posição, títulos e versão, salvamos e voltamos pelo Continue. Os seis pontos de Surf mantiveram a borda pública fechada. Os arquivos nos ZIPs são os de entrada. Os hashes das novas gravações podem variar com o relógio.

### Usar os saves

Guarde o seu save em outra pasta. Para testar no mGBA, coloque uma cópia do arquivo `.sav` ao lado da ROM da mesma edição e use o mesmo nome antes da extensão. Abra a ROM e escolha Continue.

- **Escadas** guarda os 14 vestíbulos do grupo 83 em (13,19). O arquivo 83-05 abre a Moon-Dream. No #221 também conferimos a saída e a volta de cada sala.
- **Surf** guarda seis posições ao norte de Sea000, no porto de Lavender.
- **Ligas** reúne saves anteriores ao #221. Em Lorelei-A, só Hoenn foi vencida. Em Lorelei-B, só Kanto. Os outros dois saves têm os dois títulos. No #221, os [testes das quatro seções de Kanto](provas/titulos.json) repetiram SAVE e Continue em cada ordem.

## Ensaio privado de Lavender

A versão jogável mantém a saída de Moon-Dream em 92.36 e os saves em v12. O [ensaio](migracao.py) constrói uma cópia temporária com o terreno do #220, a proposta da margem leste e as portas do #224. Uma [rotina de teste](migracao.s) limpa o cache de mapa de uma partida v12 em Sea000, passa a versão para 13 e preserva a passagem pelas rotinas anteriores para versões até 11. A amostra aqui trata de v12 e v13.

[Resultados da migração](provas/sea.json) · [Percurso Normal](provas/viagem-Normal.json) · [Percurso Hard](provas/viagem-Hard.json)

Por edição, as seis partidas públicas passaram para 96.6, salvaram, reabriram e voltaram ao porto. Mais 29 partidas do #220 mantiveram posição e flags após SAVE e Continue. O ensaio verificou as duas ordens de captura de Cresselia e Darkrai, o retorno de Shaymin a Five Island, as três capturas antigas, as escadas de Cerulean, 120 posições e oito fases da água. Usamos Master Balls de teste. Faltam validar a implementação nativa, o GPS, as diagonais, a margem definitiva, os encontros e a tabela AREA completa. Nenhum GBA ou BPS desta experiência entra na distribuição.

## Repetir na raiz do repositório

Com Python 3.11 ou superior e Pillow, confira as provas sem emulador. Para incluir a reconstrução, defina `base226` como a pasta dos GBAs originais do #226, com os nomes de `roms/`. Para `base228`, extraia os arquivos do #228 conforme o [guia da IA 5](../../mods/hoenn/gen1-4-golpes-manuais/README.md).

```bash
set -eu
q=Aqui/integracao-ia1-pos-221
python3 -B "$q/conferir.py"
python3 -B "$q/conferir.py" --base226 "$base226" --saida "$base228"
python3 -B tools/hoenn/gen1_4_downloads.py
```

Para repetir no emulador, use libmgba-dev, compilador C e binutils ARM. Os scripts gravam na pasta temporária. Os ZIPs preservados continuam sendo a entrada das retomadas.

```bash
set -eu
q=Aqui/integracao-ia1-pos-221
p=Aqui/ia5-camaras-e-treino/golpes/torneio
d=$(mktemp -d)
cc -O2 -shared -fPIC "$p/../estado.c" -lmgba -o "$d/estado.so"
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$d/campo.so"
for ed in Normal Hard
do
    for suite in criacao treinadores pwt
    do
        python3 "$p/executar.py" "$d/estado.so" "$ed" "$base226" "$d" "$suite" --rivais
    done
    python3 "$p/harden.py" "$d/estado.so" "$ed" "$base226" "$d" --rivais
    python3 Aqui/ia6-kanto/golpes-rivais/gerar.py "$d/estado.so" roms "$ed" "$d/rivais-$ed.gz"
    gzip -dc "$d/rivais-$ed.gz" > "$d/dados"
    gzip -dc "$q/provas/campo/rivais-$ed.gz" | cmp - "$d/dados"
    python3 "$q/retomar_ia1.py" "$base228" "$d/campo.so" "$d" "$ed"
    python3 "$q/viagem.py" "$base228" "$d/campo.so" "$d" "$ed"
done
python3 -S "$p/conferir_torneio.py" "$d" --roms "$base226" --rivais --gerar
python3 "$q/migracao.py" "$base228" "$d/campo.so" "$d/sea.json"
```

Para reconstruir a amostra histórica a partir do #221, aponte `base221` para os dois arquivos dessa versão e use o mesmo diretório temporário.

```bash
for ed in Normal Hard
do
    python3 "$q/partidas_ia1.py" "$base221" "$d/campo.so" "$d" "$ed"
    for order in A B
    do
        python3 "$q/titulos.py" "$ed" "$order" "$base221/Pokemon-Journey-Gen1-4-$ed.gba" "$d/campo.so" "$d/ligas"
    done
done
```
