import pandas as pd


def calculate_rsi(closes: pd.Series, period: int) -> float:
    delta = closes.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=period - 1, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, float("inf"))
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1])


def calculate_macd(closes: pd.Series, fast: int, slow: int, signal: int):
    ema_fast = closes.ewm(span=fast, adjust=False).mean()
    ema_slow = closes.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    return (
        float(macd_line.iloc[-1]),
        float(signal_line.iloc[-1]),
        float(macd_line.iloc[-2]),
        float(signal_line.iloc[-2]),
    )


def calculate_bollinger(closes: pd.Series, period: int, std_mult: float):
    ma = closes.rolling(period).mean()
    std = closes.rolling(period).std()
    upper = ma + std_mult * std
    lower = ma - std_mult * std
    return float(upper.iloc[-1]), float(lower.iloc[-1])


def get_signals(df: pd.DataFrame, cfg) -> dict:
    closes = df["close"]
    current_price = float(closes.iloc[-1])

    rsi = calculate_rsi(closes, cfg.RSI_PERIOD)
    macd, sig, prev_macd, prev_sig = calculate_macd(
        closes, cfg.MACD_FAST, cfg.MACD_SLOW, cfg.MACD_SIGNAL
    )
    upper, lower = calculate_bollinger(closes, cfg.BB_PERIOD, cfg.BB_STD)

    buy_score = 0
    if rsi < cfg.RSI_OVERSOLD:
        buy_score += 1
    if prev_macd < prev_sig and macd > sig:  # 골든크로스
        buy_score += 1
    if current_price <= lower * 1.01:
        buy_score += 1

    sell_score = 0
    if rsi > cfg.RSI_OVERBOUGHT:
        sell_score += 1
    if prev_macd > prev_sig and macd < sig:  # 데드크로스
        sell_score += 1
    if current_price >= upper * 0.99:
        sell_score += 1

    return {
        "price": current_price,
        "rsi": rsi,
        "buy_score": buy_score,
        "sell_score": sell_score,
    }
