from datetime import timezone


DATA_SOURCES = [
    "Investing.com",
    "DukasCopy Bank",
	"Binance",
	"Coinbase",
	"Bybit",
	"Bitget",
	"OKX",
]

# TODO merege with above
SOURCE_MAPPING = {
    "binance": "binance",
    "coinbase": "coinbase",
    "bybit": "bybit",
    "bitget": "bitget",
    "okx": "okx",
    "dukascopy bank": "dukascopy",
    "investing.com": "investing",
}

INVESTPY_ASSETS_MAP = {
	# Display Name: (product, module_name, function_name, [required_arg_names])
	'Stocks': ('stocks', 'stocks', 'get_stock_historical_data', ['stock', 'country']),
	'Funds': ('funds', 'funds', 'get_fund_historical_data', ['fund', 'country']),
	'ETFs': ('etfs', 'etfs', 'get_etf_historical_data', ['etf', 'country']),
	'Indices': ('indices', 'indices', 'get_index_historical_data', ['index', 'country']),
	'Currency crosses': ('currencies', 'currency_crosses', 'get_currency_cross_historical_data', ['currency_cross']),
	'Bonds': ('bonds', 'bonds', 'get_bond_historical_data', ['bond']),
	'Commodities': ('commodities', 'commodities', 'get_commodity_historical_data', ['commodity', 'country']),
	'Certificates': ('certificates', 'certificates', 'get_certificate_historical_data', ['certificate', 'country']),
}

INVESTPY_SUPPORTED_TIMEFRAMES = {
	"1d": "Daily",
	"1W": "Weekly",
	"1M": "Monthly",
}

# Placeholder for per-exchange candle limits used by CCXT downloads.
CCXT_LIMITS = {
    # exchange: (max_candles_per_request, max_requests_per_second)
    "binance": (1000, 3),
    "coinbase": (300, 3),
	"bybit": (200, 3),
	# Bitget's historical endpoint hard-caps requests at 200 candles; using a
	# larger limit causes CCXT to misalign start/end timestamps and skip hours.
	"bitget": (200, 3),
	"okx": (100, 3), # https://github.com/ccxt/ccxt/issues/20756
}

# Exchanges where passing the ``until`` parameter to fetchOHLCV results in truncated data.
CCXT_SKIP_UNTIL_PARAM = {"okx", "kraken", "bybit"}

DUKASCOPY_ASSETS_TYPES = {
	"ASK": "A",
    "BID": "B",
}

DUKASCOPY_SUPPORTED_TIMEFRAMES = {
	"1M": "1MONTH",
	"1W": "1WEEK",
	"1d": "1DAY",
	"4h": "4HOUR",
	"1h": "1HOUR",
	"30m": "30MIN",
	"15m": "15MIN",
	"10m": "10MIN",
	"5m": "5MIN",
	"1m": "1MIN",
	"30s": "30SEC",
	"10s": "10SEC",
	"1s": "1SEC",
}

STRATEGY_LIST = ["SMA strategy",]
    

DATABASE_TABLES = ["Download Configurations", "Downloaded Data", "Backtest Configurations", "Backtest Results"]


# Shared datetime format definitions
GUI_DATETIME_FORMAT = "dd/MM/yyyy hh:mm:ss"
PYTHON_DATETIME_FORMAT = "%d/%m/%Y %H:%M:%S"
DATETIME_TIMEZONE = timezone.utc