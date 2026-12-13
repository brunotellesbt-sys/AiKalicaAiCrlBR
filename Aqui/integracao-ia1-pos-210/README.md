# IA 1 · Retomadas de campanha e piloto de Lavender

Na [campanha do #215](../../mods/hoenn/gen1-4-fachadas-tutor/README.md), quem sai da Moon-Dream Cave chega à ilha **92.36**. Só a cópia temporária do [piloto do #207](../provas-gen1-4/ia4/lavender/piloto/README.md) leva ao norte de Lavender. Este teste mantém os arquivos de distribuição e o Atlas intactos.

| Edição | Campanha | Piloto de teste | Percurso | Câmera |
| --- | --- | --- | --- | --- |
| Normal | `c12ace17` | `f3c1842d` | [Porto, grutas e retorno](provas/Normal/resultado.json) | [120 posições](provas/Normal/cameras.json) |
| Hard | `80b6999d` | `dea4c9ae` | [Porto, grutas e retorno](provas/Hard/resultado.json) | [120 posições](provas/Hard/cameras.json) |

O [Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49138105086) verificou as cinco edições. Os dois downloads públicos de 32 MiB coincidiram com os arquivos usados em **Jogar**, em **Baixar** e nos testes abaixo. A imagem do Atlas permaneceu igual à do #210. [Resultados por edição](provas/publicacao.json)

## 24 partidas novas na campanha do #215

[Normal](provas/aberturas-Normal.zip) · [Hard](provas/aberturas-Hard.zip) · [Reprodução](aberturas.py)

A IA 1 repetiu os [comandos do #206](../ia6-kanto/quatro-aberturas/README.md) com a memória vazia, sem editar posição, bolsa ou equipe. Cada pasta usa o número da casa. Os arquivos de 1 a 4 correspondem a Red, Leaf, Brendan e May.

| Pasta | Cidade | Inicial | Posição ao sair para a rua |
| --- | --- | --- | --- |
| 02 | Viridian | Bulbasaur | (25, 12) |
| 10 | One Island | Bulbasaur | (19, 10) |
| 18 | Oldale | Treecko | (5, 8) |

Em cada partida, o jogo gravou uma única Good Rod e o inicial no nível 5. Após reiniciar, o jogador falou outra vez com o pai, saiu de casa, entrou e voltou à rua. Os 100 bytes do inicial, a vara e o protagonista se mantiveram durante o percurso. Em One Island, segurar para baixo por 60 quadros bastou para sair após voltar pela fachada.

## Cinco partidas de referência por edição

[Baixar as dez partidas](provas/saves.zip) · [Resultados e SHA-256](provas/referencias.json) · [Reprodução no mGBA](referencias.py)

Faça uma cópia do seu `.sav` antes de testar. Use a pasta da edição correta e abra **Continue**. As três primeiras partidas cobrem a [proposta de referência](../ESBOCO-CAPTURAS-GEN1-4.md). As duas últimas vêm dos [retornos da Liga](../provas-ia2-gen1-4/crise-sootopolis/retorno/) do #211.

| Arquivo | O que foi conferido na campanha e no piloto |
| --- | --- |
| `Pallet.sav` | Após receber Squirtle, o personagem conversa três vezes com o pai. A quantidade de Good Rod vai de 0 para 1 e continua em 1, inclusive ao salvar e voltar. As duas edições partiram da mesma abertura da Normal e gravaram suas próprias cópias. |
| `Lua.sav` | Com 7 insígnias de Hoenn e 8 de cada uma das outras regiões, o jogador parte do saguão, chega a Cresselia e Darkrai em testes separados, lê a mensagem de bloqueio e volta. |
| `Darkrai-161.sav` | A partida do #161 conserva os 80 bytes do Darkrai na segunda posição do PC. A captura continua registrada e o ator não reaparece. Depois de sair, salvar e reabrir, o jogador fica em (20, 18) na ilha 92.36 ou em (34, 20) na costa provisória 99.1. |
| `A-atual.sav` | A partida com o título de Hoenn mantém as 24 insígnias, a equipe e os três itens da campanha. Cresselia inicia a batalha. |
| `B-atual.sav` | Outra partida guarda o título de Kanto com 24 insígnias. Os mesmos testes de persistência passaram. Darkrai inicia a batalha. |

As partidas da Liga foram abertas primeiro no #215 e salvas pelo menu. A equipe foi comparada pelos 600 bytes dos seis integrantes. Para testar as portas, o programa posicionou o jogador no vestíbulo e seguiu pelos controles. Esses casos verificam o acesso nas fases indicadas. Eles não determinam o requisito mínimo de cada sala.

## Encontros na cópia de teste

[Comparação das versões e batalhas](provas/encontros.json) · [22 saves exclusivos do piloto](provas/batalhas.zip) · [Código dos testes](encontros_lavender.py)

- Desde o #205, a campanha mudou 2.607 bytes e o piloto mudou 13.552 bytes em endereços distintos. Adicionar o piloto depois das correções produz as mesmas diferenças em ambas as edições. Seis dos bytes do piloto pertencem a AREA.
- Capturar Mewtwo em Genesis impediu outra captura em Cerulean. Começando em Cerulean, o ator de Genesis ficou ausente depois de **SAVE** e **Continue**.
- Cresselia, Darkrai e Shaymin voltaram após fuga e após nocaute. Cada tentativa passou por gravação e reinício. Depois da captura, a Pokédex e o indicador de cada sala ficaram marcados e o ator sumiu.
- O percurso passou pelo canal, pela volta de 46 passos na areia, pelas duas ordens das salas lunares e pela saída de Shaymin em 92.36. As seis travessias de divisa, as oito fases da água e as 920 casas de Cerulean foram conferidas por edição.

O piloto ainda usa a cena provisória 99.1. A IA 3 precisa registrar a costa no Atlas, conferir os dois níveis de zoom e repetir a travessia sem o ajuste provisório de câmera. Depois, a IA 5 pode repetir a auditoria completa de AREA. A IA 1 precisa repetir os testes na geometria definitiva antes de publicar a mudança de entrada.

## Escadas do #216 sobre a versão do #215

[Montagem separada](escadas.py) · [Hashes e trajetos por edição](provas/escadas.json) · [Código da IA 4 testado](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/fe1fb38c916c4fdab2225b6441823e36284bc0cd/Aqui/provas-gen1-4/ia4/vestibulos)

O BPS original do #216 já inclui as praias e exige o #210. Para testar a migração do #215, apliquei apenas a transformação dos vestíbulos. Na segunda montagem, parti do BPS do #216 e incorporei os 17 bytes do tutor e os 481 de Pallet. As imagens coincidem byte por byte. A mudança de 12.642 bytes preserva AREA e produz a Normal `7bba130e` e a Hard `301d165a`. Essa combinação é uma candidata para a próxima distribuição. Ela mantém as entradas da campanha e fica separada do piloto 99.1.

Em cada edição, gravei no #215 junto à escada dos 14 vestíbulos. A candidata abriu os saves, recuperou as 484 casas de cada sala, percorreu as 41 passagens internas e voltou ao exterior após gravar e reiniciar. A reentrada levou o personagem ao lado correto da escada. Os 15 destinos de gerações posteriores contam apenas como trajetos. O teste começa dentro dos vestíbulos. A aproximação por mergulho fica fora dessa medição.

As duas ordens das capturas de Cresselia e Darkrai devolveram o jogador à ilha 92.36. A saída de Shaymin o levou a Cerulean. AREA indicou (182, 72) para o par e (68, 14) para Shaymin. As três partidas antigas mantiveram as capturas. Os bloqueios também passaram nas três salas.

## Reprodução

Na raiz do projeto, `python3 Aqui/integracao-ia1-pos-210/conferir.py` verifica os arquivos, indicadores, itens, hashes e posições sem abrir o emulador.

A conferência do pacote inclui as 56 partidas arquivadas. O verificador recusou uma bateria adulterada, coordenadas AREA incorretas e uma saída trocada entre a campanha e o piloto.

Para repetir no mGBA, use o checkout completo com Python 3.11 ou superior sem otimização, Pillow, binutils ARM, compilador C e libmgba-dev. Aponte `BASE205` e `CAMPANHA` para os diretórios das versões #205 e #215, com os nomes originais. O teste usa avanço sem limite de quadros, texto FAST, posições preparadas e Master Balls em cópias descartáveis. No ensaio de nocaute, os atributos temporários de batalha permitem finalizar com o Surf do próprio Swampert. O relógio pode alterar os hashes das novas partidas e as cores das capturas.

```sh
set -eu
p=Aqui/integracao-ia1-pos-210
l=Aqui/provas-gen1-4/ia4/lavender/piloto
tmp=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/bridge.so"
python3 "$p/encontros_lavender.py" "$BASE205" "$CAMPANHA" "$tmp/bridge.so" "$tmp/provas"
python3 "$p/referencias.py" "$CAMPANHA" "$tmp/bridge.so" "$tmp/provas"
for ed in Normal Hard; do
    python3 "$p/aberturas.py" "$CAMPANHA" "$tmp/bridge.so" "$tmp/provas" "$ed"
    rom="$CAMPANHA/Pokemon-Journey-Gen1-4-$ed.gba"
    for test in teste cameras; do
        python3 "$l/$test.py" "$ed" "$rom" "$tmp/bridge.so" "$tmp/provas"
    done
done
python3 "$p/conferir.py" "$tmp/provas"
```

Para reproduzir também a combinação de teste com o #216, aponte `FONTE216` para um checkout completo que contenha a revisão indicada acima. Em `BASE210`, use os nomes originais do #210. Os BPS de saída exigem o #215 e a edição correspondente.

```sh
python3 "$p/escadas.py" "$BASE210" "$CAMPANHA" "$tmp/escadas" --source216 "$FONTE216"
mkdir "$tmp/antes"
for ed in Normal Hard; do
    ln -s "$(realpath "$CAMPANHA/Pokemon-Journey-Gen1-4-$ed.gba")" "$tmp/antes/$ed.gba"
    for test in rotas campanha; do
        python3 "$FONTE216/Aqui/provas-gen1-4/ia4/vestibulos/$test.py" "$ed" "$tmp/antes" \
            "$tmp/escadas" "$tmp/bridge.so" "$tmp/viagens"
    done
done
```
