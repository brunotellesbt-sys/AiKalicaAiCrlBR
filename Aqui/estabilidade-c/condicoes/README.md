# IA C · Condições de evolução no mGBA

> Registro histórico. A partir do [#398](../../familias-a-385/README.md), Eevee usa Shiny Stone para Sylveon, Dawn Stone para Espeon e Dusk Stone para Umbreon. As provas desta página preservam os resultados das versões em que foram gravadas.

[Guia do jogador e galeria](../../../docs/design/condicoes-385/README.md) · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385#issuecomment-8254022293) · [Lote anterior](../evolucoes/README.md)

As provas de Feebas com 169 e 170 de beleza registram a versão histórica do #394. Na [versão do #396](../../evolucoes-a-385/README.md), só a subida para o nível 30 ou superior com Prism Scale equipada produz Milotic.

Base `cdd7ab09` (#393). A camada de ROM continua sendo `gen1-4-duplas-galactic`. Os arquivos do jogo e as provas do #389 foram preservados.

| Edição | SHA-256 da ROM | SHA-256 das provas |
|---|---|---|
| [Normal](Normal.zip) | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` | `e1accf8eacec93bfcefc23abcd147089509fdb0e73fdf4419bf27becd3fa279d` |
| [Hard](Hard.zip) | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` | `d1ea3fd06b80c6824825dfe2e88b6398357a6273ff8e2961391841545a4b7170` |

## O que foi conferido por edição

Foram 73 casos independentes com 30 espécies de origem. Houve 69 subidas com Rare Candy e quatro tentativas de uso direto de Dawn Stone. Em 38 casos, a animação apareceu e a espécie mudou. Nos outros 35 a espécie foi mantida, conforme esperado.

| Grupo | Casos | Conferência |
|---|---:|---|
| Golpes | 14 | Sete espécies com o golpe exigido e com apenas Tackle. |
| Feebas | 2 | Beleza 169 e 170 sem Prism Scale. |
| Wurmple | 4 | Valores 0, 4, 5 e 9 do cálculo de personalidade. |
| Tyrogue | 3 | Ataque maior, igual ou menor que a Defesa no nível 20. |
| Burmy e Combee | 4 | Macho e fêmea na subida de nível. |
| Kirlia e Snorunt | 4 | A Dawn Stone ficou na mochila nos dois casos incompatíveis. |
| Amizade sem horário | 20 | Nove espécies com amizade inicial 100 e 160, mais Pichu de 155 para 159 e de 156 para 160. |
| Amizade com horário | 13 | Eevee, Budew, Riolu e Chingling às 12h e às 23h, incluindo amizade baixa no período de evolução. |
| Item com horário | 9 | Happiny, Gligar e Sneasel com item nos dois períodos e sem item no período de evolução. O item equipado só desapareceu na evolução. |

**Wurmple.** Nas duas ROMs, o cálculo é `(PID >> 16) % 10`. Na tabela de Silcoon, a condição 8 compara se o valor é maior que 4. Na de Cascoon, a condição 10 compara se é menor que 5. Os quatro registros confirmam Cascoon para 0 e 4, Silcoon para 5 e 9. O roteiro escolhe indivíduos pela personalidade antes da subida, sem alterar o resultado da evolução.

## Como ler as provas

Cada pasta do ZIP contém `antes.png`, `depois.png`, `final.sav` e `resultado.json`. Os PNGs de 240 × 160 mostram a equipe antes do item e após Continue. Os campos `preparo` e `subida` registram amizade, beleza, período, Ataque e Defesa antes e logo após a confirmação. As capturas da equipe não mostram esses valores. O registro contém também os botões, o estado da mochila e os identificadores da ROM e dos saves.

O [roteiro](jogar_condicoes.py) usa uma cópia independente de `prisao/dezoito.sav` do [primeiro lote](../README.md) por caso. Prepara a equipe, a mochila e, quando necessário, o relógio, os golpes e os valores iniciais em RAM. Seleciona indivíduos gerados pelo jogo para satisfazer sexo, personalidade ou atributos. A partir daí, usa os botões para abrir os menus, aplicar o item, salvar, reiniciar o núcleo e escolher Continue. As baterias são material de teste.

A [regressão](../../../tools/hoenn/test_gen1_4_condicoes_385.py) verifica as tabelas das ROMs atuais e confere os registros e os dois slots do SAVE com a camada das provas. Também rejeita cópias de registros com horário, amizade, beleza, golpe ou consumo da pedra inconsistentes.

O lote cobre as [condições selecionadas](../../../tools/hoenn/condicoes_385.py). Ficam fora a obtenção natural das equipes e dos itens, subidas por experiência em combate, evolução por localização e o uso direto de outras pedras. Os casos não representam uma campanha contínua.

## Reprodução

Na raiz, execute `python3 -BS tools/hoenn/test_gen1_4_condicoes_385.py` para conferir as provas sem emulador. Para refazer os casos, use mGBA, Pillow, as duas ROMs dos hashes acima em `roms/` e uma pasta de saída nova. A opção `--roms` aceita outra pasta. Para repetir um caso específico, acrescente, por exemplo, `--caso pichu-160`.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/mgba.so
for ed in Normal Hard; do
  python3 Aqui/estabilidade-c/condicoes/jogar_condicoes.py "$ed" /tmp/mgba.so provas
done
python3 tools/antes_depois.py feebas-170.png --par provas/Normal/feebas-170/antes.png provas/Normal/feebas-170/depois.png
```
