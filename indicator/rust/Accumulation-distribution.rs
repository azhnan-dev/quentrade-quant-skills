// Quentrade Signal Bot Strategy — Accumulation/Distribution Flow (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LOOKBACK: i64 = 20;
const EMA_LEN: i64 = 34;

fn ad_bar(offset: i64) -> f64 {
    let high = ctx.high_at(offset);
    let low = ctx.low_at(offset);
    let close = ctx.close_at(offset);
    let vol = ctx.volume_at(offset);
    let span = high - low;
    if span <= 1e-12 {
        return 0.0;
    }
    ((2.0 * close - low - high) / span) * vol
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (LOOKBACK + 2) as f64 {
        return;
    }

    let mut ad_now = 0.0;
    let mut ad_prev = 0.0;
    for i in 0..LOOKBACK {
        ad_now += ad_bar(i);
        ad_prev += ad_bar(i + 1);
    }

    let close = ctx.close();
    let trend = ctx.ema(EMA_LEN);

    if ad_now > 0.0 && ad_now > ad_prev && close > trend {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if ad_now < 0.0 && ad_now < ad_prev && close < trend {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    } else if ctx.is_long() > 0.0 && ad_now < 0.0 {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && ad_now > 0.0 {
        ctx.exit_short();
    }
}
