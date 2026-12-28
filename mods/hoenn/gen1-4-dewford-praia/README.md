# Orla de Dewford

Gen 1–4 Normal `e958f883` e Hard `26425e7e`. Aplicar após o #357. [Antes e depois](../../../docs/design/dewford-praia/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

## Terreno e perspectiva

O Porymap 6.3.1 registrou [150 células](grade.tsv) nos layouts J12, J22, J23 e J895. As quatro câmeras usam o mesmo banco secundário. A espuma usa a paleta da praia de Dewford. A borda da pedra utiliza variantes locais para manter a forma da rocha nas outras rotas.

Na Rota 107, a água de ambos os lados da ponte tem altura 1 e comportamento `0x15`. A areia fica no nível 3. Os degraus continuam no nível 4 e o trecho suspenso mantém os dois níveis de circulação. O tabuleiro continua transitável a pé, e quem usa Surf pode cruzar o canal por baixo.

Na Rota 107, a primeira pedra ocupa as duas metades vizinhas de (8, 18) e (9, 18). Isso preserva a espuma sobre o mar e fecha a passagem pela curva. As duas câmeras prolongam apenas o mar e a praia arborizada depois da última linha do mapa. O tile (4, 15) e a base do poste direito usam areia sob a espuma da margem.

A fileira norte e as copas da floresta têm colisão. Na 106, a linha de trás do telhado segue pelos três blocos da torre em y=15, x=77–79. A fachada permanece sólida. Na barraca, o toldo encobre quem passa atrás dele e os dois pés dos postes ficam atrás de quem passa pela frente.

## Câmera e saves

A rotina de objetos da câmera de Dewford aceita os dois vendedores originais da Rota 107, IDs locais 8 e 9. Ela mantém os filtros de visibilidade, distância e identidade do jogo. Os eventos, os scripts e os estoques continuam na 107.

O Continue preserva a sequência do #357 e renova a janela dos quatro mapas. A tabela de retorno só reposiciona quem ficou sobre um bloco que perdeu o piso. O centro da janela salva distingue a antiga caminhada da navegação atual. Um save de Surf em (2, 6) continua em (2, 6). Um save antigo a pé nessa mesma casa volta à areia em (2, 5).

Se o jogador salvou em Surf sobre a nova pedra em (8, 18), o Continue o posiciona na água logo acima, em (8, 17). A bateria de teste está em `recife.sav` nas provas das duas edições.

## Reprodução

Prepare uma pasta com as duas ROMs do #357, o SHA256SUMS e Journey-Gen1-4.zip daquela versão. Use uma pasta de saída nova. A montagem exige Porymap 6.3.1 e GNU Arm Embedded Binutils.

```sh
mod=mods/hoenn/gen1-4-dewford-praia
python3 "$mod/montar.py" "$BASE" "$SAIDA"
python3 "$mod/provar.py" "$LIB_MGBA" "$BASE" "$SAIDA/roms" "$PROVAS" Normal
python3 "$mod/provar.py" "$LIB_MGBA" "$BASE" "$SAIDA/roms" "$PROVAS" Hard
python3 tools/hoenn/test_gen1_4_dewford_praia.py
python3 tools/porymap/migrar.py conferir
```

LIB_MGBA aponta para a biblioteca compilada de tools/rom_hacks/mgba_bridge.c. O roteiro prepara a posição inicial de cada trecho com warp e registra a Good Rod no atalho da bateria de teste. Os passos, Surf, lançamento da linha e salvamento usam os controles do jogo. As capturas e os saves ficam nos dois ZIPs.
