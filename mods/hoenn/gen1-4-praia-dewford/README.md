# L2 · Banca de Dewford e caminho de Cinnabar

[Comparação visual](../../../docs/design/praia-dewford/README.md) · [Percursos e baterias](../../../Aqui/l2-praia/README.md) · [Hashes e arquivos do Porymap](manifest.json)

- **Ponte grande do porto de Dewford**, Rota 107, J23. O lado direito de três blocos do toldo e do poste escondia a transição de areia para água. Em x=3, y=13–15, os blocos 0x287, 0x2E2 e 0x2E4 combinam a areia sob a estrutura com a espuma e a curva na metade livre. A curva de (3,12) usa 0x2E7, com o atributo da areia original. Colisões, personagens e ponte permanecem no lugar.
- **Cinnabar**, J489. No #329 já era possível andar sob o beiral, mas a água fechava o caminho a leste. A faixa seca agora segue y=0 até x=23 e desce até y=6, chegando à rua por fora da placa. A borda de J489 ativa o filtro de mar aberto do #299 para desenhar só a linha de pedras, com água comum depois dela. A grama continua sob a cobertura. A fachada e a cobertura do ginásio mantêm as seis colunas e quatro linhas. Nenhuma mudança nas portas, no gatilho, no porto do caso 06 do #234 ou nas posições dos personagens. (23,7) continua em água.
- **Divisa com a Rota 20**, J511. Na coluna 0, os dois recifes mantêm a colisão e mostram a encosta atrás das pedras. O bloco 0x2E6, antes vazio, usa a borda de 0x12A e o desenho de 0x243 sobre água animada. As linhas 2–7 ficam navegáveis. A checagem de uso examina grades e bordas, inclusive os outros dois bancos que compartilham a tabela de atributos. Os dez arquivos do projeto correspondem a três grades, uma borda, dois bancos de desenhos e quatro referências a duas tabelas de atributos.

## Continue e reprodução

Manter a reserva do #329 em 0x154B000–0x154BFFF. O ponteiro em 0x51EE28 passa pela rotina em 0x154B800, que chama a anterior antes de usar a tabela em 0x154B900. Só as casas correspondentes da janela salva são atualizadas. Para quem salvou em Surf na faixa que virou terra, a transição conserva as coordenadas e repõe o avatar a pé.

A base é `345eade` (#329). Na raiz, com Python 3, Pillow, GCC, libmgba-dev, binutils-arm-none-eabi e as [dependências do Porymap 6.3.1](../../../tools/porymap/README.md), execute em Bash.

```bash
set -e
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=tools/hoenn:tools/porymap
pack=mods/hoenn/gen1-4-praia-dewford
work=$(mktemp -d)
mkdir "$work/base"
for f in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba roms/SHA256SUMS Porymap/Journey-Gen1-4.zip
do
    git show "345eade:$f" > "$work/base/${f##*/}"
done
python3 "$pack/montar.py" "$work/base" "$work/nova"
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 "$pack/provar.py" "$work/mgba.so" "$work/base" "$work/nova/roms" "$work/provas" "$ed"
done
python3 -m unittest -v test_gen1_4_praia_dewford test_gen1_4_pallet_rota115
python3 tools/porymap/migrar.py conferir
```
