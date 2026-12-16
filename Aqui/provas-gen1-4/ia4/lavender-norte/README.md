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
