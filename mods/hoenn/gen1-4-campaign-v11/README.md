# Campanha Gen 1–4 · Normal e Hard · geometria 11

[Escolher uma edição no player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/) · [Manifesto da distribuição](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) · [Hashes das bases, patches e provas](validation.json)

A atualização reúne a costa e a campanha do #178, as travas dos ginásios, a loja de EVs e IVs de Dewford, os quatro duelos nos portos e os reencontros com 19, 20 e 21 insígnias. Inclui a correção das 28 equipes do #183. A pista de Eren indica a passagem lateral no primeiro andar da Victory Road de Hoenn. Heatran fica em Fiery Path. Moon-Dream e Gratitude mantêm as entradas atuais.

| Edição | SHA-256 da ROM desta entrega | Provas no mGBA |
| --- | --- | --- |
| [Normal](Normal.bps) | `23529bf3deba96c9da1dc1ab6fa661c519ef559836385fa8b7786f8a44d2afd3` | [Normal-native.json](Normal-native.json) |
| [Hard](Hard.bps) | `68e4007bccc5d06e83fde5de9678879ae54e6b2818727bc3c427857bc3def314` | [Hard-native.json](Hard-native.json) |

## Continuar uma partida

Guarde uma cópia do arquivo de bateria `.sav` antes de atualizar. Abra a mesma edição e use **Continue** pelo menu do jogo. Salve dentro do jogo após a conversão. Um estado instantâneo do emulador pode restaurar código ou posições da ROM anterior.

O primeiro Continue verifica 2.194 posições antigas de Lavender. A tabela cobre 1.836 casas de Surf removidas, 355 isoladas em enseadas e três casas agora ocupadas por nadadores. A rotina também atualiza os eventos dos seis mapas dos nadadores. Saves anteriores à geometria 10 mantêm a migração dos recortes antigos. A montagem rejeita intervalos sobrepostos, destinos secos e resgates encadeados. [Tabela de origem do #180](../../../Aqui/provas-gen1-4/ia3/lavender-v10/) · [Rotina de migração](lavender.s)

Na candidata experimental do #174, vencer no porto podia sobrescrever o estágio de Porygon. A atualização preserva a vitória e reabre o capítulo. Só uma bateria anterior à vitória permite recuperar a etapa exata que se perdeu.

## O que foi verificado

Cada relatório reúne 13 grupos de testes no mesmo SHA-256. Por edição, foram reabertas 15 baterias de geometria 10 e três de geometria 9. Cada caso passou por SAVE e segundo Continue, com comparação dos 872 bytes de flags e da posição. Os testes de campo incluem os dois níveis do Atlas, 336 passos no corredor sul, os três nadadores, o porto, as divisas, os barcos e as duas chegadas a Four Island. As conexões, as saídas fixas e os terrenos dos 2.047 mapas coincidem com a base de interiores do #184.

A AREA do #185 mostra 29 marcadores para cada uma das duas espécies de Lavender. A tela aponta para água em (75, 60). O mGBA encontrou Wailmer ou Wailord no local nas três fases. A revisão das câmaras cobriu o retorno de saves antigos, os bloqueios e as capturas. Também foram exercitados Matt, a Good Rod, Porygon, os quatro portos e o treino de IVs com reprodução de Phione.

As provas usam o mGBA sem espera entre quadros. Cópias descartáveis receberam posições, insígnias, itens ou atributos para isolar encontros e condições de história. A validação cobre esses percursos. A nova chegada marítima às câmaras de Lavender e o balanceamento da campanha completa seguem em etapas próprias.

## Reprodução a partir do #161

Os BPS desta pasta exigem o download **antigo do #161 da mesma edição**. Para jogar após a publicação, o player e o botão Baixar já entregam o resultado. O montador confere SHA-256 e recusa sobrescrever arquivos.

```sh
p=mods/hoenn/gen1-4-campaign-v11
python "$p/build.py" Normal antigo/Pokemon-Journey-Gen1-4-Normal.gba Normal.gba
python "$p/build.py" Hard antigo/Pokemon-Journey-Gen1-4-Hard.gba Hard.gba
```

Para refazer a composição sobre os lotes anteriores, use Python 3.11+, Pillow e GNU Arm binutils no PATH e acrescente `--rebuild` com novo caminho de saída. A composição autentica a campanha do #183, os interiores do #184, a AREA do #185 e a pista do #187 antes de aplicar a migração. A instalação BPS e a remontagem produziram arquivos idênticos.

Para repetir os testes, use o [bridge do mGBA](../../../tools/rom_hacks/mgba_bridge.c) e um diretório temporário. A execução registrada fixou o relógio em 1796212800000 ms. O script reconstrói as bases de comparação e gera uma bateria experimental do #174 em diretório temporário.

```sh
sed 's/core->reset(core);/core->rtc.override=RTC_FIXED; core->rtc.value=1796212800000LL; core->reset(core);/' tools/rom_hacks/mgba_bridge.c > /tmp/bridge-v11.c
gcc -shared -fPIC -O2 /tmp/bridge-v11.c -o /tmp/bridge-v11.so -lmgba
for e in Normal Hard; do
    python "$p/validate.py" "$e" "antigo/Pokemon-Journey-Gen1-4-$e.gba" /tmp/bridge-v11.so "/tmp/$e-v11.json"
done
```

A distribuição verifica o #161 antes de aplicar os BPS às duas Gen 1–4. O player seleciona o [mapa de Lavender](../lavender-coast-cut/mapa.png) por edição. A [prova de navegador](../versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) registra a ROM aberta, os bytes de Baixar e o mapa escolhido. Após o merge, o Pages repete o teste na URL pública.
