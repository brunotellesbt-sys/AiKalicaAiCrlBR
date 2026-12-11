# IA 2 · Acessos dirigidos e primeira visita a Four Island

A Gen 1–4 Normal e a Hard passaram por duas rodadas no mGBA. A primeira entregou 111 mapas com ida, volta e Continue. Nesta segunda rodada, entramos em mais 20 mapas nas ROMs públicas e reproduzimos um problema no 21º, Four Island. Depois do reparo, repetimos a matriz de 144 nas duas candidatas corrigidas. [Matriz por mapa](matriz.tsv) · [Rodada anterior](../rodada-144/README.md)

| Cobertura por edição | Normal | Hard |
| --- | ---: | ---: |
| Mapas com percurso confirmado na ROM pública, somando as duas rodadas | 131 de 144 | 131 de 144 |
| Mapas com percurso confirmado na candidata corrigida desta rodada | 132 de 144 | 132 de 144 |
| Acessos que ainda precisam de prova na candidata corrigida | 12 | 12 |

## Four Island

O primeiro desembarque de Surf chega à casa (0, 35). Na cena do rival, o jogo manda o jogador andar para a esquerda e o devolve à costa em (7, 6). A cena é marcada como concluída. Reproduzimos o desvio tanto no download do Pages quanto na base costeira do #169, nas duas edições.

A correção faz o jogador se virar no lugar quando está na coluna zero. A conversa termina em Four Island, o SAVE e o Continue mantêm o jogador na água e ele pode retornar ao mar e entrar de novo com a cena já concluída. Conferimos também a primeira visita saindo de uma casa na ilha. O movimento de (25, 15) para (24, 15) foi preservado. As seis composições verificadas, duas edições sobre cada base dos PRs #169, #170 e #174, preservaram a grade, os warps e as conexões dos 2.047 mapas em relação à respectiva entrada. [Patches, bases aceitas e reprodução](../../../mods/hoenn/gen1-4-four-island/README.md)

![Capturas do mGBA nas duas edições. À esquerda, o retorno à costa após a conversa. No centro, a chegada corrigida de Surf. À direita, a chegada por terra.](four-island.png)

## O que foi jogado

Os percursos incluem a subida ao Mt. Pyre e ao Mt. Ember, as florestas de Viridian, Berry Forest e Pattern Bush, transições internas da Safari Zone, as Rotas 4, 20, 21 Norte, 105 e 108 e a entrada da Liga em Ever Grande. Na recepção da Frontier, a primeira visita passa pela conversa com Scott. No Battle Dome, o atendente leva o jogador ao lobby do PWT. O retorno passa pela porta do lobby. [Pontos de partida, controles e coordenadas](percursos.json)

Os testes dirigidos usam uma bateria de 24 insígnias posicionada no mapa vizinho da passagem. Depois do posicionamento inicial, os controles levam o personagem ao destino. O jogo salva pelo menu, um novo núcleo reabre a bateria e o personagem volta pelos controles. Conferimos mapa, posição, protagonista, equipe, insígnias, texto FAST e Surf quando aplicável. O controle adicional da Rota 4 parte diretamente do save de Kanto após Eren, com uma insígnia, visita o Centro Pokémon e retorna. A matriz descreve o trecho exercitado. A jornada desde a abertura, a inscrição na Safari Zone e o balanceamento dos duelos têm escopo próprio. [Save após Eren](../../ia6-kanto/saves/normal-rota4-apos-eren.sav)

## Arquivos e reprodução

Cada ZIP reúne 182 saves de bateria da edição, além dos relatórios e das capturas dos percursos dirigidos. As pastas `publica` e `candidata` registram o resultado antes do reparo no Pages e na costa do #169. A pasta `corrigida` contém o percurso com a correção aplicada sobre a costa. As pastas `loja` e `rivais` contêm os dois testes de Four Island repetidos sobre as outras composições. Em `rodada-144` ficam os 144 relatórios do reteste da edição corrigida com uma primeira insígnia, com um save por passagem confirmada. Para jogar a partir de um save, use o GBA com o SHA-256 do respectivo relatório. [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Totais e hashes dos ZIPs](manifesto.json)

Para conferir os arquivos na raiz do repositório, use Python 3. O verificador abre os ZIPs e lê o slot mais recente de cada bateria.

```sh
python3 Aqui/provas-ia2-gen1-4/acessos-dirigidos/provas.py
```

Para reproduzir Four Island com texto FAST e avanço de quadros sem espera, compile a ponte da rodada anterior com libmgba-dev 0.10.5 e tenha Pillow instalado. O exemplo abre a candidata Hard corrigida. A opção `--map four-island-terra` repete o controle terrestre. Retire `--map` para percorrer toda a lista.

```sh
lote=Aqui/provas-ia2-gen1-4
cc -O2 -shared -fPIC "$lote/rodada-144/bridge_campo.c" -lmgba -o /tmp/ia2-campo.so
python3 "$lote/acessos-dirigidos/repetir.py" Hard corrigida /tmp/Hard-four-island.gba /tmp/ia2-campo.so /tmp/four-island --map MAP_FOUR_ISLAND
```

Os 12 IDs pendentes abrangem as seis salas de Contest, duas salas do Battle Palace, a sala do campeão de Hoenn e o Hall da Fama, a arena do PWT e o protótipo da Rota 104. A matriz indica o acesso a investigar para cada ID. [Fila de verificação](matriz.tsv)
