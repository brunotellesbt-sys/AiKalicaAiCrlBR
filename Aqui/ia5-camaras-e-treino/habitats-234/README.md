# IA 5 · Onde ainda é possível capturar após o alerta #234

**19/12 · [Repelentes](../../../mods/hoenn/gen1-4-repel/README.md).** A regressão confere a distribuição do #291 e usa as tabelas históricas sobre o terreno da versão em teste. O par novo conserva os três conjuntos de dados de encontros, habitats e pontos da Pokédex.

**18/12 · [Guia atual de encontros](../../../mods/hoenn/gen1-4-encontros/README.md).** Os pesos e habitats das rotas mudaram. Para o novo par, a regressão reconstrói a distribuição e confere as amostras antigas no par anterior. Os [sorteios das novas ROMs](../../../mods/hoenn/gen1-4-encontros/TECNICO.md) são registrados por método e fase.

**18/12 · [Canal de Pallet após o #288](../../ia6-kanto/pallet-lago/README.md).** O trecho horizontal do #248 agora é gramado. Para as edições com piso no porto, use o percurso vertical em x=10, de y=29 a y=23. A nova prova registra Pelipper, captura, Continue e retorno à Rota 21 Norte. Os percursos abaixo pertencem às versões indicadas.

**15/12 · Par de [Nicolas](../golpes/nicolas/README.md) após o #252.** Repeti os [seis caminhos do #248](COSTA-248.md#repetir-no-mgba) em Pallet, na Rota 115 e em Water Path. O mGBA registrou seis capturas por edição, SAVE, reinício, Continue e retorno. Foram 616 passos na Normal e 606 na Hard. Também passaram as 11 fichas AREA e os 1.152 sorteios por edição. As 32 comparações de terreno e conexões por edição coincidiram com o #248. A revisão visual das margens continua separada.

[Arquivo das duas edições](costa-nicolas.zip) · [Manifesto das ROMs](../../../mods/hoenn/gen1-4-nicolas/manifest.json). Para refazer a prova, use a preparação do #248 em uma pasta vazia e substitua o comando final de empacotamento pelo segundo comando abaixo. O primeiro confere o arquivo já guardado.

```bash
h=Aqui/ia5-camaras-e-treino/habitats-234
p=mods/hoenn/gen1-4-nicolas
python3 -BS "$h/conferir_costa.py" --manifesto "$p/manifest.json" --arquivo "$h/costa-nicolas.zip"
python3 -BS "$h/conferir_costa.py" --manifesto "$p/manifest.json" --roms roms --empacotar "$out/provas" --arquivo "$out/nova.zip"
```

**#248 · [Seis caminhos desde os mapas vizinhos](COSTA-248.md).** A Normal e a Hard permitem capturar em Pallet, na Rota 115 e em Water Path e voltar pela mesma divisa após Continue. Os 12 Pokémon ficaram no PC. A AREA atual soma 977 registros, incluindo os dois de Moon-Dream. [Saves e trajetos completos](costa-248.zip).

## Histórico do #230 e do #240

**Gen 1–4 Normal e Hard · 14/12/2026.** Após a integração do #240, capturei Pidgeot e Wailord na Rota 10 nas duas edições e conferi as quatro baterias após Continue. A AREA manteve os 975 registros por edição.

Na campanha do #230, o mGBA registrou **20 capturas por edição em 11 mapas**. Em cada trecho, o jogador salvou, reiniciou o jogo, escolheu Continue, alcançou o extremo leste e voltou ao início. Os 40 Pokémon apareceram no PC. As quatro capturas de Moon-Dream pertencem a uma experiência separada do #233.

**A Rota 114 continua sem a ligação pedida.** Há encontros na água abaixo da queda e junto à borda oeste. Para chegar pelo norte ou sair pelo sul, ainda falta uma conexão navegável. A grama da Rota 12 que permite capturar Gardevoir fica longe dos três recortes relatados. Preservar esse acesso ao redesenhar a costa.

[Capturas, passos e hashes dos saves](capturas.tsv) · [Provas no mGBA](provas.zip) · [SHA-256 do arquivo](SHA256SUMS) · [Quatro quadros de campo](../../../docs/design/habitats-234/README.md) · [Casos 01 a 16](../../alerta-visual-234/README.md)

## Pontos de controle da campanha do #230

Cada linha resume as **duas** edições. Terra e água contam células candidatas, sem colisão e com o comportamento de encontro. Uma célula pode ficar isolada. A coluna AREA traz o marcador da região na Pokédex e quantas espécies o compartilham. As coordenadas de caminhada estão na [tabela por edição](capturas.tsv) e começam em zero.

| Caso | Mapa físico | Terra / água | AREA (x,y) · espécies | Capturas por edição |
| --- | --- | ---: | --- | --- |
| 07–09 | Rota 12 · 37.30 | 28 / 1.140 | (94,39) · 6 | Gardevoir na grama e Wailord nas três margens |
| 10 | Rota 114 · 0.29 | 88 / 373 | (26,71) · 5 | Togekiss na grama e Lanturn em dois trechos de Surf |
| 03 | Rota 115 · 0.30 | 20 / 601 | (19,77) · 3 | Pachirisu e Lanturn |
| 04 | Rota 104 · 0.19 | 126 / 696 | (19,92) · 6 | Venomoth e Lanturn |
| 05 e 12 | Pallet · 37.0 | 0 / 72 | (33,48) · 2 | Pelipper |
| 06 | Cinnabar · 37.8 | 0 / 130 | (33,60) · 3 | Marshtomp |
| 13 | Rota 10 · 37.28 | 55 / 251 | (94,19) · 5 | Pidgeot na Normal, Pidgeotto na Hard e Wailord em ambas |
| 16 | Lavender Port · 76.17 | 0 / 3.145 | (96,40) · 2 | Lumineon |
| 16 | Vermilion · 37.5 | 0 / 722 | (76,39) · 2 | Wailord |
| 16 | One Island · 37.46 | 44 / 1.165 | (135,43) · 6 | Plusle e Lumineon |
| 16 | Slateport · 0.1 | 0 / 392 | (55,100) · 2 | Crawdaunt |

Os 42 pares de espécie e mapa correspondem a 32 espécies distintas. A diferença de sorteio na Rota 10 é compatível com a mesma família e fase nas duas ROMs. Uma captura por trecho não mede a taxa de encontro.

### O que conferir ao alterar a costa

- **Rota 12.** As células (19,36), (19,57) e (16,86) têm blocos `0x3009`, `0x3011` e `0x3008`, sem encontro terrestre. Nos mesmos três valores de y, Surf funciona de x=20 a 23. A família de Ralts depende do retângulo x=8–11, y=112–118. Gardevoir apareceu em (9,114) nas duas edições. Manter uma entrada e uma saída para essa grama ao ajustar ilha, passarelas e casa.
- **Rota 114.** A queda em (12,12) não dispara batalha. Lanturn apareceu em (11,13) nas duas edições, em (1,16) na Normal e (2,16) na Hard. A prova cobre x=9–12 em y=13 e x=0–7 em y=16. As únicas conexões registradas são oeste para 0.30 e leste para 0.13. Após a obra, testar a cachoeira, entrar e voltar pelos dois novos acessos com Surf, conferir os mapas vizinhos e repetir a prova terrestre em y=42.
- **Rotas 115 e 104.** Manter as famílias de Pachirisu, Venonat e Gulpin em terra e a de Chinchou na água. A amostra de Surf da Rota 115 passa em y=40. O reparo das pedras em (7,42–43) e a emenda da Rota 104 em (38,15) precisam de inspeção própria.
- **Pallet e Cinnabar.** As tábuas em (18,25) e (7,15) usam comportamento 113, sem encontro. Os trajetos testados ficam a oeste e ao sul delas, respectivamente. No #230, (13,27) em Pallet tinha colisão no bloco `0x340F`. O [#248 liberou o passo a pé](../../provas-ia2-gen1-4/alerta-234/README.md).
- **Vermilion.** A rotina terrestre aceita as famílias de Elekid e Spoink. Não existe grama de encontro no mapa. A AREA anuncia apenas Wailmer e Wailord. Se a obra criar grama, revisar o conjunto terrestre e a Pokédex juntos. A regressão recusa tanto a ativação sem revisão como um marcador terrestre inacessível.

### Limites por responsabilidade

Fallarbor 0.13 (01–02), Bugsy 87.3 (11) e Saffron 37.10 (15) não têm tabela de encontros nem marcador local. Saffron tem 21 células com comportamento terrestre, insuficientes por si só para gerar batalhas. O inventário cobre **32 mapas** com suas conexões, incluindo os oito ginásios extras e os 12 mapas que usam o gráfico `0x0117`. A prova de captura cobre apenas os 11 da tabela.

A revisão de plantas (#235), dos Rockets na Silph (#236), dos rivais por etapa (#238), dos obstáculos de sentido único (14) e da imagem dos NPCs (13) cabe às frentes indicadas no [alerta](../../alerta-visual-234/README.md). Este diagnóstico não encerra nenhum dos 16 casos. Quando mudar uma entrada, saída ou margem, repetir o caminho completo a partir do mapa vizinho, inclusive a volta após Continue, e anexar o mapa inteiro e o antes e depois nas duas edições.

## Como a prova do #230 foi feita

1. [Leitura da ROM](habitats.py) e [trechos](trechos.py). Conferir os mapas, as conexões, a colisão e o comportamento de cada bloco. Cruzar os grupos de terra, Surf e pesca com as famílias das três fases, o habitat e os marcadores. O inventário fica em `campanha.json` dentro do ZIP. Cada amostra guarda x, y, bloco, comportamento e gatilho. O identificador de mapa vale grupo × 256 + número.
2. [Sorteios nativos](fases.py). No mGBA 0.10.5, preparar o identificador do mapa e simular 0, 6 e 12 insígnias em memória descartável. Em cada fase, fazer 48 sorteios por método disponível e verificar família permitida, geração de 1 a 4, habitat e aptidão aquática. Foram 4.176 sorteios por edição em 11 mapas e três controles sem encontros. A pesca foi verificada na rotina de seleção. A amostra não inclui o uso da vara em campo.
3. [Pokédex](area_234.py). Conferir as 493 contagens nativas, com 975 registros por edição. Phione, recebido por ovo, fica sem marcador. Abrir a AREA das 32 espécies, percorrer páginas e zoom, inclusive os 130 registros de cada peixe em cinco páginas. Várias espécies podem compartilhar uma posição.
4. [Capturas](capturas.py). Partir de cópias dos [saves de 24 insígnias](../../provas-ia2-gen1-4/24-insignias/), preparar a posição inicial e uma Master Ball, usar texto FAST e executar o mGBA sem limitador. O deslocamento provoca o encontro. A espécie vem do jogo. Usar a bolsa, salvar pelo menu, encerrar o emulador e reabrir a bateria. Voltar sem teleporte. Para fugir de encontros extras na volta, elevar temporariamente a velocidade do Pokémon ativo em batalha. Isso ocorreu em `12-terra` nas duas edições e em `115-mar` na Hard. Estes trechos não atestam o desbloqueio normal de Surf nem a viagem desde outra cidade.
5. [Validação dos saves](conferir_234.py). Conferir a posição, as somas dos setores usados, a Pokédex, o Pokémon decifrado na equipe ou no PC e cada passo registrado. No #240, a Hard também teve um encontro extra na volta de cada trecho da Rota 10, com o mesmo ajuste temporário para fugir. O arquivo contém 48 baterias, 64 registros JSON e 418 quadros nativos. A pasta `campo` guarda a campanha, `lua` as capturas da experiência e `proposta` suas contagens e sorteios. A pasta `pos-240` guarda a nova prova da Rota 10, as fases e a Pokédex. Usar as baterias apenas em cópias de teste.

## Versões isoladas

| Par | Normal · SHA-256 | Hard · SHA-256 |
| --- | --- | --- |
| [Campanha #230](../../../mods/hoenn/gen1-4-golpes-manuais/manifest.json) em d89b871c (#239) | `9b53fa7869d336122e574a641262db0b3d6614884aaf6310578f6a37db48b768` | `968917b6dadd417135b7852ec09c394e277ccf9d22815050f1bee765588b8226` |
| [Ensaio #233](pr-233.json) em 772b909b | `0cb748e01ba1053be63b71ae1df4120de731890936cb30de20eaa432cb0cd8b5` | `c839aff70412107726a6def545972fccb8b8e50952bc19d53f6a308fe1621b4b` |
| [Comparação #240](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/240) em bdcc4928 | `303155631404731b2275df0308654c7da0e5627c9d758987b3dd1e551b89816e` | `1e27b76eb2eb0bb5c3d7551f62c512a9c86fb144d8a9becc9c2c4c07353ebfe2` |

**Moon-Dream.** O [#233 da IA 3](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/233) foi reconstruído sobre o #228, separado do #230 e do ensaio da IA 1. Nessa versão, 96.6 usa o habitat de 76.18 e contém 342 células candidatas de água. Foram 288 sorteios por edição. Em x=33–35, y=42, cada edição forneceu Finneon com o save de duas insígnias e Lumineon com o de 24. O primeiro ocupou a terceira vaga da equipe. O segundo foi para o PC.

O censo dessa proposta soma 977 registros. Finneon e Lumineon chegam a 131 cada, com o novo ponto (99,35) na quinta página. As outras três fichas verificadas foram Cresselia e Darkrai, de (182,72) para (99,32), e Shaymin, de (68,14) para (182,72). Repetir na versão integrada antes de anunciar esses destinos aos jogadores.

**Rota 10 após a integração do #240.** Os arquivos de e5ccb195 coincidiram byte a byte com o resultado dos dois BPS sobre o #230. O resumo de habitats, os encontros, os registros AREA, as células e as conexões dos 32 mapas permaneceram iguais. Repeti os 4.176 sorteios, o censo das 493 fichas e a abertura das 32 espécies por edição. Os 92 quadros de páginas e zoom coincidiram byte a byte com os do #230. O arquivo `dex.json` de cada edição guarda os hashes da nova execução para dispensar as cópias idênticas.

| Edição do #240 | Pidgeot · grama | Wailord · Surf | Após Continue |
| --- | --- | --- | --- |
| Normal | (13,7) | (20,46) | Ambos no PC. Volta até (7,7) e (17,46) |
| Hard | (12,7) | (17,46) | Ambos no PC. Volta até (7,7) e (17,46) |

As outras 36 capturas da campanha permanecem vinculadas ao #230. A [revisão visual dos 17 NPCs](../../alerta-visual-234/ia1/README.md) é da IA 1. Este ensaio local não confirma a publicação no Pages.

## Como reproduzir as provas históricas

Na raiz do repositório, use Python 3.11 ou superior, sem `-O`. A conferência do arquivo usa apenas a biblioteca padrão. A regressão lê as duas edições presentes em `roms/`. Para comparar dois pares com terreno idêntico, passe `--candidatas PASTA_NOVA --mesmo-terreno PASTA_ANTERIOR` à regressão.

```bash
h=Aqui/ia5-camaras-e-treino/habitats-234
python3 -BS "$h/conferir_234.py"
python3 -BS "$h/regressao.py"
python3 -B -m unittest discover -s tools/hoenn -p 'test_gen1_4_habitats_234.py' -v
python3 tools/hoenn/gen1_4_downloads.py
```

Os dez controles negativos simulam perda de água ou grama, grama nova em Vermilion, deslocamento de marcador, ausência de Gallade, espécie 494, fase errada, retorno incompleto, bloqueio sob a queda e indicação terrestre indevida em Vermilion. A regressão avisa quando uma amostra ou ligação muda. Se a mudança for intencional, registrar outra prova na nova ROM e manter o arquivo histórico.

Para repetir o ensaio completo, usar o par do #240 em `roms/`. É preciso ter os commits do #228 e do #239 no Git, GitHub CLI, Pillow, compilador C e libmgba-dev. Para uso offline, acrescentar `--bps PASTA` com os dois BPS de 772b909b a `reconstruir_233.py`. A comparação exata de hashes com `--roms` (#230), `--lua` (#233) e `--rota240` (#240) vale apenas para os pares da tabela.

```bash
set -e
h=Aqui/ia5-camaras-e-treino/habitats-234
base=$(mktemp -d)
python3 -BS "$h/reconstruir_233.py" "$base/lua"
mkdir "$base/230"
for ed in Normal Hard
do
  nome="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "d89b871c:roms/$nome" > "$base/230/$nome"
done
python3 -BS "$h/conferir_234.py" --roms "$base/230" --lua "$base/lua" --rota240 roms
python3 -BS "$h/regressao.py" --mesmo-terreno "$base/230"
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$base/estado.so" -lmgba
for ed in Normal Hard
do
  for script in area_234 fases capturas
  do
    IA5_ROMS="$base/230" python3 -B "$h/$script.py" "$base/estado.so" "$ed" "$base/provas"
    python3 -B "$h/$script.py" "$base/estado.so" "$ed" "$base/provas" --lua "$base/lua"
  done
  for script in area_234 fases
  do
    python3 -B "$h/$script.py" "$base/estado.so" "$ed" "$base/provas/pos-240"
  done
  python3 -B "$h/capturas.py" "$base/estado.so" "$ed" "$base/provas/pos-240" 10-terra 10-mar
done
python3 -BS "$h/conferir_234.py" --roms "$base/230" --lua "$base/lua" --rota240 roms --empacotar "$base/provas" --saida "$base/pacote"
```

Um novo ensaio pode variar nos sorteios e no número de passos. O verificador exige o método, a fase, a família permitida, o registro no save e a volta em cada trecho. A [regra #225](../../../roms/README.md#entrega-de-cada-pr) mantém os GBAs e as somas de distribuição intactos nesta entrega de provas.
