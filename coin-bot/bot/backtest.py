"""현물·롱 전용 단순 백테스터 (레버리지/공매도 없음)."""
from dataclasses import dataclass

import pandas as pd


@dataclass
class BacktestResult:
    equity: pd.Series
    trades: int
    total_return: float
    max_drawdown: float
    buy_and_hold_return: float

    def summary(self) -> str:
        return (
            f"거래 횟수        : {self.trades}\n"
            f"전략 수익률      : {self.total_return:+.2%}\n"
            f"단순 보유 수익률 : {self.buy_and_hold_return:+.2%}\n"
            f"최대 낙폭(MDD)   : {self.max_drawdown:.2%}"
        )


def run_backtest(
    df: pd.DataFrame,
    signal: pd.Series,
    initial_cash: float = 1_000_000.0,
    fee_rate: float = 0.001,   # 편도 수수료 0.1%
    slippage: float = 0.0005,  # 편도 슬리피지 0.05%
) -> BacktestResult:
    """signal[t] 는 t 봉 종가에서 결정되고, t+1 봉 시가에 체결된다."""
    if len(df) != len(signal):
        raise ValueError("df 와 signal 길이가 다릅니다")

    cash, qty, trades = initial_cash, 0.0, 0
    equity = []
    opens, closes = df["open"].to_numpy(), df["close"].to_numpy()
    sig = signal.to_numpy()

    for i in range(len(df)):
        # 직전 봉의 신호를 이번 봉 시가에 반영
        if i > 0:
            want = sig[i - 1]
            if want == 1 and qty == 0:
                price = opens[i] * (1 + slippage)
                qty = cash * (1 - fee_rate) / price
                cash = 0.0
                trades += 1
            elif want == 0 and qty > 0:
                price = opens[i] * (1 - slippage)
                cash = qty * price * (1 - fee_rate)
                qty = 0.0
                trades += 1
        equity.append(cash + qty * closes[i])

    eq = pd.Series(equity, index=df.index, name="equity")
    peak = eq.cummax()
    mdd = float(((eq - peak) / peak).min())
    return BacktestResult(
        equity=eq,
        trades=trades,
        total_return=float(eq.iloc[-1] / initial_cash - 1),
        max_drawdown=mdd,
        buy_and_hold_return=float(closes[-1] / opens[0] - 1),
    )
