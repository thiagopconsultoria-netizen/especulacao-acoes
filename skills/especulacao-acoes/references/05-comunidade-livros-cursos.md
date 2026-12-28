# Fóruns, opiniões, pesquisas, TCCs, cursos e livros

**Como foi levantado:** páginas públicas, estudos que mediram milhares de postagens, trabalhos acadêmicos e pesquisas oficiais. Não foi possível assistir a vídeos nem ler grupos fechados, e os livros protegidos não foram lidos na íntegra: o comentário sobre eles vem do conhecimento geral. Opinião de fórum entra como pista, nunca como prova.

## O que os números dizem sobre a opinião popular
| Fonte | Tamanho | Resultado |
|---|---|---|
| StockTwits (rede de investidores) | [29 mil perfis, 72 milhões de mensagens](https://www.sfi.ch/en/about-us/news/finfluencers-under-the-microscope-advice-vs.-entertainment) | 28% com habilidade, 16% neutros, 56% com habilidade negativa. Os piores postam mais e têm mais seguidores |
| Reddit WallStreetBets | [221 mil recomendações](https://alphaarchitect.com/2023/05/retail-investors/) | As compras sugeridas ficaram abaixo do esperado pelo risco em todos os prazos, de 1 dia a 1 ano |
| Brasil, onde o investidor se informa | [Anbima/Datafolha, abr/2026](https://oespecialista.safra.com.br/anbima-investidor-brasileiro-2026/) | YouTube 35%, Instagram 27%, IA 9% |
| Coreia, 1.000 investidores | [Toss Insight, nov/2026](https://view.asiae.co.kr/en/article/2026111220182463866) | 66% seguram ou aumentam posição perdedora; 24% cortam pela regra |

## Temas que se repetem entre praticantes
Aparecem em [textos de quem programa estratégias](https://my.tradingview.com/chart/NAS100USD/76ep1xPi-Overfitting-Will-Break-Your-Strategy-Here-s-Why), em [diários de aprendizado](https://whatworksintrading.substack.com/p/understanding-walk-forward-validation) e até em [conversa antiga do Clube do Pai Rico](https://www.clubedopairico.com.br/forum/viewtopic.php?t=5438), em que o autor desiste da ideia ao somar IR e corretagem:

| Dizem | A evidência concorda? |
|---|---|
| "Backtest perfeito é mau sinal" | Sim |
| "Custo e imposto matam giro curto" | Sim |
| "Corte a perda cedo" | Em parte: limita o estrago, não cria lucro sozinho |
| "Disciplina é tudo" | Em parte: disciplina numa regra sem vantagem só perde devagar |
| "Precisa de 70% de acerto" | Não: depende do tamanho do ganho; ver `06-formulas.md` |
| "Esse candle nunca falha" | Não |
| "Dá para viver de day trade em 6 meses" | Os dados dizem o contrário |

## TCCs e trabalhos de faculdade no Brasil
| Trabalho | O que testou | Conclusão | Cuidado |
|---|---|---|---|
| [USP, monografia](https://bdta.abcd.usp.br/directbitstream/ad4207b0-9fd6-4e3b-b502-563076821f68/Gabriel_Gaspar_Monografia.pdf) | Médias, Larry Williams e IFR de 2 dias no Ibovespa, 1994-2021, custo de 0,10% | IFR2 lucrou mais que segurar, mas **nenhuma diferença passou no teste estatístico** | Um ativo só |
| [Unipampa, 2022](https://repositorio.unipampa.edu.br/server/api/core/bitstreams/40d98aa1-eb87-4de2-80a9-1a3c334342f0/content) | IFR2 em 33 ações, 2012-2021 | 12,59% ao ano contra 12,72% de segurar; acerto de 54% | **Sem custo nem IR**; mudou o gatilho depois de testar |
| [UFPB, 2017](https://repositorio.ufpb.br/jspui/bitstream/123456789/4134/1/CCG10052018.pdf) | 7 indicadores em 5 ações, 2011-2016 | Melhor indicador: 3% no período. Segurar: 37% | Sem custo |
| [UFC, 2013](https://repositorio.ufc.br/ri/bitstream/riufc/30119/1/2013_tcc_bcsousa.pdf) | 5 indicadores em Bradesco | Conclui a favor da análise técnica | Uma ação só; **exemplo de conclusão maior que o teste** |

Padrão: quanto mais rigor (custo, vários ativos, teste estatístico), menor o ganho. É a mesma conclusão da literatura internacional.

## Cursos de universidade, gratuitos
- **Yale, Financial Markets (Robert Shiller, Nobel):** [aulas abertas](https://oyc.yale.edu/economics/econ-252-11/lecture-7). A aula 7 discute mercado eficiente e análise técnica; Shiller chama a eficiência de meia verdade, mas não vê na análise técnica lucro fácil de curto prazo.
- **MIT, 15.401 Finance Theory (Andrew Lo):** [material](https://alo.mit.edu/teaching/). Base de risco, retorno e carteira.
- Para avaliar curso pago: peça o extrato completo com perdas, descontado de custo e IR. Print de ganho não vale.

## Livros, com leitura crítica
| Livro | O que aproveitar | Cuidado |
|---|---|---|
| *Reminiscências de um Operador da Bolsa* (Lefèvre) | Psicologia, tendência, paciência | O operador que inspirou o livro quebrou mais de uma vez |
| *Market Wizards* (Schwager) | Controle de risco é o ponto comum dos entrevistados | Só entrevista vencedores |
| *Way of the Turtle* (Faith) | Regras completas e tamanho por ATR | Resultado dos anos 1980, em futuros |
| *Análise Técnica do Mercado Financeiro* (Murphy) | Vocabulário | Mostra padrões, prova poucos |
| *Evidence-Based Technical Analysis* (Aronson) | Como testar de verdade | Exige estatística |
| *Advances in Financial Machine Learning* (López de Prado) | Por que backtest engana | Avançado |
| *Trade Your Way to Financial Freedom* (Van Tharp) | Expectativa e tamanho de posição | Parte de psicologia tem pouca prova |
| *Rápido e Devagar* (Kahneman) | Por que erramos sempre igual | Alguns estudos citados não se repetiram |
| *Exuberância Irracional* (Shiller) | Como nascem as bolhas | Não serve para acertar a data |
| *Um Passeio Aleatório por Wall Street* (Malkiel) | O melhor argumento contra especular | Leia justamente se discorda |

## Teste de 6 perguntas para qualquer dica
1. Consigo escrever a regra de entrada e de saída em duas linhas?
2. O resultado mostrado já tem custo e imposto?
3. Aparecem as operações perdedoras e a maior queda?
4. Quantas versões foram tentadas antes desta?
5. Funciona em outros ativos, países e épocas?
6. Quem mostra ganha operando ou vendendo?

Duas respostas ruins: trate como entretenimento. Passou? Vá para o Fluxo A.
