# Especulação em ações: mérito ou sorte?

Skill para o Claude, em português, que testa ideias de compra e venda de ações antes de você arriscar dinheiro.

Ela trata cada ideia como hipótese: mede, tenta derrubar e só então deixa simular. **Não envia ordens e não diz o que comprar.**

## O que ela faz

- **Testa uma estratégia** em 8 provas: período que a regra nunca viu, custo dobrado, compras em datas sorteadas, desconto pelas tentativas e outras.
- **Monta o plano de uma operação:** quantidade, stop, perda máxima em dinheiro, custos e imposto de renda do Brasil.
- **Compara duas carteiras** e diz se a vantagem já é prova ou ainda pode ser sorte.
- **Avalia dicas** de vídeo, fórum ou curso.
- **Traz material de estudo** com fontes: evidências, crises, regras por país, fórmulas, livros e cursos.

## Como instalar

**No Claude (site ou aplicativo)**

1. Baixe o arquivo `especulacao-acoes.zip` em [Releases](https://github.com/thiagopconsultoria-netizen/especulacao-acoes/releases/latest).
2. No Claude, abra **Customize > Skills**, toque em **+**, depois em **Create skill** e **Upload a skill**.
3. Envie o arquivo. A execução de código precisa estar ligada.

**No Claude Code**

```bash
claude plugin marketplace add thiagopconsultoria-netizen/especulacao-acoes
claude plugin install especulacao-acoes@especulacao-acoes
```

**Só o motor, em Python 3.10 ou mais novo**

```bash
pip install numpy
cd skills/especulacao-acoes/scripts
python motor_especulacao.py demo
```

## Exemplos de pedido

- "Comprar na máxima de 55 dias funciona nas ações da B3?"
- "Tenho R$ 10 mil. Quero entrar em PETR4 a 30 com stop em 28. Quanto compro?"
- "Meu robô está ganhando de mim há dois meses. Já dá para confiar nele?"
- "Vi num vídeo que essa estratégia acerta 90%. O que falta perguntar?"

## Dá para confiar no estudo?

Medido em mercados inventados, nos quais a resposta certa era conhecida:

| Situação | Aprovadas |
|---|---|
| Regras sem mérito nenhum (640 estudos) | 0 |
| Regras de tendência boas, ~19% ao ano contra 10,5% do caixa (24 estudos) | 7 |
| Regras de tendência muito boas, ~29% ao ano (24 estudos) | 18 |

Ele é bom para barrar regra ruim, mas deixa passar muita regra boa: **reprovado não prova que a regra é ruim**. Com dados reais, nenhum dos 4 setups clássicos passou em todas as provas em 33 bolsas nem em 279 ações americanas. Os detalhes e limites estão em [02-teste-mundial.md](skills/especulacao-acoes/references/02-teste-mundial.md).

## Limites

- Só testa compra, com preços diários. Não valida day trade, venda a descoberto, opções nem futuros.
- O imposto de renda calculado é só o do Brasil. Regras e tarifas mudam: confira na fonte oficial.
- A diferença entre o preço esperado e o executado é uma estimativa.

## Aviso

Material educativo. Não é recomendação de investimento nem substitui um profissional habilitado. Resultado passado não garante resultado futuro.

## In English

A Portuguese-language Claude skill that stress-tests stock trading ideas, sizes positions and tells skill from luck. It never places orders. Educational use only.

## Licença

[MIT](LICENSE)
