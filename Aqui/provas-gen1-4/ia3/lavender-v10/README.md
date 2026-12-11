# Lavender · migração dos saves e acessos marítimos da Gen 1–4

Um save anterior ao corte do #162 podia carregar atrás dos recifes. Duas enseadas de `JourneyAtlasScene016` também perderam as saídas, embora seus tiles continuassem desenhados. A migração v11 leva o jogador a água navegável e permite continuar a viagem. As duas imagens abaixo são capturas do Atlas aberto pelo menu na candidata Normal. A Hard produziu os mesmos pixels. [Atlas 1×](atlas-1x.png) · [Atlas 2×](atlas-2x.png)

## Quais posições mudam

| Posição antes do corte | Casas | Recuperação no primeiro Continue |
| --- | ---: | --- |
| Três faixas de Surf do #162 | 1.836 em 19 mapas | 432 chegam a Sea137 (4, 3), 493 a Scene021 (49, 6) e 911 a Sea095 (28, 2). |
| Duas enseadas de Scene016 | 355 | Os componentes de 25 e 330 casas incluem água e terra. Ambos chegam a Sea137 (4, 3). |
| Casa ocupada por um dos três nadadores transferidos | 3 | O jogador reaparece ao lado do nadador, fora da linha de visão. |

As conexões recíprocas das ROMs v10 determinam os destinos das faixas. Para as enseadas, a busca na fonte pós-corte percorreu todas as casas sem colisão, inclusive as secas, e conferiu todas as saídas de borda. O gerador compara os tiles preservados com os das duas ROMs de origem. O verificador leu da ROM compilada as 2.194 posições resultantes e seus destinos. [Intervalos das faixas](resgates.tsv) · [Intervalos das enseadas](enseadas.tsv) · [Preparador](../../../../tools/hoenn/prepare_lavender_save_migration.py)

O Continue usa a posição salva do jogador e o restaurador existente dos seguidores. Também trata os destinos guardados por coordenada. Os destinos associados a uma porta conservam seu ID. O jogo recarrega os atores nos mapas onde houve troca de nadador. Os jogos novos já começam na versão 11.

## O que foi jogado

- **15 baterias v10 por edição.** Três nas faixas, quatro nas enseadas (duas a pé e duas em Surf), três nas casas dos nadadores e cinco nas pousadas antigas. Na ROM pública, o ensaio preparou a posição inicial e gravou a bateria pelo menu. Na candidata, cada bateria passou por Continue, SAVE pelo menu, reinício e novo Continue. O teste lê a posição, a versão e os 872 bytes de flags gravados nas baterias. As cinco pousadas conservaram mapa, posição e modo a pé. [Baterias de origem](baterias-v10.zip) · [Normal](Normal-v11.json) · [Hard](Hard-v11.json)
- **Compatibilidade com A, B e E.** As três baterias v9 do #158 chegaram a seus destinos históricos nas duas candidatas, foram salvas novamente e reabertas. O arquivo de provas contém os saves posteriores, relatórios de cada inicialização e capturas do mGBA por edição. [Provas, capturas e saves posteriores](provas-v11.zip)
- **Mar navegável.** Partindo da bateria migrada, o jogador percorreu 56 casas entre os destinos oeste e central e as mesmas 56 na volta. As três barreiras seguraram o direcional por 90 quadros. As duas entradas do porto de Lavender tiveram ida e volta por Surf. Os testes usam posições preparadas para as barreiras e o porto. O percurso principal começa no save recuperado. [Ensaio de campo](validar_costa.py)
- **90 IDs de acesso marítimo na campanha pública #161.** Em cada edição, 79 portas tiveram travessia local nos dois sentidos. No depósito do Abandoned Ship, o jogo recusou a entrada, o personagem pegou a Storage Key na sala do capitão, abriu a porta, salvou dentro e voltou ao corredor depois de Continue. Os cinco alojamentos antigos tiveram saída para o cais e retorno pelo terminal atual. Em Shoal Cave, a mudança do relógio do emulador levou a duas marés. Cada prova confere o layout carregado e oito tiles distintos em cada sala. Os três IDs `AquaHideout_UnusedRubyMap` estão no registro, sem entrada fixa nem evento local. A auditoria de portas posiciona o personagem na aproximação de cada passagem. A viagem completa desde uma cidade é outra cobertura. [Tabela dos 90 IDs](acessos.tsv) · [Normal](portas-Normal.json) · [Hard](portas-Hard.json) · [Depósito](deposito-Normal.json) · [Marés](mares-Normal.json)

## Integração com a IA 1

| Gen 1–4 | SHA-256 da candidata privada com o #162 e a migração v11 |
| --- | --- |
| Normal | `1e450edb0ad42dedb704b985eb994242bed379adeb722d208b3bdbb3caca7287` |
| Hard | `957dfc85e7b17b667b783fad5fa637e52c63ed74c024a9da88163a14b047e9a0` |

A IA 3 compilou a camada sobre a fonte Gen 1–4 Frontier + Atlas #158 + corte #162. Nas duas candidatas costeiras de campanha do #169, o verificador da IA 1 encontrou exatamente as mesmas 1.836 coordenadas, os três nadadores e os três destinos de Surf. A IA 1 ainda precisa compor o corte e a migração com a campanha, a costa e as entregas posteriores, repetir as provas sobre esses hashes e publicar os downloads. A revisão dos três corredores-piloto e a curva a leste para Moon-Dream Cave continuam no plano de trabalho da IA 3. [Conferência sobre o #169](base-169.json) · [Plano das equipes](../../../PLANO-SEIS-IAS-GEN1-4.md)

## Reprodução

Use uma cópia privada da fonte Gen 1–4 já preparada com `lavender-coast-cut`, ARM GCC 14.2.1, binutils, Python com Pillow, a biblioteca mGBA e as duas ROMs públicas #161. Execute a partir da raiz do repositório. Substitua os caminhos das ferramentas e dos arquivos locais.

```sh
d=Aqui/provas-gen1-4/ia3/lavender-v10
src=/caminho/fonte-gen4
roms=/caminho/roms-publicas
bridge=/caminho/mgba-bridge.so
python "$d/planejar.py" "$src" "$roms/Normal.gba" "$roms/Hard.gba" /tmp/faixas.tsv
python "$d/planejar.py" --shores "$src" "$roms/Normal.gba" "$roms/Hard.gba" /tmp/enseadas.tsv
cmp /tmp/faixas.tsv "$d/resgates.tsv" && cmp /tmp/enseadas.tsv "$d/enseadas.tsv"
python tools/hoenn/prepare_lavender_save_migration.py "$src" && make -C "$src" -j4
for ed in Normal Hard; do
    python "$d/validar_migracao.py" "$ed" "$src" "$roms/$ed.gba" "$bridge" "/tmp/$ed-v11"
    python "$d/validar_costa.py" "$ed" "$src" "$roms/$ed.gba" "$bridge" "/tmp/$ed-v11/oeste/v11.sav" "/tmp/$ed-costa"
    python "$d/legado_v9.py" "$ed" "$src" "$roms/$ed.gba" "$bridge" "/tmp/$ed-v9"
done
python -m unittest discover -s tools/hoenn -p test_lavender_save_migration.py -v
```

Para repetir o lote marítimo na campanha #161, execute `portas_maritimas.py`, `deposito.py` e `mares.py`; cada um recebe a edição, a ROM, a biblioteca e o caminho do JSON de saída. [Geração das baterias iniciais](gravar.py) · [Auditoria da tabela](auditar_acessos.py)
