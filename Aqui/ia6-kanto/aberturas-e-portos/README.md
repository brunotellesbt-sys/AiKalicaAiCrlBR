# IA 6 · Aberturas, primeiro terminal e Good Rod

Este lote complementa a prova dos quatro destinos do terceiro rival. Os ensaios partem de saves do começo da campanha e percorrem o acesso ao primeiro terminal nas duas ROMs públicas. Os bancos de insígnias de Kanto, Hoenn e extras são conferidos no trajeto. Texto FAST e fast-forward nativo foram usados. [Primeiro lote e hashes das ROMs](../primeira-rodada/README.md)

## Resultados dos percursos

| Abertura | Partida retomada | Primeiro terminal e chegada |
| --- | --- | --- |
| Kanto, Pallet | Em frente ao laboratório, após a batalha de Leaf | Cais de Pallet → Vermilion |
| Hoenn, Littleroot | Em frente ao laboratório, após receber Mudkip e antes do duelo da Rota 103 | Cais de Petalburg na Rota 104 → Slateport |

Foram usadas as duas edições, com **zero insígnias** ao embarcar e ao desembarcar. Em Kanto, as duas usaram a bateria publicada da Normal. Em Hoenn, cada edição retomou sua bateria inicial. A ida a pé passou por Oldale, pelo duelo do rival da Rota 103, pelo retorno a Birch, pela demonstração de Wally e pela conversa com Scott. A travessia saiu de Petalburg pela Rota 104 e embarcou pelo menu da World Ferry. Os caminhos foram percorridos pelos controles, usando somente as transições do jogo.

O teste de Kanto usou a bateria original. Em Hoenn, foram usadas cópias com os PS e atributos do inicial preparados e com encontros aleatórios desativados no emulador para abreviar o ensaio. Os combates necessários e as conversas ocorreram normalmente. As posições, insígnias e flags da campanha vieram do jogo. Esta prova estabelece que dá para alcançar a rede antes da primeira insígnia nessas duas cidades iniciais. A regra nova da trava, os encontros do terceiro rival e as demais cidades iniciais exigem testes próprios. [Abertura em Pallet](../README.md#abertura-em-pallet) · [Abertura em Littleroot](../../IA2-DIARIO-GEN1-4.md) · [Controles e resultados](controles-e-resultados.json) · [Capturas](aberturas-portos.png)

### Uso na trava do terceiro rival

Os pontos comprovados na rodada anterior são acessíveis pela rede dessas duas aberturas. A primeira pista de Kanto pode apontar para o terminal de **Pallet** e dali a **Vermilion**. A de Hoenn pode indicar o **cais de Petalburg**, com embarque para **Slateport**. Os guias devem apontar um destino que ainda esteja pendente e que a partida consiga alcançar naquele momento. Para os marcos 7, 11, 15 e 18, conferir também se as missões em andamento mantêm pelo menos um caminho para cada vitória ainda exigida.

## Residências e entrega pelo pai

As duas ROMs públicas têm a mesma tabela compilada de 31 residências (`sJourneyFamilyHomes`, endereço `0x088a9e7c`, 372 bytes, SHA-256 `e1375a7baf1cc95ae30893a136653e7697b6c33d2df4e44b3ad3ee5905fa7b2e`). Apenas nove têm o papel de pai no elenco da casa selecionada. As 22 restantes incluem Pallet e Littleroot. A inspeção é da tabela de papéis da casa, por isso outros pontos de encontro da família, como Norman em Petalburg, têm de ser considerados à parte. [Tabela por residência](residencias-good-rod.tsv) · [Papéis na fonte da família](../../../tools/hoenn/family.c)

**Consequência para a implementação.** Usar a mesma rotina de entrega nos lugares com o pai presente e nos pontos de visita do pai nas demais aberturas. A entrega deve estar disponível depois do inicial e antes da primeira saída para pescar. A visita é uma proposta para as casas sem o personagem. Conferir a posição do ator com o layout e preservar os eventos da família e do professor. Testar primeiro Pallet, Littleroot e uma casa que já tem o papel de pai. Usar o mesmo controle de entrega para os pescadores de Fuchsia e da Rota 118, a posse na mochila ou PC e a nova tentativa depois de abrir espaço na bolsa. [Esboço e critérios da Good Rod](../../ESBOCO-CAPTURAS-GEN1-4.md)

Os 21 testes locais de travas, itens iniciais e família passaram novamente. As travas propostas ainda precisam de teste na candidata que as implementar.
