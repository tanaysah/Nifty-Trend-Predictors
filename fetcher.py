"""
Handles all data acquisition from Yahoo Finance via yfinance.
""" #docstring - puspose of file

#user select index then system map it to a symbol then fetches data using yfinace
#then validate and clean dta then extract it to python list.

import yfinance as yf


# Index dictornay symbol mapping
#using dicotnary because fast exection (o(1))
INDEX_SYMBOLS = {
    "NIFTY 50": "^NSEI",
    "NIFTY BANK": "^NSEBANK",
    "NIFTY 100": "ICICINIFTY.NS",
}

#function to fetch market data
def fetch_historical_data(index_name: str, period: str = "30d", interval: str = "1d"):
    #ohlcv - open high low close volume
    """
    Fetch historical OHLCV data for the given index.

    Parameters
    ----------
    index_name : str
        Human-readable index name (key in INDEX_SYMBOLS).
    period     : str
        yfinance period string (default "30d").
    interval   : str
        yfinance interval string (default "1d").

    Returns
    -------
    pd.DataFrame
        DataFrame with at least a 'Close' column, indexed by Date.

    Raises
    ------
    ValueError
        If the symbol is unknown or the returned dataset is insufficient.
    ConnectionError
        If the network request fails.
    """
    symbol = INDEX_SYMBOLS.get(index_name) #this gets ssingals of dictonary
    if symbol is None:    #exception raise - handling invalid input - raising error
        raise ValueError(f"Unknown index: '{index_name}'. Choose from {list(INDEX_SYMBOLS)}")

    try:  #exception handling
        ticker = yf.Ticker(symbol) #ticker object creation
        df = ticker.history(period=period, interval=interval) #fetching data
    except Exception as exc:
        #raises execption if try not working.
        raise ConnectionError(
            f"Failed to fetch data for {symbol}. "
            f"Check your internet connection.\n\nDetail: {exc}"
        ) from exc

    if df is None or df.empty: #chekcing data exists or not. df stands for datafram
        raise ValueError(
            f"No data returned for {symbol}. "
            "The market may be closed or the symbol may have changed."
        )

    if len(df) < 5: #do enough data exist for analysis or not.
        raise ValueError(
            f"Only {len(df)} data points received for {symbol}. "
            "Need at least 5 for analysis."
        )

    # Keep only the columns we need; rename for consistency
    #data cleaning
    df = df[["Close"]].copy()  #.copy because it avoid modifiying ordinal data.
    df.index.name = "Date"
    return df


def get_closing_prices(df) -> list: #datafram to python list ocnversion
    """Return a plain Python list of closing prices from a DataFrame."""
    return df["Close"].tolist()

