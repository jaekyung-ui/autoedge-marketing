"""매매 신호 생성. 신호는 해당 봉의 종가 기준으로 계산된다."""
import pandas as pd


def sma_crossover(df: pd.DataFrame, fast: int = 20, slow: int = 50) -> pd.Series:
    """단기 이동평균이 장기 이동평균보다 위면 1(보유), 아니면 0(현금).

    반환값은 '이 봉 종가 시점에 원하는 포지션'이다.
    실제 체결은 backtest 에서 다음 봉 시가로 처리해 미래 데이터 참조(look-ahead)를 막는다.
    """
    if fast >= slow:
        raise ValueError("fast 는 slow 보다 작아야 합니다")
    close = df["close"]
    fast_ma = close.rolling(fast).mean()
    slow_ma = close.rolling(slow).mean()
    signal = (fast_ma > slow_ma).astype(int)
    signal[slow_ma.isna()] = 0  # 데이터가 부족한 구간은 진입하지 않음
    return signal
