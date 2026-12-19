"""거래소 공개 시세(최우선 호가) 조회. 키 없이 공개 엔드포인트만 사용한다.

파싱 함수(parse_*)는 네트워크 없이 테스트할 수 있도록 분리했다.
반환 형식: {"bid": float, "ask": float, "bid_qty": float, "ask_qty": float}
"""
import json
import time
import urllib.request

UA = {"User-Agent": "coin-bot-arb-monitor/1.0"}

ENDPOINTS = {
    "binance": "https://api.binance.com/api/v3/ticker/bookTicker?symbol=BTCUSDT",
    "okx": "https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT",
    "bybit": "https://api.bybit.com/v5/market/tickers?category=spot&symbol=BTCUSDT",
    "upbit": "https://api.upbit.com/v1/orderbook?markets=KRW-BTC,KRW-USDT",
}


def _quote(bid, ask, bid_qty, ask_qty):
    q = {"bid": float(bid), "ask": float(ask), "bid_qty": float(bid_qty), "ask_qty": float(ask_qty)}
    if not (q["bid"] > 0 and q["ask"] > 0 and q["ask"] >= q["bid"]):
        raise ValueError(f"bad book {q}")
    return q


def parse_binance(body):
    return _quote(body["bidPrice"], body["askPrice"], body["bidQty"], body["askQty"])


def parse_okx(body):
    d = body["data"][0]
    return _quote(d["bidPx"], d["askPx"], d["bidSz"], d["askSz"])


def parse_bybit(body):
    d = body["result"]["list"][0]
    return _quote(d["bid1Price"], d["ask1Price"], d["bid1Size"], d["ask1Size"])


def parse_upbit(body):
    """KRW-BTC, KRW-USDT 두 호가를 {"KRW-BTC": quote, "KRW-USDT": quote} 로."""
    out = {}
    for book in body:
        u = book["orderbook_units"][0]
        out[book["market"]] = _quote(u["bid_price"], u["ask_price"], u["bid_size"], u["ask_size"])
    if set(out) != {"KRW-BTC", "KRW-USDT"}:
        raise ValueError("upbit markets missing")
    return out


PARSERS = {"binance": parse_binance, "okx": parse_okx, "bybit": parse_bybit, "upbit": parse_upbit}


def fetch(venue, timeout=5):
    """(결과 또는 None, 오류 문자열, 응답 받은 시각 ms, 지연 ms)"""
    start = time.time()
    try:
        req = urllib.request.Request(ENDPOINTS[venue], headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read().decode())
        q = PARSERS[venue](body)
        err = None
    except Exception as e:  # 네트워크/형식 오류는 기록만 하고 계속
        q, err = None, f"{type(e).__name__}: {str(e)[:120]}"
    end = time.time()
    return q, err, int(end * 1000), int((end - start) * 1000)
