# 🇮🇳 Indian Stock Scanner V4.4

V4.4 fixes the V4.3 universe/search problem.

## Key improvements
- Loads the local NSE/BSE CSVs first.
- Tries the official NSE equity universe automatically.
- Falls back to a public NSE ticker list if the official endpoint is unavailable.
- Tries the `bseindia` package for the full BSE security master.
- Search works by symbol **or company name** and can resolve a stock directly through Yahoo when it is not in the local universe.
- Search/analyze works independently of the ranked universe scan.
- Scan size can be increased up to the loaded universe.
- Intensive chart: candles, EMA9/21, SMA50/200, Bollinger Bands, volume, RSI, MACD and ATR.
- Yahoo rate-limit failures no longer make the whole app unusable.

## Streamlit Cloud
Main file path:

`streamlit_app.py`

Do not put `streamlit run`, `uvicorn`, or any command in the Main file path.

## Refreshing the universe manually

```bash
python update_universe.py
```

Then commit the updated `nse_symbols.csv` and `bse_symbols.csv`.

## Important
Yahoo Finance is not exchange real-time data. This project is intended for EOD/latest-completed-session screening. Very large scans can take time and Yahoo can rate-limit requests, so increase the scan size gradually.
