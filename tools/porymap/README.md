# Porymap 6.3.1 para as seis IAs

**[Abrir a campanha completa e montar Normal e Hard](../../Porymap/README.md)** · [Regra permanente #278](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/278). Entregue no mesmo PR cada edição do Porymap no ZIP e nas duas ROMs. A oficina individual abaixo continua disponível para trabalhar em um trecho isolado.

Use o Porymap como editor padrão de mapas. A instalação é local a cada ambiente. O repositório guarda o editor para Linux, os fontes, os perfis, a preparação de terreno e os testes. O Porymap abre projetos-fonte. Uma ROM `.gba` e um save `.sav` não são pastas de projeto.

## Revisar tiles

Use `revisar_tiles.py` durante a edição. A ferramenta lê Normal e Hard, confere os bancos gráficos e analisa o retângulo pedido. Pode usar uma pasta do editor ou o ZIP da campanha em `--projeto`. Omita essa opção para ler a grade diretamente das ROMs. O par padrão vem de `roms/`. Para consultar outra versão, passe `--roms` com a pasta das duas ROMs e seu `SHA256SUMS`.

```sh
python3 tools/porymap/revisar_tiles.py conferir 37.13 --area 10 5 18 16 \
  --projeto Porymap/Journey-Gen1-4.zip --faixa 14 7 14 14 \
  --exemplo Aqui/provas-gen1-4/ia3/padroes-tiles/curva-ilha2.json \
  --saida revisao-ilha2 --exigir-limpo
```

Abra `revisao-ilha2/index.html`. O painel permite aproximar a grade e inspecionar as casas. A pasta nova também recebe `grade.png` e `diagnostico.json`. As coordenadas começam em zero e incluem os dois extremos. As regras leem o entorno, mas só apontam casas do recorte. Use `--faixa` para cada segmento reto que precisa ser mar livre de altura 1 e comportamento 0x15. Correntezas e passagens de outra altura pedem uma verificação própria. Com `--exigir-limpo`, alertas geram código 1 após gravar o relatório. Entrada inválida gera código 2.

### Conferir um porto na câmera vizinha

Informe o mapa que contém as peças e use `--camera` para indicar de qual lado o jogador olha. O painel mostra a grade de origem. Clique numa casa para ver a posição projetada, a possível sobreposição e a mudança de paleta. Compare a Ilha 5 vista de Meadow e a água da ilha vista da Rota 69 com estes comandos na raiz do repositório.

```sh
python3 tools/porymap/revisar_tiles.py conferir 37.16 --area 17 13 23 19 \
  --camera 37.52 --saida revisao-porto
python3 tools/porymap/revisar_tiles.py conferir 37.16 --area 0 16 4 19 \
  --camera 93.0 --via 92.90 --projeto Porymap/Journey-Gen1-4.zip \
  --saida revisao-agua --exigir-limpo
```

- O encaixe de ponte, a meia pedra e o rodapé da casa entram na revisão local dos bancos conhecidos. A segunda câmera acrescenta as verificações de banco, paleta, barco e, nos canais compatíveis, prolongamento de recife.
- Use `--via` só quando houver uma quina com um mapa intermediário. Cada ligação precisa de uma volta com deslocamento simétrico. O alcance considerado vai até sete colunas e cinco linhas fora da câmera.
- Use `--limite` apenas numa borda externa que deveria estar fechada. Por exemplo, `conferir 37.52 --area 0 32 2 38 --limite --saida revisao-orla`. Para uma passagem que precisa ficar aberta, use `--faixa`.
- A comparação entre mapas usa bancos costeiros de Kanto e Sevii. Com `--projeto`, a ferramenta aceita edições da grade e verifica se os bancos, objetos e conexões usados continuam compatíveis com as ROMs. Confira as limitações no relatório e teste no mGBA os dois sentidos de cada passagem que editar.

[Ver os 12 pares arquivados, os controles e o comando para reproduzir a comparação](../../docs/design/detector-portos/README.md).

### Registrar uma reclamação para procurar repetições

Selecione de 2 a 256 casas da versão com o defeito, até 16 por lado. Neste exemplo, `BASE` aponta para o par do #314. Passe o arquivo gerado a `conferir --exemplo`. É possível comparar vários exemplos de uma vez.

```sh
python3 tools/porymap/revisar_tiles.py registrar 37.13 --roms "$BASE" \
  --area 14 14 15 14 --fisico --motivo 'Água bloqueada na curva junto à grama da Ilha 2' \
  --saida curva-ilha2.json
```

Por padrão o exemplo compara IDs na mesma orientação. Acrescente `--fisico` para exigir também a mesma altura e colisão. A assinatura inclui dados dos dois bancos, paletas e ponteiros de animação. A ferramenta rejeita exemplos de bancos diferentes. Ela não altera mapas, não simula scripts nem carrega câmeras do jogo. Confira cada alerta pelo contexto e teste o trecho editado no mGBA. [Exemplos reais e limites das regras](../../Aqui/provas-gen1-4/ia3/padroes-tiles/README.md).

## Instalação

No Linux do Cloud, execute na raiz do repositório.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
porymap --version
python3 tools/porymap/testar.py
python3 -m unittest discover -s tools/porymap -v
```

O [instalador](instalar.py) usa `~/.local/opt/journey-porymap-6.3.1`, cria o comando `~/.local/bin/porymap` e registra o aplicativo no menu do Linux. Uma instalação de terceiros no mesmo caminho é preservada. O instalador só publica o comando depois de o Porymap abrir o projeto de teste e confirmar a alteração e a restauração de uma célula. Pode ser executado novamente.

O pacote rápido destina-se ao Debian 13 amd64 com Python 3, Pillow, curl e Qt 6.8 (Widgets, QML, Network e OpenGL). Se faltar Qt Charts, o instalador baixa o pacote Debian com [SHA-256 fixado](debian13-amd64.json) e extrai a biblioteca só na instalação local. Para recompilar, use `python3 tools/porymap/instalar.py --compilar` com g++, make e qmake6. No Cloud Debian, se o qmake6 não estiver disponível, o próprio instalador prepara as dependências de compilação temporárias. Em outras distribuições, instale os pacotes de desenvolvimento de Qt 6, incluindo Declarative e Charts. Escolha um `TMPDIR` com espaço para compilação.

## Abrir e editar

- Para um projeto-fonte existente, use `porymap /caminho/do/projeto` e selecione o mapa em edição. O [lançador](porymap) separa o perfil de cada projeto. Use apenas projetos confiáveis, pois podem carregar scripts.
- Para o terreno da Gen 1–4, use [mapa.py](mapa.py) e o identificador do **trecho em edição**. Na linha abaixo, defina `MAPA` no formato `grupo.número` e use uma pasta nova por tarefa e IA. A janela usa o nome Oficina. Salve com Ctrl+S.
- Sem desktop, use [editar.py](editar.py). O script abre uma cópia com Qt offscreen, chama `map.setBlock` no Porymap e grava em outra pasta os valores devolvidos por `map.getBlock`. O arquivo de entrada segue o [exemplo](exemplo.json). Cada valor é a palavra de 16 bits completa da célula. O editor confere a coordenada e o valor anterior.

```sh
pasta=".local/porymap/$MAPA-$IA"
python3 tools/porymap/mapa.py preparar "$MAPA" "$pasta"
porymap "$pasta"
python3 tools/porymap/mapa.py alteracoes "$pasta"
```

Para experimentar sem abrir locais do jogo, use a oficina sintética de 12 × 10. Os dois comandos abaixo funcionam sem desktop.

```sh
python3 tools/porymap/mapa.py demo .local/porymap/teste
python3 tools/porymap/editar.py .local/porymap/teste tools/porymap/exemplo.json .local/porymap/editado
```

### Integração com a Gen 1–4

O [Region Map Editor](../../Porymap/README.md#mapa-múndi) inclui os fundos 1× e 2×. [atlas_journey.py](atlas_journey.py) exporta os blocos, remonta a imagem com as inversões salvas e compara os pixels nas duas edições. A posição do jogador continua a cargo da rotina de campo da Journey.

A preparação verifica os hashes, a grade e a borda da Normal e da Hard. O índice de cabeçalhos detecta grades compartilhadas. A oficina extrai da Normal apenas o terreno solicitado, com paletas estáticas e bancos até o maior metatile usado na grade ou na borda. Há suporte a Emerald e FireRed. Se houver compartilhamento, isole o layout com a montagem do projeto antes de editar. Preserve as configurações e os eventos do projeto-fonte completo.

O comando `alteracoes` produz JSON com as coordenadas e palavras antes e depois. Ele rejeita troca de base, dimensões ou borda. A oficina parcial serve para a grade, colisão e altura. Os campos de eventos da oficina ficam vazios. O relatório não importa mudanças de scripts, conexões, paletas, eventos ou tilesets. Para esses recursos, use o projeto-fonte completo e as ferramentas de integração da campanha.

Incorpore as alterações na etapa de montagem da frente. Não substitua uma ROM com o conteúdo da oficina. Confira o resultado no mGBA dentro da área editada nas duas edições e siga a [entrega do par](../../roms/README.md#entrega-de-cada-pr). A regra [#234](../../Aqui/alerta-visual-234/README.md) continua valendo. A oficina usa dados sintéticos. A suíte de integração também lê o par distribuído e salva uma edição de teste em cópias descartáveis.

## Arquivos e origem

| Arquivo | Origem |
| --- | --- |
| [Executável Linux amd64](porymap-6.3.1-linux-amd64.gz) | Compilação local em Debian 13 com Qt 6.8.2 e Qt Charts. Compactado com `gzip -n -9`. |
| [Fonte compilável](porymap-6.3.1-source.tar.gz) | [Versão 6.3.1](https://github.com/huderlem/porymap/releases/tag/6.3.1), [commit 139eda9](https://github.com/huderlem/porymap/tree/139eda92b3b06a5fd675a9825a07ac62e98c1566), com as pastas do manual `docs` e `docsrc` excluídas. |
| [Licença](LICENSE.md) | GNU LGPL v3 do projeto Porymap. As bibliotecas Qt permanecem dinâmicas. |
| [Somas dos pacotes](../SHA256SUMS) | Verifique na pasta tools com `grep '  porymap/' SHA256SUMS \| sha256sum -c -`. |

Para reproduzir o pacote de fontes em um clone do projeto oficial, use este comando.

```sh
git archive --format=tar.gz --prefix=porymap-6.3.1/ -o porymap-6.3.1-source.tar.gz 139eda92b3b06a5fd675a9825a07ac62e98c1566 -- . ':(exclude)docsrc' ':(exclude)docs'
```
