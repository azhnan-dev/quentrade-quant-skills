// Quentrade Signal Bot Strategy — Ichimoku Cloud (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const CONVERSION_PERIODS: i64 = 9;
const BASE_PERIODS: i64 = 26;
const SPAN_B_PERIODS: i64 = 52;
const DISPLACEMENT: i64 = 26;

fn donchian(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut hi = ctx.high_at(shift);
    let mut lo = ctx.low_at(shift);
    for k in 1..length {
        let h = ctx.high_at(shift + k);
        let l = ctx.low_at(shift + k);
        if h > hi {
            hi = h;
        }
        if l < lo {
            lo = l;
        }
    }
    0.5 * (hi + lo)
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (SPAN_B_PERIODS + DISPLACEMENT) as f64 {
        return;
    }

    let tenkan = donchian(ctx, 0, CONVERSION_PERIODS);
    let kijun = donchian(ctx, 0, BASE_PERIODS);
    let prev_tenkan = donchian(ctx, 1, CONVERSION_PERIODS);
    let prev_kijun = donchian(ctx, 1, BASE_PERIODS);

    let cloud_shift = DISPLACEMENT - 1;
    let span_a = 0.5 * (donchian(ctx, cloud_shift, CONVERSION_PERIODS) + donchian(ctx, cloud_shift, BASE_PERIODS));
    let span_b = donchian(ctx, cloud_shift, SPAN_B_PERIODS);
    let kumo_top = span_a.max(span_b);
    let kumo_bot = span_a.min(span_b);

    let prev_span_a = 0.5 * (donchian(ctx, cloud_shift + 1, CONVERSION_PERIODS) + donchian(ctx, cloud_shift + 1, BASE_PERIODS));
    let prev_span_b = donchian(ctx, cloud_shift + 1, SPAN_B_PERIODS);
    let prev_kumo_top = prev_span_a.max(prev_span_b);
    let prev_kumo_bot = prev_span_a.min(prev_span_b);

    let c = ctx.close();
    let prev_c = ctx.close_at(1);
    let bull_now = tenkan > kijun && c > kumo_top;
    let prev_bull = prev_tenkan > prev_kijun && prev_c > prev_kumo_top;
    let bear_now = tenkan < kijun && c < kumo_bot;
    let prev_bear = prev_tenkan < prev_kijun && prev_c < prev_kumo_bot;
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
    } else if ctx.is_long() > 0.0 && c < kijun {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > kijun {
        ctx.exit_short();
    }
}
