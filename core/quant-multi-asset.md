# Strategi Quantitative Multi-Aset, Stat-Arb, Carry & Manajemen Portofolio

Panduan ini melengkapi `quant-protocol.md` untuk strategi **di luar single-pair OHLCV Signal Bot**: pairs trading / statistical arbitrage, funding-rate & cash-and-carry arbitrage, cross-sectional momentum, volatility targeting, dan eksekusi aman lewat runner Python/Rust eksternal (`quentrade_client.py`).

## 1. Statistical Arbitrage (Pairs Trading)

Jangan mengasumsikan dua aset koin berkointegrasi selamanya; rezim makro dan tokenomics bisa memutus relasi kapan saja.

```text
spread_t = y_t - (alpha_t + beta_t * x_t)
z_t      = (spread_t - mean(spread_{t-w..t-1})) / std(spread_{t-w..t-1})
```

Aturan wajib (`scripts/quant_research.py`):

* Estimasi `beta_t` dan `alpha_t` dengan jendela OLS bergulir ke belakang (`hedge_ratio_ols`), bukan regresi seluruh sampel.
* Cek kecepatan mean-reversion via Ornstein-Uhlenbeck half-life (`half_life_ou(spread)`): tolak pair jika `half_life` negatif, `None`, atau jauh melebihi horizon tahan (misal `> 3 * target_hold_bars`).
* Eksekusi dua kaki (`entry_long` pair A + `entry_short` pair B) memikul **legging risk** dan **slippage 2x**; perhitungkan `biaya_bolak_balik_bps` untuk 4 eksekusi (2 masuk + 2 keluar).
* Signal Bot IDE (`on_bar(ctx)`) berjalan per satu pair, sehingga pairs trading harus dijalankan dari runner Python eksternal yang mengirim payload kedua pair via `QuentradeClient`.

## 2. Funding Rate & Basis Cash-and-Carry

Mekanisme: memanfaatkan premi leverage ritel saat perp trading di atas spot (funding positif).

* **Posisi delta-neutral**: Long Spot `Q` + Short Perp `Q` pada aset dasar yang sama (`market_type="spot"` + `market_type="futures"`).
* **Hitungan bersih wajib sebelum entry (`funding_carry_apr`)**:
  * Total biaya masuk + keluar = `2 * spot_fee_bps + 2 * perp_fee_bps + spread_bps`.
  * `break_even_days = total_cost_bps / (daily_funding_bps)` — jika rata-rata funding berbalik arah sebelum melewati `break_even_days`, posisi merugi.
* Interval funding tidak seragam (`4h`, `8h`, `1h` tergantung exchange & volatilitas). Ambil `nextFundingTime` / `fundingIntervalHours` langsung dari API (`derivatives_feed.py`), jangan dikunci `8` jam.
* **Risiko tersembunyi**: risiko likuidasi di kaki futures saat harga melonjak tajam walaupun posisi bersih delta-neutral (margin futures habis sebelum spot sempat ditransfer). Pasang batas margin buffer minimal 3x jarak stop/rebalance.

## 3. Cross-Sectional Momentum & Volatility Targeting

Alih-alih mengalokasikan modal sama rata, skalakan bobot berdasarkan invers volatilitas agar aset sangat volatil tidak mendominasi risiko portofolio (`volatility_target_weights`):

```text
raw_w_i = 1 / realized_vol_i
w_i     = min(max_weight, raw_w_i / sum(raw_w) * min(1.0, target_vol / portfolio_vol))
```

* Sertakan koin yang sudah **delisted** dalam universe historis backtest untuk menghindari survivorship bias.
* Rebalance berkala dengan threshold deadband (misal ubah posisi hanya jika deviasi bobot `> 15%`) agar turnover & fee tidak menggerus alpha.

## 4. Risk Guard & Kill Switch Eksekusi Live

Setiap bot/runner eksternal **wajib** membungkus pengiriman sinyal dengan `RiskGuard` (`scripts/quant_research.py`):

* Batasi **max daily loss**, **max drawdown**, dan **max open positions** serentak.
* **Stale data kill switch**: tolak entry baru bila selisih `now_ts - last_bar_ts > stale_data_sec` atau feed WebSocket/REST terputus.
* **Idempotensi order**: selalu pakai `signal_id` deterministik per bar tutup (`f"{pair}:{action}:{bar_close_ts}"`) agar retry tidak pernah menggandakan posisi.
