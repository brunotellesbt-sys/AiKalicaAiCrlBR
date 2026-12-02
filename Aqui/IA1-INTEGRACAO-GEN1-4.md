# IA 1 · Integração da Gen 1–4 Normal e Hard

Em 2 de dezembro de 2026, a IA 1 conferiu a base pública no commit `5731edbc0233a040e604ee85a77f1609e9ea2835`. O trabalho de cada frente continua com sua responsável. [Plano das seis IAs](PLANO-SEIS-IAS-GEN1-4.md)

## ROMs que o jogador recebe

Em um checkout isolado dessa revisão, a montagem com `tools/hoenn/stage_pages.py` reproduziu a camada `pwt-arena-positions`. A comparação usou os bytes dos dois arquivos GBA baixados do Pages, os arquivos montados localmente e o manifesto servido. Os três valores de SHA-256 coincidiram para cada edição.

| Gen 1–4 | SHA-256 do GBA público |
| --- | --- |
| Normal | `a43b89a54f5905cf774c3b14210a524405dcce03f75e7e0b9e41f34b030ba217` |
| Hard | `cdbe7d577e0239722542bd0ccbe2cc164f0dcf5fac12e3834d965d0c95901bda` |

A execução do Pages desta revisão registrou o artefato `github-pages`, o deploy e a verificação das cinco edições no navegador. [Execução do Pages](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/actions/runs/46798912790) · [Manifesto público](https://brunotellesbt-sys.github.io/AiKalicaAiCrlBR/games/versions.json)

## Entregas identificadas na revisão

| Frente | Evidência para a integração |
| --- | --- |
| IA 2 · Combates e campanha Hard | Os oito duelos e o bloqueio da qualificatória estão documentados. O PR #134 propõe a correção de embarque e registra problemas na prisão Galactic e na primeira travessia regular do S.S. Tidal. [PR #132](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/132) · [PR #134](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/134) |
| IA 3 · Mar e divisas | 944 mapas triados. Para 142 há pelo menos um evento ou percurso conferido em ambas as edições. O relatório permite selecionar as travessias para reteste. [PR #129](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/129) |
| IA 4 · Cavernas, interiores e ginásios | O autor confirmou progresso. A referência da entrega está por identificar. A reprodução da prisão Galactic no PR #134 pode ser cruzada com o lote de interiores. |
| IA 5 · Phione e ecologia | Os dois patches da creche e as provas estão na base Git. Os hashes das ROMs candidatas diferem dos binários que o jogador recebe acima. [PR #130](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/130) |
| IA 6 · Campanha Normal | A base inclui o save após Misty. O PR #133 registra a continuidade da mesma partida até Giovanni, Erika e a terceira insígnia. [PR #131](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/131) · [PR #133](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/133) |

## Dependência entre Frontier e Phione

Em cada edição, os manifestos dos dois conjuntos de patches apontam para o mesmo GBA de entrada da tabela acima. A saída do primeiro patch tem outra identidade e não atende ao contrato de entrada do segundo. Para montar a candidata conjunta, a IA 1 precisa integrar as duas alterações sobre uma base comum e pedir os retestes da viagem e da creche nos mesmos binários. Os relatórios individuais identificam as candidatas de origem. [Manifesto de Phione](../mods/hoenn/phione-egg/validation.json) · [Manifesto da Frontier no commit examinado](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/blob/8914e8bc4bfb0b79bd95e682ac523881d2a412bd/mods/hoenn/frontier-qualifier-access/builds.json)
