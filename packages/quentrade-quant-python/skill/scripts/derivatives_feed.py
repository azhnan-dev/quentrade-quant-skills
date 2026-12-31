"""Pengumpul & normalisasi data derivatif/orderbook publik (Binance/Bybit) dengan stdlib."""
import json
import urllib.request


def normalize_pair(pair, exchange="binance"):
    """Ubah 'BTC/USDT' menjadi simbol spesifik exchange."""
    clean = pair.replace("/", "").replace("-", "").upper()
    if exchange == "okx":
        parts = pair.upper().replace("-", "/").split("/")
        return f"{parts[0]}-{parts[1]}-SWAP" if len(parts) == 2 else clean
    return clean


def parse_binance_funding(raw_list, interval_hours=8.0):
    """Normalisasi payload JSON /fapi/v1/fundingRate Binance."""
    out = []
    for row in raw_list:
        out.append({
            "symbol": row["symbol"],
            "time_ms": int(row["fundingTime"]),
            "funding_rate": float(row["fundingRate"]),
            "interval_hours": float(interval_hours),
        })
    return out


def parse_bybit_funding(raw_json):
    """Normalisasi payload JSON /v5/market/funding/history Bybit."""
    items = raw_json.get("result", {}).get("list", [])
    out = []
    for row in items:
        out.append({
            "symbol": row["symbol"],
            "time_ms": int(row["fundingRateTimestamp"]),
            "funding_rate": float(row["fundingRate"]),
        })
    return out


def parse_orderbook_l2(raw_book, levels=20):
    """Normalisasi snapshot depth {'bids': [[p, q], ...], 'asks': [[p, q], ...]} ke format orderflow.py."""
    bids = sorted([(float(p), float(q)) for p, q in raw_book.get("bids", []) if float(q) > 0],
                  key=lambda x: x[0], reverse=True)[:levels]
    asks = sorted([(float(p), float(q)) for p, q in raw_book.get("asks", []) if float(q) > 0],
                  key=lambda x: x[0])[:levels]
    return bids, asks


def fetch_json(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": "quentrade-quant/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode("utf-8"))


def fetch_binance_funding(pair="BTC/USDT", limit=100):
    sym = normalize_pair(pair, "binance")
    url = f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&limit={int(limit)}"
    return parse_binance_funding(fetch_json(url))


def fetch_binance_depth(pair="BTC/USDT", limit=20):
    sym = normalize_pair(pair, "binance")
    url = f"https://fapi.binance.com/fapi/v1/depth?symbol={sym}&limit={int(limit)}"
    return parse_orderbook_l2(fetch_json(url), levels=int(limit))
