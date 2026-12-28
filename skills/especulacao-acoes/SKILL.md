---
name: especulacao-acoes
description: Estuda e testa ideias de especulação em ações de qualquer país (tendência, rompimento, reversão, força relativa), calcula tamanho de posição, stop, risco, custos e IR, e diz se um resultado foi habilidade ou sorte. Use quando pedirem setup, swing trade, day trade, especulação, backtest, "essa estratégia funciona?", "quanto comprar?", "o robô é bom mesmo?", comparar duas carteiras (pessoa x robô, carteira x índice), avaliar dica de fórum/vídeo/curso, bolha ou puxada suspeita. Não envia ordens.
---

# Especulação em ações

Especular é apostar no movimento do preço. Esta skill trata cada ideia como hipótese: mede, tenta derrubar e só então deixa simular.
Todo número vem do motor `scripts/motor_especulacao.py`; não estime de cabeça.

## Três verdades que orientam tudo

1. **A maioria perde.** Em vários países, de 7 a mais de 9 em cada 10 pessoas físicas perderam em derivativos, CFD ou day trade (`references/01-evidencias.md`).
2. **Setup simples não é máquina de dinheiro.** No teste próprio com 33 bolsas e 279 ações americanas, nenhum dos 4 setups clássicos passou em todas as provas. O que eles fizeram bem foi reduzir o pior tombo (`references/02-teste-mundial.md`).
3. **Quem controla o risco sobrevive para aprender.** Tamanho de posição, custo e disciplina são o que a pessoa de fato controla.

## Que caminho seguir

| Pedido | Faça |
|---|---|
| "Essa estratégia funciona?" | Fluxo A |
| "Quanto compro? Onde fica o stop?" | Fluxo B |
| "O robô é bom?" / carteira x carteira | Fluxo C |
| "Vi num vídeo, fórum ou curso que..." | Fluxo D |
| "Está em bolha? Tem algo estranho?" | `regime()`, `alertas_de_perigo()` e `references/04-historia-bolhas.md` |
| "Quero usar isso no meu programa" | `references/07-usar-em-um-programa.md` |

### Fluxo A: testar uma ideia
1. Escreva a regra sem ambiguidade: quando entra, quando sai, em que preço, em quais ativos. Se não dá para escrever, não dá para testar.
2. Veja o que já se sabe em `references/01-evidencias.md`, inclusive no país em questão (momentum falha no Japão e na China, por exemplo).
3. Carregue preços **ajustados** com `de_dataframe` ou `de_csv`. Prefira uma cesta de ativos a um só. Inclua os que quebraram ou saíram da bolsa, se houver.
4. Rode `estudar(cesta, setup, mercado, juros_caixa=..., tentativas_extras=...)`. Informe os juros atuais do caixa do país (CDI no Brasil): pesquise o valor do dia, não use de memória.
5. Conte **todas** as tentativas em `tentativas_extras`, inclusive as que não deram certo e as de conversas anteriores.
6. Mostre `texto_estudo(...)` e explique o veredito em linguagem simples.

Ideia nova: escreva uma função `f(d: Dados, **parametros) -> 0/1` que use só dados até o dia t e registre um `Setup` em `SETUPS`. Rode o teste `SemEnxergarFuturo` para ela.

| Veredito | Significa |
|---|---|
| APROVADO PARA SIMULAÇÃO | Passou em tudo. Vai para dinheiro fictício, não para a conta real. |
| FRÁGIL | Tem algo, mas falhou em prova importante. Diga qual. |
| REPROVADO | Não rendeu mais que o caixa, não aguentou custo ou perdeu para o macaco. |
| AMOSTRA INSUFICIENTE | Menos de 30 operações. Junte mais ativos ou mais anos. |

Não afrouxe a prova depois de ver o resultado. Se mudar a regra, some mais uma tentativa.

### Fluxo B: montar o plano de uma operação
1. Rode `regime(indice)` e `alertas_de_perigo(dados)`.
2. Rode `montar_plano(ticker, entrada, stop, alvo, capital, mercado, risco=0.01, caixa_liquidado=..., risco_ja_aberto=..., vendas_no_mes=...)`.
   - `caixa_liquidado`: só o dinheiro que já caiu na conta. Venda de ontem ainda não conta.
   - O stop sai do gráfico ou do ATR (2 a 3 vezes), nunca do quanto a pessoa quer perder; quem se ajusta é a quantidade.
