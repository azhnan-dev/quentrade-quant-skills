// Quentrade Signal Bot Strategy — Volatility Squeeze Momentum (Multi-Indicator + Risk Management, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const EMA_BIAS_LEN: i64 = 50;
const BB_LEN: i64 = 20;
const BB_MULT: f64 = 2.0;
const KC_MULT: f64 = 1.5;
const MACD_FAST: i64 = 12;
const MACD_SLOW: i64 = 26;
const MACD_SIG: i64 = 9;
const ATR_LEN: i64 = 14;
const SL_MULT: f64 = 1.8;
const TP_R: f64 = 3.0;

fn on_bar(ctx: &mut StrategyCtx) {
    let ema_bias = ctx.ema(EMA_BIAS_LEN);
    let bb_u = ctx.bb_upper(BB_LEN, BB_MULT);
    let bb_l = ctx.bb_lower(BB_LEN, BB_MULT);
    let kc_u = ctx.keltner_upper(BB_LEN, KC_MULT);
    let kc_l = ctx.keltner_lower(BB_LEN, KC_MULT);
    let hist = ctx.macd_hist(MACD_FAST, MACD_SLOW, MACD_SIG);
    let atr_val = ctx.atr(ATR_LEN);
    let c = ctx.close();

    let sqz_now = bb_u < kc_u && bb_l > kc_l;
    let prev_sqz = ctx.get("prev_sqz", 0.0) > 0.5;
    let prev_hist = ctx.get("prev_hist", hist);
    let mut set_flag_1 = 0.0;
    if sqz_now {
        set_flag_1 = 1.0;
    }
    ctx.set("prev_sqz", set_flag_1);
    ctx.set("prev_hist", hist);

    let warmup = EMA_BIAS_LEN.max(MACD_SLOW + MACD_SIG) + 2;
    if ctx.bar_index() < warmup as f64 {
        return;
    }

    let sqz_fire = prev_sqz && !sqz_now;
    let long_sig = sqz_fire && c > ema_bias && hist > 0.0 && hist > prev_hist;
    let short_sig = sqz_fire && c < ema_bias && hist < 0.0 && hist < prev_hist;

    let sl = ctx.get("sl", 0.0);
    let tp = ctx.get("tp", 0.0);

    let exit_long_hit = ctx.is_long() > 0.0 && (c <= sl || c >= tp || (hist < 0.0 && hist < prev_hist));
    let exit_short_hit = ctx.is_short() > 0.0 && (c >= sl || c <= tp || (hist > 0.0 && hist > prev_hist));

    // Exit menang atas sinyal masuk yang searah dengan posisi.
    if long_sig && !exit_long_hit {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            let risk = (SL_MULT * atr_val).max(c * 0.002);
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
