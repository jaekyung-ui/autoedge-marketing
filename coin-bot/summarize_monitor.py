"""data/monitor/gaps.csv 요약: 수수료 차감 후 차익이 얼마나 자주, 얼마나 오래 났는지."""
import csv
import json
from pathlib import Path

from arb.gaps import summarize

ROOT = Path(__file__).resolve().parent


def main():
    cfg = json.loads((ROOT / "arb" / "config.json").read_text())
    path = ROOT / "data" / "monitor" / "gaps.csv"
    if not path.exists():
        print("기록 없음. 먼저 python run_monitor.py 실행")
        return
    rows = list(csv.DictReader(open(path)))
    if not rows:
        print("기록된 시세가 없음 (거래소 접속 실패만 있었는지 run_monitor 출력의 '오류'를 확인)")
        return
    print(f"기록 {len(rows)}행 | {rows[0]['time']} ~ {rows[-1]['time']} | 기준 순차익 ≥ {cfg['min_net_bps']}bps")
    print(f"{'경로':<28}{'표본':>6}{'중앙 총차익':>10}{'중앙 순차익':>10}{'최대 순차익':>10}{'순>0 %':>8}{'≥기준 %':>8}{'최장(초)':>8}{'체결가능$':>10}")
    for s in summarize(rows, cfg["min_net_bps"], cfg["interval_seconds"]):
        if not s["samples"]:
            print(f"{s['pair']:<28}{0:>6}  (모두 시각차 큼으로 제외)")
            continue
        print(f"{s['pair']:<28}{s['samples']:>6}{s['median_gross_bps']:>10.1f}{s['median_net_bps']:>10.1f}{s['max_net_bps']:>10.1f}"
              f"{s['pct_net_positive']:>8.1f}{s['pct_net_ge_min']:>8.1f}{s['longest_run_s']:>8.0f}{s['median_notional_usd_when_hit']:>10.0f}")
    print("\n주의: 최우선 호가 1단계·REST 폴링 기준. 실제로는 더 빠른 참여자가 먼저 가져가고,"
          " 양쪽에 미리 자금이 있어야 하며, 김프 경로는 이체 시간·출금 수수료·한도·규제가 추가된다.")


if __name__ == "__main__":
    main()
