# IA 3 · Lavender e as duas entradas marítimas

Nas [duas ROMs Gen 1–4](../../../../roms/README.md) desta revisão, saia do porto de Lavender em Surf. Siga para o norte, vire a leste e acompanhe os recifes até a areia. A primeira porta dá acesso a Moon-Dream, onde ficam Cresselia e Darkrai. Para encontrar Shaymin, vá à antiga entrada marítima perto de Five Island.

| Antes, no #243 | Travessia da Normal | Curva no Atlas ampliado |
| --- | --- | --- |
| ![Recife no limite norte](antes.png) | ![Oitavo pixel da travessia](travessia-up.png) | ![Posição na curva](curva-atlas-2x.png) |

[Atlas extraído das ROMs](../../../../mods/hoenn/gen1-4-lavender-lunar/mapa.png) · [Praia e montanha no mGBA](panorama.png) · [Saves, imagens e medições por edição](provas.zip)

**14/12/2026 · Repetição após o conflito com a main.** A Normal `efda855c` e a Hard `672aa61a` do #243 geraram a Normal `599fed98` e a Hard `c2e5536f`. Repetimos portas, percurso e Pokédex no mGBA 0.10.5 a partir desses arquivos. O pacote contém as novas imagens, registros e baterias. A verificação das 29 retomadas por edição lê também as baterias de [compatibilidade do #220](../lua/compatibilidade.zip). As capturas de campo antigas da IA 5 continuam identificadas pelo par de origem.

O teste cobre a praia e a volta até Lavender. Os casos 03–10 e 12 do [alerta #234](../../../alerta-visual-234/README.md) continuam com a revisão de costa. O caso 16 conserva a chamada da balsa do #243. Este percurso não testa todas as aparições do rival fora dos portos.

## O que foi observado

Os números a seguir são **por edição**. O ZIP preserva as provas de Normal e Hard em pastas distintas. As imagens acima são da Normal.

- **Surf e câmera.** Seis saves no #243, um por coluna, pararam no limite norte. Depois de Continue na v13, as seis colunas passaram nos dois sentidos. A coluna central inclui a saída do porto, 164 passos no mapa da praia, a volta de 46 passos a pé, o vestíbulo e o retorno ao porto. As extremidades bloquearam o movimento lateral. Conferimos 120 posições e oito fases de água na aproximação, na outra margem e na volta. O panorama reúne câmeras posicionadas para inspeção, separadas do percurso por controle.
- **Saves.** [Portas](portas.py) reabriu outras 29 baterias do #220, 12 da v12 e 17 da v13. SAVE pelo menu, nova inicialização e Continue preservaram a posição, o modo de movimento e os bytes de flags testados. A geometria ficou em 13. A saída de um save antigo do vestíbulo agora desemboca na praia. Em Cerulean, a escada original continua levando ao segundo andar.
- **Eventos.** Houve bloqueio com 23 insígnias e capturas com 24. As duas ordens de Cresselia e Darkrai voltaram à praia. Shaymin voltou à ilha antiga. Foram usados saves de ensaio, posições iniciais preparadas e Master Balls. As três capturas antigas também foram retomadas.
- **Habitat e AREA.** Houve duas batalhas por Surf no quadrado (99,35), com Finneon no início e Lumineon após esgotar o Repel do save da curva. O jogador fugiu e recuperou o controle na água. Para Finneon a posição inicial foi preparada. O ensaio independente da Pokédex usa a espécie vista. Conferimos os totais nativos de 493 espécies e navegamos todas as 131 marcas de cada peixe nos dois sentidos. Cresselia e Darkrai apontam para (99,32), Shaymin para (182,72). A margem leste foi conferida nos dois zooms com a marca apagada durante o piscar.

| Fundo da margem leste | Última marca de Lumineon na Hard | Sala de Shaymin |
| --- | --- | --- |
| ![Fundo da AREA](488-1x-fundo.png) | ![Marca 131](v13-457-zoom-131.png) | ![Sala da captura](492-sala.png) |

## Repetição

Siga a [montagem a partir do #243](../../../../mods/hoenn/gen1-4-lavender-lunar/README.md). Na raiz, defina `BASE` e `OUT` para as pastas de entrada e saída, `BRIDGE` para a biblioteca mGBA e `RUN` para uma pasta nova de resultados.

```bash
export PYTHONPATH="$PWD/tools/hoenn"
p=Aqui/provas-gen1-4/ia3/campanha-lunar
for ed in Normal Hard; do
  for etapa in portas surf dex; do
    python3 "$p/$etapa.py" "$ed" "$BASE/$ed.gba" "$OUT/$ed.gba" "$BRIDGE" "$RUN/$etapa"
  done
done
python3 "$p/arquivar.py" "$RUN/provas.zip" "$RUN/portas" "$RUN/surf" "$RUN/dex"
python3 -m unittest discover -s tools/hoenn -p test_lunar_campaign.py -v
```

O ZIP registrado tem SHA-256 `f683495f6c9fe2204b20d3db72a08b5cf2d3c656cf26129e7f89e27a0b05d21d`. Horário, sorteios e quadros de animação podem variar em nova execução. As provas cobrem o trecho de Lavender, as portas e os controles indicados. A revisão global dos mapas e o percurso integral da campanha continuam separados.
