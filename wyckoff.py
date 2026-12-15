
import pandas as pd
import numpy as np


def analyze_wyckoff(candles):
    """
    Conservative Wyckoff analysis.
    Requires historical OHLCV candles.
    """

    required = ["open", "high", "low", "close", "volume"]

    if not isinstance(candles, pd.DataFrame):
        return {"phase": "Insufficient Data", "confidence": 0}

    if not all(col in candles.columns for col in required):
        return {"phase": "Insufficient Data", "confidence": 0}

    df = candles[required].copy()

    if len(df) < 50:
        return {
            "phase": "Insufficient Data",
            "confidence": 0,
            "reason": "At least 50 historical candles are required."
        }

    df = df.apply(pd.to_numeric, errors="coerce").dropna()

    if len(df) < 50 or (df["close"] <= 0).any():
        return {"phase": "Insufficient Data", "confidence": 0}

    df["volume_avg"] = df["volume"].rolling(20).mean()

    df["relative_volume"] = (
        df["volume"] / df["volume_avg"].replace(0, np.nan)
    )

    recent = df.tail(20)
    previous = df.iloc[-50:-20]

    price = recent["close"].iloc[-1]

    previous_trend = (
        previous["close"].iloc[-1] /
        previous["close"].iloc[0] - 1
    )

    range_low = recent["low"].min()
    range_high = recent["high"].max()

    range_position = (
        (price - range_low) /
        max(range_high - range_low, 1e-12)
    )

    buy_pressure = (
        (recent["close"] - recent["low"]) /
        (recent["high"] - recent["low"]).replace(0, np.nan)
    ).mean()

    volume_ratio = (
        recent["volume"].mean() /
        max(previous["volume"].mean(), 1e-12)
    )

    price_change = (
        recent["close"].iloc[-1] /
        recent["close"].iloc[0] - 1
    )

    phase = "Uncertain"
    confidence = 0

    if previous_trend < -0.15 and abs(price_change) < 0.12:
        phase = "Accumulation"
        confidence = 45

    elif previous_trend > 0.15 and abs(price_change) < 0.12:
        phase = "Re-Accumulation"
        confidence = 45

    elif previous_trend > 0.15 and price_change < -0.10:
        phase = "Distribution"
        confidence = 45

    elif previous_trend < -0.15 and price_change < -0.10:
        phase = "Re-Distribution"
        confidence = 45

    if volume_ratio > 1.5 and phase != "Uncertain":
        confidence += 10

    if buy_pressure > 0.65 and phase in (
        "Accumulation", "Re-Accumulation"
    ):
        confidence += 10

    if buy_pressure < 0.35 and phase in (
        "Distribution", "Re-Distribution"
    ):
        confidence += 10

    return {
        "phase": phase,
        "confidence": min(confidence, 65),
        "previous_trend": round(previous_trend * 100, 2),
        "range_position": round(range_position * 100, 2),
        "volume_ratio": round(volume_ratio, 2),
        "buy_pressure": round(buy_pressure, 2)
    }
