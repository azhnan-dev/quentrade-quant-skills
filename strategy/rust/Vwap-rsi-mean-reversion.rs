// Quentrade Signal Bot Strategy — VWAP RSI Mean Reversion (Multi-Indicator + Risk Management, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const CHOP_LEN: i64 = 14;
const CHOP_MIN: f64 = 45.0;
const VWAP_LEN: i64 = 24;
const BAND_MULT: f64 = 1.5;
const RSI_LEN: i64 = 14;
const RSI_OS: f64 = 35.0;
const RSI_OB: f64 = 65.0;
const ATR_LEN: i64 = 14;
const SL_MULT: f64 = 2.0;
const MAX_BARS: f64 = 12.0;

fn chop(length: i64) -> f64 {
    let mut tr_sum = 0.0;
    let mut hi = ctx.high();
    let mut lo = ctx.low();
    for k in 0..length {
        let hk = ctx.high_at(k);
        let lk = ctx.low_at(k);
        let pc = ctx.close_at(k + 1);
        let tr_k = (hk - lk).max((hk - pc).abs()).max((lk - pc).abs());
        tr_sum += tr_k;
        if hk > hi {
            hi = hk;
        }
        if lk < lo {
            lo = lk;
        }
    }
    let span = hi - lo;
    if span <= 0.0 || tr_sum <= 0.0 || length <= 1 {
        return 50.0;
    }
    100.0 * (tr_sum / span).ln() / (length as f64).ln()
}

fn on_bar(ctx: &mut StrategyCtx) {
    let warmup = VWAP_LEN.max(CHOP_LEN) + 2;
    if ctx.bar_index() < warmup as f64 {
        return;
    }

    let chop_val = chop(CHOP_LEN);
    let vw = ctx.vwap(VWAP_LEN);
    let sd = ctx.stdev(VWAP_LEN);
    let upper_b = vw + BAND_MULT * sd;
    let lower_b = vw - BAND_MULT * sd;
    let r = ctx.rsi(RSI_LEN);
    let pr = ctx.prev_rsi(RSI_LEN);
    let atr_val = ctx.atr(ATR_LEN);
    let c = ctx.close();

    let long_sig = chop_val > CHOP_MIN && ctx.low().min(ctx.low_at(1)) <= lower_b && pr < RSI_OS && r >= RSI_OS;
    let short_sig = chop_val > CHOP_MIN && ctx.high().max(ctx.high_at(1)) >= upper_b && pr > RSI_OB && r <= RSI_OB;

    let sl = ctx.get("sl", 0.0);
    let held = ctx.bars_in_trade();
    let exit_long_hit = ctx.is_long() > 0.0 && (c >= vw || c <= sl || held >= MAX_BARS);
    let exit_short_hit = ctx.is_short() > 0.0 && (c <= vw || c >= sl || held >= MAX_BARS);

    // Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig && !exit_long_hit {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            let risk = (SL_MULT * atr_val).max(c * 0.002);
            ctx.set("sl", c - risk);
            ctx.enter_long();
        }
    } else if short_sig && !exit_short_hit {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            let risk = (SL_MULT * atr_val).max(c * 0.002);
            ctx.set("sl", c + risk);
            ctx.enter_short();
        }
    } else {
        if exit_long_hit {
            ctx.exit_long();
        }
        if exit_short_hit {
            ctx.exit_short();
        }
    }
}
