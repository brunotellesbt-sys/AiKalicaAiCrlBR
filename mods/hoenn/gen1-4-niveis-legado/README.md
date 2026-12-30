# Golpes históricos por nível

Aplicar após [itens da Team Galactic](../gen1-4-itens-galactic/README.md) nas duas edições Gen 1–4. A [lista](niveis.tsv) usa a fonte mais recente com nível explícito por espécie e golpe em [origens.tsv](../../../Aqui/ia5-camaras-e-treino/golpes/manuais/origens.tsv). Uma marca de transferência sozinha não estabelece nível. As alternativas constam nas máquinas ou tutores compatíveis do projeto.

O filtro consulta o registro e a espécie da equipe gerada. Só troca o golpe na cópia temporária abaixo do limite. O salto em `0x873DC` passa por `[0x4E7640,0x4E7800)` antes dos filtros de Nicolas e de golpes manuais. A rotina original instala os PP. As tabelas do jogador e as fichas de treinadores ficam intactas.

Para remontar com GCC ARM e binutils a partir do par do #370, use `python3 mods/hoenn/gen1-4-niveis-legado/montar.py PASTA_BASE SAIDA`. O gerador recusa bases diferentes, sobreposição, alternativas já equipadas e alterações no projeto Porymap. Os BPS de ida e volta ficam ao lado do manifesto.

[Revisão e comparação em jogo](../../../docs/design/niveis-legado/README.md)
