// Quentrade Signal Bot Strategy — EMA ADX Volume Regime (Multi-Indicator + Risk Management, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const FAST_LEN: i64 = 21;
const SLOW_LEN: i64 = 55;
const ADX_LEN: i64 = 14;
const ADX_MIN: f64 = 22.0;
const VOL_LEN: i64 = 20;
const VOL_MULT: f64 = 1.1;
const ATR_LEN: i64 = 14;
const SL_MULT: f64 = 1.5;
const TP_R: f64 = 2.5;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (SLOW_LEN + 2) as f64 {
        return;
    }

    let fast_ema = ctx.ema(FAST_LEN);
    let prev_fast = ctx.ema_at(FAST_LEN, 1);
    let slow_ema = ctx.ema(SLOW_LEN);
    let prev_slow = ctx.ema_at(SLOW_LEN, 1);
    let adx_val = ctx.adx(ADX_LEN);
    let vol_ma = ctx.volume_sma(VOL_LEN);
    let atr_val = ctx.atr(ATR_LEN);
    let c = ctx.close();

    let vol_ok = ctx.volume() > vol_ma * VOL_MULT;
    let bull_x = ctx.crossover(fast_ema, slow_ema, prev_fast, prev_slow);
    let bear_x = ctx.crossunder(fast_ema, slow_ema, prev_fast, prev_slow);
    let long_sig = bull_x && adx_val >= ADX_MIN && vol_ok;
    let short_sig = bear_x && adx_val >= ADX_MIN && vol_ok;

    let entry_px = ctx.get("entry_px", 0.0);
    let risk_amt = ctx.get("risk_amt", 0.0);
    let mut sl = ctx.get("sl", 0.0);
    let tp = ctx.get("tp", 0.0);

    let exit_long_hit = ctx.is_long() > 0.0 && (c <= sl || c >= tp || fast_ema < slow_ema);
    let exit_short_hit = ctx.is_short() > 0.0 && (c >= sl || c <= tp || fast_ema > slow_ema);

    // Exit di atas memakai stop dari bar sebelumnya; geseran stop bar ini baru berlaku di bar berikutnya.
    if ctx.is_long() > 0.0 && entry_px > 0.0 && ctx.high() >= entry_px + risk_amt {
        if entry_px > sl {
            sl = entry_px;
            ctx.set("sl", sl);
        }
    } else if ctx.is_short() > 0.0 && entry_px > 0.0 && ctx.low() <= entry_px - risk_amt {
        if entry_px < sl {
            sl = entry_px;
            ctx.set("sl", sl);
        }
    }

    // Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig && !exit_long_hit {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            let risk = (SL_MULT * atr_val).max(c * 0.002);
            ctx.set("entry_px", c);
            ctx.set("risk_amt", risk);
            ctx.set("sl", c - risk);
            ctx.set("tp", c + TP_R * risk);
            ctx.enter_long();
        }
    } else if short_sig && !exit_short_hit {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            let risk = (SL_MULT * atr_val).max(c * 0.002);
            ctx.set("entry_px", c);
            ctx.set("risk_amt", risk);
            ctx.set("sl", c + risk);
            ctx.set("tp", c - TP_R * risk);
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
