# IA B · Provas de Surf no mGBA

> **Histórico do #404.** As saídas paralelas da 129 foram [retiradas por solicitação do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445). As provas desta página descrevem somente aquela versão. Veja o [trajeto vigente](../../../docs/design/canal-unico/README.md).

[Normal](Normal.zip) · [Hard](Hard.zip) · [11 mapas completos antes e depois](mapas.zip) · [Guia visual](../../../docs/design/surf-403/README.md) · [Reprodução](../../../mods/hoenn/gen1-4-surf-403/README.md)

Base `949922a0` (#402). Cada ZIP de edição contém `antes/campo.json`, `depois/campo.json` e as capturas originais. Os relatórios identificam as ROMs por SHA-256. As grades dos onze mapas foram comparadas entre edições. O ZIP de mapas usa a arte dos respectivos bancos da Normal, sem sprites de eventos.

| ROM | SHA-256 |
|---|---|
| Normal | `c8fa391144fb4be57abf9cc51075731f800600babc8a1bd85ac79cff0812c0da` |
| Hard | `345a6f70c451160474ff25e1d2b1bd84aab0cc93931b6b4744f813af9a8334be` |

## Método e resultados por edição

mGBA sem espera de vídeo, texto rápido. O script usa uma bateria de laboratório de 24 insígnias, posicionamento inicial por evento e Repel. Os movimentos seguintes usam botões. Não há reposicionamento no meio de um trajeto ou na volta. N e S são norte e sul, L e O são leste e oeste.

- Cinco bloqueios reproduzidos na base e abertos na nova versão, com os mesmos comandos e posição inicial.
- 52 faixas cruzadas nos dois sentidos. A soma inclui nove da Rota 6, seis a leste da 129, 31 ao sul e seis entre a junção e a curva.
- 82 passos do canal de Celadon à Rota 11 e os mesmos 82 na volta. Em Hoenn, 67 passos da saída leste da 129 até a saída sul e 67 no sentido contrário. Os registros de volta correspondem à sequência inversa das posições de ida.
- Também foram conferidos os três braços vizinhos, os desembarques nas Rotas 6 e 11 e o Big Map em 1× e 2×. A posição (51,38) da 129 passa de (128,96) a (125,96) no Atlas.
- Oito baterias novas por edição com SAVE, reinício e Continue. Verificamos controle, posição, estado de Surf, igualdade das 210 células da câmera e um passo com retorno. Nenhuma tela de erro de alocação apareceu nos percursos.

A prova cobre as passagens atribuídas à IA B. Não é uma campanha completa. No teste a pé, o marinheiro recebeu o jogador e pediu o S.S. Ticket nas duas versões. A bateria não possuía o bilhete e o embarque não foi testado.
