# Gen 1–4 · Repetir a entrega do Eon Ticket com espaço na bolsa

Aplique o BPS da edição à [campanha v11 do #188](../gen1-4-campaign-v11/README.md). Os arquivos são candidatos para integração pela IA 1. A distribuição pública permanece inalterada. [Resultados nas duas edições](../../../Aqui/ia5-camaras-e-treino/bilhetes/README.md) · [Manifesto completo](validation.json)

| Edição | SHA-256 da entrada v11 | SHA-256 da saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `23529bf3deba96c9da1dc1ab6fa661c519ef559836385fa8b7786f8a44d2afd3` | `6a1ed42d57ff00a18ef3a4f900df271115d7d07cf1d32cc34ac306e0ca87351e` |
| [Hard](Hard.bps) | `68e4007bccc5d06e83fde5de9678879ae54e6b2818727bc3c427857bc3def314` | `f206f4df241b1fa50d1d1b317584bcb2d78f2a1c77e0f165a59e0865abaea285` |

## Alteração

No script compartilhado por 17 referências ao atendente, a v11 executa `Std_ObtainItem` e logo depois ativa a autorização `0xBA9` e zera a pendência `0x403F`, inclusive quando o item não coube. O [montador](build.py) verifica o retorno em `VAR_RESULT`. Se o valor divergir de 1, o script mostra o aviso existente de bolsa cheia e termina sem consumir a entrega.

O script permanece nos 95 bytes de `0x39186D` a `0x3918CB`, com 91 bytes diferentes. A condição de `ShouldDistributeEonTicket` nesta versão lê a própria variável `0x403F`. A comparação direta e a nova ordem dos saltos liberam os onze bytes necessários para testar o resultado. A entrada do atendente, o tratamento de Wonder Card, a verificação de posse e o bloqueio por autorização já concedida foram preservados. O montador exige os hashes da campanha v11 e recusa uma base de outra edição.

Na integração em fonte, em `CableClub_EventScript_DistributeEonTicket`, desvie para a mensagem de bolsa cheia quando `giveitem ITEM_EON_TICKET` falhar, antes de marcar a autorização e limpar a pendência. A alteração não concede bilhetes por conta própria, não cria um fornecedor novo e não altera a estrutura dos saves.

## Reprodução

Em um checkout completo, use Python 3, Pillow, compilador C e libmgba-dev. Defina `V11` como a pasta das duas ROMs do #188 e `PUBLIC161` como a pasta das duas ROMs históricas do #161. Para gerar apenas a candidata, basta o arquivo v11 da edição desejada. Para o teste completo, o programa de provas reconstrói a v11 a partir do #161, aplica o novo BPS, compara os hashes e cria os saves antigos em uma pasta temporária.

```bash
set -eu
tmp=$(mktemp -d)
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
  name="Pokemon-Journey-Gen1-4-$ed.gba"
  python3 mods/hoenn/gen1-4-eon-ticket/build.py "$ed" "$V11/$name" "$tmp/$ed.gba"
  python3 Aqui/ia5-camaras-e-treino/bilhetes/bilhetes.py "$ed" \
    "$PUBLIC161/$name" "$tmp/mgba.so" "$tmp/$ed.json"
done
```

Para isolar um percurso, use `--case eon`, `--case mossdeep` ou `--case rusturf` no comando de provas. A opção padrão executa os três. Use o Python sem otimização para manter as verificações dos testes.
