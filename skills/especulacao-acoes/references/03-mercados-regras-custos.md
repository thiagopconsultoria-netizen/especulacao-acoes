# Mercados, custos, impostos e regras

Conferido em 27/12/2026. ✅ = conferido em fonte nesta data. ⚠️ = valor de trabalho, **confirme antes de decidir**.

## Custos que o motor usa
| Mercado (nome no motor) | Compra | Venda | Derrapagem por lado ⚠️ | Observação |
|---|---|---|---|---|
| `B3_ACOES` | 0,030% ✅ | 0,030% ✅ | 0,10% | Day trade: 0,023% por lado ✅ |
| `B3_ETF_BDR`, `B3_FII` | 0,030% | 0,030% | 0,10% | IR diferente, ver abaixo |
| `EUA` | 0 | 0,003% ⚠️ | 0,05% | Taxas regulatórias pequenas e que mudam todo ano |
| `REINO_UNIDO` | 0,50% ⚠️ | 0 | 0,10% | Imposto de selo na compra: quase inviabiliza giro curto |
| `EUROPA` | 0,05% ⚠️ | 0,05% ⚠️ | 0,10% | França, Itália e Espanha têm imposto na compra |
| `INDIA` | 0,12% ⚠️ | 0,12% ⚠️ | 0,10% | Imposto sobre a transação |
| `CHINA_A` | 0,03% ⚠️ | 0,08% ⚠️ | 0,10% | Não pode vender no dia da compra |
| `JAPAO` | 0 ⚠️ | 0 ⚠️ | 0,10% | |

Para trocar: `replace(B3_ACOES, corretagem=4.90, derrapagem=0.002)`. Papel pouco negociado merece derrapagem bem maior.
Fontes B3: [tarifas de renda variável](https://b3.com.br/data/files/4B/25/FF/99/7ABE7910C2881879AC094EA8/Tarifacao_Produtos_Renda_Variavel_1.0_PT.pdf), [resumo da Nelogica](https://blog.nelogica.com.br/emolumentos/). O documento da B3 separa as parcelas de outro modo e pode dar um pouco menos que 0,030%; o motor fica com o valor mais alto.

## Brasil: imposto da pessoa física residente ✅
| | Operação comum | Day trade |
|---|---|---|
| Ações | 15%, isento se as **vendas** do mês somarem até R$ 20 mil | 20%, sem isenção |
| ETF, BDR | 15%, sem isenção | 20% |
| FII | 20%, sem isenção | 20% |

- O limite de R$ 20 mil olha o total **vendido**, não o lucro. Vender R$ 20.001 perde a isenção do mês inteiro.
- Prejuízo comum abate ganho comum; prejuízo de day trade só abate day trade. Pagamento por DARF 6015 até o último dia útil do mês seguinte.
- Fontes: [Genial, nov/2026](https://www.genialinvestimentos.com.br/artigos/imposto-de-renda-acoes-guia/), [B3](https://borainvestir.b3.com.br/noticias/imposto-de-renda/renda-variavel-imposto-de-renda/comprou-ou-vendeu-acoes-veja-como-declarar-swing-trade-day-trade-e-proventos-no-imposto-de-renda/), [regra do day trade](https://contadorbolsa.com.br/blog/imposto-de-renda-day-trade/).
- Quem mora fora do Brasil pode ter obrigações nos dois países. O motor **não** trata disso; é assunto para contador.

## Liquidação: quando o dinheiro cai ✅
| Mercado | Hoje | Mudança marcada |
|---|---|---|
| Brasil | D+2 | [D+1 previsto para fev/2028](https://borainvestir.b3.com.br/noticias/mercado/b3-anuncia-projeto-para-reducao-do-ciclo-de-liquidacao-de-acoes-para-d1/) |
| EUA, Canadá, México, Argentina, Índia | [D+1](https://www.twse.com.tw/market_insights/en/detail/8a8216d69d19ce2e019d1d6ae0ea0031) | |
| União Europeia, Reino Unido, Suíça | D+2 | [D+1 em 11/10/2027](https://www.nortonrosefulbright.com/en-gb/insights/publications/2026/06/regulation-around-the-world-settlement) |

Regra prática: informe sempre `caixa_liquidado` ao montar o plano. Venda feita ontem não é dinheiro disponível.

## Regras que mudaram ou pegam de surpresa
- **EUA, day trade** ✅: a exigência de US$ 25 mil e o rótulo "pattern day trader" [acabaram em 04/06/2026](https://trendandticker.com/guides/what-is-a-pattern-day-trader), trocados por margem intradiária. As corretoras têm até 20/10/2027 para se adaptar e podem exigir mais. Conteúdo antigo ainda cita a regra velha.
- **Brasil, circuit breaker** ✅: queda de 10% do Ibovespa para tudo por 30 minutos. O caso mais recente foi em [26/10/2026](https://analisa.genialinvestimentos.com.br/macro-strategy/analises/maiores-quedas-diarias-ibovespa-historia): fechou em −13,88%, com mínima perto de −17%. Stop não protege durante a parada.
- **China A** ✅: [quem compra hoje só vende amanhã](https://www.acem.sjtu.edu.cn/ueditor/jsp/upload/file/20230705/1688558855821058862.pdf) e há limite diário de oscilação.
- **Europa** ✅: CFD tem limite de alavancagem para pessoa física, e a corretora [é obrigada a informar o percentual de clientes que perdem](https://www.esma.europa.eu/press-news/esma-news/esma-renew-restriction-cfds-further-three-months).

## O que é proibido
No Brasil, a [Resolução CVM 62](https://www.machadomeyer.com.br/inteligencia-juridica/mercado-de-capitais/a-resolucao-cvm-62-substituicao-da-instrucao-cvm-8-79-e-o-combate-aos-ilicitos-no-mercado-de-capitais) veda manipular preço, criar demanda artificial e colocar ordem falsa para enganar o livro (spoofing e layering). Há [multas de centenas de milhares de reais](https://conteudo.cvm.gov.br/export/sites/cvm/sancionadores/sancionador/anexos/2025/SEI_19957018237_2024_51.pdf) a pessoas físicas. Outros países têm regras parecidas.
Sinais de papel puxado: alta forte sem fato relevante, volume repentino em papel pequeno, grupo prometendo alvo e hora. Use `alertas_de_perigo()`.
