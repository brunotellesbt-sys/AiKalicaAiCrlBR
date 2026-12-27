# Retorno na Rota 90 e batalha de Rodney

IA 5 · Gen 1–4 Normal `2c7c4f98` e Hard `d78df0ee` · Base do #350, `gen1-4-recifes-sul`.

[Antes e depois](../../../docs/design/retorno-mirage/README.md) · [42 edições de células no Porymap](grade.tsv) · [SHA-256 dos arquivos](manifest.json) · [Provas Normal](provas/Normal.zip) · [Provas Hard](provas/Hard.zip)

> **Atualização da Rota 90** · A descrição abaixo documenta a versão histórica desta camada. Na [campanha atual](../../../docs/design/rota90/README.md), a única saída para oeste leva à 91. A passagem superior para a 129 foi fechada.

## Como voltar do braço das cavernas

Na Rota 90, a saída oeste superior leva à Rota 129. A saída oeste inferior leva às cavernas. Ambas permitem cruzar nos dois sentidos, cada uma com seis faixas livres. O recife horizontal entre as saídas ajuda a distinguir os caminhos.

Na base, o jogo aceitava a entrada a partir de 94.52 e colocava o jogador em (0,16) de 94.25. Ao tentar voltar, a borda da 129 ocupava o mesmo espaço e mostrava uma pedra. O corredor de uma coluna ainda usava o banco gráfico de Kanto entre dois mapas de Hoenn.

| Trecho | Ajuste |
| --- | --- |
| 0.44 · J45 | A conexão leste da Rota 129 usa deslocamento +24, com retorno −24. As linhas 31–36 levam a 7–12 na Rota 90. Fechamos a borda antiga e alinhamos o recife sul. |
| 94.25 · J1546 | A grade cresceu de 8×21 para 8×23. A linha 15 separa as duas passagens. As linhas 16–21 ficam livres e a linha 22 fecha o sul. A câmera e o mapa mundial usam a nova altura. |
| 94.52 · J1573 | O corredor usa o mesmo banco de Hoenn que a Rota 90. As linhas 1–6 ligam a passagem inferior às linhas 11–16 de 94.27. Os extremos terminam em pedrinhas. |

A grade nova ocupa 368 bytes em `0x122BE00`, antes da área gráfica dos ginásios. O tamanho de cada ROM continua em 32 MiB. O projeto do Porymap mantém 2.127 mapas, 1.751 layouts e 10.672 eventos.

## Batalha da Rota 130

Rodney enviava Magikarp e o texto virava uma sequência de caracteres repetidos antes do primeiro comando. A tabela de falas opcionais unificada em `gen1-4-ilhotas-surf` ficava em `0x122B200`. Parte do espaço passou a guardar os gráficos de oito ginásios em `0x122C000–0x125BFFF`. Nas duas edições, a batalha lia `0x00001000` como endereço de texto em `gBattleStruct + 0x334`.

A correção mantém a semântica das tabelas originalmente vazias. `ShouldDoTrainerSlide` retorna falso e `SetTrainerSlideMessage` grava um ponteiro nulo. Isso vale para todos os treinadores que usam essas rotinas. As falas normais, as equipes, o nivelamento e os gráficos dos ginásios foram preservados. Para adicionar falas opcionais durante batalhas no futuro, será preciso reservar uma tabela separada e reativar os dois leitores.

## Verificação

O roteiro de mGBA usa a bateria de teste do repositório, posicionamento inicial por memória, texto rápido e repelente. Em cada edição, reproduziu o bloqueio da base e fez 63 movimentos ou tentativas registrados na versão corrigida. Cruzou todas as faixas nos dois sentidos, testou o limite sul, salvou pelo menu, usou Continue e voltou a cruzar a saída inferior.

O roteiro prepara Mudkip no nível 9 e limpa a marca de vitória sobre Rodney. O jogador surfa até o campo de visão do nadador. O encontro, a escolha de Water Gun, a vitória e o primeiro passo de Surf após o combate usam os controles do jogo. O nível de Magikarp varia com o sorteio. A captura compara o mesmo momento após a abordagem nas duas versões. Uma chamada direta ao script do treinador pulava a preparação da volta ao mar, por isso as provas usam a abordagem no mapa.

Os arquivos de cada edição contêm os PNG originais e o percurso em `run.json`. Esta verificação cobre o travamento da foto e as conexões da curva. Não é um teste prolongado de toda a campanha.

## Reproduzir a partir da raiz

Defina `BASE350` como a pasta com as ROMs e o SHA256SUMS do #350. A montagem usa Porymap e o teste requer Pillow e os cabeçalhos do mGBA.

```sh
m=mods/hoenn/gen1-4-retorno-mirage
tmp=$(mktemp -d)
python3 "$m/montar.py" "$BASE350" "$tmp/final"
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_retorno_mirage.py
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 "$m/provar.py" "$tmp/mgba.so" "$BASE350" "$tmp/provas" "$ed" antes
    python3 "$m/provar.py" "$tmp/mgba.so" "$tmp/final/roms" "$tmp/provas" "$ed" depois
done
```
