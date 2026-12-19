# IA 5 · Fallarbor, Norman e Wally

[ROMs atuais](../../../roms/README.md) · [Montagem](../../../mods/hoenn/gen1-4-wally/README.md) · [Projeto Porymap](../../../Porymap/README.md)

## Seven Island e canal da Rota 114

| Posição do jogador | Normal | Hard |
|---|---|---|
| Entrada de Sevault Canyon (15,10) | [Encosta](Normal/sevault.png) | [Encosta](Hard/sevault.png) |
| Surf junto ao barco (17,8) | [Passagem](Normal/barco.png) | [Passagem](Hard/barco.png) |
| Canal 96.8 (5,4) olhando para a Rota 115 | [Praia](Normal/praia.png) | [Praia](Hard/praia.png) |

O [teste das duas câmeras](orlas.py) posiciona o jogador, atravessa a escada e verifica que o movimento no barco e no canal continua em Surf.

## Museu de Fallarbor

Siga a calçada para a esquerda do ginásio de Bugsy. O museu tem a fachada arredondada de Cinnabar e uma sala própria. Na entrada, aceite o ingresso de ₽100. O pesquisador de óculos fica junto à vitrine da direita. Se aceitar ouvir a história das marcas de machado em Hisui, você recebe uma **Black Augurite** para usar em Scyther. É possível recusar e voltar depois ou ouvir de novo. A pedra é um presente único.

| No mGBA | Normal | Hard |
|---|---|---|
| Ponte da Rota 114, lagoa e treinadores | [Ponte](Normal/ponte.png) | [Ponte](Hard/ponte.png) |
| Árvores na divisa oeste | [Divisa](Normal/divisa.png) | [Divisa](Hard/divisa.png) |
| Ginásio sem rochas no telhado | [Ginásio](Normal/ginasio.png) | [Ginásio](Hard/ginasio.png) |
| Fachada e calçada | [Museu](Normal/fachada.png) | [Museu](Hard/fachada.png) |
| Entrada | [Ingresso](Normal/bilheteria.png) | [Ingresso](Hard/bilheteria.png) |
| Pesquisador | [Pergunta](Normal/pergunta.png) e [história](Normal/historia.png) | [Pergunta](Hard/pergunta.png) e [história](Hard/historia.png) |
| Carteira, item e evolução | [Registro](Normal/registro.json) | [Registro](Hard/registro.json) |

Com ₽99, a entrada foi negada e o saldo permaneceu ₽99. Com ₽100, recusar manteve o saldo e aceitar deixou ₽0. O teste entrou pela porta, caminhou até o pesquisador e voltou à frente do museu pela saída. Os pares nas conversas registram a quantidade na bolsa e o indicador de entrega. Recusar deu [0, 0]. Ouvir e repetir deram [1, 1]. A função de evolução da ROM retornou Kleavor (900) tanto na consulta quanto no uso da pedra e zero com um item de controle. O ensaio termina antes da animação.

## Petalburg e Lilycove

Norman apresenta Wally em Petalburg. A vitória leva à despedida e libera o ginásio sem passar pelo tutorial de captura. Em Lilycove, Wally assume o ginásio de Fada e concede a Charm Badge.

| Insígnias totais | 0 | 1 | 2 | 3 | 4 | 5 ou mais |
|---|---:|---:|---:|---:|---:|---:|
| Petalburg | 1 | 2 | 3 | 4 | 5 | 6 |
| Lilycove | 2 | 3 | 4 | 5 | 6 | 6 |

As insígnias definem o tamanho da equipe. Cada ROM calcula os níveis pela média atual do jogador. Em Petalburg vale a faixa de treinador comum, de −5 a +2. Em Lilycove, os demais ficam entre −1 e +4 e o último tem +5, com teto de 100. A forma é escolhida depois do cálculo. No nível 19, Wally usa Ralts. No 20 passa a Kirlia e no 30 a Gardevoir. Assim, até com 12 insígnias e média 5, ele leva seis Pokémon e termina com Ralts.

| Edição | Batalhas no mapa | Gerador nativo |
|---|---|---|
| Normal | [Norman](Normal/pet.png), [Wally](Normal/lily.png) e [vitórias](Normal/batalhas.json) | [16 amostras](Normal.json) |
| Hard | [Norman](Hard/pet.png), [Wally](Hard/lily.png) e [vitórias](Hard/batalhas.json) | [16 amostras](Hard.json) |

Cada integrante aparece no JSON como [espécie, nível]. As batalhas usaram partidas descartáveis com posição, insígnias e equipe preparadas. Depois de registrar o time adversário, o teste aumentou os atributos em combate para acelerar a vitória. A prova cobre as interações locais. Não mede a dificuldade de uma campanha inteira.

## Reprodução

Com libmgba, cabeçalhos de desenvolvimento e Pillow instalados, execute a partir da raiz.

```sh
h=Aqui/ia5-camaras-e-treino/wally
tmp=$(mktemp -d)
cc -O2 -fPIC -shared "$h/../golpes/estado.c" -o "$tmp/estado.so" -lmgba
for ed in Normal Hard
do
    python3 "$h/desafios.py" "$tmp/estado.so" "$ed" "$tmp"
    python3 "$h/batalha.py" "$tmp/estado.so" "$ed" "$tmp/$ed"
    python3 "$h/orlas.py" "$tmp/estado.so" "$ed" "$tmp/$ed"
    python3 "$h/museu.py" "$tmp/estado.so" "$ed" "$tmp/$ed"
done
```
