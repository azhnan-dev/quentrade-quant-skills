# Aturan Pine Script v6 + Webhook Quentrade

## Non-repaint

* HTF: `request.security(syminfo.tickerid, htf, expr[1], lookahead = barmerge.lookahead_on)`. Offset `[1]` wajib bila memakai `lookahead_on` (dilarang `lookahead_on` pada seri yang belum digeser `[1]`).
* Pivot & Sinyal: `ta.pivothigh`/`ta.pivotlow` dengan `rightbars = R` baru sah secara kausal pada bar `+R` (`bar_index` saat konfirmasi); dilarang menggambar/mengeksekusi sinyal surut di `offset = -R` tanpa delay konfirmasi. Konfirmasi selalu di `barstate.isconfirmed` dan dilarang memakai `calc_on_every_tick = true`.
* Jangan memakai `tile.chart` / `tile.table` di dalam `strategy()`, karena objek tile hanya untuk `indicator()`. Gunakan `plot()` dan `hline()` standar.

## Integrasi Webhook Quentrade (Wajib di setiap `strategy()`)

* URL Webhook di TradingView Alert: `https://quentrade.com/api/v1/signal_bots/webhooks`
* Trigger Alert di TradingView: **Any alert() function call** menggunakan `alert(f_qt_msg(...), alert.freq_once_per_bar_close)` (atau `{{strategy.order.alert_message}}` pada `strategy.exit`).
* Sertakan grup input `"Quentrade Webhook"`: `qtBotId`, `qtSecret`, `qtAlertMode` (`"custom"` / `"strategy"`), `qtMarket` (`"futures"` / `"spot"`), `qtQuoteAmt`, `qtOrderType` (`"market"` / `"limit"`), `qtLeverage`.
* Guard Spot: jangan memanggil `entry_short` bila `qtMarket == "spot"`.
* Jangan sertakan `quote_amount` pada payload `exit_long` / `exit_short`; pada `order_type == "limit"`, wajib sertakan `price`.

```pine
f_qt_msg(string customAction, string tvAction, string orderId, bool isEntry) =>
    string s = '{"bot_id":"' + qtBotId + '","secret":"' + qtSecret + '"'
    if qtAlertMode == "strategy"
        s += ',"action":"' + tvAction + '","pair":"' + syminfo.ticker + '","order_id":"' + orderId + '"'
    else
        s += ',"action":"' + customAction + '","pair":"' + syminfo.ticker + '","market_type":"' + qtMarket + '","order_type":"' + qtOrderType + '"'
        if isEntry
            s += ',"quote_amount":' + str.tostring(qtQuoteAmt, "#.########")
            if qtOrderType == "limit"
                s += ',"price":' + str.tostring(close)
            if qtMarket == "futures"
                s += ',"leverage":' + str.tostring(qtLeverage)
    s + '}'
```

## Backtest

* Selalu isi `commission_type = strategy.commission.percent`, `commission_value` (mis. `0.05`), dan `slippage`.
* Buat ulang alert di TradingView setiap kali kode atau input berubah.
