# Pesca na Gen 1–4

[Comparações no mGBA](../../../docs/design/pesca/README.md) · [ROMs](../../../roms/README.md) · [Somas dos arquivos e dos patches](manifest.json)

O toque em **A** durante **Oh! A bite!** agora confirma a fisgada nas três varas. O jogo pode pedir A novamente para avançar o texto. Continuam valendo o sorteio inicial da mordida, o cancelamento durante os pontinhos e as regras de batalha e captura.

## Alteração

Na versão do #354, a Old Rod aceitava 35 leituras, a Good Rod 32 e a Super Rod 29. Mesmo com o toque aceito, o estado 10 podia reiniciar a sequência de pontinhos e pedir outra resposta. Quem apertava uma vez perdia o peixe quando o prazo da próxima mordida acabava.

A etapa `gen1-4-pesca` vem após `gen1-4-retorno-mirage`. Os quatro bytes alterados por edição ficam em `Fishing_WaitForA`. O contador aumenta antes do teste de expiração. O limite 121 deixa **120 leituras** de A, cerca de dois segundos em velocidade normal.

| Posição no arquivo | Uso | Antes | Agora |
| --- | --- | --- | --- |
| `0x153088` | Super Rod | 30 | 121 |
| `0x1530C4` | Old Rod | 36 | 121 |
| `0x1530C6` | Good Rod | 33 | 121 |
| `0x1530BC` | Próximo estado após A | 10, verificar repetições | 11, fisgar |

O botão continua dependendo de uma nova pressão. Os dados de encontros, mapas e saves permanecem intactos.

## Testes em mGBA

[Normal](provas/Normal.zip) · [Hard](provas/Hard.zip)

Cada ZIP inclui `medidas.json`, imagens originais e a bateria após a captura. A prova usa a bateria de Surf da foz, mapa 96.7, posição (23,15). Prepara na memória de teste a vara em SELECT, itens, Pokédex, insígnias, repelente e velocidade do texto. O jogo decide se há mordida. A partir do lançamento, o teste acompanha a tarefa de pesca em memória e envia comandos pelo controle. A espécie e a quantidade de lançamentos podem variar.

- A contagem começa no estado 7, antes da primeira leitura. Com cada vara, A durante um quadro nos deslocamentos 0, 1, 60 e 119 abriu o menu de batalha. No deslocamento 120 o peixe escapou. No #354, já escapava no 60.
- Com a Super Rod, o teste de 16 quadros seleciona uma tentativa em que o mínimo sorteado era de duas ou mais rodadas. Antes, houve outra mordida e perda por falta de resposta. Agora, um toque bastou.
- O teste de 60 quadros com a Super Rod faz a captura, salva e usa Continue. Confere a espécie na Pokédex e a posição no mapa nas duas edições. A medição cobre os comandos no mGBA. A latência da tela do celular depende do aparelho.

## Reproduzir a partir do #354

Execute na raiz do repositório, com Python, Pillow, compilador C e libmgba instalados. A primeira parte extrai as duas bases em diretório temporário. A montagem rejeita entradas com soma divergente e confere o BPS nos dois sentidos.

```bash
set -e
tmp=$(mktemp -d)
mod=mods/hoenn/gen1-4-pesca
mkdir "$tmp/base"
for ed in Normal Hard
do
  nome="Pokemon-Journey-Gen1-4-$ed.gba"
  git show "db0b573803a5ba1ce4578a78eb1cec2e9e373538:roms/$nome" > "$tmp/base/$nome"
done
python "$mod/montar.py" "$tmp/base" "$tmp/saida"
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard
do
  nome="Pokemon-Journey-Gen1-4-$ed.gba"
  cmp "$tmp/saida/roms/$nome" "roms/$nome"
  python "$mod/provar.py" "$tmp/mgba.so" "$tmp/base" "$ed" "$tmp/provas"
  p="$tmp/provas/$ed"
  python tools/antes_depois.py "$tmp/$ed.png" \
    --par "$p/parent/711-16/resposta.png" "$p/rom/711-16/resposta.png" \
    --par "$p/parent/711-60/antes-do-toque.png" "$p/rom/711-60/antes-do-toque.png"
done
python -m unittest discover -s tools/hoenn -p 'test_gen1_4_pesca.py'
python tools/hoenn/gen1_4_downloads.py
python tools/hoenn/gen1_4_stability.py
(cd roms && sha256sum -c SHA256SUMS)
```
