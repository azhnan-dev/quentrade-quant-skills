// Quentrade Signal Bot Strategy — Pivot Points Standard (Classic P/R1/S1 Breakout) (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const PIVOT_BARS: i64 = 24;

fn on_bar(ctx: &mut StrategyCtx) {
    let idx = ctx.bar_index() as i64;
    let h = ctx.high();
    let l = ctx.low();
    let c = ctx.close();

    if idx == 0 {
        ctx.set("cur_h", h);
        ctx.set("cur_l", l);
        ctx.set("cur_c", c);
        return;
    }

    let mut cur_h = ctx.get("cur_h", h);
    let mut cur_l = ctx.get("cur_l", l);
    let mut cur_c = ctx.get("cur_c", c);
    let mut piv_ready = ctx.get("piv_ready", 0.0) > 0.0;
    let mut pp = ctx.get("pp", 0.0);
    let mut r1 = ctx.get("r1", 0.0);
    let mut s1 = ctx.get("s1", 0.0);
    let prev_r1 = r1;
    let prev_s1 = s1;

    if idx % PIVOT_BARS == 0 {
        pp = (cur_h + cur_l + cur_c) / 3.0;
        r1 = 2.0 * pp - cur_l;
        s1 = 2.0 * pp - cur_h;
        piv_ready = true;
        cur_h = h;
        cur_l = l;
        cur_c = c;
    } else {
        cur_h = cur_h.max(h);
        cur_l = cur_l.min(l);
        cur_c = c;
    }

    ctx.set("cur_h", cur_h);
    ctx.set("cur_l", cur_l);
    ctx.set("cur_c", cur_c);
    ctx.set("pp", pp);
    ctx.set("r1", r1);
    ctx.set("s1", s1);
    let mut set_flag_1 = 0.0;
    if piv_ready {
        set_flag_1 = 1.0;
    }
    ctx.set("piv_ready", set_flag_1);

    let has_prev_piv = ctx.get("has_prev_piv", 0.0) > 0.0;
    let mut set_flag_2 = 0.0;
    if piv_ready {
        set_flag_2 = 1.0;
    }
    ctx.set("has_prev_piv", set_flag_2);
    if !piv_ready || !has_prev_piv {
        return;
    }

    let prev_c = ctx.close_at(1);
    let long_sig = prev_c <= prev_r1 && c > r1;
    let short_sig = prev_c >= prev_s1 && c < s1;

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
    } else if ctx.is_long() > 0.0 && c < pp {
        ctx.exit_long();
    } else if ctx.is_short() > 0.0 && c > pp {
        ctx.exit_short();
    }
}
