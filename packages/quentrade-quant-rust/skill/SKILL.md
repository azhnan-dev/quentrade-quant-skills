---
name: quentrade-quant-rust
description: >-
  Quantitative trading kripto dalam Rust untuk Quentrade: Signal Bot Strategy Builder Native Rust DSL (`fn on_bar(ctx: &mut StrategyCtx)` di `?view=Signal+Bot`), order flow, order book, delta/CVD, OFI, HTF, risk engine, eksekusi webhook. Gunakan setiap kali pengguna meminta strategi Rust untuk Signal Bot Quentrade, scanner, executor, atau market data WebSocket kripto dalam Rust.
---

# quentrade-quant-rust

Membangun strategi Rust baik untuk **Quentrade Signal Bot IDE (`?view=Signal+Bot`)** maupun eksekutor Rust mandiri berlatensi rendah.

## Pilih jalur sesuai kebutuhan pengguna

1. **Jalankan langsung di Strategy Builder (`?view=Signal+Bot` -> Python/Rust IDE)**:
   - Wajib `fn on_bar(ctx: &mut StrategyCtx) { ... }` dengan minimal satu `ctx.enter_long()` atau `ctx.enter_short()`.
   - Output kode harus **siap copy-paste utuh** ke panel editor Strategy Builder (auto-detect Rust), dengan warm-up selaras terhadap `Periode` (`7d`/`1m`–`5y` via `period_days`) & `Timeframe` (`5m`–`1d`), exit eksplisit (`ctx.pnl_pct()`, ATR stop, atau invalidasi) saat `TP% = 0` & `SL% = 0` di toolbar, serta selalu menyediakan `ctx.exit_long()` agar kompatibel di pasar `Spot` (`allow_short = false`).
   - Patuhi spesifikasi Native Rust DSL di `references/rust.md` & `references/quentrade-integration.md`: helper `fn` tanpa parameter `ctx` dan wajib mengoper `const` sebagai argumen eksplisit; `let` wajib langsung diinisialisasi; gunakan `if` sebagai statement (`let mut x = b; if cond { x = a; }`), bukan ekspresi nilai; dilarang `struct`, `impl`, `loop {}`, `unsafe`, `println!`.
   - Rujuk contoh siap pakai di `assets/indicators/INDEX.md` dan `assets/strategies/INDEX.md`.
2. **Bot / Executor Rust eksternal**:
   - Mulai dari crate `assets/quant-core/` dan jalankan `cargo test` sebelum diserahkan.

## Komposisi Multi-Indikator (Ratusan Contoh Terpasang)

1. Buka `references/indicator-catalog.md` dan `assets/indicators/INDEX.md` terlebih dahulu untuk memindai seluruh indikator yang tersedia berdasarkan kategori.
2. Pilih **2–4 indikator pelengkap lintas peran** (izin arah `Trend & MA` / `Breadth & Regime`, level `Level & Breakout`, pemicu `Volume & Flow` / `Volatility & Reversion`) dan baca hanya file `.rs` terpilih di `assets/indicators/`.
3. Satukan logika perhitungannya di dalam satu `fn on_bar(ctx: &mut StrategyCtx)` agar tetap lolos batas Native Rust DSL dan siap di-backtest instan.

## Aturan keras

1. Jalankan `references/quant-protocol.md` berurutan. Tulis kartu hipotesis dan hitung winrate impas sebelum kode.
2. Jangan mengarang method `ctx` atau performa yang belum diuji.
3. Jangan menjanjikan profit, winrate, atau jumlah trade.
4. Candle tidak berisi order flow; nyatakan bila memakai proxy candle/volume.
5. Mode kirim webhook default dry-run; secret dari `QUENTRADE_SECRET`.
6. **Nol Look-Ahead & Anti Filter-Starvation**: semua `*_at(off)` wajib kausal (`off >= 0`), evaluasi exit SL/TP memakai level bar sebelumnya **sebelum** menggeser BE/trailing dari `high()`/`low()` bar berjalan, dan batasi gerbang entry pada 2–4 syarat ortogonal agar jumlah trade tetap memadai.

## Referensi (baca saat diperlukan)

| File | Baca ketika |
| --- | --- |
| references/quant-protocol.md | selalu, di awal |
| references/quentrade-integration.md | menulis `fn on_bar(ctx: &mut StrategyCtx)` atau webhook |
| references/orderflow.md | ada order flow, book, delta, HTF, funding, atau gamma |
| references/exchanges.json | memilih exchange dan satuan kontrak |
| references/rust.md | memahami aturan Native Rust DSL vs arsitektur eksternal |
| references/indicator-catalog.md | melihat katalog seluruh indikator & aturan penggabungan berlapis |
| references/strategy-catalog.md | melihat katalog strategi multi-indikator + manajemen risiko |
| references/quant-multi-asset.md | panduan stat-arb, carry/funding, volatility targeting, risk guard |
| assets/indicators/INDEX.md | indeks & contoh indikator Native Rust DSL siap pakai |
| assets/strategies/INDEX.md | indeks & contoh strategi multi-indikator Native Rust DSL siap pakai |
| assets/quant-core/ | crate starter eksternal (order flow, risk, webhook payload) |
