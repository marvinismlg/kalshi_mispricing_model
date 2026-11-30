import dotenv
import requests
import yfinance as yf
from datetime import datetime, timedelta, timezone
import math
import csv

API_KEY = dotenv.dotenv_values("../.env.local").get("API")
FED_API_KEY = dotenv.dotenv_values("../.env.local").get("FRED_API")
ENERGY_API = dotenv.dotenv_values("../.env.local").get("ENERGY_API")

# HTTP Get Request endpoint
base_url_options_prices = "https://external-api.kalshi.com/trade-api/v2/series/{series_ticker}/markets/{ticker}/candlesticks"
base_url_markets = "https://external-api.kalshi.com/trade-api/v2"
base_url_fed = "https://api.stlouisfed.org/fred/series/observations"
base_url_energy = "https://api.eia.gov/v2/petroleum/pri/gnd/data"

# Series tickers are essentially categories of events including several different event contracts within them
kalshi_series_tickers = ["FED", "CPI", "KXAAAGASM", "KXUST2AD", "KXSOFRD", "KXBALANCESHEET", "KXVIX"] # We are missing treasury from here KXUST2AD .
fred_series_tickers = ["DFF", "CPIAUCSL", "DGS2", "SOFR", "WALCL", "BAMLH0A0HYM2", "VIXCLS"] # BAMLH0A0HYM2 Will just be another mathematical feature of prediction since Kalshi does not have any credit default options
energy_series_tickers = ["EMM_EPM0_PTE_NUS_DPG"]

# Main economic features. Federal Reserve Decisions (Interest Rates), Gas Prices, Treasury Status, Consumer Price Index (Inflation)
category_to_api = {
    "FED": "DFF",
    "CPI": "CPIAUCSL",
    "KXAAAGASM": "EMM_EPM0_PTE_NUS_DPG",
    "KXUST2AD": "DGS2",
    "KXVIX": "VIXCLS",
    "KXBALANCESHEET": "WALCL",
    "KXSOFRD": "SOFR"
}

# This is the master dataset, all time series data will be within the parameters of each individual market

def get_market_data():
    market_data = []
    for series in kalshi_series_tickers:
        params = {
            "series_ticker": series,
            "status": "settled",
            "limit": 1000
        }
        url = f"{base_url_markets}/markets"
        historical_url = f"{base_url_markets}/historical/markets"
        raw_responses = []
        for api_url in [url, historical_url]:
            request_params = params.copy()
            if api_url == historical_url:
                request_params.pop("status", None)
            while True:
                response = requests.get(api_url, params=request_params)
                response.raise_for_status()
                data = response.json()
                for market in data.get("markets", []):
                    market["_archived"] = api_url == historical_url
                    raw_responses.append(market)
                cursor = data.get("cursor")
                if not cursor:
                    break
                request_params["cursor"] = cursor
        for raw_response in raw_responses:
            start_dt = datetime.strptime(raw_response.get("open_time")[:10], "%Y-%m-%d")
            end_dt = datetime.strptime(raw_response.get("close_time")[:10], "%Y-%m-%d")
            days_scope = (end_dt - start_dt).days
            filtered_market_data = {
                "ticker": raw_response.get("ticker"),
                "category": series,
                "strike_price": raw_response.get("floor_strike"),
                "market_probability": float(raw_response.get("last_price_dollars") or 0.0),
                "series_id": category_to_api.get(series),
                "observation_start": raw_response.get("open_time")[:10],
                "observation_end": raw_response.get("close_time")[:10],
                "realtime_start": raw_response.get("close_time")[:10],
                "realtime_end": raw_response.get("close_time")[:10],
                "file_type": "json",
                "limit": days_scope + 3, # We add the three as a buffer to account for timezones and other stuff when training our dataset
                "sort_order": "asc",
                "units": "lin",
                "result": raw_response.get("result"),
                "_archived": raw_response["_archived"],
            }
            market_data.append(filtered_market_data)
    return market_data

# Humans make assumption despite knowing all of the moving parts, the network needs to account for human assumptions in order to determine misprices on Kalshi

