---
name: quentrade-quant-python
description: >-
  Riset dan strategi quantitative trading kripto dengan Python untuk Quentrade: Signal Bot Strategy Builder IDE (`def on_bar(ctx):` di `?view=Signal+Bot`), pengumpulan data multi-exchange, order flow, order book, delta/CVD, HTF, funding, dan eksekusi webhook. Gunakan setiap kali pengguna meminta strategi Python untuk Signal Bot Quentrade, riset alpha, analisis data pasar, scanner, atau bot kripto dengan Python/ccxt.
---

# quentrade-quant-python

Membangun strategi Python untuk **Quentrade Signal Bot IDE (`?view=Signal+Bot`)** maupun pipeline riset & eksekutor webhook eksternal.

## Pilih jalur sesuai kebutuhan pengguna

1. **Jalankan langsung di Strategy Builder (`?view=Signal+Bot` -> Python/Rust IDE)**:
   - Wajib `def on_bar(ctx):` dan minimal satu entry (`ctx.enter_long()` / `ctx.enter_short()`).
   - Output kode harus **siap copy-paste utuh** ke panel editor Strategy Builder (auto-detect Python), dengan warm-up selaras terhadap `Periode` (`7d`/`1m`–`5y` via `period_days`) & `Timeframe` (`5m`–`1d`), kondisi exit/TP/SL dinamis di dalam kode (`ctx.pnl_pct()`, ATR stop, trailing, atau invalidasi), serta tetap aman di pasar `Spot` (`allow_short = false`, selalu sediakan `ctx.exit_long()`).
   - Sandbox Python 3.11 AST mengizinkan modul `math`, `statistics`, `collections`, `dataclasses`, `typing`, `itertools`, `functools`, helper `def`/class, `for`/`while`, dan 55+ indikator `ctx.*` di `references/quentrade-integration.md`.
   - Rujuk contoh siap pakai di `assets/indicators/INDEX.md`, `assets/strategies/INDEX.md`, dan `references/python.md`.
2. **Riset order book / multi-aset / stat-arb / carry & webhook bot**:
   - Gunakan `scripts/orderflow.py`, `scripts/quant_research.py` (OLS spread z-score, OU half-life, carry APR, volatility targeting, `RiskGuard`), `scripts/derivatives_feed.py`, dan `scripts/quentrade_client.py` (mode default dry-run).

## Komposisi Multi-Indikator (Ratusan Contoh Terpasang)

1. Buka `references/indicator-catalog.md`, `references/strategy-catalog.md`, dan `assets/indicators/INDEX.md` + `assets/strategies/INDEX.md` terlebih dahulu untuk melihat daftar semua indikator dan template strategi multi-indikator yang tersedia tanpa memuat seluruh file sekaligus.
2. Pilih **2–4 indikator pelengkap lintas kategori** (misal: **Tren / Breadth** sebagai izin arah + **Level / Breakout** sebagai lokasi + **Volume / Flow** atau **Volatility / Reversion** sebagai pemicu & filter), lalu baca hanya file terkait di `assets/indicators/` atau template penuh di `assets/strategies/`.
3. Gabungkan logikanya ke dalam satu fungsi `def on_bar(ctx):` (hindari menggabungkan dua indikator dari peran yang sama tanpa bukti *ablation*).

## Aturan keras

1. Jalankan `references/quant-protocol.md` berurutan (dan `references/quant-multi-asset.md` untuk stat-arb/carry/portofolio). Tulis kartu hipotesis dan hitung winrate impas sebelum kode.
2. Jangan mengarang angka performa, endpoint, atau method `ctx` yang tidak ada di `references/quentrade-integration.md`.
3. Jangan menjanjikan profit, winrate, atau jumlah trade. Jelaskan matematikanya lalu bangun cara mengujinya.
4. Candle OHLCV tidak berisi order book/GEX asli; nyatakan jika fitur memakai proxy volume/spread.
5. Mode kirim webhook default dry-run; secret tidak pernah ditulis di kode. Always gunakan `RiskGuard` pada runner eksternal.

## Referensi (baca saat diperlukan)

| File | Baca ketika |
| --- | --- |
| references/quant-protocol.md | selalu, di awal |
| references/quant-multi-asset.md | membangun stat-arb, carry/funding, cross-sectional, atau risk guard |
| references/quentrade-integration.md | menulis strategi `on_bar(ctx)` atau mengirim webhook |
| references/orderflow.md | ada order flow, book, delta, HTF, funding, atau gamma |
| references/exchanges.json | mengambil data atau memilih exchange |
| references/python.md | membedakan mode Strategy Builder vs runner eksternal |
| references/indicator-catalog.md | melihat katalog seluruh indikator & aturan penggabungan berlapis |
| references/strategy-catalog.md | melihat katalog strategi multi-indikator + manajemen risiko |
| assets/indicators/INDEX.md | indeks & contoh indikator Python siap pakai (`on_bar(ctx)`) |
| assets/strategies/INDEX.md | indeks & contoh strategi multi-indikator Python siap pakai |
| scripts/orderflow.py | menghitung delta, imbalance, microprice, OFI, z-score |
| scripts/quant_research.py | OLS spread z-score, OU half-life, carry APR, volatility targeting, RiskGuard |
| scripts/derivatives_feed.py | pengumpul data publik funding rate & snapshot L2 order book |
| scripts/quentrade_client.py | mengirim sinyal webhook (dry-run default) |
| scripts/risk_runner.py | dry-run strategi `on_bar(ctx)` dengan batas rugi harian, drawdown, dan data basi (selalu tanpa order nyata) |

## Alur kerja

1. Kartu hipotesis dan cek biaya.
2. Tentukan jalur: sandbox `def on_bar(ctx):` (`?view=Signal+Bot`) atau pipeline eksternal.
3. Bangun sinyal **non-repainting tanpa look-ahead bias**: hanya lookback kausal `*_at(offset >= 0)`, cek exit memakai `sl` bar sebelumnya terlebih dahulu sebelum menggeser trailing/BE memakai `high()`/`low()` bar berjalan, dan hindari menumpuk 6–8 syarat `AND` ketat pada satu bar yang sama agar sampel trade tetap memadai.
4. Validasi & backtest (di Signal Bot IDE atau `quentrade-quant-backtesting`).
5. Sinyal dry-run, lalu uji mikro.
