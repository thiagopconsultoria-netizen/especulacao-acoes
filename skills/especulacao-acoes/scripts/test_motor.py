"""Testes do motor. Rodar:  python -m unittest test_motor -v"""
import math
import unittest

import numpy as np

import motor_especulacao as M
from motor_especulacao import B3_ACOES, B3_FII, CHINA_A, Dados, Mercado, replace

LIVRE = Mercado("sem custo", "-", derrapagem=0.0)


def serie(o, h=None, l=None, c=None, ini="2024-01-01", v=None):
    c = o if c is None else c
    h = np.maximum(o, c) if h is None else h
    l = np.minimum(o, c) if l is None else l
    return Dados(np.busday_offset(ini, np.arange(len(o)), roll="forward"), o, h, l, c, v)


class Indicadores(unittest.TestCase):
    def test_rsi_exemplo_classico(self):
        # série de Wilder/StockCharts muito usada como gabarito: 1º RSI(14) = 70,5
        x = [44.34, 44.09, 44.15, 43.61, 44.33, 44.83, 45.10, 45.42, 45.84, 46.08, 45.89, 46.03, 45.61, 46.28, 46.28, 46.00, 46.03]
        r = M.rsi(x, 14)
        self.assertTrue(np.isnan(r[13]))
        self.assertAlmostEqual(r[14], 70.46, delta=0.1)
        self.assertAlmostEqual(r[15], 66.25, delta=0.1)

    def test_rsi_extremos(self):
        self.assertEqual(M.rsi(np.arange(1, 30.0), 2)[-1], 100)
        self.assertAlmostEqual(M.rsi(np.arange(30, 1, -1.0), 2)[-1], 0)
        self.assertEqual(M.rsi(np.full(20, 5.0), 2)[-1], 50)

    def test_media_e_janelas(self):
        x = np.array([1, 2, 3, 4, 5.0])
        np.testing.assert_allclose(M.media(x, 3)[2:], [2, 3, 4])
        np.testing.assert_allclose(M.maior_antes(x, 2)[2:], [2, 3, 4])   # não inclui o dia de hoje
        np.testing.assert_allclose(M.variacao(x, 2)[2:], [2, 1, 2 / 3])

    def test_atr_constante(self):
        d = serie(np.full(40, 10.0), np.full(40, 11.0), np.full(40, 9.0))
        self.assertAlmostEqual(M.atr(d, 20)[-1], 2.0)


class SemEnxergarFuturo(unittest.TestCase):
    def test_sinais_nao_mudam_quando_o_futuro_muda(self):
        a = M.serie_ficticia(1200, semente=3)
        k = 800
        f = lambda x: np.concatenate([x[:k], x[k:] * 3])
        b = Dados(a.datas, f(a.abertura), f(a.maxima), f(a.minima), f(a.fechamento), a.volume)
        for S in M.SETUPS.values():
            for par in S.grade:
                np.testing.assert_array_equal(S.funcao(a, **par)[:k], S.funcao(b, **par)[:k], err_msg=S.nome)

    def test_sinal_do_fechamento_so_executa_na_abertura_seguinte(self):
        o = np.array([10, 11, 12, 13, 14, 15.0])
        r = M.backtest(serie(o), [0, 1, 1, 0, 0, 0], LIVRE)
        x = r.operacoes[0]
        self.assertEqual((x.preco_entrada, x.preco_saida), (12, 14))

    def test_oraculo_do_dia_seguinte_nao_vaza(self):
        # sinal = "hoje subiu": em passeio aleatório não pode dar lucro grande sem custo
        d = M.serie_ficticia(4000, tendencia=0, semente=5)
        s = (d.fechamento > d.abertura).astype(int)
        self.assertLess(abs(M.backtest(d, s, LIVRE).medidas["sharpe"]), 1.0)


