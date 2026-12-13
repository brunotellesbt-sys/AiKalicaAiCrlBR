# Gen 1–4 · Harden na criação de Metapod

Um Metapod gerado diretamente podia começar sem golpes. O ajuste dá **Harden com 30 PP** aos novos Metapod. Ele mantém os golpes aprendidos na evolução e preserva o conteúdo dos saves antigos.

**Para recuperar um Metapod já salvo sem golpes**, leve dois Tiny Mushrooms ao tutor de Two Island, selecione o Metapod e confirme Harden. Salve e reabra pelo menu Continue. O teste nas duas edições confirmou o pagamento e os 30 PP.

## Candidatas para a IA 1

Aplique o BPS da edição correspondente em uma cópia do [#221](../gen1-4-escadas-ligas/README.md). Guarde o save original. O [manifesto](manifest.json) contém os hashes completos.

| Edição | Entrada do #221 | SHA-256 da candidata |
| --- | --- | --- |
| [Normal](Normal.bps) | `a889b106` | `0d89b9380e7e3c9773acb4e93b54712ef6c55172f686d66ecd560c297c1f2366` |
| [Hard](Hard.bps) | `f2491fe4` | `9d591e7cd44e9af28d23dce6890b7e61072d943f05fe36b91bd3a14c8b64b3b1` |

A [rotina Thumb](iniciais.s) ocupa 64 bytes a partir de `0x081C6D2A` em `GiveBoxMonInitialMoveset`. Um golpe de nível zero entra na criação apenas quando está na primeira posição e a próxima já é o fim da tabela. A busca de duplicatas percorre os espaços ocupados em ordem inversa. A rotina original continua deslocando os quatro golpes e preenchendo os PP. O código também preserva a entrada em `0x081C6D2C` usada pelo deslocamento.

O [gerador](iniciais.py) valida o hash do #221 e da função completa. A tabela de golpes, os mapas e os eventos permanecem iguais. O ajuste se aplica à criação de Pokémon pelo jogador e pelo jogo. As equipes com golpes manuais continuam usando seus conjuntos próprios.

## Reprodução

A partir da raiz, defina `base221` como a pasta dos dois arquivos `Pokemon-Journey-Gen1-4-{Normal,Hard}.gba`. Use Python 3.11 ou superior. A comparação do código Thumb precisa do GNU binutils para ARM.

```bash
m=mods/hoenn/gen1-4-golpes-iniciais
d=$(mktemp -d)
python3 -S "$m/iniciais.py" "$base221" "$d/candidatas"
for file in Normal.bps Hard.bps manifest.json
do
    cmp "$d/candidatas/$file" "$m/$file" || exit 1
done
arm-none-eabi-as "$m/iniciais.s" -o "$d/rotina.o"
arm-none-eabi-objcopy -j .text -O binary "$d/rotina.o" "$d/rotina.bin"
PYTHONPATH="$m" python3 -S -c 'from iniciais import CODE; import sys; assert open(sys.argv[1],"rb").read()==CODE' "$d/rotina.bin"
```

[Resultados no mGBA, oito saves e procedimento completo](../../../Aqui/ia5-camaras-e-treino/golpes/torneio/README.md)
