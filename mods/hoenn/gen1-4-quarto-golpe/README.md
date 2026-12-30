# Quarto golpe após o #371

Aplicar sobre [níveis históricos](../gen1-4-niveis-legado/manifest.json). O seletor reconhece registro, espécie e os quatro golpes originais da ficha. A partir do nível indicado pela tabela do #371, ele mantém o substituto e coloca o golpe histórico na última posição. O filtro de golpes manuais ainda resolve os golpes dependentes de nível e o jogo calcula os PP.

O ponteiro em `0x873DC` passa por `0x4E72D4`, após o código dos rivais e antes de `0x4E7400`. A saída volta para `0x084E7641`, que encadeia os filtros anteriores. O código modifica a cópia temporária da ficha. As tabelas de treinadores, o aprendizado do jogador e os mapas ficam intactos.

Para reconstruir com GCC ARM e binutils, use `python3 mods/hoenn/gen1-4-quarto-golpe/montar.py PASTA_DO_PAR_371 SAIDA`. A pasta de entrada contém Normal, Hard e SHA256SUMS. O gerador verifica as duas bases, os conjuntos de golpes, a área reservada, as versões de ida e volta e a igualdade das exportações do Porymap.

[Provas de níveis e PP](../../../Aqui/ia5-camaras-e-treino/golpes/quarto/README.md) · [Comparações](../../../docs/design/quarto-golpe/README.md)
