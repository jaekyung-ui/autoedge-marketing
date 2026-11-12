"""시세 데이터 로드. 공개 API만 사용하며 API 키를 요구하지 않는다."""
import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    """timestamp,open,high,low,close,volume 컬럼의 CSV."""
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df.set_index("timestamp").sort_index()


def fetch_ohlcv(exchange_id: str, symbol: str, timeframe: str = "1h", limit: int = 1000) -> pd.DataFrame:
    import ccxt  # 필요할 때만 import

    exchange = getattr(ccxt, exchange_id)({"enableRateLimit": True})
    rows = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    return df.set_index("timestamp")