class Contas(unittest.TestCase):
    def test_custos_na_mao(self):
        m = Mercado("x", "-", 0.01, 0.01, derrapagem=0.0)
        r = M.backtest(serie(np.array([10, 10, 20, 20.0])), [1, 0, 0, 0], m, capital=1010)
        # compra 100 ações a 10 (1000 + 10 de taxa); vende a 20 (2000 - 20)
        self.assertAlmostEqual(r.patrimonio[-1], 1980)
        self.assertAlmostEqual(r.custos, 30)
        self.assertAlmostEqual(r.operacoes[0].lucro, 970)

    def test_stop_com_abertura_abaixo_sai_na_abertura(self):
        n = 30
        o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
        o[27], h[27], l[27], c[27] = 80, 81, 79, 80
        o[28:], h[28:], l[28:], c[28:] = 80, 81, 79, 80
        s = np.zeros(n); s[24:] = 1
        r = M.backtest(serie(o, h, l, c), s, LIVRE, stop_atr=2)
        self.assertEqual(r.operacoes[0].preco_saida, 80)          # e não 96, que era o stop
        self.assertIn("abriu abaixo", r.operacoes[0].motivo)
        self.assertEqual(len(r.operacoes), 1)                      # não recompra enquanto o sinal não zerar

    def test_risco_por_operacao(self):
        n = 40
        o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
        l[35] = 90
        s = np.zeros(n); s[30:] = 1
        r = M.backtest(serie(o, h, l, c), s, LIVRE, capital=10000, risco=0.01, stop_atr=2)
        self.assertAlmostEqual(r.operacoes[0].lucro, -100, places=6)   # 1% de 10 mil

    def test_china_nao_vende_no_mesmo_dia(self):
        n = 40
        o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy()
        l[31] = 90                                                    # tocaria o stop no dia da compra
        s = np.zeros(n); s[30:] = 1
        self.assertTrue(M.backtest(serie(o, h, l, c), s, LIVRE, stop_atr=2).operacoes[0].daytrade)
        r = M.backtest(serie(o, h, l, c), s, replace(CHINA_A, derrapagem=0.0), stop_atr=2)
        self.assertFalse(any(x.daytrade for x in r.operacoes))

    def test_patrimonio_bate_com_operacoes(self):
        d = M.serie_ficticia(1500, semente=9, persistencia=0.0003)
        s = M.setup_rompimento(d)
        r = M.backtest(d, s, B3_ACOES, capital=50000, stop_atr=3, stop_movel=True)
        self.assertAlmostEqual(r.patrimonio[-1], 50000 + sum(x.lucro for x in r.operacoes) - r.impostos, places=4)
        self.assertGreater(len(r.operacoes), 5)


class Imposto(unittest.TestCase):
    def mes(self, ap, *regs):
        for r in regs:
            ap.registrar(*r)
        return ap.fechar_mes()

    def test_isencao_de_20_mil(self):
        self.assertEqual(self.mes(M.ApuradorIR(B3_ACOES), (20000, 5000)), 0)
        self.assertAlmostEqual(self.mes(M.ApuradorIR(B3_ACOES), (20000.01, 5000)), 750)
        self.assertAlmostEqual(self.mes(M.ApuradorIR(B3_ACOES), (15000, 1000), (15000, 1000)), 300)

    def test_daytrade_sem_isencao(self):
        self.assertAlmostEqual(self.mes(M.ApuradorIR(B3_ACOES), (1000, 100, True)), 20)

    def test_prejuizos_separados(self):
        a = M.ApuradorIR(B3_ACOES)
        self.assertEqual(self.mes(a, (5000, -1000)), 0)
        self.assertAlmostEqual(self.mes(a, (30000, 3000)), 300)            # (3000-1000) x 15%
        self.assertAlmostEqual(self.mes(a, (1000, -500, True), (30000, 1000)), 150)  # day trade não abate comum
        self.assertEqual(self.mes(a, (1000, 500, True)), 0)

    def test_ganho_isento_nao_gasta_prejuizo(self):
        a = M.ApuradorIR(B3_ACOES)
        self.mes(a, (5000, -1000)); self.mes(a, (10000, 800))
        self.assertAlmostEqual(self.mes(a, (30000, 1000)), 0)

    def test_fii(self):
        self.assertAlmostEqual(self.mes(M.ApuradorIR(B3_FII), (1000, 100)), 20)


