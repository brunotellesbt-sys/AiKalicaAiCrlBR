# Grama de encontro nas ilhotas

Na ilhota de Natu, ao sul de Three Isle Port, a areia também iniciava batalhas. Agora os encontros terrestres acontecem na grama alta. As bordas continuam livres para caminhar. Natu mantém os 20% da família na [tabela de encontros](../gen1-4-encontros/README.md).

O Porymap recebeu 130 casas de grama em 13 ilhotas dos mapas 90.60, 90.62, 90.64, 90.66, 92.50, 94.10 e 94.11. Foram preservados o NPC em (13,26) de 92.50, os contornos da praia, as conexões, o Surf, a pesca e as chances originais. A regra especial de encontro do Atlas exige grama alta em vez de areia. O Continue atualiza os blocos antigos do save.

A [montagem](montar.py) parte das duas ROMs do #301. O [manifesto](manifest.json) contém as somas e grades. O [teste de campo](provar.py) salva na posição da foto, abre Continue na ROM atualizada e consulta o terreno e a regra de encontro no mGBA.

```bash
p=mods/hoenn/gen1-4-ilhotas
d=$(mktemp -d)
python3 "$p/montar.py" "$BASE" "$d/par"
for ed in Normal Hard; do
    python3 "$p/provar.py" "$LIB" "$BASE" "$d/par/roms" "$d/$ed" "$ed"
done
```
