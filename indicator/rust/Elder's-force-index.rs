// Quentrade Signal Bot Strategy — Elder's Force Index (EFI) Crossover (Native Rust DSL)
// Compatible with Quentrade Signal Bot IDE (?view=Signal+Bot).

const LENGTH: i64 = 13;

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() == 0.0 {
        return;
    }

    let raw_fi = (ctx.close() - ctx.close_at(1)) * ctx.volume();
    let alpha = 2.0 / ((LENGTH + 1) as f64);

    let mut efi = raw_fi;
    let mut prev_efi = efi;
    if ctx.get("has_efi", 0.0) == 0.0 {
        ctx.set("has_efi", 1.0);
    } else {
        prev_efi = ctx.get("efi", 0.0);
        efi = alpha * raw_fi + (1.0 - alpha) * prev_efi;
    }

    ctx.set("efi", efi);

    if ctx.bar_index() < (LENGTH + 1) as f64 {
        return;
    }

    if prev_efi <= 0.0 && efi > 0.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if prev_efi >= 0.0 && efi < 0.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
