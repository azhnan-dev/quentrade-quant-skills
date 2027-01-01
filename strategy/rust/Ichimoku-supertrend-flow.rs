// Quentrade Signal Bot Strategy — Ichimoku Supertrend Flow (Multi-Indicator + Risk Management, Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const TENKAN_LEN: i64 = 9;
const KIJUN_LEN: i64 = 26;
const SENKOU_LEN: i64 = 52;
const KUMO_OFFSET: i64 = 26;
const ST_PERIOD: i64 = 10;
const ST_MULT: f64 = 3.0;
const MFI_LEN: i64 = 14;
const MFI_BULL: f64 = 52.0;
const MFI_BEAR: f64 = 48.0;
const ATR_LEN: i64 = 14;
const SL_MULT: f64 = 2.5;

fn donch_avg_at(length: i64, shift: i64) -> f64 {
    (ctx.highest_at(length, shift) + ctx.lowest_at(length, shift)) * 0.5
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (SENKOU_LEN + KUMO_OFFSET + 2) as f64 {
        return;
    }

    let span_a = (donch_avg_at(TENKAN_LEN, KUMO_OFFSET) + donch_avg_at(KIJUN_LEN, KUMO_OFFSET)) * 0.5;
    let span_b = donch_avg_at(SENKOU_LEN, KUMO_OFFSET);
    let cloud_top = span_a.max(span_b);
    let cloud_bot = span_a.min(span_b);

    let st_dir = ctx.supertrend_dir(ST_PERIOD, ST_MULT);
    let mfi_val = ctx.mfi(MFI_LEN);
    let atr_val = ctx.atr(ATR_LEN);
    let c = ctx.close();
    let prev_c = ctx.close_at(1);

    let prev_st_dir = ctx.get("prev_st_dir", st_dir);
    let prev_ct = ctx.get("prev_ct", cloud_top);
    let prev_cb = ctx.get("prev_cb", cloud_bot);
    ctx.set("prev_st_dir", st_dir);
    ctx.set("prev_ct", cloud_top);
    ctx.set("prev_cb", cloud_bot);

    let long_trig = prev_st_dir < 0.0 || prev_c <= prev_ct;
    let short_trig = prev_st_dir > 0.0 || prev_c >= prev_cb;
    let long_sig = c > cloud_top && st_dir > 0.0 && mfi_val > MFI_BULL && long_trig;
    let short_sig = c < cloud_bot && st_dir < 0.0 && mfi_val < MFI_BEAR && short_trig;

    let sl = ctx.get("sl", 0.0);
    let exit_long_hit = ctx.is_long() > 0.0 && (st_dir < 0.0 || c <= sl);
    let exit_short_hit = ctx.is_short() > 0.0 && (st_dir > 0.0 || c >= sl);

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
