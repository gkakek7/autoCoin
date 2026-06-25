import time
import logging
import config
from scanner import get_tradeable_markets, get_candles
from strategy import should_buy, should_sell
from trader import get_upbit, get_krw_balance, get_positions, buy_market, sell_market

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler("trading.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def run():
    upbit = get_upbit()
    logger.info("=== 자동매매 시작 ===")

    while True:
        try:
            krw = get_krw_balance(upbit)
            positions = get_positions(upbit)
            logger.info("KRW 잔고: %,.0f | 보유: %d개 %s", krw, len(positions), list(positions.keys()))

            # 1. 보유 코인 매도 검토
            for market, avg_buy_price in list(positions.items()):
                try:
                    df = get_candles(market, config.CANDLE_INTERVAL, config.CANDLE_COUNT)
                    if df is None or len(df) < config.BB_PERIOD:
                        continue
                    if should_sell(df, avg_buy_price):
                        sell_market(upbit, market)
                except Exception as e:
                    logger.error("[매도 검토 오류] %s: %s", market, e)

            # 잔고/포지션 갱신
            krw = get_krw_balance(upbit)
            positions = get_positions(upbit)

            # 2. 신규 매수 검토
            if len(positions) < config.MAX_POSITIONS and krw >= config.MIN_ORDER_KRW:
                markets = get_tradeable_markets(config.MIN_VOLUME_KRW)
                holding = set(positions.keys())

                for market in markets:
                    if market in holding:
                        continue
                    if len(positions) >= config.MAX_POSITIONS:
                        break
                    try:
                        df = get_candles(market, config.CANDLE_INTERVAL, config.CANDLE_COUNT)
                        if df is None or len(df) < config.BB_PERIOD:
                            continue

                        krw = get_krw_balance(upbit)
                        do_buy, amount = should_buy(df, krw, len(positions))
                        if do_buy:
                            if buy_market(upbit, market, amount):
                                positions[market] = 0.0
                    except Exception as e:
                        logger.error("[매수 검토 오류] %s: %s", market, e)

                    time.sleep(0.2)  # API rate limit

        except Exception as e:
            logger.error("[루프 오류] %s", e)

        logger.info("%d초 후 재실행...", config.LOOP_INTERVAL)
        time.sleep(config.LOOP_INTERVAL)


if __name__ == "__main__":
    run()
