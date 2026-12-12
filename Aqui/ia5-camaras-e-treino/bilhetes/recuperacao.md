# IA 5 · Recuperar o Eon Ticket perdido e viajar com os dois bilhetes

**Se a distribuição antiga terminou com a bolsa cheia, libere um espaço nos itens-chave e procure o atendente no segundo andar do Centro Pokémon de Oldale.** Fale com ele para receber o Eon Ticket. Se o bilhete estiver guardado no PC, retire a cópia existente. A reposição também funciona nos outros 16 balcões da tabela de testes.

Essa opção foi testada nas candidatas Gen 1–4 Normal e Hard que incluem os PRs #189 e #190. A publicação das ROMs cabe à IA 1. [Patch cumulativo e instruções de reprodução](../../../mods/hoenn/gen1-4-eon-ticket/README.md)

## Quem pode recuperar

Na v11 do #188, o atendente podia autorizar a viagem mesmo sem conseguir colocar o bilhete na bolsa. O [#189](README.md) impede novas perdas. A correção atual também atende quem já salvou depois da falha.

O save antigo não registra por que o item está ausente. O atendente oferece outra via somente quando todas as condições abaixo se aplicam.

- A distribuição acabou e a viagem a Southern Island está autorizada.
- O jogador ainda não apresentou o bilhete nem derrotou ou capturou o Pokémon da ilha.
- O Eon Ticket está ausente tanto da bolsa quanto do PC.

O jogo verifica as condições ao entrar no andar e ao falar com o atendente. Isso cobre quem salvou na frente dele. Se a bolsa continuar cheia, há um aviso e o jogador pode voltar depois. Nenhum item entra automaticamente ao carregar a partida.

## Se a partida já passou pelo #191

A [integração do #191](../../../mods/hoenn/gen1-4-birth-island/README.md) preservou o estado de quem já havia perdido o bilhete. Reabri o save da falha original nessa versão, falei com o atendente, salvei pelo menu e reiniciei. A bolsa continuou com zero Eon Tickets. Em seguida, apliquei o BPS incremental do #192 à ROM do #191. Ao abrir o mesmo save e conversar novamente, o jogador recebeu um bilhete. A quantidade permaneceu em um após salvar, reiniciar e repetir a conversa nas duas edições.

[Teste de migração](migrar.py) · [Normal](migracao-Normal.json) e [2 saves](migracao-Normal.zip) · [Hard](migracao-Hard.json) e [2 saves](migracao-Hard.zip)

## Resultados no mGBA

| Ensaio | Normal | Hard |
| --- | --- | --- |
| Save com a falha do #188 aberto na candidata | Recebeu um Eon Ticket | Recebeu um Eon Ticket |
| Subir pela escada, recuperar e descer | 17 de 17 balcões | 17 de 17 balcões |
| Estados que devem recusar a reposição | 6 de 6 | 6 de 6 |
| Embarque com o Eon Ticket recuperado e Continue em Southern Island | Latios nº 381 após a notícia vermelha | Latias nº 380 após a notícia azul |
| Eon Ticket e AuroraTicket juntos em Lilycove | Duas ordens e cancelamento | Duas ordens e cancelamento |
| Vermilion → Birth Island de Kanto → Vermilion | Continue no triângulo e na volta | Continue no triângulo e na volta |

Os 17 balcões incluem 15 Centros Pokémon de Hoenn, a Liga de Ever Grande e a Battle Frontier. Os seis controles partiram do mesmo save com falha. Em cópias separadas, o teste retirou a autorização, marcou apresentação, nocaute ou captura, ou colocou um bilhete na bolsa ou no PC. A conversa e a nova entrada no andar preservaram cada estado. A distribuição regular com a bolsa cheia também passou pelo aviso do #189 e pela nova tentativa.

## Como foram feitas as viagens

1. Na v11, o jogador recebeu o S.S. Ticket da mãe e escolheu a cor da notícia. Com a distribuição do Mystery Gift preparada, o atendente de Oldale consumiu a entrega sem entregar o Eon Ticket. O teste salvou pelo menu e reabriu a partida na candidata. Repetiu a tentativa com o bolso cheio e conseguiu receber depois de liberar espaço.
2. Do save recuperado, o jogador caminhou desde a área do ginásio de Mossdeep até o Centro Espacial. O cientista do primeiro andar entregou o AuroraTicket pelo [evento do #190](../../provas-gen1-4/ia4/deoxys/README.md). O jogo preservou os três bilhetes depois de salvar e reiniciar.
3. Em cópias de uma mesma partida, a atendente de Lilycove ofereceu Southern Island e Birth Island. O teste viajou nas duas ordens. No terceiro caso, cancelou o primeiro embarque, salvou, reabriu e fez as duas viagens. Cada retorno terminou dentro do porto em (8, 11).
4. Em outra cópia, o jogador recebeu o Tri-Pass em One Island, pegou o Ruby em Mt. Ember e o entregou a Celio. O jogo trocou o Tri-Pass pelo Rainbow Pass. Depois da conversa com o capitão e da saída do S.S. Anne, o jogador salvou em Vermilion, reabriu e escolheu a balsa para Birth Island. A chegada foi no cais de Kanto (36, 58). Caminhou até o triângulo (36, 56), salvou, reabriu e retornou de barco a Vermilion (23, 32). Apenas o AuroraTicket ficou marcado como apresentado.

**Limites do percurso.** As provas partem de cópias dos [saves de 24 insígnias da IA 2](../../provas-ia2-gen1-4/24-insignias/). O teste preparou a pendência de distribuição, os bolsos cheios e os controles de recusa. O posicionamento abreviou a viagem entre cidades, o acesso às escadas, a chegada à sala do Ruby, a volta a Celio e os deslocamentos até a cabine do capitão e a saída do navio. Os scripts do jogo entregaram os bilhetes, os passes e o Ruby. O ensaio não valida o recebimento externo do Mystery Gift nem a campanha inteira de Sevii. A visita de Kanto parou no triângulo antes da batalha. O #190 cobre a captura e o bloqueio da duplicação. O fornecedor do Old Sea Map continua em aberto.

## Dados para repetir ou conferir

| Edição | Perda e reposição | Viagens |
| --- | --- | --- |
| Normal | [Resultado](recuperacao-Normal.json) · [5 saves](recuperacao-Normal.zip) | [Resultado](viagens-Normal.json) · [7 saves](viagens-Normal.zip) |
| Hard | [Resultado](recuperacao-Hard.json) · [5 saves](recuperacao-Hard.zip) | [Resultado](viagens-Hard.json) · [7 saves](viagens-Hard.zip) |

Para conferir os hashes e os resultados gravados, rode `python3 Aqui/ia5-camaras-e-treino/bilhetes/conferir.py` na raiz. Os saves `perda` e `antes-1f` saíram do #188. O save `apos-191` saiu da versão da IA 1. Os demais saíram da candidata do #192. Use cópias em uma pasta separada da sua partida.

- [recuperar.py](recuperar.py) gera os saves antigos, a tentativa sem espaço, a recuperação e a chegada a Southern Island. Lê as referências ao atendente e os pares de escadas nos cabeçalhos da ROM.
- [viagens.py](viagens.py) reabre o save recuperado do ZIP, confere o hash e registra os dois bilhetes juntos, as três escolhas iniciais em Lilycove, o embarque em Vermilion, o triângulo e o retorno. Os nomes `porto-2`, `porto-4` e `porto-6` indicam Southern Island, Birth Island e cancelamento.
