# Fallarbor e a vista das Rotas 113 e 114

**[Fallarbor após o #293](../../ia5-camaras-e-treino/wally/README.md)** · As imagens atuais mostram o museu, o telhado do ginásio e a mata nas divisas. As capturas abaixo antecedem a nova fachada.

**[Alerta permanente #234](../../alerta-visual-234/README.md) · IA 2 · casos 01 e 02.** [Montagem e patches](../../../mods/hoenn/gen1-4-fallarbor/README.md) · [Normal `710ca620` e Hard `7078c669`](../../../roms/README.md) · [Saves, capturas e comandos](campo.zip) · [Regressões nas duas edições](regressoes.zip) · [Teste](../../../tools/hoenn/test_gen1_4_fallarbor.py)

A calçada sai da loja, contorna o ginásio com duas casas de largura e chega à porta. A mata ao sul começa após a última linha onde o jogador pode andar. Na Rota 114, o barranco faz a curva por trás das árvores. A comparação usa a mesma partida antes e depois da montagem de Fallarbor. As imagens são novas capturas do mGBA.

## Normal

| Cena | Costa em `c3bd0be9` | Fallarbor |
| --- | --- | --- |
| 01 · Lado direito do ginásio em (17,19) | ![Normal 01 antes](Normal/01-foto.png) | ![Normal 01 depois](Normal/01-retorno.png) |
| 02 · Mata em (2,24) | ![Normal 02 antes](Normal/02-foto.png) | ![Normal 02 depois](Normal/02-retorno.png) |
| Linha 25 em (11,25) após Continue | ![Normal linha 25 antes](Normal/sul-base-continue.png) | ![Normal linha 25 depois](Normal/sul-atual.png) |
| Barranco visto em Surf em (32,28) na Rota 114 | ![Normal curva antes](Normal/rio-base-continue.png) | ![Normal curva depois](Normal/rio-atual.png) |

| Entrada pela Rota 114 | Entrada pela Rota 113 | Volta do ginásio |
| --- | --- | --- |
| ![Normal oeste](Normal/oeste-ida.png) | ![Normal leste](Normal/leste-ida.png) | ![Normal fachada](Normal/fachada.png) |

Mapas completos por câmeras sobrepostas. A segunda câmera cobre o retângulo ocupado pelo personagem. A água e os NPCs podem variar.

- Fallarbor · [Antes](mapas/antes/Normal/0-13.png) · [Depois](mapas/depois/Normal/0-13.png)
- Rota 113 · [Antes](mapas/antes/Normal/0-28.png) · [Depois](mapas/depois/Normal/0-28.png)
- Rota 114 · [Antes](mapas/antes/Normal/0-29.png) · [Depois](mapas/depois/Normal/0-29.png)

## Hard

| Cena | Costa em `c3bd0be9` | Fallarbor |
| --- | --- | --- |
| 01 · Lado direito do ginásio em (17,19) | ![Hard 01 antes](Hard/01-foto.png) | ![Hard 01 depois](Hard/01-retorno.png) |
| 02 · Mata em (2,24) | ![Hard 02 antes](Hard/02-foto.png) | ![Hard 02 depois](Hard/02-retorno.png) |
| Linha 25 em (11,25) após Continue | ![Hard linha 25 antes](Hard/sul-base-continue.png) | ![Hard linha 25 depois](Hard/sul-atual.png) |
| Barranco visto em Surf em (32,28) na Rota 114 | ![Hard curva antes](Hard/rio-base-continue.png) | ![Hard curva depois](Hard/rio-atual.png) |

| Entrada pela Rota 114 | Entrada pela Rota 113 | Volta do ginásio |
| --- | --- | --- |
| ![Hard oeste](Hard/oeste-ida.png) | ![Hard leste](Hard/leste-ida.png) | ![Hard fachada](Hard/fachada.png) |

Mapas completos por câmeras sobrepostas. A segunda câmera cobre o retângulo ocupado pelo personagem. A água e os NPCs podem variar.

- Fallarbor · [Antes](mapas/antes/Hard/0-13.png) · [Depois](mapas/depois/Hard/0-13.png)
- Rota 113 · [Antes](mapas/antes/Hard/0-28.png) · [Depois](mapas/depois/Hard/0-28.png)
- Rota 114 · [Antes](mapas/antes/Hard/0-29.png) · [Depois](mapas/depois/Hard/0-29.png)

## Percursos e limites das provas

Cada edição usa seis saves da camada da costa, 104 passos conferidos e mais dez ciclos de SAVE, reinício e Continue. As seis janelas de mapa contêm 302 leituras de células alteradas por edição, contando repetições. O teste verifica o conteúdo da janela antes do primeiro passo. A posição inicial, as 24 insígnias, o Repel e o texto rápido são preparações do ensaio. Os deslocamentos, portas e salvamentos usam os controles no mGBA sem limite de velocidade.

| Registro por edição | O que deve acontecer |
| --- | --- |
| `01.json` | Chegar pela calçada e entrar por (14,22). Salvar em 87.3, (27,56), sair em (14,23) e retornar ao ponto da foto pelo outro lado da calçada. |
| `02.json` | Descer de (2,23), conferir (2,24) e percorrer y=25 de x=0 a 19. Tentar descer em cada coluna e voltar após SAVE no outro extremo. |
| `sul.json` | Reabrir uma partida salva em (11,25), anteriormente sob a copa. Chegar à parede, verificar o bloqueio e retornar. |
| `oeste.json` | Sair da Rota 114 em (39,16), reabrir em Fallarbor e voltar em y=18. |
| `leste.json` | Sair da Rota 113 em (0,14), reabrir em Fallarbor e voltar em y=17. |
| `rio.json` | Retomar em Surf na Rota 114 e conferir o barranco até y=32, a volta até y=26 e o retorno ao início. |

O arquivo de regressões inclui a repetição dos 28 saves da [costa](../costa-234/README.md), portos, Water Path, quatro protagonistas, ginásios, a triagem de margens e os seis saves da [cachoeira](rota114/README.md). Os quatro caminhos de subida e descida da queda passam. **Caso 10 aberto.** Voltar a (0,16) em Surf e pressionar para oeste continua sem levar ao corredor de Cinnabar e Meteor Falls. [O teste](rio.py) documenta esse bloqueio anterior à ligação. Não usar o bloqueio como condição de aprovação da nova rota. A Rota 104 e a auditoria de ledges têm provas próprias a fazer.

## Como repetir

Primeiro executar a [montagem a partir do #253](../../../mods/hoenn/gen1-4-fallarbor/README.md) e manter a variável `run` no mesmo terminal. Usar Pillow e libmgba-dev. A seção de regressões da [costa](../costa-234/README.md) usa o par intermediário. Para repeti-la no par com Fallarbor, informar `roms` como diretório das ROMs de destino, usar outra pasta de saída e preservar os arquivos históricos.

```bash
set -eu
f=Aqui/provas-ia2-gen1-4/fallarbor-234
lib="$run/campo.so"
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$lib"
for ed in Normal Hard; do
  python3 "$f/campo.py" "$lib" "$run/costa" roms "$run/campo" "$ed"
  python3 "$f/mapas.py" "$lib" "$run/costa" "$ed" "$run/antes" 26
  python3 "$f/mapas.py" "$lib" roms "$ed" "$run/depois" 28
done
python3 "$f/rio.py" "$lib" roms "$run/rio"
(cd "$f" && sha256sum -c SHA256SUMS && cd rota114 && sha256sum -c SHA256SUMS)
```