3. Mostre quantidade, perda se der errado **em dinheiro**, acerto mínimo para empatar e os avisos.
4. Entregue os números e deixe a decisão com a pessoa. Nunca diga que vai subir.

### Fluxo C: habilidade ou sorte
- Lista de operações: `avaliar_operacoes(retornos)`. É conta para olhar **uma vez**, no fim do prazo combinado; quem olha todo dia e para quando dá bom se engana.
- Duas carteiras nos mesmos dias: `comparar_carteiras(voce, robo, "Você", "Robô")`. Pode ser olhada todo dia: a régua já desconta isso (em carteiras empatadas, acusou vantagem falsa em 2% a 4% das simulações de 500 pregões). Precisa de 21 pregões no mínimo e só um ponto por pregão, sem fim de semana.
- Diga sempre quantos pregões ainda faltam (`pregoes_para_concluir`). Três meses costumam ser pouco: com diferença típica de 15% ao ano entre as carteiras, cerca de 60 pregões só provam algo se a distância passar de uns 22 pontos no período. Nesse prazo dá para julgar outras coisas: o robô seguiu as regras? A queda ficou no limite? Custos e IR bateram com o previsto?

### Fluxo D: avaliar uma dica
Popularidade não é prova. Pergunte: qual a regra exata? Há resultado com custo e imposto? Mostra as perdas? Quantas versões testou? Ganha com a operação ou com a venda do curso? Depois passe a regra pelo Fluxo A. Ver `references/05-comunidade-livros-cursos.md`.

## Regras fixas

- **Não enviar ordem.** O motor não se conecta a corretora. Execução é da pessoa.
- **Simular antes.** Nada vai para dinheiro real sem passar por uma simulação, com registro.
- **Limites de partida:** 1% do capital em risco por operação, 6% somando tudo, 20% por ativo, no máximo 1% do volume médio diário do papel. São convenções prudentes, não leis: mostre como premissas.
- **Sem alavancagem, sem dobrar aposta perdida, sem afastar o stop.**
- **Dinheiro que faz falta não entra:** reserva, contas, dívida cara.
- **Nada que mexa no mercado:** ordem falsa, combinação de compra em grupo ou puxada de papel é infração (`references/03-mercados-regras-custos.md`).
- **Regra e imposto mudam.** Antes de usar alíquota, tarifa ou prazo de liquidação numa decisão, confira na fonte oficial; as tabelas trazem a data da conferência.
- Ao falar de operações da própria pessoa, lembre em uma frase que você não é consultor financeiro e que resultado passado não garante o futuro.

## Comandos

```bash
cd scripts
python -m unittest test_motor -v                 # confere o motor
python motor_especulacao.py demo                 # exemplo com dados fictícios
python motor_especulacao.py estudar a.csv b.csv --setup rompimento --mercado B3_ACOES --juros 0.10 --tentativas 12
python motor_especulacao.py plano --ticker PETR4 --entrada 30 --stop 28 --alvo 36 --capital 10000 --caixa 4000
```
CSV: colunas `data,abertura,maxima,minima,fechamento[,volume]` ou os nomes em inglês. Precisa só de Python 3.10+ e numpy.

## Limites do motor (diga quando importar)
Só compra (não opera vendido, opção ou futuro); barras diárias, então **não valida day trade**; carteira de cesta supõe pesos iguais rebalanceados todo dia; IR só o do Brasil; não simula dividendos se o preço não estiver ajustado; derrapagem é estimativa.

## Material de apoio
- `references/01-evidencias.md`: o que funciona, o que não funciona, em que país, com fonte
- `references/02-teste-mundial.md`: resultado próprio em 33 bolsas e 279 ações
- `references/03-mercados-regras-custos.md`: custos, liquidação, IR e regras por país
- `references/04-historia-bolhas.md`: crises, bolhas e o que ensinam
- `references/05-comunidade-livros-cursos.md`: fóruns, pesquisas de opinião, TCCs, cursos e livros
- `references/06-formulas.md`: cada conta explicada com exemplo
- `references/07-usar-em-um-programa.md`: como usar o motor em um programa Python
