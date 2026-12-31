---
name: quentrade-quant-rust
description: >-
  Quantitative trading kripto dalam Rust untuk Quentrade: Signal Bot Strategy Builder Native Rust DSL (`fn on_bar(ctx: &mut StrategyCtx)` di `?view=Signal+Bot`), order flow, order book, delta/CVD, OFI, HTF, risk engine, eksekusi webhook. Gunakan setiap kali pengguna meminta strategi Rust untuk Signal Bot Quentrade, scanner, executor, atau market data WebSocket kripto dalam Rust.
---

# quentrade-quant-rust

Membangun strategi Rust baik untuk **Quentrade Signal Bot IDE (`?view=Signal+Bot`)** maupun eksekutor Rust mandiri berlatensi rendah.

## Pilih jalur sesuai kebutuhan pengguna

1. **Jalankan langsung di Signal Bot IDE (`?view=Signal+Bot`)**:
   - Wajib `fn on_bar(ctx: &mut StrategyCtx) { ... }` dengan minimal satu `ctx.enter_long()` atau `ctx.enter_short()`.
   - Patuhi spesifikasi Native Rust DSL di `references/rust.md` & `references/quentrade-integration.md` (mendukung helper `fn`, `for`/`while`, `const`, cast `as`, `ctx.set`/`get`, dan 55+ indikator `ctx.*`; dilarang `struct`, `impl`, `loop {}`, `unsafe`, `println!`).
   - Pastikan manajemen risiko & exit jelas (`TP%`/`SL%` toolbar atau cek `ctx.pnl_pct()` / invalidasi di dalam `on_bar`) agar strategi tidak hanya membalik posisi tanpa stop/target kecuali memang pure reversal.
   - Rujuk contoh siap pakai di `assets/indicators/INDEX.md` dan `assets/indicators/`.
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
