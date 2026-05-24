import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from datetime import datetime
import google.generativeai as genai

# ==========================================
# GEMINI API KEY
# ==========================================
genai.configure(
    api_key="AIzaSyDqWLLtWMk8NiVffyWzTEEmfRTTlQcB27U"
)

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(
    page_title="AI Stock Dashboard",
    layout="wide"
)

# ==========================================
# TITLE
# ==========================================
st.title("🚀 AI Indian Stock Dashboard")

st.markdown(
    "Live Indian Stock Analysis + AI Chatbot"
)

# ==========================================
# STOCK LIST
# ==========================================
stocks = {

    "SBI": "SBIN.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "Axis Bank": "AXISBANK.NS",
    "TCS": "TCS.NS",
    "Infosys": "INFY.NS",
    "Wipro": "WIPRO.NS",
    "Reliance": "RELIANCE.NS",
    "ITC": "ITC.NS",
    "Tata Motors": "TATAMOTORS.NS",
    "IRCTC": "IRCTC.NS",
    "RVNL": "RVNL.NS",
    "Suzlon": "SUZLON.NS",
    "Zomato": "ZOMATO.NS",
    "Yes Bank": "YESBANK.NS",
    "PNB": "PNB.NS",
    "Canara Bank": "CANBK.NS",
    "Tata Gold ETF": "TATAGOLD.NS",
    "GoldBees ETF": "GOLDBEES.NS"
}

# ==========================================
# SIDEBAR
# ==========================================
st.sidebar.header("📊 Stock Settings")

search_stock = st.sidebar.text_input(
    "🔍 Search Stock",
    "",
    key="search_box"
)

selected_stock = st.sidebar.selectbox(
    "Select Stock",
    list(stocks.keys())
)

# ==========================================
# SEARCH LOGIC
# ==========================================
stock_symbol = stocks[selected_stock]
display_name = selected_stock

if search_stock.strip() != "":

    search_stock = search_stock.upper()

    found = False

    for name, symbol in stocks.items():

        if search_stock == name.upper():

            stock_symbol = symbol
            display_name = name
            found = True
            break

        elif search_stock == symbol.replace(".NS", ""):

            stock_symbol = symbol
            display_name = name
            found = True
            break

# ==========================================
# TIME PERIOD
# ==========================================
period = st.sidebar.selectbox(
    "Select Time Period",
    ["1d", "5d", "1mo", "3mo", "6mo", "1y"]
)

# ==========================================
# FETCH STOCK DATA
# ==========================================
stock = yf.Ticker(stock_symbol)

if period == "1d":
    data = stock.history(period="1d", interval="1m")
else:
    data = stock.history(period=period)

# ==========================================
# CHECK DATA
# ==========================================
if data.empty:

    st.error("❌ Invalid Stock Symbol")
    st.stop()

# ==========================================
# CURRENT PRICE
# ==========================================
current_price = data["Close"].iloc[-1]
previous_price = data["Close"].iloc[-2]

change = current_price - previous_price

change_percent = (
    change / previous_price
) * 100

# ==========================================
# MARKET STATUS
# ==========================================
hour = datetime.now().hour
minute = datetime.now().minute

market_open = (
    (hour > 9 or (hour == 9 and minute >= 15))
    and
    (hour < 15 or (hour == 15 and minute <= 30))
)

if market_open:
    st.success("🟢 NSE MARKET OPEN")
else:
    st.error("🔴 NSE MARKET CLOSED")

# ==========================================
# LAST UPDATED
# ==========================================
st.write(
    f"🕒 Last Updated: {datetime.now().strftime('%H:%M:%S')}"
)

# ==========================================
# METRICS
# ==========================================
col1, col2, col3 = st.columns(3)

col1.metric(
    "Current Price",
    f"₹ {current_price:.2f}",
    f"{change_percent:.2f}%"
)

col2.metric(
    "High",
    f"₹ {data['High'].max():.2f}"
)

col3.metric(
    "Low",
    f"₹ {data['Low'].min():.2f}"
)

# ==========================================
# MOVING AVERAGES
# ==========================================
data["MA20"] = data["Close"].rolling(20).mean()

data["MA50"] = data["Close"].rolling(50).mean()

# ==========================================
# RSI
# ==========================================
delta = data["Close"].diff()

gain = delta.clip(lower=0)

loss = -1 * delta.clip(upper=0)

avg_gain = gain.rolling(14).mean()

avg_loss = loss.rolling(14).mean()

rs = avg_gain / avg_loss

data["RSI"] = 100 - (100 / (1 + rs))

latest_rsi = data["RSI"].iloc[-1]

# ==========================================
# SIGNAL
# ==========================================
signal = "HOLD"

if latest_rsi < 30:
    signal = "BUY 🟢"

elif latest_rsi > 70:
    signal = "SELL 🔴"

# ==========================================
# SIGNAL DISPLAY
# ==========================================
st.subheader("📢 Trading Signal")

if "BUY" in signal:
    st.success(signal)

