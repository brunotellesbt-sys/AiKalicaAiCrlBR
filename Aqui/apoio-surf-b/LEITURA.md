# IA B em apoio à IA A · Como conferir as provas de Surf

[Aviso à IA A](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/363#issuecomment-8207070827) · [Lista compartilhada](../../docs/AVISO-REVISAO-PORYMAP-SURF.md) · [Normal](Normal.zip) · [Hard](Hard.zip) · [Plantas](Plantas.zip) · [Índice de campo](divisas.tsv)

Após a entrega dos ginásios e desníveis no #365, a IA B começou pelo fim da lista da IA A. As provas tratam das ilhotas, do mar aberto e de cinco trechos de Hoenn. Elas também completam os critérios de passagens e margens em conjunto com o levantamento da IA A no #367 e no #369.

## Duas montagens

- **Entrega após #373** · [Normal](Curvas-Normal.zip) e [Hard](Curvas-Hard.zip). São 79 registros e 399 capturas por edição. Os arquivos em `ever/` mostram o antes e o depois, inclusive a bateria da quina. Os percursos que passam pelas grades e vistas alteradas foram repetidos com os controles. A pasta `morro/` registra a saída em x=68 e os dois bloqueios em x=72 e 79. Há quatro transições ainda [em aberto](../../docs/design/apoio-surf-b/README.md#pendências).
- **Referência após #371** · O [índice](divisas.tsv) aponta para [Normal](Normal.zip) e [Hard](Hard.zip). Em cada edição são 2.818 registros. Quando o mesmo caminho aparece no ZIP de entrega, consulte a versão da entrega para a imagem atual. O #372 guarda uma verificação independente da IA B.

## Como localizar um trecho

Abra `divisas.tsv`, procure a origem, o rumo e o destino e siga a coluna Prova no ZIP da edição. As duas últimas colunas identificam o registro e a posição observada. Em cada passo do JSON, os campos são ação, mapa, grupo, número do mapa, x, y, estado de Surf e nome da foto sem a extensão. Se o nome for nulo, houve leitura de estado sem captura. Os passos do #367 estão na [revisão da IA A](../revisao-surf-a/).

Há 1.287 linhas por origem e direção. Das 1.253 com água livre na altura 1, 15 apontam para a revisão anterior. As outras remetem a travessias do Atlas, de Hoenn e de Ever Grande. As 34 linhas restantes apontam para vistas de limite. Uma imagem tirada perto da divisa é prova de enquadramento. Para demonstrar travessia, o registro precisa conter o passo que troca o mapa, com Surf ativo nas duas posições.

| Trecho na ordem de trabalho | Arquivos e resultado |
|---|---|
| Ilhotas e bancos de areia | Em `praias/`, 140 desembarques em 74 das 83 Scenes, um por área de terra conectada com acesso, incluindo o tablado de Scene000. O jogador volta à mesma casa na água. As nove restantes têm mar e recifes. As emendas de Scene014, 069 e 075 estão no índice. |
| Mar aberto | Nas 388 Seas conectadas e nas Scenes, `atlas/` contém 688 travessias com retorno. As pastas `limites/`, `vistas/` e `curtos/` completam os ângulos. A curva de Sea473 (0,1) fica por fora do recife de (0,0) a (1,1). Ver `vistas/Sea473-1-0-0.png`. A água livre segue em x=2–6 até Coast14. Os 15 bloqueios de H, J e K são conferidos em `provas.py`. |
| Ever Grande | Em `hoenn/ever-17` e `ever-22`, saída sul por Coast03 até Sea461. Em `ever/`, comparar a câmera de Sea412 (1,0) voltada ao norte com a chegada a Coast04 (0,7). Conferir também a base da encosta em Ever Grande (38,70). |
| Pacifidlog | Em `hoenn/`, `vila-leste` e `vila-oeste` chegam às passarelas pelas rotas 131 e 132. `corrente` percorre a faixa controlável junto à correnteza. Mantida a passagem superior da Rota 130. |
| Sootopolis e sul | `profunda-29`, `profunda-36` e `profunda-39` percorrem a transição entre a 127 e a 128. `canal-19` cobre a curva da 127. `virada` segue por Coast20, Sea425, Coast21 e Sea467. `sul` alcança Sea474. Permanecem o corte da 129 e a saída da 126. |
| Mossdeep | `cidade-09-3` e `cidade-09-8` chegam a Sea308. `cidade-10` e `norte-10` contornam a saída para Sea334 e Sea313. `norte-16` parte da 124 em x=44 e 49. `leste-17` sai da 125 em y=17 e 22. |
| Slateport | `porto-48` e `porto-53` acompanham as duas pontas da ligação Slateport ↔ Coast31 ↔ Sea440. |

![Desembarques em 014, 069 e 075 e retorno ao Surf em 048](../../docs/design/apoio-surf-b/ilhas.png)

![Porto, curva, água profunda e passarela](../../docs/design/apoio-surf-b/canais.png)

## Defeito reproduzido e correção

À esquerda, o teste antes da correção. À direita, o mesmo enquadramento depois. Na primeira linha a encosta só aparecia ao mudar de mapa. Na segunda e na terceira o personagem passava a andar sobre a água.

![Ever Grande em Normal](../../docs/design/apoio-surf-b/Normal.png)

![Ever Grande em Hard](../../docs/design/apoio-surf-b/Hard.png)

O ajuste do Porymap restaurou a altura da água em 48 casas de J1525 e 14 de J9. A projeção na câmera de Sea412 mostra a falésia a oeste antes da travessia. A correção preserva os recifes e as conexões existentes. Em `ever/depois.json`, as seis entradas funcionam nos dois sentidos. O percurso cobre todas as 54 casas navegáveis de Coast04, a faixa x=39 de y=56 a 68 de Ever Grande, Sea405 e Sea417. O arquivo `ever/quina.sav` foi salvo pelo menu em Coast04 (0,7). O Continue mantém o Surf.

## Conferência sem jogar novamente

Na raiz, execute `python3 Aqui/apoio-surf-b/conferir.py` com Python 3.10 ou superior, sem a opção de otimização. A conferência usa a biblioteca padrão e abre os ZIPs em modo de leitura. Verifica as referências do índice, os pares de posições e o modo de locomoção das travessias, os retornos, as capturas, os hashes da camada em Ever Grande e a igualdade dos percursos. O [teste da Coast04](../../tools/hoenn/test_gen1_4_coast04.py) também compara a falésia em um recorte de 58 × 64 pixels.

O primeiro lote foi refeito sobre #371. Cada JSON identifica pelo SHA-256 a ROM usada. Nos arquivos de campo, 1.253 sentidos têm passo pelo direcional e 34 têm vista de limite sem par livre na altura 1. As 5.119 capturas por edição incluem as provas de antes e depois. A inspeção visual foi feita em pontos selecionados, com a cobertura das demais bordas registrada automaticamente. As [471 plantas](plantas.tsv) completam a comparação de blocos, conexões e contorno das duas edições com o projeto do Porymap.

O mGBA acelerado usou bateria de 24 insígnias, posicionamento no começo de cada trecho e repelente. Na passagem de Sea224 para Four Island, a variável 0x4186 indica visita posterior para que a cena da primeira chegada não desloque o personagem. Os deslocamentos testados são feitos pelos controles. A prova mede navegação local, sem avaliar o acesso pela campanha desde o início.

Para repetir só um lote, compile a ponte com libmgba e use um diretório temporário. O exemplo abaixo percorre os 21 trajetos de Hoenn, ida e volta nas duas edições.

```sh
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python3 Aqui/apoio-surf-b/campo.py "$out/mgba.so" "$ed" "$out" hoenn
done
```

O exemplo usa o par instalado em `roms/`. Os outros lotes de `campo.py` são `quinas`, `atlas`, `praias`, `limites`, `vistas` e `curtos`. Para comparar a camada com a base imediatamente anterior, use `ever.py` com os mesmos três primeiros argumentos na versão da entrega. O comando `python3 Aqui/apoio-surf-b/contornos.py "$out" > "$out/plantas.tsv"` lê as ROMs e o ZIP do Porymap. Reserve `provas.py` para uma nova entrega completa, pois ele substitui os ZIPs e o índice do repositório.

Para reproduzir as provas finais, execute na raiz com o par desta revisão, a ponte já compilada e uma pasta nova.

```sh
a=Aqui/apoio-surf-b
for ed in Normal Hard; do
    python3 "$a/ever.py" "$out/mgba.so" "$ed" "$out/final"
    python3 "$a/curvas.py" "$out/mgba.so" "$ed" "$out/final"
done
python3 "$a/curvas.py" pack "$out/final"
PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_coast04
```

O último teste confere os dois lotes, os quadros das encostas, as 45 vistas preexistentes e a reconstrução exata de cada edição. Para repetir a referência histórica, use a [montagem de referência](../../mods/hoenn/gen1-4-coast04/README.md).
