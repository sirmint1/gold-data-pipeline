
import streamlit as st
import pandas as pd
import snowflake.connector
import plotly.express as px
import os

from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Gold Market Analytics",
    page_icon="📊",
    layout="wide"
)


# Connect to Snowflake and retrieve analytics data
@st.cache_data(ttl=300)
def load_data(_mfa_code):

    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        authenticator="username_password_mfa",
        passcode=_mfa_code,
        role="ACCOUNTADMIN",
        warehouse="COMPUTE_WH",
        database="GOLD_MARKET_DB",
        schema="ANALYTICS"
    )

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT *
                FROM GOLD_MARKET_DB.ANALYTICS.MART_GOLD_ANALYTICS
                ORDER BY TRADING_DATE
            """)

            rows = cur.fetchall()
            columns = [col[0].lower() for col in cur.description]

        return pd.DataFrame(rows, columns=columns)

    finally:
        conn.close()


# Dashboard header
st.title("Gold Market Analytics")
st.caption("Gold Futures (GC=F) | Historical Market Performance")

# Manual MFA input
st.sidebar.subheader("Snowflake Login")

mfa_code = st.sidebar.text_input(
    "Enter your current 6-digit MFA code",
    type="password",
    max_chars=6
)

load_button = st.sidebar.button(
    "Load Dashboard",
    type="primary"
)

if not load_button:
    st.info("Enter your MFA code and select Load Dashboard.")
    st.stop()

if not mfa_code.isdigit() or len(mfa_code) != 6:
    st.error("Please enter a valid 6-digit MFA code.")
    st.stop()


# Load data
try:
    with st.spinner("Loading gold analytics from Snowflake..."):
        df = load_data(mfa_code)

except Exception as e:
    st.error(f"Could not load data from Snowflake: {e}")
    st.stop()

if df.empty:
    st.warning("No data available.")
    st.stop()

df["trading_date"] = pd.to_datetime(df["trading_date"])

latest = df.iloc[-1]


# Headline metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Latest Gold Price",
    f"${latest['close_price']:,.2f}"
)

col2.metric(
    "Daily Return",
    f"{latest['daily_return']:.2%}"
)

col3.metric(
    "Cumulative Return",
    f"{latest['cumulative_return']:.2%}"
)

col4.metric(
    "20-Day Rolling Volatility",
    f"{latest['rolling_volatility_20']:.2%}"
)

st.divider()


# 1. Gold price and moving averages
st.subheader("Gold Price & Moving Averages")

fig = px.line(
    df,
    x="trading_date",
    y=["close_price", "moving_avg_20", "moving_avg_50"],
    color_discrete_sequence=["#D4AF37", "#60A5FA", "#94A3B8"],
    labels={
        "trading_date": "Date",
        "value": "Price (USD)",
        "variable": "Indicator"
    }
)

fig.for_each_trace(
    lambda t: t.update(name={
        "close_price": "Gold Price",
        "moving_avg_20": "20-Day MA",
        "moving_avg_50": "50-Day MA"
    }.get(t.name, t.name))
)

fig.update_layout(
    height=450,
    legend_title_text="",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)


# Two-column chart layout
left, right = st.columns(2)


# 2. Daily returns
with left:

    st.subheader("Daily Returns")

    fig = px.bar(
        df,
        x="trading_date",
        y="daily_return",
        labels={
            "trading_date": "Date",
            "daily_return": "Return"
        }
    )

    fig.update_traces(
        marker_color=[
            "#34D399" if x >= 0 else "#F87171"
            for x in df["daily_return"]
        ]
    )

    fig.update_yaxes(tickformat=".1%")
    fig.update_layout(height=320)

    st.plotly_chart(fig, use_container_width=True)


# 3. Cumulative returns
with right:

    st.subheader("Cumulative Returns")

    fig = px.area(
        df,
        x="trading_date",
        y="cumulative_return",
        color_discrete_sequence=["#34D399"],
        labels={
            "trading_date": "Date",
            "cumulative_return": "Return"
        }
    )

    fig.update_yaxes(tickformat=".1%")
    fig.update_layout(height=320)

    st.plotly_chart(fig, use_container_width=True)


left, right = st.columns(2)


# 4. Rolling volatility
with left:

    st.subheader("20-Day Rolling Volatility")

    fig = px.line(
        df,
        x="trading_date",
        y="rolling_volatility_20",
        color_discrete_sequence=["#60A5FA"],
        labels={
            "trading_date": "Date",
            "rolling_volatility_20": "Volatility"
        }
    )

    fig.update_yaxes(tickformat=".1%")
    fig.update_layout(height=320)

    st.plotly_chart(fig, use_container_width=True)


# 5. Drawdown
with right:

    st.subheader("Historical Drawdown")

    fig = px.area(
        df,
        x="trading_date",
        y="drawdown",
        color_discrete_sequence=["#F87171"],
        labels={
            "trading_date": "Date",
            "drawdown": "Drawdown"
        }
    )

    fig.update_yaxes(tickformat=".1%")
    fig.update_layout(height=320)

    st.plotly_chart(fig, use_container_width=True)


st.divider()


# Underlying analytical data
with st.expander("View underlying data"):
    st.dataframe(df, use_container_width=True)


# Dashboard footer
st.caption(
    f"Data source: Yahoo Finance | "
    f"Database: Snowflake | "
    f"Records: {len(df)} | "
    f"Latest trading date: {latest['trading_date']:%d %B %Y}"
)

st.caption("Powered by Python, Snowflake, dbt and Streamlit.")
