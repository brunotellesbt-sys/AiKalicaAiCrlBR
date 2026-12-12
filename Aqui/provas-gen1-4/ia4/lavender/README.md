# Lavender · Desembarque proposto e testes da oficina com Lavaridge

**Atualização do piloto.** A prova de Surf e da ligação com as cavernas está em [Moon-Dream Cave](piloto/README.md). A nova ilha usa 53 × 56 casas para acomodar a montanha e a praia inteira. A origem local mudou, e a porta permanece em (795, 260). O estudo inicial abaixo documenta a geometria do #199.

## Para a IA 3 e a IA 5

Proponho usar o ponto **(99, 32) do Atlas** para a Moon-Dream Cave. O desembarque aproveita a costa já visível nos dois níveis de zoom. A rota segue a terceira curva do [estudo do #194](../../ia3/pilotos/README.md#estudo-da-próxima-curva-ao-norte-de-lavender) até x=99 e então vira para o norte. O limite x=103 era uma referência de comparação. Os sete pontos novos usam a cor de mar nos dois níveis. A gruta e a praia cabem no primeiro ponto de terra ao norte.

```text
(96,37) → (96,36) → (97,36) → (97,35) → (98,35) → (99,35) → (99,34) → (99,33)
```

| Referência | Coordenadas globais | Locais para origem (761, 254) |
| --- | --- | --- |
| Emenda ao norte de Sea000 | x=769 a 774, y=296 | x=8 a 13, y=42 |
| Última linha de Surf | x=793 a 798, y=264 | x=32 a 37, y=10 |
| Primeiro passo na areia | (795, 263) | (34, 9) |
| Saída da caverna para a praia | (795, 261) | (34, 7) |
| Porta voltada para o sul | (795, 260) | (34, 6) |

O retângulo proposto de 46 × 43 casas deixa oito casas de folga lateral para a câmera. A primeira versão de 44 casas cortava essa margem a leste. A projeção considera cinco casas acima e abaixo e exclui o retângulo de Scene000. A câmera pode atravessar a emenda sul com Sea000. Conservar a ligação de Sea000 com Coast07 e a nadadora 63.

O cálculo encontrou 336 casas de água novas com e sem os nove cortes do #194. Acrescentar seis casas na última linha de Surf cobre a margem de uma casa entre o corredor e a areia. A distância mínima calculada de (771, 296) a (795, 264) é de 56 passos em cada sentido. A planilha de cores `chart_samples` informa x, y, índice em 1× e os dois bytes em 2×. O mar usa 1 e dois bytes `0x11`. A terra usa 3 e dois bytes `0x33`.

**A praia é uma proposta de geometria.** Os testes ainda precisam de uma ligação de mapa real, de câmeras em movimento, de Surf, do retorno e de Continue. O mapa costeiro e o número da porta dependem da implementação da IA 3. A IA 4 pode então trocar o destino da saída 0 em (14, 19) no mapa 83.5. A verificação confirma a reciprocidade atual dessa porta com o mapa 92.36 e das portas 1 e 2 com Cresselia e Darkrai. A IA 5 pode conferir AREA e fase de liberação com o destino definitivo. A mudança da entrada de Shaymin depende dessa troca. [Interiores atuais](../camaras/interiores/README.md)

## Oficina e Lavaridge no mGBA

O teste combina os 84 bytes da [oficina do #195](../../../ia6-kanto/interiores/README.md) e os 91 bytes de [Lavaridge do #196](../ginasios/revisao/README.md) em cópias temporárias da publicação #193. Cada BPS recebe a base original. O código autentica as duas saídas e rejeita endereços em comum. A composição conserva os dados costeiros públicos do #193. A simulação dos nove cortes é feita em memória apenas no cálculo da praia.

| Edição | SHA-256 da composição de teste | Retomada no patamar | Saída e nova entrada na torre | Ginásio de Flannery |
| --- | --- | --- | --- | --- |
| Normal | [cc5c5eb0](Normal/resultado.json) | [Antes do passo](Normal/patamar.png) · [Depois](Normal/passo.png) | [Rua](Normal/cidade.png) | [Arena](Normal/flannery.png) · [Volta](Normal/volta.png) |
| Hard | [b0b5ab90](Hard/resultado.json) | [Antes do passo](Hard/patamar.png) · [Depois](Hard/passo.png) | [Rua](Hard/cidade.png) | [Arena](Hard/flannery.png) · [Volta](Hard/volta.png) |

Na primeira partida de cada edição, o save da IA 6 começa na torre em (21, 9), onde o personagem ficava preso. O jogador desceu uma casa, caminhou até a rua, salvou, reabriu o jogo e entrou de novo na torre. Na segunda, o teste venceu os quatro duelos do terceiro rival e repetiu o percurso de Lavaridge com os oito poços, a vitória, a insígnia, a TM e as três retomadas. Foram usadas as mesmas preparações de revanches, posição inicial e atributos temporários da prova do #196. O ensaio não substitui a integração da campanha pela IA 1.

## Repetição

Use as ROMs do #191, Python 3.11 ou superior, Pillow e libmgba-dev 0.10.5. A execução parte da raiz do repositório. O programa mantém a composição em diretório temporário e salva as capturas e os resultados por edição.

```sh
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/bridge.so
for ed in Normal Hard; do
    python Aqui/provas-gen1-4/ia4/lavender/conferir.py "$ed" /tmp/birth-island /tmp/bridge.so /tmp/provas-lavender
done
```
