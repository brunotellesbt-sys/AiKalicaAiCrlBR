# Water Path permite andar no mar · testes do par v13

**Histórico do par anterior ao #248.** Na [versão corrigida e conferida nas duas edições](../pos-248/README.md), abra uma cópia do `.sav` pelo Continue. O jogo recupera o modo de locomoção antes do primeiro passo. As instruções de saída abaixo se aplicam às versões antigas.

**Em Six Island, o jogador pode entrar a pé na água por dois pontos de Water Path (37.56).** Ao salvar duas casas mar adentro e usar Continue, continua a pé sobre a água. Dá para voltar pelos mesmos passos. A falha existe na Normal e na Hard do #243 e do #233.

[Surf ativo na grama e saída em quatro passos](DESEMBARQUE.md) · [Seis saves em terra](water-path.zip) · [Câmeras e registros](provas.zip) · [Inventário por edição](referencia.json) · [Publicação do #233](publicacao.json) · [Somas](SHA256SUMS)

## Repetir no mGBA

Use uma cópia da [ROM da edição correspondente](../../../../roms/README.md) em uma pasta separada. Extraia um dos saves de `Normal/` ou `Hard/`, dê ao arquivo `.sav` o mesmo nome da cópia do GBA e escolha Continue. Preserve sua partida pessoal. Cada seta abaixo indica um passo. Se o primeiro toque só virar o personagem, toque de novo.

| Save | Partida | Caminho até a água | Onde salvar | Volta após reiniciar |
| --- | --- | --- | --- | --- |
| `agua-15-8-7.sav` | (15,7) | ↓ → → | (17,8) | ← ← ↑ |
| `agua-15-8-9.sav` | (15,9) | ↑ → → | (17,8) | ← ← ↓ |
| `agua-18-19-20.sav` | (18,20) | ↑ → → | (20,19) | ← ← ↓ |

O teste prepara uma bateria de 24 insígnias com Repel e posição em terra. Faz SAVE e reinicia. Depois do primeiro Continue usa só os controles e verifica o estado de Surf a cada passo. Em (15,8) e (18,19), os valores completos de grama são `0x0011` e `0x0009`. Os dois têm elevação zero. A leste, o jogador passa a `0x112B` a pé. Uma linha abaixo, em (15,9) e (18,20), a elevação é 4 e a entrada a pé fica bloqueada. A célula (17,19) tem um item. A partida começa ao sul para preservar a coleta.

**Para a correção pela IA 2**, manter a circulação entre os dois níveis em terra e a coleta. Confirmar a recusa a pé, a navegação legítima nos dois sentidos com a IA 3 e a leitura de encontros e AREA com a IA 5. Retestar o Continue de quem já salvou no mar sem Surf. Os três percursos de cada edição foram reproduzidos antes de qualquer reparo.

## Rota 115 e margens do alerta #234

O leitor percorreu 2.048 cabeçalhos por edição. Nos 38 mapas com o banco secundário da Rota 115, há sete pedras completas da família e duas incompletas. Ambas ficam em 0.30. A primeira perdeu a metade esquerda em (6,42) e (6,43). **A segunda perdeu a metade superior em (1,47) e (2,47)**. Surf passa por essas duas casas. Os restos `0x350` e `0x351` na linha 48 impedem descer. O teste vem de (5,47), tenta descer nas duas colunas, salva em (1,47), reinicia e volta a (5,47).

Entre os 184 mapas com o banco primário da Rota 12, sete trechos têm grama seguida diretamente por água a leste. O teste usa uma linha de cada trecho, aproxima o jogador pelo oeste e repete a caminhada após Continue. A busca de saídas de nível zero examina os quatro sentidos no interior dos mapas. As duas saídas que reproduziram a caminhada no mar ficam em Water Path.

| Mapa | Grama e intervalo de y | Resultado em campo |
| --- | --- | --- |
| 37.8 · Cinnabar | x=22, y=6 | Contato curto perto da placa do ginásio. A água segurou o jogador. Revisar a câmera em conjunto com o caso 06. |
| 37.30 · Rota 12 | x=19, y=36–39, 56–59 e 84–88 | Os três cortes dos casos 07–09 persistem. A água bloqueou a passagem a pé nas linhas 37, 57 e 86. |
| 37.56 · Water Path | x=15, y=8–9 e x=18, y=19–20 | Cortes entre níveis da encosta. A primeira linha de cada trecho deixa entrar no mar. |
| 37.61 | x=66, y=2–4 | O gramado chega à água entre duas paredes de rocha. A linha 2 bloqueou a saída a pé. Revisar o contorno. |

O inventário reconhece esses padrões de metatiles e separa peças que exigem ler o vizinho. Não cobre todos os desenhos de costa, diagonais ou a imagem guardada na divisa. O mesmo contato visual pode ter colisões diferentes.

## Integração de Moon-Dream

A IA 1 integrou o [#233](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/233) sobre o #243. Conferiu o par de `roms/`, os dois BPS, o manifesto, o Atlas e os downloads do [Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49293983656). Os hashes permanecem os da publicação. Esta revisão só altera testes e documentação.

- **Praia.** A nova ligação é 90.0 ↔ 96.6. O porto 76.17 e o corredor 90.2 separam a Rota 12 da passagem. Os 32 mapas de referência conservaram células e conexões. Das dez cenas por edição dos casos 03–10 e 12, só mudou a direção de um NPC em 07 na Normal e de outro em 08 na Hard. As [provas da campanha](../../../provas-gen1-4/ia3/campanha-lunar/README.md) cobrem seis colunas nos dois sentidos, portas, 35 retomadas por edição e as três capturas com 24 insígnias.
- **Portos.** Oito saves do #243 passaram por convite, recusa, saída, retorno, SAVE, reinício e Continue no #233. O [caso 16](../../README.md#16--rival-em-vários-lugares-com-leaf) continua aberto fora dos quatro portos.
- **Personagens.** A v13 realocou a tabela do grupo 96. O leitor antigo pressupunha tabelas consecutivas. O [novo leitor](../grupos.py) preserva o fim do grupo 95, exige os seis ponteiros anteriores do 96 e valida o layout 1833 de 96.6. A comparação reteve os 2.047 endereços anteriores. Por edição, o teste visitou 17 NPCs de 12 mapas, reabriu os 17 saves do #230 e verificou as abordagens dos treinadores 925 e 926. A orientação de NPCs móveis e a soma de saves recém-gravados podem variar entre execuções.

## Comandos

Para repetir a auditoria original, use a [revisão do #244](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/765604572fd8a7bf7ddda0ead4de49df75f917fc), que contém o par do #233. Os testes com `--v13` conferem esses hashes. Na [etapa seguinte da Silph](../../../ia6-kanto/ocupacao-silph/README.md), as duas ROMs mudam e os terrenos permanecem iguais.

Na raiz da revisão, use Python 3.11 ou superior, Pillow, unzip, compilador C e libmgba 0.10.5 com cabeçalhos. O mGBA roda sem limitador e com texto FAST. A montagem do par está no [guia lunar](../../../../mods/hoenn/gen1-4-lavender-lunar/README.md). São ensaios por trecho com posições preparadas. O ZIP de provas inclui as câmeras originais sem edição e os registros em JSON, com `base-243/` para o teste anterior de Water Path.

```bash
set -eu
p=Aqui/alerta-visual-234/ia1
out=$(mktemp -d)
(cd "$p/v13" && sha256sum -c SHA256SUMS)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
python3 -B "$p/v13/test_triagem.py" -v
python3 -B "$p/v13/triagem.py" roms "$out" --reproduzir
python3 -B "$p/v13/agua.py" roms "$out/campo.so" "$out" --reproduzir
python3 -B "$p/v13/margens.py" roms "$out/campo.so" "$out"
python3 -B "$p/v13/pedra.py" roms "$out/campo.so" "$out"
for ed in Normal Hard
do
    mkdir -p "$out/$ed"
    unzip -oq "$p/$ed.zip" 'antes/*.sav' 'antes/data.json' -d "$out/$ed"
    python3 -B "$p/atores.py" roms "$out/campo.so" "$out" "$ed" --v13
    python3 -B "$p/retorno.py" roms "$out/campo.so" "$out" "$ed" --v13
done
```

Para avaliar um futuro reparo, rode separadamente os dois comandos abaixo. **Ambos falham na v13 publicada.** O primeiro lista os pontos que exigem revisão e controla as sete pedras completas. O segundo rejeita a caminhada no mar. Se o novo desenho mudar a rota de aproximação, revisar o percurso em campo. Manter o registro da base.

```bash
python3 -B "$p/v13/triagem.py" roms "$out"
python3 -B "$p/v13/agua.py" roms "$out/campo.so" "$out"
```
