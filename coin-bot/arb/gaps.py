"""가격 차이 계산 (순수 함수).

- cross: A에서 최우선 매도호가(ask)로 사고 B에서 최우선 매수호가(bid)로 판다고 가정.
  gross_bps = (bidB - askA) / askA * 1e4,  net_bps = gross - 테이커 수수료(A) - 테이커 수수료(B)
  체결 가능 수량 = min(askA 수량, bidB 수량) — 최우선 호가 1단계만 계산.
- kimchi: 업비트 BTC(KRW) 가격을 업비트 USDT(KRW) 환율로 달러 환산해 해외 가격과 비교.
  이체 시간·출금 수수료·한도·외환 규제는 반영하지 않는다(감시용 지표).
"""


def cross_gaps(quotes, fees):
    rows = []
    venues = sorted(quotes)
    for a in venues:
        for b in venues:
            if a == b:
                continue
            qa, qb = quotes[a], quotes[b]
            gross = (qb["bid"] - qa["ask"]) / qa["ask"] * 1e4
            net = gross - fees[a] - fees[b]
            qty = min(qa["ask_qty"], qb["bid_qty"])
            rows.append({"pair": f"buy_{a}->sell_{b}", "buy_px": qa["ask"], "sell_px": qb["bid"],
                         "gross_bps": gross, "net_bps": net, "qty_btc": qty, "notional_usd": qty * qa["ask"]})
    return rows


def kimchi_gaps(upbit, global_venue, gq, fees):
    """두 방향 모두 계산. usd 환산은 업비트 USDT/KRW 호가 사용(보수적으로 불리한 쪽)."""
    btc, usdt = upbit["KRW-BTC"], upbit["KRW-USDT"]
    mid_prem = ((btc["bid"] + btc["ask"]) / 2) / (((usdt["bid"] + usdt["ask"]) / 2) * ((gq["bid"] + gq["ask"]) / 2)) - 1
    # 해외에서 BTC 매수 → 업비트에서 BTC 매도(KRW) → 업비트에서 USDT 매수(ask)로 되돌림
    out_usd = btc["bid"] / usdt["ask"]
    g1 = (out_usd - gq["ask"]) / gq["ask"] * 1e4
    n1 = g1 - fees[global_venue] - fees["upbit"] * 2
    # 업비트에서 USDT 매도(bid)로 KRW 확보 → 업비트 BTC 매수 → 해외에서 BTC 매도
    in_usd = btc["ask"] / usdt["bid"]
    g2 = (gq["bid"] - in_usd) / in_usd * 1e4
    n2 = g2 - fees[global_venue] - fees["upbit"] * 2
    return [
        {"pair": f"buy_{global_venue}->sell_upbit", "buy_px": gq["ask"], "sell_px": out_usd, "gross_bps": g1, "net_bps": n1,
         "qty_btc": min(gq["ask_qty"], btc["bid_qty"]), "notional_usd": min(gq["ask_qty"], btc["bid_qty"]) * gq["ask"], "premium_pct": mid_prem * 100},
        {"pair": f"buy_upbit->sell_{global_venue}", "buy_px": in_usd, "sell_px": gq["bid"], "gross_bps": g2, "net_bps": n2,
         "qty_btc": min(btc["ask_qty"], gq["bid_qty"]), "notional_usd": min(btc["ask_qty"], gq["bid_qty"]) * in_usd, "premium_pct": mid_prem * 100},
    ]


def summarize(rows, min_net_bps, interval_s):
    """rows: 같은 pair의 시간순 기록들 → 통계."""
    from statistics import median
    by = {}
    for r in rows:
        by.setdefault(r["pair"], []).append(r)
    out = []
    for pair, rs in sorted(by.items()):
        valid = [r for r in rs if r.get("skewed") in (False, "False", "0", 0)]
        nets = [float(r["net_bps"]) for r in valid]
        if not nets:
            out.append({"pair": pair, "samples": 0, "skipped_skewed": len(rs)})
            continue
        pos = [n for n in nets if n > 0]
        hit = [n for n in nets if n >= min_net_bps]
        longest = cur = 0
        for n in nets:
            cur = cur + 1 if n >= min_net_bps else 0
            longest = max(longest, cur)
        out.append({
            "pair": pair, "samples": len(nets), "skipped_skewed": len(rs) - len(valid),
            "median_gross_bps": median(float(r["gross_bps"]) for r in valid),
            "median_net_bps": median(nets), "max_net_bps": max(nets),
            "pct_net_positive": len(pos) / len(nets) * 100, "pct_net_ge_min": len(hit) / len(nets) * 100,
            "longest_run_s": longest * interval_s,
            "median_notional_usd_when_hit": median(float(r["notional_usd"]) for r in valid if float(r["net_bps"]) >= min_net_bps) if hit else 0,
        })
    return out
