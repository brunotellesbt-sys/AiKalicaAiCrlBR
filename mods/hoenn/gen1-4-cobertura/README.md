# Ever Grande • prédio de Steven

[Antes e depois](../../../docs/design/ever-grande-steven/README.md) · [Provas Normal](provas/Normal.zip) · [Provas Hard](provas/Hard.zip) · [Manifesto e hashes](manifest.json) · [Aviso #328](../../../AVISO-EVER-GRANDE.txt)

Entre pela porta à esquerda do Poké Mart, junto ao ginásio. Suba pela escada do fundo. No 2º e no 3º, a escada à esquerda sobe e a da direita desce. Em Mossdeep, a moradora da antiga casa indica o novo endereço. Use **Continue** com o save do jogo para carregar a planta atual.

| Andar | Mapa | Planta | Moradores e condições |
|---|---|---|---|
| 1º | 86.0 | J475 | A família da casa junto ao ginásio entrega um Full Restore uma vez (0x1B3E). |
| 2º | 86.1 | J476 | A família da antiga casa da direita entrega um Max Revive uma vez (0x1B3F). |
| 3º | 96.96 | J477 | Uma família reclama da música de Steven e dos pratos que tremem com o baixo. Sem prêmio. |
| 4º | 96.97 | J478 | Cobertura com a mãe de Steven, coleção de pedras, sala com sofás e janelas altas. Steven aceita revanche após a vitória no ginásio (0x1042). |

A Poké Ball na cobertura segue o desbloqueio original após a Liga (0xB5A). Contém um **Beldum shiny de nível 5, Adamant, com os seis IVs em 31**. Se a equipe estiver cheia, ele vai para o PC. Se o jogador recusar ou se as caixas também estiverem cheias, a bola fica disponível. A flag 0x12A preserva uma retirada anterior em Mossdeep. O jogo já dá Dive no início. A visita pendente do Centro Espacial pode terminar na antiga casa ou na cobertura sem dar outra cópia.

## Integração com o #332

A base é o par de `bba40f1`. J9 mantém as portas 4 (14,48) e 5 (21,48). A segunda continua ligada ao Mart 96.95, J63. A primeira mantém os endereços dos dois interiores antigos e usa escadas permanentes. As plantas próprias deixam J59 e J60 intactos para as outras cidades. A tabela do grupo 96 em 0x153F000 agora inclui 96.96 e 96.97. A faixa reservada para código e dados da cobertura vai de 0x1547500 até 0x1549000 exclusivo. A adaptação do Continue usa 0x51FD10 e dá prioridade a viagens já agendadas pelo jogo.

O teste de contagem do Porymap ficou em 2.112 mapas quando o #332 acrescentou o Mart. Com a loja e os dois novos andares há 2.115 mapas e 1.743 plantas ativas. O [teste de Ever Grande](../../../tools/porymap/test_campanha.py) verifica também os destinos das duas portas e das escadas nas duas edições. O projeto exportado tem 11.663 arquivos e 10.529 eventos.

## Reprodução

Na raiz, use Python com Pillow, o compilador ARM do projeto e as ferramentas GNU arm-none-eabi. A montagem em [montar.py](montar.py) instala os eventos, passa as cinco grades pelo Porymap 6.3.1 e compara o projeto salvo com a reexportação das ROMs. O diretório de saída deve ser novo.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
mod=mods/hoenn/gen1-4-cobertura
tmp=$(mktemp -d)
mkdir "$tmp/base"
for ed in Normal Hard; do
    file="Pokemon-Journey-Gen1-4-$ed.gba"
    git show "bba40f1:roms/$file" > "$tmp/base/$file"
done
git show bba40f1:roms/SHA256SUMS > "$tmp/base/SHA256SUMS"
python3 "$mod/montar.py" "$tmp/base" "$tmp/build"
for ed in Normal Hard; do
    file="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "roms/$file" "$tmp/build/roms/$file"
done
python3 tools/porymap/testar.py
python3 tools/porymap/migrar.py conferir
PORYMAP_CTRL_S=1 python3 -m unittest discover -s tools/porymap -v
```

Para repetir os seis cenários de cada edição com libmgba e os cabeçalhos de desenvolvimento, mantenha as variáveis acima. O teste de salvamento real do editor em Linux usa Xvfb e xdotool.

```sh
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -o "$tmp/bridge.so" -lmgba
for ed in Normal Hard; do
    for mode in predio equipe pc cheio legado revanche; do
        python3 "$mod/provar.py" "$tmp/bridge.so" roms "$tmp/provas" "$ed" "$mode"
    done
done
```

[provar.py](provar.py) prepara posições, progresso, equipe e caixas em cópias descartáveis da bateria de ensaio. A revanche usa a equipe de teste reforçada. Portas, escadas, diálogos, escolhas, batalha, salvamento e Continue usam comandos no emulador. [ler.s](ler.s) só roda na memória de teste e lê os campos do Pokémon pelas funções do jogo. Em `equipe` e `pc`, cada `resultado.json` registra espécie, brilho, natureza e os seis IVs antes e depois do Continue. O valor esperado é `[374, 1, 3, 31, 31, 31, 31, 31, 31]`. O cenário `legado` também verifica as duas situações em que Steven está em casa sem a Poké Ball, antes da Liga e após a retirada em Mossdeep. Cada ZIP reúne 61 capturas, cinco saves e seis relatórios.
