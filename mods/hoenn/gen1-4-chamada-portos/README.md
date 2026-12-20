# Gen 1–4 · Chamada do rival nos portos

**[Portos e rival por insígnias](../../../docs/design/acabamento-portos/README.md)** · Gen 1–4 Normal `991a4699` e Hard `379f7668`. O procedimento do #243 abaixo é histórico. Na versão atual, fale diretamente com o rival no destino que o ginásio indicar. [Montagem](../gen1-4-acabamento-portos/README.md) · [Provas](../../../Aqui/ia6-kanto/acabamento-portos/README.md)

Os hashes abaixo são do #243. A campanha recebe em seguida a [praia de Moon-Dream](../gen1-4-lavender-lunar/README.md) e o [controle da Silph](../gen1-4-ocupacao-silph/README.md).

[Normal e Hard prontas](../../../roms/README.md) · [Provas de jogo](../../../Aqui/ia6-kanto/chamada-portos/README.md) · [Manifesto](manifest.json)

Aplique [Normal.bps](Normal.bps) ou [Hard.bps](Hard.bps) sobre a edição correspondente do [#240](../gen1-4-npc-117/manifest.json). O player monta essa etapa com `install` e compara os bytes com os arquivos de `roms/`. Guarde uma cópia do save e use Continue fora de batalha.

| Edição | Entrada | SHA-256 do arquivo jogável |
| --- | --- | --- |
| Normal | 30315563 | efda855c37a2b09c52efbdee3b2e1fd148923a93454ca3f5a541c1c71d5c1a02 |
| Hard | 1e27b76e | 672aa61a6009828f30d94163f229296f19fb3a46bcdf6164272b302d1d758045 |

## Como funciona

O jogo já reservava um objeto local por porto. O token `0x3EFD` agora mostra um atendente da cidade enquanto o campo está livre. A confirmação da viagem remove e repõe o mesmo objeto com a aparência do rival. O campo fica travado durante a visita. A recusa repõe o atendente, a batalha volta pelo mecanismo normal do jogo e a derrota mantém o retorno ao Centro Pokémon.

[porto.s](porto.s) recebe o herói escolhido pelo código original e usa o marcador temporário `0x6DCB` em `RESULT` só durante a criação do visitante. O script limpa o marcador no comando seguinte. A seleção de equipe, a identidade, a máscara das vitórias em SaveBlock2 + 0x9A e a liberação dos ginásios continuam a cargo do circuito original. O nome da pessoa convidada só fica disponível durante a visita.

A alteração cobre uma chamada Thumb em `0x4E8454`, quatro desvios nos endereços originais de interação e o bloco vazio a partir de `0x4EB600`. Preservar os endereços permite que objetos carregados de saves anteriores chamem o roteiro novo. A [regressão](../../../tools/hoenn/test_gen1_4_chamada_portos.py) desfaz os desvios e o bloco, exige a recuperação integral da base e remonta as duas saídas. Ela também verifica um único objeto por posição. Nenhum tile, passagem, evento nativo de outra cena ou campo permanente foi criado.

## Reproduzir

Na raiz do repositório, com Python 3 e GNU binutils para ARM, use uma pasta de saída vazia.

```sh
python3 -B mods/hoenn/gen1-4-chamada-portos/montar.py /tmp/par240 /tmp/portos238
python3 -BS tools/hoenn/test_gen1_4_chamada_portos.py
python3 -B tools/hoenn/gen1_4_downloads.py
python3 -B tools/hoenn/run_versions_browser.py
```

O teste offline usa o BPS e dispensa o montador ARM. A verificação de navegador requer o ambiente de Playwright do projeto. Para atualizar esta camada após outra mudança de ROM, preserve o novo par de entrada, regenere os patches, refaça as provas e compare as duas saídas com o player.
