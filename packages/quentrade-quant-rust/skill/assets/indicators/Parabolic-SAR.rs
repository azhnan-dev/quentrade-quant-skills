// Quentrade Signal Bot Strategy — Parabolic SAR Reversal (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const SAR_START: f64 = 0.02;
const SAR_INC: f64 = 0.02;
const SAR_MAX: f64 = 0.2;

fn on_bar(ctx: &mut StrategyCtx) {
    let h = ctx.high();
    let l = ctx.low();
    let idx = ctx.bar_index();

    if idx == 0.0 {
        ctx.set("is_up", 1.0);
        ctx.set("sar", l);
        ctx.set("ep", h);
        ctx.set("af", SAR_START);
        return;
    }

    let mut is_up = ctx.get("is_up", 1.0) > 0.5;
    let sar = ctx.get("sar", l);
    let mut ep = ctx.get("ep", h);
    let mut af = ctx.get("af", SAR_START);

    let mut sar_next = sar + af * (ep - sar);
    let h1 = ctx.high_at(1);
    let l1 = ctx.low_at(1);
    let mut h2 = h1;
    if idx >= 2.0 {
        h2 = ctx.high_at(2);
    }
    let mut l2 = l1;
    if idx >= 2.0 {
        l2 = ctx.low_at(2);
    }

    let mut flipped_up = false;
    let mut flipped_dn = false;

    if is_up {
        sar_next = sar_next.min(l1).min(l2);
        if l < sar_next {
            is_up = false;
            sar_next = ep.max(h);
            ep = l;
            af = SAR_START;
            flipped_dn = true;
        } else if h > ep {
            ep = h;
            af = SAR_MAX.min(af + SAR_INC);
        }
    } else {
        sar_next = sar_next.max(h1).max(h2);
        if h > sar_next {
            is_up = true;
            sar_next = ep.min(l);
            ep = h;
            af = SAR_START;
            flipped_up = true;
        } else if l < ep {
            ep = l;
            af = SAR_MAX.min(af + SAR_INC);
        }
    }

    let mut set_flag_1 = 0.0;
    if is_up {
        set_flag_1 = 1.0;
    }
    ctx.set("is_up", set_flag_1);
    ctx.set("sar", sar_next);
    ctx.set("ep", ep);
    ctx.set("af", af);

    if idx < 3.0 {
        return;
    }

    if flipped_up {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if flipped_dn {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
