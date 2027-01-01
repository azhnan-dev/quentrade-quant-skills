# Penyaringan kelima strategi

Hasil (2027-01-01): **kelima strategi GAGAL** di 1h menurut kriteria yang dikunci sebelum uji. Angka lengkap ada di `hasil/`.

| Berkas | Isi |
| --- | --- |
| PRAREGISTRASI.md | rancangan dan kriteria K1-K8 |
| run_screen.py | menjalankan 92 konfigurasi di 5 pair |
| evaluate.py | menerapkan kriteria dan memberi vonis |
| recheck.py | menghitung ulang return dari candle mentah |
| hasil/*.json | keluaran evaluate.py per versi kode dan timeframe; hanya `perbaikan-1h` yang menentukan vonis |

Perlu simulator dari PR 3 dan strategi dari PR 2 (commit ada di PRAREGISTRASI.md), serta pandas dan numpy.
