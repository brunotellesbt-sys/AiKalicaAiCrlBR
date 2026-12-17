# Rota 114 · Ensaio de ligação do rio a Sea211

> **Atualização após o #262.** A [foz integrada](../../provas-ia2-gen1-4/foz/README.md) usa os mapas 96.7 e 96.8 e o recife de 92.69. Os ensaios anteriores da Rota 114 abaixo ficam como histórico, com as respectivas bases originais.

> [!CAUTION]
> **[Revisão atual limitada às 192 casas editadas](FAIXA.md) · Reprovada em Normal e Hard.** Em 162 casas o centro do marcador sai da linha azul nos dois zooms. A encosta e as árvores aparecem partidas e repetidas. Usar apenas os saves da faixa editada. As viagens completas abaixo são registros anteriores do #259 e não devem ser repetidas em locais concluídos.

## Histórico do piloto

**Caso 10 do [alerta #234](../../alerta-visual-234/README.md) · IA 2 com o percurso da IA 3 · 16/12/2026.** A ligação funcionou em cópias temporárias do [par 3d9c8537 do PR #257](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/3d9c85373673d68b917f5006f4c8040769a82213/roms). **A saída permanece fechada nos downloads.** O ensaio isola o problema de navegação, da janela antiga do Continue e do marcador do Atlas. A arte das margens, os encontros e a ocupação dos dados ainda impedem a publicação.

[Partidas, tentativas interrompidas, comandos e imagens](provas.zip) · [Conferência das provas](verificar.py) · [Experimento](ensaio.py) · [Sonda dos dois lados](sonda.py) · [Continue e projeção](janela.s) · [Controle negativo e queda](../../provas-gen1-4/ia3/rota114/README.md)

## Da água abaixo da queda até os dois destinos

Partida em (0,16) da Rota 114 com os quatro saves anteriores do #253, dois por edição, com e sem Waterfall. São partidas preparadas com Surf e sem insígnias. Em cada uma, saí para oeste, alcancei a água da Rota 115 junto a Meteor Falls, voltei ao rio, segui novamente para oeste e subi até Cinnabar. Voltei à mesma casa na Rota 114. Foram 154 passos por sentido para a 115 e 288 por sentido para Cinnabar. O [controle da IA 3](../../provas-gen1-4/ia3/rota114/ligacao.py) confere mapa, coordenadas, altura e Surf a cada passo, abre o Atlas nos dois zooms e usa SAVE e Continue nos dois destinos e nos dois retornos.

| Edição | Saída oeste do rio | Rota 115 após Continue | Cinnabar após Continue |
| --- | --- | --- | --- |
| Normal | ![Saída](Normal-rio.png) | ![115](Normal-rota115.png) | ![Cinnabar](Normal-cinnabar.png) |
| Hard | ![Saída](Hard-rio.png) | ![115](Hard-rota115.png) | ![Cinnabar](Hard-cinnabar.png) |

Cada uma das quatro viagens completas teve **884 passos, 38 mudanças de mapa e quatro ciclos de SAVE e Continue**. O mGBA rodou sem limite de velocidade. As viagens completas usaram apenas os controles depois de abrir a bateria. Os encontros selvagens continuaram ativos. Houve cinco tentativas interrompidas durante fugas ou diante de um passo sem deslocamento. As partidas completas em Normal sem/com Waterfall usaram espera inicial de 39/39 quadros e em Hard de 78/140. O ZIP preserva as tentativas e o registro de execução. A variação de encontros pode exigir outra espera. O teste de reprodução reinicia uma partida interrompida desde a origem, sem saltar o ponto em que parou.

## Sair do mar revelou um segundo bloqueio

A primeira cópia acrescentou 63 colunas à direita de 95.67, manteve as oito colunas de origem exceto três pedras, acrescentou as conexões recíprocas com deslocamentos +1 e −1 e removeu as duas pedras em x=0 de 0.29. A saída pelo rio funcionou. A bateria do mar em (6,17), com 24 insígnias, manteve o recife em (7,17) depois de Continue. Substituir só esse recife revelou um novo bloqueio em x=8. O save ainda tinha `0x03FF` onde a grade original acabava.

No ensaio corrigido, a rotina em `0x4F3900` identifica essa janela antiga na faixa navegável de Sea211, deixa o jogo reconstruí-la e entrega o controle ao Continue do #257. Na margem do rio troca só as pedras antigas correspondentes. Foram **12 sondas** nas três fileiras de água, sempre a partir das duas extremidades em cada edição. Cada uma atravessou 65 casas até a outra ponta e voltou. Os acessos às fileiras 18 e 19 acrescentaram um ou dois passos por sentido. Houve SAVE, encerramento do núcleo e Continue após as casas 1, 32 e 65 do corredor e na volta. O [verificador](verificar.py) confere as duas gravações de cada bateria e o hash de cada arquivo anunciado.

| Edição | Mar antes da migração | Primeira casa liberada | Meio da passagem | De volta ao rio |
| --- | --- | --- | --- | --- |
| Normal | ![Recife](Normal-bloqueio.png) | ![Saída](Normal-mar.png) | ![Meio](Normal-meio.png) | ![Rio](Normal-retorno.png) |
| Hard | ![Recife](Hard-bloqueio.png) | ![Saída](Hard-mar.png) | ![Meio](Hard-meio.png) | ![Rio](Hard-retorno.png) |

## Regressão no mar e confirmação da versão pública

O teste [baterias.py](baterias.py) abriu as 24 baterias do #253, incluindo o alto da queda e os destinos antigos. Em Sea211, no lugar da antiga tentativa de entrar na pedra, o teste confere água nas colunas 7 e 8. O percurso marítimo original repetiu os 624 passos, 34 mudanças de mapa e o mesmo Atlas em cada edição. A prova compara cada avanço com a partida anterior. As gravações novas, incluindo as partidas do rio e as três faixas, somam **48 ciclos de SAVE e Continue por edição**.

A [publicação em 65f27c46](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49806341980) contém as ROMs do #257 com o recuo de Cinnabar. A [conferência pública](pages.json) comparou os dois downloads de 32 MiB, o manifesto, o Atlas da Gen 1–4, o HTML e o JavaScript do player com a montagem local. O piloto abaixo da cachoeira é exclusivo deste ensaio.

## Atlas e limites de integração

Na primeira cópia, um passo para oeste deslocava o marcador de (17,76) para (21,70). O desvio experimental em `0x17AF96` interpola no retângulo x=7–70, y=17–19 de 95.67. Cada uma das 12 sondas conferiu 13 posições em 1× e 2×. A primeira projeção corrigia apenas a fileira superior. Os testes seguintes detectaram um pixel de diferença nas demais. A projeção atual encontra a divisa em (17,76) para a fileira 17 e (16,76) para as fileiras 18 e 19. Sea211 mantém (13,70) na origem. A projeção intermediária é provisória. A arte aprovada do Atlas continua idêntica. Um movimento suave ainda pode passar fora da rota desenhada.

- **IA 2.** A ligação física está demonstrada. Os encontros entre a montanha, a mata e o mar no extremo oriental ainda têm cortes e repetição. Compor as margens e inspecionar cada câmera antes do aceite. A solução provisória repete duas colunas da Rota 114. O corredor de recifes serve só ao teste.
- **IA 3.** Confrontar as 63 colunas com a malha oficial, os bancos de fundo, a ocupação dos vizinhos, os limites de acesso e o traçado aprovado. A grade experimental tem 71 × 32, mas o índice espacial continua registrando 8 × 32. Revisar somente as casas que receberem edição. Reaproveitar as provas arquivadas dos vizinhos e da cachoeira.
- **IA 1.** A grade e as conexões usam uma faixa zerada em `0x50D000` de um banco de treinadores, sem reserva homologada. Validar espaço e rotina com todos os consumidores antes da integração. Proteger a cadeia de Continue, as edições e os controles negativos das versões anteriores.
- **IA 5.** Conferir encontros, habitats e AREA em toda a nova faixa. As fugas registradas não comprovam a ecologia nem o equilíbrio.

## Como conferir

Para ler as provas sem abrir o jogo, seguir a [conferência dos dados](FAIXA.md#conferir-os-dados). Para reproduzir só a faixa editada, usar libmgba, GNU Arm Embedded Binutils, Python 3, Pillow e um clone que contenha o commit indicado. Cada partida inicia em x=7 e termina em x=70 de 95.67. As cópias de teste são temporárias.

```bash
set -eu
d=Aqui/provas-ia2-gen1-4/piloto-rio-114
(cd "$d" && sha256sum -c SHA256SUMS)
tmp=$(mktemp -d)
mkdir "$tmp/base"
rev=3d9c85373673d68b917f5006f4c8040769a82213
git cat-file -e "$rev^{commit}" || git fetch --depth=1 origin "$rev"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    git show "$rev:roms/$n" > "$tmp/base/$n"
done
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/mgba.so"
for ed in Normal Hard; do
    python3 "$d/faixa.py" "$tmp/base" "$tmp/mgba.so" "$tmp/provas" "$ed"
done
python3 "$d/../recuo/arquivar.py" "$tmp/provas" "$tmp/faixa.zip"
python3 "$d/atlas.py" "$tmp/base" --provas "$tmp/faixa.zip"
```

| Edição | SHA-256 do par de entrada | SHA-256 da cópia temporária com Continue e GPS |
| --- | --- | --- |
| Normal | `290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee` | `5cce03c53d0af9e31b7ea9f1910f9be779899078e14348b3f291804334544ecf` |
| Hard | `10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda` | `f157715e52c228892042a537ea30fe96de4ca888ef9d570910edd787fcc79957` |
