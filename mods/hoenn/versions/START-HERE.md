# Pokémon Journey — quatro edições GBA

**[Circuit Town · Gen 1–4](../../../docs/design/circuit-town/README.md)** · Normal `8966ac5b` e Hard `83c2607f`. No leste da Rota 25, use o PC público à esquerda da casa do Bill. Siga o passeio junto ao lago para chegar ao porto. O [Atlas, a balsa e o SAVE](../../../docs/design/circuit-town-b2/README.md) identificam Circuit Town. A oeste de x=43 continua a Rota 25.

**[Gen 1–4 · Praias das ilhotas](../../../Aqui/ia6-kanto/ilhotas/README.md)** · Seis ilhotas menores ficaram só com areia. Nas maiores, a relva baixa separa a grama alta da praia. Normal `32bb13fd` e Hard `716557e1`.

**[Gen 1–4 · Grama nas ilhotas](../gen1-4-ilhotas/README.md)** · Em 13 ilhotas do Atlas, os encontros terrestres passaram da areia para a grama alta. Após o #301, Normal `b0798804` e Hard `c3c48f57`.

**[Gen 1–4 · Nadador de Sea 31](../gen1-4-nadador/README.md)** · O nadador agora está dentro do canal ao sul de Three Isle Port. A passagem à direita dá acesso à água da enseada. Para reencontrá-lo com um save antigo, use Continue no menu do jogo.

**[Gen 1–4 · Saída sul de Three Isle Port](../gen1-4-sea31/README.md)** · Use Surf na ponta direita do píer e desça pelo canal de cinco casas até o cruzamento indicado no mapa. Para retomar um save antigo diante das pedras, abra Continue pelo menu do jogo.

**[Gen 1–4 · Rotas de Surf](../gen1-4-mar-aberto/README.md)** · O mar ficou livre de blocos de pedras repetidas. Na Rota 104, uma única fileira marca o limite junto ao barco. O canal norte de Petalburg Coast mantém cinco casas de largura.

**[Pokémon Fire Emerald · Gen 1–4](../gen1-4-fire-emerald/README.md)** · Use A ou START na abertura. SELECT deixou de trocar a versão. Após escolher o inicial, fale com o pai em casa para receber a Good Rod. Em Littleroot, fale com a mãe.

**[Gen 1–4 · Repelentes sem insígnias](../gen1-4-repel/README.md)** · Repel ₽200, Super Repel ₽350 e Max Repel ₽450. Ao terminar o efeito, “Use another?” permite repetir o mesmo tipo. No e B encerram o efeito sem gastar outra unidade.

**[Guia de encontros por rota e porcentagens · Gen 1–4](../gen1-4-encontros/README.md)** · Normal e Hard têm 2 a 3 famílias na pesca, 4 a 6 na grama e 3 a 5 no Surf, conforme os métodos disponíveis. Veja também as [praias e a casa do barqueiro de Cerulean](../../../Aqui/alerta-visual-234/ia1/praias/README.md).

**[Gen 1–4 · Porto de Pallet](../../../Aqui/ia6-kanto/pallet-lago/README.md).** Para jogar com a entrada em piso e a margem corrigida, use os [downloads atuais](../../../roms/README.md) e retome pelo Continue do jogo.

**[Gen 1–4 · Percurso e saves das margens](../../../Aqui/ia6-kanto/margens/README.md).** Os arquivos atualizados ficam em [roms/](../../../roms/README.md). Para carregar a versão nova use Continue pelo menu. Os arquivos desta pasta continuam como bases da montagem.

[Baixar Gen 1–4 Normal](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/Pokemon-Journey-Gen1-4-Normal.gba) · [Baixar Gen 1–4 Hard](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/Pokemon-Journey-Gen1-4-Hard.gba) · [SHA-256 da publicação](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json)

Na pasta [roms/](../../../roms/README.md), a [Silph](../gen1-4-ocupacao-silph/README.md) sucede a [praia de Moon-Dream](../gen1-4-lavender-lunar/README.md) do #233. Após a Silph, a montagem aplica os [oito ginásios](../gen1-4-plantas/README.md). Em seguida entram [Pallet, Rota 115 e Water Path](../gen1-4-pallet-rota115/README.md) e [Torre Pokémon e Four Island](../gen1-4-rival-torre/README.md). Por fim, o [ajuste de Nicolas](../gen1-4-nicolas/README.md) limita Slam pelo nível do adversário. O par local atual é Normal `669a6326` e Hard `699ee8e2`. Os arquivos desta pasta continuam como bases 172. Confira o manifesto do Pages antes de usar os links públicos.

