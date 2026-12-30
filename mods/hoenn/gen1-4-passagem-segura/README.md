# Liberar memória na troca de gráficos de campo

Base do #374, camada `gen1-4-curvas-surf`. [SHA-256 e patches nos dois sentidos](manifest.json) · [Reprodução no mGBA](../../../Aqui/passagem-segura/README.md) · [Comparação](../../../docs/design/passagem-segura/README.md)

O jogo mantinha os buffers de descompressão de gráficos primários na fila usada por telas de carga. Em uma divisa contínua, a fila não era esvaziada. O contador de 16 bits em `0x02035B3C` crescia de zero até cinco. A memória se esgotava e até a leitura da posição podia ficar inconsistente. Os reparos de Celadon, da Rota 90 e de outros trechos já tratavam pares específicos.

A nova camada conserva esses adaptadores. Muda o ponteiro de saída em `0x477FD0` para a rotina Thumb de 84 bytes em `0x46F340`, antes da rotina de Continue em `0x46F400`. A montagem verifica a área e as assinaturas antes de escrever.

- Ao alternar os dois bancos de Kanto, os gráficos e paletas primários são idênticos. A cópia redundante é dispensada.
- Quando os gráficos realmente mudam, o tamanho vem do campo de formato do layout de chegada. A rotina nativa em `0x08150431` libera a memória ao terminar a transferência.
- Outros bancos seguem pelo carregador anterior. O mapa, os eventos, os blocos, os tilesets, a câmera, os dados do jogador e o formato dos saves permanecem iguais.

## Montagem a partir do #374

Use Python 3 e GNU binutils para ARM. Para reproduzir a montagem, aponte o primeiro argumento para os arquivos originais do #374 e o segundo para uma pasta vazia.

```sh
out=$(mktemp -d)
mkdir "$out/base"
for ed in Normal Hard; do
    name=Pokemon-Journey-Gen1-4-$ed.gba
    git show 7ffa99c2feb230c6e3621f1e48341ce2320aea31:roms/$name > "$out/base/$name"
done
python3 mods/hoenn/gen1-4-passagem-segura/montar.py "$out/base" "$out/final"
for ed in Normal Hard; do
    name=Pokemon-Journey-Gen1-4-$ed.gba
    cmp "$out/final/$name" "roms/$name"
done
```

O gerador verifica cada BPS em ambos os sentidos. O player aplica a camada depois de `gen1-4-curvas-surf`. A validação de estabilidade confere também o mapa, zoom e 1.972 fichas de treinador por edição. O projeto do Porymap permaneceu idêntico ao #374 e conferiu com os dois arquivos finais.
