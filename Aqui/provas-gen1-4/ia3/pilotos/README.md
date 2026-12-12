# Três corredores de Surf da Gen 1–4

**Normal e Hard, candidatas privadas v12.** O Atlas perdeu nove pontos azuis e a navegação perdeu as mesmas faixas em oito mapas. As duas versões ainda usam a costa privada de Lavender. A integração com a campanha e os downloads cabe à IA 1. [Escopo da IA 3](../../../ESBOCO-CAPTURAS-GEN1-4.md#ia-3--corredores-de-surf-redundantes-e-acabamento-do-atlas) · [Fonte da migração anterior](../lavender-v10/README.md)

## O que mudou

As colunas com imagens mostram a mesma casa em cada par. O mGBA executou a Normal e a Hard. A tabela exibe a Normal. Clique nas capturas de campo para ver as composições completas dos layouts vizinhos. O fundo cinza delimita o que ficou fora de cada composição.

| Trecho | Antes na v11 | Depois na v12 |
| --- | --- | --- |
| Faixas paralelas em Sea124 e Sea144 | [![Canal duplo](antes/paralela-mgba.png)](antes/paralela.png) | [![Passagem pela faixa norte](depois/paralela-mgba.png)](depois/paralela.png) |
| Largura em Sea237, Sea243 e Sea244 | [![Abertura ao sul](antes/largo-mgba.png)](antes/largo.png) | [![Borda ao sul](depois/largo-mgba.png)](depois/largo.png) |
| Ponta em Sea419, Sea465 e Sea469 | [![Desvio sem saída](antes/recife-mgba.png)](antes/recife.png) | [![Limite antes do desvio](depois/recife-mgba.png)](depois/recife.png) |
| Atlas aberto pelo menu | ![Atlas anterior](antes/atlas.png) | ![Atlas atual da candidata](depois/atlas.png) |

1. **Faixas paralelas.** Entre os dois acessos, a segunda faixa não atendia a uma saída própria. Retiramos (121,60) e (122,60). A passagem em y=59 permite o trajeto nos dois sentidos. Os extremos em x=120 e 123 conservam espaço de manobra. O recorte fica entre os nadadores 11 e 50 e mantém os acessos a Scene015 e Scene018.
2. **Trecho largo.** Retiramos x=103 a 108 em y=74. O jogador navega em linha reta em y=73 por uma faixa de seis casas. O lado oeste mantém o nadador 85. No leste, o nadador 15 conserva sua linha de visão e a curva em x=113–114 continua aberta. Sea237 usa água 0x112B e recife 0x1643. Sea243 e Sea244 usam 0x1170 e 0x15F9. A câmera de origem e a de destino precisam mostrar a água correspondente ao banco de cada lado.
3. **Ponta fechada.** Em (176,99), seguir ao norte terminava num recife. A nova borda termina oito casas antes. A ida e a volta usam o canal a leste em x=178, com passagem por Scene071. A ponta em (160,68) continua servindo ao nadador 67.

O ensaio de retirada em (203,62–63) interrompia o acesso às duas aproximações da ilha em Scene027. O verificador recusou a proposta. O terreno dessa ilha permanece intacto.

## Continue e câmera

| Trecho | Casas retiradas | Vizinhos com ida e volta | Origem do save v11 em coordenadas locais | Destino na v12 | Passos v11 / v12 por edição |
| --- | ---: | ---: | --- | --- | ---: |
| Paralelas | 132 | 24 | Sea144 (12,4) | Sea124 (12,2) | 62 / 88 |
| Largo | 360 | 42 | Sea243 (20,12) | Sea243 (20,4) | 176 / 126 |
| Ponta | 48 | 6 | Sea419 (4,28) | Sea469 (4,4) | 22 / 66 |

A preparação parte do plano de rotas anterior a Lavender, reaplica o recorte do #162 e lê a tabela de cenário da v11. O resultado altera 181 palavras do terreno. As 577 novas casas de cenário incluem a água atrás dos recifes e partes das bordas antigas. Nenhuma dessas casas pode servir de ponto de resgate. A busca verifica os 72 vizinhos livres por ligações recíprocas e exclui os atores. O gerador recusa sobreposição com eventos e posições de resgates mais antigos.

A ROM contém 48 intervalos novos e três destinos. A verificação leu as duas tabelas compiladas e comparou todas as 540 posições com a diferença calculada a partir do mapa anterior. Os 221 intervalos e seis destinos da v11 continuam no início das tabelas. Saves v11 consultam só os novos intervalos. Saves v12 não repetem a migração.

Em cada edição, o ensaio preparou apenas a posição inicial dos três percursos da v11. O jogo gravou cada bateria pelo menu. A v12 abriu esse arquivo diretamente, salvou e abriu de novo. Os percursos da v12 somaram 280 passos, 12 travessias de divisa e sete colisões dirigidas contra recifes. A gravação inclui a aproximação, o movimento e quatro momentos da animação a partir da entrada. Em Sea465 a câmera cruza um mapa de duas linhas. A leitura da posição local ocorre depois da rolagem.

Outras 15 baterias v10 por edição passaram diretamente para a v12, inclusive as enseadas de Lavender e as pousadas antigas. As verificações comparam a posição, a versão gravada e os 872 bytes de flags. Os 540 pontos têm prova de tabela. O teste nativo da v11 privada usou uma bateria por trecho e edição.

Repetimos o teste com as campanhas públicas do #188 e do #191. Em cada versão, preparamos a posição inicial em Surf nas três faixas, gravamos pelo menu e reabrimos o jogo em ambas as edições. Cada um dos 12 saves públicos entrou na v12 por Continue e passou por outro ciclo de SAVE e Continue. O resgate manteve as flags e a posição nova. O arquivo contém 66 baterias, 478 PNGs e as tabelas e relatórios de controle. O ensaio de transferência cobre a migração costeira. As candidatas privadas não incorporam o restante da campanha do #191. Use cópias dos saves para reproduzir os testes.

O marcador do jogador cobre parte do desenho. Por isso, conferimos a cor dos nove pontos a partir de outras posições e movemos o cursor para conferir a ponta no zoom 2×. Dos 36 subpixels, 35 passaram de rota para mar. O detalhe verde em (103,74) permaneceu. A auditoria dos 663 layouts conectados coincidiu antes e depois. Ela não cobre automaticamente todos os estados de scripts.

[Provas das duas edições](provas.zip) · [Validação](../../../../tools/hoenn/test_surf_pilots.py) · [Preparador](../../../../tools/hoenn/prepare_surf_pilots.py)

## Pokédex e canal de Sea465

A ponta retirada em (176,99) ainda constava na AREA de Finneon e Lumineon. As 12 casas navegáveis restantes do mesmo mapa pertencem ao ponto (178,99). O percurso passou por (20,0) e (20,1) em Sea465 nos dois sentidos. Dos 20.312 bytes da tabela de localizações, só mudaram as duas coordenadas X. O mapa de origem e as tabelas de encontros continuam os mesmos.

O teste no mGBA revelou um segundo defeito. Cada espécie tinha 130 registros válidos, mas a tela só mostrava os 32 primeiros. Sea465 era o 99º. A Gen 1–4 agora usa cinco páginas de 32, 32, 32, 32 e 2 marcadores, reaproveitando os mesmos 32 sprites. Em 1×, cima e baixo mudam de página. Em 2×, percorrem os pontos e atravessam a divisão das páginas. A alterna o zoom e B fecha a tela. A segunda linha da legenda cabe na janela revista.

| Finneon na v11 Normal | Finneon na v12 Normal | Lumineon na v12 Hard |
| --- | --- | --- |
| ![Primeira página e legenda cortada](antes/area.png) | ![Quarta página da AREA](depois/area.png) | ![Sea465 com ampliação](depois/area-2x.png) |

O [ensaio da Pokédex](area.py) usa uma cópia descartável da bateria de 24 insígnias da IA 2. A função nativa marca a espécie como vista para que seja possível consultar a AREA. Em seguida o ensaio usa o controle. Confirmamos a falha original, a volta circular, a mudança de página nos dois sentidos e os pixels do marcador nas duas escalas. Wailmer serviu de controle com uma única página de 32 pontos. O ensaio não mede taxa de encontro nem comprova a captura.

## Aplicação dos critérios ao restante do Atlas

A [triagem](triagem.tsv) agrupou 70 quadrados azuis de 2×2 em oito áreas contíguas e encontrou 78 pontas com no máximo um vizinho azul ortogonal. A janela de inspeção inclui uma casa de margem para as ligações. A coluna de usos registra o que há nas proximidades. Uma indicação de preservação protege o ramal até que exista prova de uma alteração segura.

- As oito áreas largas e 69 pontas ficam preservadas por causa de acessos, terrenos especiais, atores, mergulhos e trechos sob símbolos. A largura sozinha não autoriza corte.
- As nove linhas com «revisar em campo» deram origem ao [percurso na Normal](pontas/Normal/pontas.json) e ao [percurso na Hard](pontas/Hard/pontas.json). Cada edição partiu da casa central do ponto vizinho em uma bateria preparada, entrou nas nove pontas, encontrou três faces fechadas em cada uma e voltou pelo mesmo caminho. Foram 280 passos adicionais e 27 colisões por edição.
- Os pontos (23,97), (57,101), (91,98), (96,99), (114,85), (141,39), (157,69), (168,106) e (169,43) ficam junto de símbolos ou terra no Atlas. São candidatos a revisão visual da extremidade. Nenhum dos nove recebeu corte nesta entrega. Conferir a finalidade do símbolo e a existência de outros acessos antes de alterar o traçado. Esse levantamento não cobre todas as rotas não adjacentes entre si.

## Reprodução e integração

Usar ARM GCC 14.2.1, binutils, Pillow e a biblioteca mGBA. A fonte v11 é a privada do #180. O gravador compara as oito grades originais com as da campanha #188. Para testar também o #191, aplica o BPS autenticado de Birth Island a uma cópia da mesma edição do #188. A cópia da v11 deve incluir os marcadores ocultos e os arquivos de compilação. Os diretórios de ROMs contêm Normal.gba e Hard.gba. A partir da raiz, definir V11, V12, ROMS161, CAMPANHA188, BRIDGE e OUT com caminhos absolutos. V12 e OUT devem apontar para novos diretórios de trabalho.

```sh
set -eu
export PYTHONPATH="$PWD/tools/hoenn"
d=Aqui/provas-gen1-4/ia3/pilotos
mkdir "$V12" "$OUT"
cp -a "$V11/." "$V12/"
python3 tools/hoenn/prepare_surf_pilots.py "$V12"
make -C "$V12" -j4
python3 "$d/mapas.py" "$V11" "$OUT/antes"
python3 "$d/mapas.py" "$V12" "$OUT/depois"
python3 tools/hoenn/audit_neighbor_layouts.py --source "$V11" --output "$OUT/antes.json"
python3 tools/hoenn/audit_neighbor_layouts.py --source "$V12" --output "$OUT/depois.json"
python3 "$d/inventario.py" "$V12" "$OUT/triagem.tsv"
cmp "$d/triagem.tsv" "$OUT/triagem.tsv"
for ed in Normal Hard; do
    python3 "$d/percorrer.py" "$V11" "$V12" "$ROMS161/$ed.gba" "$CAMPANHA188/$ed.gba" "$BRIDGE" "$ed" "$OUT/provas/$ed"
    python3 "$d/area.py" "$V11" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" 11 "$OUT/provas/$ed/area/v11"
    python3 "$d/area.py" "$V12" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" 12 "$OUT/provas/$ed/area/v12"
    python3 "$d/pontas.py" "$V12" "$ROMS161/$ed.gba" "$BRIDGE" "$ed" "$OUT/pontas/$ed"
done
python3 "$d/empacotar.py" "$OUT/provas" "$OUT/antes.json" "$OUT/depois.json" "$OUT/provas.zip"
python3 -m unittest discover -s tools/hoenn -p test_surf_pilots.py -v
```

Os testes do repositório conferem as provas arquivadas. O relógio, as animações e as baterias de outra execução podem produzir arquivos diferentes. Conservar a saída nova separada.

| Candidata privada v12 | SHA-256 |
| --- | --- |
| Normal | `79eecd8bcbc0216a82a636cb6c43613bd3a857c9264bc0a2c7b681e458e020f1` |
| Hard | `68ad2887a7b4e3aaba9806b47dd563fd0d64b3c6ac50434ab82461ffdecd2510` |

O ELF da v12 tem SHA-256 `858bbb45784fd3919e473b5dac5c804273a86ff22b1824ef0ccb97524f87d522`. A ROM compilada antes da aplicação dos dois perfis tem SHA-256 `2017ec32886fca621f5315f307c1e6389d94da2681265e34f8cdaa823556dcdb`. Uma cópia intermediária sem a paginação final precisa ser refeita a partir da v11. O preparador recusa seu reaproveitamento.

Na campanha integrada, preservar as pistas de habitat da IA 5. O rodapé de três linhas de tiles já está presente nessa base. Incorporar a navegação e o contador sem duplicar a janela nem sobrescrever as pistas. Repetir os testes com as pistas e com Wailmer, Finneon e Lumineon no binário integrado.

A IA 1 deve conciliar a nova tabela de migração, a versão de geometria e os mapas com a campanha e repetir as provas nos binários integrados. A curva de Surf para leste ao norte do porto de Lavender e o desembarque da Moon-Dream Cave continuam pendentes. Combinar a entrada com a IA 4 e conferir os encontros e a AREA com a IA 5. As salas internas do #184 usam as portas anteriores.

## Estudo da próxima curva ao norte de Lavender

O ponto (96,37) serve ao porto. Sea000 tem seis casas de água por linha entre dois recifes e a nadadora 63 ocupa (2,3), com visão de três casas para leste. O estudo mantém esse mapa e a ligação ao sul com Coast07. Para comparar direções, usamos o mesmo limite de estudo em x=103. A praia ainda precisa de uma posição em conjunto com a IA 4.

| Caminho a partir de (96,37) | Novas casas no cálculo da rota | Menor distância até o retângulo de Scene000 | Observação |
| --- | ---: | ---: | --- |
| Subir até (96,35) e virar a leste | 432 | 11 | (96,35) parece mar em 1×, mas contém um detalhe de costa em 2×. |
| Subir até (96,36) e virar a leste | 384 | 3 | Passa perto demais de Scene000 para presumir que a câmera ficará livre. |
| Subir até (96,36), seguir até (97,36), subir a (97,35) e continuar a leste | 432 | 11 | Todos os pontos usam mar nas duas escalas. Primeira opção a testar com o desembarque. |

Para repetir a triagem, retirar do plano de atlas-approved-routes os pontos de Lavender e dos três cortes. Aplicar `rasterize` antes e depois de acrescentar cada traçado e comparar as casas novas com os retângulos dos mapas. A distância soma os deslocamentos horizontal e vertical até a casa mais próxima em x=793–817, y=297–321. Conferir também os quatro subpixels de cada ponto em `sWorldDetailPixels`. Em (96,35), os bytes são 0x13 e 0x11. Nenhuma das três simulações sobrepôs as casas novas aos mapas gerados. Ainda faltam as bordas, a ligação real, a câmera e a prova de ida e volta. Esta v12 não acrescenta a curva.
