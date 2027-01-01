# Validasi Backtest

## Urutan

1. Bekukan data: sumber, rentang, zona waktu UTC, cara menangani celah.
2. Tulis biaya: fee tier nyata, spread, slippage, funding.
3. Pisahkan data sebelum melihat hasil. Sisakan satu holdout yang hanya dipakai sekali.
4. Walk-forward (`engine.walk_forward`): optimasi di train, ukur di test, gabungkan hanya hasil test. Jika label trade bisa tumpang tindih, pakai embargo minimal selama horizon tahan.
5. Catat setiap percobaan parameter. Jumlahnya masuk ke `--trials`; simpangan baku Sharpe antar percobaan masuk ke `--sr-std`.
6. Jalankan `validate.py`, lalu ulangi dengan `--extra-cost-bps`.

## Membaca hasil

* `deflated_sharpe` adalah probabilitas, bukan Sharpe. Ambang ketat yang umum 0,95.
* Jika `sr_std_is_assumption` true, DSR hanya perkiraan kasar.
* Bootstrap mengasumsikan distribusi trade ke depan mirip sampel; rezim baru bisa lebih buruk.

## Jebakan & Audit Anti Look-Ahead

* Fill limit saat harga hanya menyentuh level: antrean belum tentu terisi.
* Intrabar tidak diketahui dari OHLC: anggap stop kena lebih dulu.
* **Bias urutan SL/Trailing pada bar yang sama**: strategi yang memperketat breakeven/trailing SL memakai `high`/`low` bar berjalan **sebelum** mengecek `close <= sl` pada bar tersebut menciptakan *optimistic intrabar path look-ahead*; wajib evaluasi exit dulu terhadap SL bar sebelumnya, baru perbarui trailing SL untuk bar berikutnya.
* **Pivot & offset masa depan / normalisasi penuh**: semua pembacaan seri historis wajib kausal (`offset >= 0`, rolling backward), dan konfirmasi pivot wajib memperhitungkan lag kanan `R` bar.
* **Filter starvation & distorsi warm-up**: jika warm-up panjang (`>= 50`–`60` bar) diuji pada jendela pendek (`7d` `1h` = 168 bar) atau strategi menumpuk 6–8 filter `AND` ketat pada bar yang sama, jumlah trade turun drastis (`< 30`–`100`) sehingga metrik seperti winrate 75% atau Profit Factor > 5 tidak bermakna statistik.
* Survivorship: hanya menguji koin yang masih hidup.
* Data book tidak bisa direkonstruksi dari candle.
* Futures tanpa funding dan likuidasi terlihat lebih baik dari kenyataan. `engine.run` tidak memodelkan keduanya; `engine.run_strategy` dan `backtest.py` memodelkannya.
* Batas `engine.run_strategy`: satu pair, margin isolated, satu `--mmr` tetap (bukan tier bursa), slippage tetap, tanpa batas likuiditas. Stop yang dicek strategi di close baru terisi di open berikutnya. Periksa `data_warnings` di `summary.json`.
* Membandingkan dengan TradingView: samakan sumber data, warm-up indikator, urutan fill, fee dan slippage. Kecocokan 1:1 harus dibuktikan dengan membandingkan daftar trade, bukan diklaim.
