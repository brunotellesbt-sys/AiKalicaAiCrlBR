# Lavender Port · 14 casas até a travessa

[Baixar as edições](../../../../roms/README.md) · [Montagem e hashes](../../../../mods/hoenn/gen1-4-lavender-norte/README.md) · [Saves, imagens e medições das duas edições](provas.zip)

| Antes, 28 casas | Depois, 14 casas |
| --- | --- |
| [![Porto completo antes](antes.png)](antes.png) | [![Porto completo depois](depois.png)](depois.png) |

Panoramas da Normal compostos a partir de telas do mGBA. Os dois da Hard ficam no arquivo de provas. A travessa horizontal fica na linha 28. O braço norte tem três casas de largura e ocupa as linhas 14 a 27. O restante do mapa, os dois níveis do porto, a balsa e os eventos mantêm as posições originais.

## Se você já tem uma partida

Guarde uma cópia do arquivo .sav e use **Continue** no menu do jogo. Quem estava a pé no trecho retirado volta à nova ponta, na mesma coluna. Se salvar usando Surf no mesmo lugar, continua na água. Um estado instantâneo do emulador pode carregar dados da ROM antiga. As provas usam a bateria gravada pelo jogo.

## Verificações no mGBA

Em cada edição, [porto.py](porto.py) parte de uma cópia da bateria de 24 insígnias, posiciona o jogador no início de cada caso e segue pelos controles. As gravações são feitas no menu. Cada retomada reabre o núcleo do emulador. Os nomes abaixo correspondem aos arquivos por edição em [provas.zip](provas.zip).

| Caso | Entrada do #255 | Resultado após duas retomadas na nova edição |
| --- | --- | --- |
| fim, teste, meio, borda | (4,0), (4,2), (5,7), (6,13) | A pé na mesma coluna em y=14 |
| madeira | (5,14) | A pé em (5,14) |
| surf, leste | (3,8), (7,1) | Na água, mesmas posições |
| norte | 90.2 em (4,7) | Na água, faixa sul atualizada |

Conferimos os blocos carregados, a locomoção antes do primeiro passo e as flags da campanha após salvar outra vez. No mesmo (4,2), os arquivos teste-antigo.sav e 4-mar.sav exigem respostas diferentes. Uma verificação só da coordenada falha nesse caso.

Nas três colunas, andamos 14 casas para o norte, usamos Surf, salvamos em y=2, reiniciamos e seguimos até y=0. Em x=4 há travessia para (5,7) do mapa 90.2, com outro SAVE e Continue. Em x=5–6 o limite norte continua fechado. Voltamos pela água e desembarcamos na ponta antes de retornar até y=28 em cada coluna. O [teste automatizado](../../../../tools/hoenn/test_gen1_4_lavender_norte.py) também recompõe a ROM anterior desfazendo apenas o corte, o desvio e a rotina.

## Como repetir

Após a [montagem](../../../../mods/hoenn/gen1-4-lavender-norte/README.md), na mesma sessão e com a biblioteca de desenvolvimento do mGBA e Pillow instaladas, execute na raiz do projeto.

```bash
h=Aqui/provas-gen1-4/ia4/lavender-norte
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$tmp/mgba.so"
export PYTHONPATH="$PWD/tools/hoenn:$PWD/$h/../camaras"
for ed in Normal Hard; do
  python3 "$h/porto.py" "$tmp/mgba.so" "$tmp/base" "$tmp/novo" "$tmp/porto" "$ed"
done
python3 "$h/estojo.py" "$tmp/novo" "$tmp/mgba.so" "$tmp/estojo"
python3 "$h/mapas.py" "$tmp/novo" "$tmp/mgba.so" "$tmp/mapas"
```

## Regressões na mesma montagem

[Arquivo de campo](regressoes.zip) · [Comandos](regressoes.sh) · [Controle automatizado](../../../../tools/hoenn/test_gen1_4_lavender_norte.py) · [Índice dos 166 mapas](../mapas/resumo.tsv)

As quantidades da tabela valem **por edição**. Os relatórios em JSON registram o SHA-256 da versão testada. Os casos de comparação incluem também os hashes dos arquivos anteriores.

| Pasta do arquivo | Resultado independente na Normal e na Hard |
| --- | --- |
| mapas | 166 IDs conferidos com a planilha. 139 portas recíprocas, 7 com condição preparada, 4 passagens específicas, 12 salas de Lost Cave e 4 de Dotted Hole. |
| ligas | 8 ginásios, 32 abordagens a três casas e 32 sondagens de alcance a seis casas. Vitória, insígnia, TM e retorno ao exterior após Continue. Mais 21 contatos nas laterais de plantas e 3 caminhos alternativos. |
| ginasios, estojo | 9 saves dos interiores antigos, incluindo (22,52) de Bugsy. As três páginas do cartão registraram 8/8, 8/8 e 8/8. Ambos os sentidos de navegação voltam à página esperada. |
| balsa | 4 protagonistas × 2 origens. Em cada perfil, duas visitas a Lavender intercaladas com Vermilion, One Island e Slateport. Recusa, chamada, partida e retorno do rival. |
| lunar | 29 saves, 4 portas, 6 colunas de Surf, ida e volta por Lavender, as duas ordens de Cresselia e Darkrai, acesso a Shaymin e verificação de AREA. |
| retomadas, travessias, portos | 18 retomadas e 18 travessias de Water Path. Três portos com ida e volta entre cais e água. |
| legado, costa, campo | 12 retomadas e 8 testes com os quatro protagonistas. 14 trajetos da costa e 6 de Fallarbor com 38 gravações de menu na montagem atual. |
| player | Jogar e Baixar com o mesmo hash da pasta roms no servidor de teste local. |

Os testes dos ginásios usam cópias com condições de acesso preparadas e atributos elevados, texto rápido e mGBA sem limite de quadros. Conferem posições, detecção, lutas e progressão. A dificuldade e uma campanha contínua desde o início ficam fora desta medição. O controle das condições das portas mantém o registro antes e depois da preparação. A comprovação de passagem pelos 166 IDs não equivale à inspeção visual de cada bloco.

Para repetir os testes nativos, use um clone com as revisões de referência e execute `bash Aqui/provas-gen1-4/ia4/lavender-norte/regressoes.sh "$tmp/campo"`. Para o player, use `python3 tools/hoenn/run_versions_browser.py` com Playwright e Chromium instalados. O relatório local em `mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/` deve ser guardado separadamente das provas históricas.

SHA-256 de [provas.zip](provas.zip) · `2d7120eb9fcb909c47d59ff133aa4e37e5f1f3bd0d5ed2ffd978d7e796cec6dd`

SHA-256 de [regressoes.zip](regressoes.zip) · `71f0ad4c1cb22a9d4de7f864b3e2f69a363fb7dd82eaaf8aeb4385e33436d6b0`
