# Montagem e validação dos encontros

**[Guia por rota, método e porcentagem](README.md)** · [Tabela editável](rotas.tsv) · [Amostras gravadas](sorteios.zip)

## Dados da campanha

`rotas.tsv` usa os IDs de grupo e mapa das tabelas originais. As linhas referem-se à origem dos encontros. O Atlas pode encaminhar muitos trechos físicos para uma única origem. Por exemplo, 96.7 e 96.8 usam 0.29. A montagem preserva os vínculos. Os 532 encaminhamentos que chegam às tabelas alteradas aparecem nos relatórios.

Em cada coluna, liste a raiz evolutiva e o peso nominal no formato `número:porcentagem`. Use múltiplos positivos de cinco que somem 100, sem repetir uma raiz dentro do método. A distribuição permite repetir famílias entre rotas e entre métodos. O arquivo usa `-` para colunas desativadas. A montagem segue estas regras.

- Mantém os métodos já ativos, os mapas de interior e os encontros especiais. Verifica a cobertura global das famílias e a aptidão das famílias para a água com base nas tabelas antigas.
- Grava 20 das 24 posições disponíveis em cada linha de `sJourneyGeneration4Pools`. A campanha sorteia o índice da família e escolhe um integrante elegível. As três fases da campanha e as formas regionais continuam valendo.
- Atualiza a lista de habitat usada pelo jogo, com no máximo 22 integrantes por tabela, incluindo formas regionais. A área da Pokédex preserva eventos fixos e pontos ainda válidos. Pontos removidos e espaços de Gen 9 inativos **dentro das duas ROMs Gen 1–4** recebem novos pontos com coordenadas já conhecidas. A tela tem capacidade limitada e não representa todas as combinações. O guia lista a distribuição completa. As ROMs Gen 1–9 permanecem intactas.

## Reproduzir

Na raiz do repositório, siga primeiro a [montagem das praias](../gen1-4-praias/README.md), que cria `$tmp/praias/roms`. Depois execute os comandos abaixo. A pasta de saída deve ser nova.

```sh
e=mods/hoenn/gen1-4-encontros
python3 "$e/montar.py" "$tmp/praias/roms" "$tmp/final"
for ed in Normal Hard; do
    cmp "$tmp/final/roms/Pokemon-Journey-Gen1-4-$ed.gba" "roms/Pokemon-Journey-Gen1-4-$ed.gba"
done
cmp "$tmp/final/Porymap/Journey-Gen1-4.zip" Porymap/Journey-Gen1-4.zip
python3 "$e/documentar.py"
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_encontros.py'
```

O par resultante e as transformações de ida e volta estão identificados no [manifesto](manifest.json). A alteração no projeto após a etapa de praias é `journey/sJourneyGeneration4Pools.json`. O navegador aplica as duas etapas na mesma ordem.

## Teste de execução

Com os cabeçalhos e a biblioteca do mGBA instalados, execute os comandos a seguir. O teste usa baterias preparadas. Ajusta a localização e as insígnias em RAM e chama as funções de sorteio, habitat e elegibilidade aquática da própria ROM.

```sh
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$tmp/ponte.so"
for ed in Normal Hard; do
    python3 "$e/provar.py" "$tmp/ponte.so" "$tmp/final/roms" "$ed" "$tmp/$ed.json"
done
```

Cada versão passou por 2.729 sorteios em cada fase, com 0, 6 e 12 insígnias. São **16.374 sorteios** no total. Cada JSON guarda o SHA-256 da ROM, os encaminhamentos e as contagens por fase, mapa e método. A chave numérica do mapa é `grupo × 256 + número`. Os métodos 0, 1 e 3 correspondem a grama, Surf e pesca. As amostras verificam o funcionamento. As porcentagens são conferidas diretamente nas posições da ROM, sem estimá-las pelas amostras. Esse teste não simula uma viagem até cada ponto.
