# Homologação da candidata conjunta Gen 1–4

A IA 5 incorporou Porygon e Arceus às duas ROMs da IA 2 do #154 e usou as duas saídas para os retestes no mGBA 0.10.5, com avanço de quadros sem limite de velocidade. As baterias de percurso usam texto FAST. A reprodução com Python cria os dois GBAs e seus ELFs, com os hashes usados nas provas. [Montagem da candidata](../../mods/hoenn/gen1-4-joint/README.md) · [Plano da IA 1](../IA1-INTEGRACAO-GEN1-4.md)

| Percurso | O que foi conferido por edição |
| --- | --- |
| Abertura e rivais | Quatro partidas novas pelos controles. Red, Leaf, Brendan e May chegaram à cidade escolhida. As três identidades rivais permaneceram distintas do protagonista depois de salvar e reabrir. Seis saves recuperados mantiveram Red, o mapa, as insígnias e o inicial. |
| Phione e Pokédex | Manaphy e Ditto geraram Phione nas duas ordens de depósito. A espécie e a personalidade persistiram depois da eclosão e do Continue. O cruzamento de Phione com Ditto ficou sem ovo. Oito fichas exibiram as dicas corretas, incluindo a origem de Phione sem marcador de captura selvagem. |
| Sete costas e sete pousadas | O mesmo save do #151 abriu em cada ponto da candidata. Nas costas 01, 02, 03, 11, 21, 23 e 25, o personagem atravessou de Surf, salvou no mar, reabriu e voltou fisicamente à origem. Das sete pousadas de Sevii, saiu pela porta até a posição correspondente no cais. |
| Prisão Galactic | Nos centros das três celas, a colisão foi 3 antes do desfecho e 0 nas duas baterias de campanha concluída. O personagem alcançou a pé os três centros e reabriu o jogo junto à cela leste. |
| S.S. Tidal, Frontier e PWT | Com o campeão e seu bilhete, o teste começou diante do atendente de Lilycove. O personagem embarcou, encontrou Scott, descansou na cabine e reabriu a partida em Slateport. Na mesma partida, embarcou em Slateport para a Frontier, atravessou a praça e a recepção, entrou no Battle Dome e aceitou a viagem ao PWT. Salvou no saguão, reabriu e caminhou. O serviço mundial de Dewford também foi testado com 17, 18 e 20 insígnias, após a vitória sem título e com o serviço regular ativo. A praça liberou os controles depois da vitória e com cinco insígnias. |
| Porygon e Arceus | O capítulo ficou bloqueado antes da conclusão da Galactic. Nas duas variantes de pós-jogo, o jogador passou pelas nove etapas, errou uma nota, resolveu o teclado e retomou três saves. A disponibilidade do encontro original de Arceus acompanhou a captura anterior. |
| Chromium | O player abriu o GBA local de cada edição, identificou seu SHA-256, exibiu o jogo em canvas e exportou estado após mais de 360 quadros. |

No trecho cronometrado até a eclosão, cada edição processou 47.959 quadros com texto FAST, cerca de 13 min 23 s à velocidade do GBA. O mGBA sem limite levou 19,5 s na Normal e 19,7 s na Hard nesta máquina. A medição cobre esse trecho da creche.

## Provas e repetição

Os arquivos por edição contêm resultados em JSON, capturas do emulador, baterias para continuar jogando e as 14 baterias de origem para repetir as travessias. As coordenadas de partida destas foram preparadas no #151. O teste desativa encontros selvagens durante o percurso marítimo para medir a travessia e o retorno. O teste de Phione prepara os pais e o de Porygon posiciona o personagem no início de cada trecho. Os estados de campanha inicial e final vêm das baterias citadas nos relatórios. [Normal](Normal.zip) · [Hard](Hard.zip)

O comando abaixo repete os percursos da Normal. Extraia o ZIP de provas, gere a candidata e aponte `--source` para a fonte preparada do protagonista com o GBA e o ELF dessa edição sob os nomes `pokeemerald.gba` e `pokeemerald.elf`. A ponte mGBA é a mesma dos validadores do repositório.

```sh
python3 Aqui/ia5-homologacao/percursos.py \
  --edicao Normal --source /tmp/fonte-normal --library /tmp/mgba-bridge.so \
  --rom /tmp/journey-gen1-4/Pokemon-Journey-Gen1-4-Normal.gba \
  --sha256 7c04ba73375454fff65d07d11ee07404458ced2b7a79e5167e4989b0f58acbb3 \
  --saves /tmp/provas-normal/origens --saida /tmp/reteste-costas

python3 Aqui/ia5-homologacao/pos_jogo.py \
  --edition Normal --source /tmp/fonte-normal --library /tmp/mgba-bridge.so \
  --rom /tmp/journey-gen1-4/Pokemon-Journey-Gen1-4-Normal.gba --output /tmp/reteste-pos-jogo
```

A revisão visual integral dos mapas e a jornada contínua desde cada região inicial até as Ligas e o pós-jogo permanecem nas respectivas frentes. O plano ainda atribui à IA 1 a publicação e a conferência de Play e Download no Pages.
