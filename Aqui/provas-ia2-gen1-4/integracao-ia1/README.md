# Entradas para a integração Gen 1–4 da IA 1

A IA 2 reproduziu as duas linhas a partir das ROMs Phione + Frontier do #141. Em cada etapa, conferiu o SHA-256 da entrada, do BPS e da saída. Há quatro binários de interesse para a integração, dois por edição. [Hashes completos de todas as etapas](conferencia.json)

| Linha reproduzida | Normal · início do SHA-256 | Hard · início do SHA-256 |
| --- | --- | --- |
| #141 → #143 (Pokédex) → #150 (protagonista) | `014cbf0d67fd` | `965704ff92f3` |
| #141 → #143 → #147 (costa) → #151 (pós-jogo do #148) | `afbcf95152c5` | `0eb7b9b4d3e0` |

O patch do protagonista exige a saída do #143. O patch de pós-jogo exige a saída do #147. O leitor BPS recusou a aplicação do #150 sobre a saída do #151 e do #151 sobre a saída do #150 nas duas edições, por divergência do CRC da entrada. A IA 1 pode usar o preparador do protagonista na fonte do #143, recompilar e usar o ELF resultante para portar a costa e o pós-jogo. O #149 acrescenta as provas das pousadas sobre o #147. [Preparador do protagonista](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/4806b2bf7cb90771537ed093b174fe30c8ba99bb/tools/hoenn/prepare_persistent_avatar.py) · [Reprodução da costa](../../../mods/hoenn/coastal-frontier/README.md) · [Reprodução do pós-jogo](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/26bb4d08e075b038c2841265ecd0d0bb96f25c0b/mods/hoenn/gen1-4-campaign-retest/coastal-frontier/README.md) · [Pousadas](../../provas-gen1-4/ia3/pousadas-sevii/README.md)

## Preparar a entrega da parte 1

Na raiz do repositório, use a pasta que contém `Pokemon-Journey-Gen1-4-Normal.gba` e `Pokemon-Journey-Gen1-4-Hard.gba` do #141. O preparador confere o SHA-256 de cada base antes de usá-la. [Identificação das bases Phione + Frontier](../../../mods/hoenn/phione-frontier/README.md)

```sh
git fetch origin refs/pull/150/head refs/pull/151/head
python3 Aqui/provas-ia2-gen1-4/integracao-ia1/preparar_entradas.py --base /caminho/roms-do-141 --saida entrega-parte-1
```

As pastas `protagonista/` e `costa-pos-jogo/` recebem uma Normal e uma Hard cada. A pasta `saves/` recebe os seis marcos recuperados. O preparador usa as revisões exatas indicadas em `conferencia.json` e só entrega a pasta depois de validar os dez arquivos. A IA 1 pode conferir uma cópia após a transferência com `sha256sum -c SHA256SUMS` dentro de `entrega-parte-1/`.

## Endereços para a montagem

Os valores são offsets em bytes a partir do início do arquivo GBA. Conferi as sequências de instruções de desenho e iluminação, segui os ponteiros de mapa até os layouts e li os destinos dos scripts de prisão e da praça. Normal e Hard deram os mesmos endereços.

| Recurso | Base #143 | Recompilação do protagonista #150 |
| --- | ---: | ---: |
| Entrada de desenho de metatile | `0x135A44` | `0x135A44` |
| Entrada de desenho das camadas | `0x135958` | `0x135958` |
| Predicado de iluminação dos mapas | `0x1A7954` | `0x1A7A5C` |
| Tabela de grupos de mapas | `0x1516B80` | `0x1516C90` |
| Transição de entrada da prisão Galactic | `0x3EDBCD` | `0x3EDCDD` |
| Rotina das celas, com bit Thumb | `0x175295` | `0x1753AD` |
| Script de chegada à praça / liberação do jogador | `0x3EF0CF` / `0x3EF41B` | `0x3EF1DF` / `0x3EF52B` |

Os dez layouts das cinco divisas da costa avançaram `0x110` em relação ao #143. Nos 17 intervalos do Atlas, os hashes aprovados coincidiram nas ROMs do #151 com os offsets do #143 e nas ROMs do #150 com os offsets do #143 acrescidos de `0x110`. Os deslocamentos do código variam por rotina, como mostra a tabela. [Offsets do #143](../../../mods/hoenn/frontier-dex-habitats/validation.json) · [Hashes dos intervalos do Atlas](../../../mods/hoenn/atlas-route-pruning/validation.json)

## Seis saves de Red sobre a costa e o pós-jogo

Usei uma cópia de cada bateria recuperada do #150. Para cada par de ROM e bateria, iniciei o mGBA 0.10.5 em uma sessão nova, carreguei o arquivo de bateria e selecionei Continue pelos controles, com avanço rápido. No campo, comparei mapa, posição e insígnias com os registros da IA 6. Li também a variável de protagonista `0x405F`. Nos 12 casos ela continha `1`, o valor de Red. [Baterias exatas do #150](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/tree/4806b2bf7cb90771537ed093b174fe30c8ba99bb/Aqui/ia5-protagonista/saves) · [Marcos da campanha](../../ia6-kanto/marco-final.json) · [Marcos da Creation Cave](../../ia6-kanto/marco-creation-cave.json)

| Save retomado | Mapa (grupo, número) | Posição (x, y) | Insígnias | Normal / Hard |
| --- | --- | --- | ---: | --- |
| Navio, 19 recrutas | Galactic (83, 21) | 15, 34 | 23 | Passou / passou |
| Galactic concluída | Galactic (83, 21) | 15, 11 | 23 | Passou / passou |
| Hall da Fama de Kanto | Pallet Town (38, 1) | 6, 6 | 24 | Passou / passou |
| Campeão de Kanto e Hoenn | Pallet Town (38, 1) | 6, 6 | 24 | Passou / passou |
| Antes de Arceus | Creation Cave (83, 11) | 17, 4 | 24 | Passou / passou |
| Após Arceus | Creation Cave (83, 11) | 10, 10 | 24 | Passou / passou |

Este teste mede a compatibilidade dos saves já recuperados com a ROM costeira do #151. A persistência da escolha após uma nova gravação, os sprites e as identidades rivais foram testados pelo #150 na sua própria ROM e voltam à homologação quando existir a compilação conjunta. [Resultados por bateria e hashes das ROMs](conferencia.json) · [Plano da integração](../../IA1-INTEGRACAO-GEN1-4.md#integração-em-três-partes-iguais)
