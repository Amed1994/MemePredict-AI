
import requests
import pandas as pd

API_URL = "https://api.dexscreener.com/latest/dex/search"


def search_solana_tokens(query):
    """
    Search DEX Screener for Solana trading pairs.
    Returns real market data.
    """

    try:
        response = requests.get(
            API_URL,
            params={"q": query},
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        pairs = data.get("pairs") or []

        rows = []

        for pair in pairs:
            if pair.get("chainId") != "solana":
                continue

            base = pair.get("baseToken") or {}
            volume = pair.get("volume") or {}
            liquidity = pair.get("liquidity") or {}
            transactions = pair.get("txns") or {}
            h24 = transactions.get("h24") or {}
            changes = pair.get("priceChange") or {}

            rows.append({
                "Name": base.get("name", "Unknown"),
                "Symbol": base.get("symbol", ""),
                "Address": base.get("address", ""),
                "Price USD": float(pair.get("priceUsd") or 0),
                "Market Cap": pair.get("marketCap") or pair.get("fdv") or 0,
                "Liquidity": liquidity.get("usd") or 0,
                "Volume 24h": volume.get("h24") or 0,
                "Buys 24h": h24.get("buys") or 0,
                "Sells 24h": h24.get("sells") or 0,
                "Price Change 24h %": changes.get("h24") or 0,
                "DEX": pair.get("dexId", ""),
                "Pair Address": pair.get("pairAddress", ""),
                "Pair URL": pair.get("url", "")
            })

        df = pd.DataFrame(rows)

        if not df.empty:
            df = df.sort_values(
                "Liquidity",
                ascending=False
            )

        return df

    except requests.RequestException as error:
        raise RuntimeError(
            f"Market data connection error: {error}"
        )

    except (ValueError, TypeError) as error:
        raise RuntimeError(
            f"Invalid API response: {error}"
        )
