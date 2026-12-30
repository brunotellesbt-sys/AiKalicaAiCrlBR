# IA B · Ginásios extras e caminhos de volta

[Divisão do #363](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363) · [Imagens](../../docs/design/revisao-b/README.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [42 pares](pares.tsv) · [46 posições](posicoes.tsv)

**Resultado na base do #364.** Os oito interiores conservam as plantas e a arte verificadas no #345. Nas duas edições da Gen 1–4, o mGBA confirmou a volta pelos 42 pares de áreas do levantamento e pelas 46 posições que ficaram pendentes no #258. Não encontramos um desnível que exigisse alterar a ROM. Os testes de campo usaram cópias de partidas com 24 insígnias.

## Caso 11 · Oito entradas do #235

O [#247](../provas-gen1-4/ia4/plantas-235/README.md) corrigiu a copa cortada e o fundo turquesa na foto 11 de Fallarbor, o recorte de Lilycove e a coluna duplicada de Three Island. O [#345](../../docs/design/ginasios-unicos/README.md) substituiu essas plantas. Cada uma hoje tem um único percurso principal com quatro abordagens obrigatórias em pontos distintos. Compare as [oito plantas sem decoração](../../docs/design/ginasios-unicos/plantas.png) com o traço verde e os pontos de abordagem em laranja.

Em cada linha, **4/4 e líder** indica quatro abordagens na ordem prevista e vitória sobre o líder, nas duas edições. As duas últimas colunas são as coordenadas gravadas pelo #345 e conferidas após fechar o emulador e usar Continue. A primeira fica no interior depois da segunda luta. A segunda fica fora da sala, após vencer, refazer o caminho e sair. As coordenadas começam em zero.

| Sala e comparação | Percurso e acabamento | Passos até o desafio | Normal e Hard | Continue interno | Continue após sair |
|---|---|---:|---|---|---|
| [87.0 · Lavender](../../docs/design/ginasios-unicos/README.md#lavender) | Morty, Fantasma. A volta oeste entre lápides e lanternas termina num eixo ao norte. | 98 | 4/4 e líder | (6,30) | (27,14) |
| [87.1 · Lilycove](../../docs/design/ginasios-unicos/README.md#lilycove) | Wally, Fada. Cerejeiras inteiras no jardim, subida a leste e retorno pelo miolo. Whitney é a referência antiga. | 125 | 4/4 e líder | (38,24) | (47,26) |
| [87.2 · Ever Grande](../../docs/design/ginasios-unicos/README.md#ever-grande) | Steven, Aço. A passarela entre painéis metálicos e cristais desce no centro e sobe a leste. | 136 | 4/4 e líder | (18,39) | (11,55) |
| [87.3 · Fallarbor](../../docs/design/ginasios-unicos/README.md#fallarbor) | Bugsy, Inseto. Curva a oeste, duas subidas e passarela de madeira. As copas fecham e as bases têm o piso do bosque. | 94 | 4/4 e líder | (14,36) | (14,23) |
| [87.4 · Slateport](../../docs/design/ginasios-unicos/README.md#slateport) | Candice, Gelo. Pista contínua pelo oeste, retorno à direita entre cristais e placas de gelo. | 98 | 4/4 e líder | (12,44) | (13,22) |
| [87.5 · Six Island / Rune Isle](../../docs/design/ginasios-unicos/README.md#rune-isle) | Clair, Dragão. Subida junto ao lago, postos em lados opostos e duas curvas no tapete do santuário. | 102 | 4/4 e líder | (9,39) | (5,18) |
| [87.6 · Three Island / Kin Isle](../../docs/design/ginasios-unicos/README.md#kin-isle) | Karen, Sombrio. O observatório se contorna pela direita e o jogador chega à líder por cima. | 116 | 4/4 e líder | (11,38) | (4,19) |
| [87.7 · Subsolo de Oak](../../docs/design/ginasios-unicos/README.md#subsolo-de-oak) | Oak, Misto. Escada do laboratório, curva à direita, travessia a oeste e zigue-zague entre as bancadas. | 146 | 4/4 e líder | (29,37) | (11,6) |

**Como conferimos.** O [verificador](conferir.py) recupera em memória o par do #345 e compara cada sala com a ROM do #364. As grades, bordas, eventos exportados, bancos gráficos e a rotina de migração das salas coincidem. A regressão decodifica a arte por bloco, confere o piso transitável, as curvas e os campos de visão. Os [arquivos Normal](../../mods/hoenn/gen1-4-ginasios/provas/Normal.zip) e [Hard](../../mods/hoenn/gen1-4-ginasios/provas/Hard.zip) do #345 contêm as partidas. Para a sala 87.3, por exemplo, veja `depois/3.json`, `3-posto0.png` a `3-posto3.png`, `3-meio.sav` e `3-saida.sav` na mesma pasta. Os diretórios `antes` e `legado` documentam a migração do save antigo para o saguão quando o piso mudou.

As lutas com equipe reforçada, o retorno e a migração foram gravados no #345. Nesta revisão reaproveitamos essas partidas e conferimos os dados atuais das salas. A prova não mede balanceamento. A IA A cuida da fachada externa de Fallarbor e a IA C cuida dos bloqueios de campanha, inclusive o da escada de Oak.

## Caso 14 · Retornos medidos agora

O [#267](../provas-ia2-gen1-4/retornos-258/origem-264/README.md) isolou 42 pares de áreas em 22 mapas. O [#280](../provas-ia2-gen1-4/retornos-258/README.md) destacou nove pares em sete mapas com grade já modificada naquela etapa. Cinco tinham gravações nos dois sentidos em Meteor Falls e Granite Cave. Os quatro abaixo só tinham desvios calculados. O [#290](../../mods/hoenn/gen1-4-sem-ledges/README.md) nivelou os desníveis depois disso.

| Prova | Desvio calculado antes do #290 | Ida a pé, SAVE e Continue | Volta a pé |
|---|---|---|---|
| 104 · Rota 104, 0.19 | 66 movimentos por Petalburg Woods | (29,51) → (27,51) | (29,51) |
| 15 · Rota 15, 37.33 | 10 movimentos via Rota 14, Cut em (1,47) | (71,8) → (71,10) | (71,8) |
| shoal · Shoal Cave, 24.49 | 160 movimentos pelas escadas de 24.47 e 24.48 | (19,3) → (19,5) | (19,3) |
| frontier · Battle Frontier, 26.14 | 236 movimentos por Surf, cachoeira e Artisan Cave | (28,8) → (28,10) | (28,8) |

Cada retorno acima levou dois passos. Não foi preciso sair do mapa, usar Cut, Surf ou bicicleta. Em Shoal a partida foi posicionada na sala de maré baixa. O ensaio não cobre a chegada pela entrada da caverna ou a troca da maré. Os desvios longos permanecem como cálculos históricos.

### O que conta como prova

- **[42 pares](pares.tsv) por edição.** Os números A e B identificam os patamares da grade anterior ao #290. A verificação associa a partida a A e a chegada a B pela grade histórica. Na grade atual, também confere por cálculo a ligação entre as antigas referências. No mGBA o jogador vai de uma posição em A até uma em B, salva, reinicia, usa Continue, volta sobre as mesmas casas e termina na origem. São 580 passos por edição. Em Seafloor Cavern 24.31, o treinador abordou o jogador em (4,8) durante a primeira tentativa. O percurso 22 → 261 passou a leste, sem remover o NPC. Em Magma Hideout o cruzamento direto fica em 24.86 e dispensa o desvio pelo encontro com Maxie em 24.91.
- **[46 posições](posicoes.tsv) por edição.** O [#258](../provas-gen1-4/ia4/desniveis/README.md) comprovou 120 retornos entre 166 saltos acionados. O [#274](../provas-gen1-4/ia4/desniveis/retornos/README.md) calculou alternativas para as outras 46 posições. Na versão atual, oito aparecem nos percursos dos pares. Nas outras 38 testamos os dois passos de ida e os dois de volta em separado, sem reinício entre eles. O arquivo identifica a origem, a antiga casa de salto e o destino. Inclui as três fileiras de Fortree, fora dos 42 pares.
- **Limite.** Foi preparada apenas a posição inicial de cada teste, com repelente na cópia da partida. Os movimentos foram feitos pelos controles, com a mesma equipe e recursos nos dois sentidos. Não se simulou uma campanha desde zero, nem cada combinação de portas, NPCs e fases de missão. A contagem de pares não deve ser somada à de posições. Nenhum atalho ou mapa foi alterado por esta revisão.

## Arquivos e reprodução

[Prova Normal](Normal.zip) · [Prova Hard](Hard.zip) · [SHA-256](SHA256SUMS) · [Comparações do terreno](../../docs/design/revisao-b/README.md)

Cada ZIP inclui `resultado.json`, com as somas da ROM, da partida inicial e dos 42 saves intermediários, os passos e as capturas nomeadas pela primeira coluna das tabelas. O prefixo `104`, por exemplo, identifica `104-inicio.png`, `104-outro-lado.png`, `104.sav`, `104-continue.png` e `104-volta.png`. As letras L, O, N e S indicam leste, oeste, norte e sul.

Na raiz do repositório, com Python 3.12 e Pillow, confira os arquivos sem abrir o jogo.

```bash
(cd Aqui/revisao-b && sha256sum -c SHA256SUMS)
python3 Aqui/revisao-b/conferir.py
```

Para reproduzir os testes de campo com libmgba 0.10 e seus cabeçalhos, use uma pasta temporária. Os arquivos originais de campanha permanecem intactos.

```bash
pasta=$(mktemp -d)
cc -O2 -fPIC -shared Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$pasta/campo.so"
for edicao in Normal Hard
do
    python3 Aqui/revisao-b/percorrer.py "$pasta/campo.so" "$edicao" "$pasta"
done
```
