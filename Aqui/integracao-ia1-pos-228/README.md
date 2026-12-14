# IA 1 · Campanha do #230 e ensaio de Lavender

[Normal e Hard](../../roms/README.md) · [Player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Montagem](../../mods/hoenn/gen1-4-golpes-manuais/README.md) · [Provas em JSON](provas/)

## Revisão de 14/12 após o alerta #234

O #237 mantém os arquivos do #230. Os testes anteriores cobrem a conexão ao norte de Lavender. Na revisão do #239 os 16 casos estavam em aberto. Após [confirmar o caso 13 no #240](../alerta-visual-234/ia1/pos-240/README.md), a IA 1 mantém [os outros 15 em aberto](../alerta-visual-234/README.md), inclusive os acabamentos do porto nos casos 07–09 e a presença do rival no caso 16. Esses resultados não liberam a v13 do #233 nem comprovam o trajeto pedido para a Rota 114. O teste de controle da Rota 10 ainda acusa os dois NPCs cortados nas duas edições.

## O que está no jogo

Na versão pública v12, a Moon-Dream Cave fica em Five Island (92.36). Para atualizar, guarde uma cópia do arquivo `.sav` e escolha **Continue** antes de enfrentar o treinador. O #230 ajusta os golpes pelo nível e mantém as curvas de nove praias do #232, Harden e a progressão dos rivais. Esta rodada da IA 1 só acrescenta testes e documentação. Os dois GBAs, os BPS, o player e as somas do #230 permanecem iguais.

| Versão no Pages | Normal | Hard | Prova |
| --- | --- | --- | --- |
| #228 · Harden | `37d8fa0f` | `1c5db7d2` | [Downloads](provas/publicacao-228.json) |
| #232 · Nove praias | `fe1a2fa3` | `0d06695c` | [Downloads e Atlas](provas/publicacao-232.json) |
| #230 · Golpes sobre as curvas | `9b53fa78` | `968917b6` | [Downloads e Atlas](provas/publicacao-230.json) |

Em cada publicação, a IA 1 comparou os arquivos servidos pelo Pages com os hashes da revisão correspondente. O site acompanha a publicação mais recente. A partir do #228, aplicar primeiro os golpes ou primeiro as curvas com as respectivas rotinas diretas gera os mesmos 33.554.432 bytes por edição. O BPS do #230 exige o #232. As validações locais de Jogar e Baixar também coincidiram.

Por edição, 24 saves do #221 passaram pelo SAVE e pelo Continue na campanha do #230. Conferimos 14 vestíbulos, seis posições no porto e quatro partidas das Ligas. Os títulos, as posições e o bloqueio do limite norte da v12 permaneceram corretos. Os [arquivos originais](../integracao-ia1-pos-221/provas/) servem para repetir o teste.

A IA 1 repetiu a geração das 5.220 equipes por edição, os casos de Dianne, Owen, Lucas e rivais, a criação de Metapod e os 61 oponentes do PWT. Os resultados completos coincidiram com os da [IA 5](../ia5-camaras-e-treino/golpes/manuais/README.md). A comparação usa os mesmos níveis e sorteios preparados. As 385 ocorrências de golpes em revisão seguem com a IA 5.

## Experiência em cópias descartáveis da v13

A [proposta de mudança](../../docs/design/ia4-transferencia-lunar-gen1-4.md) leva a entrada de Moon-Dream a Lavender e deixa o jardim de Shaymin em Five Island. Usamos mGBA sem limite de quadros, texto FAST e cópias com posições, equipes ou itens preparados. As capturas usaram Master Balls. Os resultados cobrem os cenários abaixo, sem uma campanha contínua.

| Por edição | Normal | Hard |
| --- | --- | --- |
| Campanha v12, 24 retomadas | [Saves](provas/retomadas-Normal.json) | [Saves](provas/retomadas-Hard.json) |
| Equipes v12 | [Geração](provas/equipes-Normal.json) | [Geração](provas/equipes-Hard.json) |
| Equipes v13 | [Geração](provas/equipes-lua-Normal.json) | [Geração](provas/equipes-lua-Hard.json) |
| V13, seis entradas e 29 saves anteriores | [Surf](provas/surf-Normal.json) | [Surf](provas/surf-Hard.json) |
| Portas, capturas, retorno e câmera | [Viagem](provas/viagem-Normal.json) | [Viagem](provas/viagem-Hard.json) |
| Índices, GPS e Atlas em 1× e 2× | [GPS](provas/gps-Normal.json) | [GPS](provas/gps-Hard.json) |
| 493 contagens da Pokédex | [AREA](provas/area-Normal.json) | [AREA](provas/area-Hard.json) |
| Finneon e Lumineon em Surf | [Encontros](provas/fauna-Normal.json) | [Encontros](provas/fauna-Hard.json) |

