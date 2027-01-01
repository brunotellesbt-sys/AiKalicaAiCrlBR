# Residência de Blaine em Cinnabar • Gen 1–4

Camada reversível sobre gen1-4-mordida, base do #400. O [manifesto](manifest.json) identifica as entradas, saídas, patches e arquivos do Porymap. A montagem recusa um par de outra versão. Os mapas passam pelo Porymap 6.3.1 e são relidos das duas ROMs. A comparação dos arquivos ocorre antes de empacotar o ZIP.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH"
python3 mods/hoenn/gen1-4-mansao/montar.py BASE SAIDA
PYTHONPATH=tools/hoenn:tools/stability python3 -m unittest tools/hoenn/test_gen1_4_mansao.py
```

BASE contém os dois cartuchos do #400 e SHA256SUMS. SAIDA deve ser uma pasta nova. Confira o ZIP e o par publicados com `python3 tools/porymap/migrar.py conferir` na raiz após atualizar as pastas do repositório.

## Geografia e eventos

- J489, 37.8, mantém o tamanho e as conexões. A loja conserva o índice 4, agora em (19,16), com os retornos de 46.7. A casa da família continua no índice 6 em (14,4). A nova entrada em (19,11) usa o índice 7. A balsa segue em (13,18). Sua faixa de água em x11–14 foi preservada. Na última linha, apenas x20–21 mudaram para recife raso.
- 96.112–115 usam J768–771, índices sem mapas ativos na base. Cada planta tem os próprios eventos. Os quatro interiores compartilham uma cópia privada da paleta residencial, com piso de madeira e tapeçaria vinho. A cama de madeira usa doze tiles originais e espelhamento. Os bancos residenciais das outras casas ficaram intactos.
- 96.53 recebe uma indicação para quem veio de outra cidade. Na origem 33 o jogo continua substituindo sua sala por 96.110, agora só com os quatro atores familiares. 96.111 permanece o quarto. Os dois atores retirados passam ao 4º andar com os mesmos scripts. O carregamento verifica a vitória em 0x11A7 e controla a flag temporária 0x1C.
- Bill e o jogador contornam a fachada pelo corredor x22. A rotina de Continue em 0x51FD14 chama primeiro a de Ever Grande e respeita o destino pendente. A identificação da planta anterior usa o raio do objeto parado de Bill. O save antigo recebe a grade nova e, se necessário, uma posição livre. Na casa antiga, os modelos de Blaine permitem atualizar os atores sem reiniciar a campanha. Não há campo novo no save.
- Reserva de ROM de 0x1545060 até 0x1545D60 exclusivo. Os demais intervalos estão no [registro](../../../tools/stability/addresses.json). Para conferir a rotina Thumb, monte retomar.s com os comandos do início de montar.py e compare o binário com RESUME. Não editar um arquivo .gba isoladamente.

## Acabamento da loja

O fundo de grama de 0x040 e 0x063 aparecia através das quinas da loja. A grade J489 usa 0x6F2 em (17,16) e 0x6F3 em (20,16). As variantes ocupam dois registros vazios do banco secundário. Combinam os quatro tiles de fundo de 0x0D9 com a frente e os atributos das peças originais. As outras lojas conservam os tiles anteriores. As provas verificam as duas camadas e a colisão separadamente.

## Integração com outros PRs

O #401 revisa rotas e a vista da balsa em mapas vizinhos. Esta camada parte da main do #400 e mantém separado o #401 revisado em 0d30295c. Após integrar a primeira camada, remonte a segunda a partir do par integrado, atualize a dependência e os hashes, verifique a linha sul de J489 e a balsa nas duas câmeras. Preserve os dois desvios de Continue e confira novamente os saves. Evite resolver os binários escolhendo apenas um dos lados.

[Galeria](../../../docs/design/mansao/README.md) · [Provas](../../../Aqui/mansao/README.md)
