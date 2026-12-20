# Gen 1–4 · Portos e encostas de Sevii

**[Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Mapa-múndi](atlas.png) · [Grade do Porymap](grade.tsv)**

Para atualizar uma partida, salve pelo menu do jogo e use **Continue**. Se o personagem estava preso a oeste da Ilha 4 ou abaixo das rochas de Water Path, ele reaparece em Surf do lado livre. A saída da Ilha 4 para a Rota 66 continua entre os barcos.

| Local | Correção |
|---|---|
| Ilha 1 · J632, J639 e J640 | A pedra de Kindle Road em (1,139) também aparece na vista do porto em (33,−1). As duas conexões de câmera têm deslocamentos de +32 e −32. A linha de recife separa as áreas. A encosta junto ao telhado e a ponta que avançava no mar em Treasure Beach (33,40) foram corrigidas. |
| Ilha 2 · J633 | A placa em (8,3) identifica a foto. A montanha acima do cais agora tem uma face contínua. O contorno termina junto à placa sem uma faixa marrom sobre o mar. |
| Ilha 4 · J635 | Uma pedra em (1,5) fecha a fresta junto à encosta. Outra em (34,39) torna visível o fim da barreira sul. As seis casas de x=9 a 14 permanecem livres. |
| Ilha 6 · J638 | As pedras soltas nos dois lados do cais deram lugar à fileira contínua da borda sul, logo abaixo da madeira. |
| Ilha 6 · J654 | Em Water Path, a barreira liga a encosta às duas rochas e ao limite leste em y=89. Os dois blocos de cada rocha continuam inteiros em cada fileira. |
| Icefall Cave | Só o ramal vertical acima da caverna saiu do Atlas. Em 1× são três pixels em x=160, y=63 a 65. Em 2× são onze pixels, preservando a ponta da caverna. A linha horizontal ao norte permanece. |

## Reprodução

A base é o [PR 312](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/312). O [manifesto](manifest.json) identifica o par de entrada, as ROMs geradas e os BPS reversíveis. O arquivo de grade contém mapa, coluna, linha, bloco anterior e bloco novo. O Porymap 6.3.1 releu 30 alterações em seis grades. O ZIP foi exportado das duas ROMs e comparado ao projeto editado.

Com as duas ROMs de entrada e SHA256SUMS em BASE, uma pasta de saída nova e a biblioteca do mGBA em LIB, execute na raiz do projeto.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
M=mods/hoenn/gen1-4-ilha1
python3 "$M/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
  python3 "$M/provar.py" "$LIB" "$BASE" "$OUT/roms" "$OUT/provas" "$ed"
done
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_ilha1.py
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```

Os dois arquivos de prova incluem capturas dos pontos alterados, saves e o registro de movimentos em `campo.json`. O teste prepara a posição inicial, usa Repel e suprime a cena de chegada da Ilha 4 na sessão de teste. A travessia, as tentativas de passar pelas pedras e o retorno usam os controles do jogo.
