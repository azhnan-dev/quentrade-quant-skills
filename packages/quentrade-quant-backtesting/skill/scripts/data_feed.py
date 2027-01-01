"""Data historis kripto publik tanpa API key dari arsip resmi Binance (data.binance.vision).

Arsip bulanan: candle, candle mark price (untuk likuidasi) dan funding rate USD-M. Setiap file dicocokkan dengan
SHA-256 dari bursa lalu disimpan di cache. Bulan berjalan belum tersedia; arsip terbit beberapa hari setelah bulan usai.
Hanya stdlib dan hanya GET; modul ini tidak bisa mengirim order.
"""
import csv
import datetime as dt
import gzip
import hashlib
import io
import os
import pathlib
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

BASE = "https://data.binance.vision/data"
TF_MS = {"1m": 60_000, "3m": 180_000, "5m": 300_000, "15m": 900_000, "30m": 1_800_000, "1h": 3_600_000,
         "2h": 7_200_000, "4h": 14_400_000, "6h": 21_600_000, "8h": 28_800_000, "12h": 43_200_000, "1d": 86_400_000}
DEFAULT_CACHE = pathlib.Path(os.environ.get("XDG_CACHE_HOME", pathlib.Path.home() / ".cache")) / "quant-backtest"


def months(start, end):
    """'2024-11', '2025-02' -> daftar bulan, kedua ujung termasuk."""
    a, b = (dt.datetime.strptime(x, "%Y-%m") for x in (start, end))
    if a > b:
        raise ValueError("bulan awal setelah bulan akhir")
    return [f"{k // 12}-{k % 12 + 1:02d}" for k in range(a.year * 12 + a.month - 1, b.year * 12 + b.month)]


def last_archived_month(today=None):
    """Bulan terakhir yang arsipnya semestinya sudah terbit (beri jeda 5 hari)."""
    d = (today or dt.datetime.now(dt.timezone.utc).date()) - dt.timedelta(days=5)
    return (d.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")


def _http_get(url):
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise FileNotFoundError(f"arsip tidak ada (cek pair, timeframe, bulan): {url}") from e
        raise


def _archive_rows(rel, cache, get):
    path = pathlib.Path(cache) / rel
    if path.exists():
        blob = path.read_bytes()
    else:
        blob = get(f"{BASE}/{rel}")
        want = get(f"{BASE}/{rel}.CHECKSUM").decode().split()[0]
        if hashlib.sha256(blob).hexdigest() != want:
            raise ValueError(f"checksum tidak cocok: {rel}")
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        tmp.write_bytes(blob)
        tmp.replace(path)
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        rows = list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")))
    return rows if rows and rows[0][0].isdigit() else rows[1:]  # sebagian arsip punya header


def _ms(value):
    t = int(value)
    return t // 1000 if t > 10 ** 14 else t  # arsip spot sejak 2025 memakai mikrodetik


def _minute(ms):
    return round(ms / 60_000) * 60_000


def _open_csv(path):
    return gzip.open(path, "rt", newline="") if str(path).endswith(".gz") else open(path, newline="")


def load_binance(pair, timeframe, start, end, market="futures", cache=DEFAULT_CACHE, get=_http_get):
    """-> (bars, funding). Mark price ditempelkan ke bar bila tersedia untuk waktu yang sama."""
    if timeframe not in TF_MS:
        raise ValueError(f"timeframe harus salah satu dari {', '.join(TF_MS)}")
    sym = "".join(ch for ch in pair.upper() if ch.isalnum())
    root = "futures/um" if market == "futures" else "spot"

    span = months(start, end)

    def path(kind, m):
        if kind == "fundingRate":
            return f"{root}/monthly/{kind}/{sym}/{sym}-{kind}-{m}.zip"
        return f"{root}/monthly/{kind}/{sym}/{timeframe}/{sym}-{timeframe}-{m}.zip"

    def fetch(job):
        try:
            return _archive_rows(path(*job), cache, get)
        except FileNotFoundError:
            if job[0] == "markPriceKlines":
                return []  # opsional; check() melaporkan candle tanpa mark price
            raise

    kinds = ["klines", "markPriceKlines", "fundingRate"] if market == "futures" else ["klines"]
    jobs = [(k, m) for k in kinds for m in span]
    bars, funding = {}, {}
    with ThreadPoolExecutor(8) as pool:
        for (kind, _), rows in zip(jobs, pool.map(fetch, jobs)):  # urutan jobs: klines selalu lebih dulu
            for r in rows:
                t = _ms(r[0])
                if kind == "klines":
                    bars[t] = dict(zip(("open", "high", "low", "close", "volume"), map(float, r[1:6])), time=t)
                elif kind == "fundingRate":
                    # cap waktu bursa meleset beberapa ms; bulatkan ke menit supaya tepat di batas bar
                    funding[_minute(t)] = float(r[2])
                elif t in bars:
                    bars[t].update(mark_open=float(r[1]), mark_high=float(r[2]), mark_low=float(r[3]))
    return [bars[t] for t in sorted(bars)], sorted(funding.items())


def load_csv(path):
    """CSV/CSV.gz lokal: time atau open_time (ms),open,high,low,close,volume[,mark_open,mark_high,mark_low]."""
    with _open_csv(path) as f:
        rows = [{k: float(v) for k, v in r.items() if v != ""} for r in csv.DictReader(f)]
    for r in rows:
        r["time"] = _ms(r.pop("open_time", None) or r["time"])
    return sorted(rows, key=lambda r: r["time"])


def load_funding_csv(path):
    """CSV/CSV.gz lokal berkolom time(ms),rate."""
    with _open_csv(path) as f:
        return sorted((_minute(_ms(float(r["time"]))), float(r["rate"])) for r in csv.DictReader(f))


def check(bars, funding, step_ms, market="futures"):
    """Daftar peringatan kualitas data. Data dipakai apa adanya; celah tidak diisi."""
    out = []
    missing = sum((b["time"] - a["time"]) // step_ms - 1 for a, b in zip(bars, bars[1:]))
    if missing:
        out.append(f"{missing} candle hilang di dalam rentang")
    bad = sum(not (0 < b["low"] <= min(b["open"], b["close"]) and max(b["open"], b["close"]) <= b["high"]) for b in bars)
    if bad:
        out.append(f"{bad} candle dengan OHLC tidak konsisten")
    if market == "futures":
        no_mark = sum("mark_low" not in b for b in bars)
        if no_mark:
            out.append(f"{no_mark} candle tanpa mark price; likuidasi memakai harga transaksi")
        edges = [bars[0]["time"]] + [t for t, _ in funding] + [bars[-1]["time"] + step_ms]
        holes = sum(b - a > 8 * 3_600_000 for a, b in zip(edges, edges[1:]))
        if holes:
            out.append(f"{holes} celah data funding lebih dari 8 jam; biaya funding kurang terhitung")
    return out
