# IA 5 · Atlas, bases e caminhos a pé

[ROMs](../../../roms/README.md) · [Projeto Porymap](../../../Porymap/README.md) · [Provas das duas edições](mgba.zip) · [Montagem](../../../mods/hoenn/gen1-4-sem-bases/README.md)

| Situação | Resultado no mGBA |
|---|---|
| Zoom da versão anterior, com blocos livres limitados a 12.288 bytes | [Erro de alocação de 12.576 bytes](erro-anterior.png) |
| Mesmo limite nas duas ROMs finais | [Mapa ampliado](zoom.png), saída com B e caminhada de volta |
| Rota 1 (5,5) e Rota 101 (4,7) | [Passagem em Kanto](rota1.png) e em Hoenn, um tile por passo |
| Meteor Falls (6,29) | [Piso de caverna](meteor.png), ida e volta |

O [arquivo de provas](mgba.zip) contém imagens nativas e registros JSON com hashes. A pasta `bases` corresponde à primeira etapa e `final` ao par com os ledges retirados. Os ensaios usam cópias descartáveis de uma partida do projeto, posição preparada, texto FAST e execução sem limite de quadros. A restrição de memória só existe no ensaio, durante a aproximação com R. Reproduz a falha da foto sem precisar da partida do autor.

Na primeira etapa, [prova.py](prova.py) conferiu o PC, a oficina de flautas, uma árvore, uma moita e quatro tipos de encosta por edição. O Continue de um interior antigo chegou a Petalburg e permitiu andar e salvar. A edição final usa [passos.py](passos.py) para o zoom e três travessias curtas, sem repetir a migração. Os movimentos D, D, U, U têm deslocamentos verticais de +1, +2, +1, 0 em relação à partida.

A verificação automática cobre os dois patches de cada etapa e edição, as entradas externas, as tabelas dos interiores, os pisos gerados e os atributos do projeto. A amostra em jogo não cobre todos os NPCs nem uma campanha inteira. As posições preparadas não demonstram progressão de história.

```sh
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_sem_bases.py'
h=Aqui/ia5-camaras-e-treino/sem-bases
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard
do
    python3 "$h/passos.py" "$tmp/estado.so" "$ed" "$tmp/final"
done
```
