# IA 5 · Phione, ecologia e Pokédex nas duas edições Gen 1–4

Na candidata Normal e na Hard, **Phione nasce do ovo de Manaphy com Ditto**, em qualquer ordem na creche. A Pokédex mostra “Ovo de Manaphy com Ditto”. Manaphy conserva seu encontro na Sea Crown Cave e sua participação no resgate de Sootopolis. A IA 1 recebe dois patches para integrar. O menu de abertura e a escolha de região continuam sob responsabilidade da IA 1. [Patches, hashes e provas](../mods/hoenn/phione-egg/)

## O que aconteceu na creche da Rota 117

| Edição | Ordem de depósito | Passos até receber o ovo | Passos no corredor até eclodir | Após fechar o emulador e usar Continue |
| --- | --- | ---: | ---: | --- |
| Normal | Manaphy, Ditto | 1.547 | 2.681 | O mesmo Phione na equipe |
| Normal | Ditto, Manaphy | 271 | 2.681 | O mesmo Phione na equipe |
| Hard | Manaphy, Ditto | 271 | 2.681 | O mesmo Phione na equipe |
| Hard | Ditto, Manaphy | 1.807 | 2.681 | O mesmo Phione na equipe |

Nas duas edições, Phione com Ditto completou **4.101 passos sem produzir ovo**. A função de compatibilidade da própria ROM retornou zero nas duas. O número de passos de uma tentativa positiva varia com o sorteio da creche. Os 2.681 passos medidos começam no corredor escolhido para a caminhada, depois da coleta e da volta à creche.

O mGBA 0.10.5 rodou acelerado, sem espera entre quadros, com texto em FAST. O save inicial de cada caso foi preparado com os pais na equipe, dois acompanhantes, a Pokédex e a posição na creche. Depois de abrir esse save com Continue, os depósitos, a caminhada, a coleta, a eclosão e o salvamento foram feitos pelos controles. Cada ovo também passou por SAVE e Continue antes de eclodir. A identidade individual foi lida da equipe antes e depois da eclosão e depois do último Continue. [Provas da Normal](../mods/hoenn/phione-egg/provas-Normal.zip) · [Provas da Hard](../mods/hoenn/phione-egg/provas-Hard.zip)

![Tela do mGBA mostrando a eclosão de Phione na edição Normal](provas-gen1-4/phione-eclosao-normal.png)

## Câmara, save antigo e Pokédex

Um save da versão anterior, gravado em frente a Phione, abriu na mesma câmara nas duas candidatas. O ator de captura desapareceu. O jogador conseguiu sair pela escada. Em outra câmara, o sprite de Manaphy apareceu no local do encontro. A mudança mantém os mapas e as saídas da IA 4. Na creche, um ovo ainda por retirar, gerado por Phione com Ditto na versão antiga, deixou de ser oferecido. Os dois pais permaneceram depositados depois de salvar e abrir novamente.

A consulta nativa verificou os 1.025 números do catálogo em cada ROM. A edição admite os primeiros 493. Phione recebe zero marcadores de captura, Manaphy recebe um e cada uma das outras 491 espécies admite pelo menos uma indicação. A tela AREA foi aberta pela interface com a entrada de Phione pré-selecionada. [Validação da câmara, da Pokédex e dos saves](../tools/hoenn/validate_phione_world.py)

![Pokédex de Phione na edição Hard](provas-gen1-4/phione-pokedex-hard.png)

## Ecologia e acesso

O inventário tem uma linha por espécie e identifica a família ecológica quando ela pertence a um habitat comum. Das **438 espécies com pino de habitat comum**, 432 têm pelo menos uma correspondência de espécie, mapa e gatilho de terreno no censo local. Para 163 dessas 432, a correspondência também aparece no componente navegável do oceano modelado pelo Atlas. Outras 54 espécies têm localização fixa. Phione completa os 493 como origem por ovo. O censo de terreno cobre os mapas no estado carregado para a análise. Eventos, layouts condicionais, evolução e acesso por insígnias exigem provas próprias. [Tabela das 493 espécies](../mods/hoenn/phione-egg/ecologia/habitats-gen1-4.tsv)

| Espécies com pino comum sem correspondência exata no terreno padrão | O que foi encontrado |
| --- | --- |
| Chikorita, Bayleef e Meganium | O pino da família usa a entrada da Seafloor Cavern. As tabelas das salas 1 a 8 contêm a família. Em Normal e Hard, parti de um save na entrada, atravessei para a sala 1 e encontrei Chikorita caminhando, em batalha comum. Bayleef e Meganium constam nas tabelas de estágios posteriores. |
| Masquerain | O pino indica Celadon. O censo encontrou Surskit na água e na pesca em Celadon. A espécie evolui para Masquerain no nível 22. O acesso do jogador à forma evoluída e a indicação mais precisa da Pokédex continuam em revisão. |
| Swablu e Altaria | O pino indica a Rota 130. A tabela terrestre usa Swablu. O mapa comum é marítimo e o script carrega outro layout quando Mirage Island aparece. A janela de acesso à ilha e as formas encontradas em cada fase precisam de conferência dentro do jogo. |

A travessia até a sala 1 e o encontro de Chikorita têm captura de tela e save em cada arquivo de provas. O levantamento dos demais habitats distingue terreno e acesso pela campanha. As jornadas das IAs 2 e 6 ainda precisam confirmar quando o jogador obtém os meios de chegar a cada grupo de locais.

## Como testar a candidata

A partir da raiz do repositório, execute o comando abaixo. Ele reconstrói somente Normal e Hard, confere os hashes da base, aplica os patches e grava as duas ROMs na pasta indicada.

```sh
python3 tools/hoenn/verify_phione_egg.py --output /tmp/journey-ia5
```

Os patches BPS partem das ROMs do PR #124 já montadas pela cadeia do player. Antes da alteração, a recompilação reproduziu byte a byte a base Normal, a Hard e o ELF publicado. As duas ROMs candidatas têm os hashes abaixo. [Manifesto completo](../mods/hoenn/phione-egg/validation.json)

| Edição | SHA-256 da candidata |
| --- | --- |
| Normal | `de0eb73114e2eb0abbe11f1b6bf471fbc85155b45457e877b22579037e517584` |
| Hard | `ebc020b0347d55bc6989a781bbade6aa897f95a0d0c1ff2b2e42df97f6310881` |
