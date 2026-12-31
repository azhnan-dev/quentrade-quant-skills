// Quentrade Signal Bot Strategy — On Balance Volume (OBV) Signal Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const EMA_LEN: i64 = 20;

fn on_bar(ctx: &mut StrategyCtx) {
    let obv_now = ctx.obv();
    let alpha = 2.0 / ((EMA_LEN + 1) as f64);

    let mut obv_ema = obv_now;
    let mut prev_obv = obv_now;
    let mut prev_ema = obv_now;

    if ctx.bar_index() > 0.0 {
        prev_obv = ctx.get("prev_obv", obv_now);
        prev_ema = ctx.get("obv_ema", obv_now);
        obv_ema = alpha * obv_now + (1.0 - alpha) * prev_ema;
    }

    ctx.set("prev_obv", obv_now);
    ctx.set("obv_ema", obv_ema);

    if ctx.bar_index() < (EMA_LEN + 1) as f64 {
        return;
    }

    if prev_obv <= prev_ema && obv_now > obv_ema {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_obv >= prev_ema && obv_now < obv_ema {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