def get_candlestick_data(market_dictionaries_list):
    candlestick_records = []
    for market_dictionary_profile in market_dictionaries_list:
        ticker = market_dictionary_profile["ticker"]
        series = market_dictionary_profile["category"]
        start_dt = datetime.strptime(market_dictionary_profile["observation_start"], "%Y-%m-%d")
        end_dt = datetime.strptime(market_dictionary_profile["observation_end"], "%Y-%m-%d")
        query_parameters = {
            "start_ts": int(start_dt.timestamp()),
            "end_ts": int(end_dt.timestamp()),
            "period_interval": 1440
        }
        url = f"{base_url_markets}/series/{series}/markets/{ticker}/candlesticks"
        historical_url = f"{base_url_markets}/historical/markets/{ticker}/candlesticks"
        if market_dictionary_profile.get("_archived", False):
            url = historical_url
        response = requests.get(url, params=query_parameters)
        if response.status_code == 200:
            raw_candles = response.json().get("candlesticks", [])
            for candle in raw_candles:
                ts = candle.get("end_period_ts")
                date_str = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
                price_obj = candle.get("price", {})
                close_price = price_obj.get("close_dollars") or price_obj.get("close")
                candlestick_records.append({
                    "date_in_days": date_str,
                    "series_id": market_dictionary_profile["series_id"],
                    "ticker": ticker,
                    "kalshi_close_price": close_price,
                    "kalshi_volume": candle.get("volume_fp", candle.get("volume"))
                })
        else:
            print(f"Failed to retrieve Kalshi candlestick data {response.status_code}: {response.text}")
    return candlestick_records

# Helper function for the purpose of converting all our data to the same historical range

def get_date_range(markets):
    start = min(m["observation_start"] for m in markets)
    end = max(m["observation_end"] for m in markets)
    return start, end

def get_fred_data(market_dictionaries_list):
    start, end = get_date_range(market_dictionaries_list)
    current = datetime.strptime(start, "%Y-%m-%d")
    last = datetime.strptime(end, "%Y-%m-%d")
    fred_records = []
    while current <= last:
        date = current.strftime("%Y-%m-%d")
        lookback = (current - timedelta(days=180)).strftime("%Y-%m-%d")
        for series_id in fred_series_tickers:
            params = {
                "series_id": series_id,
                "api_key": FED_API_KEY,
                "file_type": "json",
                "realtime_start": date,
                "realtime_end": date,
                "observation_start": lookback,
                "observation_end": date,
                "sort_order": "desc",
                "limit": 1000
            }
            for attempt in range(3):
                try:
                    response = requests.get(base_url_fed, params=params, timeout=(20, 30))
                    response.raise_for_status()
                    break
                except requests.exceptions.RequestException:
                    if attempt == 2:
                        raise
            observations = response.json().get("observations", [])
            value = next((float(obs["value"]) for obs in observations if obs.get("value") not in (None, ".")), None )
            fred_records.append({
                "date_in_days": date,
                "series_id": series_id,
                "fred_value": value
            })
        current += timedelta(days=1)
    return fred_records

def get_eia_data(market_dictionaries_list):
    start, end = get_date_range(market_dictionaries_list)
    params = {
        "api_key": ENERGY_API,
        "frequency": "weekly",
        "data[]": "value",
        "facets[series][]": "EMM_EPM0_PTE_NUS_DPG",
        "start": start,
        "end": end,
        "length": 5000
    }
    response = requests.get(base_url_energy, params=params, timeout=(5, 30))
    response.raise_for_status()
    rows = response.json().get("response", {}).get("data", [])
    return [
        {
            "date_in_days": row["period"],
            "eia_gas_price": float(row["value"])
        }
        for row in rows if row.get("value") is not None
    ]

