import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text
from load import get_engine

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Asset Price Monitor",
    page_icon="📈",
    layout="wide"
)

# --------------------------------
# CUSTOM DASHBOARD DESIGN
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0e1117;
    color: #ffffff;
}

[data-testid="stMetric"] {
    background-color: #1c2333;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #30394d;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {
    color: #ffffff !important;
}

h1, h2, h3, p, label {
    color: #ffffff;
}

[data-testid="stSidebar"] {
    background-color: #161b27;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# DASHBOARD TITLE
# --------------------------------

st.title("📈 Asset Price Monitoring Dashboard")

st.caption(
    "Automated FX & Cryptocurrency Monitoring | "
    "Python • Airflow • PostgreSQL • AWS S3"
)


# --------------------------------
# LOAD DATA FROM POSTGRESQL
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
# MAIN DASHBOARD
# --------------------------------

try:

    df = load_data()

    if df.empty:
        st.warning("No asset data found. Run the ETL pipeline first.")
        st.stop()

    df["as_of_date"] = pd.to_datetime(df["as_of_date"])
    df["price"] = pd.to_numeric(df["price"])

    # --------------------------------
    # SIDEBAR FILTERS
    # --------------------------------

    st.sidebar.header("Dashboard Filters")

    asset_types = (
        ["All"] +
        sorted(df["asset_type"].dropna().unique().tolist())
    )

    selected_type = st.sidebar.selectbox(
        "Asset Type",
        asset_types
    )

    if selected_type != "All":
        df = df[df["asset_type"] == selected_type]

    symbols = (
        ["All"] +
        sorted(df["asset_symbol"].dropna().unique().tolist())
    )

    selected_symbol = st.sidebar.selectbox(
        "Asset",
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

    anomaly_count = int(
        df["is_anomaly"].fillna(False).sum()
    )

    latest_date = (
        df["as_of_date"].max().strftime("%d %b %Y")
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Assets Monitored", total_assets)

    c2.metric("Total Records", total_records)

    c3.metric("Anomalies Detected", anomaly_count)

    c4.metric("Latest Data Date", latest_date)

    st.divider()

    # --------------------------------
    # ASSET PRICE TRENDS
    # --------------------------------

    st.subheader("📊 Asset Price Trends")

    chart_df = df.sort_values("as_of_date")

    fig = px.line(
        chart_df,
        x="as_of_date",
        y="price",
        color="asset_symbol",
        markers=True,
        title="Historical Asset Prices",
        hover_data=["asset_type", "is_anomaly"],
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="#0e1117",
        plot_bgcolor="#0e1117",
        font_color="#ffffff",
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        legend_title="Asset",
        title_font_color="#ffffff"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------
    # ANOMALY MONITORING
    # --------------------------------

    st.subheader("🚨 Anomaly Monitoring")

    anomalies = df[
        df["is_anomaly"].fillna(False)
    ]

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
    # ASSET DATA TABLE
    # --------------------------------

    st.subheader("📋 Asset Data")

    st.dataframe(
        df.sort_values(
            "as_of_date",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Dashboard data refreshes automatically every 60 seconds."
    )


# --------------------------------
# ERROR HANDLING
# --------------------------------

except Exception as e:

    st.error("Unable to load data from PostgreSQL.")

    st.exception(e)