elif "SELL" in signal:
    st.error(signal)

else:
    st.warning(signal)

# ==========================================
# AI CHATBOT
# ==========================================
st.subheader("🤖 AI Stock Assistant")

user_question = st.text_input(
    "Ask AI anything about stocks",
    key="chatbot_input"
)

if user_question:

    try:

        model = genai.GenerativeModel(
            "gemini-pro"
        )

        prompt = f"""
        You are an Indian stock market expert.

        Stock Name:
        {display_name}

        Current Price:
        ₹{current_price:.2f}

        RSI:
        {latest_rsi:.2f}

        User Question:
        {user_question}

        Give beginner friendly answers.
        """

        response = model.generate_content(
            prompt
        )

        st.success(response.text)

    except Exception as e:

        st.error(f"Error: {e}")

# ==========================================
# RSI DISPLAY
# ==========================================
st.subheader("📈 RSI Indicator")

st.write(
    f"Current RSI: {latest_rsi:.2f}"
)

# ==========================================
# CANDLESTICK CHART
# ==========================================
st.subheader("🕯️ Candlestick Chart")

fig = go.Figure()

fig.add_trace(
    go.Candlestick(
        x=data.index,
        open=data["Open"],
        high=data["High"],
        low=data["Low"],
        close=data["Close"],
        name="Candlestick"
    )
)

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["MA20"],
        name="MA20"
    )
)

fig.add_trace(
    go.Scatter(
        x=data.index,
        y=data["MA50"],
        name="MA50"
    )
)

fig.update_layout(
    title=f"{display_name} Stock Chart",
    height=700,
    xaxis_rangeslider_visible=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================
# AI PRICE PREDICTION
# ==========================================
st.subheader("🤖 AI Tomorrow Prediction")

prediction_data = data[["Close"]].copy()

prediction_data["Prediction"] = (
    prediction_data["Close"].shift(-1)
)

X = np.array(
    range(len(prediction_data))
).reshape(-1, 1)

y = prediction_data["Prediction"]

X = X[:-1]
y = y[:-1]

model = LinearRegression()

model.fit(X, y)

next_day = np.array([
    [len(prediction_data)]
])

prediction = model.predict(next_day)

predicted_price = prediction[0]

st.info(
    f"Predicted Next Closing Price: ₹ {predicted_price:.2f}"
)

if predicted_price > current_price:

    st.success(
        "🚀 AI Prediction: STOCK MAY GO UP"
    )

else:

    st.error(
        "📉 AI Prediction: STOCK MAY GO DOWN"
    )

# ==========================================
# WATCHLIST
# ==========================================
st.subheader("⭐ Watchlist")

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if st.button("➕ Add to Watchlist"):

    if display_name not in st.session_state.watchlist:

        st.session_state.watchlist.append(
            display_name
        )

if len(st.session_state.watchlist) == 0:

    st.info("No stocks added yet")

else:

    st.write(
        st.session_state.watchlist
    )

# ==========================================
# PORTFOLIO TRACKER
# ==========================================
st.subheader("💼 Portfolio Tracker")

quantity = st.number_input(
    "Enter Quantity",
    min_value=1,
    value=10
)

buy_price = st.number_input(
    "Enter Buy Price",
    min_value=1.0,
    value=float(current_price)
)

investment = quantity * buy_price

current_value = quantity * current_price

profit_loss = (
    current_value - investment
)

profit_percent = (
    profit_loss / investment
) * 100

st.write(
    f"### Investment: ₹ {investment:.2f}"
)

st.write(
    f"### Current Value: ₹ {current_value:.2f}"
)

if profit_loss >= 0:

    st.success(
        f"Profit: ₹ {profit_loss:.2f} ({profit_percent:.2f}%)"
    )

else:

    st.error(
        f"Loss: ₹ {profit_loss:.2f} ({profit_percent:.2f}%)"
    )

# ==========================================
# SIP CALCULATOR
# ==========================================
st.subheader("💰 SIP Calculator")

monthly_investment = st.number_input(
    "Monthly Investment ₹",
    min_value=100,
    value=5000
)

years = st.slider(
    "Years",
    1,
    30,
    10
)

expected_return = st.slider(
    "Expected Return %",
    1,
    30,
    12
)

monthly_rate = (
    expected_return / 12 / 100
)

months = years * 12

future_value = monthly_investment * (
    (((1 + monthly_rate) ** months) - 1)
    / monthly_rate
) * (1 + monthly_rate)

st.success(
    f"Estimated Future Value: ₹ {future_value:,.2f}"
)

# ==========================================
# RECENT DATA
# ==========================================
st.subheader("📋 Recent Data")

st.dataframe(
    data.tail()
)

# ==========================================
# DOWNLOAD CSV
# ==========================================
csv = data.to_csv().encode("utf-8")

st.download_button(
    label="⬇ Download CSV",
    data=csv,
    file_name=f"{stock_symbol}.csv",
    mime="text/csv"
)