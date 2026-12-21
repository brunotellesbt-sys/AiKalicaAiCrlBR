# IA 5 · Câmaras lendárias, treino em Dewford e golpes

**[Circuit Town · B1](../../docs/design/circuit-town/README.md)** · Gen 1–4 Normal `7ae505bd` e Hard `5da8130f`. A vila ganhou um PC público, painéis solares, placa e passeio iluminado. Os testes no mGBA incluem as duas portas, Continue e desembarque. [Montagem](../../mods/hoenn/gen1-4-circuit-town/README.md).

**[Parte 2 do #324 · Revisão de portos e divisas](../../docs/design/detector-portos/README.md)** · Oito regras novas no [detector](../../tools/porymap/README.md#revisar-tiles). Os 24 relatórios comparam as duas edições antes e depois das correções arquivadas. Nenhum mapa mudou.

**[Gen 1–4 · Diálogos em inglês](dialogos-ingles/README.md)** · Normal `8bc99789` e Hard `4a9bb72d`. Foram corrigidos 63 textos por edição. As provas mostram o pai, a mãe e os dois clubes de ciclismo no mGBA.

**[Four Island e mais 15 passagens de Surf](../../Aqui/ia5-camaras-e-treino/saidas-surf/README.md)** · Gen 1–4 Normal `f86a3ed4` e Hard `d8f9f4db`. Desça entre o iate e o barco menor para entrar na Rota 66. [Montagem](../../mods/hoenn/gen1-4-saidas-surf/README.md)

**[Guia das Rotas 26 a 96](rotas-surf/README.md)** · Lista dos 71 trechos de Surf e provas do Atlas, da placa de Celadon e das travessias nas Rotas 26, 38 e 56.

**[Two Island · Montanha do porto](encosta/README.md)** · Comparação em (15,19), percurso de Surf com retorno pela Coast 33 e vistas dos limites norte e leste.

**[19/12 · Pacifidlog e Petalburg Coast](atlas-petalburg/README.md)** · Duas escalas do Atlas e 68 passos de Surf por edição, com Continue no novo canal.

**[19/12 · Museu de Fallarbor, Norman e Wally](wally/README.md)** · Ingresso, história de Hisui, evolução de Scyther e equipes por insígnias.

**[18/12 · Zoom, bases e ledges](sem-bases/README.md).** Inclui a reprodução do erro de 12.576 bytes e as três travessias a pé na Normal e na Hard.

**[Mata de Celadon](mata-celadon/README.md).** Quatro posições no mGBA, antes e depois, e comparação do limite de mapa com a versão anterior ao porto.

**[Celadon · Pátio e praia](patio-celadon/README.md).** Três posições nas duas edições, com ida e volta e testes de Continue.

**[15/12 · Equipe de Nicolas](golpes/nicolas/README.md).** O registro 3358 recebeu Knock Off antes do nível 47 nas duas edições. O mGBA confirmou os limites e a retomada pelo menu. Restam 384 sinalizações na amostra de treinadores. Os [percursos de costa](habitats-234/README.md) passaram novamente com as duas ROMs.

**[Após o #248 · 12 capturas desde o mapa vizinho](habitats-234/COSTA-248.md).** As seis trilhas por edição passaram pelo SAVE, pelo Continue e pela volta à origem. Os 11 marcadores de Pallet, Rota 115 e Water Path foram verificados na Pokédex. As duas ROMs públicas coincidiram com as testadas.

**[Golpes de treinadores no #248](golpes/manuais/README.md#o-que-falta-após-o-248).** O ensaio reproduziu as 5.220 equipes por edição. A triagem separou as fontes de aprendizado por linhagem e identificou o Slam de Victreebel no nível 37 em Nicolas, registro 3358.

**[Alerta permanente #234](../alerta-visual-234/README.md).** Cruzar cada mudança de costa ou acesso com as tabelas de encontros, habitat, família, geração e AREA nas duas edições. Priorizar a Rota 12, o caminho de Surf abaixo da cachoeira da Rota 114 e as margens dos portos. Conferir a captura no ponto indicado e o caminho de volta.

**14/12/2026 · [Habitat e AREA no #234](habitats-234/README.md).** Verifiquei 20 capturas por edição do #230, incluindo a grama da Rota 12, a água sob a queda da Rota 114 e seis portos. Repeti as quatro capturas da Rota 10 após o #240. Outras quatro pertencem ao ensaio isolado do #233. Repetir os acessos após as obras.

**Gen 1–4 Normal e Hard · 13/12/2026.** A [revisão dos golpes manuais](golpes/manuais/README.md) aplica o [alerta #225](../../roms/README.md#entrega-de-cada-pr) ao par do #232. Inclui os downloads, a montagem e as provas da campanha e do PWT. O trabalho desta rodada se limita às duas Gen 1–4.

## Golpes de Scarlet e Violet nas cinco ROMs

**Em andamento desde 12/12/2026.** A [primeira auditoria nas duas Gen 1–4](golpes/README.md) cobre 685 golpes, 701 IDs de espécies e formas, três golpes em batalha e seis saves. A [correção do tutor de Two Island](golpes/menus/README.md) inclui 16 saves da prova de aprendizado, reaprendizado e retorno ao campo. O #215 integrou essa correção. A [revisão das formas e equipes](golpes/formas/README.md) acrescenta as 23 comparações de repertório, os saves de Rotom e três golpes históricos em batalha. A IA 5 responde pela atualização e pelos testes na Gen 1–4 Normal e Hard, na Gen 1–9 Normal e Hard e na edição TESTE. Seguir o [planejamento de golpes e os critérios de aceite](../PLANEJAMENTO-GOLPES-SCARLET-VIOLET.md).

1. Comparar a versão atual de Scarlet e Violet com os dados compilados de cada edição. Registrar diferenças por espécie, forma, método de aprendizado e equipe, incluindo os casos ausentes da referência.
2. Atualizar os repertórios e a categoria de cada golpe. Na Gen 1–4, preservar o limite de espécies e permitir os golpes posteriores compatíveis. Conferir se a categoria exibida e os atributos usados no cálculo de dano seguem a regra de cada golpe.
3. Testar cada golpe novo em batalha no emulador, incluindo efeitos, interações e condições de falha. Verificar aprendizado, PP e Continue com saves antigos. Entregar à IA 1 a matriz de resultados e as provas por edição, vinculadas aos hashes das ROMs testadas.

## Câmaras, Pokédex e treino na Gen 1–4

**Após o #202.** A candidata impede receber uma segunda Old Rod ou Super Rod na outra região. Os seis pescadores passaram nas duas ordens. Azurill, Cloyster e Wailord permaneceram registrados após Continue. [Percursos e 18 saves](varas/README.md)

**Após o #200.** A tela AREA da candidata mostra os 130 registros de Finneon e os 130 de Lumineon em cinco páginas por espécie. A leitura das 493 contagens e o ensaio de 18 fichas por edição preservaram os dados da campanha. [Navegação, pistas e compatibilidade com o #194](area/README.md)

**Após o #190.** Quem perdeu o Eon Ticket na v11 pode pedir outra via ao atendente na candidata. As duas edições passaram pelos 17 balcões, pelo evento de Mossdeep e pelos embarques de Lilycove e Vermilion. [Como recuperar, testes e saves](bilhetes/recuperacao.md)

**Após o #188.** A candidata da IA 5 mantém a entrega do Eon Ticket pendente com a bolsa cheia. Foram testados a escolha da notícia com a mãe, Latias e Latios nas duas ordens e a saída de quatro saves antigos de Rusturf. [Provas e pendências dos bilhetes](bilhetes/README.md)

**Atualização da campanha do #183.** O balcão já reúne EVs e IVs. A IA 5 corrigiu os pontos de Wailmer e Wailord sobre a água retirada de Lavender e testou a captura de Mewtwo, Mew e Deoxys nas duas ordens por espécie. [AREA, viagens e resultados atuais](lavender/README.md)

## Registro da campanha pública do #161 e da primeira loja

Na campanha pública Gen 1–4, **Deoxys ainda inicia uma batalha em Rusturf Tunnel**. A Pokédex aponta para essa sala nas duas dificuldades. A sala antiga de Phione também abre e tem saída, mas está vazia e não aparece na AREA da Gen 1–4. A primeira candidata acrescentou o balcão de EVs em Dewford. A base de comparação é a campanha do #161, com a divisão de trabalho do #166 e a continuidade até o #168. [Esboço de capturas](../ESBOCO-CAPTURAS-GEN1-4.md) · [Patches e hashes da candidata](../../mods/hoenn/gen1-4-dewford-training/README.md)

## Portas, encontros e Pokédex

O inventário cruza os **105 IDs atribuídos à IA 5** com os dados compilados de cada ROM. Cada linha identifica espécie, mapa de entrada, sala, coordenadas de ida e de volta, flag do ator e marcador fixo da AREA válido para a edição. Das 35 espécies até o nº 493, 34 têm marcador fixo na própria câmara. Phione tem uma linha de marcador reservada à edição Gen 1–9 e sua origem na Gen 1–4 é o ovo de Manaphy com Ditto. As outras 70 espécies excedem o limite desta edição. [Matriz das 105 câmaras](camaras.tsv) · [Regra e teste do ovo](../IA5-PHIONE-E-ECOLOGIA.md)

No mGBA, em cada uma das 35 câmaras da geração e em cada edição, posicionei uma cópia do save de 24 insígnias junto à entrada. Daí em diante, usei os controles para entrar, caminhar até a posição da espécie e voltar ao mapa de origem. O ator estava visível em 34 salas. As 35 saídas funcionaram em ambas as edições. O teste cobre o trecho a partir da porta. A chegada ao mapa de origem ao longo da campanha exige outra prova. [Normal](percursos-Normal.json) · [Hard](percursos-Hard.json)

Nos oito encontros abaixo, comparei duas baterias reais, posicionando o jogador junto ao ator. Com **sete insígnias de Hoenn e oito de Kanto**, os oito exibiram a mensagem de bloqueio. Com **oito de cada região**, a interação abriu o combate e a equipe adversária continha a espécie esperada. As provas registram o início da batalha. As [provas posteriores](lavender/README.md) incluem captura, visita ao outro local e Continue. [Normal](encontros-Normal.json) · [Hard](encontros-Hard.json)

| Espécie | Entrada com batalha confirmada | Situação nas candidatas posteriores |
| --- | --- | --- |
| Deoxys | Rusturf Tunnel | Batalha confirmada em Birth Island e saída dos saves antigos testada na porta atual. Comprovar a entrega e a autorização do AuroraTicket antes de remover a entrada de Rusturf. |
| Mewtwo e Mew | Genesis Cave, em salas separadas | Captura única confirmada em cada ordem, inclusive em Cerulean Cave e Faraway Island. |
| Jirachi e Heatran | Fiery Path e Victory Road de Hoenn, respectivamente | Destinos trocados no #177. AREA de ambos conferida na campanha do #183 e nos interiores do #184. |
| Cresselia e Darkrai | Moon-Dream Cave, em salas separadas | Conferir o futuro acesso ao norte de Lavender e o retorno pelo vestíbulo. |
| Shaymin | Cerulean Cave 1F | Levar Gratitude Grotto ao endereço atual de Moon-Dream Cave e atualizar a AREA. |

## O que foi testado em Dewford

Ao falar com o treinador, **EV supplies** abre o Poké Mart com seis vitaminas a 10.000 cada, seis berries de redução a 20 cada e Fresh-Start Mochi a 300. Usei os preços e efeitos já definidos no jogo. **Hyper Training** abre o seletor original da equipe. As penas e as tampinhas continuam à venda no mercado da Frontier. O inventário registra preço, rotina de uso, efeito e presença nos estoques conferidos de Lilycove 3F e da Frontier para 27 itens. [Inventário da ROM antes da loja](itens.tsv)

| Prova nas duas candidatas | Resultado no mGBA |
| --- | --- |
| Porto até a loja | Partindo do save no porto com seis insígnias de Hoenn, saí pela porta, andei 13 casas ao sul e quatro a oeste e comprei um Mochi. O saldo caiu de 99.380 para 99.080. |
| Compra e cancelamento | Os 13 produtos apareceram. Cancelar a compra de HP Up preservou dinheiro e quantidade. Cancelar na seleção do Pokémon preservou o item. |
| Acréscimo e redução | HP Up somou 10 EVs de PS. Pomeg Berry removeu os mesmos 10. Os outros cinco atributos conservaram seus valores. |
| Reset integral | Fresh-Start Mochi zerou os seis EVs. Tentar de novo com os seis zerados preservou o segundo Mochi. |
| Limites | Com valores iniciais preparados numa cópia, HP Up parou em 252 por atributo e em 510 no total. Uma nova tentativa em cada teto preservou a vitamina. |
| SAVE e Continue | Os seis EVs permaneceram zerados. O saldo, a quantidade de Mochi e os seis IVs originais do Pokémon também persistiram. |

Os testes de uso partiram de uma cópia posicionada diante do balcão. O trajeto do porto e a compra nessa chegada foram feitos inteiramente pelos controles a partir do save indicado em cada prova. Os valores de limite foram preparados depois do teste de Continue. [Normal](loja-Normal.json) · [Hard](loja-Hard.json)

O teste completo da loja também passou após aplicar o montador sobre as candidatas de costa e Atlas do #169. Os relatórios reproduziram todos os valores das compras, dos EVs e da retomada observados na base pública. O hash da ROM identifica qual composição foi testada. [Conferência das duas composições](costa-169.json)

## Continuidade da IA 5

- Na candidata do #175 com o circuito do terceiro rival, o balcão já zera e restaura os IVs efetivos. Os seis atributos passaram nas duas edições. O ovo de Phione herdou o Ataque original de Manaphy, 19 na Normal e 7 na Hard. [Serviços de IVs, provas e saves](ivs/README.md)
- A campanha do #183 reúne os [serviços de EVs e IVs](../../mods/hoenn/gen1-4-dewford-ivs/README.md) e as [salas trocadas do #177](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/177). Falta atualizar a AREA quando mudarem as entradas de Moon-Dream Cave e Gratitude Grotto.
- As viagens com itens preparados passaram nas duas edições. O primeiro título de Kanto manteve Mewtwo ausente em Cerulean após nocaute. Genesis Cave continuou acessível. O [cientista de Mossdeep](bilhetes/recuperacao.md) já entrega o AuroraTicket. O fornecedor do Old Sea Map continua em aberto. [Viagens, nocaute e próximos passos](lavender/README.md)
- A IA 1 reuniu a migração do #180 e a correção de Lavender na campanha do #188. [Patches de AREA e reprodução](../../mods/hoenn/gen1-4-lavender-habitats/README.md)

## Reproduzir

Em um checkout completo, use Python 3, GNU binutils com leitura de ELF ARM, libmgba-dev, um compilador C e Pillow. Os comandos abaixo recebem as duas ROMs públicas do #161 e gravam as saídas em uma pasta de trabalho. Os hashes de entrada são verificados pelo auditor e pelo montador.

```bash
mkdir -p /tmp/ia5-gen14
xz -dc mods/hoenn/gen1-4-joint/symbols.xz > /tmp/ia5-gen14/campanha.elf
arm-none-eabi-nm -n /tmp/ia5-gen14/campanha.elf > /tmp/ia5-gen14/simbolos.txt
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/ia5-gen14/mgba.so

provas=Aqui/ia5-camaras-e-treino
treino=mods/hoenn/gen1-4-dewford-training
dest=/tmp/ia5-gen14
python3 "$provas/auditar.py" Pokemon-Journey-Gen1-4-{Normal,Hard}.gba "$dest/simbolos.txt" "$dest"
for edicao in Normal Hard; do
    rom="Pokemon-Journey-Gen1-4-$edicao.gba"
    python3 "$provas/percursos.py" "$edicao" "$rom" "$dest/simbolos.txt" "$dest/mgba.so" "$dest/percursos-$edicao.json"
    python3 "$provas/encontros.py" "$edicao" "$rom" "$dest/simbolos.txt" "$dest/mgba.so" "$dest/encontros-$edicao.json"
    python3 "$treino/build.py" "$rom" "$dest/loja-$edicao.gba"
    python3 "$treino/test_counter.py" "$edicao" "$dest/loja-$edicao.gba" "$dest/mgba.so" "$dest/loja-$edicao.json"
done
```
