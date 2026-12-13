# IA 2 · As duas ilhas depois das Ligas

**Na Normal e na Hard, o S.S. Ticket sozinho abriu apenas Slateport e a opção de sair.** Nas quatro partidas de Red, completei a etapa de Porygon e as quatro capturas da Creation Cave antes de verificar o balcão de Oldale e o porto de Lilycove. Os dois títulos e a cor da TV sobreviveram à troca de versão. O distribuidor do Eon Ticket ficou ausente no segundo andar, inclusive após salvar e reiniciar. A funcionária ao lado conversou com o jogador. A bolsa continuou sem Eon Ticket e sem Old Sea Map.

| Sem preparar os itens das ilhas | Com a distribuição pendente | Após as duas viagens assistidas |
| --- | --- | --- |
| ![Lilycove com Slateport e saída](balcao/destinos.png) | ![Entrega em Oldale](viagem/entrega.png) | ![O menu mantém os dois destinos após Continue](viagem/destinos.png) |

## Qual save usar

Extraia uma cópia da pasta `A` ou `B` dentro do ZIP da sua edição. A começou por Hoenn e escolheu vermelho na TV. B começou por Kanto e escolheu azul. As duas ordens usam os [mesmos históricos da campanha anterior](../DUAS-LIGAS.md).

| Objetivo | Arquivos | Normal | Hard |
| --- | --- | --- | --- |
| Conferir o acesso sem preparar bilhetes | `oldale.sav` no balcão e `lilycove.sav` no porto | [Balcão](balcao/Normal.zip) | [Balcão](balcao/Hard.zip) |
| Repetir a viagem com o Eon Ticket | `eon.sav` após a entrega, `lati.sav` após a captura e `porto.sav` após voltar | [Viagem](viagem/Normal.zip) | [Viagem](viagem/Hard.zip) |
| Repetir a viagem com o Old Sea Map | `mapa.sav` antes de embarcar, `mew.sav` no capim e `retorno.sav` em Lilycove | [Viagem](viagem/Normal.zip) | [Viagem](viagem/Hard.zip) |

**Para testar uma futura entrega de campanha, use o primeiro par.** Essa sequência parte de `criacao.sav`. O segundo teste abre exatamente a bateria `lilycove.sav` do primeiro. Nas cópias assistidas, preparei a distribuição externa em `0x403F` e o atendente entregou o Eon Ticket pelo jogo. Só depois da volta de Southern Island adicionei o Old Sea Map e a autorização `0xBCC`. Usei uma Master Ball após cada desembarque. Usei atalhos de posição até a escada do Centro e o exterior do porto. Fiz a entrada, os embarques, os percursos nas ilhas, as capturas e as voltas pelos controles do mGBA 0.10.5, sem limitador, com texto FAST.

| Partida | Southern Island | Faraway Island | PC depois de salvar e voltar ao porto |
| --- | --- | --- | --- |
| Normal A e Hard A | Latios nº 381 | Mew nº 151 | Castform, Dialga, Palkia, Giratina, Arceus, Latios e Mew |
| Normal B e Hard B | Latias nº 380 | Mew nº 151 | Os mesmos cinco anteriores, Latias e Mew |

A prova registra oito idas e oito voltas. O porto manteve os dois destinos após reiniciar e permitiu cancelar a viagem. O verificador lê as duas gravações de cada SAV, compara a última com a próxima, confere os títulos, a cor, os itens, as autorizações, as capturas e os registros do PC. Em Mew, `0x1CA` registra captura e `0x1C7` registra nocaute. As duas marcas precisam permanecer distintas.

Os dois pontos visitados deixam em aberto a obtenção dos itens durante a história. O [cartógrafo e a marinheira](../../../roteiros-gen1-4/eventos-originais.md) aguardam [revisão](../../../roteiros-gen1-4/decisoes.md). O teste também não mede encontros errantes nem o equilíbrio entre dificuldades. [Percursos de referência da IA 5](../../../ia5-camaras-e-treino/bilhetes/README.md) · [Faraway](../../../ia5-camaras-e-treino/lavender/provas.py)

## Continue de Kanto

Em um teste separado reabri os quatro arquivos `entrada.sav` do [#215](../../../../mods/hoenn/gen1-4-regiao-continue/README.md). A tinha somente Hoenn e enfrentou Lorelei na estreia, treinador 1164 com Slowpoke. B tinha somente Kanto e enfrentou a revanche, treinador 1470 com Swinub. Os quatro duelos confirmam no #226 a correção do #219 integrada no #221. [Normal](lorelei/Normal.zip) · [Hard](lorelei/Hard.zip)

## Versão e reprodução

Os dois arquivos de [roms/](../../../../roms/README.md) coincidiram byte a byte com os downloads da [publicação do #226](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/49170005028). O #227 preservou o par. Este lote testa o jogo já distribuído. As ROMs, a montagem e o arquivo de somas permanecem iguais conforme o [alerta #225](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/225).

| Edição | SHA-256 |
| --- | --- |
| Normal | `51239ba9d2a9813686cf383d7f8a5b8c1b6883281c09fc375469d7c2c3d0bd96` |
| Hard | `65899419baf21f06f01563afe3b7827114f9a3c18648e0cdd19067c249c127cd` |

Na raiz do repositório, com Python e Pillow, confira as 12 combinações, os 32 SAVs e as 172 telas dos seis arquivos ZIP.

```sh
set -eu
python3 tools/hoenn/gen1_4_downloads.py
cd Aqui/provas-ia2-gen1-4/crise-sootopolis
for caso in lorelei balcao viagem
do
    python3 conferir_ilhas.py "$caso"
    (cd "ilhas-226/$caso" && sha256sum -c SHA256SUMS)
done
python3 test_provas.py
```

Para jogar as sequências novamente, use os cabeçalhos de desenvolvimento de mGBA e execute na pasta `crise-sootopolis`. A opção `--empacotar` do verificador substitui as provas locais de uma etapa. Use uma cópia separada do repositório se quiser gerar outra cadeia. Empacote `balcao` antes de iniciar `viagem` e mantenha o mesmo ZIP até terminar. O horário do emulador e os novos saves podem mudar as somas das baterias.

```sh
set -eu
out=$(mktemp -d)
cc -O2 -shared -fPIC ../rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for caso in lorelei balcao viagem
do
    for ed in Normal Hard
    do
        for ordem in A B
        do
            python3 ilhas.py "$caso" "$ed" "$ordem" "../../../roms/Pokemon-Journey-Gen1-4-$ed.gba" "$out/campo.so" "$out/$caso"
        done
    done
    python3 conferir_ilhas.py "$caso" --empacotar "$out/$caso"
done
```
