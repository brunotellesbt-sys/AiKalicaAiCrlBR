# Grama e treinadores de Surf na Gen 1–4

[Galeria](../../../docs/design/ilhotas-surf/README.md) · [97 ilhotas](ilhas.tsv) · [64 nadadores](nadadores.tsv) · [Provas](../../../Aqui/ia6-kanto/ilhotas-surf/README.md)

## Canal entre Vermilion, Celadon e Fuchsia

| Rota | Mapa | Treinadores antes | Agora | Ilhas novas com grama | Blocos de grama |
|---|---|---:|---:|---:|---:|
| 26 | 96.9 · JourneyCeladonChannel | 4 | 8 | 3 | 40 |
| 97 | 96.12 · JourneyCyclingChannel | 0 | 6 | 4 | 59 |

O vínculo anterior das duas rotas levava a 0.93, sem tabela. A Rota 26 passou a usar a origem 76.3 e a 97 usa 76.4. Isso também disponibiliza Surf e pesca dessas origens. Na água, os pesos são Finneon 55%, Wingull 30% e Tentacool 15%. A pesca usa Magikarp 70% e Finneon 30%.

| Rota | 35% | 25% | 20% | 15% | 5% |
|---|---|---|---|---|---|
| 26 | Seedot | Oddish | Natu | Cleffa | Buneary |
| 97 | Burmy | Ledyba | Pidgey | Kricketot | Combee |

Os pesos valem para a família. O jogo escolhe o integrante conforme a fase da campanha e as formas permitidas. Consulte as [regras do #291](../gen1-4-encontros/TECNICO.md). O arquivo ilhas.tsv registra os números das raízes e os percentuais nominais por ilha.

## Como foram escolhidos os locais

- A busca parte do mapa 37.0 e percorre as conexões do Atlas ativo. Considera terreno isolado do contorno do mapa. Exclui a linha de espuma, cantos, blocos encostados na água até em diagonal, objetos, eventos e acessos às portas. Nas sete ilhas do canal, o espaço das árvores e enfeites entra no cálculo depois da retirada do conjunto inteiro.
- A maior região contínua de interior precisa ter pelo menos cinco casas livres. A mancha cresce a partir da parte mais larga. Ilhas com grama anterior continuam como estavam. Os 1.210 novos blocos de grama em 64 mapas usam o comportamento de grama alta. A montagem não redesenha os recifes nem a linha da água.
- Há 49 origens de encontros entre esses mapas. Doze já tinham famílias de grama. As outras 37 recebem grupos de quatro ou cinco famílias, com pesos positivos em múltiplos de 5%, soma de 100% e até 22 integrantes no habitat. Os sorteios usam 20 posições. A tabela de áreas da Pokédex conserva os pontos fixos e reaproveita o espaço disponível seguindo a rotina do #291.
- A busca de nadadores ignora o mar decorativo e exige um corredor livre de 3 por 6 casas, com três casas de visão à frente. Além dos dez do canal, 54 entram em trechos sem treinador. A seleção favorece trechos navegáveis maiores e distribui as vagas entre origens diferentes.

## Integração

A nova etapa usa o par do #335 e o Porymap 6.3.1. A importação preserva os eventos existentes e acrescenta os nadadores. A exportação final inclui as tabelas de encontros e os eventos nas duas edições. As linhas de método 4 reutilizadas tinham contagem zero. A busca nativa retorna indisponível tanto com a linha vazia quanto sem ela. Os métodos já ativos foram preservados.

Os IDs 1903 a 1966 usam os times escaláveis da série de nadadores do Atlas e as flags individuais de 0x10C0 a 0x10FF. Os registros adicionais ficam em 0x122A394. O seletor em 0x112148 encaminha só esses IDs ao banco 140, mantendo o passo original e a seleção de dificuldade anterior para os demais. As duas listas de slides vazias compartilham zeros a partir de 0x122B200. As verificações de limite também existem nas rotinas de música, entrada e processamento das batalhas. A montagem valida os endereços antes da escrita.

O intervalo 0x11D8400 a 0x11DDFFF, liberado com as bases secretas, contém código, falas, eventos e a tabela da vista salva. A retomada passa pela correção de Cinnabar e só substitui células que ainda têm o valor antigo. O projeto de mapas, as duas ROMs e os BPS nos dois sentidos pertencem à mesma etapa. A Gen 1–9 permanece igual.

## Reproduzir

Coloque o par do #335, SHA256SUMS e Journey-Gen1-4.zip juntos no diretório indicado por BASE. Use uma saída nova. A ponte do mGBA deve disponibilizar as funções usadas nas [provas de campo](../../../Aqui/ia6-kanto/ilhotas-surf/campo.py).

```sh
python3 tools/porymap/instalar.py
m=mods/hoenn/gen1-4-ilhotas-surf
python3 "$m/montar.py" "$BASE" "$OUT"
cmp "$OUT/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
for ed in Normal Hard; do
    f="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "$OUT/roms/$f" "roms/$f"
    python3 Aqui/ia6-kanto/ilhotas-surf/campo.py "$PONTE" "$BASE" "$OUT/roms" "$PROVAS" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
(cd tools/hoenn && python3 -m unittest test_gen1_4_ilhotas_surf test_gen1_4_encontros test_gen1_4_curva_cinnabar)
```
