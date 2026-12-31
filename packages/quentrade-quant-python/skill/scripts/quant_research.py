"""Modul riset quant multi-aset, stat-arb, carry, dan risk guard. Hanya standard library."""
import math


def hedge_ratio_ols(y, x):
    """Regresi OLS y = alpha + beta * x pada seri historis (tanpa data masa depan)."""
    n = len(y)
    if n != len(x) or n < 3:
        raise ValueError("panjang y dan x harus sama dan >= 3")
    mx = sum(x) / n
    my = sum(y) / n
    var_x = sum((xi - mx) ** 2 for xi in x)
    if var_x <= 1e-18:
        raise ValueError("varians x nol")
    cov = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    beta = cov / var_x
    alpha = my - beta * mx
    resid = [yi - (alpha + beta * xi) for xi, yi in zip(x, y)]
    return {"alpha": alpha, "beta": beta, "residuals": resid}


def rolling_spread_zscore(y, x, window=30):
    """Z-score kausal: estimasi beta & z-score bar t hanya memakai [t-window .. t-1]."""
    n = len(y)
    if n != len(x) or window < 5:
        raise ValueError("window minimal 5 dan panjang seri harus sama")
    out = [None] * n
    for t in range(window, n):
        fit = hedge_ratio_ols(y[t - window : t], x[t - window : t])
        hist = fit["residuals"]
        mean = sum(hist) / window
        var = sum((r - mean) ** 2 for r in hist) / (window - 1)
        sd = math.sqrt(var) if var > 1e-18 else 0.0
        spread_t = y[t] - (fit["alpha"] + fit["beta"] * x[t])
        out[t] = (spread_t - mean) / sd if sd > 0.0 else None
    return out


def half_life_ou(spread):
    """Estimasi half-life Ornstein-Uhlenbeck (bar) dari regresi dS_t = a + lambda * S_{t-1}."""
    if len(spread) < 10:
        return None
    s_lag = spread[:-1]
    ds = [spread[i] - spread[i - 1] for i in range(1, len(spread))]
    fit = hedge_ratio_ols(ds, s_lag)
    lam = fit["beta"]
    if lam >= 0.0:
        return None
    phi = 1.0 + lam
    if phi <= 0.0 or phi >= 1.0:
        return None
    return -math.log(2.0) / math.log(phi)


def funding_carry_apr(rate_per_interval, intervals_per_day=3.0, spot_fee_bps=10.0,
                      perp_fee_bps=5.0, spread_bps=2.0, hold_days=7.0):
    """Hitung carry bersih delta-neutral (Long Spot + Short Perp) setelah biaya bolak-balik."""
    if hold_days <= 0 or intervals_per_day <= 0:
        raise ValueError("hold_days dan intervals_per_day harus > 0")
    rate_bps = rate_per_interval * 10_000.0
    daily_bps = rate_bps * intervals_per_day
    gross_apr = (daily_bps * 365.0) / 10_000.0
    round_trip_cost_bps = 2.0 * spot_fee_bps + 2.0 * perp_fee_bps + spread_bps
    expected_gross_bps = daily_bps * hold_days
    net_bps = expected_gross_bps - round_trip_cost_bps
    net_apr = ((net_bps / hold_days) * 365.0) / 10_000.0
    be_days = (round_trip_cost_bps / daily_bps) if daily_bps > 0 else None
    return {
        "daily_funding_bps": daily_bps,
        "gross_apr": gross_apr,
        "round_trip_cost_bps": round_trip_cost_bps,
        "net_bps_for_hold": net_bps,
        "net_apr": net_apr,
        "break_even_days": be_days,
    }


def basis_annualized(spot_px, futures_px, days_to_expiry):
    """Hitung annualized basis (decimal, 0.12 = 12%) untuk kontrak bertanggal jatuh tempo."""
    if spot_px <= 0 or futures_px <= 0 or days_to_expiry <= 0:
        raise ValueError("harga dan days_to_expiry harus > 0")
    raw_basis = (futures_px - spot_px) / spot_px
    return {"basis_bps": raw_basis * 10_000.0, "annualized_basis": raw_basis * (365.0 / days_to_expiry)}


def volatility_target_weights(vols, target_vol=0.15, max_weight=0.40):
    """Alokasi bobot inverse-volatility (risk parity sederhana) dengan cap per aset."""
    if not vols or target_vol <= 0 or max_weight <= 0:
        raise ValueError("vols tidak boleh kosong; target_vol & max_weight harus > 0")
    inv = []
    for v in vols:
        if v <= 0 or not math.isfinite(v):
            raise ValueError("semua volatilitas harus angka > 0")
        inv.append(1.0 / v)
    inv_sum = sum(inv)
    norm = [x / inv_sum for x in inv]
    # Estimasi volatilitas portofolio konservatif (asumsi korelasi rata-rata = 1 worst-case atau 1/N blend)
    gross_vol = sum(w * v for w, v in zip(norm, vols))
    scale = min(1.0, target_vol / gross_vol) if gross_vol > 0 else 1.0
    weights = [min(max_weight, w * scale) for w in norm]
    return weights


def risk_budget_position(equity, risk_per_trade, stop_dist_frac, cost_frac=0.0, leverage=1):
    """Hitung notional & quote_amount (margin) dari anggaran risiko per trade."""
    if equity <= 0 or risk_per_trade <= 0 or stop_dist_frac <= 0 or leverage < 1:
        raise ValueError("parameter sizing harus positif dan leverage >= 1")
    denom = stop_dist_frac + max(0.0, cost_frac)
    notional = (equity * risk_per_trade) / denom
    quote_amount = notional / leverage
    return {"notional": notional, "quote_amount": quote_amount}


class RiskGuard:
    """Kill switch & batas eksposur runtime untuk bot quant eksternal."""

    def __init__(self, daily_start_equity, max_daily_loss_pct=0.03, max_drawdown_pct=0.12,
                 max_open_positions=3, stale_data_sec=120):
        self.daily_start_equity = float(daily_start_equity)
        self.peak_equity = float(daily_start_equity)
        self.max_daily_loss_pct = float(max_daily_loss_pct)
        self.max_drawdown_pct = float(max_drawdown_pct)
        self.max_open_positions = int(max_open_positions)
        self.stale_data_sec = int(stale_data_sec)

    def check_entry(self, now_ts, last_bar_ts, current_equity, open_positions):
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
        if now_ts - last_bar_ts > self.stale_data_sec:
            return False, "stale_data_kill_switch"
        daily_loss = (self.daily_start_equity - current_equity) / self.daily_start_equity
        if daily_loss >= self.max_daily_loss_pct:
            return False, "max_daily_loss_reached"
        dd = (self.peak_equity - current_equity) / self.peak_equity
        if dd >= self.max_drawdown_pct:
            return False, "max_drawdown_reached"
        if open_positions >= self.max_open_positions:
            return False, "max_open_positions_reached"
        return True, "ok"
