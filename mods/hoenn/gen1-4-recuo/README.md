# Recuo do terminal de Cinnabar e caminhos de Hoenn

[ROMs](../../../roms/README.md) · [Manifesto](manifest.json) · [Provas e mapas completos](../../../Aqui/provas-ia2-gen1-4/recuo/README.md) · [Testes](../../../tools/hoenn/test_gen1_4_recuo.py)

Aplicar depois de [Lavender Norte](../gen1-4-lavender-norte/README.md) do #256. Os downloads já incluem esta etapa. Para jogar, guarde uma cópia da bateria e use Continue. Estados instantâneos do emulador guardam código e terreno da versão anterior.

| Edição | Base #256 | SHA-256 da ROM desta etapa |
| --- | --- | --- |
| [Normal](Normal.bps) | `a8fa108f` | `290090350640c2a66e2551fe6910588e1d04ff30b66d2bf967d1bb196333a9ee` |
| [Hard](Hard.bps) | `5ce7c5d7` | `10b0f95a718dbdace436ee6dd06f082d9ac45d81e592351fe2b6a3431af3fdda` |

## Limites da alteração

- **37.8, Cinnabar.** Volta a haver água em x=4 de y=11 a 15. O canto do telhado, a parede e a ponta do tablado começam em x=5. A porta fica em (7,14), a rampa em x=9–10 e a borda direita na mesma posição. Uma simples redução deixava meia janela na parede. O metatile `0x3ED` agora combina a moldura com o lado esquerdo da janela. O teste percorre os 2.048 mapas e exige que só (5,13) deste terminal use a peça desse banco.
- **0.19, Rota 104.** A vista fora da grade usava mar mesmo ao lado da mata. [borda.s](borda.s) escolhe a borda conforme a fileira e o lado apenas para o layout `0x092DF210` e apenas na rotina das casas indefinidas. O desvio em `0x151988` chama os 128 bytes em `[0x4F3500,0x4F3580)`. Preserva os blocos reais, colisões e conexões, inclusive o mar do lado oeste e a saída sul.
- **0.30 e 0.38, Rotas 115 e 123.** Onze alterações na grade abrem cinco passagens e terminam o desenho das extremidades. Os saltos adjacentes continuam utilizáveis. [montar.py](montar.py) exige os valores anteriores em cada endereço. Conferir os percursos nos dois sentidos sempre que mudar o terreno.

## SAVE e Continue

O desvio em `0x151292` chama [continue.s](continue.s) em `[0x4F3700,0x4F3852)`. Reservar até antes de `0x4F3900`. A rotina entrega o controle ao #256 em `0x4F3600`, que continua a cadeia anterior. A versão de geometria continua v13.

Uma bateria em 37.8, (4,15), pode ter o personagem **a pé ou em Surf** no mesmo bloco antigo `0xF3F8`. Antes de mexer, conferir o bloco central e as duas cópias do objeto do jogador. Só o pedestre muda para (5,15) e recebe uma nova janela de terreno. Em Surf, o personagem continua em (4,15). Dez registros substituem o terminador de Fallarbor a partir de `0x4F2F60`. A tabela passa a ter 304 entradas e termina antes de `0x4F2FB2`, sem alcançar a grade em `0x4F3000`. Os onze blocos das duas rotas têm uma tabela própria no fim da rotina. Atualizar apenas valores antigos coincidentes na janela de 15 × 14.

## Montagem pela raiz do repositório

Usar Python 3, GNU Arm Embedded Binutils e um clone com o commit do #256. O instalador verifica os hashes, recompõe as diferenças e inverte cada edição até obter a base exata. O player compara o resultado com os dois downloads.

```bash
set -eu
tmp=$(mktemp -d)
mkdir "$tmp/base"
pack=mods/hoenn/gen1-4-recuo
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    git show "1d7b7f4706acf5b8beb29659a09ccdce6379845f:roms/$n" > "$tmp/base/$n"
done
python3 "$pack/montar.py" "$tmp/base" "$tmp/saida"
for ed in Normal Hard; do
    n=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "roms/$n" "$tmp/saida/$n"
    cmp "$pack/$ed.bps" "$tmp/saida/$ed.bps"
done
cmp "$pack/manifest.json" "$tmp/saida/manifest.json"
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4*.py'
```
