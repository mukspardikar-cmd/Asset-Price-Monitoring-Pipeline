
import os
import streamlit as st

st.set_page_config(
    page_title="Asset Price Monitoring Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------
# DATABASE SECRETS
# --------------------------------

try:
    for key in [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sqlalchemy import text
from load import get_engine


# --------------------------------
# DASHBOARD STYLING
# --------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0e1117;
    color: #ffffff;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #202b40, #182033);
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #34415a;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #ffffff !important;
}

h1, h2, h3, p {
    color: #ffffff !important;
}

[data-testid="stSidebar"] {
    background-color: #161b27;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# LOAD DATA
# --------------------------------

@st.cache_data(ttl=60)
def load_data():

    engine = get_engine()

    try:
        with engine.connect() as conn:

            df = pd.read_sql(
                text("""
                    SELECT
                        asset_symbol,
                        asset_type,
                        price,
                        as_of_date,
                        fetched_at,
                        is_anomaly
                    FROM asset_prices
                    ORDER BY as_of_date
                """),
                conn
            )

        return df

    finally:
        engine.dispose()


# --------------------------------
# COMPACT INDEPENDENT-SCALE CHART
# --------------------------------

def create_price_chart(data, title):

    if data.empty:
        st.info("No data available.")
        return

    chart_df = (
        data.sort_values("as_of_date")
        .drop_duplicates(
            subset=["asset_symbol"],
            keep="last"
        )
        .sort_values("price", ascending=False)
        .reset_index(drop=True)
    )

    n = len(chart_df)

    colors = [
        "#00CC96",
        "#636EFA",
        "#FFA15A",
        "#AB63FA",
        "#EF553B",
        "#19D3F3",
        "#FF6692",
        "#B6E880"
    ]

    fig = make_subplots(
        rows=n,
        cols=1,
        shared_xaxes=False,
        vertical_spacing=0.09
    )

    for i, row in chart_df.iterrows():

        symbol = str(row["asset_symbol"]).upper()
        price = float(row["price"])

        fig.add_trace(
            go.Bar(
                x=[price],
                y=[symbol],
                orientation="h",
                marker=dict(
                    color=colors[i % len(colors)],
                    line=dict(
                        color="#ffffff",
                        width=0.4
                    )
                ),
                text=[f"{price:,.4f}"],
                textposition="outside",
                textfont=dict(
                    color="#ffffff",
                    size=12
                ),
                cliponaxis=False,
                hovertemplate=(
                    "<b>" + symbol + "</b><br>"
                    "Value: %{x:,.4f}"
                    "<extra></extra>"
                ),
                showlegend=False
            ),
            row=i + 1,
            col=1
        )

        fig.update_xaxes(
            showgrid=True,
            gridcolor="#293548",
            zeroline=False,
            showticklabels=(i == n - 1),
            title_text="Price / Rate" if i == n - 1 else "",
            tickfont=dict(
                color="#ffffff",
                size=10
            ),
            row=i + 1,
            col=1
        )

        fig.update_yaxes(
            showticklabels=True,
            tickfont=dict(
                color="#ffffff",
                size=11
            ),
            showgrid=False,
            automargin=True,
            row=i + 1,
            col=1
        )

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(
                color="#ffffff",
                size=17
            ),
            x=0.02
        ),
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        font=dict(
            color="#ffffff",
            size=11
        ),
        showlegend=False,
        height=max(240, n * 65 + 75),
        margin=dict(
            l=15,
            r=65,
            t=55,
            b=40
        ),
        bargap=0.38
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "responsive": True
        }
    )


# --------------------------------
# HISTORICAL CHART
# --------------------------------

def create_historical_chart(data, title):

    if data.empty:
        st.info("No historical data available.")
        return

    symbols = sorted(
        data["asset_symbol"].dropna().unique()
    )

    n = len(symbols)

    fig = make_subplots(
        rows=n,
        cols=1,
        shared_xaxes=False,
        vertical_spacing=0.08
    )

    colors = [
        "#00CC96",
        "#636EFA",
        "#FFA15A",
        "#AB63FA",
        "#EF553B",
        "#19D3F3",
        "#FF6692",
        "#B6E880"
    ]

    for i, symbol in enumerate(symbols):

        asset_data = (
            data[data["asset_symbol"] == symbol]
            .sort_values("as_of_date")
        )

        fig.add_trace(
            go.Scatter(
                x=asset_data["as_of_date"],
                y=asset_data["price"],
                mode="lines+markers",
                name=str(symbol),
                line=dict(
                    color=colors[i % len(colors)],
                    width=2
                ),
                marker=dict(size=6),
                hovertemplate=(
                    "<b>" + str(symbol) + "</b><br>"
                    "Date: %{x|%d %b %Y}<br>"
                    "Value: %{y:,.4f}"
                    "<extra></extra>"
                )
            ),
            row=i + 1,
            col=1
        )

        fig.update_yaxes(
            showgrid=True,
            gridcolor="#293548",
            title_text=str(symbol).upper(),
            row=i + 1,
            col=1
        )

        fig.update_xaxes(
            showticklabels=True,
            tickfont=dict(color="white", size=10),
            row=i + 1,
            col=1
        )

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(color="white", size=18)
        ),
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        font=dict(color="white"),
        showlegend=False,
        height=max(300, n * 150),
        margin=dict(l=50, r=20, t=60, b=40)
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# --------------------------------
# HEADER
# --------------------------------

