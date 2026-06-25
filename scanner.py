import time
import requests
import pyupbit
import pandas as pd
from typing import List


def get_tradeable_markets(min_volume_krw: float) -> List[str]:
    tickers = pyupbit.get_tickers(fiat="KRW")
    if not tickers:
        return []

    # 한 번에 최대 100개씩 분할 요청 (API 제한)
    chunk_size = 100
    filtered = []
    for i in range(0, len(tickers), chunk_size):
        chunk = tickers[i : i + chunk_size]
        try:
            resp = requests.get(
                "https://api.upbit.com/v1/ticker",
                params={"markets": ",".join(chunk)},
                timeout=5,
            )
            resp.raise_for_status()
            for item in resp.json():
                if item.get("acc_trade_price_24h", 0) >= min_volume_krw:
                    filtered.append(item["market"])
        except Exception:
            pass
        time.sleep(0.1)

    return filtered


def get_candles(market: str, interval: str, count: int) -> pd.DataFrame | None:
    try:
        df = pyupbit.get_ohlcv(market, interval=interval, count=count)
        return df
    except Exception:
        return None
