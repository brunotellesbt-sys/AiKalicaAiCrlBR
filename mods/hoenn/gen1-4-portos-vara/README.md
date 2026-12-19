# Portos, Good Rod e repelentes na Gen 1–4

Base do #292, commit a8b619ac. Use uma pasta com as duas ROMs desse commit e uma saída nova.

```sh
python3 -B tools/porymap/instalar.py
python3 -B mods/hoenn/gen1-4-portos-vara/montar.py /caminho/roms-292 /caminho/saida
python3 -B tools/porymap/migrar.py conferir
python3 -B tools/hoenn/gen1_4_downloads.py
```

O manifest contém os hashes dos dois sentidos dos patches BPS. A montagem confere a origem, aplica os registros comuns de porto.zlib (endereço de ROM u32, tamanho u16 e dados), o ajuste de encontros e os fundos de acabamento. A oficina reaplica a [grade](grade.tsv) no Porymap 6.3.1 e compara todos os blocos com a extração das duas ROMs antes de empacotar.

- O Continue usa a área 0x4EF900–0x4EFFFF. A tabela em 0x464600–0x464FFF verifica o valor anterior em cada coordenada, inclusive nas conexões. Os bancos do cais usam a faixa 0x463800–0x4693B7. Os atributos de Four e Five foram movidos 48 bytes no próprio banco.
- Em Seven, (17,12) passa de 3089 para 047C, a rocha contígua. Abaixo, (17,13) usa 07F0. O gráfico 3F7 combina o rodapé da encosta 08E com a telha 38B, mantendo a água 1C6 animada por baixo. As cores 9 a 15 da paleta 12 estavam livres. Six conserva a margem própria. Cinnabar usa fundo de caminho junto à placa e ao laboratório. O cais de duas alturas continua acessível.
- A entrega em 0x46F100–0x46F3FF consulta a casa e reutiliza as flags 0xE3 e 0x1173. Há pai nas origens 2, 7, 8, 10, 19, 21, 22, 29 e 31. Nas demais, quem entrega é a mãe. Em Pallet e Littleroot fale com ela em casa depois do inicial.
- Em 0x24BC0A, o contador ativo impede o encontro antes da comparação com o nível da equipe. Contador zero e isca mantêm o caminho original. Os itens 114–116 conservam duração, preço e renovação do #292.

[Capturas e registros](../../../Aqui/ia6-kanto/portos-vara/README.md)
