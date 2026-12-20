# Poké Mart de Pallet · Gen 1–4

[Provas no mGBA](../../../Aqui/provas-ia2-gen1-4/mart-pallet/README.md) · [SHA-256 e arquivos do editor](manifest.json) · [Testes](../../../tools/hoenn/test_gen1_4_mart_pallet.py)

O Porymap 6.3.1 editou 26 casas de PalletTown_Frlg (37.0, J481). Quatro árvores inteiras deram lugar à loja, às flores e à calçada. A passagem pela coluna 6 continua aberta. A fachada ocupa apenas casas anteriormente bloqueadas. A tabela de **Continue** em `0x520000` incorpora as trocas na janela salva e na faixa vizinha visível.

A entrada em (4,21) é a quinta porta. A ordem das duas casas, do laboratório e do porto permanece igual. O mapa PalletTown_Mart_Frlg (96.13) reutiliza J450 sem editar o piso das demais lojas. Só o tapete vermelho em (4,7) devolve o jogador a Pallet. O atendente oferece os dez produtos do balcão de Pewter desde o começo. Um cliente dá uma dica sobre treinar Pokémon. Ambos usam scripts existentes. O evento da encomenda de Viridian permanece restrito à sua loja.

O ponteiro adicional fica em `0x51E0B4`. O cabeçalho, as portas e os objetos usam a faixa reservada `0x524300–0x5243FF`, depois dos textos das rotas de Surf. A montagem confere a base e a área livre antes de gravar. O leitor de grupos mantém compatibilidade com versões anteriores.

## Reprodução

Na raiz, com Python, Pillow, GCC, libmgba-dev e as dependências do [Porymap](../../../tools/porymap/README.md), execute em Bash o bloco abaixo. A montagem verifica o projeto do #314, importa a edição do Porymap, reexporta as ROMs e testa os BPS nos dois sentidos.

```bash
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
export PYTHONPATH=tools/hoenn:tools/porymap
pack=mods/hoenn/gen1-4-mart-pallet
work=$(mktemp -d)
mkdir "$work/base"
for f in roms/Pokemon-Journey-Gen1-4-{Normal,Hard}.gba roms/SHA256SUMS Porymap/Journey-Gen1-4.zip
do
    git show "b9f62b6:$f" > "$work/base/${f##*/}"
done
python3 "$pack/montar.py" "$work/base" "$work/nova"
gcc -shared -fPIC -O2 tools/rom_hacks/mgba_bridge.c -o "$work/mgba.so" -lmgba
for ed in Normal Hard
do
    python3 "$pack/provar.py" "$work/mgba.so" "$work/base" "$work/nova/roms" "$work/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 -m unittest discover -s tools/porymap -v
python3 -m unittest -v test_gen1_4_mart_pallet test_gen1_4_pallet_lago test_gen1_4_ciclismo test_gen1_4_trava_celadon test_gen1_4_saidas_surf test_gen1_4_repel test_gen1_4_downloads
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/hoenn/run_versions_browser.py
```
