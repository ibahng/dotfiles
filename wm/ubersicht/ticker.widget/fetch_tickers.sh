#!/bin/bash
python3 << 'EOF'
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

tickers = [
    ("Indices", "^GSPC", "S&P 500"),
    ("Indices", "^IXIC", "NASDAQ"),
    ("Indices", "^DJI", "Dow Jones"),
    ("Indices", "^FTSE", "FTSE 100"),
    ("Indices", "^KS11", "KOSPI"),
    ("Indices", "^GDAXI", "DAX"),
    ("Indices", "^N225", "Nikkei 225"),
    ("Indices", "^NSEI", "NIFTY 50"),
    ("Foreign Exchange", "EURUSD=X", "EUR/USD"),
    ("Foreign Exchange", "GBPUSD=X", "GBP/USD"),
    ("Foreign Exchange", "USDJPY=X", "USD/JPY"),
    ("Foreign Exchange", "USDKRW=X", "USD/KRW"),
    ("Cryptocurrency", "BTC-USD", "BTC/USD"),
    ("Cryptocurrency", "ETH-USD", "ETH/USD"),
    ("Cryptocurrency", "XRP-USD", "XRP/USD"),
    ("Bond Yields", "^TYX", "30Y Yield"),
    ("Bond Yields", "^TNX", "10Y Yield"),
    ("Bond Yields", "^FVX", "5Y Yield"),
    ("Pharmaceuticals", "LLY", "LLY"),
    ("Pharmaceuticals", "NVO", "NVO"),
    ("Pharmaceuticals", "JNJ", "JNJ"),
    ("Pharmaceuticals", "PFE", "PFE"),
    ("Pharmaceuticals", "MRK", "MRK"),
    ("Pharmaceuticals", "ABBV", "ABBV"),
    ("Pharmaceuticals", "RHHBY", "RHHBY"),
    ("Pharmaceuticals", "AZN", "AZN"),
    ("Pharmaceuticals", "NVS", "NVS"),
    ("Pharmaceuticals", "BMY", "BMY"),
    ("Pharmaceuticals", "SNY", "SNY"),
    ("Pharmaceuticals", "GSK", "GSK"),
    ("Biotechnology", "AMGN", "AMGN"),
    ("Biotechnology", "GILD", "GILD"),
    ("Biotechnology", "VRTX", "VRTX"),
    ("Biotechnology", "REGN", "REGN"),
    ("Technology", "AAPL", "AAPL"),
    ("Technology", "MSFT", "MSFT"),
    ("Technology", "META", "META"),
    ("Technology", "NVDA", "NVDA"),
]

def fetch(item):
    category, ticker, name = item
    try:
        symbol = urllib.parse.quote(ticker, safe="")
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=1mo"
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=4) as response:
            chart = json.load(response)["chart"]["result"][0]
        meta = chart["meta"]
        price = float(meta["regularMarketPrice"])
        daily_url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=1d"
        daily_request = urllib.request.Request(daily_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(daily_request, timeout=4) as response:
            daily = json.load(response)["chart"]["result"][0]["meta"]
        previous = float(daily["chartPreviousClose"])
        closes = [value for value in chart["indicators"]["quote"][0].get("close", []) if value is not None]
        if not closes:
            raise ValueError("No price history")
        change = price - previous
        percent = change / previous * 100 if previous else 0
        month = (price / closes[0] - 1) * 100 if closes[0] else 0
        points = closes if len(closes) <= 20 else [closes[round(i * (len(closes) - 1) / 19)] for i in range(20)]
        spark = ",".join(f"{value:.2f}" for value in points)
        row = f"{category}|{name}|{price:.2f}|{change:+.2f}|{percent:+.2f}%|{month:+.2f}%|{spark}"
        return ticker, {"row": row, "time": time.time()}, None
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        return ticker, None, str(error)


def main():
    cache_directory = Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "ubersicht"
    cache_directory.mkdir(parents=True, exist_ok=True)
    cache_path = cache_directory / "tickers-v2.json"
    with (cache_directory / "tickers.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            can_refresh = True
        except BlockingIOError:
            can_refresh = False
        try:
            cache = json.loads(cache_path.read_text())
            if not isinstance(cache, dict):
                cache = {}
        except (OSError, ValueError):
            cache = {}
        pending = [item for item in tickers if not isinstance(cache.get(item[1]), dict) or time.time() - cache[item[1]].get("time", 0) >= 60]
        errors = []
        if pending and can_refresh:
            with ThreadPoolExecutor(max_workers=8) as executor:
                for ticker, value, error in executor.map(fetch, pending):
                    if value:
                        cache[ticker] = value
                    else:
                        errors.append(ticker)
            with tempfile.NamedTemporaryFile(mode="w", dir=cache_directory, delete=False) as temporary:
                json.dump(cache, temporary)
                temporary_path = temporary.name
            os.replace(temporary_path, cache_path)
        stale = 0
        for category, ticker, name in tickers:
            value = cache.get(ticker, {})
            if isinstance(value, dict) and value.get("row"):
                print(value["row"])
                stale += time.time() - value.get("time", 0) >= 60
            else:
                print(f"{category}|{name}|N/A|N/A|N/A|N/A|")
        if errors or stale:
            print(f"__STATUS__|{len(errors)} requests failed; {stale} cached quotes retained. Some quotes may be stale.")
        elif not can_refresh:
            print("__STATUS__|Refreshing quotes; displaying cached data.")


try:
    main()
except OSError as error:
    print(f"__STATUS__|Ticker cache unavailable: {error}")
EOF
