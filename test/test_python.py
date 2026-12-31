import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[1] / "packages"
sys.path.insert(0, str(root / "quentrade-quant-python/skill/scripts"))
sys.path.insert(0, str(root / "quentrade-quant-backtesting/skill/scripts"))
sys.dont_write_bytecode = True

import engine
import validate
from derivatives_feed import normalize_pair, parse_binance_funding, parse_bybit_funding, parse_orderbook_l2
from orderflow import book_imbalance, microprice, ofi_step, volume_delta, zscore
from quant_research import (
    RiskGuard,
    basis_annualized,
    funding_carry_apr,
    half_life_ou,
    hedge_ratio_ols,
    risk_budget_position,
    rolling_spread_zscore,
    volatility_target_weights,
)
from quentrade_client import QuentradeClient, build_payload


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


assert volume_delta([(2, True), (1, False)]) == {"delta": 1, "total": 3, "ratio": 1 / 3}
assert book_imbalance([(99, 3)], [(101, 1)]) == 0.5
assert microprice([(99, 3)], [(101, 1)]) == 100.5
assert ofi_step((99, 1, 101, 1), (99, 3, 101, 1)) == 2
assert zscore([1, 2, 3], 4) == 2.0

p = build_payload("entry_long", "BTC/USDT", "futures", 10, leverage=3)
assert p["quote_amount"] == 10 and "price" not in p and "secret" not in p
assert "quote_amount" not in build_payload("exit_long", "BTC/USDT", "spot")
assert raises(lambda: build_payload("entry_short", "BTC/USDT", "spot", 10))
assert raises(lambda: build_payload("entry_long", "BTC/USDT", "spot", 0))
assert raises(lambda: build_payload("entry_long", "BTC/USDT", "spot", float("nan")))
assert raises(lambda: build_payload("entry_long", "BTC/USDT", "spot", 10, "limit"))
c = QuentradeClient(live=False)
assert c.send("a", p)["status"] == "dry_run"
assert c.send("a", p)["status"] == "duplicate_skipped"

bar = lambda o, h, l, cl: {"open": o, "high": h, "low": l, "close": cl}
once = lambda b: {"side": 1, "stop": 0.01, "target": 0.02} if len(b) == 1 else None
both = engine.run([bar(100, 100, 100, 100), bar(100, 103, 98, 100)], once, 0, 0)
assert both[0]["why"] == "stop" and abs(both[0]["ret"] + 0.01) < 1e-12
gap = engine.run([bar(100, 100, 100, 100), bar(100, 101, 99.5, 100), bar(95, 96, 94, 95)], once, 0, 0)
assert abs(gap[0]["ret"] + 0.05) < 1e-12
assert all(set(a).isdisjoint(b) and b.start == a.stop + 2 for a, b in engine.walk_forward(100, 40, 20, 2))

rets = [0.012, -0.008, 0.01, -0.009, 0.011, -0.007] * 30
one, many = validate.report(rets, 1), validate.report(rets, 500)
assert many["deflated_sharpe"] < one["deflated_sharpe"]
assert one["sortino_per_trade"] is not None and one["calmar_ratio"] is not None
assert 0.0 <= one["quarter_kelly"] <= 1.0
assert validate.report(rets, 1, extra_cost_bps=50)["expectancy"] < 0
assert abs(validate.max_drawdown([0.1, -0.5, 0.1]) - 0.5) < 1e-12

# quant_research tests
ols = hedge_ratio_ols([2, 4, 6, 8], [1, 2, 3, 4])
assert abs(ols["beta"] - 2.0) < 1e-12 and abs(ols["alpha"]) < 1e-12
zs = rolling_spread_zscore([10 + (i % 3) * 0.2 + 2 * i for i in range(40)], [i for i in range(40)], window=10)
assert zs[:10] == [None] * 10 and zs[-1] is not None
import math
ou_spread = [0.0]
for k in range(1, 60):
    ou_spread.append(0.85 * ou_spread[-1] + math.sin(k * 1.3))
hl = half_life_ou(ou_spread)
assert hl is not None and hl > 0
carry = funding_carry_apr(0.0003, intervals_per_day=3.0, spot_fee_bps=10.0, perp_fee_bps=5.0, spread_bps=2.0, hold_days=10.0)
assert carry["net_bps_for_hold"] > 0 and carry["break_even_days"] < 10.0
basis = basis_annualized(100.0, 102.0, 73.0)
assert abs(basis["annualized_basis"] - 0.10) < 1e-12
w = volatility_target_weights([0.20, 0.40], target_vol=0.15, max_weight=0.70)
assert len(w) == 2 and w[0] > w[1] and sum(w) <= 1.0 + 1e-12
sz = risk_budget_position(10000.0, 0.01, 0.02, cost_frac=0.001, leverage=5)
assert abs(sz["notional"] - 100.0 / 0.021) < 1e-9 and abs(sz["quote_amount"] - sz["notional"] / 5.0) < 1e-9
rg = RiskGuard(10000.0, max_daily_loss_pct=0.03, max_drawdown_pct=0.10, max_open_positions=2, stale_data_sec=60)
assert rg.check_entry(1000, 990, 10000.0, 1) == (True, "ok")
assert rg.check_entry(1000, 900, 10000.0, 1) == (False, "stale_data_kill_switch")
assert rg.check_entry(1000, 990, 9650.0, 1) == (False, "max_daily_loss_reached")

# derivatives_feed tests
assert normalize_pair("BTC/USDT", "okx") == "BTC-USDT-SWAP"
assert parse_binance_funding([{"symbol": "BTCUSDT", "fundingTime": 1700000000000, "fundingRate": "0.0001"}])[0]["funding_rate"] == 0.0001
assert parse_bybit_funding({"result": {"list": [{"symbol": "ETHUSDT", "fundingRateTimestamp": "1700000000000", "fundingRate": "-0.0002"}]}})[0]["symbol"] == "ETHUSDT"
b, a = parse_orderbook_l2({"bids": [["99", "2"], ["100", "1"]], "asks": [["102", "3"], ["101", "4"]]})
assert b[0] == (100.0, 1.0) and a[0] == (101.0, 4.0)
print("python ok")
