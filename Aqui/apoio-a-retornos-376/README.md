# Retomada de Surf na Rota 12 e em Birth Harbor

[Aviso #376](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/376) · [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Galeria](../../docs/design/apoio-a-retornos-376/README.md) · [Downloads do Pages](pages.json)

O #381 ampliou as duas costas. A rotina de Continue precisa reposicionar o jogador quando o save antigo o colocaria em cima de um recife. Em todas as outras casas navegáveis o jogador deve continuar parado no mesmo lugar.

## Ensaio da rotina nas duas edições

| Mapa | Casas navegáveis do #380 | Mudaram de posição | Ficaram no lugar | Casas atuais que podem salvar sem deslocamento |
|---|---:|---:|---:|---:|
| Coast23, J1171 | 40 | 8 | 32 | 72 |
| Coast01, J1632 | 60 | 14 | 46 | 108 |

Por edição, o mGBA executou 280 chamadas isoladas da rotina compilada. O teste lê as grades de origem e destino para calcular a resposta esperada. A preparação monta em RAM uma posição, uma cópia do jogador, um NPC de controle e uma vista antiga. Executa a chamada em `0x46E036`, exige a passagem por `0x4724A0` e para antes de executar a etapa anterior em `0x51AB00`. Compara as coordenadas do jogador e do ator salvo, o NPC, a limpeza da vista e o retorno da pilha. O teste usa memória de trabalho descartável e dispensa a Flash. A contagem de chamadas é separada dos testes de bateria.

## Cinco percursos de campo por edição

Cada percurso começa com uma cópia do save do [ensaio de #381](../vistas-376/), pasta `antes`. A base de 24 insígnias já estava posicionada e com repelente. O ensaio usa mGBA acelerado e texto rápido. Do primeiro Continue em diante usa o direcional e SAVE pelo menu, sem alterar a posição. Abre a nova bateria do #380 na ROM do #381, salva, reinicia e volta pelo Continue. Confere a posição, o controle, o Surf, os dois slots da Flash, a equipe, os cinco bolsos e as flags e variáveis de progresso comparadas no [teste](../../tools/hoenn/test_gen1_4_retornos_376.py).

| Pasta | Salvar no #380 | Continuar no #381 | Controle de saída e volta |
|---|---|---|---|
| Rota12-7-0 | (7,0) | (15,0) | Norte até Sea040 (16,9) e sul |
| Birth-7-0 | (7,0) | (15,0) | Norte até Sea495 (8,25) e sul |
| Cave06-0-7 | (0,7) | (8,7) | Sul até Cave06 (25,0) e norte |
| Birth-1-6 | (1,6) | (1,6) | Leste e oeste no canal |
| Canal-0-1 | (0,1) | (0,1) | Norte bloqueado pelo recife, leste e oeste livres |

Cada ZIP guarda os PNGs, as baterias antiga e nova e `resultado.json`. Cada passo registra ação, grupo, mapa, x, y, bytes livres e buffers gráficos pendentes. Os dois últimos valores são amostras no campo. O teste não usa estados instantâneos.

## Reprodução na raiz do repositório

Com Python 3, Pillow, compilador C e libmgba-dev 0.10 (ensaio em 0.10.5). Use pasta de saída vazia. A compilação inclui a ponte do próprio repositório. Os BPS reversíveis recuperam as duas camadas históricas.

```sh
set -eu
out=$(mktemp -d)
p=Aqui/apoio-a-retornos-376
cc -O2 -shared -fPIC -Itools/rom_hacks "$p/retornos.c" -lmgba -o "$out/retornos.so"
for ed in Normal Hard; do
    python3 "$p/provar.py" "$out/retornos.so" "$out/provas" "$ed"
done
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest -v \
    test_gen1_4_retornos_376 test_gen1_4_vistas_376 test_gen1_4_cameras_376
```

O Game Stability verifica a chamada nas duas ROMs da entrega e os cinco pares de baterias já publicados no #381. O conjunto de testes de Surf verifica também os novos ZIPs, a matriz de posições e os controles negativos. A execução isolada do código e a geração de novas baterias são reproduzíveis pelo comando acima. O [registro do Pages](pages.json) corresponde aos dois downloads públicos do #381 no momento da conferência. A comparação automática usa esse registro arquivado.
