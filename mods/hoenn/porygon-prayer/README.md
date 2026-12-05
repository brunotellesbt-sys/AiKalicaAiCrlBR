# A primeira oração de Porygon

Capítulo jogável nas edições Gen 1–4 Normal e Hard, depois do desfecho da Galactic no navio. Em Sootopolis, converse com o paciente do Centro Pokémon e examine a ponta direita do balcão da enfermeira. O jogador pode aceitar ficar até o fechamento a qualquer hora. Os diálogos estão em inglês, como os da campanha. [Roteiro aprovado](../../../Aqui/roteiros-gen1-4/arceus.md)

Para jogar este capítulo com o protagonista persistente e os reparos da costa e do pós-jogo, o instalador oferece a opção `--integrada`. [Campanha integrada Gen 1–4](../porygon-campaign/README.md)

## Como jogar

Na raiz do repositório, execute o comando da sua edição. O instalador usa Python 3, reconhece a ROM pelo conteúdo e aplica os patches que já acompanham o repositório. Escolha um nome novo para a saída. Abra o GBA resultante no mGBA. Para continuar uma campanha, coloque uma **cópia** da bateria `.sav` ao lado do GBA, com o mesmo nome antes da extensão.

```sh
python3 mods/hoenn/porygon-prayer/install.py roms/Pokemon-Journey-Gen1-4-Normal.gba Porygon-Normal.gba
python3 mods/hoenn/porygon-prayer/install.py roms/Pokemon-Journey-Gen1-4-Hard.gba Porygon-Hard.gba
```

Quem já tem a ROM integrada `phione-frontier` da sua edição também pode usá-la como entrada do instalador ou aplicar diretamente o BPS correspondente. A IA 1 cuida da incorporação ao player comum. [Normal.bps](Normal.bps) · [Hard.bps](Hard.bps) · [SHA-256 de cada entrada, patch e saída](validation.json)

## Percurso e saves

Porygon leva a pergunta para o salão sul da Creation Cave. Caminhe até ele nos três pontos do salão para ouvir as lembranças. Arceus reconhece o jogador se já tiver sido capturado. Após o encontro, o próprio jogo traz o grupo de volta a Sootopolis. Porygon pode repetir os sons. As três teclas ficam na frente do balcão. Um erro permite recomeçar ali. Depois do quarto som, os dois Porygon ficam no Centro e uma folha dobrada aparece na caverna.

| Edição | Retomar no teclado após a primeira nota | Retomar após o desfecho |
| --- | --- | --- |
| Normal | [Bateria do teclado](provas/normal-teclas.sav) | [Dois Porygon em Sootopolis](provas/normal-final.sav) |
| Hard | [Bateria do teclado](provas/hard-teclas.sav) | [Dois Porygon em Sootopolis](provas/hard-final.sav) |

As seis execuções no mGBA 0.10.5 cobriram três condições em cada edição. Antes da Galactic, a impressora permaneceu inativa. Depois da Galactic, com e sem a captura prévia de Arceus, o jogador percorreu as três lembranças, recusou a primeira oferta de ficar, aceitou na segunda, errou uma nota, terminou o teclado e leu a folha na caverna. Em cada percurso completo, três gravações pelo menu SAVE reabriram pelo Continue de uma sessão nova. O teste também entrou na câmara original de Arceus e conferiu a presença do encontro conforme a captura anterior. As posições iniciais em Sootopolis, no salão e nas visitas de conferência foram preparadas por teletransporte. O jogador acionou os eventos pelos botões. Para comparar as dificuldades, os casos anteriores à Galactic e anteriores à captura usaram a mesma bateria de origem Normal nas duas ROMs. O caso Hard com captura usa a campanha Hard da IA 2. [Resultados por ROM e bateria](provas/mgba.json)

## Reprodução técnica

O instalador confere os SHA-256 e o leitor BPS confere os CRCs. A compilação independente usa o montador GNU, o linker e objcopy para montar o script de campo. Com uma ROM de entrada `phione-frontier`, use `python3 mods/hoenn/porygon-prayer/build.py ENTRADA.gba SAIDA.gba`. O script, as falas e as tabelas de eventos ficam no espaço livre a partir do offset `0x1ff0000`. O cabeçalho dos dois interiores aponta para as novas tabelas. A progressão usa a variável salva `0x4083` e as aparições usam flags temporárias locais ao mapa. [Script do capítulo](chapter.s) · [Falas](text.json) · [Gerador](build.py)

Para repetir um caso em Linux com libmgba-dev, compilador C e Pillow instalados, use a bateria de origem que consta no JSON. Passe `--negative` para o caso anterior à Galactic.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o /tmp/porygon-mgba.so
python3 mods/hoenn/porygon-prayer/test_native.py /tmp/porygon-mgba.so Porygon-Normal.gba Aqui/ia6-kanto/saves/normal-creation-antes-de-arceus.sav /tmp/porygon-normal
```
