// Quentrade Signal Bot Strategy — MACD Signal Line Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const FAST_LEN: i64 = 12;
const SLOW_LEN: i64 = 26;
const SIG_LEN: i64 = 9;

fn on_bar(ctx: &mut StrategyCtx) {
    let macd_now = ctx.macd(FAST_LEN, SLOW_LEN, SIG_LEN);
    let sig_now = ctx.macd_signal(FAST_LEN, SLOW_LEN, SIG_LEN);
    let prev_macd = ctx.get("prev_macd", macd_now);
    let prev_sig = ctx.get("prev_sig", sig_now);
    ctx.set("prev_macd", macd_now);
    ctx.set("prev_sig", sig_now);

    if ctx.bar_index() < (SLOW_LEN + SIG_LEN) as f64 {
        return;
    }

    if prev_macd <= prev_sig && macd_now > sig_now {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_macd >= prev_sig && macd_now < sig_now {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
