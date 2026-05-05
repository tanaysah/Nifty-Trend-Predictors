#calcualte finantical ratios, risk metircs

# ── helpers ─────────────────────────────────────────────────────────────────

def _parse(*args):
    """Convert all args to float; raise ValueError on failure."""
    results = []
    for a in args:
        try:
            results.append(float(a))
        except (TypeError, ValueError):
            raise ValueError(f"Invalid numeric input: '{a}'")
    return results
#zero division error
def _nonzero(value: float, name: str) -> float:
    if value == 0:
        raise ValueError(f"'{name}' must not be zero (division by zero).")
    return value


# ── calculators ─────────────────────────────────────────────────────────────
#eps
def calc_eps(net_profit, shares) -> float:
    """EPS = Net Profit / Total Shares"""
    net_profit, shares = _parse(net_profit, shares)
    _nonzero(shares, "Total Shares")
    return net_profit / shares

#pe
def calc_pe(price, eps) -> float:
    """P/E = Market Price / EPS"""
    price, eps = _parse(price, eps)
    _nonzero(eps, "EPS")
    return price / eps

#return of equity
def calc_roe(net_income, equity) -> float:
    """ROE (%) = Net Income / Equity × 100"""
    net_income, equity = _parse(net_income, equity)
    _nonzero(equity, "Equity")
    return (net_income / equity) * 100

#debt equity raito
def calc_de(debt, equity) -> float:
    """D/E = Total Debt / Equity"""
    debt, equity = _parse(debt, equity)
    _nonzero(equity, "Equity")
    return debt / equity

#growth rate
def calc_peg(pe, growth_rate) -> float:
    """PEG = P/E Ratio / Earnings Growth Rate (%)"""
    pe, growth_rate = _parse(pe, growth_rate)
    _nonzero(growth_rate, "Growth Rate")
    return pe / growth_rate

#division yield
def calc_dividend_yield(dividend, price) -> float:
    """Dividend Yield (%) = Annual Dividend / Market Price × 100"""
    dividend, price = _parse(dividend, price)
    _nonzero(price, "Market Price")
    return (dividend / price) * 100

#current raito
def calc_current_ratio(assets, liabilities) -> float:
    """Current Ratio = Current Assets / Current Liabilities"""
    assets, liabilities = _parse(assets, liabilities)
    _nonzero(liabilities, "Current Liabilities")
    return assets / liabilities

#total return
def calc_total_return(buy_price, current_price, dividends_received=0) -> float:
    """
    Total Return (%) = (Current Price - Buy Price + Dividends) / Buy Price × 100
    """
    buy_price, current_price, dividends_received = _parse(
        buy_price, current_price, dividends_received
    )
    _nonzero(buy_price, "Buy Price")
    return ((current_price - buy_price + dividends_received) / buy_price) * 100


# ── risk management ──────────────────────────────────────────────────────────

def calc_stop_loss(buy_price, pct: float = 7.0) -> float:
    """
    Stop-Loss Price = Buy Price × (1 - pct/100)
    Default: 7 % stop-loss rule popularised by William O'Neil (CANSLIM).
    """
    buy_price, = _parse(buy_price)
    return buy_price * (1 - pct / 100)


def calc_risk_reward(buy_price, target_price, stop_loss_price=None):
    """
    Risk  = Buy Price - Stop Loss
    Reward= Target Price - Buy Price
    Ratio = Risk / Reward   (lower is better for the investor)

    Returns dict: {stop_loss, risk, reward, ratio}
    """
    buy_price, target_price = _parse(buy_price, target_price)

    if stop_loss_price is None:
        stop_loss_price = calc_stop_loss(buy_price)
    else:
        stop_loss_price, = _parse(stop_loss_price)

    risk   = buy_price - stop_loss_price
    reward = target_price - buy_price

    if reward == 0:
        raise ValueError("Target price must be greater than buy price.")

    return {
        "stop_loss": stop_loss_price,
        "risk":      risk,
        "reward":    reward,
        "ratio":     risk / reward,
    }
def calculate_target_price(buy_price, confidence):
    # Simple logic based on confidence
    target = buy_price * (1 + (confidence / 200))
    return target

def market_sentiment(trend, rsi, confidence):
    if trend == "UP" and rsi < 60 and confidence > 15:
        return "BULLISH"
    elif trend == "DOWN" and rsi > 40:
        return "BEARISH"
    else:
        return "NEUTRAL"

def final_recommendation(score, sentiment):
    if score >= 3 and sentiment == "BULLISH":
        return "BUY"
    elif sentiment == "NEUTRAL":
        return "HOLD"
    else:
        return "AVOID"

def generate_reason(eps, pe, roe, de):
    reasons = []

    if eps > 10:
        reasons.append("Strong EPS indicates good profitability")

    if pe < 25:
        reasons.append("P/E suggests fair valuation")

    if roe > 15:
        reasons.append("High ROE shows efficient management")

    if de < 1:
        reasons.append("Low debt reduces financial risk")

    return "\n".join(reasons)

def investment_advice(sentiment, score):
    if sentiment == "BULLISH" and score >= 3:
        return "Increase Investment"
    elif sentiment == "NEUTRAL":
        return "Hold Position"
    else:
        return "Reduce Exposure"

def generate_report(buy_price, confidence, trend, rsi, score, eps, pe, roe, de):
    sentiment = market_sentiment(trend, rsi, confidence)
    recommendation = final_recommendation(score, sentiment)
    target_price = calculate_target_price(buy_price, confidence)
    reasons = generate_reason(eps, pe, roe, de)
    advice = investment_advice(sentiment, score)

    return {
        "sentiment": sentiment,
        "recommendation": recommendation,
        "target_price": target_price,
        "reasons": reasons,
        "advice": advice
    }