
import streamlit as st
import pandas as pd
from market_data import search_solana_tokens

st.set_page_config(
    page_title="MemePredict AI",
    page_icon="🚀",
    layout="wide"
)

st.title("🚀 MemePredict AI")
st.subheader("Solana Meme Coin Intelligence")

st.success("Connected to DEX Screener market data")

st.caption(
    "Real market data. Wyckoff AI classification is not yet implemented."
)

@st.cache_data(ttl=30, show_spinner=False)
def get_market_data(query):
    return search_solana_tokens(query)


st.header("🔎 Solana Token Scanner")

with st.form("token_search"):
    query = st.text_input(
        "Search token name, symbol or address",
        value="BONK"
    )

    submitted = st.form_submit_button("Search Market")


if submitted or query:
    try:
        with st.spinner("Fetching Solana market data..."):
            df = get_market_data(query.strip())

        if df.empty:
            st.warning("No Solana trading pairs found.")
        else:
            st.header("📊 Market Scanner")

            c1, c2, c3 = st.columns(3)

            c1.metric("Trading Pairs", len(df))

            c2.metric(
                "Total 24h Volume",
                f"${df['Volume 24h'].sum():,.0f}"
            )

            c3.metric(
                "Total Liquidity",
                f"${df['Liquidity'].sum():,.0f}"
            )

            st.subheader("Market Results")

            st.dataframe(
                df[
                    [
                        "Name",
                        "Symbol",
                        "Price USD",
                        "Market Cap",
                        "Liquidity",
                        "Volume 24h",
                        "Buys 24h",
                        "Sells 24h",
                        "Price Change 24h %",
                        "DEX"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.subheader("🔬 Token Details")

            selected = st.selectbox(
                "Select a trading pair",
                df.index,
                format_func=lambda i:
                    f"{df.loc[i, 'Symbol']} - {df.loc[i, 'Name']}"
            )

            token = df.loc[selected]

            a, b, c = st.columns(3)

            a.metric(
                "Price",
                f"${token['Price USD']:.10f}"
            )

            b.metric(
                "Market Cap",
                f"${token['Market Cap']:,.0f}"
            )

            c.metric(
                "Liquidity",
                f"${token['Liquidity']:,.0f}"
            )

            d, e, f = st.columns(3)

            d.metric("24h Volume", f"${token['Volume 24h']:,.0f}")

            e.metric("Buys", int(token["Buys 24h"]))

            f.metric("Sells", int(token["Sells 24h"]))

            st.write("**Token Contract Address**")
            st.code(token["Address"])

            if token["Pair URL"]:
                st.link_button(
                    "Open Trading Pair",
                    token["Pair URL"]
                )

            st.info(
                "Wyckoff phase detection is under development. "
                "No accumulation or distribution signal is confirmed yet."
            )

    except Exception as error:
        st.error(f"Market data error: {error}")

st.divider()

st.caption(
    "MemePredict AI | Solana Market Intelligence | Version 0.2"
)


from candle_data import get_historical_candles
from wyckoff import analyze_wyckoff

st.divider()
st.subheader("Wyckoff Historical Analysis")

pool_address = st.text_input(
    "Pair Address",
    value="BNBxJaEA8n9DUnDxZXV3V6aSVCoMPkcxMoxmgtNFQ5Cj"
)

if st.button("Analyze Historical Candles"):

    with st.spinner("Fetching historical candles..."):

        candles = get_historical_candles(
            pool_address,
            timeframe="hour",
            limit=100
        )

    if candles.empty:
        st.error("Could not retrieve historical candles.")

    else:
        st.success(f"Retrieved {len(candles)} candles")

        st.dataframe(candles.tail(20))

        result = analyze_wyckoff(candles)

        st.subheader("Wyckoff Result")
        st.write("Phase:", result["phase"])
        st.write("Confidence:", result["confidence"])
        st.json(result)