st.title("📈 Asset Price Monitoring Dashboard")

st.caption(
    "Automated Financial Data Pipeline | "
    "Python • Pandas • Airflow • PostgreSQL • AWS S3"
)

st.divider()


# --------------------------------
# MAIN DASHBOARD
# --------------------------------

try:

    df = load_data()

    if df.empty:
        st.warning(
            "No asset data found. Run the ETL pipeline first."
        )
        st.stop()

    df["as_of_date"] = pd.to_datetime(
        df["as_of_date"]
    )

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["is_anomaly"] = (
        df["is_anomaly"]
        .fillna(False)
        .astype(bool)
    )

    df = df.dropna(
        subset=["price", "as_of_date"]
    )

    # --------------------------------
    # SIDEBAR FILTERS
    # --------------------------------

    st.sidebar.title("⚙️ Dashboard Filters")

    asset_types = (
        ["All"] +
        sorted(
            df["asset_type"].dropna().unique().tolist()
        )
    )

    selected_type = st.sidebar.selectbox(
        "Asset Category",
        asset_types
    )

    if selected_type != "All":
        df = df[df["asset_type"] == selected_type]

    symbols = (
        ["All"] +
        sorted(
            df["asset_symbol"].dropna().unique().tolist()
        )
    )

    selected_symbol = st.sidebar.selectbox(
        "Select Asset",
        symbols
    )

    if selected_symbol != "All":
        df = df[df["asset_symbol"] == selected_symbol]

    if df.empty:
        st.warning("No records found for selected filters.")
        st.stop()

    # --------------------------------
    # MARKET OVERVIEW
    # --------------------------------

    total_assets = df["asset_symbol"].nunique()
    total_records = len(df)
    anomaly_count = int(df["is_anomaly"].sum())

    latest_date = (
        df["as_of_date"].max().strftime("%d %b %Y")
    )

    st.subheader("📌 Market Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Assets Monitored", total_assets)
    c2.metric("Total Records", total_records)
    c3.metric("Anomalies Detected", anomaly_count)
    c4.metric("Latest Data Date", latest_date)

    st.divider()

    # --------------------------------
    # CLASSIFY ASSETS
    # --------------------------------

    type_values = (
        df["asset_type"]
        .fillna("")
        .astype(str)
        .str.lower()
    )

    crypto_df = df[
        type_values.str.contains("crypto", regex=False)
    ]

    fx_df = df[
        type_values.str.contains(
            "fx|forex|currency",
            regex=True
        )
    ]

    other_df = df[
        ~df.index.isin(
            crypto_df.index.union(fx_df.index)
        )
    ]

    # --------------------------------
    # COMPACT CHART SECTION
    # --------------------------------

    st.subheader("📊 Latest Asset Price Comparison")

    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.markdown("### ₿ Cryptocurrency")

        create_price_chart(
            crypto_df,
            "Latest Crypto Prices"
        )

    with col2:

        st.markdown("### 💱 Foreign Exchange")

        create_price_chart(
            fx_df,
            "Latest FX Rates"
        )

    if not other_df.empty:

        st.divider()
        st.subheader("Other Assets")

        create_price_chart(
            other_df,
            "Latest Other Asset Prices"
        )

    # --------------------------------
    # HISTORICAL DATA
    # --------------------------------

    st.divider()

    unique_dates = df["as_of_date"].nunique()

    with st.expander("📅 View Historical Price Trends"):

        if unique_dates < 2:

            st.info(
                "Historical trends will become meaningful "
                "as daily records accumulate. Current charts "
                "show actual latest recorded values."
            )

        else:

            if not crypto_df.empty:
                st.markdown("#### Cryptocurrency History")
                create_historical_chart(
                    crypto_df,
                    "Cryptocurrency Price History"
                )

            if not fx_df.empty:
                st.markdown("#### Foreign Exchange History")
                create_historical_chart(
                    fx_df,
                    "Foreign Exchange Rate History"
                )

            if not other_df.empty:
                st.markdown("#### Other Assets History")
                create_historical_chart(
                    other_df,
                    "Other Asset History"
                )

    # --------------------------------
    # ANOMALY MONITORING
    # --------------------------------

    st.subheader("🚨 Anomaly Monitoring")

    anomalies = df[df["is_anomaly"]]

    if anomalies.empty:

        st.success(
            "No price anomalies detected in the selected data."
        )

    else:

        st.warning(
            f"{len(anomalies)} anomalous records detected."
        )

        st.dataframe(
            anomalies,
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------
    # LATEST ASSET SNAPSHOT
    # --------------------------------

    st.divider()

    st.subheader("📋 Latest Asset Snapshot")

    latest_snapshot = (
        df.sort_values("as_of_date")
        .drop_duplicates(
            subset=["asset_symbol"],
            keep="last"
        )
        .sort_values("asset_symbol")
    )

    st.dataframe(
        latest_snapshot,
        use_container_width=True,
        hide_index=True
    )

    with st.expander("View All Historical Records"):

        st.dataframe(
            df.sort_values(
                "as_of_date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------
    # FOOTER
    # --------------------------------

    st.divider()

    st.caption(
        "Data Sources: Frankfurter FX API & CoinGecko API | "
        "Database: PostgreSQL | "
        "Orchestration: Apache Airflow | "
        "Data Refresh: 60 seconds"
    )


except Exception as e:

    st.error("Unable to load data from PostgreSQL.")
    st.exception(e)
