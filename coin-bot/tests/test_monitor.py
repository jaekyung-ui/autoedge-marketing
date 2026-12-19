import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arb.gaps import cross_gaps, kimchi_gaps, summarize  # noqa: E402
from arb.venues import parse_binance, parse_bybit, parse_okx, parse_upbit  # noqa: E402

FEES = {"binance": 10, "okx": 10, "bybit": 10, "upbit": 5}


def q(bid, ask, qty=1.0):
    return {"bid": bid, "ask": ask, "bid_qty": qty, "ask_qty": qty}


def test_parsers_read_public_formats():
    assert parse_binance({"bidPrice": "100", "askPrice": "101", "bidQty": "1", "askQty": "2"})["ask_qty"] == 2
    assert parse_okx({"data": [{"bidPx": "100", "askPx": "101", "bidSz": "1", "askSz": "2"}]})["bid"] == 100
    assert parse_bybit({"result": {"list": [{"bid1Price": "100", "ask1Price": "101", "bid1Size": "1", "ask1Size": "2"}]}})["ask"] == 101
    up = parse_upbit([
        {"market": "KRW-BTC", "orderbook_units": [{"bid_price": 1.0e8, "ask_price": 1.001e8, "bid_size": 0.5, "ask_size": 0.4}]},
        {"market": "KRW-USDT", "orderbook_units": [{"bid_price": 1400, "ask_price": 1401, "bid_size": 1e4, "ask_size": 1e4}]},
    ])
    assert up["KRW-BTC"]["bid_qty"] == 0.5


def test_parser_rejects_crossed_or_zero_book():
    with pytest.raises(ValueError):
        parse_binance({"bidPrice": "102", "askPrice": "101", "bidQty": "1", "askQty": "1"})
    with pytest.raises(ValueError):
        parse_binance({"bidPrice": "0", "askPrice": "101", "bidQty": "1", "askQty": "1"})


def test_cross_gap_subtracts_both_taker_fees():
    rows = {r["pair"]: r for r in cross_gaps({"binance": q(99.9, 100.0), "okx": q(100.3, 100.4, 0.2)}, FEES)}
    r = rows["buy_binance->sell_okx"]
    assert r["gross_bps"] == pytest.approx(30.0)          # 100 → 100.3
    assert r["net_bps"] == pytest.approx(10.0)            # 30 - 10 - 10
    assert r["qty_btc"] == 0.2                            # 작은 쪽 호가 수량
    assert rows["buy_okx->sell_binance"]["net_bps"] < 0


def test_normal_market_has_no_net_profit():
    # 스프레드만 있고 가격이 같으면 수수료 때문에 항상 손실
    rows = cross_gaps({"binance": q(99.99, 100.01), "okx": q(99.99, 100.01), "bybit": q(99.99, 100.01)}, FEES)
    assert all(r["net_bps"] < 0 for r in rows)


def test_kimchi_premium_and_directions():
    up = {"KRW-BTC": q(1.414e8, 1.4141e8), "KRW-USDT": q(1400, 1400)}
    rows = {r["pair"]: r for r in kimchi_gaps(up, "binance", q(100000, 100000), FEES)}
    assert rows["buy_binance->sell_upbit"]["premium_pct"] == pytest.approx(1.0036, abs=1e-3)
    assert rows["buy_binance->sell_upbit"]["gross_bps"] == pytest.approx(100.0)
    assert rows["buy_binance->sell_upbit"]["net_bps"] == pytest.approx(80.0)   # 100 - 10 - 5 - 5
    assert rows["buy_upbit->sell_binance"]["net_bps"] < 0


def test_summary_excludes_skewed_samples_and_counts_runs():
    rows = [{"pair": "p", "net_bps": n, "gross_bps": n + 20, "notional_usd": 1000, "skewed": s}
            for n, s in [(-5, False), (6, False), (7, False), (99, True), (1, False), (8, False)]]
    s = summarize(rows, 5, 5)[0]
    assert s["samples"] == 5 and s["skipped_skewed"] == 1
    assert s["max_net_bps"] == 8
    assert s["pct_net_ge_min"] == pytest.approx(60.0)
    assert s["longest_run_s"] == 10
