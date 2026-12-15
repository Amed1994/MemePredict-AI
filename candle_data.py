
import requests
import pandas as pd


def get_historical_candles(
    pool_address,
    timeframe="hour",
    limit=100
):
    url = (
        "https://api.geckoterminal.com/api/v2/"
        f"networks/solana/pools/{pool_address}/"
        f"ohlcv/{timeframe}"
    )

    params = {
        "aggregate": 1,
        "limit": limit,
        "currency": "usd"
    }

    headers = {
        "Accept": "application/json;version=20230203"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        candles = data["data"]["attributes"]["ohlcv_list"]

        if not candles:
            return pd.DataFrame()

        df = pd.DataFrame(
            candles,
            columns=[
                "timestamp",
                "open",
                "high",
                "low",
                "close",
                "volume"
            ]
        )

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            unit="s",
            utc=True
        )

        df = df.sort_values("timestamp").reset_index(drop=True)

        return df

    except Exception as e:
        print("Candle data error:", e)
        return pd.DataFrame()
