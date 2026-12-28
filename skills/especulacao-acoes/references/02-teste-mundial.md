# Teste próprio: 33 bolsas e 279 ações

Feito em 27/12/2026 com o motor desta skill. As regras foram fixadas **antes** de ver o resultado, com os parâmetros padrão.

## Dados
- **33 índices de bolsas**, quase todos de julho/2006 a julho/2026 ([origem](https://github.com/MohammadrezaAmani/Global-Stock-Market-Indices-Historical-Dataset)). Conferência: as maiores quedas do Ibovespa bateram com a [tabela da Genial/B3](https://analisa.genialinvestimentos.com.br/macro-strategy/analises/maiores-quedas-diarias-ibovespa-historia) (−14,78%, −13,92%, −12,17%, −11,39%, −10,35%). Séries com erro evidente ficaram de fora.
- **279 ações americanas**, 1999 a nov/2017 ([origem](https://github.com/masaok/kaggle-boris-huge-stock-market-dataset)), escolhidas pelo volume de 1999-2000, e não pelo sucesso posterior.
- Índices: custo de 0,30% por ida e volta, caixa a 2% ao ano. Ações: 0,10%. Sem IR.

## Antes de tudo: o juiz é confiável?
| Mercado inventado | Aprovou |
|---|---|
| 100% aleatório (480 estudos) | **0** |
| Com tendência real plantada, setups de tendência (90 estudos) | **74** |

Num segundo teste, com 20 ativos que sobem e caem juntos (mais parecido com a bolsa), caixa a 10,5% e os custos da B3:

| Mercado inventado | Aprovado | Frágil | Reprovado |
|---|---|---|---|
| Aleatório (160 estudos) | **0** | 3 | 157 |
| Regras de tendência boas, ~19% ao ano (24 estudos) | **7** | 8 | 9 |
| Regras de tendência muito boas, ~29% ao ano (24 estudos) | **18** | 0 | 6 |

Ou seja: dificilmente aprova sorte, mas deixa passar muita regra boa. **Reprovado não prova que a regra é ruim.**

## Resultado nas 33 bolsas (mediana)
| | Retorno ao ano | Pior queda | Relação ganho/risco maior que segurar | Queda menor que segurar |
|---|---|---|---|---|
| Comprar e segurar | 4,3% | −60% | | |
| Média longa (200 dias) | 3,2% | −32% | 17 de 33 | 32 de 33 |
| Rompimento (55/20) | 3,7% | −28% | 12 de 33 | 33 de 33 |
| Tendência 12 meses | 2,4% | −32% | 8 de 33 | 31 de 33 |
| Reversão (RSI de 2 dias) | 1,3% | −19% | 0 de 33 | 33 de 33 |

## Vereditos do estudo completo
| Setup | 33 bolsas | 279 ações dos EUA |
|---|---|---|
| Tendência | REPROVADO (macaco 8,7%) | REPROVADO (macaco 79%) |
| Média longa | REPROVADO (macaco 8,2%) | REPROVADO (macaco 82%) |
| Rompimento | FRÁGIL (macaco 2,9%, mas perde de segurar) | REPROVADO (macaco 84%) |
| Reversão | REPROVADO (não rende mais que o caixa) | FRÁGIL (macaco 0,5%, mas perde de segurar) |

"Macaco 8,7%" = 8,7% dos sorteios com o mesmo número de entradas foram tão bem quanto o setup.

## O que isso ensina
1. **Os setups de tendência serviram como freio, não como acelerador.** Cortaram o pior tombo quase pela metade e, em geral, renderam menos.
2. **Nos índices há um pouco de tendência; em ação isolada dos EUA, não apareceu.** Usar média ou rompimento para escolher a hora de comprar uma ação foi pior que sortear a data.
3. **Comprar queda curta acerta muito (60% a 67%) e ganha pouco.** O momento da entrada tem valor real, mas o ganho por operação é tão pequeno que custo e IR consomem. Só faria sentido em papel muito líquido e com custo mínimo.
4. **Acerto alto não é lucro.** O setup com maior acerto teve o menor retorno.
5. **Ajudou mais onde segurar foi ruim** (China, Polônia, Tailândia, Arábia Saudita) e atrapalhou onde a alta foi longa (EUA, Índia, Taiwan).
6. **Força relativa nas 279 ações:** as 20% mais fortes renderam 7,7% ao ano, contra 11,1% da média de todas. O pior mês da aposta "fortes contra fracas" foi abril/2009 (−42,5%), o mesmo tipo de tombo descrito nos estudos.

## Limites deste teste
- Índice não se compra direto; quase todos ignoram dividendos (Ibovespa e DAX incluem). O retorno é na moeda local, sem descontar inflação: Turquia e Paquistão parecem melhores do que foram.
- As 279 ações precisavam existir até 2017. Isso esconde as que quebraram, favorece "segurar" e "comprar queda" e prejudica a força relativa.
- Setup reprovado aqui pode ter uso diferente, por exemplo como filtro de risco. Setup aprovado amanhã ainda precisa de simulação.

## Bolsa por bolsa (retorno ao ano / pior queda)
| Bolsa | Segurar | Média longa | Rompimento | Tendência | Reversão |
|---|---|---|---|---|---|
| Brasil | +6.4% / -60% | +2.0% / -56% | +3.2% / -32% | +0.7% / -45% | +4.0% / -10% |
| EUA S&P500 | +8.7% / -57% | +6.7% / -23% | +2.4% / -23% | +5.0% / -24% | +2.6% / -15% |
| EUA Nasdaq | +12.8% / -56% | +10.5% / -26% | +5.3% / -27% | +8.0% / -30% | +4.0% / -17% |
| Canadá | +4.9% / -50% | +2.7% / -22% | +3.7% / -17% | +1.5% / -22% | +1.4% / -13% |
| México | +4.3% / -49% | +1.1% / -30% | +0.3% / -36% | -0.3% / -39% | +1.4% / -12% |
| Reino Unido | +2.5% / -48% | -1.5% / -49% | -0.5% / -36% | -2.6% / -52% | +1.7% / -19% |
| Alemanha | +6.3% / -55% | +5.9% / -25% | +0.1% / -23% | +4.4% / -22% | -0.4% / -36% |
| França | +1.8% / -58% | -0.5% / -39% | -2.9% / -51% | -0.7% / -29% | +0.6% / -19% |
| Espanha | +1.4% / -63% | +3.2% / -38% | -0.5% / -42% | +2.4% / -31% | +2.1% / -21% |
| Holanda | +3.5% / -64% | +1.9% / -32% | -0.3% / -35% | +1.3% / -28% | +0.9% / -13% |
| Bélgica | +1.2% / -67% | +2.9% / -29% | -1.2% / -45% | +2.0% / -24% | +1.2% / -24% |
| Suíça | +2.5% / -53% | +0.8% / -26% | -1.0% / -35% | -0.5% / -40% | +1.6% / -16% |
| Áustria | +11.1% / -56% | +11.4% / -26% | +7.6% / -22% | +9.8% / -19% | -0.9% / -30% |
| Portugal | +1.2% / -54% | +3.1% / -25% | -0.1% / -29% | +3.5% / -23% | +1.3% / -24% |
| Polônia | -0.2% / -67% | +3.2% / -41% | +1.7% / -27% | +2.2% / -35% | +1.5% / -19% |
| Hungria | +8.9% / -68% | +8.9% / -59% | +6.3% / -35% | +6.8% / -45% | +3.1% / -25% |
| Turquia | +18.8% / -64% | +16.0% / -34% | +9.0% / -37% | +13.1% / -55% | -0.6% / -35% |
| Rússia | +1.3% / -74% | +2.8% / -44% | +3.9% / -26% | +2.1% / -34% | -1.1% / -29% |
| Japão | +7.9% / -60% | +5.0% / -35% | +4.9% / -28% | +3.7% / -34% | +1.5% / -19% |
| Coreia | +8.1% / -55% | +6.4% / -43% | +4.6% / -31% | +5.8% / -34% | +3.5% / -17% |
| Taiwan | +13.6% / -32% | +10.9% / -20% | +8.1% / -20% | +9.3% / -26% | +3.2% / -8% |
| Hong Kong | -0.0% / -65% | -0.2% / -48% | +2.5% / -23% | -0.1% / -48% | +1.4% / -23% |
| China A50 | -1.1% / -75% | +4.3% / -32% | +5.7% / -32% | +3.5% / -38% | +1.1% / -26% |
| China Shenzhen | -0.3% / -71% | +2.4% / -61% | +5.1% / -49% | +0.1% / -64% | +0.3% / -35% |
| Índia Nifty | +9.5% / -60% | +7.0% / -32% | +3.1% / -36% | +3.3% / -34% | +1.2% / -21% |
| Índia Sensex | +9.1% / -61% | +7.0% / -27% | +4.2% / -28% | +5.1% / -24% | +1.3% / -16% |
| Indonésia | +5.3% / -61% | +5.1% / -25% | +6.2% / -16% | +1.1% / -30% | +1.6% / -18% |
| Tailândia | +3.6% / -58% | +5.4% / -30% | +5.3% / -21% | +1.8% / -38% | +2.8% / -11% |
| Filipinas | +0.9% / -49% | -1.8% / -42% | +1.3% / -25% | -3.0% / -52% | +0.7% / -12% |
| Paquistão | +15.0% / -69% | +14.8% / -31% | +13.9% / -17% | +15.4% / -28% | +0.3% / -43% |
| Austrália | +1.7% / -54% | +1.3% / -18% | +0.8% / -21% | -0.3% / -23% | -1.2% / -35% |
| Nova Zelândia | +5.8% / -32% | +4.0% / -24% | +4.2% / -11% | +3.3% / -29% | +0.9% / -13% |
| Arábia Saudita | +2.0% / -65% | +3.2% / -33% | +5.9% / -23% | +3.0% / -32% | -3.3% / -48% |
