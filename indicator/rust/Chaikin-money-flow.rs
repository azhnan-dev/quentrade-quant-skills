// Quentrade Signal Bot Strategy — Chaikin Money Flow (CMF) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 20;

fn cmf(ctx: &mut StrategyCtx, shift: i64, length: i64) -> f64 {
    let mut ad_sum = 0.0;
    let mut vol_sum = 0.0;
    for k in 0..length {
        let h = ctx.high_at(shift + k);
        let l = ctx.low_at(shift + k);
        let c = ctx.close_at(shift + k);
        let v = ctx.volume_at(shift + k);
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
    if ctx.bar_index() < LENGTH as f64 {
        return;
    }

    let mf_now = cmf(ctx, 0, LENGTH);
    let mf_prev = cmf(ctx, 1, LENGTH);

    if mf_prev <= 0.0 && mf_now > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if mf_prev >= 0.0 && mf_now < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
