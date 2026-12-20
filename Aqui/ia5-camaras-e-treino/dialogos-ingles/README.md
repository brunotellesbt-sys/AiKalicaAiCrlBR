# Diálogos em inglês · Gen 1–4

Na versão do #316, falar com a família antes de escolher o parceiro ou visitar um clube de ciclismo ainda abria uma mensagem em português. A busca pelo texto codificado nas duas ROMs também encontrou falas, placas, nomes e pistas em outros pontos do jogo.

| Onde | Registros por edição | O que foi traduzido |
| --- | ---: | --- |
| Eren e Luffy | 26 | Oito apresentações, oito conversas depois da luta, a mensagem de vitória, a condição de entrada e os oito destinos |
| Pokédex | 4 | Dicas para Chikorita, Bayleef, Meganium, Masquerain, Swablu, Altaria e Phione |
| Celadon e Rota 26 | 11 | Oito falas de treinadores, placa e dois nomes locais |
| Família | 10 | Escolha do parceiro, Good Rod, Mach Bike, bolsa cheia e despedida |
| Mauville e Cerulean | 12 | Convite, seis ciclistas, vendedor e prêmio de cinco Star Pieces |

A [lista completa](../../../mods/hoenn/gen1-4-dialogos-ingles/english.tsv) é comum às duas edições. O [teste](../../../tools/hoenn/test_gen1_4_dialogos_ingles.py) lê os 63 endereços em cada ROM, verifica os limites das linhas, procura cópias integrais dos textos antigos e compara todos os bytes fora desses intervalos com o #316. Os BPS restauram a base original nas duas edições.

## Amostra no mGBA

| Edição | Em casa, antes da escolha | No balcão do clube |
| --- | --- | --- |
| Normal · `8bc99789` | [Pai](Normal/family.png) | [Mauville com cinco insígnias](Normal/mauville.png) |
| Hard · `4a9bb72d` | [Mãe](Hard/family.png) | [Cerulean com seis insígnias](Hard/cerulean.png) |

O [roteiro](provar.py) prepara a posição, o parentesco e as insígnias em cópias descartáveis de início de jogo. A interação com A chama o evento original. As quatro conversas abriram em inglês e devolveram o controle ao jogador. A cobertura das demais falas é por leitura da ROM. A busca por palavras e caracteres em português pode deixar escapar frases curtas ou codificações diferentes.

Para repetir a amostra, use Pillow e a biblioteca de desenvolvimento do mGBA na raiz do repositório.

```sh
tmp=$(mktemp -d)
h=Aqui/ia5-camaras-e-treino
cc -O2 -fPIC -shared "$h/golpes/estado.c" -o "$tmp/estado.so" -lmgba
python3 "$h/dialogos-ingles/provar.py" "$tmp/estado.so" Normal "$tmp"
python3 "$h/dialogos-ingles/provar.py" "$tmp/estado.so" Hard "$tmp"
```

A [montagem](../../../mods/hoenn/gen1-4-dialogos-ingles/README.md) comparou os 11.487 arquivos do projeto Porymap com as duas ROMs. A inicialização no navegador passou e os dois arquivos preparados para o Pages local coincidiram byte a byte com os [downloads](../../../roms/README.md). A publicação pública depende da integração na main.
