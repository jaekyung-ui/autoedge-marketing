import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bot.backtest import run_backtest  # noqa: E402
from bot.strategy import sma_crossover  # noqa: E402


def make_df(prices):
    idx = pd.date_range("2024-01-01", periods=len(prices), freq="h", tz="UTC")
    return pd.DataFrame({"open": prices, "high": prices, "low": prices, "close": prices, "volume": 1.0}, index=idx)


def test_no_signal_keeps_cash():
    df = make_df([100.0] * 10)
    r = run_backtest(df, pd.Series(0, index=df.index))
    assert r.trades == 0 and r.total_return == 0


def test_executes_on_next_bar_open_not_same_bar():
    # 신호가 1번 봉에서 나오면 2번 봉 시가에 매수해야 함 (1번 봉 가격 사용 금지)
    df = make_df([100.0, 100.0, 200.0, 200.0])
    sig = pd.Series([0, 1, 1, 1], index=df.index)
    r = run_backtest(df, sig, fee_rate=0, slippage=0)
    assert r.trades == 1
    assert r.total_return == pytest.approx(0.0)  # 200에 사서 200에 끝남


def test_fees_reduce_return():
    df = make_df([100.0, 100.0, 100.0, 100.0])
    sig = pd.Series([1, 0, 0, 0], index=df.index)
    r = run_backtest(df, sig, fee_rate=0.001, slippage=0)
    assert r.trades == 2 and r.total_return < 0


def test_sma_no_position_during_warmup():
    df = make_df([float(i) for i in range(1, 61)])
    sig = sma_crossover(df, 5, 20)
    assert sig.iloc[:19].sum() == 0
    assert sig.iloc[-1] == 1


def test_sma_rejects_bad_params():
    with pytest.raises(ValueError):
        sma_crossover(make_df([1.0] * 10), 20, 5)
