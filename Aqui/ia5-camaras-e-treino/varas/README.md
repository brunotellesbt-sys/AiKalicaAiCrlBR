# Varas de pesca nas duas Gen 1–4

**Quem já tem a Old Rod ou a Super Rod na bolsa ou no PC pode visitar os dois pescadores sem receber outra cópia.** Na base do #202, os pescadores de cada região só consultavam o próprio registro de entrega. Era possível acumular duas varas do mesmo tipo. A Good Rod já verificava a posse e serviu de controle.

| Vara | Pescador de Hoenn | Pescador de Kanto | Quantidade após os dois, no #202 | Na candidata |
| --- | --- | --- | --- | --- |
| Old Rod | Dewford | Vermilion | 2 | 1 |
| Good Rod | Rota 118 | Fuchsia | 1 | 1 |
| Super Rod | Mossdeep | Rota 12 | 2 | 1 |

## Retomada na v12 do #205

O #205 partiu da campanha do #200 e incluiu a paginação do #202. A correção das varas entrou na main separadamente pelo #204. **A v12 distribuída ainda entregava duas Old Rods e duas Super Rods.** A IA 5 preparou [patches para essa base](../../../mods/hoenn/gen1-4-varas/README.md).

Nas duas edições, o mGBA abriu os seis saves da primeira entrega, visitou o fornecedor da outra região e comparou a v12 com a candidata. O teste posiciona o personagem perto do segundo fornecedor e usa os controles na aproximação, conversa e saída. A candidata manteve uma unidade nas duas ordens após novo SAVE e Continue. Reabrimos também as três capturas de cada edição e conferimos a posição, a vara, o atalho e a Pokédex.

[Normal v12](v12/Normal.json) · [Hard v12](v12/Hard.json) · [12 saves depois do segundo pescador](v12/saves.zip) · [Ensaio](retomar_v12.py)

## Caminho e persistência

Nas duas edições, cada região foi a primeira em uma cópia independente da bateria de [24 insígnias](../../provas-ia2-gen1-4/24-insignias). A IA 5 posicionou o personagem do lado de fora de cada casa ou perto do pescador ao ar livre. A entrada, o caminho até o ator, a conversa e a saída usam os controles. A troca entre cidades foi preparada. A prova não cobre a viagem completa entre elas.

Para cada um dos seis fornecedores, o teste encheu os 96 espaços de itens-chave, tentou receber a vara e saiu. Depois de restaurar o bolso, voltou e recusou a oferta. As duas tentativas deixaram o item pendente. Na terceira visita, recebeu a vara, salvou pelo menu e reabriu a partida. Tanto o colega da outra região quanto o primeiro pescador respeitaram a entrega.

As cópias de controle também começaram com o item no PC, na bolsa sem registro ou já duplicado. Os scripts preservaram as quantidades. Se existe um único registro antigo e a vara sumiu da bolsa e do PC, o outro fornecedor ainda pode entregar a Old Rod ou a Super Rod. A correção não apaga cópias antigas nem reabre ofertas com os dois registros já gravados.

## Capturas confirmadas no mGBA

| Vara recebida | Partida e posição da margem | Espécie na Normal e na Hard | Ponto na tabela AREA |
| --- | --- | --- | --- |
| Old Rod | Fase inicial, Dewford (14, 11) | #298 Azurill | (28, 107) |
| Good Rod | Fase final, Rota 118 (28, 9) | #091 Cloyster | (66, 86) |
| Super Rod | Fase final, Rota 12 (9, 84) | #321 Wailord | (94, 39) |

Em Dewford, a partida começou no [Centro Pokémon](../../provas-ia2-gen1-4/luffy-rota13/Dewford-equipe-curada.sav) nas duas edições. O personagem saiu, caminhou até o pescador e seguiu até a água. Nas rotas, o ensaio começou no exterior, junto ao fornecedor ou à porta. A IA 5 preparou o atalho SELECT para a vara recebida e uma Master Ball. O mGBA executou o lançamento, a fisgada e a captura com os controles, texto FAST e avanço sem limite de quadros. O teste cruzou cada espécie com o mapa da tabela AREA. Após SAVE e Continue, conferiu o registro de captura, a vara e a posição.

**A espera em Dewford é maior.** A função de pesca aplica o fator local de 15% e arredonda para baixo. Com chances de base de 25%, 50% e 75%, devolveu 3%, 7% e 11%. Nas duas rotas, devolveu os valores de base. Nestas partidas, Azurill apareceu no 34º lançamento. O número de tentativas varia com o sorteio. O ajuste de entrega preserva essas probabilidades.

## Arquivos para reprodução

[Normal](Normal.json) · [Hard](Hard.json) · [18 baterias de teste](saves.zip) · [Montagem dos patches e execução](../../../mods/hoenn/gen1-4-varas/README.md)

O arquivo com o nome da cidade ou rota contém o SAVE após a primeira entrega, antes de procurar o segundo fornecedor. Os arquivos `pesca-709`, `pesca-710` e `pesca-711` guardam as capturas na ordem da tabela. Use cópias de teste. Para verificar as provas sem ROM, rode `python3 Aqui/ia5-camaras-e-treino/varas/conferir.py` na raiz. O verificador lê os registros de entrega, as quantidades decifradas, as posições de pesca e os bits de captura das baterias.
