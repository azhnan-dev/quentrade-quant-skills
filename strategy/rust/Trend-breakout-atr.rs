// Quentrade Signal Bot Strategy — Trend Breakout ATR (Multi-Indicator + Risk Management, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const ADX_LEN: i64 = 14;
const ADX_MIN: f64 = 20.0;
const DONCH_LEN: i64 = 20;
const CMF_LEN: i64 = 20;
const CMF_THRESH: f64 = 0.05;
const ATR_LEN: i64 = 14;
const TRAIL_MULT: f64 = 2.0;
const TP_R: f64 = 3.5;

fn cmf(length: i64) -> f64 {
    let mut ad_sum = 0.0;
    let mut vol_sum = 0.0;
    for k in 0..length {
        let h = ctx.high_at(k);
        let l = ctx.low_at(k);
        let c = ctx.close_at(k);
        let v = ctx.volume_at(k);
        if h != l {
            ad_sum += ((2.0 * c - l - h) / (h - l)) * v;
        }
        vol_sum += v;
    }
    if vol_sum == 0.0 {
        return 0.0;
    }
    ad_sum / vol_sum
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (DONCH_LEN + ADX_LEN + 2) as f64 {
        return;
    }

    let adx_val = ctx.adx(ADX_LEN);
    let pdi = ctx.plus_di(ADX_LEN);
    let mdi = ctx.minus_di(ADX_LEN);
    let donch_hi = ctx.highest_at(DONCH_LEN, 1);
    let donch_lo = ctx.lowest_at(DONCH_LEN, 1);
    let cmf_val = cmf(CMF_LEN);
    let atr_val = ctx.atr(ATR_LEN);
    let c = ctx.close();

    let long_sig = adx_val >= ADX_MIN && pdi > mdi && c > donch_hi && cmf_val > CMF_THRESH;
    let short_sig = adx_val >= ADX_MIN && mdi > pdi && c < donch_lo && cmf_val < -CMF_THRESH;

    let l_trail = ctx.get("l_trail", 0.0);
    let l_tp = ctx.get("l_tp", 1e18);
    let s_trail = ctx.get("s_trail", 1e18);
    let s_tp = ctx.get("s_tp", 0.0);

    let exit_long_hit = ctx.is_long() > 0.0 && (c <= l_trail || c >= l_tp);
    let exit_short_hit = ctx.is_short() > 0.0 && (c >= s_trail || c <= s_tp);

    // Exit di atas memakai stop dari bar sebelumnya; geseran stop bar ini baru berlaku di bar berikutnya.
    if ctx.is_long() > 0.0 {
        let cur_trail = ctx.get("l_trail", 0.0);
        let cand = ctx.high() - TRAIL_MULT * atr_val;
        if cand > cur_trail {
            ctx.set("l_trail", cand);
        }
    } else if ctx.is_short() > 0.0 {
        let cur_trail = ctx.get("s_trail", 1e18);
        let cand = ctx.low() + TRAIL_MULT * atr_val;
        if cand < cur_trail {
            ctx.set("s_trail", cand);
        }
    }

    // Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig && !exit_long_hit {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            let risk = (TRAIL_MULT * atr_val).max(c * 0.002);
            ctx.set("l_trail", c - risk);
            ctx.set("l_tp", c + TP_R * risk);
            ctx.enter_long();
        }
    } else if short_sig && !exit_short_hit {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            let risk = (TRAIL_MULT * atr_val).max(c * 0.002);
            ctx.set("s_trail", c + risk);
            ctx.set("s_tp", c - TP_R * risk);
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
