# Luz nos portos de Birth Island e Navel Rock

De madrugada, sair de Birth Island Harbor ou Navel Rock Harbor deixava o mar com a cor do dia. Depois de salvar na rota externa e reabrir a partida, a água ficava escura já no mesmo ponto. Corrigimos as quatro divisas nas duas edições Gen 1–4. Ao meio-dia, os recortes conservaram os mesmos pixels que tinham antes do ajuste. [Patches Normal e Hard, código e hashes](../../../../mods/hoenn/harbor-light/README.md)

![Mesmos pontos antes e depois de salvar e voltar aos dois portos, edição Normal](Normal.png)

Na figura, as quatro telas de cada porto correspondem à mesma fase da água, entre 00h00 e 00h59 do relógio do jogo. As capturas foram feitas no porto antes da saída e após voltar àquela casa. Cada edição também tem capturas ao meio-dia. [Comparação na Hard](Hard.png) · [40 telas originais de 240 × 160](telas.zip) · [Quadro, coordenadas e hash de cada recorte](telas.json)

## Causa confirmada no jogo

Os dois portos declaram tipo 8 (interior). As passagens Coast01 e Coast11 e as rotas marítimas vizinhas declaram tipo 6 (rota). O teste de luz natural excluía o cais, e a paleta da água usada na ida continuava clara até sair do jogo. Após o Continue no mar, o motor carregava a paleta da madrugada. No ensaio da Normal em Birth, a entrada 3 da paleta de fundo 4 continha `0x7315` na ida e `0x4549` na volta, apesar de o relógio continuar marcando 00 h. Na candidata corrigida lemos `0x4549` nas oito paradas de madrugada e `0x7315` nas oito paradas do meio-dia.

Cada percurso percorreu o porto, a passagem e a rota externa nos dois sentidos. Gravamos pelo menu e reabrimos o jogo em um novo processo. A cada parada, registramos posição, tipo de mapa, clima, hora, paleta e grade de blocos. Coletamos 27 amostras separadas por sete quadros. A comparação acompanha o mesmo pedaço de cenário nas quatro observações de cada divisa. Oito fases RGB em comum significam que cada estado observado da água reapareceu com os mesmos pixels.

| Divisa | Fases em comum de madrugada, antes → depois | Ao meio-dia, antes → depois |
| --- | ---: | ---: |
| Birth Island Harbor ↔ Coast01 | 0 → 8 | 8 → 8 |
| Coast01 ↔ Sea512 | 0 → 8 | 8 → 8 |
| Navel Rock Harbor ↔ Coast11 | 0 → 8 | 8 → 8 |
| Coast11 ↔ Sea226 | 0 → 8 | 8 → 8 |

Os quatro resultados se repetiram na Normal e na Hard, tanto na candidata com os recifes do PR #140 quanto na base Phione/Frontier do PR #141. Nas observações que têm par antes/depois, coincidiram posição, tipo, clima e hash da grade.

## Cobertura por base

- **PR #140 com o ajuste de luz.** Nas 34 rotas completas de madrugada, as 68 divisas examinadas em cada edição tiveram oito fases idênticas em RGB. Incluem os cinco recifes do PR #140.
- **PR #141 antes e depois do ajuste.** Testamos nove rotas de madrugada por edição, além dos dois portos ao meio-dia. Os cinco recifes ainda mudam de desenho nessa base. A IA 1 precisa portar a correção dos recifes quando reunir as camadas.
- **Mapas de controle.** Na base do PR #140, o saguão da Trainer Tower (interior do mesmo grupo dos portos) e o primeiro piso de Navel Rock (caverna) mantiveram a aparência. O porto de One Island conservou as cores distintas de dia e de madrugada. Nas duas dificuldades, os recortes e os hashes da paleta 4 coincidiram antes e depois para cada horário. [Registros dos 24 controles](controles.json)

Usamos RetroArch 1.20.0 com mGBA 0.10.5, fast-forward nativo e texto FAST. Para isolar o horário, preparamos duas cópias da bateria por edição com o relógio local separado por 12 horas e verificamos a hora lida pelo jogo. Os percursos começaram com Surf junto à divisa, Repel e nível de campo 100 para o primeiro Pokémon. A movimentação, o SAVE e o Continue usaram os controles do jogo. [248 observações de divisa](divisas.tsv) · [124 percursos com posições, relógio e hashes](travessias.json.gz) · [Recortes das fases](recortes.zip)

Para conferir os resultados a partir da raiz do repositório, execute com Python e Pillow.

```sh
python Aqui/provas-gen1-4/ia3/luz-portos/verificar.py
```
