# Repelentes desde o início · Journey Gen 1–4

As edições **Normal e Hard** vendem os três repelentes mesmo com zero insígnias. Os preços de compra caíram pela metade. A duração de cada item continua a mesma.

| Item | Antes | Agora | Passos |
|---|---:|---:|---:|
| Repel | ₽400 | **₽200** | 100 |
| Super Repel | ₽700 | **₽350** | 200 |
| Max Repel | ₽900 | **₽450** | 250 |

Ao terminar o efeito, **“Use another?”** aparece se houver mais uma unidade do mesmo tipo. **Yes** usa uma e reinicia a duração completa. **No** ou **B** encerra o efeito e libera os controles. Se o último Super Repel acabou, por exemplo, a mensagem apenas avisa o fim do efeito, mesmo que restem Repel ou Max Repel na bolsa.

## Lojas e compatibilidade

O [inventário original](lojas.tsv) identifica 39 listas de venda, incluindo os estoques básico e ampliado de uma mesma loja. Uma já vendia os três. As outras 38 passam a oferecê-los juntos. A ordem relativa dos demais itens foi preservada, assim como as lojas especializadas e as regras de acesso a cidades e prédios. A primeira compra pode ser feita em Oldale ou Viridian.

O tipo é salvo ao usar o item e sobrevive ao Continue. Uma partida gravada **antes desta atualização** com repelente já em uso só registrou o número de passos. Nesse caso, o jogo mantém o diálogo antigo ao acabar esse efeito. A próxima aplicação pela bolsa registra o tipo. As iscas continuam usando o menu original.

## Implementação

- A [montagem](montar.py) lê a ROM completa do #291 e altera o preço dos itens 114 a 116. Os três já têm o campo de restrição de compra zerado. Os novos estoques mantêm o terminador original e usam ponteiros alinhados.
- A [rotina de campo](lembrar.s) chamada em `0x16EA4C` guarda o item na variável persistente `0x40DF` e devolve a duração nativa. O contador `0x4021` e o bit de iscas conservam seu formato.
- A área reservada começa em `0x472000` e termina antes de `0x472600`. O evento em `0x472040` consulta a bolsa e usa o texto, o menu e a aplicação nativos. Só o caminho afirmativo executa o consumo. As listas começam em `0x472100`.
- Os [hashes e patches reversíveis](manifest.json) valem nas duas edições. O player aplica esta etapa após [encontros](../gen1-4-encontros/README.md). Nenhum mapa foi alterado.

## Testes e reprodução

As [provas do mGBA](provas.zip) incluem o histórico das compras e renovações em JSON, uma bateria com Super Repel ativo e capturas por edição. O [teste de campo](provar.py) parte de um save real de início, com texto rápido e zero insígnias. Ele posiciona o jogador junto ao balcão, compra os três itens em Viridian, Oldale e Pewter pelos menus e confere saldo e quantidades. São nove compras e ₽3.000 gastos por edição.

O teste acrescenta duas unidades de cada item à bolsa para os cenários adicionais. Percorre os primeiros 100, 200 e 250 passos completos. Testa também duas renovações seguidas, No, B, fim de estoque, Continue e uma isca. Nos casos seguintes, adianta a contagem até o último passo e usa o controle para abrir o diálogo.

Para reconstruir, use Python 3, os binutils ARM para GBA e a biblioteca de desenvolvimento do mGBA. Execute na raiz do repositório.

```sh
p=mods/hoenn/gen1-4-repel
tmp=$(mktemp -d)
mkdir "$tmp/base"
for ed in Normal Hard; do
    f="Pokemon-Journey-Gen1-4-$ed.gba"
    git show "c325403b7b220a12e80eebd12b8dfbbad29d8205:roms/$f" > "$tmp/base/$f"
done
python3 "$p/montar.py" "$tmp/base" "$tmp/par"
cc -shared -fPIC -O2 Aqui/provas-ia2-gen1-4/rodada-144/bridge_campo.c -lmgba -o "$tmp/ponte.so"
for ed in Normal Hard; do
    f="Pokemon-Journey-Gen1-4-$ed.gba"
    cmp "$tmp/par/$f" "roms/$f"
    python3 "$p/provar.py" "$tmp/ponte.so" "$tmp/par" "$ed" "$tmp/provas"
done
python3 -m unittest discover -s tools/hoenn -p 'test_gen1_4_repel.py'
python3 tools/hoenn/gen1_4_downloads.py
python3 tools/porymap/migrar.py conferir
```
