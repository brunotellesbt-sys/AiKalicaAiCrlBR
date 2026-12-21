# Casas abertas e revanche em casa · Gen 1–4

[Aviso L1 e L2](../../../AVISO-MORADIAS-L1-L2.txt) · [Antes e depois](../../../docs/design/moradias/README.md)

Em Celadon, entre na casa imediatamente à direita do ginásio. A irmã de Erika já mora lá. Depois de vencer Erika no ginásio, saia e visite a família. Fale com Erika para aceitar ou recusar uma revanche. É possível pedir outra depois. A revanche usa a equipe do líder da edição em uso e mantém a insígnia e os prêmios da primeira vitória.

[Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) · [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) · [Projeto Porymap](../../../Porymap/Journey-Gen1-4.zip) · [Hashes](manifest.json)

Ao atualizar, carregue o save do jogo pelo **Continue**. Estados rápidos podem restaurar a grade e os atores da ROM antiga. Se salvou dentro de uma casa ou de um ginásio antes da atualização, saia e entre novamente para carregar o elenco atual.

## Onde estão os líderes

O endereço considera a passagem desde a entrada do ginásio até uma residência. Lojas, centros, clubes e abrigo de resgate mantêm suas funções. Em Celadon houve empate a sete passos entre duas portas. A escolha foi a da direita, como na foto. Em Cinnabar, que só tinha instalações especiais, uma casa nova ocupa o retângulo livre ao lado do ginásio. Em Sootopolis o caminho inclui Surf. Para Oak a referência é a entrada do laboratório.

As coordenadas são as da porta no Porymap, começando em zero. [Endereços, IDs dos líderes e condições de vitória](enderecos.json).

| Cidade | Líder | Porta (x, y) |
|---|---|---|
| Rustboro | Roxanne | 33, 19 |
| Dewford | Brawly | 17, 14 |
| Mauville | Wattson | 32, 14 |
| Lavaridge | Flannery | 16, 15 |
| Petalburg | Norman | 7, 5 |
| Fortree | Winona | 25, 3 |
| Mossdeep | Tate and Liza | 28, 9 |
| Sootopolis | Juan | 43, 41 |
| Pewter | Brock | 33, 11 |
| Cerulean | Misty | 32, 28 |
| Vermilion | Lt. Surge | 19, 17 |
| Celadon | Erika | 17, 29 |
| Fuchsia | Koga | 14, 31 |
| Saffron | Sabrina | 51, 11 |
| Cinnabar | Blaine | 14, 4 |
| Viridian | Blue | 25, 11 |
| Lavender | Morty | 10, 16 |
| Lilycove | Whitney | 55, 15 |
| Ever Grande | [Steven, 4º andar](../gen1-4-cobertura/README.md) | 14, 48 |
| Fallarbor | Bugsy | 6, 17 |
| Slateport | Candice | 5, 19 |
| Six Island | Clair | 16, 17 |
| Three Island | Karen | 13, 19 |
| Pallet | Oak | 15, 7 |

## Edificações

A revisão das 34 cidades e vilas identificou fachadas para editar em nove grades. As 47 entradas novas levam a 81 pisos com 100 novas conversas entre moradores e familiares. Cada residência usa a arte do bairro e uma planta mobiliada do jogo. Os andares têm eventos próprios mesmo quando compartilham a mesma planta. Os 24 desafios correspondem a 25 líderes, com Tate e Liza juntos.

| Grade | Portas | Alteração |
|---|---:|---|
| J2 · Slateport | 1 | A segunda casa perto do mercado ganhou entrada. |
| J3 · Mauville | 1 | A casa da ponta recuou um quadrado, liberando a passagem junto à árvore. |
| J4 · Rustboro | 1 | O edifício cinza ganhou dois andares acessíveis. |
| J8 · Sootopolis | 5 | Três fachadas abertas no lugar e duas realocadas para o gramado a sudeste. |
| J484 · Cerulean | 1 | A casa ao lado do mercado agora recebe a família de Misty. |
| J486 · Vermilion | 2 | Duas casas na faixa norte junto ao Centro. |
| J487 · Celadon | 14 | As duas torres têm quatro pisos. O prédio encoberto ficou em (14,36) e a casa azul cercada, em (8,35). O prédio à frente manteve os três pisos. |
| J489 · Cinnabar | 1 | A casa de Blaine fica em (14,4). |
| J609 · Saffron | 21 | Quatro fachadas de três pisos com passagem atrás da grade. Seis casas recuaram do limite sul, preservando as copas. |

