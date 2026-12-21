# Ever Grande e Rotas 127 e 128

[Galeria](../../../docs/design/ever-grande/README.md) · [Normal](provas/Normal.zip) · [Hard](provas/Hard.zip) · [Arquivos e hashes](manifest.json) · [Aviso #328](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/issues/328)

## Praça e residência

Na Gen 1–4, a porta 5 de Ever Grande, em (21, 48), abre o Poké Mart 96.95. O interior usa o piso J63 e o atendimento de Sootopolis. Os dois lados do tapete levam à rua em (21, 49). A faixa atrás do telhado continua livre. A vendedora de Mega Stones e a placa permanecem no lugar. O poste direito usa o desenho e a colisão do esquerdo.

Na base do #330, a família do Max Revive ainda dependia da porta 5. A revisão `97f639f` da L1 continha o aviso e reservava o prédio da esquerda. Para manter os dois presentes disponíveis, `family_access` liga as salas 86.0 e 86.1 pela escada do fundo. A porta 4 em (14, 48), a fachada da esquerda, os ocupantes, as falas e as condições de entrega permanecem. A escada aparece ao carregar as duas salas. As grades J59 e J60 são compartilhadas com outras cidades e ficam intactas.

**Para a integração com a L1** · A ligação vale até a chegada dos quatro andares. Ao integrar o prédio de Steven, substitua essa ligação pelos acessos definitivos, mantendo as flags 0x1B3E e 0x1B3F. Reserve o slot 96.95 da tabela 0x153F000 para o Mart. O comércio e a residência usam cabeçalhos distintos. A rotina de retomada, o GPS, a loja e a ligação das salas ocupam a faixa 0x51AB00–0x51AEFF.

## Costa e Atlas

- J9, Ever Grande. O paredão acima do ginásio termina em uma frente contínua. A área abaixo agora tem dois patamares com flores. A borda sul usa o filtro de mar aberto e a mesma linha de pedras vista de Coast 03. A passagem de Surf em x=17–22 fica livre.
- J43, Rota 127. A base da montanha termina em y=29, x=75–79. Pedras visíveis acompanham a face da água que já tinha colisão a partir de y=54. A ligação com Coast 19 continua aberta.
- J44, Rota 128. Cinco rochedos saem inteiros em x=68–81, y=27–31. A água rasa junto à praia mantém a própria altura. No Atlas, a linha azul chega à costa nas duas escalas. O marcador segue o eixo das rotas 127 e 129 e a curva para Ever Grande.

## Reprodução

Na raiz do projeto, use as duas ROMs e o ZIP do Porymap da revisão `fab8214` em `BASE330`, o caminho da biblioteca de campo do mGBA em `LIB` e um destino novo em `OUT`. A montagem usa o Porymap 6.3.1 e o compilador ARM do projeto.

```sh
python3 tools/porymap/instalar.py
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=tools/hoenn:tools/porymap
mod=mods/hoenn/gen1-4-ever-grande
python3 "$mod/montar.py" "$BASE330" "$OUT"
for ed in Normal Hard; do
    python3 "$mod/provar.py" "$LIB" "$BASE330" "$OUT/roms" "$OUT/provas" "$ed"
done
python3 tools/porymap/migrar.py conferir
python3 tools/hoenn/gen1_4_downloads.py
```

A triagem de terreno cobre os recortes de J9, J43 e J44. Para a loja, o banco interno ainda não tem regra cadastrada no revisor de terreno. A prova usa o jogo no mGBA, com uma compra de Hyper Potion por 1.500, conferência de saldo e bolsa no Continue e saída por ambos os lados do tapete. Cada ZIP inclui os saves, os resultados e as capturas da edição.
