# IA 2 · Salas de competição e Liga de Hoenn

Nas candidatas Normal e Hard do #175, **142 dos 144 mapas** da IA 2 têm percurso confirmado no mGBA. Dos 12 IDs abertos na rodada anterior, dez receberam um teste de entrada e saída pelo evento. Os outros dois são a base compartilhada dos concursos e o protótipo da Rota 104. Nas ROMs públicas do #161, a cobertura chega a **141 de 144 por edição**. A diferença é a primeira chegada marítima a Four Island, corrigida no #175. [Matriz dos 144 mapas](matriz.tsv) · [Prova de Four Island](../acessos-dirigidos/README.md)

| Evento | Percurso observado nas quatro combinações de edição e versão |
| --- | --- |
| Concursos de Lilycove | Inscrição no balcão, escolha de Pokémon e participação até o fim em Cool, Beauty, Cute, Smart e Tough. Cada concurso devolveu o jogador ao saguão, onde o SAVE e o Continue preservaram o progresso. |
| Battle Palace | Inscrição individual no nível 50, seleção de três Pokémon, desfile pelo corredor e entrada na sala. A desistência pelo menu da batalha devolveu os seis Pokémon à recepção. Os 600 bytes da equipe coincidiram com a equipe anterior à inscrição. |
| Arena do PWT | Inscrição de seis Pokémon no saguão e entrada na arena. No anúncio, o jogador estava em (9, 6) e o adversário havia andado de (17, 6) até (13, 6). A recusa ao convite da rodada devolveu a equipe original à recepção. |
| Liga de Hoenn | A porta norte do último corredor levou a Wallace. Depois da vitória, o jogo conduziu o jogador ao Hall da Fama e gravou a bateria em (7, 5). O Continue em um novo núcleo abriu o quarto do protagonista em (6, 6), com o título, a equipe e as insígnias preservados. |

Cada percurso partiu de uma cópia de bateria de campanha posicionada na recepção ou no último corredor. O avanço rápido do mGBA executou os quadros sem espera de tempo real, com texto FAST. Nos concursos foi usada a mesma bateria de 24 insígnias. As arenas usaram a equipe de teste do PWT. Na Liga, o save de cada edição já tinha passado pela qualificatória com 20 insígnias. Reforçamos os atributos do time nessa luta para alcançar a cerimônia. A avaliação da dificuldade com equipes regulares e ordens diferentes de ginásio continua em outra etapa. [Comparação anterior de combates](../../IA2-DIARIO-GEN1-4.md)

## Os dois IDs sem percurso de campanha identificado

- **ContestHall** compartilha as tabelas de eventos e scripts com as cinco salas de apresentação. O balcão de Lilycove escolhe entre cinco destinos, um por categoria. Os cinco foram visitados no emulador. A entrada genérica tem zero portas e conexões fixas de entrada ou saída no censo de 2.047 mapas.
- **Route104_Prototype** tem uma grade de 1 × 1, sem objetos, portas, eventos de coordenada ou de cenário, script de mapa ou conexão de entrada ou saída. A Rota 104 jogável tem outro ID na matriz.

## Evidências e reprodução

Os dois arquivos somam 32 sessões, 32 saves de bateria e 128 capturas de tela. Cada ZIP separa a ROM pública da candidata com a correção de Four Island sobre a base costeira. Os relatórios incluem o SHA-256 de cada ROM e bateria inicial, os controles, as coordenadas e as leituras do save. O arquivo de estrutura de cada versão identifica os cinco destinos no código compilado e as duas entradas sem percurso. [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [SHA-256](SHA256SUMS)

Na raiz do repositório, com Python 3 e Pillow, confira a matriz e o conteúdo dos dois arquivos.

```sh
python3 Aqui/provas-ia2-gen1-4/salas-de-evento/conferir.py
```

Para repetir no mGBA 0.10.5 com libmgba-dev instalado, use a ponte da rodada anterior. Substitua COOL por BEAUTY, CUTE, SMART, TOUGH, PWT, PALACE ou LIGA para os demais eventos. O segundo comando aceita também Normal e publica, com a ROM correspondente.

```sh
lote=Aqui/provas-ia2-gen1-4
cc -O2 -shared -fPIC "$lote/rodada-144/bridge_campo.c" -lmgba -o /tmp/ia2-campo.so
python3 "$lote/salas-de-evento/jogar.py" Hard corrigida COOL /tmp/Hard-four-island.gba /tmp/ia2-campo.so /tmp/concurso
python3 "$lote/salas-de-evento/estrutura.py" Hard corrigida /tmp/Hard-four-island.gba /tmp/estrutura.json
```
