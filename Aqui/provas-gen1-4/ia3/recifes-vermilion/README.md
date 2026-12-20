# Rota 97 e faróis de Vermilion

Nas duas edições Gen 1–4, o canal que vem da Rota 18 continua chegando à curva da Rota 26. As pedras acompanham as curvas por fora e a passagem mantém a largura navegável do #307. Na cidade, siga a margem até o farol oeste. A fileira encosta na base, seis casas ao norte do limite anterior.

| Trecho no mGBA | #307 | Após o Continue na nova ROM |
|---|---|---|
| Entrada pela mata | ![Copas com fundo retangular](Normal/mata-antes.png) | ![Entrada com copas escalonadas e pedras inteiras](Normal/mata-depois.png) |
| Ponta da praia | ![Restava uma mancha no chão](Normal/areia-antes.png) | ![Areia contínua](Normal/areia-depois.png) |
| Contorno a leste da ilha | ![Pedras com saltos entre as linhas](Normal/diagonal-antes.png) | ![Curva unida por degraus](Normal/diagonal-depois.png) |
| Farol oeste | ![Água ainda aberta ao sul](Normal/farol-antes.png) | ![Barreira na base do farol](Normal/farol-depois.png) |
| Nadador atrás do porto | ![Posição anterior](Hard/sul-antes.png) | ![Continue a leste do barco](Hard/sul-depois.png) |

## Como testar

- Em JourneyCyclingChannel (96.12), nade de (23,75) até a [última linha](Hard/mata-limite.png). Cruze para a [Rota 18](Hard/mata-outra-margem.png) em (55,0) e retorne. A mata lateral tem copas sobre água e rochedos de quatro peças.
- Caminhe de (28,58) até (26,58) e volte. A mancha verde de quatro blocos saiu, com altura e colisão mantidas. Em Surf, a partir de (31,62), tente avançar a leste em duas linhas sucessivas. Os recifes em (33,62) e (34,61) bloqueiam a saída. O teste de grade confronta toda a máscara de colisão com a anterior.
- Em VermilionCity_Frlg (37.5), tente descer de (19,32). No #307 o jogador passava. Agora encontra a fileira em y=33. Repita após carregar o SAVE antigo em (19,33) e confira a mesma barreira. O SAVE em (34,38) volta para (37,32), ao lado do barco. Em ambos os casos, salve pelo menu e reinicie novamente. A posição corrigida permanece.

## Comparação dos recifes

A luz mudou entre as duas sessões do mGBA. A pedra que já existia na curva, na coluna 9 e linha 4 da tela, permite conferir a mudança de paleta nas duas edições. O teste fixa as cinco cores de cada sessão e compara posição e sombra em todos os 48 pixels de cada pedra visível por inteiro. Ao lado do farol oeste, o personagem em Surf cobre oito pixels da última pedra. Os outros 40 precisam coincidir com a referência.

## Origem das provas

O [roteiro](campo.py) usa a infraestrutura de teste do projeto para criar seis baterias por edição na ROM do #307. A preparação posiciona o personagem, acelera o texto e aplica repelente. Na ROM nova, os percursos partem dessas baterias, com o controle do mGBA, sem reposicionar o jogador externamente. Cada colisão exige três tentativas. O teste confere o estado depois de cada movimento, a posição e a sequência das duas cópias internas do SAVE e o hash de cada arquivo. São provas locais com baterias de teste, sem certificar a campanha ou outras áreas.

| Edição | Antes | Depois | Exemplo de retorno |
|---|---|---|---|
| Normal | [6 baterias](Normal/antes.json) | [42 ações](Normal/depois.json) | [Farol oeste](Normal/antigo-retorno.png) |
| Hard | [6 baterias](Hard/antes.json) | [42 ações](Hard/depois.json) | [Farol leste](Hard/sul-retorno.png) |

[Saída da Rota 104](../saida-104/README.md) · [Montagem, hashes e reprodução](../../../../mods/hoenn/gen1-4-saida-104/README.md) · [Regressões](../../../../tools/hoenn/test_gen1_4_recifes_vermilion.py)

O [ensaio da rotina de Continue](../saida-104/README.md#ensaio-adicional-da-rotina-de-continue) cobre também os limites da faixa bloqueada e a repetição da recuperação em memória.
