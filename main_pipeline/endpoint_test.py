import requests
import dotenv
import yfinance as yf

# FED_API_KEY = dotenv.dotenv_values(".env.local").get("FRED_API")
# base_url = "https://external-api.kalshi.com/trade-api/v2"
# base_url_fed = "https://api.stlouisfed.org/fred/series/observations"
# base_url_markets = "https://external-api.kalshi.com/trade-api/v2"
# Series tickers are essentially categories of events including several different event contracts within them

import yfinance as yf

from datetime import datetime
import requests

# Base URLs matching your codebase layout
# base_url_markets = "https://external-api.kalshi.com/trade-api/v2"
ENERGY_API = dotenv.dotenv_values("../.env.local").get("ENERGY_API")

import requests
import dotenv

API_KEY = dotenv.dotenv_values("../.env.local").get("ENERGY_API")

url = "https://api.eia.gov/v2/petroleum/pri/gnd/"

params = {
    "api_key": API_KEY
}
