"""Motor de especulação: sinais, tamanho de posição, custos, IR, backtest e teste de sorte.

- Só depende de numpy. Funciona sozinho ou importado por outro programa.
- Não acessa a internet, não guarda senha e NÃO envia ordem a corretora.
- Regra de ouro: o sinal é calculado no FECHAMENTO do dia t e a ordem só é
  executada na ABERTURA do dia t+1. Nenhum sinal enxerga o futuro.

Uso rápido:
    from motor_especulacao import *
    d = de_dataframe(yf.download("PETR4.SA", period="max", auto_adjust=True))
    print(texto_estudo(estudar({"PETR4": d}, "rompimento", B3_ACOES, juros_caixa=0.10)))

Linha de comando:
    python motor_especulacao.py demo
    python motor_especulacao.py estudar precos.csv --setup rompimento --mercado B3_ACOES --juros 0.10
    python motor_especulacao.py plano --ticker PETR4 --entrada 30 --stop 28 --alvo 36 --capital 10000
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from statistics import NormalDist
from typing import Callable, Dict, List, Mapping, Optional, Sequence

import numpy as np

VERSAO = "1.1"
_N = NormalDist()
_EULER = 0.5772156649015329


# =====================================================================
# 1. MERCADOS: custo, imposto e regras de cada bolsa
# =====================================================================
@dataclass(frozen=True)
class Mercado:
    """Taxas em fração (0.0003 = 0,03%). `derrapagem` = diferença entre o preço
    esperado e o executado, por lado; é ESTIMATIVA e deve ser ajustada."""
    nome: str
    moeda: str
    taxa_compra: float = 0.0
    taxa_venda: float = 0.0
    taxa_daytrade: Optional[float] = None      # por lado, quando compra e vende no mesmo dia
    corretagem: float = 0.0                    # valor fixo por ordem
    derrapagem: float = 0.0010
    ir_comum: float = 0.0
    ir_daytrade: float = 0.0
    isencao_vendas_mes: float = 0.0            # só operações comuns
    ir_incluido: bool = False
    dias_liquidacao: int = 2
    permite_daytrade: bool = True
    pregoes_ano: int = 252
    observacao: str = ""

    def custo_ida_volta(self) -> float:
        """Custo percentual de comprar e vender, sem corretagem fixa nem IR."""
        return self.taxa_compra + self.taxa_venda + 2 * self.derrapagem


B3_ACOES = Mercado("B3 - ações", "BRL", 0.00030, 0.00030, 0.00023, ir_comum=0.15, ir_daytrade=0.20,
                   isencao_vendas_mes=20000.0, ir_incluido=True, dias_liquidacao=2,
                   observacao="Isenção só para ações em operação comum; não vale para day trade, ETF, FII ou BDR.")
B3_ETF_BDR = replace(B3_ACOES, nome="B3 - ETF/BDR", isencao_vendas_mes=0.0, observacao="Sem isenção mensal.")
B3_FII = replace(B3_ACOES, nome="B3 - FII", ir_comum=0.20, ir_daytrade=0.20, isencao_vendas_mes=0.0,
                 observacao="20% sobre o ganho, sem isenção mensal.")
EUA = Mercado("EUA - ações", "USD", 0.0, 0.00003, derrapagem=0.0005, dias_liquidacao=1,
              observacao="IR não incluído: depende de onde a pessoa declara.")
REINO_UNIDO = Mercado("Reino Unido", "GBP", 0.0050, 0.0, derrapagem=0.0010, dias_liquidacao=2,
                      observacao="Imposto de selo na compra. IR não incluído.")
EUROPA = Mercado("Europa (genérico)", "EUR", 0.0005, 0.0005, derrapagem=0.0010, dias_liquidacao=2,
                 observacao="França, Itália e Espanha cobram imposto extra na compra. IR não incluído.")
JAPAO = Mercado("Japão", "JPY", 0.0, 0.0, derrapagem=0.0010, dias_liquidacao=2, pregoes_ano=245,
                observacao="IR não incluído.")
INDIA = Mercado("Índia", "INR", 0.0012, 0.0012, derrapagem=0.0010, dias_liquidacao=1, pregoes_ano=248,
                observacao="Inclui imposto sobre a transação (STT). IR não incluído.")
CHINA_A = Mercado("China A", "CNY", 0.0003, 0.0008, derrapagem=0.0010, dias_liquidacao=1,
                  permite_daytrade=False, pregoes_ano=243,
                  observacao="Quem compra hoje só vende amanhã. IR não incluído.")
GENERICO = Mercado("Genérico", "-", 0.0005, 0.0005, derrapagem=0.0010, observacao="IR não incluído.")
MERCADOS = {k: v for k, v in list(globals().items()) if isinstance(v, Mercado)}


# =====================================================================
# 2. DADOS
# =====================================================================
@dataclass
class Dados:
    datas: np.ndarray
    abertura: np.ndarray
    maxima: np.ndarray
    minima: np.ndarray
    fechamento: np.ndarray
    volume: Optional[np.ndarray] = None

    def __post_init__(self):
        self.datas = np.array([_dia(x) for x in self.datas], dtype="datetime64[D]")
        for c in ("abertura", "maxima", "minima", "fechamento"):
            setattr(self, c, np.asarray(getattr(self, c), dtype=float))
        if self.volume is not None:
            self.volume = np.asarray(self.volume, dtype=float)
        n = len(self.datas)
        if n < 2:
            raise ValueError("Preciso de pelo menos 2 pregões.")
        if any(len(getattr(self, c)) != n for c in ("abertura", "maxima", "minima", "fechamento")):
            raise ValueError("As colunas têm tamanhos diferentes.")
        m = np.vstack([self.abertura, self.maxima, self.minima, self.fechamento])
        if not np.isfinite(m).all() or (m <= 0).any():
            raise ValueError("Há preço vazio, zero ou negativo. Limpe a série antes de estudar.")
        if (np.diff(self.datas).astype(int) <= 0).any():
            raise ValueError("As datas precisam estar em ordem crescente e sem repetição.")
        # pequenas incoerências de arredondamento/ajuste são corrigidas; grandes viram erro
        teto, piso = m.max(axis=0), m.min(axis=0)
        if ((teto / self.maxima - 1) > 0.02).any() or ((1 - piso / self.minima) > 0.02).any():
            raise ValueError("Máxima/mínima incoerentes com abertura/fechamento (mais de 2%).")
        self.maxima, self.minima = teto, piso

    def __len__(self):
        return len(self.datas)

    def saltos_suspeitos(self, limite: float = 0.35) -> List[str]:
        """Dias com variação enorme: quase sempre desdobramento não ajustado ou dado errado."""
        r = self.fechamento[1:] / self.fechamento[:-1] - 1
        return [f"{self.datas[i + 1]}: {r[i]:+.0%}" for i in np.flatnonzero(np.abs(r) > limite)]


def _dia(x):
    if isinstance(x, np.datetime64):
        return x.astype("datetime64[D]")
    if isinstance(x, datetime):
        return np.datetime64(x.date())
    if isinstance(x, date):
        return np.datetime64(x)
    return np.datetime64(str(x)[:10])


def de_dataframe(df) -> Dados:
    """Aceita o DataFrame do yfinance (inclusive com colunas em dois níveis)."""
    nomes = {"abertura": ("open", "abertura"), "maxima": ("high", "maxima", "máxima"),
             "minima": ("low", "minima", "mínima"), "fechamento": ("close", "fechamento"),
             "volume": ("volume",)}
    cols = {}
    for c in df.columns:
        base = c[0] if isinstance(c, tuple) else c
        cols.setdefault(str(base).strip().lower(), c)
    achado = {}
    for k, ops in nomes.items():
        chave = next((cols[o] for o in ops if o in cols), None)
        if chave is None and k != "volume":
            raise ValueError(f"Não achei a coluna de {k}.")
        achado[k] = chave
    limpo = df.dropna(subset=[achado[k] for k in ("abertura", "maxima", "minima", "fechamento")])
    vol = limpo[achado["volume"]].to_numpy(dtype=float) if achado["volume"] is not None else None
    datas = limpo[cols["data"]] if "data" in cols else limpo[cols["date"]] if "date" in cols else limpo.index
    return Dados(np.array([str(x)[:10] for x in datas]),
                 *(limpo[achado[k]].to_numpy(dtype=float) for k in ("abertura", "maxima", "minima", "fechamento")), vol)


def de_csv(caminho: str) -> Dados:
    apelidos = {"date": "data", "open": "abertura", "high": "maxima", "low": "minima", "close": "fechamento"}
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = [{apelidos.get(k.strip().lower(), k.strip().lower()): v for k, v in l.items()} for l in csv.DictReader(f)]
    falta = {"data", "abertura", "maxima", "minima", "fechamento"} - set(linhas[0] if linhas else {})
    if falta:
        raise ValueError(f"Faltam colunas no CSV: {', '.join(sorted(falta))}")
    c = lambda k: np.array([float(l[k]) for l in linhas])
    return Dados(np.array([l["data"][:10] for l in linhas]), c("abertura"), c("maxima"), c("minima"), c("fechamento"),
                 c("volume") if "volume" in linhas[0] else None)


# =====================================================================
# 3. INDICADORES (todos olham só para trás; início sem dado = NaN)
# =====================================================================
def media(x, n):
    x = np.asarray(x, float)
    r = np.full(len(x), np.nan)
    if len(x) >= n:
        s = np.cumsum(np.insert(x, 0, 0.0))
        r[n - 1:] = (s[n:] - s[:-n]) / n
    return r


def _wilder(x, n, inicio):
    r = np.full(len(x), np.nan)
    if len(x) < inicio + n:
        return r
    r[inicio + n - 1] = x[inicio:inicio + n].mean()
    for i in range(inicio + n, len(x)):
        r[i] = r[i - 1] + (x[i] - r[i - 1]) / n
    return r


def rsi(x, n=14):
    """RSI de Wilder."""
    x = np.asarray(x, float)
    d = np.diff(x, prepend=x[0])
    alta, baixa = _wilder(np.maximum(d, 0), n, 1), _wilder(np.maximum(-d, 0), n, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = 100 - 100 / (1 + alta / baixa)
    return np.where(baixa == 0, np.where(alta == 0, 50.0, 100.0), r) * np.where(np.isnan(alta), np.nan, 1.0)


def atr(d: Dados, n=20):
    """Amplitude média verdadeira (Wilder): quanto o ativo costuma andar por dia."""
    ant = np.concatenate([[d.fechamento[0]], d.fechamento[:-1]])
    tr = np.maximum(d.maxima - d.minima, np.maximum(abs(d.maxima - ant), abs(d.minima - ant)))
    return _wilder(tr, n, 0)


def maior_antes(x, n):
    """Maior valor dos n dias ANTERIORES (não inclui hoje)."""
    return _janela(np.asarray(x, float), n, np.max)


def menor_antes(x, n):
    return _janela(np.asarray(x, float), n, np.min)


def _janela(x, n, f):
    r = np.full(len(x), np.nan)
    if len(x) > n:
        r[n:] = f(np.lib.stride_tricks.sliding_window_view(x, n)[:-1], axis=1)
    return r


def variacao(x, n):
    x = np.asarray(x, float)
    r = np.full(len(x), np.nan)
    if len(x) > n:
        r[n:] = x[n:] / x[:-n] - 1
    return r


def volatilidade(x, n=60, pregoes=252):
    x = np.asarray(x, float)
    lr = np.diff(np.log(x))
    r = np.full(len(x), np.nan)
    if len(lr) >= n:
        r[n:] = np.lib.stride_tricks.sliding_window_view(lr, n).std(axis=1, ddof=1) * math.sqrt(pregoes)
    return r


# =====================================================================
# 4. SETUPS: devolvem 1 (comprado) ou 0 (fora), decididos no fechamento
# =====================================================================
def _entra_sai(entra, sai):
    pos = np.zeros(len(entra), dtype=int)
    dentro = 0
    for i in range(len(entra)):
        if dentro:
            if sai[i]:
                dentro = 0
        elif entra[i] and not sai[i]:
            dentro = 1
        pos[i] = dentro
    return pos


def setup_tendencia(d, janela=252, mm=200):
    c, m, v = d.fechamento, media(d.fechamento, mm), variacao(d.fechamento, janela)
    with np.errstate(invalid="ignore"):
        ok = (v > 0) & (c > m)
        return _entra_sai(ok, (c < m) | (v < 0))


def setup_media_longa(d, mm=200, folga=0.01):
    c, m = d.fechamento, media(d.fechamento, mm)
    with np.errstate(invalid="ignore"):
        return _entra_sai(c > m * (1 + folga), c < m * (1 - folga))


def setup_rompimento(d, entrada=55, saida=20):
    c = d.fechamento
    with np.errstate(invalid="ignore"):
        return _entra_sai(c > maior_antes(d.maxima, entrada), c < menor_antes(d.minima, saida))


def setup_reversao(d, gatilho=10, mm=200, saida=5):
    c = d.fechamento
    with np.errstate(invalid="ignore"):
        return _entra_sai((rsi(c, 2) < gatilho) & (c > media(c, mm)), c > media(c, saida))


@dataclass(frozen=True)
class Setup:
    nome: str
    descricao: str
    funcao: Callable
    grade: Sequence[dict]          # variações testadas; cada uma conta como tentativa
    padrao: dict
    aquecimento: int


SETUPS: Dict[str, Setup] = {
    "tendencia": Setup("tendencia", "Compra o que subiu em ~12 meses e está acima da média longa; sai quando perde isso.",
                       setup_tendencia, [dict(janela=j, mm=m) for j in (126, 189, 252) for m in (150, 200)],
                       dict(janela=252, mm=200), 253),
    "media_longa": Setup("media_longa", "Comprado acima da média longa, fora abaixo dela (folga de 1%).",
                         setup_media_longa, [dict(mm=m) for m in (100, 150, 200, 250)], dict(mm=200), 251),
    "rompimento": Setup("rompimento", "Compra quando passa a máxima de N dias; sai na mínima de N/2,75 dias.",
                        setup_rompimento, [dict(entrada=e, saida=s) for e, s in ((20, 10), (40, 15), (55, 20), (100, 40))],
                        dict(entrada=55, saida=20), 101),
    "reversao": Setup("reversao", "Em ativo acima da média de 200, compra queda forte de 2 dias; sai no repique.",
                      setup_reversao, [dict(gatilho=g) for g in (5, 10, 15, 20)], dict(gatilho=10), 201),
}


# =====================================================================
# 5. IMPOSTO MENSAL
# =====================================================================
class ApuradorIR:
    """IR mensal da B3 para pessoa física residente. Premissas:
    - operação comum e day trade são apuradas em separado, cada uma com seu prejuízo;
    - ganho comum é isento se as vendas comuns do mês ficarem até o limite;
    - prejuízo acumula mesmo em mês de venda pequena; ganho isento não gasta prejuízo;
    - o imposto sai do caixa no fechamento do mês (na prática vence no mês seguinte);
    - a retenção na fonte (0,005% / 1%) não é modelada: ela só antecipa imposto."""

    def __init__(self, m: Mercado):
        self.m, self.prej_comum, self.prej_dt = m, 0.0, 0.0
        self._zera()

    def _zera(self):
        self.vendas = self.res_comum = self.res_dt = 0.0

    def registrar(self, valor_venda, lucro, daytrade=False):
        if daytrade:
            self.res_dt += lucro
        else:
            self.vendas += valor_venda
            self.res_comum += lucro

    def fechar_mes(self) -> float:
        imposto = 0.0
        if self.res_comum < 0:
            self.prej_comum -= self.res_comum
        elif self.res_comum > 0 and self.vendas > self.m.isencao_vendas_mes:
            usa = min(self.prej_comum, self.res_comum)
            self.prej_comum -= usa
            imposto += (self.res_comum - usa) * self.m.ir_comum
        if self.res_dt < 0:
            self.prej_dt -= self.res_dt
        elif self.res_dt > 0:
            usa = min(self.prej_dt, self.res_dt)
            self.prej_dt -= usa
            imposto += (self.res_dt - usa) * self.m.ir_daytrade
        self._zera()
        return imposto


# =====================================================================
# 6. BACKTEST
# =====================================================================
@dataclass
class Operacao:
    entrada_em: str
    saida_em: str
    preco_entrada: float
    preco_saida: float
    quantidade: float
    lucro: float            # depois de custos, antes do IR
    retorno: float          # lucro / valor investido
    dias: int
    motivo: str
    daytrade: bool


@dataclass
class Resultado:
    datas: np.ndarray
    patrimonio: np.ndarray
    operacoes: List[Operacao]
    custos: float
    impostos: float
    exposicao: float
    medidas: dict = field(default_factory=dict)


def medidas(patrimonio, pregoes=252, juros_caixa=0.0) -> dict:
    p = np.asarray(patrimonio, float)
    r = p[1:] / p[:-1] - 1
    anos = max(len(r) / pregoes, 1e-9)
    livre = (1 + juros_caixa) ** (1 / pregoes) - 1
    dp = r.std(ddof=1) if len(r) > 1 else 0.0
    pico = np.maximum.accumulate(p)
    queda = p / pico - 1
    abaixo = maior = 0
    for q in queda:
        abaixo = abaixo + 1 if q < 0 else 0
        maior = max(maior, abaixo)
    return {"retorno_total": p[-1] / p[0] - 1, "retorno_ano": (p[-1] / p[0]) ** (1 / anos) - 1 if p[-1] > 0 else -1.0,
            "volatilidade": dp * math.sqrt(pregoes), "sharpe": (r.mean() - livre) / dp * math.sqrt(pregoes) if dp > 0 else 0.0,
            "queda_maxima": float(queda.min()), "pregoes_ate_recuperar": maior, "anos": anos}


def backtest(d: Dados, sinal, m: Mercado, capital=10000.0, max_posicao=1.0, risco=None, stop_atr=None,
             atr_n=20, stop_movel=False, juros_caixa=0.0, inicio=0, fim=None) -> Resultado:
    """Simula dia a dia. Sinal do dia i-1 vira ordem na abertura do dia i.

    risco    : fração do capital que se aceita perder se o stop for atingido (exige stop_atr)
    stop_atr : distância do stop em múltiplos do ATR; se abrir além dele, sai na ABERTURA (pior preço)
    """
    if risco is not None and not stop_atr:
        raise ValueError("Para dimensionar por risco é preciso informar stop_atr.")
    s = np.asarray(sinal).astype(int)
    if len(s) != len(d):
        raise ValueError("O sinal precisa ter o mesmo tamanho dos preços.")
    fim = len(d) if fim is None else fim
    if not 0 <= inicio < fim - 1 <= len(d) - 1:
        raise ValueError("Intervalo do backtest inválido.")
    A = atr(d, atr_n) if stop_atr else None
    o, h, l, c = d.abertura, d.maxima, d.minima, d.fechamento
    mes = d.datas.astype("datetime64[M]")
    livre = (1 + juros_caixa) ** (1 / m.pregoes_ano) - 1
    ir = ApuradorIR(m)
    caixa, qtd, custo_pos, pe, stop, topo, ent = float(capital), 0.0, 0.0, 0.0, None, 0.0, -1
    bloqueado = False
    ops: List[Operacao] = []
    pat = np.empty(fim - inicio)
    tot_custos = tot_ir = 0.0
    dias_dentro = 0

    def vender(i, preco, motivo):
        nonlocal caixa, qtd, tot_custos, stop
        dt = i == ent
        taxa = m.taxa_daytrade if dt and m.taxa_daytrade is not None else m.taxa_venda
        px = preco * (1 - m.derrapagem)
        bruto = qtd * px
        tx = bruto * taxa + m.corretagem
        if dt and m.taxa_daytrade is not None:            # a compra também paga a tarifa de day trade
            dif = qtd * pe * (m.taxa_compra - m.taxa_daytrade)
            tx -= dif
        tot_custos += tx + qtd * preco * m.derrapagem
        caixa += bruto - tx
        lucro = bruto - tx - custo_pos
        ir.registrar(bruto, lucro, dt)
        ops.append(Operacao(str(d.datas[ent]), str(d.datas[i]), pe, px, qtd, lucro, lucro / custo_pos,
                            int(i - ent), motivo, dt))
        qtd, stop = 0.0, None

    for i in range(inicio, fim):
        if caixa > 0:
            caixa *= 1 + livre
        quer = s[i - 1] if i > 0 else 0
        if not quer:
            bloqueado = False
        if qtd and not quer:
            vender(i, o[i], "sinal")
        elif not qtd and quer and not bloqueado:
            px = o[i] * (1 + m.derrapagem)
            dist = stop_atr * A[i - 1] if stop_atr and i > 0 else None
            if dist is None or (np.isfinite(dist) and 0 < dist < px):
                base = caixa
                orc = base * max_posicao
                if risco is not None:
                    orc = min(orc, base * risco / dist * px)
                orc = min(orc, caixa) - m.corretagem
                q = orc / (px * (1 + m.taxa_compra))
                if q * px > 0:
                    tx = q * px * m.taxa_compra + m.corretagem
                    custo_pos, pe, qtd, ent = q * px + tx, px, q, i
                    caixa -= custo_pos
                    tot_custos += tx + q * o[i] * m.derrapagem
                    stop, topo = (px - dist if dist else None), px
        if qtd and stop is not None and (i > ent or m.permite_daytrade):
            if i > ent and o[i] <= stop:
                vender(i, o[i], "stop (abriu abaixo)")
                bloqueado = True
            elif l[i] <= stop:
                vender(i, stop, "stop")
                bloqueado = True
        if qtd:
            dias_dentro += 1
            if stop is not None and stop_movel:
                topo = max(topo, h[i])
                if np.isfinite(A[i]):
                    stop = max(stop, topo - stop_atr * A[i])
        ultimo = i == fim - 1
        if ultimo and qtd:
            vender(i, c[i], "fim do período")
        if ultimo or mes[i + 1] != mes[i]:
            t = ir.fechar_mes()
            caixa -= t
            tot_ir += t
        pat[i - inicio] = caixa + qtd * c[i]
    pat = np.concatenate([[capital], pat])
    r = Resultado(d.datas[inicio:fim], pat, ops, tot_custos, tot_ir, dias_dentro / (fim - inicio))
    r.medidas = medidas(pat, m.pregoes_ano, juros_caixa)
    r.medidas.update(resumo_operacoes([x.retorno for x in ops]))
    return r


def comprar_e_segurar(d, m, capital=10000.0, juros_caixa=0.0, inicio=0, fim=None) -> Resultado:
    return backtest(d, np.ones(len(d)), m, capital, juros_caixa=juros_caixa, inicio=max(inicio, 1), fim=fim)


def resumo_operacoes(retornos) -> dict:
    r = np.asarray(retornos, float)
    if len(r) == 0:
        return {"operacoes": 0, "acerto": 0.0, "ganho_medio": 0.0, "perda_media": 0.0, "payoff": 0.0, "expectativa": 0.0}
    g, p = r[r > 0], r[r <= 0]
    gm, pm = (g.mean() if len(g) else 0.0), (-p.mean() if len(p) else 0.0)
    return {"operacoes": len(r), "acerto": len(g) / len(r), "ganho_medio": float(gm), "perda_media": float(pm),
            "payoff": float(gm / pm) if pm > 0 else float("inf"), "expectativa": float(r.mean())}


# =====================================================================
# 7. FOI HABILIDADE OU SORTE?
# =====================================================================
def _sr(r):
    dp = r.std(ddof=1)
    return r.mean() / dp if dp > 0 else 0.0


def _formato(r):
    z = (r - r.mean()) / r.std()
    return float((z ** 3).mean()), float((z ** 4).mean())


def sharpe_probabilistico(ret, alvo=0.0):
    """Chance de o Sharpe verdadeiro (por pregão) ser maior que `alvo`, corrigindo assimetria e caudas."""
    r = np.asarray(ret, float)
    if len(r) < 30 or r.std() == 0:
        return 0.0
    sr, (g3, g4) = _sr(r), _formato(r)
    den = 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2
    return _N.cdf((sr - alvo) * math.sqrt(len(r) - 1) / math.sqrt(max(den, 1e-12)))


def sharpe_esperado_por_sorte(tentativas: int, desvio_entre_tentativas: float):
    """Melhor Sharpe que se espera ACHAR POR ACASO depois de testar N variações sem valor."""
    if tentativas <= 1:
        return 0.0
    a, b = _N.inv_cdf(1 - 1 / tentativas), _N.inv_cdf(1 - 1 / (tentativas * math.e))
    return desvio_entre_tentativas * ((1 - _EULER) * a + _EULER * b)


def sharpe_deflacionado(ret, tentativas: int, sharpes_tentados: Optional[Sequence[float]] = None):
    """Bailey e López de Prado (2014). Sharpes por pregão, não anualizados."""
    r = np.asarray(ret, float)
    minimo = 1 / math.sqrt(max(len(r) - 1, 1))
    dp = max(np.std(sharpes_tentados, ddof=1), minimo) if sharpes_tentados is not None and len(sharpes_tentados) > 1 else minimo
    return sharpe_probabilistico(r, sharpe_esperado_por_sorte(tentativas, dp))


def _ret_posicao(d, sinal, custo, livre, inicio):
    """Retorno de abertura a abertura, só para o teste do macaco (sem stop e sem IR)."""
    pos = np.concatenate([[0], np.asarray(sinal)[:-1]]).astype(float)[inicio:-1]
    ro = (d.abertura[1:] / d.abertura[:-1] - 1)[inicio:]
    return pos, ro - livre


def teste_macaco(cesta: Mapping[str, Dados], sinais: Mapping[str, np.ndarray], m: Mercado, juros_caixa=0.0,
                 inicio=0, n=1000, semente=7) -> float:
    """O macaco entra o mesmo número de vezes, fica o mesmo tempo, mas em datas deslocadas ao acaso.
    Devolve a fração de macacos que foram tão bem ou melhor. Perto de 0 = o momento de entrada importou."""
    g = np.random.default_rng(semente)
    livre = (1 + juros_caixa) ** (1 / m.pregoes_ano) - 1
    meio = m.custo_ida_volta() / 2
    pares = [_ret_posicao(d, sinais[k], meio, livre, inicio) for k, d in cesta.items()]
    pares = [(p, r) for p, r in pares if len(p) > 60 and 0 < p.mean() < 1]
    if not pares:
        return 1.0

    def nota(desloc):
        tot = 0.0
        for p, r in pares:
            q = np.roll(p, int(desloc * len(p))) if desloc else p
            x = q * r - meio * np.abs(np.diff(q, prepend=q[-1] if desloc else 0.0))
            tot += _sr(x)
        return tot / len(pares)

    obs = nota(0.0)
    melhores = sum(nota(u) >= obs for u in g.uniform(0.02, 0.98, n))
    return (1 + melhores) / (n + 1)


def avaliar_operacoes(retornos, n=5000, semente=7) -> dict:
    """Recebe o resultado de cada operação (em % ou em R) e diz se já dá para confiar."""
    r = np.asarray(retornos, float)
    base = resumo_operacoes(r)
    if len(r) < 5:
        return {**base, "ic95": (float("nan"),) * 2, "operacoes_necessarias": None,
                "conclusao": "Poucas operações: ainda não dá para concluir nada."}
    g = np.random.default_rng(semente)
    med = r[g.integers(0, len(r), (n, len(r)))].mean(axis=1)
    lo, hi = np.percentile(med, [2.5, 97.5])
    dp = r.std(ddof=1)
    precisa = math.ceil(((1.96 + 0.84) * dp / abs(r.mean())) ** 2) if r.mean() else None
    if len(r) < 30:
        txt = "Menos de 30 operações: amostra pequena, trate como indício e não como prova."
    elif lo > 0:
        txt = "O ganho médio ficou acima de zero mesmo na faixa pessimista."
    elif hi < 0:
        txt = "Está perdendo de forma consistente: pare e revise."
    else:
        txt = "Ainda não dá para separar de sorte: o zero está dentro da faixa provável."
    return {**base, "ic95": (float(lo), float(hi)), "operacoes_necessarias": precisa, "conclusao": txt}


_RHO = 14                      # ajusta o teste para ser mais sensível entre 3 meses e 1 ano de pregões


def _fronteira(T, erro=0.05):
    """Quanto a soma das diferenças pode andar só por sorte, mesmo para quem confere TODO dia (mistura normal, Robbins)."""
    return math.sqrt((T + _RHO) * math.log((T + _RHO) / (_RHO * erro * erro)))


def comparar_carteiras(a, b, nome_a="A", nome_b="B", minimo=21, teto=2520, erro=0.05) -> dict:
    """Compara duas curvas de patrimônio dos MESMOS pregões (ex.: Você x Robô).

    Pode ser olhada todo dia. Um teste comum, conferido diariamente, acusa "prova" em cerca de 1 de cada 3
    disputas EMPATADAS em três meses; este mantém o alarme falso abaixo de 5% no total das olhadas.
    Passe só dias de pregão: ponto repetido de fim de semana distorce a conta."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) != len(b):
        raise ValueError("As duas curvas precisam ter os mesmos dias.")
    if len(a) < 2 or not (np.isfinite(a).all() and np.isfinite(b).all()) or (a <= 0).any() or (b <= 0).any():
        raise ValueError("As curvas precisam de pelo menos 2 valores, todos positivos.")
    dif = np.diff(np.log(a)) - np.diff(np.log(b))
    T, soma = len(dif), float(dif.sum())
    y = dif - dif.mean()
    var = float(y @ y) / T
    longa = var + 2 * sum((1 - k / 6) * float(y[k:] @ y[:-k]) / T for k in range(1, min(6, T)))   # dias que se puxam
    dp = math.sqrt(max(var, longa) * T / max(T - 1, 1))
    r = {"vantagem_pontos": float((a[-1] / a[0] - b[-1] / b[0]) * 100), "pregoes_observados": T, "minimo": minimo,
         "lider": nome_a if soma > 0 else nome_b if soma < 0 else None, "decidido": False, "pregoes_para_concluir": None}
    if T < minimo:
        return {**r, "situacao": "cedo", "conclusao": f"Cedo demais: {T} de {minimo} pregões para a primeira conta."}
    if dp < 1e-12 or soma == 0:
        return {**r, "situacao": "empate", "conclusao": "As duas andaram igual até aqui."}
    r["decidido"] = abs(soma) > dp * _fronteira(T, erro)
    passo = abs(soma) / T
    r["pregoes_para_concluir"] = T if r["decidido"] else next(
        (n for n in range(T + 1, teto + 1) if passo * n > dp * _fronteira(n, erro)), None)
    if r["decidido"]:
        return {**r, "situacao": "prova", "conclusao": f"{r['lider']} foi melhor e a diferença passa do que a sorte costuma explicar."}
    falta = (f"No ritmo atual, a prova viria com cerca de {r['pregoes_para_concluir']} pregões." if r["pregoes_para_concluir"]
             else "No ritmo atual, levaria mais de 10 anos para provar.")
    return {**r, "situacao": "sorte", "conclusao": f"{r['lider']} está na frente, mas a diferença ainda cabe na sorte. {falta}"}


