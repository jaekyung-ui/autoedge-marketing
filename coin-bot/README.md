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
