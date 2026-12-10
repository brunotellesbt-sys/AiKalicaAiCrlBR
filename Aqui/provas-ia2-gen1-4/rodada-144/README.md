# IA 2 · Percursos e saves de 144 mapas da Gen 1–4

Em 10/12/2026, a IA 2 testou os 144 mapas da sua fila nas edições Normal e Hard publicadas no Pages. Nos mesmos 111 mapas, foi possível atravessar uma porta ou divisa, voltar pelos controles, salvar no menu do jogo e retomar na mesma casa pelo Continue depois de reiniciar o núcleo mGBA. A matriz identifica os 33 mapas pendentes e sugere como chegar a cada um. [Matriz por mapa e edição](mapas.tsv) · [Distribuição das seis IAs](../../PLANO-SEIS-IAS-GEN1-4.md#cronograma-revisado-após-o-pr-165)

| Resultado | Normal | Hard |
| --- | ---: | ---: |
| IDs examinados | 144 | 144 |
| Percurso confirmado por uma porta | 78 | 77 |
| Percurso confirmado por uma divisa | 33 | 34 |
| IDs que ainda precisam de um percurso dirigido | 33 | 33 |
| Percursos confirmados de novo com a insígnia da outra região | 6 | 6 |
| Saves de bateria entregues | 117 | 117 |

A diferença entre portas e divisas veio da Rota 123. A Normal confirmou uma porta e a Hard confirmou uma divisa. Por categoria, as duas edições confirmaram 76 de 94 rotas terrestres, 34 de 35 cidades e um de 13 interiores. Os dois estádios precisam de acesso pelo evento. A confirmação cobre uma passagem por mapa. Continuam em aberto as outras saídas, a revisão visual integral e o percurso contínuo da campanha em diferentes ordens de ginásios.

## Condições de jogo

A bateria inicial da Normal trazia a insígnia de Brock em Kanto. A da Hard trazia a insígnia de Roxanne em Hoenn. Cada tentativa começou com a mesma equipe e com o personagem posicionado perto da passagem escolhida. A travessia, a volta, o SAVE e o Continue usaram os controles, com texto FAST e avanço de quadros sem espera em tempo real no mGBA 0.10.5. O jogo gravou cada bateria de 128 KiB pelo menu. Um novo núcleo abriu o save e confirmou mapa, casa, protagonista, insígnias e identidade e nível dos Pokémon da equipe. [Bateria de Kanto](../../ia6-kanto/saves/normal-insignia-de-brock.sav) · [Bateria de Hoenn](../Rustboro-Stone-Hard.sav)

Nas Rotas 1 e 116, em Lavender, One Island, Slateport e Vermilion, repetimos o teste na Normal com a bateria de Hoenn e na Hard com a de Kanto. As 12 retomadas passaram. O acesso aos primeiros portos a partir de Pallet e Littleroot, com zero insígnias, e os quatro destinos de balsa têm registros próprios da IA 6. [Aberturas até os portos](../../ia6-kanto/aberturas-e-portos/README.md) · [Viagens e destinos](../../ia6-kanto/primeira-rodada/README.md)

## Como usar as provas

Cada ZIP contém um relatório por ID em `campo/` e seis relatórios em `cruzado/`. Cada percurso confirmado tem um arquivo `.sav` com o mesmo nome do relatório. Para abrir no mGBA, extraia o save para uma pasta separada e use uma cópia da ROM da edição correspondente com o mesmo nome antes da extensão. O relatório registra grupo, número, coordenadas, botão de entrada, chegada, retorno e hashes. [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Hashes das ROMs e dos arquivos ZIP](manifesto.json)

Na raiz do repositório, este comando verifica a matriz, os relatórios e os saves usando a biblioteca padrão do Python. A verificação lê o slot mais recente de cada bateria e compara posição, insígnias, protagonista, equipe e texto com o relatório.

```sh
python3 Aqui/provas-ia2-gen1-4/rodada-144/verificar.py
```

Para repetir um mapa no Linux com compilador C, os arquivos de desenvolvimento do mGBA 0.10.5 e Pillow instalados, use o GBA publicado da edição e uma pasta de saída separada. O exemplo usa a bateria de Hoenn. Acrescente `--origin Kanto` para repetir com a insígnia de Brock. Sem `--map`, o programa percorre a lista inteira.

```sh
lote=Aqui/provas-ia2-gen1-4/rodada-144
cc -O2 -shared -fPIC "$lote/bridge_campo.c" -lmgba -o /tmp/ia2-campo.so
python3 "$lote/percorrer.py" Hard Pokemon-Journey-Gen1-4-Hard.gba /tmp/ia2-campo.so /tmp/ia2-rota116 --map MAP_ROUTE116
```

A repetição isolada da Rota 116 na Hard com a ponte compilada acima reproduziu o mapa, as casas de chegada e retorno, a equipe e as insígnias. O arquivo de bateria dessa repetição teve um SHA-256 diferente. Os hashes do manifesto identificam os arquivos entregues nesta rodada.

## Próximos percursos

A fila inclui a Rota 4 com o estado de Eren, trechos de Surf, florestas e subidas, a Safari Zone, o Contest Hall, a Liga e instalações da Frontier e do PWT. O teste automático procurou portas recíprocas e bordas transitáveis a pé. Há entradas que dependem de recepção, transporte, inscrição ou script. O protótipo da Rota 104 precisa de confirmação de uso na campanha. As provas históricas indicadas na matriz ajudam a escolher de onde retomar. [Próxima verificação por ID](mapas.tsv)
