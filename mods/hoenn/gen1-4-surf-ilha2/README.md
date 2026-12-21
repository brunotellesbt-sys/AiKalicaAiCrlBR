# Two Island, Rota 97 e Kindle Road na Gen 1–4

[Atlas das duas ROMs](atlas.png) · [Normal](provas/Normal/campo.json) · [Hard](provas/Hard/campo.json) · [Hashes, BPS e arquivos alterados](manifest.json) · [Detector de padrões](../../../tools/porymap/README.md#revisar-tiles)

## Como passar da água para a grama

No porto de Two Island, com o barco pequeno à esquerda e o barranco à direita, suba duas casas e vire à direita. Para voltar, olhe para a esquerda ou para baixo e aperte A para usar Surf. Quem salvou junto à margem pode carregar o arquivo pelo Continue.

| Bloqueio anterior | Desembarque | Volta com Surf |
|---|---|---|
| ![Água bloqueada antes](provas/Normal/agua-antes-bloqueio.png) | ![Treinador na grama](provas/Normal/agua-depois-desembarque.png) | ![Opção de Surf](provas/Normal/grama-depois-pergunta-L.png) |

O mapa 37.13 usa J633. A água entre o píer e a costa tinha colisão mesmo na parte sem obstáculos. Removemos apenas o bit `0x0400` em (12–14,7), (14,8–14) e (15,14). A altura, os gráficos, as conexões e os eventos permanecem iguais. A tabela de atualização do Continue em `0x520000` troca somente os blocos antigos nessas coordenadas. O personagem fica onde salvou.

## O que faltava no mapa-múndi

| Trecho visto com o cursor afastado | Antes | Agora |
|---|---|---|
| Rota 97, junto à curva ao norte de Fuchsia | ![Quina em diagonal](provas/Normal/agua-antes-curva.png) | ![Quina fechada](provas/Normal/agua-depois-curva.png) |
| Kindle Road, entre as praias ao norte de One Island | ![Sem traço](provas/Normal/agua-antes-kindle.png) | ![Água sinalizada](provas/Normal/agua-depois-kindle.png) |

A curva da Rota 97 só se tocava na diagonal. A água navegável de J1837 já contornava a curva. J639 já tinha 39 casas de mar na coluna 8, entre as praias das linhas 19 e 59. O Atlas agora marca (64,47) e (138,27–29). No zoom, a meia linha de areia acima do canal permanece intacta. O teste compara os 4 pixels de 1× e os 14 de 2× com as capturas das duas edições. Mantivemos o GPS e o terreno dessas duas rotas.

A preparação do Pages usava uma imagem fixa de uma camada antiga. Agora compara a exportação do Atlas mais recente com os cartuchos que vão para o site. O teste também monta um par divergente com a Hard anterior e exige que a publicação falhe.

## Reprodução a partir do #323

Use o Porymap 6.3.1 preparado conforme o [guia](../../../tools/porymap/README.md). Reúna em `BASE` as duas ROMs Gen 1–4, `SHA256SUMS` e `Journey-Gen1-4.zip` da revisão `8a4e1ef9`. Defina `LIB` com o caminho da ponte mGBA e `OUT` com uma pasta de trabalho nova.

```sh
MOD=mods/hoenn/gen1-4-surf-ilha2
python3 "$MOD/montar.py" "$BASE" "$OUT"
for ED in Normal Hard
do
    python3 "$MOD/provar.py" "$LIB" "$BASE" "$OUT/roms" "$OUT/provas" "$ED"
done
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_surf_ilha2.py -v
python3 tools/porymap/migrar.py conferir
```

O ensaio prepara duas partidas na versão anterior, com posicionamento inicial, texto rápido e repelente. Reproduz o bloqueio em Surf em (14,15) e a falta de resposta na grama em (15,13). Em seguida usa os saves antigos nas duas edições novas. Verifica os 11 blocos carregados, os passos sob controle, os dois desembarques, as duas direções de embarque, o salvamento no menu e o retorno pelo Continue. A prova guarda os hashes de cada bateria gerada na execução. Uma nova execução pode produzir bytes de save diferentes.

O percurso no emulador fica restrito à Ilha 2. Para as rotas que tiveram só o desenho alterado, conferimos a grade das ROMs e o mapa aberto no menu. Os [relatórios da ferramenta](../../../Aqui/provas-gen1-4/ia3/padroes-tiles/README.md) incluem o ensaio histórico sobre o #314. As capturas desta pasta usam o #323 e a nova montagem.

O [relatório de navegador do #324](provas/browser-324.json) corresponde às ROMs desta camada. O #321 acrescentou a restauração de Water Path depois dela. Para testar o #324 isoladamente, use as ROMs em OUT/roms geradas pelo comando de montagem acima.

## Parte 1 após o #331

A montagem de `b447e07c` inclui Water Path, as moradias, as passagens sob as coberturas, Dewford e o cais de Cerulean. Para medir se essas mudanças afetaram o porto da Ilha 2, repetimos o percurso com os mesmos arquivos `agua-antigo.sav` e `grama-antigo.sav` do #323. O modo `--replay` entra pelo Continue. Ele não reposiciona o treinador nem prepara outra partida.

| Edição | ROM do #324 | ROM do #331 | Capturas, baterias e comandos |
|---|---|---|---|
| Normal | `9dac2f76` | `28686e3f` | [Normal](provas/integracao-Normal.zip) |
| Hard | `e130a0d0` | `5b9bcbd2` | [Hard](provas/integracao-Hard.zip) |

Cada ZIP separa as execuções em `324/` e `331/`. Cada pasta tem o registro do mGBA, três gravações novas e 17 PNGs nativos. O teste confere as identidades das ROMs e dos saves, os 26 movimentos do percurso iniciado no mar, os dois do percurso iniciado na grama, os 11 blocos corrigidos e as 210 casas da câmera salva. Também compara os PNGs entre as duas versões. Os pares incluem o Atlas em 1× e 2×, a Rota 97 e Kindle Road. A prova de campo se limita à Ilha 2.

A câmera guardada no save mudou em duas casas do píer. O #329 liberou a passagem sob o telhado na linha 8 de J633. A partir do mar, a câmera inclui (7,8) e (8,8). A pé, só (8,8) entra na janela. O teste exige os blocos `0x13F1` e `0x13F2` lidos da ROM e confere todas as demais casas contra a gravação do #324.

[Comparação das telas](../../../docs/design/ilha2-atlas/README.md#comparação-após-a-integração) · [Cinco edições no navegador após o #331](provas/browser-331.json). O teste dos downloads atuais lê a margem, os dois canais e os pixels dos dois níveis de zoom diretamente em `roms/`. Ele continua verificando essas áreas quando outra atualização acrescenta uma camada.

Para repetir, use duas pastas com os cartuchos originais dos PRs indicados e uma saída nova. Faça as duas execuções no mesmo período de iluminação do jogo. As capturas antigas noturnas da seção anterior permanecem arquivadas.

```sh
MOD=mods/hoenn/gen1-4-surf-ilha2
for ED in Normal Hard
do
    python3 "$MOD/provar.py" --replay "$LIB" "$ROM324" "$OUT/324" "$ED"
    python3 "$MOD/provar.py" --replay "$LIB" "$ROM331" "$OUT/331" "$ED"
    for IMG in "$OUT/324/$ED/"*.png
    do
        cmp "$IMG" "$OUT/331/$ED/${IMG##*/}" || exit 1
    done
done
```
