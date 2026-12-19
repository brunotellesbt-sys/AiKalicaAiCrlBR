# Surf em mar aberto · Gen 1–4

Na Rota 104, ao lado do barco, a câmera repetia pedras por sete colunas. Agora o jogador vê uma fileira junto ao limite e o mar depois dela. O barco e a praia ficaram no lugar. As imagens mostram a mesma posição (2, 47) antes da atualização e após usar Continue.

| Antes | Depois |
|---|---|
| ![Sete colunas no oeste da Rota 104](provas/antes.png) | ![Uma fileira entre o jogador e o mar aberto](provas/depois.png) |

A atualização inclui [Lavender e Rota 12](../gen1-4-costa-lavender/README.md) do PR #298, sobre o [Atlas e canal norte de Petalburg Coast](../gen1-4-atlas-petalburg/README.md) do PR #296. Os dois arquivos atualizados estão em [roms](../../../roms/). Use o save do menu do jogo para trazer uma partida anterior.

| Edição | SHA-256 da base, início | SHA-256 atual, início | Leitura no mGBA | Percursos e saves |
|---|---|---|---|---|
| Normal | `2c428062` | `4328ef3b` | [437 mapas](provas/Normal.json) | [14 percursos](provas/Normal.zip) |
| Hard | `230042a4` | `e787bce8` | [437 mapas](provas/Hard.json) | [14 percursos](provas/Hard.zip) |

## O que mudou

A análise dos 2.029 mapas resultou em 11.503 alterações em 437 grades. A primeira etapa corrigiu 35 blocos do estaleiro de Lavender. A [grade desta etapa](grade.tsv) cobre os outros 11.468 blocos em 436 mapas. O [projeto do Porymap](../../../Porymap/Journey-Gen1-4.zip) e as duas ROMs contêm os dois lotes juntos.

- **5.008 blocos viraram água navegável.** Saíram as pontas e os bancos de pedras internos. As rochas grandes foram removidas em peças completas quando a água já permitia contorná-las.
- **6.495 blocos atrás do limite mostram água e continuam bloqueados.** Desse total, 35 ficam no estaleiro. A margem visível impede sair da rota. Nenhuma célula da extremidade de um mapa ganhou passagem.
- **A câmera respeita o contorno.** Além da grade real, o motor usa bordas repetidas e projeções do Atlas. [A rotina de desenho](borda.s) trata os dois casos e preserva as conexões reais, a vegetação da Rota 104 e o tratamento da Rota 114.
- **As passagens anteriores continuam abertas.** O canal norte de Petalburg Coast tem cinco casas de largura nos três mapas. Os bloqueios que separam águas desconectadas, as correntes, os pontos de mergulho e os acessos às praias foram preservados. A edição mantém os eventos, os barcos, o desenho do mapa-múndi e as tabelas de encontros.

O teste conta todas as janelas de 2×2 preenchidas por quatro pedrinhas iguais, inclusive as sobrepostas. Havia 6.828 no #296 e 6.793 após a correção do estaleiro no #298. A contagem final é zero nas duas edições.

## Compatibilidade e testes

Ao carregar uma partida, [mar.c](mar.c) verifica a janela de 15×14 blocos gravada no save, incluindo as faixas dos vizinhos. Só substitui um bloco quando o mapa, a posição e o valor anterior coincidem com a tabela. O código ocupa 536 bytes a partir de `0x477C00`. A tabela usa 39.908 bytes a partir de `0x50C400`, depois dos dois bancos ativos de treinadores. O salto em `0x4EF920` continua chamando a migração das praias.

[conferir.py](conferir.py) carrega cada mapa alterado na Normal e na Hard e compara cada posição editada com a memória do mGBA. Isso inclui áreas de cenário sem piso navegável. Os arquivos JSON registram a posição de leitura e a quantidade de blocos em cada mapa.

[provar.py](provar.py) prepara o ponto inicial de cada percurso e ativa Repel na bateria de teste. O jogo salva pelo menu na versão anterior, reinicia na nova, executa os passos pelos controles, salva e reinicia novamente. Os percursos incluem o barco, as Rotas 105 e 106, Kanto, as enseadas de ilhas, o canal de Celadon e três áreas de mergulho. Em Petalburg, o teste cruza as duas divisas nos dois sentidos e retorna à posição inicial em 50 passos. Os ZIPs guardam trajetos, capturas e baterias. Também repetimos na versão integrada as [11 travessias e três desembarques de Lavender](../../../Aqui/ia6-kanto/costa-lavender/campo.py). Confira os resultados da [Normal](provas/lavender-Normal.json) e da [Hard](provas/lavender-Hard.json). A [lista de revisão](../../../docs/AVISO-REVISAO-PORYMAP-SURF.md) mantém separadas as tarefas de acabamento das ilhas.

## Reprodução

Use Python 3 com Pillow, Porymap 6.3.1 e o compilador e os binutils `arm-none-eabi`. Na raiz do repositório, defina `ANTERIOR` com as ROMs do PR #296, `BASE` com as do PR #298 e `LIB` com a biblioteca de testes do mGBA usada pela campanha.

```bash
p=mods/hoenn/gen1-4-mar-aberto
d=$(mktemp -d)
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 "$p/recifes.py" "$BASE/Pokemon-Journey-Gen1-4-Normal.gba" "$d/grade.tsv"
cmp "$p/grade.tsv" "$d/grade.tsv"
python3 "$p/oficina.py" "$BASE" "$d/projeto"
python3 "$p/montar.py" "$BASE" "$d/projeto" "$d/saida"
for ed in Normal Hard; do
    python3 "$p/conferir.py" "$LIB" "$d/saida/roms" "$d/leitura" "$ed"
    python3 "$p/provar.py" "$LIB" "$BASE" "$d/saida/roms" "$d/provas" "$ed"
    python3 Aqui/ia6-kanto/costa-lavender/campo.py "$LIB" "$d/lavender/$ed" "$ed" "$ANTERIOR" "$d/saida/roms"
done
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_mar_aberto.py'
```

O [manifesto](manifest.json) registra os arquivos do editor e os hashes completos das ROMs e dos patches de ida e volta.
