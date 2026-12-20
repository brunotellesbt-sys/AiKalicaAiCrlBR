# IA 6 · Um chamado de cada vez nos portos

**[Portos e rival por insígnias](../../../docs/design/acabamento-portos/README.md)** · Gen 1–4 Normal `490ac6d5` e Hard `2fb787fb`. O procedimento do #243 abaixo é histórico. Na versão atual, fale diretamente com o rival no destino que o ginásio indicar. [Montagem](../../../mods/hoenn/gen1-4-acabamento-portos/README.md) · [Provas](../acabamento-portos/README.md)

**Histórico do #243.** A [etapa da Silph](../ocupacao-silph/README.md) resolve a antecipação registrada abaixo e mantém os testes antigos como controle. Para auditar os ZIPs dos portos, use `conferir.py --roms /tmp/par243` com o par desse PR.

**No #243**, a primeira conversa era com o atendente da balsa. A primeira confirmação chama o rival àquele cais. A segunda inicia o duelo. Se desistir, o rival volta para a balsa. É possível chamá-lo em outro porto. O jogador conserva as vitórias anteriores e cada porto vale uma vitória.

[ROMs](../../../roms/README.md) · [Montagem e SHA-256](../../../mods/hoenn/gen1-4-chamada-portos/README.md) · [Reprodução original com Leaf](../../alerta-visual-234/README.md#16--rival-em-vários-lugares-com-leaf)

## Leaf em Kanto, sem insígnias

Na Normal e na Hard do #230 e do #240, o teste encontrou BRENDAN antes de autorizar a viagem. A rotina [visitas.py](visitas.py) falhou no primeiro balcão com a bateria original `02/2.sav`. No par desta revisão, o nome fica vazio até a confirmação. As imagens registram também o personagem em cena e sua saída. O roteiro mede a mudança dos pixels no ator, confere o objeto único e verifica o retorno do controle ao jogador.

| Edição e mapa completo | Antes, #237 | Atendente | Após chamar | Após recusar |
| --- | --- | --- | --- | --- |
| Normal · [Lavender · 76.17 · 13,42](mapas/16-lavender.png) | ![Convite repetido](../../alerta-visual-234/Normal/16-lavender.png) | ![balcao](Normal/16-lavender-balcao.png) | ![visita](Normal/16-lavender-visita.png) | ![retorno](Normal/16-lavender-retorno.png) |
| Normal · [Vermilion · 37.5 · 22,32](mapas/16-vermilion.png) | ![Convite repetido](../../alerta-visual-234/Normal/16-vermilion.png) | ![balcao](Normal/16-vermilion-balcao.png) | ![visita](Normal/16-vermilion-visita.png) | ![retorno](Normal/16-vermilion-retorno.png) |
| Normal · [One Island · 37.46 · 28,6](mapas/16-one.png) | ![Convite repetido](../../alerta-visual-234/Normal/16-one.png) | ![balcao](Normal/16-one-balcao.png) | ![visita](Normal/16-one-visita.png) | ![retorno](Normal/16-one-retorno.png) |
| Normal · [Slateport · 0.1 · 26,14](mapas/16-slateport.png) | ![Convite repetido](../../alerta-visual-234/Normal/16-slateport.png) | ![balcao](Normal/16-slateport-balcao.png) | ![visita](Normal/16-slateport-visita.png) | ![retorno](Normal/16-slateport-retorno.png) |
| Hard · [Lavender · 76.17 · 13,42](mapas/16-lavender.png) | ![Convite repetido](../../alerta-visual-234/Hard/16-lavender.png) | ![balcao](Hard/16-lavender-balcao.png) | ![visita](Hard/16-lavender-visita.png) | ![retorno](Hard/16-lavender-retorno.png) |
| Hard · [Vermilion · 37.5 · 22,32](mapas/16-vermilion.png) | ![Convite repetido](../../alerta-visual-234/Hard/16-vermilion.png) | ![balcao](Hard/16-vermilion-balcao.png) | ![visita](Hard/16-vermilion-visita.png) | ![retorno](Hard/16-vermilion-retorno.png) |
| Hard · [One Island · 37.46 · 28,6](mapas/16-one.png) | ![Convite repetido](../../alerta-visual-234/Hard/16-one.png) | ![balcao](Hard/16-one-balcao.png) | ![visita](Hard/16-one-visita.png) | ![retorno](Hard/16-one-retorno.png) |
| Hard · [Slateport · 0.1 · 26,14](mapas/16-slateport.png) | ![Convite repetido](../../alerta-visual-234/Hard/16-slateport.png) | ![balcao](Hard/16-slateport-balcao.png) | ![visita](Hard/16-slateport-visita.png) | ![retorno](Hard/16-slateport-retorno.png) |

Os quatro mapas mostram o terreno completo, com blocos da ROM e gráficos e paletas carregados pelo mGBA. O quadro do emulador mostra os personagens. O terreno e as conexões são idênticos nas duas edições e ficaram fora da alteração. A [regressão da IA 5 no #241](../../ia5-camaras-e-treino/habitats-234/regressao.py) com `--mesmo-terreno` conferiu 32 mapas por edição contra o #240, com dez controles negativos rejeitados. A margem de 37.30, vizinha ao cais 76.17, continua nos casos 07–09. As imagens não liberam essas pendências.

## Resultados por edição

| Ensaio | Resultado | Normal | Hard |
| --- | --- | --- | --- |
| Oito partidas antigas, Red, Leaf, Brendan e May em Viridian e Oldale | 40 visitas, quatro portos e volta a Lavender por partida. Recusa antes e depois da chamada. Oito SAVE, reinício e Continue. | [Visitas](visitas-Normal.zip) | [Visitas](visitas-Hard.zip) |
| Partidas do #230 salvas junto ao antigo rival | Quatro migrações. O mesmo save mostra o atendente, permite chamar, recusar, caminhar, voltar, salvar e recarregar. | [Pasta legado](visitas-Normal.zip) | [Pasta legado](visitas-Hard.zip) |
| Quatro ordens com 17 insígnias | 16 duelos vencidos, 16 retomadas, 16 revisitas sem repetir luta e 20 testes de entrada antes da 18ª. | [Séries](serie-Normal.zip) | [Séries](serie-Hard.zip) |
| Antes da 7ª, 11ª, 15ª e 18ª insígnias | Oito derrotas, oito revanches no mesmo local e seis vitórias alternativas em outro porto. 22 retomadas e 30 testes de entrada. | [Portas](portas-Normal.zip) | [Portas](portas-Hard.zip) |
| Outras cenas e Saffron | 88 posições após as chamadas, mais 24 verificações na rua e nos andares da Silph. | [Cenas](cenas-Normal.zip) | [Cenas](cenas-Hard.zip) |

Os ensaios usam mGBA sem espera de tempo real e texto FAST. As visitas usam posição assistida. Os testes de derrota preparam HP baixo e os de ordem de portos partem da [bateria de 17 insígnias](../portos-226/README.md). Os combates, a gravação e o teste de porta são do jogo. Os resultados cobrem trechos controlados, sem simular uma campanha inteira a pé. O ensaio da terceira etapa mantém a conversa com Scott em Slateport quando exigida.

## O que continua aberto

**#238, estado atual.** [perfis.py](../torre-four/perfis.py) retoma a bateria após a recusa e exige a ausência dos atores ociosos nos 11 pontos. A [nova prova](../torre-four/README.md) inclui a primeira conversa na ilha e o retorno à Torre. Os comandos desta página reproduzem o diagnóstico do #243.

**#238, presença fora dos portos no #243.** Após a recusa e o Continue, [cenas.py](cenas.py) inspeciona Rustboro, Lavaridge, Rota 119, Cerulean, Torre Pokémon, Rota 22, Silph, Pallet, rotas 107 e 19 e Four Island. O token dos portos não apareceu nessas 176 inspeções. Nas duas edições, com Leaf de Kanto a zero insígnias, Red estava na Torre 2F, na Silph 7F e na cena de Four Island. Os quadros ficam em `nativas/02-2` nos arquivos de cenas. O posicionamento direto pula os acessos. Falta demonstrar a janela alcançável de cada cena, inclusive missões e reencontros tardios, antes de encerrar a exclusividade global. Não ocultar um ator obrigatório sem conferir a saída da missão.

**#236, ocupação da Silph.** [saffron.py](saffron.py) usa oito saves por edição e registra posições e flags em `saffron/registro.json`. A ordem dos contadores é Hoenn, Kanto e extras. Os estados são os de `0x181B`, `0x181C`, Cartão e porta do 11º andar, nessa ordem.

| Progresso | 37.10 perto de (24,16) | Observação |
| --- | --- | --- |
| Zero ou seis totais com uma de Kanto | Guardas 1, 2 e 4 | Ocupação antecipada |
| Cinco de Kanto, ordens A e B | Guardas 1, 2 e 4 | Continua antecipada |
| Seis de Kanto antes da Silph, com antecedentes | Guardas 1, 2 e 4 | Ocupação esperada |
| Seis de Kanto após Giovanni | Civil 10, sem esses guardas | Vitória e retorno dos civis preservados |

Na inspeção direta do 5F e 11F com zero insígnias também aparecem o objeto 8 do Cartão e o guarda 6. É preciso conferir o acesso normal, a chave, o rival, as portas, o abandono, a derrota e a aliança de Hoenn. A IA 6 fica com a elegibilidade e os interiores. A IA 2 trata a rua. Usar `JourneyCanChallengeSilph()` com seis **de Kanto**, Celadon e as missões regionais. Preservar `0x181B` como vitória. A [IA 1 mediu a autorização com e sem os antecedentes e o Continue no #240](../../alerta-visual-234/ia1/pos-240/README.md). Repetir esses estados na correção conjunta. Esta revisão só mede a Silph.

Repeti o [controle da IA 1](../../alerta-visual-234/ia1/pos-240/saffron.py) na [Normal](permissao-Normal.json) e na [Hard](permissao-Hard.json) desta revisão. Os nove estados usam condições preparadas, SAVE e Continue. Nas seis reprovações por edição, a autorização para desafiar Giovanni era falsa e os guardas já apareciam. Isso inclui seis insígnias sem Celadon, sem uma missão ou sem o resgate de Fuji. A autorização continua verdadeira após a vitória. Por isso a ocupação precisa consultar tanto a elegibilidade quanto a conclusão.

### Entrada da Silph a pé

O [teste da porta](entrada.py) coloca o jogador em 37.10 (33,32). Em seguida, o direcional para cima tenta entrar pelo acesso normal do prédio. Nas ordens A e B, os saves imediatamente anterior e posterior ao resgate na Torre têm as mesmas quatro insígnias de Kanto. O guarda 6 começa em (33,31) e impede a passagem. Após o resgate ele fica em (32,31) e o jogador chega a 35.47 (8,20). Com cinco insígnias a entrada também já funciona. Os outros guardas continuam na rua.

| Quatro insígnias de Kanto | Antes do resgate | Depois do resgate |
| --- | --- | --- |
| Normal | ![Guarda impede a passagem](Normal/A_torre_torre-1125-porta.png) | ![Entrada no saguão](Normal/A_torre_resgate-porta.png) |
| Hard | ![Guarda impede a passagem](Hard/A_torre_torre-1125-porta.png) | ![Entrada no saguão](Hard/A_torre_resgate-porta.png) |

A causa está no script de transição de Saffron em `0x342CB1`. A consulta a `0x19F5` chama a mudança de posição do guarda 6 para (33,31) enquanto o resgate está pendente. Quando a flag é marcada, vale a posição (32,31) do objeto. Esse gatilho ocorre antes de `JourneyCanChallengeSilph()`. Entrar no saguão não demonstra que o jogador possa vencer Giovanni antes da hora.

[12 verificações e capturas da Normal](entrada-Normal.zip) · [12 verificações e capturas da Hard](entrada-Hard.zip). O [controle negativo](ocupacao.py) é separado da auditoria dos portos. Ele rejeita a ocupação fora da janela de campanha pelo conjunto de guardas ativos na aproximação. Também se deve conferir a rua com a IA 2. Ocultar só o guarda 6 deixaria Rockets nas outras posições.

## Repetir as provas

Na raiz, com Python 3, Pillow e libmgba-dev, use pastas temporárias separadas para as ROMs do #230 e para as saídas. A auditoria offline dispensa a ponte e usa os verificadores das [ordens](../portos-226/conferir_portos.py) e das [derrotas](../portos-228/conferir_revanche.py).

```sh
P=Aqui/ia6-kanto/chamada-portos
python3 -BS "$P/conferir.py" --roms /tmp/par243
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o /tmp/ponte238.so
python3 -B "$P/visitas.py" /tmp/ponte238.so /tmp/par243 /tmp/visitas238
for ed in Normal Hard; do
  python3 -B "$P/legado.py" /tmp/ponte238.so /tmp/par230 /tmp/par243 /tmp/legado238 "$ed"
  python3 -B "$P/cenas.py" /tmp/ponte238.so /tmp/par243 /tmp/cenas238 "$ed"
  python3 -B "$P/saffron.py" /tmp/ponte238.so /tmp/par243 /tmp/saffron236 "$ed"
  python3 -B "$P/entrada.py" /tmp/ponte238.so /tmp/par243 /tmp/entrada236 "$ed"
done
```

Para o #236, rode `python3 -B "$P/ocupacao.py" /tmp/entrada236`. O controle rejeitou oito das doze aproximações em cada edição por ocupação antecipada. Enquanto o caso 15 estiver assim, o programa termina com código 1. Cruze o resultado com os nove estados de autorização do #242 por edição.

Para o controle negativo dos portos, rode `visitas.py` com `/tmp/par230` no lugar de `roms`, outra saída e `--leaf --edition Normal`. Repita na Hard. O controle também foi repetido sobre o #240. As duas execuções devem parar em Lavender ao identificar BRENDAN antes da chamada. Para jogar com o par novo, use as ROMs completas e uma cópia da bateria, sem carregar um estado instantâneo do emulador.
