// Quentrade Signal Bot Strategy — Historical Volatility (HV Expansion Breakout) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 10;
const HV_MA_LEN: i64 = 20;
const ANNUAL: f64 = 365.0;

fn calc_hv(length: i64, annual: f64) -> f64 {
    let mut rets_sum = 0.0;
    let mut rets_sq = 0.0;
    let n = length as f64;
    for k in 0..length {
        let c0 = ctx.close_at(k);
        let c1 = ctx.close_at(k + 1);
        let mut r = 0.0;
        if c0 > 0.0 && c1 > 0.0 {
            r = (c0 / c1).ln();
        }
        rets_sum += r;
        rets_sq += r * r;
    }
    let mean = rets_sum / n;
    let var = (rets_sq / n - mean * mean).max(0.0);
    100.0 * var.sqrt() * annual.sqrt()
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    let hv = calc_hv(LENGTH, ANNUAL);
    let alpha = 2.0 / ((HV_MA_LEN + 1) as f64);
    let mut hv_ma = hv;
    let mut prev_hv = hv;
    let mut prev_hv_ma = hv_ma;
    if ctx.get("has_hv", 0.0) == 0.0 {
        ctx.set("has_hv", 1.0);
    } else {
        prev_hv = ctx.get("prev_hv", hv);
        prev_hv_ma = ctx.get("hv_ma", hv);
        hv_ma = alpha * hv + (1.0 - alpha) * prev_hv_ma;
    }

    ctx.set("prev_hv", hv);
    ctx.set("hv_ma", hv_ma);

    if ctx.bar_index() < (LENGTH + HV_MA_LEN + 1) as f64 {
        return;
    }

    let ma = ctx.sma(LENGTH);
    let prev_ma = ctx.sma_at(LENGTH, 1);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    let bull_now = hv > hv_ma && c > ma;
    let prev_bull = prev_hv > prev_hv_ma && prev_c > prev_ma;
    let bear_now = hv > hv_ma && c < ma;
    let prev_bear = prev_hv > prev_hv_ma && prev_c < prev_ma;

    let long_sig = bull_now && !prev_bull;
    let short_sig = bear_now && !prev_bear;

    if long_sig {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if short_sig {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && c < ma {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > ma {
        ctx.exit_short();
    }
}
