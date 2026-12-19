# Oito ginásios extras · Gen 1–4

**[Lilycove após o #293](../../../ia5-camaras-e-treino/wally/README.md)** · Wally assume a posição de Whitney. O caminho da planta 87.1 continua igual. As referências a Whitney abaixo identificam as provas anteriores.

[Jogos e SHA-256](../../../../roms/README.md) · [Montagem a partir do #245](../../../../mods/hoenn/gen1-4-plantas/README.md) · [Provas completas no mGBA](provas.zip) · [Controle automatizado](../../../../tools/hoenn/test_gen1_4_plantas.py)

## Caso 11 de Fallarbor

Na versão do #245, o topo da cerca viva terminava em corte reto. As bases em x 20–21 e 24–25, y 51–52, carregavam quadrados de outra cor. Agora cada árvore tem copa fechada, chão da própria sala sob as folhas e espaço livre até a próxima dupla. Lilycove usava o mesmo tipo de recorte em outro banco. Em Three Island, havia ainda o começo de um segundo arco sob cada coluna.

![Mesmo ponto em Fallarbor, incluindo a retomada nas duas edições](11.png)

## O que muda ao jogar

O triângulo azul marca a porta. Os pontos numerados mostram onde o jogador é visto no percurso testado. A área branca é piso transitável, calculado pelos blocos da ROM. Objetos sólidos aparecem como espaços escuros. A escala é a mesma nas oito salas. O caminho azul mostra uma das alternativas nos salões com bifurcações.

![Oito percursos novos sem objetos ou texturas](plantas.png)

<details>
<summary>Comparar com as plantas da versão anterior</summary>

![Oito plantas na revisão do #245](antigas.png)

</details>

| Mapa e líder | Como o percurso orienta o jogador | Passos de ida | Abordagens em ordem (x, y) |
| --- | --- | ---: | --- |
| 87.0 · Morty | Fantasma. Escolha a ala de uma das criptas. Desça para contornar as lápides e volte ao centro pela galeria norte. | 82 | (20,43) (20,38) (20,22) (20,12) |
| 87.1 · Whitney | Fada. Contorne o jardim pelo leste e pelo norte. Entre nas fileiras de flores pelo oeste e caminhe até Whitney. | 117 | (27,41) (38,26) (23,15) (11,24) |
| 87.2 · Steven | Aço. Passe pelas bancadas metálicas e desça até a galeria inferior. Suba pela ala leste e chegue à esquerda do líder. | 136 | (9,47) (18,39) (34,29) (14,14) |
| 87.3 · Bugsy | Inseto. Passe entre os canteiros do viveiro e suba pelos dois patamares à direita até o jardim mais alto. | 68 | (27,46) (27,40) (35,29) (43,14) |
| 87.4 · Candice | Gelo. Atravesse o arco oeste e escolha um dos dois lados da ilha de gelo. As pistas se unem antes da quarta abordagem. | 98 | (17,52) (12,45) (23,34) (23,12) |
| 87.5 · Clair | Dragão. Siga o corredor oeste entre as esculturas e cruze para a ala leste. Aproxime-se pela direita de Clair. | 92 | (14,52) (9,40) (9,28) (15,20) |
| 87.6 · Karen | Sombrio. Passe pelas colunas violetas, dobre para o sul no salão interno e suba pela direita. Desça até Karen e olhe para baixo. | 116 | (18,49) (11,39) (29,41) (36,30) |
| 87.7 · Oak | Misto. Contorne as estantes. Na sala de leitura, escolha a volta longa a oeste ou o corredor leste. Depois suba até a bancada de Oak. | 100 | (25,50) (25,36) (25,21) (18,13) |

![Entrada antiga e entrada nova de cada ginásio](entradas.png)

![Arena antiga e arena nova de cada ginásio](arenas.png)

## O que as provas cobrem

O [arquivo](provas.zip) separa Normal e Hard. Os números 0 a 7 seguem a tabela. Os arquivos de bateria são cópias de ensaio, com preparação artificial. Guarde seu save pessoal separado.

- Em `antes` e `depois235`, abra `N-mapa.png` para ver a sala inteira. As câmeras de porta, entrada e arena são quadros de 240 × 160. O mosaico junta imagens do mGBA em posições preparadas, com abordagens desativadas durante as fotos. A câmera de Karen passa ao norte porque a posição antiga virou parede.
- Em `percurso`, cada partida começa do lado de fora. O direcional atravessa a porta, os quatro treinadores abordam a três casas e o jogador faz SAVE e reinicia após o segundo. Depois do líder, percorre o caminho inverso, sai, salva e reinicia no exterior. O retorno termina com o passo na porta, contado separadamente da caminhada. Os JSONs registram os IDs, a posição antes da abordagem, as coordenadas do Continue e a verificação de insígnia e TM. Não há reposicionamento durante essas caminhadas.
- Em `alternativas`, a bateria gravada após sair de cada sala permite entrar de novo pelo direcional. Em Lavender, Slateport e Pallet, o jogador toma as outras passagens, chega ao líder e volta pela porta. O laboratório tem duas escolhas de lado.
- Em `N-sight.json`, a partida de controle começa ao lado da sexta casa de cada treinador. O jogador espera 150 quadros sem batalha, entra na sexta casa e é abordado. O teste dos blocos exige seis casas livres, sétima bloqueada, aproximações laterais transitáveis e nenhuma interseção de campos de visão. Retirando qualquer um dos quatro campos do piso disponível, nenhuma casa ao lado do líder pode ser alcançada.
- Em `legado`, casos 0 a 7, um SAVE da versão anterior fica em uma posição que virou obstáculo. O caso 8 usa a foto 11, com as recompensas já recebidas. Ao abrir na nova ROM, o jogador volta ao saguão do mesmo ginásio. Verificamos o jogador e o guia visíveis, as posições de todos os blocos carregados, a equipe, as flags dos ginásios e duas variáveis de campanha. Após andar, salvar e reiniciar, o jogador mantém a nova posição.
- Em `lados`, 21 tentativas por edição testam os dois lados e a base de sete conjuntos nas entradas de Bugsy, Whitney e Karen. O ponto (22,52) foi alcançado a pé e reaberto pelo Continue.
- O teste de regressão rejeita o chão das duas salas da versão antiga, uma copa cortada, uma árvore incompleta e uma passagem aberta atrás do treinador. Compara as curvas sem considerar o comprimento nem o espelhamento. O defeito escapava da verificação de acesso porque era possível chegar ao líder mesmo com o fundo errado sob a árvore.

O caso 01 do [alerta #234](../../../alerta-visual-234/README.md) inclui o exterior de Fallarbor. A entrada e a volta pela porta (14,22) estão cobertas. A calçada, as árvores externas e a passagem ao lado do MART continuam sob revisão da IA 2. Este teste não libera o restante do alerta.

## Integração sobre a Silph

[Comparação das ROMs e dos 32 mapas acompanhados pelo alerta](composicao.json). A conferência exige o par do #245, igualdade dos dados de habitats, conexões e gatilhos de encontro, diferenças no chão exatamente nos oito ginásios e igualdade dos trechos reservados à travessia lunar, aos portos e à Silph. A opção de terreno idêntico da IA 5 sinaliza 87.0 porque os interiores foram redesenhados.

A [comparação do #242](../../../alerta-visual-234/ia1/pos-240/README.md) serviu de controle negativo. Removemos o comprimento dos trechos retos e comparamos cada sequência também em espelho. O teste rejeita caminhos iguais e qualquer percurso inteiro que se repita no início de outro. A mesma verificação é feita nos registros do emulador.

## Como repetir

Primeiro [reconstrua o par](../../../../mods/hoenn/gen1-4-plantas/README.md#como-reconstruir). Use mGBA com a biblioteca de desenvolvimento, Pillow e a fonte DejaVu Sans. O arquivo inclui a bateria inicial de cada edição. Elas vieram da v13 do #233, após completar os quatro duelos de rival pendentes na partida de 24 insígnias. Para criar outra bateria, use a opção `--mode unlock` de `jogar.py`. Para repetir o ensaio com as mesmas partidas, extraia as baterias como indicado abaixo. As comparações usam o par do #245 e a nova montagem. Em cópias independentes, a rotina reabre o ginásio testado, usa texto rápido e aumenta os atributos do jogador para acelerar as lutas. O mGBA executa sem limite de quadros. O objetivo é conferir movimentação, eventos e retomadas. Os resultados de combate não medem dificuldade.

```bash
gcc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/bridge.so
h=Aqui/provas-gen1-4/ia4/plantas-235
for ed in Normal Hard; do
  name=Pokemon-Journey-Gen1-4-$ed.gba
  base=/tmp/antes235/$name
  rom=/tmp/depois235/$name
  out=/tmp/ia4-235/$ed
  sav=$out/circuito.sav
  mkdir -p "$out"
  unzip -p "$h/provas.zip" "$ed/circuito.sav" > "$sav"
  python3 "$h/vistas.py" "$ed" "$base" /tmp/bridge.so "$sav" "$out/antes" --outside
  python3 "$h/vistas.py" "$ed" "$rom" /tmp/bridge.so "$sav" "$out/depois235" --outside
  python3 "$h/legado.py" "$base" "$rom" /tmp/bridge.so "$sav" "$out/legado"
  python3 "$h/lados.py" "$rom" /tmp/bridge.so "$sav" "$out/lados"
  python3 "$h/jogar.py" "$ed" "$rom" /tmp/bridge.so "$out/percurso" --use "$sav"
  python3 "$h/alternativas.py" "$rom" /tmp/bridge.so "$out"
done
python3 "$h/composicao.py" /tmp/antes235 /tmp/depois235
python3 "$h/provas.py" /tmp/antes235 /tmp/depois235 /tmp/ia4-235 --out /tmp/ia4-235/resultado
```
