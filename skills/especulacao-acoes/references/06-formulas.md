# As contas, uma por uma

Exemplo usado: entrada R$ 30, stop R$ 28, alvo R$ 36, capital de R$ 10.000, mercado `B3_ACOES`.

## Antes de entrar
**Tamanho da posição.** `quantidade = capital × risco ÷ (entrada − stop + custos)`
10.000 × 1% = R$ 100 de risco. Cada ação arrisca R$ 2,00 + R$ 0,08 de custo → **48 ações** (R$ 1.440). Se o stop for atingido, perde perto de R$ 100.
Stop mais longe = menos ações, nunca mais risco.

**Quanto se ganha por real arriscado.** (36 − 30) ÷ (30 − 28) = 3 antes dos custos; **2,85** depois.

**Acerto mínimo para empatar.** `perda ÷ (ganho + perda)`, com custo e IR.
| Alvo | Sem IR | Com IR de 15% |
|---|---|---|
| R$ 36 (3 para 1) | 26,0% | 29,2% |
| R$ 32 (1 para 1) | 52,0% | — |

**ATR.** Média de quanto o ativo anda por dia, contando saltos de abertura. Stop a menos de 1 ATR costuma ser atingido por ruído; 2 a 3 ATR é o usual.

## Depois de operar
**Expectativa.** `acerto × ganho médio − erro × perda média`. Com 40% de acerto, ganho de 2R e perda de 1R: 0,4×2 − 0,6×1 = **+0,2R** por operação. R é o valor arriscado.

**Kelly.** `acerto − (1 − acerto) ÷ payoff`. No exemplo: 0,4 − 0,6÷2 = 10%. É o teto teórico, com acerto conhecido sem erro. Na vida real use no máximo um quarto.

**Risco de queda.** Chance de cair 20% do topo em 100 operações com a mesma vantagem de +0,2R, por `risco_de_queda`:
| Risco por operação | Chance de cair 20% |
|---|---|
| 0,5% | menos de 1% |
| 1% | 2% |
| 2% | 42% |
| 3% | 79% |
| 5% | 99% |

Mesma estratégia vencedora: o que muda é só o tamanho da aposta.

**Queda e recuperação.** Perder 20% exige ganhar 25% para voltar; perder 50% exige 100%; perder 80% exige 400%.

## Foi habilidade?
**Sharpe.** (retorno − juros do caixa) ÷ oscilação, ao ano. Compara ganho com o susto que ele deu.

**Melhor resultado esperado por puro acaso.** Testando ideias **sem valor nenhum** em 5 anos de dados:
| Ideias testadas | Sharpe da melhor, só por sorte |
|---|---|
| 5 | 0,53 |
| 10 | 0,70 |
| 45 | 1,00 |
| 100 | 1,13 |
| 1.000 | 1,46 |

Por isso `tentativas_extras` precisa ser honesto.

**Macaco.** Mantém o número de entradas e o tempo comprado, mas desloca as datas ao acaso, mil vezes. Se muitos macacos empatam, o mérito era do mercado e não do momento de entrada.

**Quantos anos para separar duas carteiras?** É o tempo para a vantagem somada cruzar a linha de prova de `comparar_carteiras`, se ela continuar no mesmo ritmo:
| Diferença típica entre elas | Vantagem de 10% ao ano | 20% | 40% |
|---|---|---|---|
| 10% | 11,4 anos | 2,5 | 0,6 |
| 15% | 27,5 anos | 6,1 | 1,4 |
| 25% | 83 anos | 18,5 | 4,1 |

**Por que a linha de prova é mais alta que a dos livros?** A conta comum (95%) vale para quem olha uma vez só. Quem olha todo dia dá à sorte muitas chances de parecer habilidade: em simulações com carteiras empatadas, a conta comum acusou "prova" em 44% dos casos dentro de 250 pregões. A linha usada aqui (sequência de confiança, válida em qualquer dia) ficou entre 2% e 4% em 500 pregões.

## Rotina sugerida
- **Antes:** regra escrita, plano calculado, clima do mercado, evento marcado (balanço, juros, eleição).
- **Durante:** não mexer no stop para longe, não aumentar posição perdedora.
- **Depois, no diário:** data, ativo, setup, motivo, entrada, stop, saída, resultado em R, seguiu a regra? (sim/não), print.
- **Todo mês:** `avaliar_operacoes`, custo e IR como percentual do ganho bruto, quantas vezes a regra foi quebrada.
- **Freio:** 3 perdas seguidas no dia ou 6% de queda no mês → parar e revisar. É convenção, ajuste ao seu caso.
