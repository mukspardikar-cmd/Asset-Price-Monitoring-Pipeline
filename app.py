
import os
import streamlit as st

st.set_page_config(
    page_title="Asset Price Monitoring Dashboard",
    page_icon="📈",
    layout="wide"
)

# Streamlit Cloud Secrets
try:
    for key in ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
except Exception:
    pass

import pandas as pd
import plotly.express as px
from sqlalchemy import text
from load import get_engine


# --------------------------------
# DASHBOARD DESIGN
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: #ffffff;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #202b40, #182033);
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #34415a;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: white !important;
}

h1, h2, h3, p {
    color: #ffffff;
}

[data-testid="stSidebar"] {
    background-color: #161b27;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------
# LOAD DATABASE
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
# CHART FUNCTION
# --------------------------------

def create_price_chart(data, title):

    if data.empty:
        st.info("No data available for this asset category.")
        return

    chart_df = data.sort_values("as_of_date")

    fig = px.line(
        chart_df,
        x="as_of_date",
        y="price",
        color="asset_symbol",
        markers=True,
        title=title,
        hover_data=["asset_type", "is_anomaly"],
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        font_color="white",
        xaxis_title="Date",
        yaxis_title="Recorded Price / Rate",
        legend_title="Asset",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20)
    )

    fig.update_xaxes(showgrid=True)
    fig.update_yaxes(showgrid=True)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# --------------------------------
# DASHBOARD HEADER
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
        st.warning("No asset data found. Run the ETL pipeline first.")
        st.stop()

    df["as_of_date"] = pd.to_datetime(df["as_of_date"])
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["is_anomaly"] = df["is_anomaly"].fillna(False).astype(bool)

    df = df.dropna(subset=["price", "as_of_date"])

    # --------------------------------
    # SIDEBAR FILTERS
    # --------------------------------

    st.sidebar.title("⚙️ Dashboard Filters")

    asset_types = ["All"] + sorted(
        df["asset_type"].dropna().unique().tolist()
    )

    selected_type = st.sidebar.selectbox(
        "Asset Category",
        asset_types
    )

    if selected_type != "All":
        df = df[df["asset_type"] == selected_type]

    symbols = ["All"] + sorted(
        df["asset_symbol"].dropna().unique().tolist()
    )

    selected_symbol = st.sidebar.selectbox(
        "Select Asset",
        symbols
    )

    if selected_symbol != "All":
        df = df[df["asset_symbol"] == selected_symbol]

    if df.empty:
        st.warning("No records found for the selected filters.")
        st.stop()

    # --------------------------------
    # KEY METRICS
    # --------------------------------

    total_assets = df["asset_symbol"].nunique()
    total_records = len(df)
    anomaly_count = int(df["is_anomaly"].sum())
    latest_date = df["as_of_date"].max().strftime("%d %b %Y")

    st.subheader("📌 Market Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Assets Monitored", total_assets)
    c2.metric("Total Records", total_records)
    c3.metric("Anomalies Detected", anomaly_count)
    c4.metric("Latest Data Date", latest_date)

    st.divider()

    # --------------------------------
    # SEPARATE ASSET CATEGORIES
    # --------------------------------

    st.subheader("📊 Historical Asset Prices")

    type_values = df["asset_type"].fillna("").astype(str).str.lower()

    crypto_df = df[
        type_values.str.contains("crypto", regex=False)
    ]

    fx_df = df[
        type_values.str.contains("fx|forex|currency", regex=True)
    ]

    # Any remaining categories are shown separately
    other_df = df[
        ~df.index.isin(crypto_df.index.union(fx_df.index))
    ]

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ₿ Cryptocurrency Prices")
        create_price_chart(
            crypto_df,
            "Cryptocurrency Price Trends"
        )

    with col2:
        st.markdown("### 💱 Foreign Exchange Rates")
        create_price_chart(
            fx_df,
            "Foreign Exchange Rate Trends"
        )

    if not other_df.empty:
        st.markdown("### Other Assets")
        create_price_chart(other_df, "Other Asset Trends")

    unique_dates = df["as_of_date"].nunique()

    if unique_dates < 2:
        st.info(
            "Historical trends will become more meaningful "
            "as daily market records accumulate."
        )

    st.divider()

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

    st.divider()

    # --------------------------------
    # LATEST ASSET SNAPSHOT
    # --------------------------------

    st.subheader("📋 Asset Data")

    latest_snapshot = (
        df.sort_values("as_of_date")
        .drop_duplicates(subset=["asset_symbol"], keep="last")
        .sort_values("asset_symbol")
    )

    st.dataframe(
        latest_snapshot,
        use_container_width=True,
        hide_index=True
    )

    with st.expander("View all historical records"):
        st.dataframe(
            df.sort_values("as_of_date", ascending=False),
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Data source: FX and Cryptocurrency APIs | "
        "Database: PostgreSQL | Refresh interval: 60 seconds"
    )


except Exception as e:

    st.error("Unable to load data from PostgreSQL.")
    st.exception(e)
