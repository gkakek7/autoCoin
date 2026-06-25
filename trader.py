import logging
import pyupbit
import config

logger = logging.getLogger(__name__)


def get_upbit() -> pyupbit.Upbit:
    return pyupbit.Upbit(config.UPBIT_ACCESS_KEY, config.UPBIT_SECRET_KEY)


def get_krw_balance(upbit: pyupbit.Upbit) -> float:
    balance = upbit.get_balance("KRW")
    return float(balance) if balance else 0.0


def get_positions(upbit: pyupbit.Upbit) -> dict[str, float]:
    """보유 코인 반환 {market: avg_buy_price}"""
    balances = upbit.get_balances()
    positions = {}
    for b in balances:
        if b["currency"] == "KRW":
            continue
        avg_price = float(b.get("avg_buy_price", 0))
        balance = float(b.get("balance", 0))
        if balance > 0 and avg_price > 0:
            positions[f"KRW-{b['currency']}"] = avg_price
    return positions


def buy_market(upbit: pyupbit.Upbit, market: str, krw_amount: float) -> bool:
    try:
        result = upbit.buy_market_order(market, krw_amount)
        logger.info("[BUY] %s %.0f KRW | %s", market, krw_amount, result)
        return True
    except Exception as e:
        logger.error("[BUY ERROR] %s: %s", market, e)
        return False


def sell_market(upbit: pyupbit.Upbit, market: str) -> bool:
    try:
        currency = market.replace("KRW-", "")
        balance = upbit.get_balance(currency)
        if not balance or float(balance) <= 0:
            return False
        result = upbit.sell_market_order(market, float(balance))
        logger.info("[SELL] %s 전량 | %s", market, result)
        return True
    except Exception as e:
        logger.error("[SELL ERROR] %s: %s", market, e)
        return False