Em Sootopolis, dez fachadas estavam em terraços isolados ou com a saída contra a falésia. As duas casas de teto plano de (5,21) e (57,20) foram para (43,41) e (47,44). A procura de outros lotes descartou a água, os eventos, os patamares sem acesso e os espaços que cortavam o caminho de uma porta existente. Oito fachadas decorativas voltaram a ser terreno em (52,4), (55,5), (3,9), (53,12), (54,19), (1,20), (2,27) e (54,37). Os segmentos da encosta antes ocultos pelos telhados foram completados dentro da antiga área das casas. Nenhuma entrada antiga foi excluída.

## Complemento da L2

A [L2](../../../Aqui/l2-moradias/README.md) conferiu as outras 25 localidades no Porymap e concluiu as 22 revanches individuais nas duas edições. O relatório da L1 abaixo descreve a base do #326. O último bloco da reserva, 0x154B000–0x154BFFF, passou a abrigar a retomada das [passagens](../gen1-4-telhados/README.md).

## Conferência em mGBA da L1

[Normal](provas/Normal) · [Hard](provas/Hard) · [Montagem](montar.py) · [Percursos](provar.py) · [Teste de regressão](../../../tools/hoenn/test_gen1_4_moradias.py)

Cada ZIP de prova contém fotos e um resultado em JSON ligado ao SHA-256 da ROM. As posições iniciais e os estados da história são preparados em cópias de teste. Para 22 dos 24 desafios, o teste alterna a condição de vitória e recusa a revanche. As lutas completas cobrem Erika e a dupla Tate e Liza. O emulador executa os comandos de entrada, saída, conversa e batalha. A prova de Erika começa no ginásio sem insígnias e fortalece a equipe de teste para acelerar as lutas. Não há alteração de atributos ou atalhos de progressão nos downloads.

| Arquivo por edição | Cobertura |
|---|---|
| portas.zip | 47 entradas e 47 saídas com retorno à coordenada de origem. |
| escadas.zip | 34 subidas e 34 descidas, inclusive as escadas laterais. |
| moradores.zip | 76 conversas com moradores e 24 com familiares. |
| lideres.zip | Presença em casa e no ginásio antes e depois da vitória para os 24 desafios, mais a recusa de cada convite. |
| erika.zip | Vitória no ginásio, visita à família, save pelo menu, Continue, vitória na revanche e novo convite. |
| gemeos.zip | Revanche em dupla, retorno à sala e novo convite. |
| retomada.zip | Seis saves gravados na base anterior, cinco sobre futuras fachadas e um em terreno que segue livre. |

## Manutenção

Aplicar depois do [#327](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/327). O grupo 96 preserva os índices 0 a 13, incluindo o mercado de Pallet em 96.13. Os números de 14 a 94 são interiores novos. Reservar `0x153F000..0x154BFFF` para a tabela, os eventos, as conversas, os retornos e a migração. Em `0x151292`, o Continue passa por `0x51FCE0` e volta à cadeia anterior em `0x4EF900`. A leitura só troca células que ainda tenham o valor antigo. O jogador muda de posição se a célula onde salvou passou de livre a bloqueada. A flag temporária `0x1C` é calculada na carga dos mapas selecionados. A primeira batalha continua com os scripts originais.

Para reproduzir, use Porymap 6.3.1, GCC ARM 14.2.1, binutils ARM e a biblioteca de teste do mGBA em LIB. BASE deve conter o par do #327 e seu SHA256SUMS. OUT é uma pasta nova.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
M=mods/hoenn/gen1-4-moradias
python3 "$M/montar.py" "$BASE" "$OUT"
for ed in Normal Hard
do
  for caso in portas escadas moradores lideres erika gemeos retomada
  do
    python3 "$M/provar.py" "$LIB" "$OUT/roms" "$OUT/provas" "$ed" "$caso"
  done
done
PYTHONPATH=tools/hoenn python3 -m unittest tools/hoenn/test_gen1_4_moradias.py
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```
