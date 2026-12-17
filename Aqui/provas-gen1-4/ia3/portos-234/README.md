# Portos de Pallet, Cinnabar e Lavender · Alerta #234

**[Comparação com a candidata #248 da IA 2](../candidata-248/README.md).** As 36 partidas de Water Path passaram, o personagem ficou visível em Surf na ponte de Pallet e o passo sul permitiu salvar e voltar. Os resultados abaixo descrevem o #245.

**As portas funcionaram nas duas edições. As pendências visuais de Pallet e Cinnabar continuam abertas.** A mesma casa recebe o jogador a pé na altura 3 e em Surf na altura 1. Um reparo que escolha o modo apenas pelas coordenadas pode colocar o jogador no nível errado.

| Local após SAVE, reinício e Continue | A pé | Em Surf |
| --- | --- | --- |
| Pallet (18,25), bloco `0xF305` | ![Sobre a tábua](pe-tabua.png) | ![Tábua diante do corpo](surf-tabua.png) |
| Cinnabar (8,15), bloco `0xF3F9` | ![Sobre o cais](pe-apoio.png) | ![Sob a fachada](surf-apoio.png) |

Quadros da Normal. [148 capturas, 36 saves e dois registros com comandos](provas.zip) · [Seis partidas de origem da v10 dentro do arquivo histórico](../lavender-v10/baterias-v10.zip) · [Identidades das ROMs do #245](../water-path/README.md#repetição-local) · [Casos e divisão de responsabilidades](../../../alerta-visual-234/README.md)

## O que foi percorrido

Cada partida abre dentro da antiga pousada. O teste grava o jogo pelo menu, reinicia, sai pela porta e volta pelo lado de fora. Na entrada seguinte o jogador chega ao terminal ativo em (11,14). O roteiro salva de novo, reinicia, volta ao cais e segue em Surf por meio da pergunta do jogo. Nenhum reposicionamento foi usado entre essas etapas.

| Porto | Pousada de origem | Terminal atual | Saída e volta ao cais | Saves por edição |
| --- | --- | --- | --- | ---: |
| Pallet | 76.38 | 76.41 | 37.0 (18,24) | 7 |
| Cinnabar | 76.29 | 76.47 | 37.8 (7,15) | 6 |
| Lavender | 76.19 | 76.45 | 76.17 (11,41) | 5 |

- **05 e 12 · Pallet.** A partir da porta, faça ←, olhe para baixo e use Surf. Siga → e olhe para cima em (18,25). A tábua isolada cobre o corpo. Salve e reinicie. Faça ← ↑ → ↓ para cruzar a pé a mesma posição. Daí, ↓ e cinco passos à esquerda levam a (13,26). Segurar ↓ por 60 quadros antes e depois de Continue mantém o jogador em (13,26). A casa (13,27) contém `0x340F`. A volta ao cais funcionou.
- **06 · Cinnabar.** Para a ponta recuada, consultar a [prova dos dois níveis do #268](../cinnabar-268/README.md). No #245, olhe para baixo em (7,15), aceite Surf e faça → ↑. Em (8,15) o tablado fica na frente do personagem. Após Continue, faça ↓ → para desembarcar em (9,16). Faça ↑ ← e salve na mesma casa do tablado, agora a pé. Após o novo Continue, ← leva à porta. Rever o apoio, a extensão até o barco e as pedras com a IA 2.
- **Lavender.** A partir da porta, desça quatro casas. Aceite Surf em direção ao sul. Após Continue em (11,46), suba cinco casas até a porta. Este controle foi no estaleiro 76.17. As três margens dos casos 07–09 ficam em outro mapa, 37.30, e continuam pendentes.

Os percursos confirmam acesso, retorno e persistência dos níveis. Eles não cobrem o trajeto da balsa nem aprovam o acabamento das fachadas. A IA 2 edita os exteriores. Depois do reparo, repetir os dois níveis nos mesmos saves, conferir os mapas inteiros e as câmeras de aproximação, exigir ida e volta em (13,27) e testar a posição do barco. O roteiro abaixo reproduz o bloqueio histórico e deve acusar diferença quando ele for removido.

## Repetir a medição do #245

Use os [requisitos da bancada de Water Path](../water-path/README.md#repetição-local). Na raiz do projeto, execute em uma pasta de saída nova.

```bash
set -eu
out=$(mktemp -d)
cc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
python3 -m unittest discover -s tools/hoenn -p 'test_portos_234.py' -v
python3 -B Aqui/provas-gen1-4/ia3/portos-234/portos.py "$out/mgba.so" "$out/portos"
```
