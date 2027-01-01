# Gen 1–4 · Passagens do aviso #403

> **Histórico do #404.** As saídas paralelas da 129 foram [retiradas por solicitação do autor](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/403#issuecomment-8272109445). As provas desta página descrevem somente aquela versão. Veja o [trajeto vigente](../../../docs/design/canal-unico/README.md).

[Guia visual](../../../docs/design/surf-403/README.md) · [Provas](../../../Aqui/estabilidade-b/surf-403/README.md) · [Grade](grade.tsv) · [Manifesto](manifest.json) · [Atlas](atlas.png)

Base `949922a0` do #402, após [mansao](../gen1-4-mansao/README.md). As ROMs mantêm 32 MiB. A alteração usa os mapas existentes e não reserva RAM. Os quatro patches BPS são específicos da edição e do sentido. Para voltar ao #402, use o sufixo `-volta`.

## Passagens conferidas

Coordenadas locais (x,y), origem em zero. As larguras contam casas úteis na divisa. O roteiro de campo usa uma faixa central nas entradas preservadas e todas as faixas nas reabertas.

| Origem | Destino | Largura | Referência |
|---|---|---:|---|
| Rota 6, 37.24 (0–8,39) | Vermilion, 37.5 (12–20,0) | 9 | Reaberta como no #276. A rua começa em x=22. |
| Canal de Celadon, 96.9 (51,56–65) | Vermilion (0,16–25) | 10 | Boca oeste preservada |
| Vermilion (16,38) | Vermilion (34,38) | 2 | Linhas 37 e 38 sob a ponta do terminal. Continuidade do #307. |
| Vermilion (47,21–23) | Rota 11, 37.29 (0,11–13) | 3 | Boca leste preservada |
| Rota 129, 0.44 (79,31–36) | 94.25 (0,7–12) | 6 | Saída leste do #356 |
| Rota 129 (48–78,39) | 94.62 (1–31,0) | 31 | Saída sul do #356, incluindo (51,39) ↔ (4,0) |
| 94.25 (1–6,28) | 94.62 (34–39,0) | 6 | Entrada independente no trecho norte da curva |

Os pedidos registrados para o porto e a junção da 90 não especificavam a interrupção dessas passagens. Foram mantidos os acessos à 128, à 130, ao Dive, à 91, ao sul e ao leste da curva. A antiga Rota 42 e o atalho da 128 para Ever Grande continuam fora desta edição.

## Por que a volta falhava

- Em J486 as pedras no norte e na altura dos faróis separavam áreas navegáveis. A ponta do terminal agora termina em y=36. Os três eventos em y=34, o barco em (34,32) e os dois faróis permanecem. A prova passa por (34,38) e contorna o barco.
- A rotina de Continue do #282 deslocava o jogador no norte e a do #308 o retirava da água sob o cais. A primeira agora respeita a ligação com a Rota 6 e renova toda a vista da cidade ao fim da migração. A segunda consulta a colisão do bloco atual. Limpar a vista cedo demais deixava listras e ressuscitava parte das colisões na retomada.
- J1546 mantém a passagem oeste para a 90 nas linhas 16–21 e recebe outra para a 129 nas linhas 7–12. Duas conexões sobrepostas na volta faziam o jogo escolher o vizinho errado. J1583 agora mede 41 × 8. A extensão oeste permite separar as duas entradas do norte. Em J1548, as últimas quatro linhas de fundo de mar, inteiramente atrás do recife de y=20, deram lugar à extensão. A grade navegável de J1548 é a mesma. As quatro tabelas espaciais, os índices de linha, a câmera, as ligações de retorno e o GPS acompanham o terreno.
- O Continue da 91 conserva a recuperação do #357. A 129 deixa de expulsar o jogador das duas novas saídas. Na última linha da antiga curva de 94.62, as posições que viraram recife acompanham o deslocamento de 33 colunas.

## Reprodução

Com Porymap 6.3.1, Python, Pillow e binutils ARM instalados, coloque as duas ROMs do #402 e o respectivo `Journey-Gen1-4.zip` na pasta BASE. Use uma pasta nova para SAIDA. A montagem exporta os mapas, aplica as 394 trocas de metatile via Porymap, recompõe as ROMs e compara a nova exportação ao projeto.

```sh
python3 mods/hoenn/gen1-4-surf-403/montar.py BASE SAIDA
python3 mods/hoenn/gen1-4-surf-403/provar.py /tmp/mgba.so BASE SAIDA/roms PROVAS
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_surf_403.py
python3 tools/porymap/migrar.py conferir
```

Use a biblioteca gerada por `tools/rom_hacks/mgba_bridge.c`. Para a próxima integração, reconstruir sobre o par comum, conferir `tools/stability/addresses.json` e preservar também os dois acessos em 96.7 da IA A. A revisão `0d30295c` do #401 altera o Continue em `0x51EE28`. Suas reservas declaradas são distintas das deste lote.
