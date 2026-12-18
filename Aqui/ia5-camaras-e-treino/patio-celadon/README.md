# Pátio e praia de Celadon

[Normal e Hard](../../../roms/README.md) · [Mapas completos de Celadon](celadon.png) e [do canal](canal.png) · [Provas das duas edições](mgba.zip) · [Grade e montagem](../../../mods/hoenn/gen1-4-patio-celadon/README.md)

O piso branco continua até o porto. A praia tem uma pedra inteira de 2 × 2 células à esquerda e outra à direita, entre a mata e a água. Ainda é possível descer pela areia nos dois lados da casa.

| Posição no jogo | Antes, #284 | Depois |
|---|---|---|
| Pátio, (44, 33) | ![Linha verde](patio-antes.png) | ![Piso contínuo e dois cantos de grama](patio.png) |
| Lado direito, (29, 12) | ![Areia bloqueada a leste](leste-antes.png) | ![Pedra leste](leste.png) |
| Lado esquerdo, (8, 13) | ![Areia bloqueada a oeste](oeste-antes.png) | ![Pedra oeste](oeste.png) |

As capturas da tabela são da Normal. O [ZIP do mGBA](mgba.zip) inclui a Hard, os registros de passos, os hashes, os três saves novos por edição e as telas após Continue. Os mapas completos acima são renderizações do projeto do Porymap com os objetos.

## Teste por edição

Parti de cópias da bateria de 24 insígnias, com texto FAST e emulação sem limite de quadros. Ajustei a posição inicial e o repelente no ambiente de teste. Salvei pelo menu na versão anterior e abri cada bateria na versão nova. Usei os controles do jogo para os percursos e para salvar novamente, reiniciar e continuar.

- **Pátio.** Passei pelas cinco células corrigidas, desci pelo centro da calçada, atravessei a divisa até (14, 3) no canal e voltei a (44, 33) na cidade.
- **Praia.** Mantive a direção contra a pedra por 32 quadros em cada uma das linhas 12 e 13. Nos quatro pontos o personagem permaneceu na areia. Desci pelas colunas 8 e 29 até a linha 15 e retornei.
- **Continue.** Os três pontos conservaram a posição e a movimentação a pé. Na troca de versão, use a bateria do jogo pelo menu Continue. Estados instantâneos do emulador ficaram fora do teste.

Para repetir, use a pasta de entrada e a saída da [montagem](../../../mods/hoenn/gen1-4-patio-celadon/README.md) com libmgba instalada.

```sh
cc -O2 -shared -fPIC Aqui/ia5-camaras-e-treino/golpes/estado.c -lmgba -o "$tmp/estado.so"
for ed in Normal Hard
do
  IA5_ROMS="$tmp/saida/roms" python3 Aqui/ia5-camaras-e-treino/patio-celadon/prova.py "$tmp/estado.so" "$ed" "$tmp/roms" "$tmp/provas"
done
```
