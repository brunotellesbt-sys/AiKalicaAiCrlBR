# Praias e casa do barqueiro · Gen 1–4

**[Testes e baterias](provas.zip) · [Percursos](percursos.json) · [Montagem](../../../../mods/hoenn/gen1-4-praias/README.md) · [Encontros por rota](../../../../mods/hoenn/gen1-4-encontros/README.md)**

A revisão comparou as ilhotas de Surf e os acessos e interiores de 19 pontos de embarque. A falha de apoio da casa estava na Rota 25, em Cerulean. Duas casas da fachada terminavam sobre água. O piso agora vai até a ponta direita, com espaço para passar. O navio foi reposicionado para deixar o caminho livre. Os demais interiores foram preservados.

| Prova no mGBA, por edição | O que foi conferido |
|---|---|
| 79 praias | Chegada por Surf, desembarque na areia editada, volta à água e retomada de bateria pelo menu. |
| 5 divisas | Bateria antiga no mapa vizinho, leitura da borda alterada, travessia, gravação na ilha e volta. |
| 4 baterias do #290 | Entrada da casa, casco, praia de Hoenn e praia com caverna. A bateria do casco sai de (66,13) para (65,13). |
| Casa de Cerulean | Percurso na plataforma, entrada em 76.48, barqueiro na posição esperada, gravação, Continue e saída pela mesma porta. |

Os testes partem de posições preparadas, usam o controle do emulador para percorrer o trecho e gravam no menu do jogo. Cada edição tem relatórios JSON com coordenadas e SHA-256 das baterias. Há imagens dos pontos de comparação no arquivo de provas.

## Repetir

Após [montar as duas etapas e a ponte do mGBA](../../../../mods/hoenn/gen1-4-encontros/TECNICO.md), execute na raiz do projeto.

```sh
q=Aqui/alerta-visual-234/ia1/praias
for ed in Normal Hard; do
    for modo in praias divisas porto; do
        python3 "$q/campo.py" "$tmp/ponte.so" "$tmp/provas/$modo/$ed" "$ed" "$tmp/base" "$tmp/final/roms" "$modo"
    done
done
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_praias.py'
```
