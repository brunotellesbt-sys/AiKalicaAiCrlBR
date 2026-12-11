# Dewford · Ajuste de IVs e herança de Phione

Na Normal e na Hard Gen 1–4, o treinador da barraca de Dewford oferece dois ajustes para Pokémon a partir do nível 50. **Set IV to zero** custa uma Bottle Cap comum e zera o IV efetivo do atributo escolhido. **Restore original IV** recupera o valor de nascimento gratuitamente, inclusive depois do Hyper Training. A prévia mostra o Pokémon, o atributo, o valor atual e o valor que será aplicado. A tampinha é consumida ao confirmar. O menu anterior de Hyper Training continua oferecendo 31 para um atributo com a Bottle Cap ou para todos com a Gold Bottle Cap. [Patches para a campanha de Four Island do #175 e instruções](../../../mods/hoenn/gen1-4-dewford-ivs/README.md)

## O que Phione herdou

Manaphy segurava um Power Bracer, que determina a herança de Ataque. Depois de zerar o IV efetivo dele, depositamos Manaphy e Ditto na creche, caminhamos até a geração do ovo e o recebemos do atendente. O jogo foi salvo e reaberto pelo Continue. Em cada edição, o ovo continha Phione, com o IV de Ataque original de Manaphy e os seis ajustes de zero desligados.

| Edição | IV de Ataque de Manaphy ao nascer | IV efetivo após o treino e o Continue | Ataque na ficha antes → depois | IV de Ataque no ovo | Provas |
| --- | ---: | ---: | ---: | ---: | --- |
| Normal | 19 | 0 | 153 → 141 | **19** | [Medições](Normal.json) · [Save com o ovo](ovo-Normal.sav) |
| Hard | 7 | 0 | 145 → 141 | **7** | [Medições](Hard.json) · [Save com o ovo](ovo-Hard.sav) |

O #175 corrigiu a primeira chegada a Four Island. Com os IVs instalados, a cena do rival terminou na ilha tanto ao chegar por Surf na casa (0, 35) quanto ao entrar por terra. O Continue preservou a posição, e a segunda chegada por Surf dispensou o rival nas duas edições. [Resultados por edição e tipo de chegada](four-island.json)

A conferência com as IAs que trabalhavam em paralelo identificou duas sobreposições no rascunho. Realocamos o serviço e repetimos o balcão e a creche nas candidatas com as câmaras do #177 e com Lavender do #178. O montador também reproduziu as duas composições do #176 com Four Island. [Resultados por base e edição](compatibilidade.json)

## Cobertura no mGBA

- **Seis atributos.** Zeramos e restauramos cada atributo separadamente. O teste comparou os IVs efetivos com os que alimentam a tela de resumo e conferiu os atributos recalculados. Também zeramos Ataque e Velocidade ao mesmo tempo, salvamos e reabrimos. Restaurar só o Ataque manteve a Velocidade em zero.
- **Tampinhas.** Compramos quatro Bottle Caps por ₽100.000 cada e uma Gold Bottle Cap por ₽500.000 na Battle Frontier. Conferimos o saldo e o estoque após cada compra. Tanto a comum quanto a dourada levaram os IVs a 31 no atendimento original. Um atributo de nascimento 31 pôde voltar a 31 depois de passar por zero.
- **Recusas e cancelamento.** Conferimos a recusa de um Pokémon no nível 30, de um ovo, de serviço sem tampinha e de repetição do ajuste. Cancelar a prévia de zero ou de restauração preservou os valores e o inventário.
- **Loja de EVs do #170.** A caminhada desde o porto, o catálogo de 13 itens, a compra, o cancelamento, os limites de 252 por atributo e 510 no total, o reset e o Continue reproduziram os resultados do balcão anterior nas duas candidatas.

Os testes partiram de cópias dos saves de creche que já continham Manaphy e Ditto. Para abreviar a preparação, ajustamos a experiência, o dinheiro e o Power Bracer e posicionamos o jogador nos balcões e na creche. As compras, os ajustes, a geração e entrega do ovo e o salvamento passaram pelos controles e scripts do jogo. [Saves de origem e provas anteriores de eclosão](../../IA5-PHIONE-E-ECOLOGIA.md) · [Teste reproduzível](../../../mods/hoenn/gen1-4-dewford-ivs/test_services.py)
