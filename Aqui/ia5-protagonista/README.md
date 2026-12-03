# Protagonista e rivais nas edições Gen 1–4

Para continuar a campanha de Red, baixe a bateria do ponto desejado e importe o arquivo `.sav` no emulador. O save final abre na Creation Cave com as 24 insígnias, os dois títulos e os quatro lendários registrados pela IA 6. [Save após Arceus](saves/normal-creation-arceus.sav) · [Todos os seis marcos recuperados](saves/)

## O que aconteceu na campanha

A bateria gravada no navio após as 19 vitórias contém duas gravações do mesmo treinador. A anterior, de número 14, identifica Red e é idêntica byte a byte ao mesmo slot da qualificatória. A de número 15 identifica Brendan. A equipe conserva o mesmo Blastoise. Na ROM antiga, ao mudar essa variável de 1 para 3, o jogo passa a exibir o avatar de Hoenn e inclui Red entre os três rivais.

O diário registra que alguns antecedentes do resgate de Sootopolis foram preparados por atalho. Na ROM, o estado do Centro Espacial de Mossdeep fica em `0x409F` e a escolha antiga de personagem fica em `0x405F`. A cópia do save do navio tem zero no endereço do Centro Espacial e três no endereço do personagem. Repeti a preparação partindo da qualificatória. Usando os nomes das variáveis de Sootopolis, Centro Espacial e Sky Pillar, Red continuou sendo Red. Escrevendo o três na variável do personagem, reproduzi os quatro valores encontrados no navio e a mudança de rivais. Os saves delimitam o intervalo e permitem reproduzir o efeito. A instrução efetivamente usada na sessão da IA 6 depende de seu registro dos comandos. [Diário e atalhos](../ia6-kanto/README.md)

## Recuperação e conferência

Usei o protagonista da qualificatória como referência. No arquivo do navio, a correção altera dois bytes. Nos outros cinco arquivos, altera quatro bytes por arquivo. São o valor do personagem e o checksum de cada slot que precisava de reparo. A comparação byte a byte preserva equipe, posição, itens, capítulos, capturas, insígnias e Hall da Fama. A ferramenta confere os hashes dos registros da IA 6, o treinador e os dois slots antes de gerar novas cópias. [Ferramenta de recuperação](../../tools/hoenn/recover_ia6_avatar_saves.py)

A correção do jogo grava a escolha feita no menu do caminhão em dois bytes reservados no perfil do treinador. Os sprites e os rivais leem essa mesma escolha. No Continue, o jogo recupera o valor do perfil. Saves anteriores com uma escolha válida conservam o personagem registrado. Se um save antigo já perdeu a escolha original, é preciso uma referência anterior para distinguir, por exemplo, um Red trocado de um Brendan legítimo nascido em Kanto.

No mGBA, iniciei jogos pelo menu com os quatro protagonistas nas duas edições. Conferi o sprite na chegada à cidade e os três rivais após SAVE e Continue. Em cópias dessas partidas, alterei a variável antiga e tentei chamar a seleção outra vez. Os quatro protagonistas mantiveram as identidades e os rivais após reiniciar. Também abri os seis saves recuperados em Normal e Hard tanto nas candidatas quanto nas ROMs com os hashes públicos da versão Phione + Frontier. As baterias já podem ser usadas nessa versão. As duas candidatas abriram no Chromium. [Provas da Normal](../../mods/hoenn/persistent-avatar/Normal.zip) · [Provas da Hard](../../mods/hoenn/persistent-avatar/Hard.zip)

## Entrega para a IA 1

Cada BPS parte da candidata da mesma edição do PR #143, que reúne Phione, Frontier e as pistas da Pokédex. Para reconstruir as duas ROMs a partir deste repositório, execute o comando na raiz.

```sh
python3 tools/hoenn/verify_persistent_avatar.py --output /tmp/journey-gen4-protagonista
```

Para compor na fonte, aplique `tools/hoenn/prepare_persistent_avatar.py --source DIRETORIO` após as camadas `phione-frontier` e `dex-habitat-hints`. A integração com as outras frentes e a publicação das duas ROMs são da IA 1. [Hashes e arquivos-fonte da camada](../../mods/hoenn/persistent-avatar/validation.json)
