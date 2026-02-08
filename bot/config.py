import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
BOT_ADMINS = list(eval(os.getenv('BOT_ADMINS')))
BOT_PAYOUT_MANAGER = os.getenv('BOT_PAYOUT_MANAGER')

POSTGRES_USER = os.getenv('POSTGRES_USER')
POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')
POSTGRES_HOST = os.getenv('POSTGRES_HOST')
POSTGRES_PORT = os.getenv('POSTGRES_PORT')
POSTGRES_DATABASE = os.getenv('POSTGRES_DATABASE')
POSTGRES_URL = f'postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DATABASE}'

TINKOFF_TERMINAL_KEY = os.getenv('TINKOFF_TERMINAL_KEY')
TINKOFF_TERMINAL_PASSWORD = os.getenv('TINKOFF_TERMINAL_PASSWORD')

CRYPTO_PAY_API_TOKEN = os.getenv('CRYPTO_PAY_API_TOKEN')

AVAILABLE_COINS = TOP_COINS = ['BTC', 'ETH', 'USDT', 'BNB', 'SOL', 'USDC', 'XRP', 'TON', 'DOGE', 'ADA', 'TRX', 'AVAX', 'SHIB', 'DOT', 'LINK', 'DAI', 'NEAR', 'BCH', 'LTC', 'MATIC', 'ICP', 'ETC', 'XLM', 'PEPE', 'XMR', 'VET']
AVAILABLE_DIRECTIONS = ['Short', 'Long']
AVAILABLE_VOLUMES = ['1-100k', '100k-500k', '500k-1m', '1m-5m', '5m-10m', '10m+']
AVAILABLE_AMOUNTS = ['1-5', '5-10', '10-20', '20-50', '50-100', '100+']

USDT_TO_RUB_RATE = 100.0

BOT_URL = 'https://t.me/liquidation_sale_bot'
SUPPORT_CHAT_URL = 'https://t.me/liquidation_support'

TINKOFF_BASE_URL = 'https://securepay.tinkoff.ru/v2/'
CRYPTO_PAY_BASE_URL = 'https://pay.crypt.bot/api/'

BINANCE_SYMBOL = 'USDTRUB'
BINANCE_API_URL = 'https://api.binance.com/api/v3/ticker/price'

SUBSCRIPTION_DURATIONS = {
    '1 месяц': 1,
    '3 месяца': 3,
    '6 месяцев': 6,
    '1 год': 12
}

SUBSCRIPTION_DISCOUNTS = {
    '1 месяц': 1,
    '3 месяца': 0.95,
    '6 месяцев': 0.9,
    '1 год': 0.8
}

SUBSCRIPTION_TIMEFRAMES = {
    '1m': 1,
    '3m': 3,
    '5m': 5,
    '10m': 10,
    '15m': 15,
    '30m': 30,
    '45m': 45,
    '1h': 60,
    '2h': 120,
    '4h': 240,
    '8h': 480,
    '12h': 720,
    '1d': 1440,
    '1w': 10080,
    '1mo': 43200
}

SUBSCRIPTION_COSTS = {
    '1m': 20000,
    '3m': 19000,
    '5m': 18000,
    '10m': 17000,
    '15m': 16000,
    '30m': 15000,
    '45m': 14000,
    '1h': 13000,
    '2h': 12000,
    '4h': 11000,
    '8h': 10000,
    '12h': 9000,
    '1d': 8000,
    '1w': 7000,
    '1mo': 6000
}

REVERSED_SUBSCRIPTION_DURATIONS = {value: key for key, value in SUBSCRIPTION_DURATIONS.items()}
REVERSED_SUBSCRIPTION_TIMEFRAMES = {value: key for key, value in SUBSCRIPTION_TIMEFRAMES.items()}

TRIAL_SUBSCRIPTION_DURATION = 7
TRIAL_SUBSCRIPTION_TIMEFRAMES = [60]

REFERRAL_PAYOUT_RATE = 0.2
COINS_PER_PAGE = 10

# ЭТО НЕЛЬЗЯ РЕДАКТИРОВАТЬ
PAYMENT_PROVIDERS = [
    # 'Тинькофф',
    'Crypto Bot'
]

# ЭТО НЕЛЬЗЯ РЕДАКТИРОВАТЬ
PAYOUT_PROVIDERS = [
    'Банковская карта',
    'Crypto Bot'
]
