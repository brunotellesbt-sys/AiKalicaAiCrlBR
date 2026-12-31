# Acesso e retorno nos 671 mapas da Gen 1–4

[Consultar por ID ou nome](mapas.tsv) · [Provas da Normal](Normal.zip) · [Provas da Hard](Hard.zip) · [Aviso #385](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385)

**A casa 17.0 da Rota 104 foi substituída pelo porto de Petalburg.** Quem tem uma partida antiga dentro da casa pode sair, entrar no terminal, salvar e voltar à rua. Reabrir a casa pela fachada atual removeria o acesso ao porto.

A [fila original](../redistribuicao-mapas-gen1-4.tsv) contém 671 IDs distintos. Cada um aparece uma vez na planilha, com o número da planta, a referência do lote original e as colunas de acesso e saída de cada edição. Os números dos lotes servem para localizar as provas. Para assumir uma tarefa, confira as reservas no [aviso atual](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/385) e registre o trabalho conforme o [#368](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/368).

## O que foi comprovado

| Fonte | Porta | Teste dirigido | Prova anterior | Save antigo | Técnico | Total |
|---|---:|---:|---:|---:|---:|---:|
| [2 · Rotas, cidades e eventos](../provas-ia2-gen1-4/salas-de-evento/matriz.tsv) | 101 | 4 | 37 | 0 | 2 | 144 |
| [3 · Acessos marítimos](../provas-gen1-4/ia3/lavender-v10/acessos.tsv) | 79 | 0 | 3 | 5 | 3 | 90 |
| [4 · Cavernas e ginásios](../provas-gen1-4/ia4/mapas/resumo.tsv) | 118 | 29 | 19 | 0 | 0 | 166 |
| [5 · Câmaras](../ia5-camaras-e-treino/camaras.tsv) | 104 | 0 | 0 | 1 | 0 | 105 |
| [6 · Interiores](../ia6-kanto/interiores/matriz.tsv) | 89 | 4 | 72 | 1 | 0 | 166 |
| **Por edição** | **491** | **37** | **131** | **7** | **5** | **671** |

- **528 idas e voltas locais no mGBA** no par do #387. O teste prepara a aproximação do lado de fora. Os controles fazem a travessia e a volta. A posição deve ficar a até duas casas da porta correspondente e o controle deve voltar ao jogador. Só é preciso um par de portas por mapa.
- **131 percursos de versões anteriores** continuam identificados como `anterior`. Incluem 104 sem par direto utilizável pela triagem e 27 em que a aproximação genérica e a segunda tentativa foram inconclusivas. Para priorizar uma nova rodada, filtre `Normal_prova` por `anterior` e `Normal_triagem` por `pendente_de_percurso`. O mesmo vale para Hard. A planilha distingue a entrada por evento, a passagem por divisa, os circuitos e o retorno pelo Continue. A campanha contínua e essas 131 repetições ficam fora da validação do par atual.
- **Sete saídas de saves antigos** foram repetidas nas duas edições. Nenhuma dessas salas recebe uma porta fixa ou conexão de outro mapa. As provas mostram como sair e retomar o jogo.
- **Cinco registros técnicos** ficam fora do percurso. O 25.28 compartilha os ponteiros de eventos e scripts com os concursos 25.35 a 25.39. O protótipo da Rota 104 em 27.0 tem uma casa de terreno (1 × 1). Os três mapas de Ruby 24.74 a 24.76 estão reservados. Os quatro últimos não têm eventos locais. Nenhum dos cinco tem entrada ou saída externa fixa.

O campo `fonte` é relativo a [Aqui/](../) e inclui a linha do relatório. O campo `registro` preserva a observação histórica. Para cada edição, `triagem` registra a primeira tentativa e `prova` indica qual evidência sustenta o resultado final. As colunas de acesso e volta usam números de grupo e mapa e coordenadas (x, y). Nas passagens por divisa iniciadas dentro do alvo, a volta termina no próprio alvo.

### Portas condicionais e encontros

O primeiro ensaio usou uma cópia da bateria de 24 insígnias. A [segunda rodada](condicionais.py) repetiu os 64 casos inconclusivos e incluiu novamente dois ginásios com acesso entre andares. As 24 salas de ginásio tiveram ao menos um par testado com o estado de uma insígnia e vitória sobre Eren na Rota 4, conforme os [eventos obrigatórios](../../mods/hoenn/gen1-4-eventos-obrigatorios/README.md). Os arquivos `condicoes.json` registram a bateria de partida e a condição. Esse teste local cobre a passagem. A ordem dos desafios e a campanha desde NEW GAME exigem outras provas.

Dos 528 mapas com porta testada, **70 são câmaras de espécies posteriores à Gen 4**. A travessia dessas salas não comprova captura nem disponibilidade da espécie. Assim, a classificação por finalidade soma 589 percursos da geração, 70 câmaras fora do recorte de captura, sete locais legados e cinco técnicos. Phione (97.25) continua registrado como ovo.

| Câmara | Origem no lote 5 | Acesso conferido no #387 |
|---|---|---|
| Jirachi 98.31 | 24.14 | 24.43 Victory Road 1F, porta (38, 3) |
| Heatran 98.33 | 24.43 | 24.14 Fiery Path, porta (4, 6) |
| Shaymin 98.44 | 35.72 | 92.36 JourneyAtlasCave13, porta (20, 17) |
| Deoxys 98.32 | 24.4 | Só saída da câmara antiga. [Encontro em Birth Island](../provas-gen1-4/ia4/deoxys/README.md) |

## Rota 104 e partidas antigas

Na [montagem dos portos](../../tools/hoenn/prepare_three_harbor_terminals.py#L27), Petalburg usa a porta (16, 50) da Rota 104. As duas saídas da casa antiga, (5, 8) e (6, 8), apontam para a Rota 104. O save de teste começa em (5, 7). O trajeto sai para (16, 51), entra no porto em (11, 14), usa SAVE e Continue, sai para a rua, salva e carrega de novo, entra pela mesma fachada e volta a (16, 51). O interior de Mossdeep compartilha a planta J102 e usa outro terminal.

As capturas mostram antes e depois de cada saída na [Normal](Normal.png) e na [Hard](Hard.png). Primeira linha, casa antiga e rua. Segunda linha, porto e rua após a nova entrada. O PR mantém o cenário.

![Saída de Briney e retorno do porto na Rota 104](Normal.png)

| Save antigo | Saída observada | Terminal atual |
|---|---|---|
| Casa de Briney 17.0 | 0.19 (16, 51) | 76.49 Petalburg |
| Mossdeep 76.30 | 0.6 (5, 31) | 76.57 Mossdeep |
| Rota 12 76.19 | 76.17 (11, 41) | 76.45 Lavender |
| Cinnabar 76.29 | 37.8 (7, 15) | 76.47 Cinnabar |
| Pallet 76.38 | 37.0 (18, 24) | 76.41 Pallet |
| Rota 19 76.39 | 37.37 (4, 16) | 76.46 Fuchsia |
| Deoxys 98.32 | 24.4 (31, 15) | Continue no túnel Rusturf |

O teste de compatibilidade usa os arquivos originais dos lotes 3, 4 e 6 e os controles após Continue. Em cada uma das oito gravações por edição, o verificador confere os dois slots da bateria, a cópia anterior, a posição ativa, a identidade e a ordem dos membros da equipe, as 24 insígnias e o conteúdo dos cinco bolsos. Cada ZIP contém os relatórios, as capturas originais e as novas baterias de teste. Use cópias separadas da sua partida pessoal.

## Reprodução

Base [#387](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/387), commit `47732024`. O teste lê a camada `gen1-4-duplas-galactic` a partir de `roms/` e compara os hashes com os das provas. A verificação continua disponível quando novas camadas reversíveis forem publicadas.

| Gen 1–4 | SHA-256 da ROM usada no mGBA |
|---|---|
| Normal | `a8d264d82d431a97f06a706cc325b1c6ca474558c41da6f090ff4d9cb052de70` |
| Hard | `df8927e0c3009df6fd669bb39e94b8815bfe1c2629982cb27962aa3fe86f82a3` |

Na raiz do repositório, com Python 3 e Pillow, confira a planilha e os testes de regressão sem abrir o emulador.

```sh
python3 Aqui/mapas-385/consolidar.py
python3 Aqui/mapas-385/test_consolidar.py -v
python3 tools/hoenn/gen1_4_stability.py
python3 tools/hoenn/gen1_4_downloads.py
```

Para repetir o campo, use uma cópia do projeto com as ROMs acima, o compilador C e a biblioteca de desenvolvimento do mGBA 0.10.5. Os passos de empacotamento e `--gravar` substituem apenas as provas locais e a planilha. O relógio do emulador pode variar as imagens, as baterias e a primeira porta acessível. Confira as divergências antes de atualizar as referências.

```sh
set -e
m=Aqui/mapas-385
out=$(mktemp -d)
cc -O2 -shared -fPIC Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$out/campo.so"
for ed in Normal Hard
do
    python3 "$m/portas_atuais.py" "$out/campo.so" "$ed" "$out"
    python3 "$m/condicionais.py" "$out/campo.so" "$ed" "$out"
    d="$out/legado/$ed"
    python3 "$m/legado.py" "$out/campo.so" "$ed" "$d"
    python3 "$m/empacotar.py" "$out" "$ed"
    python3 tools/antes_depois.py "$m/$ed.png" --par "$d/17.0-inicio.png" "$d/17.0-saida.png" --par "$d/17.0-porto.png" "$d/17.0-final.png"
done
python3 "$m/consolidar.py" --gravar
python3 "$m/test_consolidar.py" -v
```
