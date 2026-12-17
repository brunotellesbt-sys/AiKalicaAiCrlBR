# Recuperar a escolha de edição no player

## Entrega da câmera e do cartão

Os [arquivos públicos do #268](pages.json) foram baixados do Pages e comparados byte a byte com [Normal e Hard](../../../roms/README.md) da main `faecea6f`. Os SHA-256 começam por `b0607e50` e `148f29e7`. O Atlas da Gen 1–4 confere com o manifesto. A câmera do #265 e o cartão do #266 estão nos dois downloads.

Na [primeira execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50040332660/job/154260564517), a implantação passou e o teste de abertura da publicação expirou após 30 segundos à espera de `#edition-label`. O log não identificou a resposta HTTP. A reprodução abaixo confirmou uma maneira de ficar sem seletor. Não é possível atribuir o incidente original a uma resposta específica.

## Repetição da implantação

Na [segunda tentativa](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50040332660/job/154450647614), o GitHub manteve dois pacotes chamados `github-pages` para a mesma execução. O deploy recusou a seleção ambígua. O [fluxo corrigido](../../../.github/workflows/pages.yml) usa `github-pages-${{ github.run_attempt }}` ao enviar o pacote e ao escolher o arquivo para a publicação. Cada nova tentativa tem um número diferente dentro da mesma execução. O ambiente de publicação e as conferências das cinco edições permanecem iguais.

Outra [execução da main](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/50095674898/job/154453657400) confirmou o envio do pacote `17136567331` e, no passo seguinte, informou que nenhum pacote estava disponível. A listagem posterior já mostrava o arquivo com 313.181.264 bytes. Antes de implantar, o fluxo consulta o nome da tentativa dentro da execução e compara o ID com a saída do envio. Usa somente leitura de Actions (`actions: read`) para essa consulta. Há até cinco consultas, com pausas de 2, 4, 8, 16 e 30 segundos. Se a API não confirmar o único ID correto, ativo e com conteúdo, a implantação é interrompida.

## Reprodução e correção

Em uma página de teste no Chromium, interrompemos a leitura de `games/versions.json` e devolvemos HTTP 503 em `games/review.json`. Nas verificações individuais da versão anterior, quando qualquer um desses arquivos falhava, Play reutilizava o erro mesmo depois de restabelecer a conexão. O contador continuava em uma requisição.

O [player](../../../web/player.js) tenta de novo uma vez em falhas temporárias. Cada uma dessas requisições de metadados dispõe de seis segundos. Se a falha persistir, **Retry editions** recarrega a lista. O jogador escolhe a edição e só então usa **Play**. A lista precisa passar pela validação completa antes de liberar o download. Preservamos o acesso de versões antigas a `release.json` quando falta `versions.json`.

O [teste do Chromium](../../../tools/hoenn/validate_versions_browser.cjs) combina as falhas em uma única aba isolada. Ele exige que o seletor e o download fiquem ocultos após duas respostas 503, libera a conexão e confere o botão, o link e o hash da Gen 1–4. Nenhuma ROM deve abrir durante a recuperação. As cinco inicializações normais em outras abas continuam obrigatórias. O teste sinaliza o nome da edição e a mensagem do player se o seletor faltar novamente.

## Como conferir

Na raiz de um checkout completo, com as dependências do [fluxo do Pages](../../../.github/workflows/pages.yml), execute `python3 tools/hoenn/run_versions_browser.py`. Confira o campo `edition_catalog_recovered` no [relatório](../../../mods/hoenn/versions-validation/browser-gen1-4-atlas-campaign/browser-versions.json). O verificador recusa o relatório se esse campo faltar ou for falso.

A mudança atinge o player compartilhado. Preservamos as ROMs, o Atlas, os identificadores dos saves e as rotinas de mapa. Nenhuma visita em jogo foi necessária. A recuperação no navegador só passa a valer no site depois da integração e publicação desta alteração.
