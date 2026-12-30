// Quentrade Signal Bot Strategy — Hull Moving Average (HMA) Slope Turn (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 9;

fn on_bar(ctx: &mut StrategyCtx) {
    let hma = ctx.hma(LENGTH);
    let hma_1 = ctx.get("hma_1", hma);
    let hma_2 = ctx.get("hma_2", hma_1);
    ctx.set("hma_2", hma_1);
    ctx.set("hma_1", hma);

    if ctx.bar_index() < (LENGTH + 5) as f64 {
        return;
    }

    if hma_1 <= hma_2 && hma > hma_1 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if hma_1 >= hma_2 && hma < hma_1 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
