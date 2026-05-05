import tkinter as tk
import matplotlib
matplotlib.use("TkAgg") #matplotlib connect with tkinter
#matplotlib with tkinter and plotly
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates

# Colors
BG = "#0D1117"
LINE = "#00D4AA"
SMA_COLOR = "#58A6FF"
EMA_COLOR = "#F2A900"
RSI_COLOR = "#FF4C4C"
GRID = "#1E2A38"
TEXT = "#C9D1D9"

#exponential moving average (ema). ema reacts faster than sma
def compute_ema(prices, span=5):
    ema = []
    k = 2 / (span + 1)

    for i, price in enumerate(prices):
        if i == 0:
            ema.append(price)
        else:
            ema.append(price * k + ema[-1] * (1 - k))
    return ema


def compute_rsi(prices, period=14):
    gains, losses = [], []

    for i in range(1, len(prices)):
        diff = prices[i] - prices[i - 1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))

    if len(gains) < period:
        return [50] * len(prices)

    rsi_values = [50] * period

    for i in range(period, len(prices)):
        avg_gain = sum(gains[i - period:i]) / period
        avg_loss = sum(losses[i - period:i]) / period

        if avg_loss == 0:
            rsi_values.append(100)
        else:
            rs = avg_gain / avg_loss
            rsi_values.append(100 - (100 / (1 + rs)))

    return rsi_values


def embed_chart(parent, df, index_name):
    fig = Figure(figsize=(9, 5), dpi=100, facecolor=BG)

    # Two subplots
    ax_price = fig.add_subplot(211, facecolor=BG)
    ax_rsi = fig.add_subplot(212, facecolor=BG, sharex=ax_price)

    dates = df.index.to_pydatetime()
    closes = df["Close"].values

    # SMA
    sma = [sum(closes[max(0, i - 4):i + 1]) / min(i + 1, 5) for i in range(len(closes))]

    # EMA
    ema = compute_ema(closes)

    # RSI
    rsi = compute_rsi(closes)

    # --- PRICE CHART ---
    ax_price.plot(dates, closes, color=LINE, linewidth=2, label="Price")
    ax_price.plot(dates, sma, color=SMA_COLOR, linestyle="--", label="SMA")
    ax_price.plot(dates, ema, color=EMA_COLOR, linestyle=":", label="EMA")

    ax_price.set_title(f"{index_name} — Advanced Chart", color=TEXT)
    ax_price.tick_params(colors=TEXT)
    ax_price.grid(color=GRID)
    ax_price.legend()

    # --- RSI CHART ---
    ax_rsi.plot(dates, rsi, color=RSI_COLOR, label="RSI")

    ax_rsi.axhline(70, color="red", linestyle="--")
    ax_rsi.axhline(30, color="green", linestyle="--")

    ax_rsi.set_ylabel("RSI", color=TEXT)
    ax_rsi.tick_params(colors=TEXT)
    ax_rsi.grid(color=GRID)

    # Format x-axis
    ax_rsi.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()

    fig.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    return canvas

# ADD BELOW your existing functions

import plotly.graph_objects as go

def show_advanced_chart(df, index_name):
    fig = go.Figure()

    # Candlestick (using close as OHLC fallback)
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Close"],
        high=df["Close"],
        low=df["Close"],
        close=df["Close"],
        name="Price"
    ))

    # Add SMA
    sma = df["Close"].rolling(window=5).mean()
    fig.add_trace(go.Scatter(
        x=df.index,
        y=sma,
        mode="lines",
        name="SMA",
        line=dict(color="cyan")
    ))

    # Volume (if available)
    if "Volume" in df.columns:
        fig.add_trace(go.Bar(
            x=df.index,
            y=df["Volume"],
            name="Volume",
            opacity=0.3,
            yaxis="y2"
        ))

    fig.update_layout(
        title=f"{index_name} — Advanced Interactive Chart",
        template="plotly_dark",
        xaxis_rangeslider_visible=True,
        yaxis_title="Price",
        yaxis2=dict(
            title="Volume",
            overlaying="y",
            side="right"
        )
    )

    fig.show()