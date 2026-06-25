import pandas as pd
from indicators import get_signals
import config


def _allocation_amount(score: int, available_krw: float) -> float:
    ratio = {3: 0.20, 2: 0.10}.get(score, 0.0)
    amount = available_krw * ratio
    capped = min(amount, available_krw * config.MAX_ALLOCATION)
    return capped if capped >= config.MIN_ORDER_KRW else 0.0


def should_buy(df: pd.DataFrame, available_krw: float, current_positions: int):
    """(매수여부, 금액) 반환"""
    if current_positions >= config.MAX_POSITIONS:
        return False, 0.0
    if available_krw < config.MIN_ORDER_KRW:
        return False, 0.0

    signals = get_signals(df, config)
    score = signals["buy_score"]

    if score < config.MIN_CONFIDENCE_SCORE:
        return False, 0.0

    amount = _allocation_amount(score, available_krw)
    return amount > 0, amount


def should_sell(df: pd.DataFrame, avg_buy_price: float) -> bool:
    signals = get_signals(df, config)
    current_price = signals["price"]

    # 손절
    if avg_buy_price > 0:
        pnl = (current_price - avg_buy_price) / avg_buy_price
        if pnl <= config.STOP_LOSS:
            return True

    # 기술적 매도 신호 2개 이상
    return signals["sell_score"] >= 2
