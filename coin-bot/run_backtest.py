"""사용 예:
  python run_backtest.py --exchange upbit --symbol BTC/KRW --timeframe 1h
  python run_backtest.py --csv data/btc.csv
"""
import argparse

from bot.backtest import run_backtest
from bot.data import fetch_ohlcv, load_csv
from bot.strategy import sma_crossover


def main() -> None:
    p = argparse.ArgumentParser(description="코인 봇 백테스트 (실제 주문 없음)")
    p.add_argument("--csv")
    p.add_argument("--exchange", default="upbit")
    p.add_argument("--symbol", default="BTC/KRW")
    p.add_argument("--timeframe", default="1h")
    p.add_argument("--limit", type=int, default=1000)
    p.add_argument("--fast", type=int, default=20)
    p.add_argument("--slow", type=int, default=50)
    p.add_argument("--fee", type=float, default=0.001)
    args = p.parse_args()

    df = load_csv(args.csv) if args.csv else fetch_ohlcv(args.exchange, args.symbol, args.timeframe, args.limit)
    result = run_backtest(df, sma_crossover(df, args.fast, args.slow), fee_rate=args.fee)
    print(f"기간: {df.index[0]} ~ {df.index[-1]} ({len(df)}봉)")
    print(result.summary())
    print("\n※ 과거 결과는 미래 수익을 보장하지 않습니다.")


if __name__ == "__main__":
    main()
