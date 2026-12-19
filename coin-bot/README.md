# coin-bot

개인용 코인 거래봇 프로젝트입니다. AutoEdge 마케팅 사이트와는 **별개**이며, 사이트 배포에서도 제외됩니다(`/.vercelignore`).

## 현재 단계: 1단계 — 백테스트만

- 실제 주문 코드 **없음**. API 키도 필요 없습니다(공개 시세만 사용).
- 현물·롱 전용, 레버리지/공매도 없음.
- 신호는 봉 종가에 계산하고 **다음 봉 시가**에 체결합니다(미래 데이터 참조 방지).
- 수수료(기본 0.1%)와 슬리피지(0.05%)를 반영합니다.

## 사용법

```bash
cd coin-bot
pip install -r requirements.txt
python run_backtest.py --exchange upbit --symbol BTC/KRW --timeframe 1h
python run_backtest.py --csv data/btc.csv     # timestamp,open,high,low,close,volume
python -m pytest -q tests
```

## 구조

| 파일 | 역할 |
|---|---|
| `bot/data.py` | CSV 로드 / ccxt 공개 시세 조회 |
| `bot/strategy.py` | 매매 신호 (현재: 이동평균 교차 예시) |
| `bot/backtest.py` | 백테스터 + 수익률·MDD·단순보유 비교 |
| `run_backtest.py` | 실행 스크립트 |

## 다음 단계 (아직 미구현)

1. 페이퍼 트레이딩(실시간 시세, 가상 체결)
2. 소액 실거래 — 출금 권한 OFF API 키, IP 화이트리스트, 1회/1일 손실 한도, 긴급 정지
3. API 키는 `.env`로만 관리하고 절대 커밋하지 않습니다

> 과거 성과는 미래 수익을 보장하지 않습니다. 예시 전략은 검증된 수익 전략이 아닙니다.

## 가격 차이 감시 (`arb/`) — 주문 없음, API 키 없음

"거래소 간 가격 차이로 차익거래가 된다"는 주장이 실제로 성립하는지 **데이터로 확인**하는 도구입니다.

- 바이낸스 · OKX · 바이비트 BTC/USDT 최우선 호가를 동시에 조회 → 한쪽에서 사고 다른 쪽에서 팔 때의 차익
- 업비트 KRW-BTC ÷ KRW-USDT 로 김치 프리미엄과 양방향 차익
- **수수료(테이커) 차감 후 순차익**, 최우선 호가 수량 기준 체결 가능 금액, 조회 시각 차이가 큰 표본은 집계 제외

```bash
python run_monitor.py --minutes 180    # 3시간 감시 → data/monitor/gaps.csv
python summarize_monitor.py            # 경로별: 순차익 중앙값·최대값, 기준 이상 비율, 최장 지속 시간
python -m pytest -q tests
```

설정: `arb/config.json` (간격, 기준 순차익 bps, 거래소별 수수료 가정치 — 본인 등급에 맞게 수정)

한계 (결과 해석 시 반드시 고려):
- REST로 몇 초마다 조회하므로, 밀리초 단위로 움직이는 전문 업체보다 늦다. 여기서 보이는 기회도 실제로는 이미 사라졌을 수 있다.
- 실제 차익거래는 양쪽 거래소에 자금을 미리 나눠 둬야 하고, 거래소 간 이체 비용·시간이 든다.
- 김프 경로는 출금 한도, 트래블룰, 외환 규제가 걸린다. 이 도구는 **지표 측정용**이다.
