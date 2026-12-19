"""거래소 간 BTC 가격 차이 감시 (주문 없음, API 키 없음).

사용 예:
  python run_monitor.py                 # Ctrl+C 로 종료
  python run_monitor.py --minutes 180   # 3시간
기록: data/monitor/gaps.csv  → 요약: python summarize_monitor.py
"""
import argparse
import csv
import json
import os
import signal
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from arb.gaps import cross_gaps, kimchi_gaps
from arb.venues import fetch

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "monitor"
COLS = ["time", "pair", "buy_px", "sell_px", "gross_bps", "net_bps", "qty_btc", "notional_usd", "premium_pct", "skewed", "fetch_skew_ms"]


def load_config():
    with open(ROOT / "arb" / "config.json") as f:
        return json.load(f)


def poll(cfg, pool):
    venues = list(cfg["usdt_venues"]) + (["upbit"] if cfg.get("kimchi") else [])
    results = dict(zip(venues, pool.map(fetch, venues)))
    errors = {v: r[1] for v, r in results.items() if r[1]}
    ok = {v: r for v, r in results.items() if r[0] is not None}
    times = [r[2] for r in ok.values()]
    skew = (max(times) - min(times)) if times else 0
    skewed = skew > cfg["max_fetch_skew_ms"]
    quotes = {v: r[0] for v, r in ok.items() if v != "upbit"}
    rows = cross_gaps(quotes, cfg["taker_fee_bps"]) if len(quotes) >= 2 else []
    # 김프 기준 해외 거래소: 설정 순서대로 처음 응답한 곳 (기본 binance → okx → bybit)
    ref = next((v for v in cfg["usdt_venues"] if v in quotes), None)
    if "upbit" in ok and ref:
        rows += kimchi_gaps(ok["upbit"][0], ref, quotes[ref], cfg["taker_fee_bps"])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for r in rows:
        r.update(time=now, skewed=skewed, fetch_skew_ms=skew)
    return rows, errors, skew


def main():
    ap = argparse.ArgumentParser(description="BTC 가격 차이 감시 (주문 없음)")
    ap.add_argument("--minutes", type=float, default=0, help="0이면 무기한")
    ap.add_argument("--interval", type=float)
    args = ap.parse_args()
    cfg = load_config()
    interval = args.interval or cfg["interval_seconds"]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "gaps.csv"
    new = not path.exists()
    stop = {"flag": False}
    signal.signal(signal.SIGINT, lambda *_: stop.update(flag=True))
    end = time.time() + args.minutes * 60 if args.minutes else None
    print(f"감시 시작 — 주문 기능 없음. 간격 {interval}s, 기준 순차익 ≥ {cfg['min_net_bps']}bps. 기록: {path.relative_to(ROOT)}")
    with open(path, "a", newline="") as f, ThreadPoolExecutor(max_workers=4) as pool:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="ignore")
        if new:
            w.writeheader()
        while not stop["flag"] and (end is None or time.time() < end):
            t0 = time.time()
            rows, errors, skew = poll(cfg, pool)
            for r in rows:
                w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
            f.flush()
            best = max(rows, key=lambda r: r["net_bps"], default=None)
            line = f"{datetime.now().strftime('%H:%M:%S')} "
            if best:
                prem = next((r["premium_pct"] for r in rows if "premium_pct" in r), None)
                line += f"최대 순차익 {best['net_bps']:+.1f}bps ({best['pair']})"
                line += f" | 김프 {prem:+.2f}%" if prem is not None else ""
                line += " | 시각차 큼(집계 제외)" if skew > cfg["max_fetch_skew_ms"] else ""
            if errors:
                line += " | 오류: " + ", ".join(f"{v}" for v in errors)
            print(line, flush=True)
            time.sleep(max(0, interval - (time.time() - t0)))
    print("종료. 요약: python summarize_monitor.py")


if __name__ == "__main__":
    main()
