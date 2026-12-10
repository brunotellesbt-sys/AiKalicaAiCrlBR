# IA 1 · Base comum das duas Gen 1–4

Em 10/12/2026, a IA 1 reproduziu os dois downloads do Pages a partir da campanha #155/#156 e dos BPS do #161. A base desta rodada inclui o merge do #168, em `dc4099f`. Os #167 e #168 já fornecem à integração os percursos iniciais aos terminais, os acessos do terceiro rival e o levantamento das casas da Good Rod. [Plano vigente](../PLANO-SEIS-IAS-GEN1-4.md) · [Percursos e interiores da IA 6](../ia6-kanto/primeira-rodada/README.md) · [Aberturas e casas](../ia6-kanto/aberturas-e-portos/README.md)

| Gen 1–4 | Campanha pública #161 | Candidata com costa e Atlas corrigidos |
| --- | --- | --- |
| Normal | `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` | `cb5e43dc0370621bed749b60bc256db178b71631e098b070c42be1d8ed39d7e5` |
| Hard | `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5` | `f2738c41be17624735c3417280dc5e119471e169bb2b67e101f716364a2dc526` |

## Ordem de integração

1. Partir da campanha pública do #161. Ela já contém o capítulo de Porygon, a migração v10 e o reparo de Matt. Aplicar a costa do #160 com os endereços do perfil `gen1-4-atlas-campaign`. Essa etapa gerou as duas candidatas acima.
2. Transpor o #162 sobre essa costa. O levantamento confirmou as 1.836 posições de Surf nos 19 mapas, as três posições dos nadadores e os 35 pixels previstos no Atlas. O comando abaixo exporta as coordenadas para a IA 3. A relação de mapas e os destinos previstos constam no relatório por edição.
3. Compor os layouts e eventos recebidos. A IA 3 entrega a migração dos saves de Lavender e a IA 5 atualiza as indicações AREA a partir do terreno final. Aplicar os eventos de campanha e as entregas de itens sobre as coordenadas definitivas e conferir seus requisitos regionais com os lotes das IAs 2, 4 e 6.
4. Homologar os dois hashes resultantes com os saves antigos e novos, os percursos de ida e volta, os combates e os itens afetados. Depois do aceite, montar o player e comparar Jogar e Baixar com o manifesto servido pelo Pages.

## Falha do Atlas e regressões

O #161 instalou 9.088 bytes de tiles em duas tabelas de 8.960 bytes. O excesso atingiu 128 bytes vizinhos em cada cópia, incluindo a paleta do mapa. Os quatro carregadores também conservaram o comprimento antigo. A prova no mGBA reproduziu a divergência já no primeiro endereço da paleta do menu (`0x05000000`) nos dois downloads públicos.

A candidata restaura os vizinhos da campanha #155, compartilha a arte aprovada do #158 em um banco livre e carrega os 284 tiles. No mapa e na Pokédex, o teste abre cada tela pelos botões, lê a paleta e a memória de vídeo, amplia para 2× e volta a 1×. A imagem de 2× é comparada byte por byte com o recorte da arte aprovada para a posição observada. [Reprodução nativa](atlas_nativo.py) · [Reparo e patches](../../mods/hoenn/atlas-reef-seams/README.md)

Em cada edição, a auditoria comparou o terreno, as conexões e as saídas dos 2.047 mapas com a respectiva ROM pública. O mGBA verificou os cinco cascos na aproximação, na cidade e na volta, além da viagem de ida e volta à Frontier a partir de Hoenn, Kanto e Sevii. Também passaram as nove barreiras e os 408 passos nos desvios A/B/E, oito travessias de divisa, três saves v9 retomados duas vezes e a recuperação de Matt no save de 22 insígnias. [Resultados por edição](resultados.json)

## Reprodução

Com Python 3.11+, Pillow e o bridge de mGBA usado na campanha, execute a partir da raiz do repositório. O instalador confere os SHA-256 de entrada, patch e saída. A opção `--rebuild` recompila o mesmo perfil com GNU Arm GCC 12.2.1 e binutils 2.40. [Fontes do bridge](../../tools/rom_hacks/mgba_bridge.c)

```sh
edicao=Normal
rom="/tmp/Pokemon-Journey-Gen1-4-$edicao.gba"
python mods/hoenn/atlas-reef-seams/build.py "/tmp/publico/Pokemon-Journey-Gen1-4-$edicao.gba" "$rom"
python Aqui/integracao-ia1-pos-166/atlas_nativo.py "$edicao" /tmp/mgba-bridge.so "$rom" /tmp/atlas.json
python Aqui/integracao-ia1-pos-166/portos.py "$edicao" /tmp/mgba-bridge.so "$rom" /tmp/portos.json
python Aqui/integracao-ia1-pos-166/lavender.py "$edicao" "$rom" /tmp/lavender.json --coordenadas /tmp/lavender.tsv
```

Repetir com `edicao=Hard`. A lista de coordenadas é idêntica nas duas edições e tem SHA-256 `b494ca7068e7a6b372887b0553c1490ee0c1fd94a3f3159c59007560c083eb9c`. [Teste de rotas e saves](../../mods/hoenn/gen1-4-atlas-campaign/validate_routes.py) · [Teste de Matt](../../mods/hoenn/gen1-4-atlas-campaign/validate_matt.py) · [Auditoria dos mapas](../provas-gen1-4/ia3/fechamento/auditar_rom.py)


## Recebimento da loja de Dewford · #170

Sobre cada candidata costeira, a IA 1 integrou os 127 bytes alterados pela entrega da IA 5, autenticada no commit `e31cc9ca54c8d8f3898b2990fb40d6ba80f03d19`. O redirecionamento do treinador e o banco de código estão livres nas duas bases. A comparação integral também confere que o BPS da loja só escreve nessas duas regiões. [Entrega da IA 5](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/170) · [Quatro hashes de referência por edição e BPS](dewford.json)

| Edição com a costa, os dois reparos do Atlas e a loja | SHA-256 |
| --- | --- |
| Normal | `e4732652a605c07d565e69bd92d899f2c2949d123ab7326e01cd761376fa67e8` |
| Hard | `1efd12dd7a4bfb49b9215fc82cd9fddaac2915a292396a5fdcdf7a0966486fd3` |

Nos dois hashes, o teste da IA 5 percorreu o caminho do porto ao balcão e conferiu os 13 produtos, o cancelamento, a compra, o uso, os limites de 252 e 510 EVs e o SAVE/Continue. A IA 1 repetiu na mesma montagem o mapa e a Pokédex nos dois zooms, as rotas A/B/E, a recuperação v9 e o save de Matt. O #171 acrescenta os saves e as provas de travessia da IA 2 para o reteste dos mapas afetados pela rodada. [Provas de Dewford e da campanha](dewford-resultados.json) · [Entrega de percursos da IA 2](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/171)

Para reproduzir, use a pasta `mods/hoenn/gen1-4-dewford-training` do #170. O argumento `--pacote` também aceita esse diretório em outro checkout. O último argumento opcional executa os controles sobre a saída autenticada.

```sh
edicao=Normal
python Aqui/integracao-ia1-pos-166/dewford.py "$edicao" \
    "/tmp/publico/Pokemon-Journey-Gen1-4-$edicao.gba" "/tmp/Pokemon-Journey-Gen1-4-$edicao.gba" \
    "/tmp/Dewford-$edicao.gba" --mgba /tmp/mgba-bridge.so
```
