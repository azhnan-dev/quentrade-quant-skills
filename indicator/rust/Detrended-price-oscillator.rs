// Quentrade Signal Bot Strategy — Detrended Price Oscillator (DPO) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const PERIOD: i64 = 21;
const BARSBACK: i64 = PERIOD / 2 + 1;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < (PERIOD + BARSBACK) as f64 {
        return;
    }

    let dpo_now = ctx.close() - ctx.sma_at(PERIOD, BARSBACK);
    let dpo_prev = ctx.close_at(1) - ctx.sma_at(PERIOD, BARSBACK + 1);

    if dpo_prev <= 0.0 && dpo_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if dpo_prev >= 0.0 && dpo_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
