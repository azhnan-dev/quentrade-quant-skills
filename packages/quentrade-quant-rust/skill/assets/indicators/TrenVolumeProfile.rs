// Quentrade Signal Bot Strategy — Trend Volume Profile (Rolling VWAP & Signal, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const VWAP_LEN: i64 = 33;
const SIGNAL_LEN: i64 = 21;

fn rolling_vwap(shift: i64, vwap_len: i64) -> f64 {
    let mut vol_sum = 0.0;
    let mut pv_sum = 0.0;
    for i in 0..vwap_len {
        let idx = i + shift;
        let hlc3 = (ctx.high_at(idx) + ctx.low_at(idx) + ctx.close_at(idx)) / 3.0;
        let vol = ctx.volume_at(idx);
        vol_sum += vol;
        pv_sum += hlc3 * vol;
    }
    if vol_sum <= 1e-12 {
        return ctx.close_at(shift);
    }
    pv_sum / vol_sum
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (VWAP_LEN + SIGNAL_LEN) as f64 {
        return;
    }

    let vwap_now = rolling_vwap(0, VWAP_LEN);
    let vwap_prev = rolling_vwap(1, VWAP_LEN);
    let sig_now = ctx.ema(SIGNAL_LEN);
    let sig_prev = ctx.prev_ema(SIGNAL_LEN);

    if vwap_prev <= sig_prev && vwap_now > sig_now && ctx.close() > vwap_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if vwap_prev >= sig_prev && vwap_now < sig_now && ctx.close() < vwap_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