- O [registro de 96.6](atlas_lunar.py) acrescenta o layout 1833 aos índices de campo, menu e Dive. A câmera usa a tabela de água nativa, sem o desvio gráfico do piloto. Foram comparadas 120 posições na divisa e oito fases da água. Os 533 mapas retornaram o endereço esperado por número, layout e dois cantos.
- A [sonda de GPS](linha.s) substitui temporariamente as coordenadas na RAM, chama a rotina do jogo nas 2.968 posições e restaura a posição a cada linha. No menu aberto pelo controle em quatro locais, as 161 casas de areia ficaram fora da água nos dois níveis do Atlas, inclusive na margem leste.
- As seis travessias pelo porto e os 29 saves da IA 3 passaram pelo Continue. Houve captura de Cresselia e Darkrai nas duas ordens, retorno de Shaymin, revisão das capturas antigas e da escada de Cerulean. Na Hard, o personagem ficou parado após um comando na ida e outro na volta. O teste agora aguarda a mudança de posição na ida e na volta e falha após quatro tentativas.
- A AREA mantém a tabela da campanha. Cinco dos 2.539 registros mudaram. As contagens nativas totalizaram 977 locais, com Phione sem marcador. Conferimos o menu de oito espécies. Finneon e Lumineon têm 131 posições cada, distribuídas em cinco páginas de 32, 32, 32, 32 e 3. O último ponto é (99,35).
- O mapa 96.6 usa o habitat 76.18. Em cópias posicionadas na curva, os dois peixes apareceram por movimento, sem Repel. No primeiro ensaio, o Mudkip da gravação de referência desmaiou na Hard antes da fuga de Lumineon. Repetimos com a equipe de 24 insígnias. A fuga e a volta ao Surf passaram nas duas edições. Para Finneon, usamos a partida com uma insígnia de cada região.

**Antes de distribuir a v13**, reservar os endereços na montagem definitiva, substituir a implantação de teste da costa e do Atlas e repetir a validação no binário resultante. As tabelas provisórias usam espaços vazios em `0x4DC000` e `0x4EF000`. A rotina de Continue em `0x4E9F80` muda com a transferência. A cópia conserva os demais bytes ocupados do antigo banco de treinadores. A saída temporária da IA 3 permanece excluída. Faltam a viagem rápida e a fuga por item. Nenhuma ROM ou patch da v13 acompanha a entrega.

## Reproduzir

Na raiz, use Python 3.11 ou superior e Pillow. O primeiro comando confere os registros sem emulador. O segundo exige a pasta [base230](../../mods/hoenn/gen1-4-npc-117/README.md) com os GBAs anteriores à correção do gráfico, uma pasta `base228` com o [par do #228](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/6b8a9bc9878c44f1fc2a6c24ec7fcec2b3330593/roms) e GNU Arm Embedded Binutils no PATH. Ele confere as duas ordens e reconstrói as cópias em memória. Use `--games` para indicar outra pasta quando a campanha avançar.

```bash
q=Aqui/integracao-ia1-pos-228
python3 -B "$q/conferir_lunar.py"
python3 -B "$q/conferir_lunar.py" --games "$base230" --base228 "$base228"
```

Para repetir as sessões, instale também o compilador C e libmgba-dev 0.10.5. Escolha a pasta da revisão #230 em `games`. Os comandos gravam os relatórios em uma pasta temporária e descartam as ROMs de teste.

```bash
set -eu
q=Aqui/integracao-ia1-pos-228
games="$base230"
out=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
cc -O2 -shared -fPIC Aqui/ia5-camaras-e-treino/golpes/estado.c -lmgba -o "$out/estado.so"
for ed in Normal Hard
do
    python3 -B "$q/reproduzir.py" "$games" "$out/campo.so" "$out" "$ed"
    python3 -B "$q/equipes.py" "$games" "$out/estado.so" "$out" "$ed"
    python3 -B "$q/equipes.py" "$games" "$out/estado.so" "$out" "$ed" --lunar
done
```
