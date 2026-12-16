# IA 4 · Ginásios, estojo e passagens da Gen 1–4

**16/12 · [Desníveis do caso 14](desniveis/README.md).** Com o par do #256, 120 dos 166 saltos acionados têm retorno documentado em cada edição. [Tabela de resultados e pontos em aberto](desniveis/resultados.tsv).

**16/12 · [Lavender Norte](lavender-norte/README.md).** Braço com 14 casas, provas de Surf, retomadas a pé e integração após Fallarbor. A IA 4 também assumiu o ajuste do percurso lunar para a nova ponta.

**14/12 · [Caso 11 e oito ginásios após o #245](plantas-235/README.md).** O teste anterior confirmava o acesso e a recompensa. Faltavam controles para a repetição das curvas e para a composição das árvores. A nova prova inclui ambos e os saves antigos. A revisão externa de Fallarbor continua com a IA 2. Manter #225 e #234 em cada entrega.

## 13/12 · Curvas das praias

O [alerta #225](../../../roms/README.md#entrega-de-cada-pr) exige as duas ROMs na raiz de `roms/`, as somas e toda a documentação afetada no mesmo PR. Conferir a `main` antes de integrar. Se as ROMs mudarem, reconstruir sobre o novo par e repetir as provas. A [correção sobre o #228](../../../mods/hoenn/gen1-4-curvas-praia/README.md) completa os cantos de nove ilhas. [Percursos, panoramas e retomadas](curvas/README.md) · [Transferência experimental para Lavender](lavender/transferencia/README.md)

## Histórico da revisão dc4099f

Testes no mGBA 0.10.5 sobre as duas ROMs de campanha de `dc4099f`. Cada resultado JSON identifica a edição e o SHA-256 da ROM. A planilha cruza os resultados com a atribuição oficial de 166 IDs. [Resultados por mapa](mapas/resumo.tsv) · [Distribuição oficial](../../redistribuicao-mapas-gen1-4.tsv)

## Ginásios e estojo

**Atualização de 12/12.** A [revisão de Lavaridge e das oito salas extras](ginasios/revisao/README.md) traz os percursos, as plantas com o alcance dos treinadores, a verificação do estojo e a compatibilidade dos saves nas candidatas posteriores ao #193. Os resultados abaixo são da rodada anterior.

Morty, Whitney, Steven, Bugsy, Candice, Clair, Karen e Oak receberam uma visita completa por edição. Depois de atravessar a entrada, o personagem percorreu os corredores pelos controles. Os quatro treinadores de cada sala estavam ao alcance da tela no passo anterior e iniciaram batalhas individuais a três casas do personagem. O jogo registrou as quatro vitórias, a vitória sobre o líder e as flags de entrega da insígnia e da TM. O teste salvou no meio de cada ginásio, reiniciou o emulador, retomou no mesmo ponto e saiu pela porta de entrada. Os PNGs mostram o líder antes da batalha. [Plantas com os pontos de abordagem](ginasios/plantas.png) · [Normal](ginasios/Normal) · [Hard](ginasios/Hard)

O cartão do treinador abriu pelo menu depois de um reinício com o save de 24 insígnias. As três páginas exibiram Hoenn 8/8, Kanto 8/8 e Extras 8/8. Os botões R e L voltaram da última página à primeira e da primeira à última. [Capturas da Normal](estojo/Normal) · [Capturas da Hard](estojo/Hard)

Em um teste independente, os 32 treinadores de cada edição deixaram o jogador parado ao lado da linha de visão por 150 quadros. Ao pisar na sexta casa em frente ao treinador, o jogador foi desafiado e venceu a batalha correspondente. A sétima casa é uma parede nas 32 abordagens. [Alcance na Normal](ginasios/alcance-Normal.json) · [Alcance na Hard](ginasios/alcance-Hard.json)

Nos 16 ginásios originais, a inspeção da entrada e da arena identificou a névoa sobre a plataforma de Flannery como prioridade de contraste. Em Petalburg e Mauville, o registro distingue a localização dos líderes em cada estado de campanha. [Revisão por ginásio e painéis das duas edições](ginasios/originais/README.md)

## Passagens dos 166 mapas

| Prova atribuída a cada ID | IDs por edição | O que aconteceu no emulador |
| --- | ---: | --- |
| Porta recíproca | 139 | O personagem atravessou e retornou à vizinhança da porta de origem. |
| Circuito da Lost Cave | 12 adicionais | A caminhada visitou a entrada e as 14 salas, atravessou as salas de itens e terminou em Resort Gorgeous após a batalha de Selphy. |
| Circuito da Dotted Hole | 4 adicionais | A caminhada desceu os quatro subsolos, chegou à sala da safira e voltou ao primeiro andar. |
| Condição preparada | 7 | A comparação usou duas cópias do save. A porta pôde ser percorrida na ida e na volta depois de preparar o estado de abertura. |
| Passagem específica | 4 | Rustboro com o save de Littleroot, entrada do Galactic Hall pelo diálogo do guarda, retorno do Scorched Slab e passagem interna entre os dois mapas da Terra Cave. |

Cada ID aparece uma vez na contagem. Nos registros brutos, `pendente_de_percurso` e `sem_par_reciproco` descrevem o teste genérico daquela porta. Os registros dos circuitos, das condições e das quatro passagens complementam o resultado. As ligações internas da Terra Cave e das três salas antigas marcadas `UNUSED_RUBY_SAPPHIRE` documentam a navegação local. A chegada a esses conjuntos partindo de uma cidade continua fora dessa prova.

Os sete testes condicionais preparam diretamente o estado persistido das três ruínas dos Regis, das duas salas da Sealed Chamber, do Rocket Warehouse e de New Mauville. Obter esses estados jogando as missões é uma verificação separada. As cópias dos saves dos ginásios reabrem os combates e usam texto rápido e atributos elevados na equipe do jogador. O teste dos circuitos desativa encontros aleatórios e resolve as batalhas obrigatórias. [Portas na Normal](mapas/Normal.json) · [Portas na Hard](mapas/Hard.json)

## Reprodução

Use Python 3, Pillow, uma instalação de desenvolvimento do mGBA 0.10.5 e as ROMs com os hashes de `estojo/validar.py`. Da raiz do repositório, compile a ponte e indique os dois arquivos locais de ROM. Todos os saves de partida usados estão em `Aqui/provas-ia2-gen1-4`.

```bash
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o /tmp/ia4-mgba.so -lmgba
base=Aqui/provas-gen1-4/ia4
for ed in Normal Hard; do
    rom="/caminho/para/Pokemon-Journey-Gen1-4-$ed.gba"
    python "$base/estojo/validar.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/estojo/$ed"
    python "$base/ginasios/percorrer.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/ginasios/$ed"
    python "$base/ginasios/alcance.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/ginasios/alcance-$ed.json"
    python "$base/mapas/portas.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/mapas/$ed.json"
    for circuito in lost dotted; do
        python "$base/mapas/circuitos.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/mapas/$circuito-$ed.json" --circuit "$circuito"
    done
    for caso in condicoes passagens; do
        python "$base/mapas/$caso.py" "$ed" "$rom" /tmp/ia4-mgba.so "$base/mapas/$caso-$ed.json"
    done
done
python "$base/mapas/resumir.py"
python "$base/ginasios/planta.py" /caminho/para/Pokemon-Journey-Gen1-4-Normal.gba "$base/ginasios/Normal" "$base/ginasios/plantas.png"
```

## Câmaras da candidata

A passagem lateral de Fiery Path leva à câmara de Heatran. Jirachi fica na Victory Road de Hoenn. Nas duas edições, os testes cobriram o bloqueio com sete insígnias de Hoenn, a captura com oito, a volta, a AREA e a retomada de saves da versão anterior. Os testes usaram a candidata composta sobre a campanha do #161 com os lotes incorporados até o #175. [Patches, capturas e resultados](../../../mods/hoenn/gen1-4-fiery-victory/README.md)

Na campanha do #183, o vestíbulo e as salas de Cresselia, Darkrai e Shaymin receberam desenhos próprios. A correção de Continue também recupera a imagem das salas de Jirachi e Heatran em saves antigos. [Mapas das duas edições, capturas e testes de retorno](camaras/interiores/README.md)

Há três saves antigos por edição para conferir a captura e a saída após atualizar a ROM. [Baterias de Cresselia, Darkrai e Shaymin](camaras/antes-de-lavender/README.md)

A mudança de Darkrai e Cresselia para a costa de Lavender depende do desembarque da IA 3. A transferência de Shaymin para a entrada atual da Moon-Dream Cave acompanha essa mudança. [Esboço compartilhado](../../ESBOCO-CAPTURAS-GEN1-4.md)
