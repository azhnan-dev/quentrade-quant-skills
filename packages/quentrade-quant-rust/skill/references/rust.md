# Panduan Rust Quentrade

## Jalur 1 — Signal Bot Native Rust DSL (`?view=Signal+Bot`)

Drawer **Strategy Builder** di `/dashboard?view=Signal+Bot` mengevaluasi kode Rust langsung via Rust Backtester Quentrade tanpa `cargo` lokal pengguna. Editor otomatis mendeteksi Rust dari `fn on_bar(...)`, `let ... =`, atau `//`.

Parameter toolbar UI: `Exchange`, `Pasar` (`Futures` → `allow_short: true`; `Spot` → `allow_short: false`), `Pair`, `Timeframe` (`5m`–`1d`), `Periode` (`7` hari, `1`/`3`/`6` bulan, `1`/`2`/`5` tahun sesuai plan; fallback `30` hari), `Modal ($)`, `Fee %`, lalu tombol **Backtest** (`Chart` / `Performance` / `Daftar Transaksi`) & **Simpan** (TP/SL dikelola dinamis di dalam strategi, bukan lewat input statis toolbar). Untuk uji validasi yang memadai, gunakan periode `1`–`5` tahun (`365`–`1825` hari) pada `15m`/`1h`/`4h`, dan jaga warm-up tetap ringkas jika memakai `7`–`30` hari.

```rust
const TP_PCT: f64 = 2.5;
const SL_PCT: f64 = 1.2;

fn rolling_vwap(len: i64, shift: i64) -> f64 {
    let mut pv = 0.0;
    let mut vv = 0.0;
    for i in 0..len {
        let off = i + shift;
        let hlc3 = (ctx.high_at(off) + ctx.low_at(off) + ctx.close_at(off)) / 3.0;
        let v = ctx.volume_at(off);
        pv += hlc3 * v;
        vv += v;
    }
    if vv <= 1e-9 {
        return ctx.close_at(shift);
    }
    pv / vv
}

fn on_bar(ctx: &mut StrategyCtx) {
    if ctx.bar_index() < 25.0 {
        return;
    }

    // Manajemen risiko & Take Profit eksplisit di dalam strategi
    if ctx.is_long() > 0.0 && (ctx.pnl_pct() >= TP_PCT || ctx.pnl_pct() <= -SL_PCT) {
        ctx.exit_long();
        return;
    }
    if ctx.is_short() > 0.0 && (ctx.pnl_pct() >= TP_PCT || ctx.pnl_pct() <= -SL_PCT) {
        ctx.exit_short();
        return;
    }

    let vwap_now = rolling_vwap(14, 0);
    let rsi = ctx.rsi(14);
    if ctx.crossover_ema(9, 21) > 0.0 && ctx.close() > vwap_now && rsi < 70.0 {
        if ctx.is_short() > 0.0 {
            ctx.exit_short();
        }
        if ctx.is_long() == 0.0 {
            ctx.enter_long();
        }
    } else if ctx.crossunder_ema(9, 21) > 0.0 && ctx.close() < vwap_now && rsi > 30.0 {
        if ctx.is_long() > 0.0 {
            ctx.exit_long();
        }
        if ctx.is_short() == 0.0 {
            ctx.enter_short();
        }
    }
}
```

Aturan wajib Native Rust DSL:

- Mendukung fungsi top-level `fn on_bar(ctx: &mut StrategyCtx)`, fungsi helper `fn` (akses `ctx.*` langsung tanpa parameter `ctx`, dan oper `const` yang dibutuhkan sebagai argumen eksplisit), `const`, serta `use quentrade::prelude::*;` / `std::f64::*`.
- Tipe variabel primitif: `f64`, `f32`, `i64`, `i32`, `usize`, `isize`, `bool` (termasuk cast `as f64`, `as usize`). Setiap `let` wajib langsung diinisialisasi (`let mut x = 0.0;`), dan blok `if` dipakai sebagai statement bukan ekspresi nilai (`let mut x = b; if cond { x = a; }`).
- Mendukung `for i in 0..n` / `0..=n`, `while`, `break;`, `continue;`, `return [val];`, dan `ctx.set("key", val)` / `ctx.get("key", default)` untuk menyimpan state lintas bar. Dilarang `struct`, `enum`, `impl`, `trait`, `async fn`, `loop {}`, `unsafe`, atau `println!`.
- Gunakan `.abs()`, `.sqrt()`, `.round()`, `.floor()`, `.ceil()`, `.ln()`, `.exp()`, `.powf()`, `.powi()`, `.max(x)`, `.min(x)`, `.clamp(lo, hi)` pada nilai numerik, serta 55+ indikator `ctx.*` bawaan (daftar lengkap di `references/quentrade-integration.md`).
- Wajib memanggil `ctx.enter_long()` atau `ctx.enter_short()` minimal sekali serta mengatur exit/TP/SL dinamis di dalam strategi (`ctx.pnl_pct()`, ATR stop, trailing, atau invalidasi sinyal) sebelum logika entry.
- **Anti Look-Ahead & Anti Over-Filtering**: saat mengelola trailing/breakeven SL di `on_bar`, selalu cek `close <= sl` / `close >= tp` dengan `sl` bar sebelumnya lebih dulu baru perbarui `sl` dari `high()`/`low()` untuk bar berikutnya. Hindari menumpuk >4 syarat `AND` ketat pada bar yang sama agar backtest memiliki jumlah transaksi yang cukup (`>= 100` pada `1`–`5` tahun).

---

## Jalur 2 — Arsitektur Executor Rust Eksternal

```text
ws market data -> book/trade state -> features -> signal -> risk gate -> executor -> Quentrade
                          \-> recorder (data untuk backtest dan replay)
```

- Satu task per koneksi, channel bounded. Reconnect dengan backoff + resync snapshot sebelum entry.
- Gunakan desimal eksak (`rust_decimal`) untuk harga/qty order; `unwrap()` dilarang pada data jaringan.
- Payload dikirim lewat HTTP `POST https://quentrade.com/api/v1/signal_bots/webhooks` tanpa retry otomatis saat timeout. Secret hanya dari `std::env::var("QUENTRADE_SECRET")`.