# =====================================================================
# 8. ESTUDO COMPLETO DE UM SETUP
# =====================================================================
@dataclass
class Estudo:
    setup: str
    mercado: str
    parametros: dict
    veredito: str
    provas: List[dict]
    fora_da_amostra: dict
    segurar: dict
    tentativas: int
    ativos: int
    alertas: List[str]


def _carteira(resultados: List[Resultado]) -> tuple:
    """Média simples dos retornos diários dos ativos disponíveis em cada data."""
    todas = np.unique(np.concatenate([r.datas for r in resultados]))
    soma, cont = np.zeros(len(todas)), np.zeros(len(todas))
    for r in resultados:
        ret = r.patrimonio[1:] / r.patrimonio[:-1] - 1
        ix = np.searchsorted(todas, r.datas)
        soma[ix] += ret
        cont[ix] += 1
    ret = soma / cont
    return ret, np.concatenate([[1.0], np.cumprod(1 + ret)])


def estudar(cesta: Mapping[str, Dados], setup: str, m: Mercado, juros_caixa=0.0, treino=0.6, tentativas_extras=0,
            stop_atr=None, macacos=1000, semente=7) -> Estudo:
    """Escolhe o parâmetro só na 1ª parte do histórico e cobra o resultado na 2ª, que ele nunca viu.

    tentativas_extras: quantas outras ideias/ativos/setups já foram testados antes deste. Seja honesto:
    quanto mais tentativas, mais fácil achar algo bonito por acaso."""
    if setup not in SETUPS:
        raise ValueError(f"Setup desconhecido: {setup}. Opções: {', '.join(SETUPS)}")
    S = SETUPS[setup]
    minimo = S.aquecimento + 250
    alertas = [f"{k}: histórico curto, ficou fora" for k, d in cesta.items() if len(d) < minimo]
    cesta = {k: d for k, d in cesta.items() if len(d) >= minimo}
    if not cesta:
        raise ValueError(f"Preciso de pelo menos {minimo} pregões por ativo.")
    saltos = {k: s for k, d in cesta.items() if (s := d.saltos_suspeitos())}
    if saltos:
        ex = "; ".join(f"{k} {s[0]}" for k, s in list(saltos.items())[:3])
        alertas.append(f"{len(saltos)} ativo(s) com variação de mais de 35% em um dia; confira se é desdobramento não ajustado ({ex})")
    if juros_caixa == 0:
        alertas.append("Juros do caixa não informados: a comparação com a renda fixa ficou de fora.")
    if not m.ir_incluido:
        alertas.append("Imposto de renda NÃO incluído neste mercado.")

    def corte(d):
        return S.aquecimento + int((len(d) - S.aquecimento) * treino)

    def roda(par, m_, de, ate):
        return [backtest(d, S.funcao(d, **par), m_, stop_atr=stop_atr, juros_caixa=juros_caixa, inicio=de(d), fim=ate(d))
                for d in cesta.values()]

    livre = (1 + juros_caixa) ** (1 / m.pregoes_ano) - 1
    aq = lambda d: S.aquecimento
    # vale o que sobrou no bolso (retorno composto), não a média diária, que engana quando há oscilação
    venceu_caixa = lambda x: x["sharpe"] > 0 and x["retorno_ano"] > juros_caixa
    tent = []
    for par in S.grade:
        ret, _ = _carteira(roda(par, m, aq, corte))
        tent.append((_sr(ret - livre), par))
    melhor = max(tent, key=lambda t: t[0])[1]
    n_tent = len(S.grade) + int(tentativas_extras)

    fora = roda(melhor, m, corte, len)
    ret_fora, curva = _carteira(fora)
    med = medidas(curva, m.pregoes_ano, juros_caixa)
    seg_ret, seg_curva = _carteira([comprar_e_segurar(d, m, juros_caixa=juros_caixa, inicio=corte(d)) for d in cesta.values()])
    seg = medidas(seg_curva, m.pregoes_ano, juros_caixa)
    tudo = roda(melhor, m, aq, len)
    ret_tudo, _ = _carteira(tudo)
    ops = [x.retorno for r in tudo for x in r.operacoes]
    ops_fora = [x.retorno for r in fora for x in r.operacoes]
    med.update(resumo_operacoes(ops_fora))
    med["exposicao"] = float(np.mean([r.exposicao for r in fora]))
    caro = replace(m, taxa_compra=2 * m.taxa_compra, taxa_venda=2 * m.taxa_venda, derrapagem=2 * m.derrapagem,
                   corretagem=2 * m.corretagem, taxa_daytrade=None if m.taxa_daytrade is None else 2 * m.taxa_daytrade)
    med_caro = medidas(_carteira(roda(melhor, caro, corte, len))[1], m.pregoes_ano, juros_caixa)
    p_macaco = teste_macaco(cesta, {k: S.funcao(d, **melhor) for k, d in cesta.items()}, m, juros_caixa, S.aquecimento,
                            macacos, semente)
    dsr = sharpe_deflacionado(ret_tudo - livre, n_tent, [t[0] for t in tent])
    sem_melhores = np.sort(ops)[:-max(1, len(ops) // 20)] if len(ops) > 1 else np.array([0.0])
    vizinhos = np.mean([venceu_caixa(medidas(_carteira(roda(p, m, corte, len))[1], m.pregoes_ano, juros_caixa)) for p in S.grade])

    P = lambda nome, ok, valor, regra, elimina=False: dict(prova=nome, passou=bool(ok), valor=valor, regra=regra, elimina=elimina)
    provas = [
        P("Amostra", len(ops) >= 30, f"{len(ops)} operações", "pelo menos 30"),
        P("Ganhou da renda fixa no período que nunca viu", venceu_caixa(med),
          f"{med['retorno_ano']:+.1%} ao ano contra {juros_caixa:.1%}", "render mais que o caixa", True),
        P("Aguenta custo dobrado", venceu_caixa(med_caro), f"{med_caro['retorno_ano']:+.1%} ao ano", "render mais que o caixa", True),
        P("Venceu o macaco", p_macaco <= 0.05, f"{p_macaco:.1%} dos macacos empataram ou ganharam", "no máximo 5%", True),
        P("Melhor que comprar e segurar", med["sharpe"] > seg["sharpe"], f"Sharpe {med['sharpe']:.2f} contra {seg['sharpe']:.2f}",
          "relação ganho/risco maior"),
        P("Desconto pelas tentativas", dsr >= 0.95, f"{dsr:.0%} de confiança após {n_tent} tentativas", "pelo menos 95%"),
        P("Não depende de poucos acertos", sem_melhores.mean() > 0, f"{sem_melhores.mean():+.2%} por operação sem os 5% melhores",
          "continuar positivo"),
        P("Parâmetros vizinhos também funcionam", vizinhos >= 0.75, f"{vizinhos:.0%} das variações renderam mais que o caixa", "pelo menos 75%"),
    ]
    if not provas[0]["passou"]:
        ver = "AMOSTRA INSUFICIENTE"
    elif any(p["elimina"] and not p["passou"] for p in provas):
        ver = "REPROVADO"
    elif all(p["passou"] for p in provas):
        ver = "APROVADO PARA SIMULAÇÃO"
    else:
        ver = "FRÁGIL"
    return Estudo(setup, m.nome, melhor, ver, provas, med, seg, n_tent, len(cesta), alertas)


def texto_estudo(e: Estudo) -> str:
    L = [f"SETUP: {e.setup}  |  {e.mercado}  |  {e.ativos} ativo(s)  |  parâmetros {e.parametros}", f"VEREDITO: {e.veredito}", ""]
    for p in e.provas:
        L.append(f"  [{'ok' if p['passou'] else 'X '}] {p['prova']}: {p['valor']} (regra: {p['regra']})")
    f, s = e.fora_da_amostra, e.segurar
    L += ["", f"Período nunca visto ({f['anos']:.1f} anos)      setup      comprar e segurar",
          f"  retorno ao ano                {f['retorno_ano']:>+8.1%}      {s['retorno_ano']:>+8.1%}",
          f"  maior queda                   {f['queda_maxima']:>+8.1%}      {s['queda_maxima']:>+8.1%}",
          f"  Sharpe                        {f['sharpe']:>8.2f}      {s['sharpe']:>8.2f}",
          f"  acerto {f['acerto']:.0%} | ganho médio {f['ganho_medio']:.1%} | perda média {f['perda_media']:.1%} | "
          f"tempo comprado {f['exposicao']:.0%}"]
    L += [f"  ! {a}" for a in e.alertas]
    L += ["", "Resultado passado não garante resultado futuro. 'Aprovado' significa apto a SIMULAR, não a comprar."]
    return "\n".join(L)


# =====================================================================
# 9. PLANO DA OPERAÇÃO: tamanho, risco e ponto de equilíbrio
# =====================================================================
def acerto_minimo(entrada, stop, alvo, m: Mercado, ir=None) -> float:
    """Taxa de acerto em que se fica no zero a zero, já com custos e imposto no ganho."""
    c = m.custo_ida_volta()
    ir = m.ir_comum if ir is None else ir
    ganho = ((alvo - entrada) / entrada - c) * (1 - ir)
    perda = (entrada - stop) / entrada + c
    return 1.0 if ganho <= 0 else perda / (ganho + perda)


def kelly(acerto, payoff) -> float:
    """Fração teórica. Na prática use no máximo 1/4 dela: o acerto é sempre estimado."""
    return 0.0 if payoff <= 0 else max(0.0, acerto - (1 - acerto) / payoff)


def montar_plano(ticker, entrada, stop, alvo, capital, m: Mercado = B3_ACOES, risco=0.01, max_posicao=0.20,
                 caixa_liquidado=None, volume_medio_financeiro=None, risco_ja_aberto=0.0, teto_risco_total=0.06,
                 vendas_no_mes=0.0, lote=1) -> dict:
    """Só para compra. Devolve números e avisos; a decisão e a ordem são da pessoa.

    caixa_liquidado: dinheiro que JÁ caiu na conta (não conta venda ainda em liquidação).
    risco_ja_aberto: fração do capital em risco nas outras posições abertas."""
    if not (0 < stop < entrada < alvo):
        raise ValueError("Na compra: stop abaixo da entrada e alvo acima dela.")
    if not (0 < risco <= 0.05):
        raise ValueError("Risco por operação deve ficar entre 0 e 5% do capital.")
    if capital <= 0 or lote < 1:
        raise ValueError("Capital e lote precisam ser positivos.")
    caixa = capital if caixa_liquidado is None else caixa_liquidado
    c = m.custo_ida_volta()
    por_acao = (entrada - stop) + entrada * c
    folga = max(0.0, teto_risco_total - risco_ja_aberto)
    limites = {"risco por operação": capital * min(risco, folga) / por_acao,
               "tamanho máximo da posição": capital * max_posicao / entrada,
               "dinheiro já liquidado": max(0.0, caixa - m.corretagem) / (entrada * (1 + m.taxa_compra + m.derrapagem))}
    if volume_medio_financeiro is not None:
        limites["liquidez (1% do volume médio)"] = 0.01 * volume_medio_financeiro / entrada
    manda = min(limites, key=limites.get)
    q = int(limites[manda] // lote * lote)
    valor = q * entrada
    perda = q * por_acao + 2 * m.corretagem * (q > 0)
    bruto = q * (alvo - entrada) - valor * c - 2 * m.corretagem * (q > 0)
    isento = m.isencao_vendas_mes > 0 and vendas_no_mes + q * alvo <= m.isencao_vendas_mes
    ir = 0.0 if isento else m.ir_comum
    ganho = bruto * (1 - ir) if bruto > 0 else bruto
    ac = acerto_minimo(entrada, stop, alvo, m, ir)
    av = []
    if q == 0:
        av.append(f"Quantidade zero: o limite '{manda}' não deixa comprar nem um lote.")
    if risco_ja_aberto + (perda / capital) > teto_risco_total + 1e-9:
        av.append("Passa do teto de risco somado das posições abertas.")
    if (alvo - entrada) < 1.5 * (entrada - stop):
        av.append("O alvo é menor que 1,5x o risco: exige acertar muito.")
    if c > 0.25 * (alvo - entrada) / entrada:
        av.append("Os custos comem mais de um quarto do ganho previsto.")
    if not m.ir_incluido:
        av.append("IR não incluído neste mercado.")
    av.append("O stop pode falhar: se abrir abaixo dele, a perda é maior que a calculada.")
    return {"ticker": ticker, "mercado": m.nome, "moeda": m.moeda, "entrada": entrada, "stop": stop, "alvo": alvo,
            "quantidade": q, "valor": valor, "limite_que_mandou": manda, "perda_se_stop": perda,
            "perda_pct_capital": perda / capital, "ganho_liquido_no_alvo": ganho,
            "ganho_por_1_de_risco": ganho / perda if perda else 0.0, "acerto_minimo": ac, "venda_isenta_de_ir": isento,
            "liquidacao": f"D+{m.dias_liquidacao}", "avisos": av}


def risco_de_queda(retornos_R, risco=0.01, operacoes=100, queda=0.20, n=5000, semente=7) -> float:
    """Chance de o capital cair `queda` a partir do topo em algum momento das próximas operações."""
    r = np.asarray(retornos_R, float)
    if len(r) < 10:
        raise ValueError("Preciso de pelo menos 10 operações passadas.")
    g = np.random.default_rng(semente)
    cres = np.cumprod(np.maximum(1 + risco * r[g.integers(0, len(r), (n, operacoes))], 1e-9), axis=1)
    cres = np.concatenate([np.ones((n, 1)), cres], axis=1)
    return float(((cres / np.maximum.accumulate(cres, axis=1) - 1).min(axis=1) <= -queda).mean())


# =====================================================================
# 10. FILTROS E ALERTAS
# =====================================================================
def forca_relativa(cesta: Mapping[str, Dados], janela=252, pula=21, volume_minimo=0.0) -> List[dict]:
    """Ranking pelo retorno de 12 meses SEM o último mês (o último mês costuma devolver)."""
    out = []
    for k, d in cesta.items():
        if len(d) <= janela:
            continue
        c = d.fechamento
        vf = float(np.mean(c[-21:] * d.volume[-21:])) if d.volume is not None else None
        if volume_minimo and (vf is None or vf < volume_minimo):
            continue
        out.append({"ticker": k, "forca": float(c[-1 - pula] / c[-1 - janela] - 1), "ultimo_mes": float(c[-1] / c[-1 - pula] - 1),
                    "acima_mm200": bool(c[-1] > c[-200:].mean()), "volume_financeiro": vf})
    return sorted(out, key=lambda x: -x["forca"])


def regime(indice: Dados) -> dict:
    """Clima do mercado pelo índice da bolsa."""
    c = indice.fechamento
    if len(c) < 260:
        raise ValueError("Preciso de pelo menos 260 pregões do índice.")
    v = volatilidade(c, 21)
    vv = v[np.isfinite(v)]
    alta = bool(c[-1] > c[-200:].mean())
    nervoso = bool(vv[-1] > np.percentile(vv, 80))
    dia = c[-1] / c[-2] - 1
    if dia <= -0.10:
        t = "PÂNICO: queda de 10% ou mais no dia. Não abrir posição nova por impulso."
    elif not alta and nervoso:
        t = "DEFENSIVO: abaixo da média de 200 e nervoso. Foi depois de quedas assim que o momentum mais falhou."
    elif not alta:
        t = "FRACO: abaixo da média de 200 dias."
    elif nervoso:
        t = "ALTA NERVOSA: tendência boa, oscilação alta; o tamanho por risco já encolhe a posição."
    else:
        t = "FAVORÁVEL: acima da média de 200 e calmo."
    return {"clima": t, "acima_mm200": alta, "volatilidade_mes": float(vv[-1]), "variacao_dia": float(dia)}


def alertas_de_perigo(d: Dados, volume_minimo=0.0) -> List[str]:
    """Sinais que pedem cautela. Indicam, não provam."""
    c, a = d.fechamento, []
    if len(c) > 504 and c[-1] / c[-505] - 1 >= 1.0:
        a.append("Subiu 100% ou mais em 2 anos: em setores com alta assim, a chance histórica de um tombo de 40% foi bem maior.")
    if len(c) > 21 and c[-1] / c[-22] - 1 >= 0.6:
        a.append("Subiu 60% ou mais em um mês: padrão comum em puxada artificial. Procure fato relevante antes de tudo.")
    if d.volume is not None and len(c) > 130:
        antigo, novo = np.median(d.volume[-130:-10]), np.mean(d.volume[-5:])
        if antigo > 0 and novo > 5 * antigo:
            a.append("Volume mais de 5x o normal: descubra o motivo.")
        fin = float(np.mean(c[-21:] * d.volume[-21:]))
        if volume_minimo and fin < volume_minimo:
            a.append("Pouco negociada: pode não haver comprador na hora de sair.")
    if c[-1] < 1:
        a.append("Preço abaixo de 1: um centavo já é uma variação grande.")
    if d.saltos_suspeitos():
        a.append("Há saltos no histórico que parecem desdobramento não ajustado.")
    return a


# =====================================================================
# 11. LINHA DE COMANDO
# =====================================================================
def serie_ficticia(n=2500, tendencia=0.0003, vol=0.015, semente=1, persistencia=0.0) -> Dados:
    """DADOS FICTÍCIOS para teste. persistencia>0 cria tendências de verdade."""
    g = np.random.default_rng(semente)
    ruido = g.normal(0, vol, n)
    onda = np.zeros(n)
    if persistencia:
        for i in range(1, n):
            onda[i] = 0.99 * onda[i - 1] + g.normal(0, persistencia)
    c = 20 * np.exp(np.cumsum(tendencia + onda + ruido))
    o = np.concatenate([[20], c[:-1]]) * np.exp(g.normal(0, vol / 4, n))
    h = np.maximum(o, c) * np.exp(abs(g.normal(0, vol / 3, n)))
    l = np.minimum(o, c) * np.exp(-abs(g.normal(0, vol / 3, n)))
    dias = np.busday_offset("2015-01-01", np.arange(n), roll="forward")
    return Dados(dias, o, h, l, c, g.uniform(1e6, 2e6, n))


def _mostrar(p):
    for k, v in p.items():
        if k == "avisos":
            for a in v:
                print("  !", a)
        else:
            pct = k in ("acerto_minimo", "perda_pct_capital")
            print(f"  {k.replace('_', ' '):<26} {f'{v:.1%}' if pct else f'{v:.2f}' if isinstance(v, float) else v}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Motor de especulação (não envia ordens).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="mostra tudo funcionando com dados fictícios")
    e = sub.add_parser("estudar", help="testa um setup em um ou mais CSVs")
    e.add_argument("csv", nargs="+")
    e.add_argument("--setup", choices=list(SETUPS), default="rompimento")
    e.add_argument("--mercado", choices=list(MERCADOS), default="B3_ACOES")
    e.add_argument("--juros", type=float, default=0.0, help="juros do caixa ao ano, ex.: 0.10")
    e.add_argument("--tentativas", type=int, default=0, help="quantas outras ideias já foram testadas")
    e.add_argument("--stop-atr", type=float, default=None)
    p = sub.add_parser("plano", help="calcula tamanho e risco de uma compra")
    for nome in ("entrada", "stop", "alvo", "capital"):
        p.add_argument(f"--{nome}", type=float, required=True)
    p.add_argument("--ticker", default="-")
    p.add_argument("--risco", type=float, default=0.01)
    p.add_argument("--caixa", type=float, default=None, help="dinheiro já liquidado")
    p.add_argument("--mercado", choices=list(MERCADOS), default="B3_ACOES")
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        print("DADOS FICTÍCIOS\n")
        cesta = {f"FICT{i}": serie_ficticia(semente=i, persistencia=0.0004) for i in range(1, 6)}
        print(texto_estudo(estudar(cesta, "tendencia", B3_ACOES, juros_caixa=0.05, macacos=300)), "\n")
        _mostrar(montar_plano("FICT1", 30, 28, 36, 10000))
    elif a.cmd == "estudar":
        print(texto_estudo(estudar({c: de_csv(c) for c in a.csv}, a.setup, MERCADOS[a.mercado], a.juros,
                                   tentativas_extras=a.tentativas, stop_atr=a.stop_atr)))
    else:
        _mostrar(montar_plano(a.ticker, a.entrada, a.stop, a.alvo, a.capital, MERCADOS[a.mercado], a.risco, caixa_liquidado=a.caixa))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
