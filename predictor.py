# analysis/predictor.py
#clacualtes sma, rsi, confidence, trend prediction
#calculates sma - average - p1,p2,pn/n
def compute_moving_average(closing_prices: list, window: int = 5) -> float:
    if len(closing_prices) < window:
        raise ValueError(f"Need at least {window} data points")
    return sum(closing_prices[-window:]) / window

#relative strength index oversold or overbought
def compute_rsi(prices, period=14):
    if len(prices) < period + 1:
        return 50  # neutral fallback

    gains = []
    losses = []

    for i in range(1, len(prices)):
        diff = prices[i] - prices[i - 1]
        if diff > 0:
            gains.append(diff)
            losses.append(0)
        else:
            gains.append(0)
            losses.append(abs(diff))

    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def compute_confidence(current_price: float, moving_avg: float, rsi: float) -> float:
    if moving_avg == 0:
        return 0.0

    # Base difference (very small in reality)
    base = abs(current_price - moving_avg) / moving_avg * 100

    # Strong scaling (key fix)
    base = base * 20

    # RSI strength boost
    if rsi < 30 or rsi > 70:
        base += 20

    # Minimum visibility (important)
    if base < 10:
        base += 10

    return min(base, 100)


def predict_trend(closing_prices: list, window: int = 5) -> dict:
    moving_avg = compute_moving_average(closing_prices, window)
    current_price = closing_prices[-1]
    rsi = compute_rsi(closing_prices)

    score = 0

    # SMA logic
    if current_price > moving_avg:
        score += 1
    else:
        score -= 1

    # RSI logic
    if rsi < 30:
        score += 1
    elif rsi > 70:
        score -= 1

    # Final trend
    if score > 0:
        trend = "UP"
    else:
        trend = "DOWN"

    # Recommendation system
    if score == 2:
        signal = "STRONG BUY"
    elif score == 1:
        signal = "BUY"
    elif score == 0:
        signal = "HOLD"
    else:
        signal = "SELL"

    confidence = compute_confidence(current_price, moving_avg, rsi)

    return {
        "current_price": current_price,
        "moving_avg": moving_avg,
        "trend": trend,
        "confidence_pct": confidence,
        "rsi": rsi,
        "signal": signal,
        "accuracy": backtest_accuracy(closing_prices, window),
        "window": window,
    }
def backtest_accuracy(closing_prices: list, window: int = 5) -> float:
    if len(closing_prices) < window + 2:
        return 0.0

    correct = 0
    total = 0

    for i in range(window, len(closing_prices) - 1):
        past_data = closing_prices[i-window:i]
        actual_today = closing_prices[i]
        actual_next = closing_prices[i+1]

        # Predict using SMA
        ma = sum(past_data) / window
        prediction = "UP" if actual_today > ma else "DOWN"

        # Actual movement
        actual_trend = "UP" if actual_next > actual_today else "DOWN"

        if prediction == actual_trend:
            correct += 1
        total += 1
    if total == 0:
        return 0.0
    return (correct / total) * 100