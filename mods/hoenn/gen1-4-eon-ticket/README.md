# Gen 1–4 · Recuperar o Eon Ticket em saves da v11

**Para recuperar uma entrega antiga**, libere uma vaga nos itens-chave e fale com o atendente no segundo andar do Centro Pokémon de Oldale. O jogo verifica se a viagem já estava autorizada, se a distribuição terminou e se a bolsa e o PC estão sem o bilhete. A reposição só fica disponível antes da apresentação no porto e se ainda não houve nocaute ou captura na ilha. [Casos atendidos e controles](../../../Aqui/ia5-camaras-e-treino/bilhetes/recuperacao.md)

**Escolha um único BPS de acordo com a sua base.** Se a ROM já contém a [integração do #191](../gen1-4-birth-island/README.md), use o patch incremental de 176 bytes. Para a [campanha v11 do #188](../gen1-4-campaign-v11/README.md), use o cumulativo da segunda tabela, que incorpora os PRs #189 e #190. As duas opções produzem os mesmos bytes por edição. A montagem do Pages compara os dois caminhos de atualização antes de publicar. [Manifesto com todos os hashes](recuperacao.json) · [Resultados e saves do mGBA](../../../Aqui/ia5-camaras-e-treino/bilhetes/recuperacao.md)

| Incremental | SHA-256 da entrada do #191 | Saída |
| --- | --- | --- |
| [Normal](Normal-apos-191.bps) | `a9f9812d95207714c2fc0573c3cde110db06e7c9b0c8df347c0c1dd5fa40106d` | `54ca28c8…` |
| [Hard](Hard-apos-191.bps) | `9ff986b97d1f5c51f82acea5975b755fcba1192763e64525080f8aae0550a348` | `ef22c538…` |

| Cumulativo | SHA-256 da entrada v11 | SHA-256 da saída |
| --- | --- | --- |
| [Normal](Normal-recuperacao.bps) | `23529bf3deba96c9da1dc1ab6fa661c519ef559836385fa8b7786f8a44d2afd3` | `54ca28c897e11b62724c665482c0795c1299ac417d6b6c01ece0d244cf1d8c66` |
| [Hard](Hard-recuperacao.bps) | `68e4007bccc5d06e83fde5de9678879ae54e6b2818727bc3c427857bc3def314` | `ef22c538eb43d292d6fb3f35b4260c2a7f2debd43bc50813c89058979c689784` |

O [montador](recover.py) aceita a v11 ou a candidata do #190 da mesma edição. Ele confere o SHA-256 antes da montagem e verifica o resultado. Se a base for a v11, aplica primeiro o BPS do #190. Em relação ao #190, a mudança ocupa uma chamada de cinco bytes em `0x39183F`, um ponteiro de quatro em `0x391874` e 117 bytes livres a partir de `0x1FF1340`. O limite exclusivo da reserva é `0x1FF1400`.

Para integrar em fonte, conserve a distribuição pendente do #189. Quando `0x403F` for zero, ofereça a reposição apenas com a permissão `0xBA9` ativa, as flags de apresentação `0x1AE`, nocaute `0x1C8` e captura `0x1C9` inativas e o item 728 ausente tanto na bolsa quanto no PC. Teste a condição na visibilidade do atendente e novamente na conversa antes de usar a entrega existente. Na recusa, mantenha o fluxo de Wonder Card. Não há mudança de formato do save, edição de mapas ou concessão automática ao abrir Continue.

## Reprodução da candidata atual

Use um checkout completo, Python 3 sem otimização, Pillow, compilador C e libmgba-dev. Defina `V11` como a pasta das duas ROMs Gen 1–4 do #188. O teste de viagens usa o save recuperado que acompanha o repositório para repetir os percursos a partir da mesma partida.

```bash
set -eu
tmp=$(mktemp -d)
provas=Aqui/ia5-camaras-e-treino/bilhetes
python3 "$provas/conferir.py"
cc -O2 -fPIC -shared tools/rom_hacks/mgba_bridge.c -o "$tmp/mgba.so" -lmgba
for ed in Normal Hard; do
  rom="$V11/Pokemon-Journey-Gen1-4-$ed.gba"
  python3 mods/hoenn/gen1-4-eon-ticket/recover.py "$ed" "$rom" "$tmp/$ed.gba"
  python3 "$provas/recuperar.py" "$ed" "$rom" "$tmp/mgba.so" "$tmp/recuperacao-$ed.json"
  python3 "$provas/viagens.py" "$ed" "$rom" "$tmp/mgba.so" "$tmp/viagens-$ed.json"
done
```

Para repetir o salvamento intermediário do #191 e a reposição, defina `VERSAO191` como a pasta das ROMs resultantes da integração da IA 1. Use a biblioteca e o diretório temporário do comando anterior.

```bash
for ed in Normal Hard; do
  rom="$VERSAO191/Pokemon-Journey-Gen1-4-$ed.gba"
  python3 "$provas/migrar.py" "$ed" "$rom" "$tmp/mgba.so" "$tmp/migracao-$ed.json"
done
```

## Histórico do #189 · Prevenção da perda com a bolsa cheia

Os BPS abaixo reproduzem apenas o ensaio inicial. Para a integração atual, escolha a tabela correspondente à sua base no início desta página.

Os patches originais usam a [campanha v11 do #188](../gen1-4-campaign-v11/README.md). [Resultados nas duas edições](../../../Aqui/ia5-camaras-e-treino/bilhetes/README.md) · [Manifesto completo](validation.json)

| Edição | SHA-256 da entrada v11 | SHA-256 da saída |
| --- | --- | --- |
| [Normal](Normal.bps) | `23529bf3deba96c9da1dc1ab6fa661c519ef559836385fa8b7786f8a44d2afd3` | `6a1ed42d57ff00a18ef3a4f900df271115d7d07cf1d32cc34ac306e0ca87351e` |
| [Hard](Hard.bps) | `68e4007bccc5d06e83fde5de9678879ae54e6b2818727bc3c427857bc3def314` | `f206f4df241b1fa50d1d1b317584bcb2d78f2a1c77e0f165a59e0865abaea285` |

### Alteração

No script compartilhado por 17 referências ao atendente, a v11 executa `Std_ObtainItem` e logo depois ativa a autorização `0xBA9` e zera a pendência `0x403F`, inclusive quando o item não coube. O [montador](build.py) verifica o retorno em `VAR_RESULT`. Se o valor divergir de 1, o script mostra o aviso existente de bolsa cheia e termina sem consumir a entrega.

O script permanece nos 95 bytes de `0x39186D` a `0x3918CB`, com 91 bytes diferentes. A condição de `ShouldDistributeEonTicket` nesta versão lê a própria variável `0x403F`. A comparação direta e a nova ordem dos saltos liberam os onze bytes necessários para testar o resultado. A entrada do atendente, o tratamento de Wonder Card, a verificação de posse e o bloqueio por autorização já concedida foram preservados. O montador exige os hashes da campanha v11 e recusa uma base de outra edição.

Na integração em fonte, em `CableClub_EventScript_DistributeEonTicket`, desvie para a mensagem de bolsa cheia quando `giveitem ITEM_EON_TICKET` falhar, antes de marcar a autorização e limpar a pendência. A alteração não concede bilhetes por conta própria, não cria um fornecedor novo e não altera a estrutura dos saves.

### Reprodução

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