Depois do #240, a [chamada no porto](../gen1-4-chamada-portos/README.md) gera a Normal `efda855c` e a Hard `672aa61a`. Confira o manifesto servido pelo Pages após a publicação.

O [gráfico 0x117](../gen1-4-npc-117/README.md) vem após o #230. O player local confirmou Jogar e Baixar para a Normal `30315563` e a Hard `1e27b76e`. O site acompanha a última publicação concluída.

O [#230 publicado](../../../Aqui/integracao-ia1-pos-228/README.md) ajusta os golpes após as curvas de areia do #232 e mantém Harden. Compare os hashes publicados com a [Normal e a Hard de roms/](../../../roms/README.md) para identificar a versão do player.

A tabela e o ZIP desta pasta documentam as bases da camada 172. O [guia de downloads](../../../roms/README.md) explica como o Pages monta a campanha a partir delas.

## Histórico da camada 172

As quatro edições normais e a TESTE usam os mapas e a Pokédex validados da
camada 172. Nas normais, as sete ilhas com famílias terrestres agora têm
encontros na areia e locais correspondentes na Pokédex.
[Provas e detalhes](../../../docs/design/atlas-functional-review-2026-11-23/README.md).

Referência da entrega anterior validada: [canal sul de One Island, portos e cavernas — camada 171](../../../docs/generated-area-review.md). Liga a rota vertical ao mar horizontal sem redesenhar o mapa-múndi, corrige rochas, cantos e limites dos portos e conserva o retorno do Surf aos sete cais. Fecha entradas inativas da caverna Horizonte. A TESTE mantém os mesmos mapas, sem encontros aleatórios nem abordagem automática de treinadores. [Causas, soluções e prevenção em TXT](../../../errors/2026-11-07-generated-area-review.txt).

Conserva a [competição da 18ª insígnia, rivais e capítulo Galactic na 22ª](../../../docs/badge-story.md). A vitória na competição da Battle Frontier libera as duas Ligas com 18 insígnias; o capítulo Galactic passa para 22. Os rivais seguem o personagem e a região inicial, e os sprites de Eren e Luffy usam a escala dos outros rivais.

Conserva os [24 ginásios](../../../docs/ginasios-extras-e-travessias.md), os dois atendentes de Dewford e os sete terminais integrados às pontes das Sevii. Mantém as [encostas completas e praias animadas](../../../docs/coastal-closures.md). As quatro edições e a TESTE recebem a mesma campanha e os mesmos mapas.

Inclui [casas e feira de Mega Stones em Ever Grande](../../../docs/ever-grande-market.md), dois presentes únicos e Sootopolis com marcador vermelho. Inclui as formas Origin do PR #93, o mercado competitivo no exterior da Battle Frontier e o Hyper Training em Dewford.

Inclui a [correção do rio de Fallarbor](../../../docs/fallarbor-river.md): praia caminhável, margens completas e desembarque para a cidade.
[Formas Origin](../../../docs/formas-origin.md): Adamant Orb, Lustrous Orb e Griseous Orb agora também transformam ao equipar.

[Mercado externo da Battle Frontier](../../../docs/vendinha-dewford.md): 71 itens competitivos e Bottle Caps com um vendedor. O Hyper Training permanece em Dewford.

[48 câmaras nomeadas](../../../docs/cavernas-lendarias.md): todos os 105 lendários e especiais distribuídos por grupos relacionados.

[Oceano integrado e seis ligações do mapa](../../../docs/oceano-integrado.md): Surf aberto com bordas de pedra, preservando Mossdeep e Dewford do PR #90.

[Portos de Mossdeep e Dewford](../../../docs/portos-mossdeep-dewford.md): terminal original, ponte suspensa com escadas, terreno revisado e imagens com coordenadas.

[Novos terminais de Cinnabar, Cerulean e Petalburg](../../../docs/portos-cinnabar-cerulean-petalburg.md): fachadas nas coordenadas indicadas, navio interno e barco médio junto às pontes.

[Porto de Fuchsia / Rota 19](../../../docs/porto-fuchsia.md): terminal vermelho sobre a água, navio interno, um barqueiro dentro e barco médio junto à ponte.

[Novo porto de Sootopolis](../../../docs/porto-sootopolis.md): ponte ligada à terra,
terminal com capitão da rede mundial e submarino ampliado. Validado nas quatro edições.

Escolha uma edição e mantenha um backup do save original. Saves anteriores à ampliação da Bag usam outro formato e exigem Nova Partida. A revisão171 anterior validou uma bateria 168 no cais de Treasure Beach: a posição acompanha a ampliação uma única vez, inclusive após salvar e continuar novamente. Essa prova não certifica todas as builds antigas. Todas as edições possuem Kanto, Hoenn, Sevii e o capítulo Galactic.

As quatro bases permanecem nesta pasta com os hashes do [manifesto](versions.json). As versões jogáveis da Gen 1–4 ficam na raiz de [roms/](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/main/roms).

| Edição | Pokémon | IVs dos oponentes importantes |
|---|---|---|
| [Gen 1–4 Normal](Pokemon-Journey-Gen1-4-Normal.gba) | Até #493, incluindo Megas e formas regionais correspondentes | Aleatórios |
| [Gen 1–4 Hard](Pokemon-Journey-Gen1-4-Hard.gba) | Até #493, incluindo Megas e formas regionais correspondentes | 31 |
| [Gen 1–9 Normal](Pokemon-Journey-Gen1-9-Normal.gba) | Até #1025 | Aleatórios |
| [Gen 1–9 Hard](Pokemon-Journey-Gen1-9-Hard.gba) | Até #1025 | 31 |

[Baixar as quatro bases em ZIP](Pokemon-Journey-Four-Editions.zip). [SHA-256](SHA256SUMS). [Manifesto e evidências](versions.json).

O ZIP contém exatamente as quatro ROMs normais. A [TESTE atual é um download separado](../../../roms/rom-de-teste/LEIA-ME.md), também disponível no player. Dentro do ZIP, `TESTE-DOWNLOAD.md` informa seu link e SHA-256; os metadados, a lista de checksum e o save de bateria da TESTE acompanham o pacote. As provas e capturas atuais estão incluídas. Os relatórios históricos da171 continuam no histórico Git e em `mods/hoenn/atlas-surf-layout-validation/baseline`, com seus hashes originais. O ZIP não representa uma reprodução offline de todo o histórico.

Rivais, líderes, Elite Four, campeões, chefes e administradores recebem builds competitivas, 510 EVs e IA avançada nas duas dificuldades. Treinadores comuns preservam o tratamento comum. Treinadores comuns usam a média atual −5/+2, inclusive dentro dos ginásios. Líderes usam −1/+5 e o principal fica obrigatoriamente em +5; quantidades continuam por ordem regional. Evoluções e golpes respeitam o nível final.

Os 16 ginásios originais conservam a ordem regional. Os oito extras consideram o total de insígnias e têm quatro treinadores em passagens obrigatórias. As duas Ligas exigem 18 insígnias e vitória na competição da Frontier; o circuito de 24 continua disponível. No player, a opção **TESTE** acompanha esta atualização, com save separado e sem encontros selvagens nem abordagens automáticas; conversar para desafiar continua possível.

Red, Leaf, Brendan e May podem começar em qualquer região. Surf, Dive e Waterfall são entregues pela família; Fly é o quarto HM. Os demais antigos HMs são TMs reutilizáveis, sem barreiras terrestres. As cavernas são iluminadas.

Leia o [guia completo](../../../docs/README.md), o [DOCX das equipes](../../../docs/equipes-ginasios-quatro-versoes.docx) e os [limites da validação](../INTEGRATION-STATUS.md). O jogo pode ser aberto num emulador GBA com flash de 128 KiB ou no player do GitHub Pages. Guarde backups dos saves.

[Imagens dos portos e detalhes desta atualização](../../../docs/atualizacao-costeira.md). As validações de PWT/mecânicas do PR #79 foram preservadas como históricas; a campanha inteira não foi jogada novamente nesta entrega.

[Atlas, oito viagens pelos mares e pontos das cavernas](../../../docs/navegacao-e-pendencias-finais.md). O GPS não altera níveis ou equipes; os recursos de nível 100 e repel mostrados nas viagens pertencem exclusivamente aos testes.

[Revisão das rotas e oito cavernas](../../../docs/revisao-surf-cavernas.md). A [ROM de teste separada](../../../roms/rom-de-teste/LEIA-ME.md) inclui um save de inspeção em Mossdeep, sem encontros aleatórios nem abordagem automática de treinadores. As quatro edições normais conservam essas batalhas.
