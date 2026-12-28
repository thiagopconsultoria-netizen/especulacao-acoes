# O que as pesquisas mostram

Levantado em 27/12/2026. Notas: 🟢 evidência ampla · 🟡 existe, mas fraca, instável ou some com custo · 🔴 não se sustenta para pessoa física.
Itens com link foram conferidos na fonte ou no resumo dela. "(cl.)" = clássico conhecido da literatura, não reconferido nesta rodada.

## Quem especula ganha?

| Onde | O que se viu | Fonte |
|---|---|---|
| Brasil, minicontratos | Quem insistiu por mais de 300 pregões: 97% perderam; 1,1% ganhou mais que um salário mínimo | [Chague, De-Losso e Giovannetti](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3423101) |
| Índia, derivativos | 87,7% perderam no ano fiscal 2025-26; de quem operou 5 anos seguidos, 0,5% lucrou em todos e 65,6% perdeu em todos | [SEBI, ago/2026](https://www.sebi.gov.in/sebi_data/attachdocs/aug-2026/1787233601328.pdf) |
| Taiwan, day trade | Menos de 1% ganha de forma previsível depois das taxas (1992-2006) | [Barber, Lee, Liu e Odean](https://escholarship.org/uc/item/7k75v0qx) |
| União Europeia, CFD | 74% a 89% das contas perdem | [ESMA](https://esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-CFDS-protect-retail-investors) |
| EUA, ações | Quem mais girou a carteira rendeu 11,4% ao ano; o mercado, 17,9% (1991-96) | [Barber e Odean](https://faculty.haas.berkeley.edu/odean/Papers%20current%20versions/Individual_Investor_Performance_Final.pdf) |
| Coreia, ações | Bruto de 12,3% ao ano virou 8,3% líquido, principalmente por giro alto (1998-2003) | [estudo coreano](https://koreascience.kr/article/JAKO200508508072597.page) |

Leitura: o padrão se repete em seis lugares diferentes. Mais giro, mais custo, menos resultado. Os estudos medem quem opera curto prazo ou alavancado; não provam que toda operação de semanas ou meses perde.

## Ideias de operação

| Ideia | Nota | O que se sabe |
|---|---|---|
| **Seguir tendência em índices, moedas, commodities** | 🟢 | Retorno dos 12 meses anteriores ajudou a prever o seguinte nos [58 contratos estudados](https://papers.ssrn.com/abstract=2089463); há [teste com 67 mercados e mais de um século](https://fairmodel.econ.yale.edu/ec439/hurst.pdf). Funciona com muitos mercados e podendo operar vendido; numa ação só, é bem mais incerto. |
| **Força relativa (momentum) entre ações** | 🟡 | Aparece em [EUA, Reino Unido e Europa](https://pages.stern.nyu.edu/~lpederse/papers/ValMomEverywhere.pdf). [Falha no Japão](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-Momentum-in-Japan---The-Exception-That-Proves-the-Rule.pdf). [Ausente na China em prazo médio](https://conference.nber.org/conf_papers/f191792/f191792.slides.pdf). No [Brasil os estudos divergem](https://run.unl.pt/handle/10362/49551): as vencedoras puxam o ganho, apostar contra as perdedoras atrapalha. Sofre [tombos súbitos na virada do pânico](https://www.chicagobooth.edu/review/understanding-momentum-crashes). |
| **Reversão curta (comprar queda forte)** | 🟡 | O efeito existe, mas some com custo em papel pequeno; sobra algo só nas [maiores e mais líquidas](https://repub.eur.nl/pub/25718). Muito forte na China. |
| **Comprar após balanço bom** | 🟡 | [Sumiu nas grandes desde 2006](https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000122) nos EUA; a [discussão reabriu](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again). |
| **Médias, canais e osciladores isolados** | 🟡/🔴 | De 95 estudos modernos, [56 positivos, 20 negativos, 19 mistos](https://econpapers.repec.org/RePEc:bla:jecsur:v:21:y:2007:i:4:p:786-826), porém muitos sem descontar a busca exaustiva. Com [6.406 regras em países ricos e emergentes](https://link.springer.com/content/pdf/10.1007/s11408-023-00433-2.pdf), o ganho não sobrevive fora da amostra nem a custos moderados. |
| **Candles isolados** | 🔴 | Sem valor nas [grandes americanas](https://econpapers.repec.org/RePEc:ris:jofitr:0834). No Brasil há resultado para os dois lados; estudo da [Embrapa](https://www.bdpa.cnptia.embrapa.br/consulta/marc?id=976525) não permite afirmar que preveem o mercado, embora alguns padrões tenham dado sinal. |
| **Stop** | 🟢 como limite de perda; 🟡 como fonte de lucro | Se o preço anda ao acaso, o stop [sempre reduz o retorno esperado](https://dspace.mit.edu/handle/1721.1/114876); ele agrega quando há tendência. Use para limitar estrago, não para ganhar mais. |
| **Seguir influenciador** | 🔴 | Entre 29 mil perfis, [56% tinham habilidade negativa](https://afajof.org/management/viewp.php?n=119896) e eram mais seguidos que os bons 28%. |
| **Seguir fórum** | 🔴 | Recomendações do WallStreetBets [não geraram ganho acima do risco](https://pmc.ncbi.nlm.nih.gov/articles/PMC9210333). |

## Por que o backtest bonito engana

- Estratégia publicada rende em média [26% menos fora da amostra e 58% menos depois da publicação](https://academicnewsletter.sufe.edu.cn/info/359722). Uma [releitura de 2026](https://arxiv.org/pdf/2605.23905) achou queda menor após a publicação (41%), mas no mesmo sentido.
- Com 5 anos de dados, testar mais de umas [45 variações](https://escholarship.org/content/qt4hn4t174/qt4hn4t174_noSplash_2bb6c5b6dbbb66bcadbc3d0a05e3af6b.pdf) já faz aparecer, por acaso, uma com cara de excelente. Por isso o motor desconta as tentativas ([método](https://papers.ssrn.com/abstract=2460551)).
- Contraponto honesto: com 153 fatores em 93 países, [a maioria se replicou](https://nber.org/system/files/working_papers/w28432/w28432.pdf). Há padrões reais; eles aparecem em carteiras grandes, por décadas, não em meia dúzia de operações.
- [55,2% das ações americanas e 57,4% das demais](https://rpc.cfainstitute.org/research/financial-analysts-journal/2023/long-term-shareholder-returns-evidence-from-64000-global-stocks) renderam menos que título público curto entre 1990 e 2020; 2,4% das empresas criaram toda a riqueza líquida. Consequência: concentrar em poucos papéis costuma deixar de fora os que importam.

## Erros de comportamento
- Vender rápido o que ganha e segurar o que perde (efeito disposição) aparece em [vários países](https://www.umass.edu/preferen/You%20Must%20Read%20This/Barber-Odean%202011.pdf), inclusive no [Brasil](https://www.scielo.br/j/bbr/a/cBWzCQfkg9PG93nPySQBcLy/?lang=en).
- Na Coreia, [dois terços seguram ou aumentam posição perdedora](https://www.koreatimes.co.kr/economy/20261112/korean-retail-investors-struggle-to-cut-losses-holding-on-to-or-buying-more-losing-stocks-survey); entre quem corta pela regra, 26,5% relataram perda no ano, contra 41,7% de quem segurou. É pesquisa declarada: mostra associação, não causa.
- Quem ganha por sorte [passa a operar mais](https://periodicos.fgv.br/bre/article/download/93500/90993/229696). Sequência boa é a hora de revisar, não de aumentar.
