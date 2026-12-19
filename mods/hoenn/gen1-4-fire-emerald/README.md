# Pokémon Fire Emerald · Normal e Hard da Gen 1–4

![Tela de abertura no mGBA](tela.png)

Aperte **A** ou **START** para abrir o menu. **SELECT** sozinho deixa a tela como está. O botão continua disponível na partida. A escolha de cidade e de protagonista continua no início de Novo Jogo.

## Quem entrega a Good Rod

Depois de escolher o inicial, fale com a família na sala de casa. O professor encerra a visita ou a conversa no laboratório sem entregar a vara.

| Casa | Entrega | Como o jogo identifica o responsável |
|---|---|---|
| Pallet | Pai | O personagem à esquerda da mesa já verifica a cidade inicial. |
| Littleroot | Mãe | Não há pai nessa sala. A conversa com Norman no ginásio continua o roteiro de Wally. |
| Origens 2, 7, 8, 10, 19, 21, 22, 29 e 31 | Pai | A tabela de parentes identifica o pai. |
| Demais 20 casas | Pai | O objeto do pai está no mapa, fora da lista de parentes que distribuem HMs. A conversa confere a origem do jogador. |

A vara recebida em uma versão anterior permanece com o jogador. As verificações de mochila, PC, pescadores e espaço livre continuam valendo. A distribuição de Surf, Dive e Waterfall permanece com os mesmos familiares.

O #288 chamou a entrega ao terminar a cena do professor. O #293 tratou os laboratórios, mas manteve essa chamada na visita e classificou os 21 pais adicionados aos mapas como visitantes. A nova montagem restaura a saída da cena em `0x3E887A`, distingue a fala do pai da fala da mãe e mantém os dois marcadores de entrega `0xE3` e `0x1173`. O [projeto do Porymap](../../../Porymap/README.md) muda somente os endereços de script de 20 pais em `map.json` e `scripts.inc`. Nenhum personagem ou bloco mudou de lugar.

## Abertura

O [código da tela](titulo.c) usa o logotipo e os sprites do cartucho para o confronto de Mega Charizard X e Rayquaza shiny na forma comum. O cenário de fogo e tempestade foi gerado para esta tela. O jogo monta a imagem em modo 4, desenha os feixes e pulsa a cor de PRESS START. A alteração é local à abertura. A música, a transição de menu e os atalhos de manutenção usam as rotinas do jogo.

Os scripts de origem começam em `0x472600`. O título compilado ocupa 21.264 bytes a partir de `0x472800`. A montagem recusa outra base ou dados já ocupados. A versão anterior está no [#293](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/293).

## Verificação

[Provas das duas edições](provas.zip) · [Manifesto de arquivos e patches reversíveis](manifest.json)

- Cada edição tem 132 interações em 31 casas no mGBA. A bateria de teste prepara origem, posição e inventário. A conversa usa o evento real do mapa. Os registros cobrem a tentativa antes do inicial, os parentes sem a vara, a entrega e a repetição.
- Em Pallet, a regressão agora confere a água que o #293 restaurou em (11–17, 25), o piso em (18, 25) e o canal em x=10. As 32 áreas amostradas mantêm o terreno e as conexões do #293 nas duas edições.
- Nos laboratórios, o teste começa no evento depois da escolha do inicial, com e sem vara prévia. O estado da vara permanece igual até o jogador falar em casa.
- Cinco partidas por edição usam apenas os controles desde a inicialização. As origens 2, 10 e 18 incluem os quatro protagonistas. Os registros guardam a tela após SELECT, a mochila depois do professor e do pai, a bateria e a retomada com Continue.

### Reproduzir

Execute na raiz. Use uma pasta com as duas ROMs do #293 como `BASE`. Para recompilar o título, use Pillow e a cadeia GNU Arm Embedded. O binário já está incluído para montagem em ambientes sem compilador.

```bash
set -e
p=mods/hoenn/gen1-4-fire-emerald
out=$(mktemp -d)
python3 "$p/compilar.py" "$BASE/Pokemon-Journey-Gen1-4-Normal.gba"
python3 "$p/montar.py" "$BASE" "$out"
python3 tools/porymap/migrar.py --roms "$out" conferir
python3 tools/hoenn/gen1_4_downloads.py
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_fire_emerald.py'
```

Para a bateria no mGBA, defina `LIB` com o caminho da biblioteca de testes da campanha.

```bash
for ed in Normal Hard; do
    python3 "$p/provar.py" "$LIB" "$out" "$out/provas" "$ed"
    python3 "$p/laboratorios.py" "$LIB" "$out" "$out/provas" "$ed"
    for caso in '2 1' '2 3' '10 4' '18 1' '18 2'; do
        python3 "$p/partida.py" "$LIB" Aqui/ia6-kanto/quatro-aberturas/Normal.zip "$out" "$out/provas" "$ed" $caso
    done
done
```