class Plano(unittest.TestCase):
    def test_conta_na_mao(self):
        p = M.montar_plano("X", 30, 28, 36, 10000, LIVRE, risco=0.01, max_posicao=1)
        self.assertEqual(p["quantidade"], 50)
        self.assertAlmostEqual(p["perda_se_stop"], 100)
        self.assertAlmostEqual(p["ganho_por_1_de_risco"], 3)
        self.assertAlmostEqual(p["acerto_minimo"], 0.25)

    def test_nunca_passa_do_risco_nem_do_caixa(self):
        g = np.random.default_rng(1)
        for _ in range(500):
            e = g.uniform(2, 200); s = e * g.uniform(0.6, 0.99); a = e * g.uniform(1.01, 2); cap = g.uniform(500, 1e5); cx = cap * g.uniform(0, 1)
            p = M.montar_plano("X", e, s, a, cap, B3_ACOES, caixa_liquidado=cx)
            self.assertLessEqual(p["perda_se_stop"], cap * 0.01 + 1e-6)
            self.assertLessEqual(p["valor"], cx + 1e-6)
            self.assertLessEqual(p["valor"], cap * 0.2 + 1e-6)

    def test_teto_de_risco_somado(self):
        self.assertEqual(M.montar_plano("X", 30, 28, 36, 10000, risco_ja_aberto=0.06)["quantidade"], 0)

    def test_entradas_invalidas(self):
        for e, s, a in ((30, 31, 36), (30, 28, 29), (30, 0, 36)):
            with self.assertRaises(ValueError):
                M.montar_plano("X", e, s, a, 1000)
        with self.assertRaises(ValueError):
            M.montar_plano("X", 30, 28, 36, 1000, risco=0.5)

    def test_kelly(self):
        self.assertAlmostEqual(M.kelly(0.5, 2), 0.25)
        self.assertEqual(M.kelly(0.3, 1), 0)


class SorteOuHabilidade(unittest.TestCase):
    def test_sharpe_probabilistico_normal(self):
        r = np.random.default_rng(0).normal(0, 0.01, 5000)
        r = r - r.mean()
        self.assertAlmostEqual(M.sharpe_probabilistico(r), 0.5, places=3)

    def test_mais_tentativas_menos_confianca(self):
        r = np.random.default_rng(0).normal(0.0006, 0.01, 1500)
        a = [M.sharpe_deflacionado(r, n) for n in (1, 10, 100, 1000)]
        self.assertTrue(all(x > y for x, y in zip(a, a[1:])))

    def test_sharpe_por_sorte_bate_com_simulacao(self):
        g = np.random.default_rng(2)
        self.assertAlmostEqual(g.normal(size=(20000, 50)).max(axis=1).mean(), M.sharpe_esperado_por_sorte(50, 1.0), delta=0.04)

    def test_comparar_carteiras(self):
        g = np.random.default_rng(4)
        base = np.cumprod(1 + g.normal(0, 0.01, 64))
        r = M.comparar_carteiras(base, base * np.cumprod(1 + g.normal(0.0002, 0.005, 64)))
        self.assertEqual(r["situacao"], "sorte")
        r = M.comparar_carteiras(base * np.cumprod(np.full(64, 1.003)), base * np.cumprod(1 + g.normal(0, 0.001, 64)), "Robô", "Você")
        self.assertEqual((r["situacao"], r["lider"], r["pregoes_observados"]), ("prova", "Robô", 63))
        self.assertGreater(r["vantagem_pontos"], 0)

    def test_comparar_casos_de_borda(self):
        x = np.linspace(100, 110, 30)
        self.assertEqual(M.comparar_carteiras(x[:10], x[:10] * 2)["situacao"], "cedo")
        self.assertEqual(M.comparar_carteiras(x, x * 2)["situacao"], "empate")
        for a, b in ((x, x[:-1]), (x, x * 0), ([1.0], [1.0]), (x, np.append(x[:-1], np.nan))):
            with self.assertRaises(ValueError):
                M.comparar_carteiras(a, b)

    def test_trocar_a_ordem_so_troca_o_lider(self):
        g = np.random.default_rng(8)
        a, b = (np.cumprod(1 + g.normal(0.001, 0.01, 80)) for _ in range(2))
        p, q = M.comparar_carteiras(a, b, "A", "B"), M.comparar_carteiras(b, a, "B", "A")
        self.assertEqual((p["lider"], p["situacao"], p["pregoes_para_concluir"]), (q["lider"], q["situacao"], q["pregoes_para_concluir"]))
        self.assertAlmostEqual(p["vantagem_pontos"], -q["vantagem_pontos"])

    def test_olhar_todo_dia_nao_fabrica_prova(self):
        g = np.random.default_rng(11)
        falsos = 0
        for _ in range(300):                      # duas carteiras empatadas, conferidas a cada pregão por 6 meses
            a = np.cumprod(1 + g.standard_t(4, 127) * 0.007)
            falsos += any(M.comparar_carteiras(a[:n], np.ones(n))["decidido"] for n in range(22, 128, 3))
        self.assertLess(falsos / 300, 0.05)

    def test_vantagem_verdadeira_acaba_aparecendo(self):
        g = np.random.default_rng(12)
        achou = [M.comparar_carteiras(np.cumprod(1 + g.normal(0.0025, 0.008, 252)), np.ones(252))["decidido"] for _ in range(100)]
        self.assertGreater(np.mean(achou), 0.9)

    def test_avaliar_operacoes(self):
        g = np.random.default_rng(5)
        # sem vantagem nenhuma, o alarme falso tem de ficar perto de 5% (faixa de 95%)
        falso = np.mean(["sorte" not in M.avaliar_operacoes(g.normal(0, 1, 100), n=1000)["conclusao"] for _ in range(300)])
        self.assertLess(falso, 0.10)
        self.assertIn("acima de zero", M.avaliar_operacoes(g.normal(1, 1, 100))["conclusao"])

    def test_risco_de_queda_cresce_com_o_risco(self):
        r = [2, -1, -1, 2, -1, -1, 2, -1, 1, -1]
        a = [M.risco_de_queda(r, x) for x in (0.005, 0.02, 0.05)]
        self.assertTrue(a[0] < a[1] < a[2])


