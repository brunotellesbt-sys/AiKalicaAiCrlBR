# Portos e divisas no detector de tiles

A revisão local da Ilha 5 deixava passar quatro casas de água que escureciam perto do barco. O desenho continuava igual, mas a Rota 69 usava outra paleta. A parte 2 do [#324](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/324) acrescenta a comparação entre câmeras e oito regras de triagem. A ferramenta lê as duas edições da Gen 1–4 sem gravar nas ROMs nem no projeto do editor.

**Antes à esquerda e depois à direita.** A mesma grade do #322 aparece nos dois lados. À esquerda, a ferramenta anterior revisa só a ilha. À direita, a nova versão destaca as quatro casas e mostra a troca da paleta 4 pela 6 na câmera 93.0. O quadrado branco é a seleção.

![Detector anterior e atual na costa da Ilha 5](detector.png)

[Original antes](originais/antes.png) · [Original depois](originais/depois.png) · [Baixar os 24 relatórios e o resumo em JSON](relatorios.zip) · [Guia do comando](../../../tools/porymap/README.md#conferir-um-porto-na-câmera-vizinha)

## O que os recortes mostram

Nos dez pares com defeito, a ferramenta marcou **68 ocorrências antes e zero depois**. A contagem soma casas sinalizadas por regra e por recorte. Um único defeito pode ocupar várias casas. Os dois controles ficaram sem alerta nas duas versões. O #317 entrou depois do #318 e o #321 entrou depois do #324. O #319 trata da apresentação das provas.

| Recorte e mapa | PR antes → depois | Regra | Casas antes → depois |
|---|---|---|---:|
| Loja de Pallet 37.0 | #314 → #315 | Controle de fachada | 0 → 0 |
| Limite oeste de Meadow 37.52 | #315 → #316 | Orla declarada | 3 → 0 |
| Canal 91.64 visto de 91.99 | #315 → #316 | Prolongamento de recife | 14 → 0 |
| Casa de barco 37.17 | #318 → #317 | Rodapé sobre grama | 1 → 0 |
| Ponte de Vermilion 37.5 | #317 → #320 | Encaixe interrompido | 2 → 0 |
| Barco 37.16 visto de 92.90 | #317 → #320 | Centro coberto por outra conexão | 1 → 0 |
| Porto 37.16 visto de 37.52 | #320 → #322 | Bloco ausente no banco vizinho | 25 → 0 |
| Pedra de Meadow 37.52 | #320 → #322 | Metade direita isolada | 2 → 0 |
| Passagem de Meadow 37.52 | #320 → #322 | Faixa livre de Surf | 5 → 0 |
| Ilha 5 vista de 93.0 via 92.90 | #322 → #323 | Paleta da água | 4 → 0 |
| Curva da Ilha 2 37.13 | #323 → #324 | Desembarque involuntário | 11 → 0 |
| Water Path 37.56 | #324 → #321 | Controle da trilha restaurada | 0 → 0 |

A faixa de Surf e o desembarque já faziam parte do detector. Os controles distinguem a loja de uma casa de barco e preservam o caminho de terra de Water Path. Os testes também cobrem água navegável sob a ponte, pedras completas com bases diferentes, bancos de outras regiões e paletas com pixels iguais.

## Como repetir

Na raiz de um checkout completo, use o par atual em `roms/` e escolha um ZIP que ainda não exista.

```sh
python3 tools/porymap/comparar_portos.py --saida revisao-portos.zip
python3 -m unittest discover -s tools/porymap -p test_padroes.py
python3 -m unittest discover -s tools/porymap -p test_divisas_tiles.py
```

O programa aplica em memória os BPS reversos das camadas arquivadas, valida Normal e Hard e confere a regra e as coordenadas exatas de cada alerta esperado. Extraia o ZIP e abra, por exemplo, `agua-322.html` e `agua-323.html` no navegador. Cada página funciona offline. O arquivo `resultados.json` registra os hashes de cada par, área, alertas, coordenadas e limites da análise.

## Onde a inspeção visual continua necessária

- A projeção considera conexões recíprocas, até uma quina e uma margem de sete colunas por cinco linhas. Ela não reproduz scripts, clones de objetos ou todos os filtros de borda. O teste de barcos só examina o centro dos dois modelos da Ilha 5.
- O teste de cor compara o mesmo desenho nos blocos de mar comum 0x12B e 0x1D9 dos bancos costeiros conhecidos. Uma animação em outra fase pode exigir conferência no jogo.
- O prolongamento de recife consulta a tabela do #316 em canais com borda uniforme de pedras. A marca fica na casa de água adjacente ao prolongamento externo. A orla fechada precisa ser indicada por quem edita. Uma abertura intencional marcada como limite pode gerar um falso positivo.
- Um relatório sem alerta só se aplica às regras e à área indicadas. Ao editar uma passagem, confira ida e volta no mGBA. Esta revisão usou as provas arquivadas e não abriu saves.

## Provas de jogo já arquivadas

As imagens abaixo documentam as correções originais. À esquerda aparece a versão anterior de cada mapa e à direita a correção daquele PR.

**Ilha 5, #323.** A faixa escura desaparece na entrada da Rota 69.

![Água ao lado do barco antes e depois do #323](../agua-ilha5/entrada.png)

[Originais](../agua-ilha5/originais/) · [Normal](../../../mods/hoenn/gen1-4-agua-ilha5/provas/Normal.zip) · [Hard](../../../mods/hoenn/gen1-4-agua-ilha5/provas/Hard.zip)

**Vermilion, #320.** O piso volta a encaixar nas casas (33, 31) e (34, 31).

![Ponte de Vermilion antes e depois do #320](../ilha5/ponte.png)

[Originais](../ilha5/originais/) · [Barco](../ilha5/barco.png) · [Normal](../../../mods/hoenn/gen1-4-ilha5/provas/Normal.zip) · [Hard](../../../mods/hoenn/gen1-4-ilha5/provas/Hard.zip)

**Porto da Ilha 5, #322.** O prédio aparece inteiro na câmera de Meadow.

![Porto antes e depois do #322](../porto-ilha5/porto.png)

[Originais](../porto-ilha5/originais/) · [Normal](../../../mods/hoenn/gen1-4-porto-ilha/provas/Normal.zip) · [Hard](../../../mods/hoenn/gen1-4-porto-ilha/provas/Hard.zip) · [Fachadas do #317](../acabamento-portos/paredes.png) · [Ilha 2 e Atlas da parte 1](../ilha2-atlas/README.md)