def get_yfinance_data(market_dictionaries_list):
    start, end = get_date_range(market_dictionaries_list)
    end = (datetime.strptime(end, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    df = yf.download("RB=F", start=start, end=end, interval="1d")
    if df.empty:
        return []
    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]
    df = df.reset_index()
    return [
        {
            "date_in_days": row["Date"].strftime("%Y-%m-%d"),
            "rbob_close": float(row["Close"]),
            "rbob_volume": int(row["Volume"])
        }
        for _, row in df.iterrows()
    ]

def create_calendar_series(market_dictionaries_list):
    header = ["date_in_days", "series_id", "ticker"]
    with open("../master_calendar.csv", mode="w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(header)
        for market_dictionary_profile in market_dictionaries_list:
            start_dt = datetime.strptime(market_dictionary_profile["observation_start"], "%Y-%m-%d")
            end_dt = datetime.strptime(market_dictionary_profile["observation_end"], "%Y-%m-%d")
            current_dt = start_dt
            while current_dt <= end_dt:
                writer.writerow([current_dt.strftime("%Y-%m-%d"),market_dictionary_profile["series_id"],market_dictionary_profile["ticker"]])
                current_dt += timedelta(days=1)

def combine_fields(yfinance, eia, fred, candlestick, market_dictionaries_list):
    master_field = yfinance + eia + fred + candlestick + market_dictionaries_list
    return master_field

def create_corresponding_series(master, market_dictionaries_list):
    indicators = {
        "DFF": "fed_rate",
        "CPIAUCSL": "cpi",
        "DGS2": "treasury_2y",
        "VIXCLS": "vix",
        "WALCL": "fed_balance_sheet",
        "SOFR": "sofr",
        "BAMLH0A0HYM2": "credit_spread"
    }
    header = [
        "date_in_days", "series_id", "strike_price", "result", "ticker",
        *indicators.values(), "eia_gas_price", "rbob_close",
        "rbob_volume", "kalshi_close_price", "kalshi_volume"
    ]
    contract_info = {
        profile["ticker"]: {
            "strike_price": profile.get("strike_price"),
            "result": 1 if profile.get("result") == "yes" else 0
        }
        for profile in market_dictionaries_list
    }
    grouped_rows = {}
    daily_indicators = {}
    for record in master:
        date = record.get("date_in_days")
        if not date:
            continue
        daily = daily_indicators.setdefault(date, {})
        indicator = indicators.get(record.get("series_id"))
        if indicator and record.get("fred_value") is not None:
            daily[indicator] = record["fred_value"]
        for column in ("eia_gas_price", "rbob_close", "rbob_volume"):
            if record.get(column) is not None:
                daily[column] = record[column]
        ticker = record.get("ticker")
        if ticker:
            key = (date, record.get("series_id"), ticker)
            grouped_rows.setdefault(key, {}).update(
                {k: v for k, v in record.items() if v is not None}
            )
    for key, row in grouped_rows.items():
        row.update(daily_indicators[key[0]])
        row.update(contract_info.get(key[2], {}))
    with open("../updated_master_series.csv", mode="w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(grouped_rows.values())

# FLOW CONTROL
import time
import pygame

pygame.mixer.init()
sound = pygame.mixer.Sound(r"C:\Windows\Media\tada.wav")

# Keep the script alive long enough for the sound to finish
time.sleep(2)

if __name__ == "__main__":
    print("1. Getting market_data")
    markets_list = get_market_data()
    create_calendar_series(markets_list)
    print("2. Fetching FRED macro data...")
    fred_records = get_fred_data(markets_list)
    print("3. Fetching EIA retail gas data...")
    eia_records = get_eia_data(markets_list)
    print("4. Fetching Yahoo Finance wholesale gas futures...")
    yahoo_records = get_yfinance_data(markets_list)
    print("5. Fetching Kalshi daily candlesticks...")
    candlestick_records = get_candlestick_data(markets_list)
    print("6. Combining and grouping records into master_series.csv...")
    master_field = combine_fields(yahoo_records,eia_records,fred_records,candlestick_records,markets_list)
    create_corresponding_series(master_field, markets_list)
    sound.play()
    print("Python extraction complete! master_calendar.csv and master_series.csv are ready for SQL.")
    print("\n=== API EXTRACTION SUMMARY ===")
    print("Markets:", len(markets_list))
    print("FRED:", len(fred_records))
    print("EIA:", len(eia_records))
    print("Yahoo Finance:", len(yahoo_records))
    print("Kalshi Candlesticks:", len(candlestick_records))

# Here is where you left off on 2:33 PM 11/11/2026.
# You are not allowed to resume this project until 11/16/2026 At 10:00 AM
# Just in case you forget, your next major step is engineering the master training dataset.
# Your goal is to convert the yes/no's (contract results) as your binary data target for LogReg
# Impute your data so that every single candlestick date (day) has its own corresponding data, for the complete daily time series
# Prevent data leakage by standardizing releases of certain financial data to match one another

# AFTER THAT:

# 1. Create a master calendar table featuring every day for every single kalshi market in all our series_tickers
# 2. For each settled Kalshi contract, generate a daily list of dates from open_time to close_time.
# 3. LEFT JOIN features by pinning the daily list spine to yfinance, eia, etc ON the matching date. master.yyyy-dd-mm = features.yyyy-dd-mm For example
# (OPTIONAL) Add a days to expiry feature to your model so the model understands the math behind contract boundaries
# 4. Export to CSV and inspect the dataset for missing values, inconsistencies or (NaN)
# 5. Export to Jupyter Notebook and stop

# PHASE 2 ENDED: After this phase, you are to learn data science concepts, neural networks, logistic regression, ML classifiers,

# Engineer the different scoring features (FRED Data, EIA gas prices, Candlestick Data, custom model) we need features that will go into the mathematical model
# ML vocabulary (target, feature, label, etc) Numpy, Scikit-learn, PyTorch alongside learning enough math to craft the binary options pricing formula
# Educate yourself on the Black Scholes Model and Diff-EQ as well so you can finally have the tools to build a mathematical model from scratch to assist the network, LogReg
# Only until after your learning is done, can you begin PHASE 3: TRAINING

# DO NOT REVISIT THIS CODE UNTIL 11/16/2026 10:00 AM


# LIST ALL BUGS YOU RAN INTO WHILE BUILDING THE PIPELINE HERE:
# 1. FRED, EIA and yahoo finance all have different taxonomies for their response data.
# Because of this I had to parse their responses individually and convert all their dates to YYYY-MM-DD
# so that they would work in the master calendar dataset
# 2. The model would be inaccurate without historical data, because of the original limit that we engineered, we were only able to pull live
# kalshi options data. We had to edit get_market_data() and get_candlesticks_data() to pull historical data so we could triple our rows for training
# 3. We have some missing values from EIA at the end of our dataset, not every market ticker has a matching EIA observationn so we'll likely need to use a supplemental
# dataset to fill that gap
# 4. Huge bottleneck. I realized, training the mispricing and prediction model only based off of economic data within the given contract only
# Trains our model to predict how the contract will play out after most if not all of the contract time series is completed (as it uses the contract's time series as inputs)
# We will likely need to fix this by using separate historical data instead of just pulling from the contracts, as if the only data is from data within the contract, the engine has nothing to predict
# Our model requires way more historical economic data for it to be accurate, I'll need to make a separate pipeline and maybe even a separate model solely for the purpose of historical ata
# I'll either just block the data (FROM YYYY-MM-DD - YYYYY-MM-DD) or for every single event contract time series, I'll pull data from the past x number of years before it.
# 5. I realized that instead of using one single macroeconomic indicator for each market, it would be better to use multiple since we want to learn the relationship between
# All the economic indicators instead of using just one indicator for market
# We are training a Logistic Regression-based model to predict the chance of certain binary actions based on macroeconomic events on Kalshi.
# Alongside LogReg, the model will utilize a neural network (OR ANOTHER MODEL) as a mispricing identifier engine, finding mispriced event contracts on Kalshi based on macroeconomic events

# Inputs: Macroeconomic Data, Federal Reserve Decisions, Kalshi REST API data
# Outputs: Event Contract Prices, Numerical Prediction Score, Binary Classification

