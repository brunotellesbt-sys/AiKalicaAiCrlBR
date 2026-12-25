# Downloads do menu da Gen 1–4

Escolha **Normal** ou **Hard** no [player](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/). Os oito caracteres sob **Download .gba** identificam a versão pelo início do SHA-256. Para conferir todos os caracteres do arquivo baixado, use as [somas da pasta de ROMs](../../../roms/SHA256SUMS).

## Por que a data ficou no #351

O GitHub mostra o último commit que modificou cada arquivo. O [#351](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/351) corrigiu a batalha de Rodney e o retorno na Rota 90. O [#352](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/352) passou a verificar as rotinas de batalha, os dados dos treinadores e a memória do mapa. Também ajustou a reprodução da arte do ginásio de Morty no Pillow 11.3 para obter os mesmos pixels do cartucho. Esses testes rodam durante o desenvolvimento e a publicação.

A remontagem a partir da base `91e5f7a5` reproduziu as duas ROMs do #351. Cada arquivo tem 33.554.432 bytes. Comparamos a montagem local, os arquivos de `roms/` e os downloads do [catálogo público](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json) byte a byte.

| Edição | SHA-256 verificado | Partida no mGBA |
| --- | --- | --- |
| [Normal](../../../roms/Pokemon-Journey-Gen1-4-Normal.gba?raw=1) | `2c7c4f98bc573e0fc2f9e3e5713081e2597040fc039098926a8f7646b772ae1d` | [Capturas, save e registro](Normal.zip) |
| [Hard](../../../roms/Pokemon-Journey-Gen1-4-Hard.gba?raw=1) | `d78df0eec0713bd8e609b69fe7035eeacbacaa5a4299081c2a7374556ad5663a` | [Capturas, save e registro](Hard.zip) |

## Antes e depois do menu

À esquerda, a base do #352. À direita, o menu atualizado em teste local. Os pares mostram a mesma área dos controles em uma janela de 390 × 844, com ampliação de 2×. Os [originais](originais.zip) incluem também a janela de 1280 × 844.

**Catálogo em carregamento.** O link antigo apontava para a Alpha. Agora o download aguarda a confirmação da edição. Se o catálogo falhar, é possível tentar de novo.

![Espera pelo catálogo](carregando.png)

**Normal.** O identificador acompanha o arquivo escolhido.

![Normal antes e depois](Normal.png)

**Hard.** Ao trocar de edição, o endereço e o identificador mudam juntos.

![Hard antes e depois](Hard.png)

## Como conferir

Na raiz, com as dependências do [workflow](../../../.github/workflows/sea-routes.yml), execute em uma pasta de saída nova.

```bash
set -e
python3 tools/hoenn/verify_versions.py
python3 tools/hoenn/run_versions_browser.py
site=$(mktemp -d)
python3 tools/hoenn/stage_pages.py --output "$site"
for ed in Normal Hard; do
  file="Pokemon-Journey-Gen1-4-$ed.gba"
  cmp "roms/$file" "$site/games/$file"
done
```

A publicação aplica o [verificador do #352](../../../tools/hoenn/gen1_4_stability.py) à pasta de ROMs e aos dois arquivos destinados ao menu. O [teste no navegador](../../../tools/hoenn/validate_versions_browser.cjs) atrasa o catálogo, simula falhas, testa a retomada e confere a versão de cada edição. O [relatório](../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json) registra a inicialização das cinco edições e os hashes de Jogar e Baixar na Gen 1–4.

Com as duas ROMs obtidas do menu público, repetimos o [roteiro no mGBA](../../../mods/hoenn/gen1-4-retorno-mirage/provar.py) com uma bateria de teste preparada. Houve SAVE, Continue, vitória sobre Rodney e oito ciclos de abertura, zoom e fechamento por edição. Após cada ciclo restaram 104.224 bytes livres em um único bloco. O personagem voltou a se mover com Surf. Essas medições se aplicam ao percurso testado.

[Regras de entrega para todas as IAs](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/353)