class EstudoCompleto(unittest.TestCase):
    def test_so_vence_o_caixa_quem_rende_mais_que_ele(self):
        # a prova tem de seguir o retorno composto, em qualquer nível de juros
        cesta = {f"f{i}": M.serie_ficticia(1500, semente=i, persistencia=0.0002) for i in range(3)}
        for nome in M.SETUPS:
            for j in (0.0, 0.05, 0.10, 0.20, 0.40):
                e = M.estudar(cesta, nome, B3_ACOES, juros_caixa=j, macacos=20)
                p = next(x for x in e.provas if x["prova"].startswith("Ganhou da renda fixa"))
                if p["passou"]:
                    self.assertGreater(e.fora_da_amostra["retorno_ano"], j)

    def test_aleatorio_nao_e_aprovado(self):
        for k in range(5):
            cesta = {f"f{i}": M.serie_ficticia(1500, tendencia=0.0001, semente=50 * k + i) for i in range(4)}
            self.assertNotEqual(M.estudar(cesta, "media_longa", B3_ACOES, juros_caixa=0.03, macacos=100).veredito, "APROVADO PARA SIMULAÇÃO")


class DadosRuins(unittest.TestCase):
    def test_recusa(self):
        with self.assertRaises(ValueError):
            serie(np.array([10, np.nan, 11]))
        with self.assertRaises(ValueError):
            serie(np.array([10, 0, 11.0]))
        with self.assertRaises(ValueError):
            Dados(["2024-01-02", "2024-01-01"], [1, 1], [1, 1], [1, 1], [1, 1])

    def test_avisa_desdobramento(self):
        self.assertEqual(len(serie(np.array([100, 101, 50, 51.0])).saltos_suspeitos()), 1)

    def test_dataframe_do_yfinance(self):
        try:
            import pandas as pd
        except ImportError:
            self.skipTest("sem pandas")
        ix = pd.date_range("2024-01-01", periods=3)
        col = pd.MultiIndex.from_product([["Close", "High", "Low", "Open", "Volume"], ["PETR4.SA"]])
        df = pd.DataFrame([[10, 11, 9, 10, 5], [11, 12, 10, 10, 6], [np.nan] * 5], index=ix, columns=col)
        d = M.de_dataframe(df)
        self.assertEqual(len(d), 2); self.assertEqual(d.maxima[1], 12)


class Seguranca(unittest.TestCase):
    def test_nao_tem_rede_nem_ordem(self):
        with open(M.__file__, encoding="utf-8") as f:
            t = f.read()
        for p in ("import requests", "import socket", "urllib", "order_send", "MetaTrader5", "subprocess", "eval(", "exec("):
            self.assertNotIn(p, t)


if __name__ == "__main__":
    unittest.main()
