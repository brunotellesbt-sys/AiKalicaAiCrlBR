# IA B · Provas do travamento em divisas

[Antes e depois](../../docs/design/passagem-segura/README.md) · [Normal.zip](Normal.zip) · [Hard.zip](Hard.zip) · [Montagem](../../mods/hoenn/gen1-4-passagem-segura/README.md)

Cada ZIP inclui os registros do mGBA em três pastas.

- `base` contém a reprodução sobre #374. Em cinco trechos a memória temporária cresceu a cada mudança de mapa. Guardamos o quadro da primeira falha e outro após 300 quadros de espera.
- `candidato` contém as 30 trocas seguidas em cada uma das oito divisas na ROM entregue.
- `retorno` contém três sequências independentes com 30 travessias cada. Na quinta e na sexta, o jogador salva pelo menu, reinicia e carrega pelo Continue. As seis baterias por edição ficam junto aos registros, com o hash do arquivo salvo.

Cada JSON registra a ROM e a sequência de comandos. Em cada passo constam ação, grupo, número do mapa, x, y, Surf, controle livre e quantidade de buffers pendentes. A indicação de controle livre sozinha não comprova que o jogo respondeu. É preciso comparar destino e posição.

As baterias iniciais são as [de 24 insígnias](../provas-ia2-gen1-4/24-insignias/). O teste usa mGBA acelerado, posicionamento inicial e repelente. Depois da preparação, o direcional cruza a divisa. O teste evita interpretar uma conversa do telefone como travamento. Os saves de teste são descartáveis e devem ficar separados dos do jogador.

Para consultar as provas arquivadas, execute `PYTHONPATH=tools/hoenn python3 -m unittest test_gen1_4_passagem_segura`. Para repetir no mGBA, use Pillow e libmgba 0.10 na versão desta entrega. A execução a seguir escreve apenas em uma pasta temporária.

```sh
set -eu
out=$(mktemp -d)
mkdir "$out/base374"
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    name=Pokemon-Journey-Gen1-4-$ed.gba
    git show 7ffa99c2feb230c6e3621f1e48341ce2320aea31:roms/$name > "$out/base374/$name"
    for lote in base candidato retorno; do
        python3 Aqui/passagem-segura/verificar.py "$out/mgba.so" "$out/base374" roms "$out" "$ed" "$lote"
    done
done
```

O modo `empacotar` substitui os ZIPs de provas da edição indicada. Use-o somente após conferir os três lotes.
