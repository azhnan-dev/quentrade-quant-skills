---
name: quentrade-quant-backtesting
description: >-
  Backtesting dan validasi statistik strategi trading kripto: engine Quentrade Signal Bot (`?view=Signal+Bot`), fee, slippage, walk-forward, embargo, Deflated Sharpe, PSR, bootstrap drawdown, deteksi overfitting dan look-ahead. Gunakan setiap kali pengguna meminta backtest, optimasi parameter, menilai hasil strategi, atau membandingkan dengan TradingView.
---

# quentrade-quant-backtesting

Menguji apakah sebuah strategi punya edge menggunakan simulasi konservatif sebelum dipakai di Signal Bot Quentrade.

## Jalur uji

1. **Backtest instan di Signal Bot IDE (`?view=Signal+Bot`)**: strategi Python (`def on_bar(ctx):`) dievaluasi di FastAPI Python Engine dan strategi Rust (`fn on_bar(ctx: &mut StrategyCtx)`) dievaluasi di Rust Backtester (`POST /api/v1/bots/signal/strategies/backtest`) dengan data OHLCV live bursa, fee, slippage, intrabar TP/SL (tanpa re-entry pada bar exit yang sama), serta penanda exit/reversal eksplisit (`Close Long` / `Close Short`, `TP Exit`, `SL Exit`).
2. **Audit statistik lanjutan (`scripts/engine.py` & `scripts/validate.py`)**: walk-forward split + embargo, Probabilistic Sharpe Ratio (PSR), Deflated Sharpe Ratio (DSR), dan stress test biaya 2x.

## Aturan keras

1. Jalankan `references/quant-protocol.md` berurutan. Tulis kartu hipotesis dan hitung winrate impas sebelum kode.
2. Jangan mengarang angka performa atau metrik. Yang belum diuji ditulis "belum diuji".
3. Jangan menjanjikan profit, winrate, atau jumlah trade.
4. Catat jumlah kombinasi parameter sebenarnya (`--trials N`) untuk Deflated Sharpe.
5. Jangan optimasi pada holdout; cek biaya slippage 2x.
6. Saat mengevaluasi atau menyusun kombinasi multi-indikator, pindai `references/indicator-catalog.md` terlebih dahulu, susun berlapis lintas kategori, dan uji kontribusi tiap lapisan (*ablation*) sebelum menambah indikator baru.

## Referensi (baca saat diperlukan)

| File | Baca ketika |
| --- | --- |
| references/quant-protocol.md | selalu, di awal |
| references/quant-multi-asset.md | menguji stat-arb, carry/funding, atau portofolio risk-parity |
| references/quentrade-integration.md | memverifikasi kompatibilitas Signal Bot IDE atau webhook |
| references/orderflow.md | menilai asumsi order flow vs OHLCV proxy |
| references/exchanges.json | mengecek pasar, kontrak, dan maker/taker |
| references/validation.md | selalu sebelum memberi vonis hasil backtest |
| references/indicator-catalog.md | memetakan katalog indikator & merancang uji ablasi gabungan |
| references/strategy-catalog.md | memilih baseline strategi multi-indikator untuk uji walk-forward |
| scripts/engine.py | simulasi bar konservatif & walk-forward splitter |
| scripts/validate.py | hitung PSR, DSR, Sortino, Calmar, Quarter-Kelly, stress test, bootstrap MDD |
