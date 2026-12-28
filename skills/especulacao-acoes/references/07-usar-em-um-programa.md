# Usar o motor em um programa Python

O motor é um arquivo único (`scripts/motor_especulacao.py`) que só precisa de numpy. Copie-o para o seu projeto e importe.

## O que cada função resolve
| Função | Onde usar | O que responde |
|---|---|---|
| `estudar` | tela de backtest | A regra tem mérito ou só teve sorte? |
| `comparar_carteiras` | placar entre duas carteiras | A vantagem já é prova? Quanto falta? |
| `avaliar_operacoes` | histórico de operações | Qual a faixa provável do ganho médio? |
| `montar_plano` | antes da ordem | Quanto comprar e quanto posso perder? |
| `regime`, `alertas_de_perigo` | página inicial | Como está o mercado? Há algo suspeito? |
| `forca_relativa` | ranking | Quem está mais forte, sem contar o último mês |

## Exemplo
```python
import motor_especulacao as esp
import yfinance as yf

cesta = {t: esp.de_dataframe(yf.download(t, period="10y", auto_adjust=True)) for t in ("PETR4.SA", "VALE3.SA", "ITUB4.SA")}
estudo = esp.estudar(cesta, "rompimento", esp.B3_ACOES, juros_caixa=cdi_ao_ano, tentativas_extras=ideias_ja_testadas)
print(esp.texto_estudo(estudo))

r = esp.comparar_carteiras(curva_a, curva_b, "Pessoa", "Robô")
print(r["conclusao"], r["pregoes_para_concluir"])
```

## Cuidados
- **Juros do caixa:** use a média do período que dá a nota (os 40% finais do histórico), não a de hoje. Sem eles, a comparação com a renda fixa fica de fora.
- **Vários ativos:** com um só, quase sempre faltam operações para julgar. Escolha a lista sem olhar quem subiu mais.
- **Tentativas:** guarde cada ajuste já testado, inclusive os reprovados, e informe o total em `tentativas_extras`.
- **Curva de carteira:** um ponto por pregão. Junte fim de semana e feriado ao último pregão antes de comparar.
- **Preço ajustado** serve para estudar, não para calcular o imposto real.
- **Mostre as premissas** ao usuário: período, custos, imposto, juros e quantas tentativas entraram no desconto.
- **O motor não envia ordens.** Mantenha a decisão com a pessoa.
