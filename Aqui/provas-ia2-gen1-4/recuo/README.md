# Cinnabar e Rotas 104, 115 e 123

**IA 2 · Normal e Hard da Gen 1–4 · [Casos 04, 06 e 14 do alerta permanente](../../alerta-visual-234/README.md).** Base do [#256](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/256) em `1d7b7f47`. [Montagem e hashes](../../../mods/hoenn/gen1-4-recuo/README.md) · [Downloads](../../../roms/README.md) · [Testes](../../../tools/hoenn/test_gen1_4_recuo.py) · [Arquivos conferidos](SHA256SUMS)

## Cinnabar

O terminal passou a começar um tile à direita. O telhado, a parede e a plataforma se alinham à borda oeste da ilha. A primeira tentativa de diminuir a fachada deixou a janela redonda cortada. A composição atual preserva as duas janelas, a porta, a rampa e a aproximação do barco.

| Edição | Antes | Depois |
| --- | --- | --- |
| Normal | ![Ilha antes](mapas/antes/Normal/37-8.png) | ![Ilha depois](mapas/depois/Normal/37-8.png) |
| Hard | ![Ilha antes](mapas/antes/Hard/37-8.png) | ![Ilha depois](mapas/depois/Hard/37-8.png) |

**Teste de compatibilidade.** O mesmo lugar (4,15) aceitava duas formas de deslocamento. Quem estava a pé volta na tábua em (5,15). Quem estava em Surf permanece na água em (4,15). O primeiro quadro é conferido antes de andar. Em seguida o teste atravessa a porta do terminal 76.47 ou passa debaixo da plataforma, salva, reinicia, volta e salva outra vez. Os ensaios da costa repetem os dois níveis em (8,15) e a entrada pela Rota 21.

| Edição | SAVE na ponta antiga | Continue a pé | Continue em Surf | Acesso ao barco |
| --- | --- | --- | --- | --- |
| Normal | ![Antes](Normal/ponta-base-continue.png) | ![A pé](Normal/ponta-atual.png) | ![Surf](Normal/surf-atual.png) | ![Barco](Normal/porta-barco.png) |
| Hard | ![Antes](Hard/ponta-base-continue.png) | ![A pé](Hard/ponta-atual.png) | ![Surf](Hard/surf-atual.png) | ![Barco](Hard/porta-barco.png) |

## Rota 104 ao sul de Rustboro

A tela de (38,15) mostrava ondas onde a mata acabava. A correção alcança o que a câmera vê fora do mapa. A leste, o jogador alcança o PP Up, recolhe o item uma vez e volta após Continue. O limite impede sair da grade. Foram repetidas a chegada a Rustboro, a passagem para Littleroot e a travessia de Surf para a Rota 105, com reinício no vizinho e regresso.

| Edição | Antes | Depois | Coleta | Costa oeste |
| --- | --- | --- | --- | --- |
| Normal | ![Antes](Normal/item-base-continue.png) | ![Depois](Normal/item-atual.png) | ![Item](Normal/item-coleta.png) | ![Mar](Normal/mar-atual.png) |
| Hard | ![Antes](Hard/item-base-continue.png) | ![Depois](Hard/item-atual.png) | ![Item](Hard/item-coleta.png) | ![Mar](Hard/mar-atual.png) |

## Volta a pé nas Rotas 115 e 123

O controle do #256 tenta subir em (31,70) ou andar para leste diante de cada barreira da Rota 123 e fica parado. A nova versão passa, salva na abertura, reinicia e volta pelo mesmo lugar. A fileira vizinha ainda permite saltar.

| Trajeto por edição | Passagens livres | Saltos de controle | Passos de ida e volta |
| --- | --- | --- | --- |
| Rustboro (22,0) pela 115 até o exterior de Meteor Falls (27,38) | (31,69) | (30,68) → (30,70) | 118 |
| Rota 118 (79,10) pela 123 até a Rota 122 (19,39) | (42,17), (56,17), (71,15) e (81,17) | (72,16) → (70,16) | 298 |

| Local | Bloqueio | Continue na abertura | Salto preservado | Destino |
| --- | --- | --- | --- | --- |
| 115 · Normal | ![Antes](Normal/115-bloqueio.png) | ![Depois](Normal/115-abertura-continue.png) | ![Salto](Normal/115-salto-pouso-depois.png) | ![Fim da ida](Normal/rota115-chegada.png) |
| 115 · Hard | ![Antes](Hard/115-bloqueio.png) | ![Depois](Hard/115-abertura-continue.png) | ![Salto](Hard/115-salto-pouso-depois.png) | ![Fim da ida](Hard/rota115-chegada.png) |
| 123 · Normal | ![Antes](Normal/123b-bloqueio.png) | ![Depois](Normal/123b-abertura-continue.png) | ![Salto](Normal/123-salto-pouso-depois.png) | ![Fim da ida](Normal/rota123-chegada.png) |
| 123 · Hard | ![Antes](Hard/123b-bloqueio.png) | ![Depois](Hard/123b-abertura-continue.png) | ![Salto](Hard/123-salto-pouso-depois.png) | ![Fim da ida](Hard/rota123-chegada.png) |

[Outras passagens na Normal](Normal/) · [Outras passagens na Hard](Hard/)

## Mapas inteiros

Os panoramas reúnem vistas do mGBA em instantes diferentes. Um NPC móvel pode aparecer em posições distintas ou na junção entre duas câmeras. Para verificar colisão e presença, usar os quadros e os comandos da partida.

| Mapa | Normal | Hard |
| --- | --- | --- |
| Cinnabar | [antes](mapas/antes/Normal/37-8.png) · [depois](mapas/depois/Normal/37-8.png) | [antes](mapas/antes/Hard/37-8.png) · [depois](mapas/depois/Hard/37-8.png) |
| 104 | [antes](mapas/antes/Normal/0-19.png) · [depois](mapas/depois/Normal/0-19.png) | [antes](mapas/antes/Hard/0-19.png) · [depois](mapas/depois/Hard/0-19.png) |
| 115 | [antes](mapas/antes/Normal/0-30.png) · [depois](mapas/depois/Normal/0-30.png) | [antes](mapas/antes/Hard/0-30.png) · [depois](mapas/depois/Hard/0-30.png) |
| 123 | [antes](mapas/antes/Normal/0-38.png) · [depois](mapas/depois/Normal/0-38.png) | [antes](mapas/antes/Hard/0-38.png) · [depois](mapas/depois/Hard/0-38.png) |

## O que ainda exige revisão

[ledges.py](ledges.py) percorre 2.048 mapas por edição. Nos 80 mapas com saltos de direção 56–59, reúne o terreno caminhável por altura, registra portas e saídas e procura trajetos de sentido único entre essas áreas. O total passou de 2.003 a 1.997 casas com esse comportamento. Apenas 0.30 e 0.38 mudaram. A [triagem](triagem/) passou de 44 pares em 24 mapas para 42 em 22. Esses 22 mapas precisam de inspeção. Scripts, NPCs, caminhos que saem do mapa e outras habilidades podem mudar o resultado. Manter os atalhos com retorno legítimo.

O caso 10 segue aberto nas ROMs deste diretório. A bateria antiga de (0,16) ainda encontra a saída oeste bloqueada na Rota 114. Os 624 passos de Surf e 34 mudanças de mapa por edição foram repetidos **a partir do mar**, separados dessa bateria do rio.

## Reprodução e alcance dos resultados

- [campo.zip](campo.zip) contém as 17 partidas por edição de [recuo.py](recuo.py) e [rota.py](rota.py), com comandos, imagens e baterias. São 15 saves anteriores reabertos, 32 ciclos novos de SAVE, reinício e Continue e 482 passos verificados por edição, incluindo os dois trajetos longos. [mapas.py](mapas.py) prepara câmeras separadamente.
- [regressoes.zip](regressoes.zip) reúne as retomadas de Fallarbor, dos quatro protagonistas, dos ginásios, de Lavender Norte e da costa, a triagem das margens, o rio, o mar, os 36 saves de Water Path, travessias, portos e os testes lunares de portas, Surf e Pokédex. O [manifesto do ensaio do rio](rota114.json) compara as baterias do #253 com esta etapa. As provas de #256 continuam no diretório de Lavender Norte.
- Velocidade livre do mGBA, texto rápido, bateria de 24 insígnias, posição inicial preparada e Repel. Para os percursos longos, os treinadores da rota foram registrados como vencidos. Para atravessar Rustboro, a cena do cientista já tinha passado. O teste acompanha cada passo por comando e lê mapa, posição e modo de locomoção. A campanha sem preparações e o equilíbrio das batalhas ficam fora desse ensaio.

Usar na raiz um clone com o histórico, Python 3 sem `-O`, Pillow, unzip, compilador C, libmgba e GNU Arm Embedded Binutils. A [montagem](../../../mods/hoenn/gen1-4-recuo/README.md) descreve como comparar o par byte a byte.

```bash
set -eu
d=Aqui/provas-ia2-gen1-4/recuo
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4*.py'
bash "$d/regressoes.sh" "$(mktemp -d)/rodada"
```

As cinco edições abriram localmente no Chromium. Os hashes em `games/` coincidiram com os dois downloads Gen 1–4. Confirmar o Pages público após integrar a alteração.
