# Gen 1–4 · Início da partida

[Como testar](../../../Aqui/alerta-visual-234/ia1/abertura/README.md) · [Downloads](../../../roms/README.md) · [SHA-256](manifest.json)

O professor continua perguntando BOY ou GIRL. O script lê a resposta com `checkplayergender` e carrega dois nomes nos buffers de texto do menu 0xC1. A primeira linha usa Red ou Leaf e a segunda, Brendan ou May. O jogo encaminha o índice original ao seletor de personagem e mantém o nome e a cidade independentes da escolha.

O descritor de J389 aponta para o de J97. A bolsa de Oak herda o desenho, a paleta, as dimensões e a animação da bolsa de Birch. A exportação do Porymap muda apenas `graphics/object_events/J389.png`.

A visita em casa chama o evento de presente do pai depois de o professor sair. Pallet chama a entrega depois da escolha de apelido. Littleroot faz isso no laboratório de Birch quando o jogador aceita ir ver o rival. Nessas duas cenas, o pai envia a vara. Os três caminhos consultam as marcas de entrega dos pescadores, a mochila e o PC. Se faltar espaço, vale a conversa original com o pai. Em Littleroot, Norman fica no ginásio de Petalburg.

## Reprodução

A reserva para os scripts vai de `0x46F000` a `0x46F3FF`. A entrada é o par do #287. Execute na raiz com Bash e Python 3.11 ou superior.

```bash
set -e
t=$(mktemp -d)
mkdir "$t/base"
for f in roms/Pokemon-Journey-Gen1-4-*.gba; do
    git show "e14537d8:$f" > "$t/base/$(basename "$f")"
done
python3 mods/hoenn/gen1-4-abertura/montar.py "$t/base" "$t/saida"
for f in roms/Pokemon-Journey-Gen1-4-*.gba; do
    cmp "$f" "$t/saida/$(basename "$f")"
done
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p test_gen1_4_abertura.py -v
```

Os patches `Normal.bps` e `Hard.bps` aplicam a versão. Os arquivos com sufixo `-volta` recuperam o par anterior. O player verifica o hash antes e depois de cada aplicação.
