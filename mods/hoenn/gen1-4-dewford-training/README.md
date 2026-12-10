# Balcão de treino de Dewford · Gen 1–4

Aplique o BPS da sua edição à ROM da campanha do #161. O balcão fica na frente da barraca de Hyper Training no trecho de Route 107 ligado a Dewford. Fale com o treinador e escolha **EV supplies** para comprar vitaminas, berries ou o Fresh-Start Mochi. **Hyper Training** leva ao atendimento original e **Leave** encerra a conversa. [Como testar, trajeto e resultados nas duas edições](../../../Aqui/ia5-camaras-e-treino/README.md)

| Edição | SHA-256 da ROM de entrada | SHA-256 da candidata |
| --- | --- | --- |
| [Normal.bps](Normal.bps) | `bb152f6414d0deb4bf235e376fac3f9fc8fb898f62afd7869da724d011fe57da` | `10f6d497c7d4f49081731b2683641bbeb292ff36ac95c550ebb74a8985ecd04e` |
| [Hard.bps](Hard.bps) | `b2b30bdf5003f66ac2a8b6cd7eb5090b600ebbfc6b479fd060c9a96fa54c9be5` | `cc725094e5a8cc23cebd8abe5bda099e0cbd570ff4041adef1ded38eaf6e83bd` |

O montador também gera a candidata a partir da ROM de entrada. Para a integração com outras camadas, o ponto de entrada do script original fica no offset `0x3f2bd6` e o novo menu começa em `0x1ff1800`. O redirecionamento preserva as referências antigas ao treinador. O montador confere o script original e o espaço livre antes de escrever. [Montador](build.py) · [Script da barraca](counter.s) · [Hashes dos BPS](validation.json)

## Aplicar sobre a costa e o Atlas do PR #169

Para compor a loja sobre a candidata da IA 1, use o montador com a ROM produzida pelo #169 na revisão `0510ad58`. As duas edições passaram novamente pelo teste completo do balcão, incluindo a caminhada desde o porto e o Continue. Os 127 bytes alterados pela loja em cada edição têm o mesmo valor de origem nas duas bases. A composição preservou todos os demais bytes da candidata da costa. [Conferência por edição](../../../Aqui/ia5-camaras-e-treino/costa-169.json) · [Revisão da costa testada](https://github.com/brunotellesbt-sys/AiKalicaAiCrlBR/pull/169)

```sh
python3 mods/hoenn/gen1-4-dewford-training/build.py costa-Normal.gba costa-loja-Normal.gba
python3 mods/hoenn/gen1-4-dewford-training/build.py costa-Hard.gba costa-loja-Hard.gba
```
