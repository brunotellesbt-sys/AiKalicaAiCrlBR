# IA 4 · Portas da Moon-Dream na praia 96.6

**Integração após o #243.** A [campanha nas duas dificuldades](../../../ia3/campanha-lunar/README.md) usa estas portas e a margem revisada. As provas abaixo registram o ensaio anterior.

**Seguimento no #230.** A [IA 1 testou a transferência em cópias com índices nativos](../../../../integracao-ia1-pos-228/README.md). Passaram as duas edições no GPS, nas diagonais, no habitat e na AREA. Aquele ensaio manteve a v13 fora da publicação do #230.

Na cópia de teste da campanha do #221, a saída da Moon-Dream leva à areia ao norte de Lavender. A entrada antiga de Five Island agora abre a Gratitude Grotto de Shaymin. A equipe, os eventos de captura e as portas internas seguem a campanha. As duas edições usam o mesmo contorno de 161 casas de areia do #207, registrado pela IA 3 no #220.

| Noroeste | Atrás da caverna | Nordeste |
| --- | --- | --- |
| ![Noroeste](noroeste.png) | ![Norte](norte.png) | ![Nordeste](nordeste.png) |

[Ilha completa](mapa.png) · [Capturas e resultados das duas edições](provas.zip) · [Decisões e limites de integração](../../../../../docs/design/ia4-transferencia-lunar-gen1-4.md)

SHA-256 do ZIP preservado — `b8438671f7ed569fdef490a0555890da16574324e5c100d4731f687e704a1ef1`. Os horários das partidas e as animações podem alterar capturas e hashes de saves em novas execuções.

## Portas e partidas antigas

| Ao usar Continue | Resultado esperado |
| --- | --- |
| Vestíbulo 83.5 | O jogador permanece dentro da caverna. A saída em (14,19) agora leva a 96.6 em (34,20). A reentrada devolve o jogador ao vestíbulo. |
| Praia antiga 92.36 | A porta em (20,17) leva à sala 98.44. A saída do jardim volta a (20,18) na mesma ilha. |
| Cerulean 35.72 | A antiga escada em (5,6) vira piso. Só essa casa muda no cache se ainda contiver a escada. A escada igual em (1,7) continua ativa. |
| Salas 97.15, 97.16 e 98.44 | Uma captura registrada continua valendo. A saída segue o novo destino da respectiva caverna. |

[transferir.py](transferir.py) contém a função `attach(data)` para uma cópia da campanha com o mapa 96.6 já instalado e os endereços de tabelas do #221. Ela exige a ligação recíproca com Sea000, o layout 1833, o terreno do #220 e as quatro portas originais. Recusa a saída provisória de [retorno.py](../../../ia3/lua/retorno.py). Depois usa a [migração dos interiores](../piloto/cavernas.py) e verifica as duas duplas de portas. A entrada em memória fica intacta se houver erro.

## O que passou no mGBA

- Por edição, [partidas.py](partidas.py) abriu 17 saves de [provas.zip da IA 3](../../../ia3/lua/provas.zip) e 12 de [compatibilidade.zip](../../../ia3/lua/compatibilidade.zip). Gravou novamente pelo menu e reiniciou. Os 872 bytes de flags de cada partida permaneceram iguais. As seis colunas da divisa funcionaram nos dois sentidos. Da curva, da areia, das duas quinas e da saída, o personagem alcançou a porta e voltou pelo controle.
- O [percurso](../piloto/teste.py) cobre o porto, a volta de 46 passos em torno da montanha, as duas ordens de captura de Cresselia e Darkrai, Shaymin e o retorno. As três espécies continuam bloqueadas com 23 insígnias. As seis baterias do #161 com capturas passaram por duas retomadas. O teste também verifica as 920 casas de Cerulean, a torre e as seis posições de Sea000 com um save anterior à ligação.
- A câmera conferiu 120 posições na divisa em oito fases da água. O panorama recompõe 35 pares de imagens nativas, usando a segunda câmera para ver as casas cobertas pelo jogador. Os dois arquivos de 848 × 896 saíram idênticos. As três imagens acima são capturas de tela inteiras da Normal. O ZIP inclui a Hard e as retomadas noturnas.
- A Pokédex mostrou os três marcadores em 1× e 2×. Cada captura com a marca acesa tem outra com a marca apagada, para conferir os pixels da costa. A prova prepara posições iniciais e uma Master Ball de teste para as capturas. O emulador roda sem limite de quadros.

## Repetir

Com um checkout completo, Python 3.11 ou posterior sem `-O` e Pillow, a verificação das provas preservadas dispensa a ROM.

```sh
dir=Aqui/provas-gen1-4/ia4/lavender/transferencia
python "$dir/provas.py"
python -m unittest discover -s tools/hoenn -p test_lunar_beach.py -v
```

Para executar as partidas, use binutils ARM, compilador C e libmgba-dev 0.10.5. A entrada pode ser o #215 ou o #221 da edição correta. Na rodada preservada, o #215 serviu para gravar as partidas antigas. O programa recompôs o #221 nas duas ordens e conferiu cada byte contra o BPS da IA 1.

```sh
set -eu
dir=Aqui/provas-gen1-4/ia4/lavender/transferencia
out=$(mktemp -d)
cc -O2 -shared -fPIC tools/rom_hacks/mgba_bridge.c -lmgba -o "$out/mgba.so"
for ed in Normal Hard; do
    python "$dir/ensaio.py" "$ed" "$GAMES/$ed.gba" "$out/mgba.so" "$out"
done
python "$dir/provas.py" --pack "$out" --archive "$out/rodada.zip"
```

**Uso privado.** [ensaio.py](ensaio.py) monta a praia em uma cópia temporária do binário. Usa o desenho provisório das diagonais do piloto e conserva a versão de geometria recebida por cada bateria. A migração v12 → v13, o GPS e o habitat requerem a camada nativa da [IA 3](../../../ia3/lua/README.md). A correção da margem leste está em avaliação. As outras ROMs e o site permanecem inalterados.
