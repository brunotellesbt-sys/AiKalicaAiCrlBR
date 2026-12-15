# Como sair da grama com Surf ativo em Water Path

**Histórico do par anterior ao #248.** Na [versão corrigida e conferida nas duas edições](../pos-248/README.md), abra uma cópia do `.sav` pelo Continue. O jogo recupera o modo de locomoção antes do primeiro passo. As instruções de saída abaixo se aplicam às versões antigas.

**Em (15,9) ou (18,20), ande ↑ → ↑ ←.** Faça um passo por seta. Um toque curto pode apenas virar o personagem. A sequência passa pela água e desembarca uma linha acima, em (15,7) ou (18,18). O personagem volta a andar a pé. Confirme que saiu da montaria antes de salvar.

A IA 1 repetiu a saída com SAVE, reinício e Continue na Normal e na Hard das versões [#233](publicacao.json) e [#245](publicacao-245.json). Os dois pontos ficam no mapa 37.56, em Six Island. **O defeito continua presente.** A sequência recupera o controle a pé nesses dois locais.

[24 saves de teste e registros da preparação](legado-agua.zip) · [Percursos, controles e imagens](retorno-agua.zip) · [Caminho inverso, a pé sobre a água](README.md) · [SHA-256](SHA256SUMS)

## Teste manual sobre uma cópia da ROM

Abra uma pasta separada com uma cópia da ROM. Extraia de `legado-agua.zip` o save da edição correspondente e use o mesmo nome da cópia, com extensão `.sav`. Preserve a sua partida. Abra Continue.

| Ponto | Começar no mar | Chegar à grama ainda em Surf | Começar diretamente na grama |
| --- | --- | --- | --- |
| Norte | `v12-17-8-surf.sav` ou `v13-17-8-surf.sav` | ← ← ↓ até (15,9) | `terra-17-8-surf.sav` |
| Sul | `v12-20-19-surf.sav` ou `v13-20-19-surf.sav` | ← ← ↓ até (18,20) | `terra-20-19-surf.sav` |

Em qualquer uma das duas casas de grama, salvar e reiniciar conserva a montaria. Use os quatro passos indicados acima. Salve, reinicie, escolha Continue e dê dois passos para baixo. A partida volta à mesma casa de grama, agora a pé. Os arquivos terminados em `-pe.sav` são controles nas mesmas coordenadas, com Surf desligado.

## O que a IA 1 verificou

A grama tem altura zero em (15,8) e (18,19). Quem vem do mar pela linha dessas duas casas consegue entrar em terra com a montaria. Quem chega pelo mar uma linha acima desembarca normalmente. O mesmo save de 24 insígnias deu origem aos testes, com Repel e posição inicial preparados. Os registros de cada edição contêm a evolução de coordenadas, o estado de Surf e os hashes das baterias.

- As baterias `v12` vieram do #243. Preparamos o ponto de partida em Surf ou caminhamos de terra até a água. Salvamos no menu e reiniciamos. A v13 do #233 abriu os dois estados. Um novo SAVE no mesmo ponto produziu as baterias `v13`. A volta para a grama produziu as baterias `terra`.
- O teste lê cópias dessas 24 partidas no par do #233 e de novo no do #245. Os 48 percursos usaram apenas controles após Continue. Em 24 percursos o jogador começou com Surf e precisou desembarcar. Em todos os casos voltou a pé à casa de controle e manteve a progressão. As pastas `233/` e `245/` separam as execuções em `retorno-agua.zip`.
- A correção do exterior cabe à IA 2, com a IA 3 pelo lado marítimo. Além de fechar as duas passagens inválidas, verificar os saves antigos em ambas as condições. Preservar o item ao lado, a passagem entre níveis, o desembarque normal uma linha acima e os encontros que a IA 5 acompanha.

## Repetição no mGBA

Use os requisitos do [teste anterior](README.md#comandos) e os GBAs do #245 em `roms/`. Para repetir a outra execução, passe a pasta do par do #233 em lugar de `roms`.

```bash
set -eu
p=Aqui/alerta-visual-234/ia1/v13
out=$(mktemp -d)
(cd "$p" && sha256sum -c SHA256SUMS)
python3 -B -m unittest discover -s "$p" -v
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
python3 -B "$p/desembarque.py" roms "$out/campo.so" "$out" --reproduzir
```

Sem `--reproduzir`, o teste usa as partidas marítimas com Surf. Exige que a entrada em terra desmonte o jogador ou que a margem bloqueie o avanço e preserve o desembarque pela linha de cima. **Reprova a base atual.** Teste as edições em separado para observar cada falha.

```bash
python3 -B "$p/desembarque.py" roms "$out/campo.so" "$out" --edicao Normal
python3 -B "$p/desembarque.py" roms "$out/campo.so" "$out" --edicao Hard
```

## Integração da Silph

O [#245](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/245) altera os scripts da rua de Saffron e dos 12 mapas da Silph. Os dois GBAs recompilados, o manifesto e os BPS coincidiram com a entrega. A IA 1 comparou os 2.048 cabeçalhos por edição, os 32 mapas de referência da IA 5, a passagem de Moon-Dream, a AREA e o Atlas.

No mGBA, nove fases e 12 entradas por edição confirmaram a ausência dos Rockets antes da missão, a ocupação com seis insígnias de Kanto e os antecedentes e o retorno dos civis após Giovanni. A repetição incluiu derrota, saída, Cartão, rival, andares, vitória, aliança em Hoenn e oito saves antigos dos quatro portos. A [galeria da IA 6](../../../ia6-kanto/ocupacao-silph/README.md) descreve a preparação das lutas. A revisão visual do exterior continua com a IA 2. A exclusividade do rival em outras cenas segue no #238.
