UPBIT_ACCESS_KEY = "액세스키 작성"
UPBIT_SECRET_KEY = "시크릿키 작성"

# 지표 파라미터
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70

MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

BB_PERIOD = 20
BB_STD = 2

# 리스크 관리
MAX_POSITIONS = 5               # 동시 최대 보유 코인 수
MAX_ALLOCATION = 0.20           # 단일 코인 최대 잔고 비율
MIN_CONFIDENCE_SCORE = 2        # 매수 최소 신호 점수 (0~3)
MIN_VOLUME_KRW = 1_000_000_000  # 최소 24h 거래대금 (10억 KRW)
STOP_LOSS = -0.07               # 손절 기준 (-7%)
MIN_ORDER_KRW = 5_000           # 업비트 최소 주문금액

# 캔들 설정
CANDLE_INTERVAL = "minute60"    # 1시간봉
CANDLE_COUNT = 100

# 루프 주기 (초)
LOOP_INTERVAL = 60
